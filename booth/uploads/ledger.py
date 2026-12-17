"""The pending-upload list, the in-flight claims and the rejection back-off.

Moved from server.py unchanged (S8).
"""

import logging
import os
import re
import threading
import time
from collections import namedtuple
from urllib.parse import quote, unquote

from booth.event import _normalize_slug
from config.paths import (
    ARCHIVE_DIR,
    CAPTURE_DIR,
    NAKED_ARCHIVE_DIR,
    NAKED_DIR,
    PENDING_LEDGER_PATH,
    ROOT_DIR,
    SAVED_DIR,
    UNRESOLVED_LEDGER_PATH,
)
from config.settings import LEGACY_LEDGER_SLUG, UPLOAD_REJECT_BACKOFF
from ops.fsutil import _fsync_dir, atomic_write_bytes
from state import cache_file_lock

logger = logging.getLogger("glitchbooth.booth.uploads.ledger")


# UPLOAD LEDGER, ATOMIC FILE WRITES, UPLOAD RESULTS
# ==================================================
# pending_uploads.txt is the single record of captures that are not fully uploaded yet. One
# line per capture: "<id>|<slug>" (the slug is percent-encoded), or "<id>|<slug>|c" when only
# the clean photo is left. A bare "<id>" is a legacy line written before slugs existed.
# Rules for every helper below:
#   - the whole read-modify-write happens under cache_file_lock, and the lock is never nested;
#   - no network call is ever made while the lock is held;
#   - removals rewrite through a temp file in the same folder and os.replace, so a reader (or a
#     power cut) sees the old file or the complete new one;
#   - a line only counts once its newline is there (a cut-off last line is never trusted);
#   - lines that cannot be read are moved to unresolved_uploads.txt, never silently dropped.

LedgerEntry = namedtuple("LedgerEntry", "id slug clean_only legacy")


_LEDGER_ID_RE = re.compile(r"[0-9]{1,20}")


def _ledger_format(entry_id, slug, clean_only=False):
    return f"{entry_id}|{quote(slug or '', safe='')}" + ("|c" if clean_only else "")


def _ledger_parse(line):
    # A LedgerEntry, None for a blank line, or a string with the reason the line is bad.
    line = line.strip()
    if not line:
        return None
    parts = line.split("|")
    if not _LEDGER_ID_RE.fullmatch(parts[0]):
        return "id is not 1-20 digits"
    if len(parts) == 1:
        return LedgerEntry(parts[0], _normalize_slug(LEGACY_LEDGER_SLUG), False, True)
    if len(parts) == 2:
        return LedgerEntry(parts[0], unquote(parts[1]), False, False)
    if len(parts) == 3 and parts[2] == "c":
        return LedgerEntry(parts[0], unquote(parts[1]), True, False)
    return "unknown format"


def _ledger_read_locked():
    # (entries without duplicates in file order, [(raw line, reason)] for bad lines)
    try:
        with open(PENDING_LEDGER_PATH, "r", encoding="utf-8", errors="replace") as f:
            text = f.read()
    except FileNotFoundError:
        return [], []
    entries, bad, index = [], [], {}
    pieces = text.split("\n")
    if text and not text.endswith("\n"):
        # The last piece may be cut off (a power cut in the middle of an append); a cut-off
        # slug would be wrong, so it is not accepted.
        bad.append((pieces.pop().strip(), "incomplete last line (no newline)"))
    for raw in pieces:
        parsed = _ledger_parse(raw)
        if parsed is None:
            continue
        if isinstance(parsed, str):
            bad.append((raw.strip(), parsed))
            continue
        if parsed.id in index:
            # The same capture twice: keep the first; "colour still pending" wins.
            old = entries[index[parsed.id]]
            entries[index[parsed.id]] = old._replace(
                clean_only=old.clean_only and parsed.clean_only
            )
            continue
        index[parsed.id] = len(entries)
        entries.append(parsed)
    return entries, bad


def _unresolved_append_locked(rows):
    if not rows:
        return
    stamp = time.strftime("%Y-%m-%d %H:%M:%S")
    with open(UNRESOLVED_LEDGER_PATH, "a", encoding="utf-8") as f:
        for ident, slug, reason in rows:
            f.write(
                f"{ident}|{quote(slug or '', safe='')}|{quote(reason, safe=' /,:()._-')}|{stamp}\n"
            )
        f.flush()
        os.fsync(f.fileno())


def _ledger_write_locked(entries, bad):
    # Lines that cannot be read go to the unresolved file first, then the ledger is replaced.
    _unresolved_append_locked(
        [
            (quote(raw, safe=""), "", f"unreadable ledger line: {why}")
            for raw, why in bad
        ]
    )
    data = "".join(
        _ledger_format(e.id, e.slug, e.clean_only) + "\n" for e in entries
    ).encode("utf-8")
    atomic_write_bytes(PENDING_LEDGER_PATH, data, fsync=True)
    _fsync_dir(PENDING_LEDGER_PATH)


def ledger_snapshot():
    with cache_file_lock:
        return _ledger_read_locked()[0]


def ledger_get(entry_id):
    for entry in ledger_snapshot():
        if entry.id == entry_id:
            return entry
    return None


def ledger_contains(entry_id):
    return ledger_get(entry_id) is not None


def ledger_add(entry_id, slug):
    # Appends one line and fsyncs it. False when the capture is already in the ledger.
    with cache_file_lock:
        entries, bad = _ledger_read_locked()
        if any(e.id == entry_id for e in entries):
            return False
        if bad:
            _ledger_write_locked(entries, bad)  # clears a cut-off tail first
        existed = os.path.exists(PENDING_LEDGER_PATH)
        with open(PENDING_LEDGER_PATH, "a", encoding="utf-8") as f:
            f.write(_ledger_format(entry_id, slug) + "\n")
            f.flush()
            os.fsync(f.fileno())
        if not existed:
            _fsync_dir(PENDING_LEDGER_PATH)
        return True


