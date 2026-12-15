"""Record a short lossless clip of the booth camera for the realistic test scene.

Used by `tools/baseline.py digest|timing --scene real` (OPT0). Mirrors the booth's own
camera path in `hardware/camera.py`: V4L2 indexes 0-2, one read before the properties
are set, then width, height, fps and buffer size 1, and the same resize when the
camera returns another size. Frames are stored as the effects see them: BGR uint8,
before any effect.

Run on the Pi with the booth service STOPPED (the camera can be opened only once):

    sudo systemctl stop glitchbooth.service
    .venv/bin/python tools/record_scene.py --seconds 8

Output (never inside the repo): ~/glitchbooth-scenes/real_frames.npy and a contact
sheet PNG. The clip shows a person: it stays out of git, iCloud and Time Machine.
"""

import argparse
import hashlib
import sys
import time
from pathlib import Path

import cv2
import numpy as np

ROOT_DIR = Path(__file__).resolve().parent.parent
if (ROOT_DIR / "tuning.py").exists():
    sys.path.insert(0, str(ROOT_DIR))
    from tuning import CAMERA_FPS, FRAME_H, FRAME_W
else:  # a copy outside the repo: the values of tuning.py when this was written
    CAMERA_FPS, FRAME_H, FRAME_W = 15, 480, 640
    print("note: tuning.py not found, using 640x480 at 15 fps")


def open_camera():
    for index in (0, 1, 2):
        cap = cv2.VideoCapture(index, cv2.CAP_V4L2)
        if cap.isOpened():
            ret, frame = cap.read()
            if ret and frame is not None:
                cap.set(cv2.CAP_PROP_FRAME_WIDTH, FRAME_W)
                cap.set(cv2.CAP_PROP_FRAME_HEIGHT, FRAME_H)
                cap.set(cv2.CAP_PROP_FPS, CAMERA_FPS)
                cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
                print(
                    "camera index %d: negotiated %dx%d at %s fps"
                    % (
                        index,
                        int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)),
                        int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT)),
                        cap.get(cv2.CAP_PROP_FPS),
                    )
                )
                return cap
        cap.release()
    return None


def read_one(cap):
    ret, frame = cap.read()
    if not (ret and frame is not None):
        return None
    if frame.shape != (FRAME_H, FRAME_W, 3):  # the booth resizes the same way
        frame = cv2.resize(frame, (FRAME_W, FRAME_H))
    return frame


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--seconds", type=float, default=8.0)
    ap.add_argument("--countdown", type=int, default=8)
    ap.add_argument("--out", default="~/glitchbooth-scenes/real_frames.npy")
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args()
    out = Path(args.out).expanduser().resolve()
    if (ROOT_DIR / "tuning.py").exists() and ROOT_DIR in out.parents:
        sys.exit("refusing to write inside the repo (the clip stays out of git)")
    if out.exists() and not args.force:
        sys.exit("refusing to overwrite %s (use --force)" % out)
    out.parent.mkdir(parents=True, exist_ok=True)

    cap = open_camera()
    if cap is None:
        sys.exit("no camera could be opened (is the booth service stopped?)")
    n = int(round(args.seconds * CAMERA_FPS))
    clip = np.empty((n, FRAME_H, FRAME_W, 3), np.uint8)
    stamps, fails = [], 0
    try:
        for _ in range(30):  # about 2 s for exposure and white balance to settle
            read_one(cap)
        for s in range(args.countdown, 0, -1):
            print("recording starts in %d s: get in position" % s, flush=True)
            t_end = time.monotonic() + 1.0
            while time.monotonic() < t_end:
                read_one(cap)  # keep the camera buffer fresh
        print("RECORDING %.1f s (%d frames): move naturally" % (args.seconds, n))
        got = 0
        while got < n:
            frame = read_one(cap)
            if frame is None:
                fails += 1
                if fails > 50:
                    sys.exit("too many failed reads, nothing saved")
                continue
            clip[got] = frame
            stamps.append(time.monotonic())
            got += 1
    finally:
        cap.release()
    np.save(out, clip)
    gaps = np.diff(stamps) * 1000.0
    means = [float(f.mean()) for f in clip]
    print("saved %s  shape %s  %.1f MB" % (out, clip.shape, clip.nbytes / 1e6))
    print(
        "frame gaps ms: mean %.1f  max %.1f  failed reads %d"
        % (gaps.mean(), gaps.max(), fails)
    )
    print("mean brightness per frame: min %.0f  max %.0f" % (min(means), max(means)))
    rows = ((0, n // 5, 2 * n // 5), (3 * n // 5, 4 * n // 5, n - 1))
    sheet = np.vstack(
        [np.hstack([cv2.resize(clip[i], (320, 240)) for i in row]) for row in rows]
    )
    cv2.imwrite(str(out.with_name(out.stem + "_contact.png")), sheet)
    print("sha256 of the frames (first 16):", hashlib.sha256(clip).hexdigest()[:16])


if __name__ == "__main__":
    main()
