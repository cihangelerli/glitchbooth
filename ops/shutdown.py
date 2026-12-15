"""Shutdown ownership, signals, the fault record and the login prompt rescue.

Moved from server.py unchanged (function bodies identical, names unchanged).
The pending power action lives here because it shares _shutdown_lock with
request_shutdown() and the signal handler reads it.
"""

import json
import logging
import signal
import subprocess
import threading
import time

import state as shared_state
import telemetry
from config.paths import FAULT_RECORD_PATH
from config.settings import TELEMETRY_ENABLED
from ops.fsutil import atomic_write_bytes
from ops.logging_setup import shutdown_logging
from state import SHUTDOWN_EVENT

logger = logging.getLogger("glitchbooth.ops.shutdown")

# Only the OWNER of the process (the display, or the standalone entry point at the bottom of
# server.py) installs the signal handlers and runs the shutdown sequence, and it does so once.
# Everything else only REQUESTS a shutdown with request_shutdown(). A request with reason
# "fault" makes the process exit with code 1, so systemd (Restart=on-failure) restarts the
# kiosk; every other reason exits with code 0.

# LIFECYCLE TUNABLES
SHUTDOWN_JOIN_BUDGET = 10.0  # seconds all workers together get to finish at shutdown
SERVICE_UNIT_NAME = "glitchbooth.service"
# Reasons after which the console is handed back to a login prompt. A fault exits with a
# failure code and systemd restarts the kiosk within seconds, so the console stays as it is.
RESCUE_REASONS = ("exit_to_terminal", "signal")
_shutdown_lock = threading.Lock()
PENDING_POWER_ACTION = None  # "poweroff" | "reboot" | "service_disabled"
_signal_received = None
_sequence_done = False
_sequence_lock = threading.Lock()


def request_shutdown(reason, exit_code=0, detail=""):
    # Callable from any thread, any number of times. The first reason wins.
    with _shutdown_lock:
        if shared_state.SHUTDOWN_REASON is None:  # the first request wins
            (
                shared_state.SHUTDOWN_REASON,
                shared_state.SHUTDOWN_DETAIL,
                shared_state.EXIT_CODE,
            ) = (reason, detail, exit_code)
    SHUTDOWN_EVENT.set()


def announce_power_action(action):
    # A web route is about to ask systemd for a power action. This does NOT stop anything: the
    # shutdown starts when systemd's SIGTERM arrives. It only tells /state, the health monitor
    # and the exit path which kind of shutdown is coming. Returns False if one is already announced.
    global PENDING_POWER_ACTION
    with _shutdown_lock:
        if PENDING_POWER_ACTION is not None:
            return False
        PENDING_POWER_ACTION = action
        return True


def cancel_power_action(why):
    global PENDING_POWER_ACTION
    with _shutdown_lock:
        was, PENDING_POWER_ACTION = PENDING_POWER_ACTION, None
    if was:
        logger.error(
            "[POWER] %s did not happen (%s); the booth carries on normally", was, why
        )


def pending_power_action():
    with _shutdown_lock:
        return PENDING_POWER_ACTION


def _on_signal(signum, frame):
    # Only sets flags: no logging, no locks held for long, no sleeping, no sys.exit inside a
    # signal handler (it could unwind into the middle of anything).
    global _signal_received
    _signal_received = signum
    request_shutdown(PENDING_POWER_ACTION or "signal", 0)


def install_signal_handlers():
    # Called once by the owner of the process, from the main thread.
    if threading.current_thread() is not threading.main_thread():
        raise RuntimeError("signal handlers can only be installed from the main thread")
    signal.signal(signal.SIGINT, _on_signal)
    signal.signal(signal.SIGTERM, _on_signal)


def _record_fault(reason, detail):
    # The next run reads this to say why the booth restarted by itself.
    try:
        data = json.dumps(
            {
                "time": time.strftime("%Y-%m-%d %H:%M:%S"),
                "reason": reason,
                "detail": detail,
            }
        ).encode("utf-8")
        atomic_write_bytes(FAULT_RECORD_PATH, data, fsync=True)
    except Exception:
        logger.exception("[HEALTH] Could not write %s", FAULT_RECORD_PATH)


def _restart_pending():
    # True while systemd is restarting this very service ("systemctl restart"). The booth is
    # about to start again, so it must not start the login prompt now: that start job conflicts
    # with the pending start of the booth and cancels it ("Job for glitchbooth.service
    # canceled", and the screen stays at the login prompt). A plain "systemctl stop" is not a
    # restart: its job type is "stop", and the login prompt is wanted then.
    try:
        listing = subprocess.run(
            ["systemctl", "list-jobs", "--no-legend", "--no-pager"],
            check=False,
            timeout=5,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
        ).stdout.decode("utf-8", "replace")
    except Exception as exc:
        logger.warning(
            "[SHUTDOWN TTY RESCUE] Could not ask systemd for pending jobs: %s", exc
        )
        return False
    for line in listing.splitlines():
        fields = line.split()
        if len(fields) >= 3 and fields[1] == SERVICE_UNIT_NAME:
            if "restart" in fields[2]:
                return True
    return False