def ledger_remove(ids):
    # Removes exactly these ids from the CURRENT file. Returns how many were removed.
    ids = set(ids)
    if not ids:
        return 0
    with cache_file_lock:
        entries, bad = _ledger_read_locked()
        keep = [e for e in entries if e.id not in ids]
        removed = len(entries) - len(keep)
        if removed or bad:
            _ledger_write_locked(keep, bad)
        return removed


def ledger_set_clean_only(entry_id, clean_only):
    # Marks a capture as "only the clean photo is left" (or back).
    with cache_file_lock:
        entries, bad = _ledger_read_locked()
        out, changed = [], False
        for e in entries:
            if e.id == entry_id and e.clean_only != clean_only:
                e, changed = e._replace(clean_only=clean_only), True
            out.append(e)
        if changed or bad:
            _ledger_write_locked(out, bad)
        return changed


def ledger_to_unresolved(entry_id, slug, reason):
    # Unresolved list first (fsynced), then out of the ledger.
    with cache_file_lock:
        _unresolved_append_locked([(entry_id, slug, reason)])
        entries, bad = _ledger_read_locked()
        keep = [e for e in entries if e.id != entry_id]
        if len(keep) != len(entries) or bad:
            _ledger_write_locked(keep, bad)
    logger.error(
        "[LEDGER] Capture %s (slug %r) moved to %s: %s",
        entry_id,
        slug,
        UNRESOLVED_LEDGER_PATH,
        reason,
    )


def ledger_startup_check():
    # Runs once before any worker starts: stale temp files out, unreadable lines to the
    # unresolved list, legacy bare ids made explicit, and a summary of what is waiting.
    removed_tmp = 0
    for directory in (
        ROOT_DIR,
        CAPTURE_DIR,
        SAVED_DIR,
        NAKED_DIR,
        ARCHIVE_DIR,
        NAKED_ARCHIVE_DIR,
    ):
        try:
            names = os.listdir(directory)
        except OSError:
            continue
        for name in names:
            stale = name.endswith(".tmp") and (
                directory != ROOT_DIR or name.startswith("pending_uploads")
            )
            if stale or (directory == ROOT_DIR and name == "pending_uploads.tmp"):
                try:
                    os.remove(os.path.join(directory, name))
                    removed_tmp += 1
                except OSError:
                    pass
    with cache_file_lock:
        entries, bad = _ledger_read_locked()
        legacy = [e.id for e in entries if e.legacy]
        for raw, why in bad:
            logger.error(
                "[LEDGER] Unreadable line %r (%s): moved to %s",
                raw,
                why,
                UNRESOLVED_LEDGER_PATH,
            )
        if legacy:
            logger.warning(
                "[LEDGER] %d legacy line(s) without a slug are treated as slug %r: %s",
                len(legacy),
                _normalize_slug(LEGACY_LEDGER_SLUG),
                legacy[:5],
            )
        if bad or legacy:
            _ledger_write_locked([e._replace(legacy=False) for e in entries], bad)
    by_slug = {}
    for e in entries:
        by_slug[e.slug or "no event"] = by_slug.get(e.slug or "no event", 0) + 1
    unresolved = 0
    try:
        with open(UNRESOLVED_LEDGER_PATH, "r", encoding="utf-8", errors="replace") as f:
            unresolved = sum(1 for line in f if line.strip())
    except OSError:
        pass
    logger.info(
        "[LEDGER] %d pending (%s), %d line(s) in %s, %d stale temp file(s) removed",
        len(entries),
        ", ".join(f"{k}: {v}" for k, v in sorted(by_slug.items())) or "none",
        unresolved,
        UNRESOLVED_LEDGER_PATH,
        removed_tmp,
    )
    if unresolved:
        logger.warning(
            "[LEDGER] %s holds %d capture(s) that need a look",
            UNRESOLVED_LEDGER_PATH,
            unresolved,
        )


# In-flight claims: the upload worker and the idle sync must never upload the same capture at
# the same time. Whoever claims an id uploads it; the other one skips it.
_inflight_ids = set()


_inflight_lock = threading.Lock()


def claim_upload(entry_id):
    with _inflight_lock:
        if entry_id in _inflight_ids:
            return False
        _inflight_ids.add(entry_id)
        return True


def release_upload(entry_id):
    with _inflight_lock:
        _inflight_ids.discard(entry_id)


def inflight_snapshot():
    with _inflight_lock:
        return set(_inflight_ids)


# Rejections (HTTP 400, 404, 413 ...) per capture: how often, and when it may be tried again.
_upload_rejects = {}


_upload_rejects_lock = threading.Lock()


def note_rejection(entry_id):
    # Returns how many times this capture has been rejected, and starts its backoff.
    with _upload_rejects_lock:
        count = _upload_rejects.get(entry_id, (0, 0.0))[0] + 1
        steps = tuple(UPLOAD_REJECT_BACKOFF) or (300,)
        wait = steps[min(count, len(steps)) - 1]
        _upload_rejects[entry_id] = (count, time.monotonic() + wait)
        return count


def backoff_active(entry_id):
    with _upload_rejects_lock:
        entry = _upload_rejects.get(entry_id)
        return bool(entry) and time.monotonic() < entry[1]


def clear_rejections(entry_id):
    with _upload_rejects_lock:
        _upload_rejects.pop(entry_id, None)
