"""Retries the pending uploads while the booth is idle.

Moved from server.py unchanged (S8).
"""

import logging
import os
import time

import requests

from booth.event import get_ik_target_folder
from booth.uploads.imagekit import ik_upload, jpeg_file_usable
from booth.uploads.ledger import (
    backoff_active,
    claim_upload,
    clear_rejections,
    ledger_snapshot,
    ledger_to_unresolved,
    note_rejection,
    release_upload,
)
from booth.uploads.upload_worker import (
    _clean_stage_needed,
    _finish_clean,
    upload_clean_capture,
)
from config.paths import ARCHIVE_DIR, CAPTURE_DIR
from config.settings import (
    IDLE_SYNC_INTERVAL,
    IDLE_SYNC_MAX_PER_PASS,
    IK_UPLOADS_ENABLED,
    UPLOAD_AUTH_BACKOFF,
    UPLOAD_REJECT_LIMIT,
)
from ops.logging_setup import log_throttled
from state import (
    ACTIVE_SESSION,
    NETWORK_OFFLINE,
    SHUTDOWN_EVENT,
    UPLOAD_SWITCH_ON,
    mode_lock,
    upload_queue,
)

logger = logging.getLogger("glitchbooth.booth.uploads.idle_sync")


_auth_blocked_until = 0.0


def _booth_idle_for_sync():
    # The idle sync only runs while the booth is in live mode and no upload is waiting, so a
    # visitor's own upload never competes with a backlog for bandwidth.
    if not upload_queue.empty():
        return False
    with mode_lock:
        return ACTIVE_SESSION["mode"] == "live"


def _find_color_file(ts):
    for folder in (CAPTURE_DIR, ARCHIVE_DIR):
        path = os.path.join(folder, f"{ts}_color.jpg")
        if os.path.exists(path):
            return path
    return None


def _sync_failure(entry, result, detail):
    # Turns a failed upload into an outcome for the pass: "retry", "auth" or "rejected".
    global _auth_blocked_until
    if result == "retry":
        NETWORK_OFFLINE.set()
        log_throttled(
            logger,
            logging.WARNING,
            "idle-sync-retry",
            300.0,
            "[IDLE SYNC] Upload of session %s not confirmed: %s",
            entry.id,
            detail,
        )
        return "retry"
    if result == "auth":
        _auth_blocked_until = time.monotonic() + max(0, UPLOAD_AUTH_BACKOFF)
        log_throttled(
            logger,
            logging.CRITICAL,
            "ik-auth",
            3600.0,
            "[IDLE SYNC] ImageKit refused the key (%s): uploads are blocked, captures stay pending",
            detail,
        )
        return "auth"
    count = note_rejection(entry.id)
    log_throttled(
        logger,
        logging.WARNING,
        f"idle-sync-rejected-{entry.id}",
        300.0,
        "[IDLE SYNC] Upload of session %s rejected (%s); rejection %d of %d",
        entry.id,
        detail,
        count,
        UPLOAD_REJECT_LIMIT,
    )
    if count >= UPLOAD_REJECT_LIMIT:
        ledger_to_unresolved(
            entry.id, entry.slug, f"rejected {count} times, last: {detail}"
        )
    return "rejected"


def _sync_entry(http, entry):
    # Uploads one pending capture. Returns (outcome, progressed): outcome is "ok", "retry",
    # "auth", "rejected" or "unresolved"; progressed is True if something was confirmed.
    progressed = False
    if not entry.clean_only:
        path = _find_color_file(entry.id)
        if path is None:
            ledger_to_unresolved(
                entry.id,
                entry.slug,
                "colour file not found in captures/ or captures_archive/",
            )
            return "unresolved", False
        if not jpeg_file_usable(path):
            ledger_to_unresolved(
                entry.id, entry.slug, f"colour file is empty or not a JPEG: {path}"
            )
            return "unresolved", False
        result, detail = ik_upload(
            http,
            path,
            f"{entry.id}_color.jpg",
            get_ik_target_folder(entry.slug),
            (4, 10),
        )
        if result != "ok":
            return _sync_failure(entry, result, detail), False
        NETWORK_OFFLINE.clear()
        clear_rejections(entry.id)
        progressed = True
        logger.info("[IDLE SYNC] Session %s uploaded (fileId %s)", entry.id, detail)
        if not _clean_stage_needed(entry.id):
            return "ok", True
    result = upload_clean_capture(entry.id, entry.slug, http, attempts=1)
    if result in ("ok", "none"):
        _finish_clean(entry.id, entry.slug, result)
        return "ok", True
    if result == "rejected":
        _finish_clean(entry.id, entry.slug, result)
        return "rejected", progressed
    return _sync_failure(entry, result, "clean photo"), progressed


def _idle_sync_pass(http):
    # One pass over the ledger: a snapshot, uploads outside every lock, and each confirmed
    # capture removed from the CURRENT ledger (entries added meanwhile survive).
    progressed = False
    attempted = 0
    for entry in ledger_snapshot():
        if attempted >= max(1, int(IDLE_SYNC_MAX_PER_PASS)) or SHUTDOWN_EVENT.is_set():
            break
        if not _booth_idle_for_sync():
            break  # a visitor started: stop between entries
        if backoff_active(entry.id) or not claim_upload(entry.id):
            continue
        attempted += 1
        try:
            outcome, did = _sync_entry(http, entry)
        finally:
            release_upload(entry.id)
        progressed = progressed or did
        if outcome in ("retry", "auth"):
            break  # the network or the service is the problem: stop this pass
    return progressed


def idle_sync_worker():
    http = requests.Session()
    try:
        _idle_sync_loop(http)
    finally:
        http.close()


def _idle_sync_loop(http):

    # Low-priority background worker that retries the captures recorded in pending_uploads.txt
    # when the link recovers (and after a restart).

    logger.info("[INIT] Idle sync worker (pending upload retries): active.")
    interval = max(1.0, float(IDLE_SYNC_INTERVAL))
    next_wait = interval

    while not SHUTDOWN_EVENT.is_set():
        try:
            if SHUTDOWN_EVENT.wait(timeout=next_wait):
                break
            next_wait = interval

            if not IK_UPLOADS_ENABLED:
                log_throttled(
                    logger,
                    logging.CRITICAL,
                    "no-ik-key",
                    3600.0,
                    "[IDLE SYNC] IK_PRIVATE_KEY is not set: uploads are OFF, captures stay in the pending list",
                )
                continue
            if not UPLOAD_SWITCH_ON.is_set():
                continue  # the upload switch is OFF: the pending list waits
            if time.monotonic() < _auth_blocked_until:
                continue
            if not _booth_idle_for_sync():
                next_wait = min(interval, 5.0)
                continue
            if _idle_sync_pass(http):
                next_wait = 2.0  # a backlog drains without waiting a full interval

        except Exception:
            log_throttled(
                logger,
                logging.ERROR,
                "idle-sync-fault",
                300.0,
                "[IDLE SYNC] Worker exception",
                exc_info=True,
            )
