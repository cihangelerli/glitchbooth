"""Changes to the active kiosk session.

Moved from server.py unchanged (S8).
"""

import logging
import time

import state as shared_state
from ops.notice import _set_notice_locked
from state import ACTIVE_SESSION, mode_lock
from tuning import CAPTURE_LOCK_SECONDS, POSE_COUNTDOWN_SECONDS

logger = logging.getLogger("glitchbooth.booth.session")


# SESSION STATE HELPERS
# ==================================================
# Everything that changes the active session from a worker thread goes through
# session_update(), which ignores updates for a session that is no longer the active one.
# Everything that returns the booth to the live view goes through reset_to_live().


def session_update(session_id, **fields):
    with mode_lock:
        if ACTIVE_SESSION["session_id"] != session_id:
            return False
        ACTIVE_SESSION.update(fields)
        return True


def reset_to_live(reason, expected_session_id=None, only_if_mode=None):
    # The single way back to the live view (button, review timeout, camera problem, web).
    with mode_lock:
        if only_if_mode is not None and ACTIVE_SESSION["mode"] not in only_if_mode:
            return False
        if (
            expected_session_id is not None
            and ACTIVE_SESSION["session_id"] != expected_session_id
        ):
            return False
        previous_session = ACTIVE_SESSION["session_id"]
        ACTIVE_SESSION.update(
            mode="live",
            session_id=None,
            upload_status="IDLE",
            print_state="idle",
            countdown_remaining=POSE_COUNTDOWN_SECONDS,
            latest_since=0.0,
        )
        _set_notice_locked("", None)
        shared_state.capture_lock_until = time.time() + CAPTURE_LOCK_SECONDS
    logger.info(
        "[STATE ENGINE] Returning to the live view (%s). Cleared session %s.",
        reason,
        previous_session,
    )
    return True
