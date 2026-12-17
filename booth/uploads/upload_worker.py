"""The worker that uploads a new capture, and the clean-photo upload.

Moved from server.py unchanged (S8).
"""

import logging
import os
import queue
import threading
import time

import requests

from booth.event import get_ik_clean_folder, get_ik_target_folder
from booth.session import session_update
from booth.uploads.imagekit import ik_upload, jpeg_file_usable
from booth.uploads.ledger import (
    claim_upload,
    clear_rejections,
    ledger_add,
    ledger_get,
    ledger_remove,
    ledger_set_clean_only,
    ledger_to_unresolved,
    note_rejection,
    release_upload,
)
from config.paths import CAPTURE_DIR, NAKED_DIR
from config.settings import IK_UPLOADS_ENABLED, UPLOAD_REJECT_LIMIT
from ops.logging_setup import log_throttled
from state import NETWORK_OFFLINE, SHUTDOWN_EVENT, UPLOAD_SWITCH_ON, upload_queue

logger = logging.getLogger("glitchbooth.booth.uploads.upload_worker")


def _clean_file_path(ts):
    return os.path.join(NAKED_DIR, f"{ts}_clean.jpg")


def upload_clean_capture(ts, slug, http, attempts=2):
    # Uploads <ts>_clean.jpg to the clean ImageKit folder of the capture's event. Returns "none"
    # (no usable clean file: nothing to upload), "ok", "retry", "auth" or "rejected". It never
    # raises; a failed clean upload never affects the processed upload, the print or the session.
    path = _clean_file_path(ts)
    if not jpeg_file_usable(path):
        logger.debug("[CLEAN UPLOAD] No usable clean file for session %s; skipping", ts)
        return "none"
    if not IK_UPLOADS_ENABLED:
        return "retry"
    result, detail = "retry", ""
    for attempt in range(1, attempts + 1):
        try:
            result, detail = ik_upload(
                http, path, f"{ts}_clean.jpg", get_ik_clean_folder(slug), (3, 8)
            )
        except Exception as exc:
            result, detail = "retry", f"{type(exc).__name__}: {exc}"
        if result == "ok":
            logger.info("[CLEAN UPLOAD] Session %s uploaded", ts)
            return "ok"
        logger.warning(
            "[CLEAN UPLOAD] Session %s not confirmed: %s (attempt %d of %d)",
            ts,
            detail,
            attempt,
            attempts,
        )
        if result != "retry" or attempt >= attempts:
            break
        time.sleep(2)
    return result


def _clean_stage_needed(ts):
    # The processed photo is confirmed. If there is a usable clean photo, the capture stays in the
    # ledger as "clean only" until that is confirmed too; otherwise it is finished.
    if jpeg_file_usable(_clean_file_path(ts)):
        ledger_set_clean_only(ts, True)
        return True
    ledger_remove({ts})
    return False


def _finish_clean(ts, slug, result):
    # Applies the result of a clean upload to the ledger.
    if result in ("ok", "none"):
        ledger_remove({ts})
        clear_rejections(ts)
    elif result == "rejected":
        if note_rejection(ts) >= UPLOAD_REJECT_LIMIT:
            ledger_to_unresolved(
                ts, slug, f"clean photo rejected {UPLOAD_REJECT_LIMIT} times"
            )
    else:
        logger.warning(
            "[CLEAN UPLOAD] Session %s: the clean photo stays pending; the idle sync retries it",
            ts,
        )


def _clean_upload_job(ts, slug):
    # Own short-lived thread, so even a hanging clean upload cannot delay the upload worker.
    # The upload worker hands its claim on this capture over to this thread.
    http = requests.Session()
    try:
        _finish_clean(ts, slug, upload_clean_capture(ts, slug, http))
    except Exception:
        logger.exception("[CLEAN UPLOAD] Unexpected failure for session %s", ts)
    finally:
        release_upload(ts)
        http.close()


# CLOUD INTERFACE BACKGROUND ENGINE
# ==================================================


MAX_UPLOAD_ATTEMPTS = 2


