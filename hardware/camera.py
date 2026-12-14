import logging
import time

import cv2

import state as shared_state
from config.settings import CAMERA_REFRESH_INTERVAL, CAMERA_STALE_TIMEOUT
from ops.logging_setup import log_throttled
from state import LATEST_CAMERA_FRAME, SHUTDOWN_EVENT, cam_raw_lock, hw_state_lock
from tuning import CAMERA_FPS, FRAME_H, FRAME_W

logger = logging.getLogger("glitchbooth.hardware.camera")

last_good_camera = time.time()
camera_started_at = time.time()
CAMERA_FRESH_MAX_AGE = 5.0  # an older camera frame counts as "camera not working"


def camera_is_fresh():
    with hw_state_lock:
        age = time.time() - shared_state.last_frame_time
    return age <= CAMERA_FRESH_MAX_AGE, age


def open_camera():
    for index in [0, 1, 2]:
        cap = None
        try:
            cap = cv2.VideoCapture(index, cv2.CAP_V4L2)
            if cap.isOpened():
                ret, frame = cap.read()
                if ret and frame is not None:
                    cap.set(cv2.CAP_PROP_FRAME_WIDTH, FRAME_W)
                    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, FRAME_H)
                    cap.set(cv2.CAP_PROP_FPS, CAMERA_FPS)
                    cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
                    # --- TRACK HARDWARE NEGOTIATION ---
                    actual_w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
                    actual_h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
                    actual_fps = cap.get(cv2.CAP_PROP_FPS)
                    logger.info(
                        "SUCCESS: V4L2 pipeline pinned to index %s | Requested %sx%s, Negotiated %sx%s, at %s FPS",
                        index,
                        FRAME_W,
                        FRAME_H,
                        actual_w,
                        actual_h,
                        actual_fps,
                    )
                    return cap
            cap.release()
        except Exception:
            # Whatever went wrong, the half-opened device must not stay open.
            log_throttled(
                logger,
                logging.ERROR,
                "camera-open-fault",
                30.0,
                "[CAMERA] Opening the camera at index %s raised an error",
                index,
                exc_info=True,
            )
            if cap is not None:
                try:
                    cap.release()
                except Exception:
                    pass
    log_throttled(
        logger,
        logging.ERROR,
        "camera-open",
        30.0,
        "[CAMERA] Could not open a camera on V4L2 indexes 0-2 (acquisition failed)",
    )
    return None


def camera_io_worker():
    # The camera thread. Whatever happens, the camera is released when it ends.
    cap = None
    try:
        cap = open_camera()
        cap = _camera_loop(cap)
    except Exception:
        logger.exception("[CAMERA] Camera worker died unexpectedly")
    finally:
        if cap is not None:
            try:
                cap.release()
            except Exception:
                pass
        logger.info("[SHUTDOWN] Camera worker ended; the camera is released.")


def _camera_loop(cap):
    # Returns the camera that is open when the loop ends (or None).
    global last_good_camera, camera_started_at
    global LATEST_CAMERA_FRAME
    consecutive_failures = 0
    camera_down_since = None

    while not SHUTDOWN_EVENT.is_set():
        shared_state.CAMERA_HEARTBEAT = time.monotonic()
        try:
            if cap is None or not cap.isOpened():
                if camera_down_since is None:
                    camera_down_since = time.monotonic()
                elif time.monotonic() - camera_down_since > 30:
                    log_throttled(
                        logger,
                        logging.CRITICAL,
                        "camera-down",
                        60.0,
                        "[CAMERA] Still no camera after %.0f s; the booth cannot take photos",
                        time.monotonic() - camera_down_since,
                    )
                if SHUTDOWN_EVENT.wait(2):
                    break
                cap = open_camera()
                continue
            camera_down_since = None
            ret, frame = cap.read()

            if ret and frame is not None:
                consecutive_failures = 0
                with hw_state_lock:
                    shared_state.camera_fail_count = 0
                    shared_state.last_frame_time = time.time()
                with cam_raw_lock:
                    if frame.shape == LATEST_CAMERA_FRAME.shape:
                        LATEST_CAMERA_FRAME[:] = frame
                    else:
                        log_throttled(
                            logger,
                            logging.WARNING,
                            "camera-resolution",
                            60.0,
                            "[CAMERA] Resolution mismatch: expected %s, got %s. Resizing.",
                            LATEST_CAMERA_FRAME.shape,
                            frame.shape,
                        )
                        cv2.resize(frame, (FRAME_W, FRAME_H), dst=LATEST_CAMERA_FRAME)
                last_good_camera = time.time()
            else:
                consecutive_failures += 1
                with hw_state_lock:
                    shared_state.camera_fail_count += 1
                log_throttled(
                    logger,
                    logging.WARNING,
                    "camera-read",
                    5.0,
                    "[CAMERA] Frame read failed (%d consecutive)",
                    consecutive_failures,
                )
                time.sleep(0.01)
            now = time.time()
            if (
                (consecutive_failures > 15)
                or (now - last_good_camera > CAMERA_STALE_TIMEOUT)
                or (now - camera_started_at > CAMERA_REFRESH_INTERVAL)
            ):
                if consecutive_failures > 15:
                    reset_reason = "%d consecutive read failures" % consecutive_failures
                    reset_level = logging.WARNING
                elif now - last_good_camera > CAMERA_STALE_TIMEOUT:
                    reset_reason = "no good frame for %.1f s" % (now - last_good_camera)
                    reset_level = logging.WARNING
                else:
                    reset_reason = "scheduled refresh"
                    reset_level = logging.INFO
                logger.log(
                    reset_level, "[CAMERA] Resetting the camera: %s", reset_reason
                )
                if cap is not None:
                    try:
                        cap.release()
                    except Exception:
                        pass
                    cap = None
                SHUTDOWN_EVENT.wait(0.3)
                cap = open_camera()
                consecutive_failures = 0
                last_good_camera = time.time()
                camera_started_at = time.time()
        except Exception:
            log_throttled(
                logger,
                logging.ERROR,
                "camera-worker-fault",
                10.0,
                "[CAMERA] Camera worker exception",
                exc_info=True,
            )
            SHUTDOWN_EVENT.wait(1)
    return cap
