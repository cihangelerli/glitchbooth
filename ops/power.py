"""sudo systemctl helpers, the power command runner and the service unit check.

Moved from server.py unchanged (function bodies identical, names unchanged).
"""

import logging
import subprocess
import time

from ops.shutdown import SERVICE_UNIT_NAME, cancel_power_action
from state import SHUTDOWN_EVENT

logger = logging.getLogger("glitchbooth.ops.power")

POWER_ACTION_CANCEL_SECONDS = (
    30.0  # a power action that systemd has not carried out by then is cancelled
)
POWER_ACTION_MESSAGES = {
    # Shown on the kiosk screen (and in /state) while a power action is on its way.
    "poweroff": "SİSTEM KAPATILIYOR...",
    "reboot": "SİSTEM YENİDEN BAŞLATILIYOR...",
    "service_disabled": "SERVİS DEVRE DIŞI, KONSOLA DÖNÜLÜYOR...",
}


def _sudo_systemctl(*args, timeout=15):
    return subprocess.run(
        ["sudo", "-n", "systemctl", *args],
        check=False,
        timeout=timeout,
        capture_output=True,
        text=True,
    )


def _sudo_allowed(*args):
    # Asks sudo (without running anything) whether this exact command is allowed without a
    # password. Returns (allowed, detail).
    try:
        result = subprocess.run(
            ["sudo", "-n", "-l", "systemctl", *args],
            check=False,
            timeout=5,
            capture_output=True,
            text=True,
        )
        return result.returncode == 0, (result.stderr or result.stdout).strip()[:160]
    except Exception as exc:
        return False, f"{type(exc).__name__}: {exc}"


def _undo_power_change(undo_args):
    # Runs the undo command of a power action that did not happen (for "restart with service
    # disabled": enable the service again). WARNING when it worked, CRITICAL when it did not.
    if not undo_args:
        return
    cmd = " ".join(undo_args)
    try:
        undone = _sudo_systemctl(*undo_args)
    except Exception:
        logger.critical(
            "[POWER] Could NOT undo the earlier change: run 'sudo systemctl %s' by hand",
            cmd,
            exc_info=True,
        )
        return
    if undone.returncode == 0:
        logger.warning("[POWER] Undid the earlier change with 'systemctl %s'", cmd)
    else:
        logger.critical(
            "[POWER] Could NOT undo the earlier change ('systemctl %s' exit %d): run it by hand",
            cmd,
            undone.returncode,
        )


def _run_power_command(args, undo_args=None):
    # Runs after the HTTP response has gone out. systemd then stops the booth with SIGTERM; the
    # announced action only tells /state and the shutdown which kind of stop it is.
    time.sleep(0.5)
    try:
        result = _sudo_systemctl(*args)
        failed = result.returncode != 0
        detail = (result.stderr or result.stdout).strip()[:200]
    except Exception as exc:
        failed, detail = True, f"{type(exc).__name__}: {exc}"
    if failed:
        logger.error("[POWER] 'systemctl %s' failed: %s", " ".join(args), detail)
        _undo_power_change(undo_args)
        cancel_power_action(f"systemctl {' '.join(args)} failed")
        return
    if not SHUTDOWN_EVENT.wait(POWER_ACTION_CANCEL_SECONDS):
        logger.critical(
            "[POWER] 'systemctl %s' was accepted but systemd has not stopped the booth after %.0f s",
            " ".join(args),
            POWER_ACTION_CANCEL_SECONDS,
        )
        # The booth is still running: the service must not stay disabled, or the next start
        # would come up without the kiosk.
        _undo_power_change(undo_args)
        cancel_power_action("systemd did not stop the booth in time")


def check_service_unit():
    # One WARNING at start if the unit that the power routes address does not exist.
    try:
        result = subprocess.run(
            ["systemctl", "cat", SERVICE_UNIT_NAME],
            check=False,
            timeout=5,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.PIPE,
        )
        if result.returncode != 0:
            logger.warning(
                "[CONFIG] systemd has no unit called %s (%s); the 'service disabled' action will fail",
                SERVICE_UNIT_NAME,
                result.stderr.decode("utf-8", "replace").strip()[:120],
            )
    except Exception as exc:
        logger.warning(
            "[CONFIG] Could not check the systemd unit %s: %s", SERVICE_UNIT_NAME, exc
        )
