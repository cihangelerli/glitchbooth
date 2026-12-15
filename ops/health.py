"""The health monitor, its heartbeats, the forced exit and the previous fault.

Moved from server.py unchanged (function bodies identical, names unchanged).
"""

import faulthandler
import json
import logging
import os
import socket
import threading
import time
import urllib.request

import state as shared_state
from config.paths import FAULT_RECORD_PATH
from ops.logging_setup import _log_state, log_throttled, shutdown_logging
from ops.shutdown import (
    SHUTDOWN_JOIN_BUDGET,
    _record_fault,
    pending_power_action,
    request_shutdown,
)
from state import ACTIVE_SESSION, CRITICAL_WORKERS, SHUTDOWN_EVENT, mode_lock

logger = logging.getLogger("glitchbooth.ops.health")

HEALTH_CHECK_INTERVAL = 1.0  # seconds between health checks
LOOP_HEARTBEAT_MAX_AGE = (
    10.0  # the core loop has not completed a pass for this long = hung
)
CAMERA_HEARTBEAT_MAX_AGE = (
    15.0  # the camera thread is stuck (a read that never returns)
)
DISPLAY_HEARTBEAT_MAX_AGE = 15.0  # the screen loop is stuck
PRINT_STUCK_SECONDS = 120.0  # one print job running this long = stuck printer
FAULT_WAIT_FOR_LIVE = (
    30.0  # a visitor's session is not interrupted for a thread problem
)
#                             unless the problem lasts this long
HARD_EXIT_GRACE = (
    15.0  # after a fault request the process is ended from here if it is still up
)
#                        (must be longer than SHUTDOWN_JOIN_BUDGET, or it cuts the orderly shutdown short)
LOOP_FAULT_LIMIT = (
    30  # consecutive failed passes of the core loop before the booth restarts
)
WEB_SELF_CHECK_ENABLED = (
    True  # the monitor asks the booth's own web server /ping now and then
)
WEB_SELF_CHECK_INTERVAL = 10.0
WEB_SELF_CHECK_FAILURES = 3  # misses in a row that count as a fault
WEB_SELF_CHECK_URL = "http://127.0.0.1:5000/ping"

for _name, _ok in (
    ("SHUTDOWN_JOIN_BUDGET", SHUTDOWN_JOIN_BUDGET > 0),
    ("HEALTH_CHECK_INTERVAL", HEALTH_CHECK_INTERVAL >= 0.1),
    ("LOOP_HEARTBEAT_MAX_AGE", LOOP_HEARTBEAT_MAX_AGE > 0),
    ("CAMERA_HEARTBEAT_MAX_AGE", CAMERA_HEARTBEAT_MAX_AGE > 0),
    ("DISPLAY_HEARTBEAT_MAX_AGE", DISPLAY_HEARTBEAT_MAX_AGE > 0),
    ("PRINT_STUCK_SECONDS", PRINT_STUCK_SECONDS > 0),
    ("LOOP_FAULT_LIMIT", LOOP_FAULT_LIMIT >= 1),
    ("HARD_EXIT_GRACE", HARD_EXIT_GRACE > SHUTDOWN_JOIN_BUDGET),
    ("WEB_SELF_CHECK_INTERVAL", WEB_SELF_CHECK_INTERVAL >= 1),
    ("WEB_SELF_CHECK_FAILURES", WEB_SELF_CHECK_FAILURES >= 1),
):
    if not _ok:
        logger.warning(
            "[CONFIG] %s is outside what the lifecycle code can use; the code treats it as the nearest usable value",
            _name,
        )


def _load_previous_fault():
    try:
        with open(FAULT_RECORD_PATH, "r", encoding="utf-8") as f:
            shared_state.PREVIOUS_FAULT = json.load(f)
    except FileNotFoundError:
        return
    except Exception:
        logger.exception("[HEALTH] Could not read %s", FAULT_RECORD_PATH)
        return
    logger.warning(
        "[HEALTH] An earlier run ended with a fault at %s: %s (%s)",
        shared_state.PREVIOUS_FAULT.get("time"),
        shared_state.PREVIOUS_FAULT.get("reason"),
        shared_state.PREVIOUS_FAULT.get("detail"),
    )


def sd_notify(message):
    # Tells systemd something (here: WATCHDOG=1) without any library. False outside systemd.
    path = os.environ.get("NOTIFY_SOCKET")
    if not path:
        return False
    if path.startswith("@"):
        path = "\0" + path[1:]
    with socket.socket(socket.AF_UNIX, socket.SOCK_DGRAM) as s:
        s.settimeout(1.0)
        s.connect(path)
        s.sendall(message.encode())
    return True


class FaultCounter:
    # Consecutive failed passes of a loop. A success resets it.
    def __init__(self, limit):
        self.limit, self.count = max(1, int(limit)), 0

    def ok(self):
        self.count = 0

    def fault(self):
        self.count += 1
        return self.count >= self.limit


def _hard_exit(code):
    # Last resort, used when the main thread did not get out after a fault request.
    logger.critical(
        "[HEALTH] The shutdown did not complete; ending the process with code %d", code
    )
    _record_fault(
        shared_state.SHUTDOWN_REASON or "fault",
        shared_state.SHUTDOWN_DETAIL or "shutdown did not complete",
    )
    try:
        fault_file = _log_state.get("fault_file")
        if fault_file is not None:
            fault_file.write(
                "\n--- thread dump taken by the health monitor before a forced exit ---\n"
            )
            fault_file.flush()
            faulthandler.dump_traceback(file=fault_file, all_threads=True)
            fault_file.flush()
    except Exception:
        pass
    try:
        shutdown_logging()
    except Exception:
        pass
    os._exit(code)