def _upload_processed(http, ts, slug, recorded):
    # Uploads the processed photo of one capture. Returns True when the claim on the capture was
    # handed over to a clean-upload thread (which then releases it).
    local_path = os.path.join(CAPTURE_DIR, f"{ts}_color.jpg")
    session_update(ts, upload_status="UPLOADING")
    result, detail = "retry", "uploads are off (no IK_PRIVATE_KEY)"

    if IK_UPLOADS_ENABLED:
        if not jpeg_file_usable(local_path):
            logger.error("[UPLOAD] Colour file of session %s is missing or empty", ts)
            session_update(ts, upload_status="FAILED")
            if recorded:
                ledger_to_unresolved(ts, slug, "colour file is missing or empty")
            return False
        for attempt in range(1, MAX_UPLOAD_ATTEMPTS + 1):
            result, detail = ik_upload(
                http, local_path, f"{ts}_color.jpg", get_ik_target_folder(slug), (3, 8)
            )
            if result == "ok":
                break
            logger.warning(
                "[UPLOAD] Session %s not confirmed: %s (attempt %d of %d)",
                ts,
                detail,
                attempt,
                MAX_UPLOAD_ATTEMPTS,
            )
            if result != "retry" or attempt >= MAX_UPLOAD_ATTEMPTS:
                break
            time.sleep(1)

    if result == "ok":
        NETWORK_OFFLINE.clear()
        clear_rejections(ts)
        session_update(ts, upload_status="SUCCESS")
        logger.info("[UPLOAD] Session %s uploaded (fileId %s)", ts, detail)
        if _clean_stage_needed(ts):
            threading.Thread(
                target=_clean_upload_job,
                args=(ts, slug),
                name="CleanUpload",
                daemon=True,
            ).start()
            return True
        return False

    # Not confirmed. The capture is already in the ledger, so nothing is lost; the idle sync
    # retries it.
    NETWORK_OFFLINE.set()
    session_update(ts, upload_status="FAILED")
    if result == "auth":
        log_throttled(
            logger,
            logging.CRITICAL,
            "ik-auth",
            3600.0,
            "[UPLOAD] ImageKit refused the key (%s): uploads are blocked, captures stay pending",
            detail,
        )
    elif result == "rejected":
        if note_rejection(ts) >= UPLOAD_REJECT_LIMIT and recorded:
            ledger_to_unresolved(
                ts, slug, f"rejected {UPLOAD_REJECT_LIMIT} times: {detail}"
            )
    if not recorded:
        try:
            ledger_add(
                ts, slug
            )  # safety net: the registration at capture time had failed
        except Exception as fallback_err:
            logger.critical(
                "[OFFLINE CACHE] Could not record session %s in the pending list: %s",
                ts,
                fallback_err,
            )
    logger.warning(
        "[OFFLINE FALLBACK] Session %s is not uploaded yet; it stays in the pending list.",
        ts,
    )
    return False


def upload_queue_worker():
    http = requests.Session()
    try:
        _upload_queue_loop(http)
    finally:
        http.close()


def _upload_queue_loop(http):
    logger.info("[INIT] Cloud Upload Worker: Active and bound.")

    while not SHUTDOWN_EVENT.is_set():
        try:
            hint = upload_queue.get(timeout=1.0)
        except queue.Empty:
            continue

        # The queue only carries hints; the ledger is the record. A hint is (id, slug, recorded).
        ts = None
        claimed = False
        handed_over = False
        try:
            ts, slug, recorded = hint
            if not UPLOAD_SWITCH_ON.is_set():
                # switched OFF while this hint waited; the ledger keeps the capture
                continue
            entry = None
            if recorded:
                entry = ledger_get(ts)
                if entry is None:
                    logger.info(
                        "[UPLOAD] Session %s is no longer pending (deleted or already confirmed); skipping",
                        ts,
                    )
                    continue
                slug = entry.slug
            if not claim_upload(ts):
                logger.info(
                    "[UPLOAD] Session %s is already being uploaded; skipping", ts
                )
                continue
            claimed = True
            if entry is not None and entry.clean_only:
                threading.Thread(
                    target=_clean_upload_job,
                    args=(ts, slug),
                    name="CleanUpload",
                    daemon=True,
                ).start()
                handed_over = True
                continue
            handed_over = _upload_processed(http, ts, slug, recorded)
        except Exception:
            logger.exception("[UPLOAD WORKER] Worker exception")
            time.sleep(1)
        finally:
            if claimed and not handed_over:
                release_upload(ts)
            upload_queue.task_done()