def _terminal_rescue():
    # Hands the console back to a login prompt (the unit has Conflicts=getty@tty1.service, so
    # nothing else starts it). Every command is non-interactive and has a timeout. While
    # systemd is restarting the booth the login prompt is NOT started (see _restart_pending).
    restarting = _restart_pending()
    if restarting:
        logger.info(
            "[SHUTDOWN TTY RESCUE] systemd is restarting the booth: no login prompt is started"
        )
    else:
        logger.info(
            "[SHUTDOWN TTY RESCUE] Resetting console input streams and starting a login prompt on tty1"
        )
    for argv in (
        ["stty", "sane"],
        ["sudo", "-n", "kbd_mode", "-a"],
        ["sudo", "-n", "systemctl", "start", "getty@tty1.service"],
        ["sudo", "-n", "chvt", "1"],
    ):
        if restarting and "getty@tty1.service" in argv:
            continue
        try:
            result = subprocess.run(
                argv,
                check=False,
                timeout=5,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.PIPE,
            )
            if result.returncode != 0:
                logger.warning(
                    "[SHUTDOWN TTY RESCUE] %s returned %d: %s",
                    " ".join(argv),
                    result.returncode,
                    result.stderr.decode("utf-8", "replace").strip()[:200],
                )
        except Exception as exc:
            logger.warning("[SHUTDOWN TTY RESCUE] %s failed: %s", " ".join(argv), exc)


def join_threads(threads, total_timeout):
    # One shared deadline for all of them. Returns the names of the threads still alive.
    deadline = time.monotonic() + total_timeout
    for t in threads:
        t.join(max(0.0, deadline - time.monotonic()))
    return [t.name for t in threads if t.is_alive()]


def _threads_named(*names, prefixes=()):
    me = threading.current_thread()
    return [
        t
        for t in threading.enumerate()
        if t is not me and (t.name in names or t.name.startswith(tuple(prefixes)))
    ]


def _shutdown_steps():
    def join_step(label, selector, before=None):
        def step(left):
            if before is not None:
                before()
            alive = join_threads(selector(), left)
            if alive:
                logger.warning(
                    "[SHUTDOWN] Still running after the wait (%s): %s",
                    label,
                    ", ".join(alive),
                )

        return label, step

    def telemetry_request():
        if TELEMETRY_ENABLED:
            try:
                telemetry.request_shutdown()
            except Exception as exc:
                logger.warning(
                    "[SHUTDOWN] Failed to request the telemetry shutdown: %s", exc
                )

    # Order matters: the core loop stops first (no new captures); a capture that is being stored
    # finishes (it also queues its telemetry record); only then is telemetry told to flush; a
    # running print finishes; uploads come last because the ledger keeps whatever is unfinished.
    return [
        join_step(
            "core loop and camera",
            lambda: _threads_named("BackgroundLoop", "CameraThread"),
        ),
        join_step(
            "capture storage and clean uploads",
            lambda: _threads_named(prefixes=("CaptureStorage-", "CleanUpload")),
        ),
        join_step(
            "telemetry",
            lambda: _threads_named(
                "TelemetryQueueConsumer", "TelemetryCloudSyncWorker", "TelemetryWorker"
            ),
            before=telemetry_request,
        ),
        join_step("printing", lambda: _threads_named("PrintWorker")),
        join_step("uploads", lambda: _threads_named("UploadWorker", "IdleSyncWorker")),
    ]


def run_shutdown_sequence(budget=None):
    # Runs once (a second call returns at once). Returns the process exit code.
    global _sequence_done
    with _sequence_lock:
        if _sequence_done:
            return shared_state.EXIT_CODE
        _sequence_done = True
    budget = SHUTDOWN_JOIN_BUDGET if budget is None else budget
    started = time.monotonic()
    logger.info(
        "[SHUTDOWN] Reason: %s%s%s",
        shared_state.SHUTDOWN_REASON or "unknown",
        f" (signal {_signal_received})" if _signal_received else "",
        f" - {shared_state.SHUTDOWN_DETAIL}" if shared_state.SHUTDOWN_DETAIL else "",
    )
    if shared_state.SHUTDOWN_REASON == "fault":
        _record_fault(shared_state.SHUTDOWN_REASON, shared_state.SHUTDOWN_DETAIL)
    for label, step in _shutdown_steps():
        left = budget - (time.monotonic() - started)
        try:
            step(max(0.2, left))
        except Exception:
            logger.exception("[SHUTDOWN] Step '%s' failed", label)
    if shared_state.SHUTDOWN_REASON in RESCUE_REASONS:
        try:
            _terminal_rescue()
        except Exception:
            logger.exception("[SHUTDOWN TTY RESCUE] Terminal rescue routine failed")
    else:
        logger.info(
            "[SHUTDOWN] No terminal rescue needed for reason '%s'",
            shared_state.SHUTDOWN_REASON,
        )
    logger.info(
        "[SYSTEM EXIT] Teardown complete in %.1f s, exit code %d",
        time.monotonic() - started,
        shared_state.EXIT_CODE,
    )
    shutdown_logging()
    return shared_state.EXIT_CODE