def booth_is_live():
    with mode_lock:
        return ACTIVE_SESSION["mode"] == "live"


class HealthMonitor(threading.Thread):
    # Once a second: are the critical threads alive, are the loops still ticking? A problem
    # requests a shutdown with a failure code, so systemd restarts the kiosk. A visitor's
    # session is not interrupted for a thread problem unless it lasts FAULT_WAIT_FOR_LIVE.

    def __init__(self, notify=None, hard_exit=_hard_exit, clock=time.monotonic):
        super().__init__(name="HealthMonitor", daemon=True)
        self.notify, self.hard_exit, self.clock = notify, hard_exit, clock
        self._first_problem = None
        self._fault_requested_at = None
        self._web_misses = 0
        self._last_web_check = clock()
        self._t_created = clock()

    def _critical_threads(self):
        threads = list(CRITICAL_WORKERS)
        if shared_state.CAMERA_THREAD is not None:
            threads.append(shared_state.CAMERA_THREAD)
        return threads

    def _heartbeats(self):
        beats = {}
        if shared_state.LOOP_HEARTBEAT is not None:
            beats["core loop"] = (
                shared_state.LOOP_HEARTBEAT,
                LOOP_HEARTBEAT_MAX_AGE,
                "has not completed a pass for",
            )
        if shared_state.CAMERA_HEARTBEAT is not None:
            beats["camera thread"] = (
                shared_state.CAMERA_HEARTBEAT,
                CAMERA_HEARTBEAT_MAX_AGE,
                "has not reported for",
            )
        if shared_state.DISPLAY_HEARTBEAT is not None:
            beats["display loop"] = (
                shared_state.DISPLAY_HEARTBEAT,
                DISPLAY_HEARTBEAT_MAX_AGE,
                "has not drawn a frame for",
            )
        started = shared_state.PRINT_JOB_STARTED
        if started is not None:
            beats["print job"] = (started, PRINT_STUCK_SECONDS, "has been running for")
        return beats

    def _web_check(self, now):
        if not WEB_SELF_CHECK_ENABLED or now - self._t_created < 30.0:
            return None
        if now - self._last_web_check < max(1.0, WEB_SELF_CHECK_INTERVAL):
            return None
        self._last_web_check = now
        try:
            with urllib.request.urlopen(WEB_SELF_CHECK_URL, timeout=2.0) as response:
                ok = response.status == 200
        except Exception:
            ok = False
        self._web_misses = 0 if ok else self._web_misses + 1
        if self._web_misses >= max(1, WEB_SELF_CHECK_FAILURES):
            return f"the web server did not answer {self._web_misses} checks in a row"
        return None

    def problem(self):
        for t in self._critical_threads():
            if not t.is_alive():
                return f"thread {t.name} is not running"
        now = self.clock()
        for name, (last, max_age, text) in self._heartbeats().items():
            if now - last > max_age:
                return f"{name} {text} {now - last:.0f} s"
        return self._web_check(now)

    def check_once(self):
        if SHUTDOWN_EVENT.is_set():
            if (
                self._fault_requested_at
                and self.clock() - self._fault_requested_at > max(1.0, HARD_EXIT_GRACE)
            ):
                self.hard_exit(shared_state.EXIT_CODE or 1)
            return
        if pending_power_action():
            return  # a power action is on its way; threads may legitimately be stopping
        problem = self.problem()
        if problem is None:
            self._first_problem = None
            if self.notify:
                try:
                    self.notify()
                except Exception:
                    log_throttled(
                        logger,
                        logging.WARNING,
                        "sd-notify",
                        600.0,
                        "[HEALTH] Could not notify systemd",
                        exc_info=True,
                    )
            return
        now = self.clock()
        if self._first_problem is None:
            self._first_problem = now
            logger.critical("[HEALTH] %s", problem)
        if booth_is_live() or now - self._first_problem >= FAULT_WAIT_FOR_LIVE:
            self._fault_requested_at = now
            logger.critical("[HEALTH] Restarting the booth: %s", problem)
            request_shutdown("fault", 1, problem)

    def run(self):
        while True:
            try:
                self.check_once()
            except Exception:
                log_throttled(
                    logger,
                    logging.ERROR,
                    "health-monitor-fault",
                    60.0,
                    "[HEALTH] The health monitor itself failed",
                    exc_info=True,
                )
            time.sleep(max(0.1, HEALTH_CHECK_INTERVAL))


def heartbeat_report():
    """Ages in seconds of the four heartbeats the health monitor watches (/api/health).

    age_s is None while a heartbeat has not started: the screen has not drawn yet (or no
    screen is attached, as in a standalone run), or no print job is running. For
    print_job the age is how long the current job has been running, so None is the
    normal idle state there.
    """
    now = time.monotonic()
    rows = (
        ("core_loop", shared_state.LOOP_HEARTBEAT, LOOP_HEARTBEAT_MAX_AGE),
        ("camera_thread", shared_state.CAMERA_HEARTBEAT, CAMERA_HEARTBEAT_MAX_AGE),
        ("display_loop", shared_state.DISPLAY_HEARTBEAT, DISPLAY_HEARTBEAT_MAX_AGE),
        ("print_job", shared_state.PRINT_JOB_STARTED, PRINT_STUCK_SECONDS),
    )
    return {
        name: {
            "age_s": None if last is None else round(now - last, 2),
            "max_s": max_age,
        }
        for name, last, max_age in rows
    }
