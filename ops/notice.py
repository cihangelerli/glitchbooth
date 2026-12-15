"""Session notices: the short text the booth screen and the web page show to visitors.

Moved from server.py unchanged (function bodies identical, names unchanged).
A notice is two fields of the shared session dict (ACTIVE_SESSION["notice"] and
["notice_until"]). Callers that already hold mode_lock use the *_locked helpers,
everyone else uses set_notice(). current_notice() also reads the power action and the
camera state (moved here from server.py in S7, together with MSG_CAMERA).
"""

import time

from hardware.camera import camera_is_fresh
from ops.power import POWER_ACTION_MESSAGES
from ops.shutdown import pending_power_action
from state import ACTIVE_SESSION, mode_lock


MSG_CAMERA = "GLITCH BOOTH KÜÇÜK BİR GLITCH YAŞADI :( LÜTFEN TEKRAR DENEYİN!"


def _set_notice_locked(text, seconds=None):
    ACTIVE_SESSION["notice"] = text
    ACTIVE_SESSION["notice_until"] = (time.monotonic() + seconds) if seconds else None


def _notice_locked():
    until = ACTIVE_SESSION["notice_until"]
    if until is not None and time.monotonic() >= until:
        ACTIVE_SESSION["notice"] = ""
        ACTIVE_SESSION["notice_until"] = None
    return ACTIVE_SESSION["notice"]


def set_notice(text, seconds=None):
    with mode_lock:
        _set_notice_locked(text, seconds)


def current_notice():
    # The notice shown to visitors: a timed session notice, else a power action in progress,
    # else (in live mode) the camera message while the camera has no fresh picture.
    with mode_lock:
        text = _notice_locked()
        live = ACTIVE_SESSION["mode"] == "live"
    if text:
        return text
    action = pending_power_action()
    if action:
        return POWER_ACTION_MESSAGES.get(action, "")
    if live and not camera_is_fresh()[0]:
        return MSG_CAMERA
    return ""
