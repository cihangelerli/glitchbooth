# OPT0: realistic test scenes for the baseline tool (and the clip recorder)

> Plan v6. One file per stage; tracked in git. Writers: agents (sections 1 to 4, draft of 8), tools (5 and 6), you (7 and 8). Sections 1 and 2 were written in the planning chat (v1 15 Dec 2026, **v2 16 Dec 2026: the exact `tools/baseline.py` diff, written against `dev` after S7, and the owner decisions A and B**). **Status: complete; ready for `APPROVED OPT0`.**

## 0. Record  <!-- updated at acceptance -->
| | |
|---|---|
| Status | proposed (v2, complete; waits for `APPROVED OPT0`) |
| Base | dev @ a034186 (docs-only commits after `S7 accepted`), tag pre-OPT0; `tools/baseline.py` hash `b1ea60097df62336` (1,761 lines), `tools/proof.py` `0a5118c3ca6efdbb` |
| tuning.py hash before / after | 275a7e187eeade13 / must be the same |
| Merge commit | |

## 1. Stage brief
**Goal:** add realistic test scenes to the baseline tool as a new option (`--scene face|real` for `digest` and `timing`, passed through by `pi-check`), add the recorder for the real clip, and fix B17 (timing seeding); every default scene, digest, command and reference stays as it is, except that timing is now seeded (B17).
**May change:** `tools/baseline.py`, `tools/record_scene.py` (new), `docs/stages/OPT0.md`.
**Must not change:** `tuning.py`, `core/`, `server.py`, `state.py`, every lane S file, `reference.json` (only `ref --update`, typed by you), `.gitignore` (the clip lives outside the repo).
**Names that must stay importable (12.6):** everything the scripts import today (`server.initialize_crt_mask`, `apply_glitch_pipeline`, `ControlPacket`, `DISABLED_EFFECTS`, `get_knob_labels`, `state.MUTABLE_PROCESSING_BUFFER`, `core.pipeline.effect_plan`, `_windowed_raw`, the crt and moire overlays).

**Decisions (owner approved, 15 Dec 2026):**
1. OPT0 and OPT2 are two separate stages; OPT0 is approved after S7 is merged.
2. **Add on top of what is there.** The base is `dev` after the S7 merge. Every earlier change in `tools/baseline.py` and `tools/proof.py` (S7 `watchdog`, Task 0 to 0g, `pi-check`, `ref`, `--diag`, and later stages) stays byte-for-byte; OPT0 only adds. The agent records the hash of the file it starts from and reports every touched line outside new code.
3. The real clip is recorded with `tools/record_scene.py`, stored **outside the repo** (`~/glitchbooth-scenes/`), and never committed, never in iCloud or Time Machine. The agent may run the tool on it and sees only digest and timing lines; it never opens the file.
4. B17 (timing seeding) is included. No timing reference update in this stage.
5. **Owner exception to D54 (two tool files only):** `tools/record_scene.py` is a third tool file, kept in the repo because it will be useful again (Part 0 rule 8 allows one extra file when the proposal asks and the owner approves). Recorded as D88 in the plan (see section 8).
6. Code-made scene, tool, references: may be tracked. The clip: never.
7. **`--scene real` uses the clip frame untouched** (no inverted band, no added noise): added noise would hide the realistic content the scene exists to measure.
8. **Scene runs in `pi-check` are extra rows, never a change to T4 or T5.** The scene digest is compared with the same stage's BEFORE (if it exists) and with `scene_digests.<scene>` (if it exists); with neither it prints `NO REFERENCE (recorded only)`, which is not a pass. The default T4 and T5 stay as they are (owner decision A, 16 Dec).
9. **One existing line is touched:** `frames[i % 8]` becomes `frames[i % len(frames)]` in `cmd_timing` (identical for the default 8 frames; owner decision B, 16 Dec).
10. **The clip is already recorded and verified** (15 Dec): `(120, 480, 640, 3)` `uint8`, 110,592,128 bytes, the same SHA-256 on the Pi and the Mac (`1e6b67e8d6c1c7ebd055f6f0afa2fb1ac89ed38a3681d70a6ae6be1a4aa6e3af`), in `~/glitchbooth-scenes/` on both. The frame gaps printed during recording were not kept; accepted (OPT0 does not need them).
11. **The clip wraps:** 120 frames serve the 275-frame digest as `clip[n % 120]`, so there is a jump cut at frames 120 and 240. It affects only the digest; timing uses 95 consecutive frames. Accepted.

## 2. Proposal
### 2.1 Plain-language summary
- The current digest and timing scenes are a gradient with noise. They under-measure content-dependent effects (Data Mosh about 15 times, ASCII +36 %, Melt overdraw 3.2 times instead of 1.4 times in the sandbox), so they cannot judge Melt or a realistic cost.
- `--scene face` is a deterministic moving face-like picture made by code. The agent verifies with it in the sandbox. It never needs your face.
- `--scene real` replaces only the frame source with frames of your clip (`real_frames.npy`, lossless, 640 by 480 BGR, read with `mmap_mode="r"`, not loaded into RAM), **untouched**. Knob vectors, seeds, hashing and output format stay.
- Without the flag, every command keeps today's scenes, output format, digests and references. The one default change is B17: timing now seeds numpy before each measured block, so packet_corruption becomes repeatable (its numbers may differ slightly from older runs). The timing reference is not updated in this stage (D69).
- `pi-check <ID> --scene real` adds one row, "T4 digest, scene real": it compares with the same stage's BEFORE and with the scene reference when they exist, otherwise it records the digest and says `NO REFERENCE (recorded only)`. It also writes the scene digest to its **own** result file (`docs/stages/.pi_result_pi_scene_real_<ID>.json`), which a later `--live` run cannot overwrite. With `--timing` the scene timing is shown as information only.
- New references live under a new optional key `scene_digests.<scene>` in the `pi` and `sandbox` sections of `reference.json`, written only by `ref --update <ID> --scene real` (usual diff, null protection, you type `yes`). It cannot be combined with `--include-timing` or `--include-live`. On the Pi the result file has to be copied to the Mac first (section 2.4), because `ref` runs on the Mac only.
- B17: `timing` seeds numpy per measurement like `digest` does, so `packet_corruption` stops varying between runs on identical code.
- `tools/record_scene.py` recorded the clip on the Pi through the same camera path as the booth (copy of `hardware/camera.py`: V4L2 index 0 to 2, one read, then width, height, fps, buffer size 1, same resize) and refuses to write inside the repo. The clip is done; the script is kept for later.
- Same Pi session also takes the new live reference and the zero-code residual-gap snapshot (section 2.4).
- No booth code changes, so the pixel digest, the ledger and the live behaviour cannot move.
- Rollback: one revert; the booth is not affected.

### 2.2 Scope and exact changes
**New file `tools/record_scene.py`** (exact; black-formatted at 88 columns, imports sorted, no import-time side effects, reads `FRAME_W`, `FRAME_H` and `CAMERA_FPS` from `tuning.py` and falls back to 640 by 480 at 15 fps with a printed note if it is run as a copy outside the repo). The clip of 15 Dec was recorded with this script (checked on both machines, decision 10); the guards (refuses to write inside the repo, refuses to overwrite without `--force`, works from a copy outside the repo) were tested with a fake camera.

```python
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
```

**`tools/baseline.py` (exact diff, against `dev` @ a034186, file hash `b1ea60097df62336`, 1,761 lines).** 222 lines are added (blank lines included); **one existing line is replaced** (`frames[i % 8]`, decision 9); nothing else is edited, in particular not `watchdog`, `live`, `ledger`, `_run_t1`, `_run_t2`, `_latest_pi_result`, `_save_pi_result`, `--diag`, the thresholds, `tools/proof.py` and `reference.json`. After the change the file has 1,982 lines, hash `5d837b60d761524b` (to be re-derived by the agent).

| # | Where | What |
|---|---|---|
| 1 | after `_synthetic_base` | `SCENES`, `_scene_dir` (`GB_SCENE_DIR`, default `~/glitchbooth-scenes`), `_face_frame` (numpy only; frame n is always the same: moving head, eyes, mouth, striped background, small noise from `RandomState(1000 + n)`), `_load_real_clip` (memory map; one line and a non-zero exit for a missing, unreadable, empty, wrong-shaped, wrong-typed or zero-frame clip), `_scene_source`, `_scene_frames` |
| 2 | `cmd_digest` | `source = _scene_source(...)`; one inserted block after the line that fills the buffer: with a scene the frame is replaced by `source(n)` (`real` is `clip[n % N]`, untouched); a last line `scene: <name>` so `\| head -1` still shows the digest line |
| 3 | `cmd_timing` | with a scene, `frames` is 95 consecutive scene frames (`n_frames + warm`); `np.random.seed(11)` as the first line of `timed()` (B17); the one touched line `frames[i % len(frames)]` |
| 4 | before `cmd_ref` | `_ref_update_scene`: the `--scene` branch of `ref --update`; reads only the scene result file, shows the diff, asks for `yes`, writes only `scene_digests.<scene>` |
| 5 | before `cmd_pi_check` | `_run_scene_check`: runs `digest --scene X` in the work copy and compares with BEFORE and with the reference (decision 8) |
| 6 | `cmd_pi_check` | the scene row after T11 and before T5; with `--timing` the scene timing as information (stored in the BEFORE snapshot as `scene_<name>_timing`); the scene digest in the BEFORE snapshot as `scene_<name>_digest`; a separate result file, written after the normal one |
| 7 | `main()` | `--scene face\|real` for `digest`, `timing` (added through `sub.choices`, so the two existing `add_parser` lines are not edited), `ref` and `pi-check`; `pi-check --scene` is refused together with `--live` or `--soak` |

```diff
--- a/tools/baseline.py
+++ b/tools/baseline.py
@@ -64,6 +64,75 @@
     ).astype(np.uint8)
 
 
+SCENES = ("face", "real")
+
+
+def _scene_dir():
+    """Folder of the owner's clip: GB_SCENE_DIR, default ~/glitchbooth-scenes."""
+    return Path(os.environ.get("GB_SCENE_DIR", "~/glitchbooth-scenes")).expanduser()
+
+
+def _face_frame(np, h, w, n):
+    """Deterministic moving face-like picture (OPT0): frame n is always the same."""
+    yy, xx = np.mgrid[0:h, 0:w]
+    img = np.empty((h, w, 3), np.int16)
+    img[:] = (70, 60, 50)
+    img += (((xx // 32) % 2) * 14 + (yy * 20 // h))[..., None]
+    img[int(h * 0.79) :] = (90, 60, 50)
+    cx = w // 2 + int(round(90 * math.sin(n / 6.0)))
+    cy = h // 2 + int(round(30 * math.cos(n / 5.0)))
+    a, b = 120, 160
+    img[(xx - cx) ** 2 * b * b + (yy - cy) ** 2 * a * a <= a * a * b * b] = (
+        190,
+        200,
+        225,
+    )
+    for dx in (-40, 40):
+        img[(xx - cx - dx) ** 2 + (yy - cy + 40) ** 2 <= 18 * 18] = (30, 30, 30)
+    mb = 8 + int(round(6 * (1 + math.sin(n / 3.0))))
+    img[(xx - cx) ** 2 * mb * mb + (yy - cy - 70) ** 2 * 36 * 36 <= 36 * 36 * mb * mb] = (
+        40,
+        40,
+        90,
+    )
+    noise = np.random.RandomState(1000 + n).randint(-6, 7, img.shape)
+    return (img + noise).clip(0, 255).astype(np.uint8)
+
+
+def _load_real_clip(np, h, w):
+    """Memory-map the owner's clip; one clear line and a non-zero exit if unusable."""
+    path = _scene_dir() / "real_frames.npy"
+    if not path.is_file():
+        sys.exit(f"scene real: no clip at {path} (record it with tools/record_scene.py)")
+    try:
+        clip = np.load(path, mmap_mode="r")
+    except Exception as exc:  # not a .npy, empty or truncated file
+        sys.exit(f"scene real: cannot read {path}: {exc}")
+    if clip.dtype != np.uint8 or clip.ndim != 4 or clip.shape[1:] != (h, w, 3):
+        sys.exit(
+            f"scene real: {path} must be uint8 (N, {h}, {w}, 3), "
+            f"found {clip.dtype} {clip.shape}"
+        )
+    if len(clip) == 0:
+        sys.exit(f"scene real: {path} holds no frames")
+    return clip
+
+
+def _scene_source(np, scene, h, w):
+    """frame(n) for a scene option, or None for the default (gradient) scenes."""
+    if not scene:
+        return None
+    if scene == "face":
+        return lambda n: _face_frame(np, h, w, n)
+    clip = _load_real_clip(np, h, w)
+    return lambda n: clip[n % len(clip)]
+
+
+def _scene_frames(np, scene, h, w, count):
+    source = _scene_source(np, scene, h, w)
+    return [source(k) for k in range(count)]
+
+
 def _digest_scenes():
     """The 11 fixed knob vectors used by Script C (275 frames total) and L0."""
     scenes = [[0] * 6, [1023] * 6, [512] * 6]
@@ -88,6 +157,7 @@
     rs = np.random.RandomState(7)
     base = _synthetic_base(np, h, w)
     scenes = _digest_scenes()
+    source = _scene_source(np, getattr(_args, "scene", None), h, w)
     digest = hashlib.sha256()
     t, n = 1000.0, 0
     for knobs in scenes:
@@ -98,6 +168,8 @@
             f[r : r + 40] = 255 - f[r : r + 40]
             noisy = f.astype(np.int16) + rs.randint(-12, 12, f.shape)
             state.MUTABLE_PROCESSING_BUFFER[:] = noisy.clip(0, 255).astype(np.uint8)
+            if source is not None:
+                state.MUTABLE_PROCESSING_BUFFER[:] = source(n)
             n += 1
             t += 1 / 15
             server.apply_glitch_pipeline(
@@ -107,6 +179,8 @@
     print("frames", n, "pixel digest", digest.hexdigest()[:24])
     print("disabled effects:", sorted(server.DISABLED_EFFECTS))
     print("labels:", server.get_knob_labels())
+    if getattr(_args, "scene", None):
+        print("scene:", _args.scene)
 
 
 # =========================================================================
@@ -137,15 +211,19 @@
         for _ in range(8)
     ]
     n_frames, warm = 80, 15
+    scene = getattr(_args, "scene", None)
+    if scene:
+        frames = _scene_frames(np, scene, h, w, n_frames + warm)
 
     def stats(xs):
         xs = sorted(xs)
         return sum(xs) / len(xs), xs[int(len(xs) * 0.95) - 1], xs[-1]
 
     def timed(call):
+        np.random.seed(11)
         ts, t = [], 1000.0
         for i in range(n_frames + warm):
-            state.MUTABLE_PROCESSING_BUFFER[:] = frames[i % 8]
+            state.MUTABLE_PROCESSING_BUFFER[:] = frames[i % len(frames)]
             t += 1 / 15
             a = time.perf_counter()
             call(t)
@@ -616,6 +694,56 @@
     path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
 
 
+def _ref_update_scene(args):
+    """ref --update <ID> --scene X: store scene_digests.X from the scene result file."""
+    if args.include_timing or args.include_live:
+        print(
+            "Ref update refused: --scene cannot be combined with "
+            "--include-timing or --include-live."
+        )
+        return 1
+    mode = "sandbox" if args.sandbox else "pi"
+    result = _latest_pi_result(
+        args.stage, f"{mode}_scene_{args.scene}", allow_failed=args.allow_failed
+    )
+    if result is None:
+        print(
+            f"Ref update refused: no pi-check result for scene '{args.scene}' of "
+            f"stage '{args.stage}' ({mode}). Run pi-check {args.stage} --scene "
+            f"{args.scene} first; on the Pi, copy docs/stages/"
+            f".pi_result_{mode}_scene_{args.scene}_{args.stage}.json to this machine."
+        )
+        return 1
+    candidate, source = result
+    new_value = candidate.get("scene_digest")
+    if _empty_value(new_value):
+        print("Ref update refused: the scene result holds no digest.")
+        return 1
+    refs = _load_refs()
+    section = refs.setdefault(mode, {})
+    old_digests = section.get("scene_digests") or {}
+    old_value = old_digests.get(args.scene)
+    print(f"Proposed update for '{mode}', stage '{args.stage}', in {REF_PATH}")
+    print(f"Value source: {source}")
+    print("Diff (old -> new):")
+    print(
+        f"- scene_digests.{args.scene}: "
+        f"{_ref_diff_value(old_value)} -> {_ref_diff_value(new_value)}"
+    )
+    print("All other reference fields are left unchanged.")
+    try:
+        answer = input("Type 'yes' to write docs/baseline/reference.json: ").strip()
+    except EOFError:
+        answer = ""
+    if answer != "yes":
+        print("Aborted: reference.json unchanged.")
+        return 0
+    section["scene_digests"] = {**old_digests, args.scene: new_value}
+    _save_refs(refs)
+    print(f"Updated '{mode}' scene reference in {REF_PATH}.")
+    return 0
+
+
 def cmd_ref(args):
     refs = _load_refs()
     if not args.update:
@@ -630,6 +758,9 @@
         )
         return 1
 
+    if args.scene:
+        return _ref_update_scene(args)
+
     mode = "sandbox" if args.sandbox else "pi"
     result = _latest_pi_result(
         args.stage, mode, allow_failed=args.allow_failed
@@ -1388,6 +1519,33 @@
     return [name.strip() for name in value.split(",") if name.strip()]
 
 
+def _run_scene_check(work, scene, ref_section, before_data, recording_before):
+    """T4 on a scene (OPT0): the scene digest against BEFORE and the reference."""
+    res = _run_sub(
+        [sys.executable, str(work / "tools" / "baseline.py"), "digest", "--scene", scene],
+        work,
+        timeout=240,
+    )
+    digest, _disabled, _labels = _parse_digest_out(res.stdout)
+    expected = []
+    before_value = (before_data or {}).get(f"scene_{scene}_digest")
+    ref_value = (ref_section.get("scene_digests") or {}).get(scene)
+    if before_value and not recording_before:
+        expected.append(("BEFORE", before_value))
+    if ref_value:
+        expected.append(("reference", ref_value))
+    lines = [res.stdout.strip() or res.stderr.strip()]
+    if res.returncode != 0 or digest is None:
+        ok = False
+    elif not expected:
+        ok = None
+        lines.append("NO REFERENCE (recorded only)")
+    else:
+        ok = all(digest == value for _name, value in expected)
+        lines.extend(f"expected ({name}): {value}" for name, value in expected)
+    return ok, "\n".join(lines), digest
+
+
 def cmd_pi_check(args):
     sandbox = args.sandbox
     mode = "sandbox" if sandbox else "pi"
@@ -1395,6 +1553,7 @@
     t_hash = _tuning_hash()
     online_mode = args.live or (args.soak is not None)
     result_values = {}
+    scene_saved = None
 
     try:
         before_data = _read_before_snapshot(args.stage, mode)
@@ -1568,6 +1727,16 @@
             )
             overall_ok = overall_ok and ok11
 
+            if args.scene:
+                ok_s, out_s, scene_digest = _run_scene_check(
+                    work, args.scene, ref_sec, before_data, args.before
+                )
+                result_values[f"scene_{args.scene}_digest"] = scene_digest
+                scene_saved = (ok_s, scene_digest)
+                results.append((f"T4 digest, scene {args.scene}", ok_s))
+                logs.append((f"tools/baseline.py digest --scene {args.scene}", out_s))
+                overall_ok = overall_ok and ok_s is not False
+
             if args.timing:
                 ok5, out5, thr5, fail5 = _run_timing_check(work, refs)
                 if sandbox and not ok5:
@@ -1590,6 +1759,33 @@
                 thresholds_used.append(thr5)
                 overall_ok = overall_ok and ok5
 
+            if args.scene and args.timing:
+                st_res = _run_sub(
+                    [
+                        sys.executable,
+                        str(work / "tools" / "baseline.py"),
+                        "timing",
+                        "--scene",
+                        args.scene,
+                    ],
+                    work,
+                    timeout=300,
+                )
+                st_out = st_res.stdout.strip() or st_res.stderr.strip()
+                logs.append(
+                    (
+                        f"tools/baseline.py timing --scene {args.scene} "
+                        "(information only)",
+                        st_out,
+                    )
+                )
+                st_effects, st_whole = _parse_timing_out(st_out)
+                if st_effects or st_whole:
+                    result_values[f"scene_{args.scene}_timing"] = {
+                        "effects_mean_ms": st_effects,
+                        "whole_pipeline_ms": st_whole,
+                    }
+
     if args.before:
         result_values.setdefault("tuning_hash", t_hash)
         if not args.live and args.soak is None:
@@ -1656,6 +1852,13 @@
         return 0 if overall_ok else 1
 
     _save_pi_result(args.stage, mode, overall_ok, result_values)
+    if scene_saved is not None:
+        _save_pi_result(
+            args.stage,
+            f"{mode}_scene_{args.scene}",
+            scene_saved[0] is not False,
+            {"scene_digest": scene_saved[1], "tuning_hash": t_hash},
+        )
     out_file = _append_stage_results(args.stage, section_md)
     print(f"Appended results to {out_file} ({final_status})")
     return 0 if overall_ok else 1
@@ -1667,6 +1870,12 @@
 
     sub.add_parser("digest", help="275-frame pixel digest (Script C)")
     sub.add_parser("timing", help="Per-effect and pipeline timing (Script B)")
+    for _name in ("digest", "timing"):
+        sub.choices[_name].add_argument(
+            "--scene",
+            choices=SCENES,
+            help="Use frames of a test scene instead of the gradient (OPT0)",
+        )
 
     p_live = sub.add_parser("live", help="Live /state FPS/RSS/temp (Script A)")
     p_live.add_argument("url", nargs="?", default="http://localhost:5000")
@@ -1703,6 +1912,11 @@
         help="Stage ID required with --update (e.g. Task0)",
     )
     p_ref.add_argument("--sandbox", action="store_true", help="Target sandbox section")
+    p_ref.add_argument(
+        "--scene",
+        choices=SCENES,
+        help="With --update: store the scene digest from the scene result file",
+    )
 
     p_pi = sub.add_parser("pi-check", help="Run Pi verification suite (Plan 12.10)")
     p_pi.add_argument("stage", help="Stage ID (e.g. E1, S6, Task0b)")
@@ -1735,12 +1949,19 @@
     p_pi.add_argument("--soak", type=float, default=None, help="Run T12 soak for N min")
     p_pi.add_argument("--sandbox", action="store_true", help="Sandbox mode (skip systemctl)")
     p_pi.add_argument("--url", default="http://localhost:5000", help="Booth base URL")
+    p_pi.add_argument(
+        "--scene",
+        choices=SCENES,
+        help="Also run the digest (and with --timing the timing) on a test scene",
+    )
 
     args = parser.parse_args()
     if args.cmd == "pi-check" and args.label and not (args.live and args.diag):
         parser.error("--label requires pi-check --live --diag")
     if args.cmd == "pi-check" and args.diag and not args.live:
         parser.error("--diag requires pi-check --live")
+    if args.cmd == "pi-check" and args.scene and (args.live or args.soak is not None):
+        parser.error("--scene cannot be combined with --live or --soak")
     if args.cmd == "digest":
         cmd_digest(args)
     elif args.cmd == "timing":
```

**Why the default path cannot move:** with no `--scene`, `source` is `None`, `frames` is the list the code builds today, and `len(frames)` is 8, so every digest, ledger and warm-up value and the layout of every output are unchanged. B17 is the one deliberate default change (timing seeds numpy per measured block).

### 2.3 Verification plan
- Mac (agent): T1; default `digest` `d84ed20a07e6e5b9f6b05560`, `ledger` `0c768d564d82eac4623d2586`, `ledger --warmup` `52085fa024a839a02323b545` unchanged against the BEFORE of the same machine; `digest --scene face` and `--scene real` identical across two separate processes (`real` on a **dummy noise clip made in `/tmp`**, not your clip); the negative clips; B17 shown; `watchdog` PASS; `tools/proof.py undefined` and the T1 compile scan on both tool files; `ref --update ... --scene` only on a scratch copy of the repo, and the SHA-256 of the real `reference.json` shown unchanged.
- Pi (you): T1, T2, T4 (`26e04a98e011eb3979c89bfd`), T11; the scene row of `pi-check --scene real` (recorded only); `digest --scene face` and `--scene real` twice by hand (same line both times); timing on real frames; the live reading with `--diag`.
- Not run: T6 as a pass/fail (the new run is taken as the new live reference), anything that opens the clip's content.

**Already checked in the planning chat** (scratch repo with a stub booth: stub `server.py`, `state.py`, `core/pipeline.py`, overlays; the real `tools/proof.py`, the real `reference.json`; Python 3.12, NumPy 2.5.4; **not your repo, not the real pipeline**):
- the diff applies cleanly to your `baseline.py` and reproduces the tested file;
- default `digest` output old file versus new file: identical; default `timing` output format: identical;
- `digest --scene face` and `--scene real` (dummy noise clip): same digest in two separate processes; the last line is `scene: <name>`;
- seven negative clips (missing, empty file, text file, wrong shape, wrong dtype, zero frames, object array): each exits 1 with one line, no traceback;
- B17: the old `timing` gives different random draws on two runs, the new one the same draws;
- `timing --scene real`: the first 95 logged frames equal clip frames 0 to 94 (consecutive);
- `pi-check --sandbox` with `--scene face`: BEFORE row INCONCLUSIVE (recorded only), AFTER row PASS against BEFORE, and FAIL after the stub booth was changed; the scene result file is separate from the normal one; `--scene` with `--live` is refused;
- `ref --update OPT0 --scene face --sandbox`: refused when the latest scene run failed, aborted on any answer but `yes`, and after `yes` the only change in `reference.json` is the new key (the rest compared equal to your file); refused with `--include-live`; `proof.py undefined` PASS on both tool files; the recorder works from a copy.
**Not checked:** the real `server.py` import chain and the real digests (the stub booth gives other values), `pi-check` T2 and T11 against real references, the Pi, your clip, your camera.

### 2.4 OWNER COMMANDS
Run only after `APPROVED OPT0`. The clip already exists on both machines (decision 10), so there is no recording step. Steps are numbered; each says who acts. Stop at the first unexpected result. The command blocks contain commands only; what to expect is written below each block.

> **GATE (stage rule): the agent changes no file until you have recorded step 2 and told it "BEFORE recorded".** BEFORE must run on the untouched files. If a file already changed, park it first with `git stash push -u -- tools/baseline.py tools/record_scene.py`, record BEFORE, then run `git stash pop`.

**1. You, Mac: start**
```bash
cd /Users/gelerli/Desktop/glitch-booth-git
git switch dev && git pull --ff-only && git status -sb && git push origin dev
rm -f docs/stages/.before_sandbox.json
git tag pre-OPT0 && git push origin pre-OPT0
git switch -c stage/OPT0
git add docs/stages/OPT0.md && git commit -m "OPT0: proposal approved" && git push -u origin stage/OPT0
shasum -a 256 tools/baseline.py tools/proof.py tuning.py
```
Expected: `git status -sb` is clean (`docs/stages/OPT0.md` may show as modified); `git push origin dev` says "Everything up-to-date" or publishes your local docs-only commits so the Pi can pull them. The `rm` removes the ignored BEFORE cache of the previous stage; a leftover one stops `pi-check` with "stage mismatch". The `shasum` lines start with `b1ea60097df62336`, `0a5118c3ca6efdbb`, `275a7e187eeade13`.

**2. You, Mac: BEFORE on the untouched files** (the scene option does not exist yet, so this is the usual BEFORE)
```bash
venv/bin/python tools/baseline.py pi-check OPT0 --before --sandbox
git status -sb
```
Expected: PASS for T1, T2, T4 and T11, then "BEFORE results appended to docs/stages/OPT0.md"; `git status -sb` shows only `docs/stages/OPT0.md` modified. If it stops with "BEFORE snapshot stage mismatch", run `rm -f docs/stages/.before_sandbox.json` and repeat.

**3. You: tell the agent "BEFORE recorded".** Nothing before this point is done by the agent.

**4. Agent (no git):** writes `tools/record_scene.py` exactly as in 2.2 and the `tools/baseline.py` diff of 2.2 on top of the current file, runs the tests of 2.3 (the real clip is not touched: it uses a dummy clip in `/tmp` and the code-made `face` scene), then runs
```bash
venv/bin/python tools/baseline.py pi-check OPT0 --sandbox
venv/bin/python tools/baseline.py pi-check OPT0 --sandbox --scene face
venv/bin/python tools/baseline.py watchdog
```
Expected: the first command gives PASS for T1, T2, T4 and T11 with digests equal to BEFORE; the second adds the row "T4 digest, scene face" as INCONCLUSIVE with "NO REFERENCE (recorded only)"; `watchdog` prints PASS. The agent writes section 4 (report) with the exact `git diff` (added lines, plus the one replaced line `frames[i % 8]`).

**5. You, Mac: review and commit**
```bash
shasum -a 256 tools/baseline.py
git diff --stat
git add tools/baseline.py tools/record_scene.py docs/stages/OPT0.md
git commit -m "OPT0: realistic scenes (face, real), clip recorder, B17" && git push -u origin stage/OPT0
for i in 1 2; do venv/bin/python tools/baseline.py digest --scene real | head -1; done
```
Expected: the hash starts with `5d837b60d761524b`; `git diff --stat` lists only `tools/baseline.py`, `tools/record_scene.py` and `docs/stages/OPT0.md`; the two `digest --scene real` lines are identical (this runs the tool on your clip; the agent never does). Write the digest down.

**6. You, Pi: BEFORE on dev** (the scene option does not exist on `dev`, so this is the usual BEFORE)
```bash
cd ~/glitchbooth
git switch dev && git pull --ff-only && git status -sb
rm -f docs/stages/.before_pi.json
sudo systemctl stop glitchbooth.service
LOG_DIR=/tmp/gb_check .venv/bin/python tools/baseline.py pi-check OPT0 --before
mv docs/stages/OPT0.md /tmp/OPT0_before.md
git fetch && git switch stage/OPT0 && git pull --ff-only
cat /tmp/OPT0_before.md >> docs/stages/OPT0.md
```
Expected: `git status -sb` is clean; all checks PASS. The `rm` removes the ignored Pi BEFORE cache of the previous stage.

**7. You, Pi: AFTER**
```bash
LOG_DIR=/tmp/gb_check .venv/bin/python tools/baseline.py pi-check OPT0 --timing --scene real
for i in 1 2; do LOG_DIR=/tmp/gb_check .venv/bin/python tools/baseline.py digest --scene face | head -1; done
for i in 1 2; do LOG_DIR=/tmp/gb_check .venv/bin/python tools/baseline.py digest --scene real | head -1; done
```
Expected: T1, T2, T4 (digest `26e04a98e011eb3979c89bfd`) and T11 PASS, because the stage changes no booth code. The scene row "T4 digest, scene real" is INCONCLUSIVE with "NO REFERENCE (recorded only)", because the first run has nothing to compare with. A scene timing block marked "(information only)" shows the first per-effect milliseconds on real frames. Each pair of `digest` lines is identical, and the `real` line equals the digest of the `pi-check` run; write it down.

**8. You, Pi: live reference and the zero-code residual-gap snapshot** (service started, one preview tab open, all knobs as the tool asks)
```bash
sudo systemctl start glitchbooth.service
.venv/bin/python tools/baseline.py pi-check OPT0 --live --runs 3 --diag --label residual
```
Expected: max FPS about 8.85 or higher (the DISP2 run gave 8.85), idle about 14.97; the `--diag` blocks list `top -H`, clocks and throttling. Optional, same state: a 30 s lock profile at max knobs (py-spy is an outside diagnostic tool, D73):
```bash
sudo py-spy record --gil -d 30 -r 100 -o /tmp/max_gil.svg -p "$(systemctl show -p MainPID --value glitchbooth.service)"
```
Paste what you want to keep into section 7 of this file (never separate `.txt` files).

**9. You, Pi: push the record**
```bash
git add docs/stages/OPT0.md && git commit -m "OPT0: Pi results" && git push origin stage/OPT0
```
**10. You, Mac, after `accepted OPT0`**
```bash
scp 'glitchbooth@<pi-address>:~/glitchbooth/docs/stages/.pi_result_pi_*OPT0.json' docs/stages/
venv/bin/python tools/baseline.py ref --update OPT0 --scene real
venv/bin/python tools/baseline.py ref --update OPT0 --include-live
git add docs/baseline/reference.json && git commit -m "OPT0: scene and live references" && git push
```
Expected: the `scp` brings both Pi result files (the live run is the last `pi-check` there; the scene file is separate and is not overwritten). The first `ref` command shows `scene_digests.real: <null> -> <digest>`; the second shows only the live values (8.36 fps -> the new numbers); each asks you to type `yes`. Then 13.1 steps 9 to 12 (prompt F, merge, sync). A later `pi-check <ID> --scene real` on the Pi now compares with this reference.
### 2.5 Rollback
Before merge: `git switch dev` on either machine. After merge: `git revert --no-edit pre-OPT0..dev`, push, `git pull --ff-only` on the Pi. The stage changes only tools and one new tool file, so the booth never needs a restart for it. The clip and `reference.json` keys (new, optional) are harmless if the tool is reverted.

### 2.6 Risks and open decisions
| ID | Risk | Likelihood | Mitigation |
|---|---|---|---|
| R-1 | The recorder differs from the booth's real read path (colour conversion, size) | Low (copied step by step from `camera.py`, 15 Dec) | the first output line shows the negotiated mode; contact sheet check |
| R-2 | A digest on the clip differs between Mac and Pi (expected: Pi and Mac digests already differ for the default scenes, P3) | Certain | compare only before/after on the same machine; the Pi reference is taken on the Pi |
| R-3 | The clip is not representative (one person, one background) | Medium | `face` scene as a second view; re-record at the event |
| R-4 | The tool change breaks `pi-check` or `ref` | Low | add-on-top rule, default path tested, `watchdog` and all existing commands re-run |
| R-5 | The clip leaks (git, iCloud, Time Machine) | Low | recorder refuses to write inside the repo; folder outside; exclusions are yours |
| R-6 | `docs/PLAN.md` still says "two tool files only" | Done by the owner, 16 Dec | check only (section 8) |
| R-7 | The first scene digest has no BEFORE (the option does not exist on `dev`) | Certain | recorded only; determinism shown by two hand runs; the reference is set after acceptance |
| R-8 | The Pi result files are not on the Mac when `ref --update` runs | Medium | the explicit `scp` line in 2.4; the tool refuses and prints the path when the file is missing |
| R-9 | The stub-booth tests do not cover the real pipeline | Certain | the default path is unchanged by construction (2.2); Pi T4 and T11 against the real references |

**Decided (15 and 16 Dec 2026):** see section 1. **Open:** none.

## 3. Review (second agent)

## 4. Report (agent)  and  Pi verdict (agent, after the Pi record)

1. **Base and result:**
   - Base: `dev @ a034186` (`tuning.py` SHA-256 `275a7e187eeade13ea2131bf623a833ede66f30b8649f61fdecac0a420f3db73`, unchanged).
   - `tools/baseline.py`: `b1ea60097df62336ae443456824026865bcbdf85864cc738ec5cb9da70c0f046` (1,761 lines) → `5d837b60d761524ba95b1cd10cc023265c8073bd61cc5364674bf8cd04dd356a` (1,982 lines; `+222/-1` lines, exact match to Section 2.2).
   - `tools/record_scene.py` (new): `79b3aba6d164a0379ed8d8bde17a31577946354348e2d08cd1768f8523af3577` (129 lines, exact match to Section 2.2).
   - `docs/baseline/reference.json`: `b80c34af08fdbe441d55dcf2492d59cff642f30758e4c9e377df40fd5048822d` (unchanged).
   - `git status` / `git diff --stat`: `git` is blocked in the Mac sandbox (`xcode-select` error), so the diff is verified by exact SHA-256 and `patch -p1` against Section 2.2.

2. **What changed, per file:**
   - `tools/record_scene.py`: created verbatim from Section 2.2 (129 lines). Records lossless `(N, 480, 640, 3)` `uint8` clips outside the repo via the same V4L2 camera path as `hardware/camera.py`.
   - `tools/baseline.py`: applied the exact diff from Section 2.2 (`+222` lines, `1` existing line changed: `frames[i % 8]` → `frames[i % len(frames)]` in `cmd_timing`). Adds `SCENES`, `_scene_dir`, `_face_frame`, `_load_real_clip`, `_scene_source`, `_scene_frames`, `--scene face|real` on `digest`, `timing`, `pi-check`, and `ref`, B17 (`np.random.seed(11)` in `timed()`), `_ref_update_scene`, and `_run_scene_check`.

3. **Tests run (Mac sandbox, `venv/bin/python`):**
   - `venv/bin/python tools/baseline.py pi-check OPT0 --before --sandbox`: PASS (T1, T2, T4 `d84ed20a07e6e5b9f6b05560`, T11 `0c768d564d82eac4623d2586` / warmup `52085fa024a839a02323b545`).
   - `venv/bin/python tools/baseline.py pi-check OPT0 --sandbox`: PASS (T1, T2, T4, T11; digests equal to BEFORE).
   - `venv/bin/python tools/baseline.py pi-check OPT0 --sandbox --scene face`: PASS (T1, T2, T4, T11 PASS; `T4 digest, scene face`: `INCONCLUSIVE`, `64ecd6d781c51c1e187db1bf`, `NO REFERENCE (recorded only)`).
   - `venv/bin/python tools/baseline.py watchdog`: PASS (`restart request: ('fault', 1, 'core loop has not completed a pass for 60 s')`, `forced exit codes: [1]`).
   - `venv/bin/python tools/proof.py undefined`: PASS (`checked 54 file(s) using pyflakes`, includes `tools/record_scene.py`); `py_compile` on `tools/baseline.py` and `tools/record_scene.py`: exit 0.
   - `digest --scene face` x2: identical (`frames 275 pixel digest 64ecd6d781c51c1e187db1bf`, `scene: face`).
   - Dummy `/tmp` `real` clip (10 frames of random `uint8`, testing `n % N` wrap across 275 frames) x2: identical (`frames 275 pixel digest 0c1c83d4508feabe51ba056e`).
   - Negative clip checks (missing file, empty file, wrong dtype `float32`, wrong shape `(2, 240, 320, 3)`, zero frames `(0, 480, 640, 3)`): all 5 exited with code 1 and a single clear error message, no traceback.
   - `timing --scene face`: exit 0, `_parse_timing_out` parsed `18` effects and `whole` keys `['0', '1023', '512']`.
   - `.gitignore` check: lines 15 and 20 match `docs/stages/.pi_result_*.json`, so `.pi_result_sandbox_scene_face_OPT0.json` and `.pi_result_pi_scene_real_OPT0.json` are ignored.

4. **Start-up order and thread manifest:** unchanged (no booth or `server.py` code modified).

5. **Out-of-scope / suggested plan or `AGENTS.md` changes:** none.

6. **What could not be tested and why:**
   - Everything on the Raspberry Pi (T1, T2, T4, T11, `pi-check OPT0 --timing --scene real`, `digest --scene real` on the real clip, live reading `--live --runs 3 --diag --label residual`), the real camera with `tools/record_scene.py`, and the owner's real clip in `~/glitchbooth-scenes/real_frames.npy` (never opened by the agent).
   - `git` commands (`git status`, `git diff`, `git check-ignore`) could not run inside the Mac sandbox due to `xcode-select`.

7. **OWNER COMMANDS:** see Section 2.4 (unchanged).

## 5. Sandbox record (MacBook)  <!-- written by pi-check --sandbox; do not edit -->

## 6. Pi record  <!-- written by pi-check on the Pi; do not edit -->

## 7. Manual runs and diagnostics

## 8. Acceptance (owner; agent drafts)
Date, accepted references (live reference, `scene_digests.real`), waivers, follow-ups.
**Plan updates for the owner exception (D88; done by the owner on 16 Dec 2026, check only):** **D88** in section 8 Decisions ("`tools/record_scene.py` is a third tool file by owner exception: it records the real test clip and is kept for later; D54 otherwise stands"); amend D54 where it is quoted: "Decided and in force" line (two tool files only), section 3.1 layout (`tools/ baseline.py proof.py`, and the mermaid box `tools/`), 12.0 rule 5, 13.4 review checklist ("no new test file"), and Part 0 rule 8 in section 15's copy and in Appendix C (and your local `AGENTS.md`), where "at most one extra file" already covers it once named. Also section 12.6/Appendix B if a new tool command is listed; the S12 docs tool listing.
Other plan sections made stale: 8b backlog (B17 done), 11 roadmap (OPT0 done), 12.9 row, 8a progress; `docs/BASELINE.md` (How to use: `--scene`).

## Pi results (sandbox) — BEFORE

- **Stage:** `OPT0`
- **Timestamp:** 2026-12-16 10:05:53
- **Mode:** sandbox
- **`tuning.py` hash:** `275a7e187eeade13`

| Check | Result |
|---|---|
| T1 py_compile | PASS |
| T2 import + startup | PASS |
| T4 digest | PASS |
| T11 ledger + warmup | PASS |

### `py_compile (54 files)`
```
compiled 54 file(s)
```
### `/Users/gelerli/Desktop/glitch-booth-git/venv/bin/python -X importtime -c "..."`
```
GB_SYS_MODULES_ORDER=["config", "config.paths", "telemetry", "ops", "ops.logging_setup", "config.env", "config.settings", "tuning", "state", "core", "core.effects", "core.scale", "core.effects.ascii_matrix", "hardware", "hardware.camera", "ops.fsutil", "ops.shutdown", "ops.power", "ops.notice", "hardware.knobs", "ops.sysinfo", "core.effects.crt", "core.noise", "core.effects.bitwise_databend", "core.effects.block_shuffle", "core.effects.chroma_bleed", "core.effects.chroma_shift", "core.effects.contour_ripple", "core.effects.data_mosh", "core.effects.fisheye", "core.effects.jpeg_crush", "core.effects.melt", "core.effects.moire_overlay", "core.effects.packet_corruption", "core.effects.pixellation", "core.palettes", "core.effects.posterize", "core.effects.scanline_ridge", "core.effects.signal_drift", "core.effects.slice_glitch", "core.effects.vertical_roll", "core.pipeline", "ops.health", "server"]
disabled effects: []
legacy -X importtime order (diagnostic only): config, config.paths, telemetry, ops, ops.logging_setup, config.env, config.settings, tuning, state, core, core.effects, core.scale, core.effects.ascii_matrix, hardware.camera, ops.fsutil, ops.shutdown, ops.power, ops.notice, hardware.knobs, ops.sysinfo, core.effects.crt, core.noise, core.palettes, core.pipeline, ops.health, server
```
### `tools/baseline.py digest`
```
frames 275 pixel digest d84ed20a07e6e5b9f6b05560
disabled effects: []
labels: ['ASCII Matrix', 'Signal Drift', 'Posterize', 'Scanline Ridge', 'Pixel Damage', 'Chroma Shift']
expected digest: d84ed20a07e6e5b9f6b05560
```
### `tools/baseline.py ledger (+ --warmup)`
```
ledger vectors 60 digest 0c768d564d82eac4623d2586
wiring: 0:ascii_matrix|1:signal_drift+contour_ripple+fisheye+vertical_roll|2:posterize|3:scanline_ridge|4:pixel_damage+melt+data_mosh|5:chroma_shift+slice_glitch+packet_corruption+block_shuffle+chroma_bleed+bitwise_databend|w:vertical_roll=0.9-1,signal_drift=0-0.8,fisheye=0.7-1,contour_ripple=0.8-1,melt=0.35-1,data_mosh=0.2-1,packet_corruption=0.1-1,block_shuffle=0.7-1,bitwise_databend=0.9-1,chroma_bleed=0.5-1,chroma_shift=0.2-1
labels: ['ASCII Matrix', 'Signal Drift', 'Posterize', 'Scanline Ridge', 'Pixel Damage', 'Chroma Shift']
warmup frames 12 pixel digest 52085fa024a839a02323b545
expected ledger: 0c768d564d82eac4623d2586 | expected warmup: 52085fa024a839a02323b545
```

## Pi results (sandbox)

- **Stage:** `OPT0`
- **Timestamp:** 2026-12-16 10:06:39
- **Mode:** sandbox
- **`tuning.py` hash:** `275a7e187eeade13`

| Check | Result |
|---|---|
| T1 py_compile | PASS |
| T2 import + startup | PASS |
| T4 digest | PASS |
| T11 ledger + warmup | PASS |

### `py_compile (54 files)`
```
compiled 54 file(s)
```
### `/Users/gelerli/Desktop/glitch-booth-git/venv/bin/python -X importtime -c "..."`
```
GB_SYS_MODULES_ORDER=["config", "config.paths", "telemetry", "ops", "ops.logging_setup", "config.env", "config.settings", "tuning", "state", "core", "core.effects", "core.scale", "core.effects.ascii_matrix", "hardware", "hardware.camera", "ops.fsutil", "ops.shutdown", "ops.power", "ops.notice", "hardware.knobs", "ops.sysinfo", "core.effects.crt", "core.noise", "core.effects.bitwise_databend", "core.effects.block_shuffle", "core.effects.chroma_bleed", "core.effects.chroma_shift", "core.effects.contour_ripple", "core.effects.data_mosh", "core.effects.fisheye", "core.effects.jpeg_crush", "core.effects.melt", "core.effects.moire_overlay", "core.effects.packet_corruption", "core.effects.pixellation", "core.palettes", "core.effects.posterize", "core.effects.scanline_ridge", "core.effects.signal_drift", "core.effects.slice_glitch", "core.effects.vertical_roll", "core.pipeline", "ops.health", "server"]
disabled effects: []
legacy -X importtime order (diagnostic only): config, config.paths, telemetry, ops, ops.logging_setup, config.env, config.settings, tuning, state, core, core.effects, core.scale, core.effects.ascii_matrix, hardware.camera, ops.fsutil, ops.shutdown, ops.power, ops.notice, hardware.knobs, ops.sysinfo, core.effects.crt, core.noise, core.palettes, core.pipeline, ops.health, server
```
### `tools/baseline.py digest`
```
frames 275 pixel digest d84ed20a07e6e5b9f6b05560
disabled effects: []
labels: ['ASCII Matrix', 'Signal Drift', 'Posterize', 'Scanline Ridge', 'Pixel Damage', 'Chroma Shift']
expected digest: d84ed20a07e6e5b9f6b05560
```
### `tools/baseline.py ledger (+ --warmup)`
```
ledger vectors 60 digest 0c768d564d82eac4623d2586
wiring: 0:ascii_matrix|1:signal_drift+contour_ripple+fisheye+vertical_roll|2:posterize|3:scanline_ridge|4:pixel_damage+melt+data_mosh|5:chroma_shift+slice_glitch+packet_corruption+block_shuffle+chroma_bleed+bitwise_databend|w:vertical_roll=0.9-1,signal_drift=0-0.8,fisheye=0.7-1,contour_ripple=0.8-1,melt=0.35-1,data_mosh=0.2-1,packet_corruption=0.1-1,block_shuffle=0.7-1,bitwise_databend=0.9-1,chroma_bleed=0.5-1,chroma_shift=0.2-1
labels: ['ASCII Matrix', 'Signal Drift', 'Posterize', 'Scanline Ridge', 'Pixel Damage', 'Chroma Shift']
warmup frames 12 pixel digest 52085fa024a839a02323b545
expected ledger: 0c768d564d82eac4623d2586 | expected warmup: 52085fa024a839a02323b545
```

## Pi results (sandbox)

- **Stage:** `OPT0`
- **Timestamp:** 2026-12-16 10:07:01
- **Mode:** sandbox
- **`tuning.py` hash:** `275a7e187eeade13`

| Check | Result |
|---|---|
| T1 py_compile | PASS |
| T2 import + startup | PASS |
| T4 digest | PASS |
| T11 ledger + warmup | PASS |
| T4 digest, scene face | INCONCLUSIVE |

### `py_compile (54 files)`
```
compiled 54 file(s)
```
### `/Users/gelerli/Desktop/glitch-booth-git/venv/bin/python -X importtime -c "..."`
```
GB_SYS_MODULES_ORDER=["config", "config.paths", "telemetry", "ops", "ops.logging_setup", "config.env", "config.settings", "tuning", "state", "core", "core.effects", "core.scale", "core.effects.ascii_matrix", "hardware", "hardware.camera", "ops.fsutil", "ops.shutdown", "ops.power", "ops.notice", "hardware.knobs", "ops.sysinfo", "core.effects.crt", "core.noise", "core.effects.bitwise_databend", "core.effects.block_shuffle", "core.effects.chroma_bleed", "core.effects.chroma_shift", "core.effects.contour_ripple", "core.effects.data_mosh", "core.effects.fisheye", "core.effects.jpeg_crush", "core.effects.melt", "core.effects.moire_overlay", "core.effects.packet_corruption", "core.effects.pixellation", "core.palettes", "core.effects.posterize", "core.effects.scanline_ridge", "core.effects.signal_drift", "core.effects.slice_glitch", "core.effects.vertical_roll", "core.pipeline", "ops.health", "server"]
disabled effects: []
legacy -X importtime order (diagnostic only): config, config.paths, telemetry, ops, ops.logging_setup, config.env, config.settings, tuning, state, core, core.effects, core.scale, core.effects.ascii_matrix, hardware.camera, ops.fsutil, ops.shutdown, ops.power, ops.notice, hardware.knobs, ops.sysinfo, core.effects.crt, core.noise, core.palettes, core.pipeline, ops.health, server
```
### `tools/baseline.py digest`
```
frames 275 pixel digest d84ed20a07e6e5b9f6b05560
disabled effects: []
labels: ['ASCII Matrix', 'Signal Drift', 'Posterize', 'Scanline Ridge', 'Pixel Damage', 'Chroma Shift']
expected digest: d84ed20a07e6e5b9f6b05560
```
### `tools/baseline.py ledger (+ --warmup)`
```
ledger vectors 60 digest 0c768d564d82eac4623d2586
wiring: 0:ascii_matrix|1:signal_drift+contour_ripple+fisheye+vertical_roll|2:posterize|3:scanline_ridge|4:pixel_damage+melt+data_mosh|5:chroma_shift+slice_glitch+packet_corruption+block_shuffle+chroma_bleed+bitwise_databend|w:vertical_roll=0.9-1,signal_drift=0-0.8,fisheye=0.7-1,contour_ripple=0.8-1,melt=0.35-1,data_mosh=0.2-1,packet_corruption=0.1-1,block_shuffle=0.7-1,bitwise_databend=0.9-1,chroma_bleed=0.5-1,chroma_shift=0.2-1
labels: ['ASCII Matrix', 'Signal Drift', 'Posterize', 'Scanline Ridge', 'Pixel Damage', 'Chroma Shift']
warmup frames 12 pixel digest 52085fa024a839a02323b545
expected ledger: 0c768d564d82eac4623d2586 | expected warmup: 52085fa024a839a02323b545
```
### `tools/baseline.py digest --scene face`
```
frames 275 pixel digest 64ecd6d781c51c1e187db1bf
disabled effects: []
labels: ['ASCII Matrix', 'Signal Drift', 'Posterize', 'Scanline Ridge', 'Pixel Damage', 'Chroma Shift']
scene: face
NO REFERENCE (recorded only)
```

## Pi results (sandbox) — BEFORE

- **Stage:** `OPT0`
- **Timestamp:** 2026-12-16 10:31:42
- **Mode:** sandbox
- **`tuning.py` hash:** `275a7e187eeade13`

| Check | Result |
|---|---|
| T1 py_compile | PASS |
| T2 import + startup | PASS |
| T4 digest | PASS |
| T11 ledger + warmup | PASS |

### `py_compile (54 files)`
```
compiled 54 file(s)
```
### `/Users/gelerli/Desktop/glitch-booth-git/venv/bin/python -X importtime -c "..."`
```
GB_SYS_MODULES_ORDER=["config", "config.paths", "telemetry", "ops", "ops.logging_setup", "config.env", "config.settings", "tuning", "state", "core", "core.effects", "core.scale", "core.effects.ascii_matrix", "hardware", "hardware.camera", "ops.fsutil", "ops.shutdown", "ops.power", "ops.notice", "hardware.knobs", "ops.sysinfo", "core.effects.crt", "core.noise", "core.effects.bitwise_databend", "core.effects.block_shuffle", "core.effects.chroma_bleed", "core.effects.chroma_shift", "core.effects.contour_ripple", "core.effects.data_mosh", "core.effects.fisheye", "core.effects.jpeg_crush", "core.effects.melt", "core.effects.moire_overlay", "core.effects.packet_corruption", "core.effects.pixellation", "core.palettes", "core.effects.posterize", "core.effects.scanline_ridge", "core.effects.signal_drift", "core.effects.slice_glitch", "core.effects.vertical_roll", "core.pipeline", "ops.health", "server"]
disabled effects: []
legacy -X importtime order (diagnostic only): config, config.paths, telemetry, ops, ops.logging_setup, config.env, config.settings, tuning, state, core, core.effects, core.scale, core.effects.ascii_matrix, hardware.camera, ops.fsutil, ops.shutdown, ops.power, ops.notice, hardware.knobs, ops.sysinfo, core.effects.crt, core.noise, core.palettes, core.pipeline, ops.health, server
```
### `tools/baseline.py digest`
```
frames 275 pixel digest d84ed20a07e6e5b9f6b05560
disabled effects: []
labels: ['ASCII Matrix', 'Signal Drift', 'Posterize', 'Scanline Ridge', 'Pixel Damage', 'Chroma Shift']
expected digest: d84ed20a07e6e5b9f6b05560
```
### `tools/baseline.py ledger (+ --warmup)`
```
ledger vectors 60 digest 0c768d564d82eac4623d2586
wiring: 0:ascii_matrix|1:signal_drift+contour_ripple+fisheye+vertical_roll|2:posterize|3:scanline_ridge|4:pixel_damage+melt+data_mosh|5:chroma_shift+slice_glitch+packet_corruption+block_shuffle+chroma_bleed+bitwise_databend|w:vertical_roll=0.9-1,signal_drift=0-0.8,fisheye=0.7-1,contour_ripple=0.8-1,melt=0.35-1,data_mosh=0.2-1,packet_corruption=0.1-1,block_shuffle=0.7-1,bitwise_databend=0.9-1,chroma_bleed=0.5-1,chroma_shift=0.2-1
labels: ['ASCII Matrix', 'Signal Drift', 'Posterize', 'Scanline Ridge', 'Pixel Damage', 'Chroma Shift']
warmup frames 12 pixel digest 52085fa024a839a02323b545
expected ledger: 0c768d564d82eac4623d2586 | expected warmup: 52085fa024a839a02323b545
```

## Pi results (sandbox)

- **Stage:** `OPT0`
- **Timestamp:** 2026-12-16 10:37:39
- **Mode:** sandbox
- **`tuning.py` hash:** `275a7e187eeade13`

| Check | Result |
|---|---|
| T1 py_compile | PASS |
| T2 import + startup | PASS |
| T4 digest | PASS |
| T11 ledger + warmup | PASS |
| T4 digest, scene face | INCONCLUSIVE |

### `py_compile (54 files)`
```
compiled 54 file(s)
```
### `/Users/gelerli/Desktop/glitch-booth-git/venv/bin/python -X importtime -c "..."`
```
GB_SYS_MODULES_ORDER=["config", "config.paths", "telemetry", "ops", "ops.logging_setup", "config.env", "config.settings", "tuning", "state", "core", "core.effects", "core.scale", "core.effects.ascii_matrix", "hardware", "hardware.camera", "ops.fsutil", "ops.shutdown", "ops.power", "ops.notice", "hardware.knobs", "ops.sysinfo", "core.effects.crt", "core.noise", "core.effects.bitwise_databend", "core.effects.block_shuffle", "core.effects.chroma_bleed", "core.effects.chroma_shift", "core.effects.contour_ripple", "core.effects.data_mosh", "core.effects.fisheye", "core.effects.jpeg_crush", "core.effects.melt", "core.effects.moire_overlay", "core.effects.packet_corruption", "core.effects.pixellation", "core.palettes", "core.effects.posterize", "core.effects.scanline_ridge", "core.effects.signal_drift", "core.effects.slice_glitch", "core.effects.vertical_roll", "core.pipeline", "ops.health", "server"]
disabled effects: []
legacy -X importtime order (diagnostic only): config, config.paths, telemetry, ops, ops.logging_setup, config.env, config.settings, tuning, state, core, core.effects, core.scale, core.effects.ascii_matrix, hardware.camera, ops.fsutil, ops.shutdown, ops.power, ops.notice, hardware.knobs, ops.sysinfo, core.effects.crt, core.noise, core.palettes, core.pipeline, ops.health, server
```
### `tools/baseline.py digest`
```
frames 275 pixel digest d84ed20a07e6e5b9f6b05560
disabled effects: []
labels: ['ASCII Matrix', 'Signal Drift', 'Posterize', 'Scanline Ridge', 'Pixel Damage', 'Chroma Shift']
expected digest: d84ed20a07e6e5b9f6b05560
```
### `tools/baseline.py ledger (+ --warmup)`
```
ledger vectors 60 digest 0c768d564d82eac4623d2586
wiring: 0:ascii_matrix|1:signal_drift+contour_ripple+fisheye+vertical_roll|2:posterize|3:scanline_ridge|4:pixel_damage+melt+data_mosh|5:chroma_shift+slice_glitch+packet_corruption+block_shuffle+chroma_bleed+bitwise_databend|w:vertical_roll=0.9-1,signal_drift=0-0.8,fisheye=0.7-1,contour_ripple=0.8-1,melt=0.35-1,data_mosh=0.2-1,packet_corruption=0.1-1,block_shuffle=0.7-1,bitwise_databend=0.9-1,chroma_bleed=0.5-1,chroma_shift=0.2-1
labels: ['ASCII Matrix', 'Signal Drift', 'Posterize', 'Scanline Ridge', 'Pixel Damage', 'Chroma Shift']
warmup frames 12 pixel digest 52085fa024a839a02323b545
expected ledger: 0c768d564d82eac4623d2586 | expected warmup: 52085fa024a839a02323b545
```
### `tools/baseline.py digest --scene face`
```
frames 275 pixel digest 64ecd6d781c51c1e187db1bf
disabled effects: []
labels: ['ASCII Matrix', 'Signal Drift', 'Posterize', 'Scanline Ridge', 'Pixel Damage', 'Chroma Shift']
scene: face
NO REFERENCE (recorded only)
```
# OPT0: realistic test scenes for the baseline tool (and the clip recorder)

> Plan v6. One file per stage; tracked in git. Writers: agents (sections 1 to 4, draft of 8), tools (5 and 6), you (7 and 8). Sections 1 and 2 were written in the planning chat (v1 15 Dec 2026, **v2 16 Dec 2026: the exact `tools/baseline.py` diff, written against `dev` after S7, and the owner decisions A and B**). **Status: complete; ready for `APPROVED OPT0`.**

## 0. Record  <!-- updated at acceptance -->
| | |
|---|---|
| Status | proposed (v2, complete; waits for `APPROVED OPT0`) |
| Base | dev @ a034186 (docs-only commits after `S7 accepted`), tag pre-OPT0; `tools/baseline.py` hash `b1ea60097df62336` (1,761 lines), `tools/proof.py` `0a5118c3ca6efdbb` |
| tuning.py hash before / after | 275a7e187eeade13 / must be the same |
| Merge commit | |

## 1. Stage brief
**Goal:** add realistic test scenes to the baseline tool as a new option (`--scene face|real` for `digest` and `timing`, passed through by `pi-check`), add the recorder for the real clip, and fix B17 (timing seeding); every default scene, digest, command and reference stays as it is, except that timing is now seeded (B17).
**May change:** `tools/baseline.py`, `tools/record_scene.py` (new), `docs/stages/OPT0.md`.
**Must not change:** `tuning.py`, `core/`, `server.py`, `state.py`, every lane S file, `reference.json` (only `ref --update`, typed by you), `.gitignore` (the clip lives outside the repo).
**Names that must stay importable (12.6):** everything the scripts import today (`server.initialize_crt_mask`, `apply_glitch_pipeline`, `ControlPacket`, `DISABLED_EFFECTS`, `get_knob_labels`, `state.MUTABLE_PROCESSING_BUFFER`, `core.pipeline.effect_plan`, `_windowed_raw`, the crt and moire overlays).

**Decisions (owner approved, 15 Dec 2026):**
1. OPT0 and OPT2 are two separate stages; OPT0 is approved after S7 is merged.
2. **Add on top of what is there.** The base is `dev` after the S7 merge. Every earlier change in `tools/baseline.py` and `tools/proof.py` (S7 `watchdog`, Task 0 to 0g, `pi-check`, `ref`, `--diag`, and later stages) stays byte-for-byte; OPT0 only adds. The agent records the hash of the file it starts from and reports every touched line outside new code.
3. The real clip is recorded with `tools/record_scene.py`, stored **outside the repo** (`~/glitchbooth-scenes/`), and never committed, never in iCloud or Time Machine. The agent may run the tool on it and sees only digest and timing lines; it never opens the file.
4. B17 (timing seeding) is included. No timing reference update in this stage.
5. **Owner exception to D54 (two tool files only):** `tools/record_scene.py` is a third tool file, kept in the repo because it will be useful again (Part 0 rule 8 allows one extra file when the proposal asks and the owner approves). Recorded as D88 in the plan (see section 8).
6. Code-made scene, tool, references: may be tracked. The clip: never.
7. **`--scene real` uses the clip frame untouched** (no inverted band, no added noise): added noise would hide the realistic content the scene exists to measure.
8. **Scene runs in `pi-check` are extra rows, never a change to T4 or T5.** The scene digest is compared with the same stage's BEFORE (if it exists) and with `scene_digests.<scene>` (if it exists); with neither it prints `NO REFERENCE (recorded only)`, which is not a pass. The default T4 and T5 stay as they are (owner decision A, 16 Dec).
9. **One existing line is touched:** `frames[i % 8]` becomes `frames[i % len(frames)]` in `cmd_timing` (identical for the default 8 frames; owner decision B, 16 Dec).
10. **The clip is already recorded and verified** (15 Dec): `(120, 480, 640, 3)` `uint8`, 110,592,128 bytes, the same SHA-256 on the Pi and the Mac (`1e6b67e8d6c1c7ebd055f6f0afa2fb1ac89ed38a3681d70a6ae6be1a4aa6e3af`), in `~/glitchbooth-scenes/` on both. The frame gaps printed during recording were not kept; accepted (OPT0 does not need them).
11. **The clip wraps:** 120 frames serve the 275-frame digest as `clip[n % 120]`, so there is a jump cut at frames 120 and 240. It affects only the digest; timing uses 95 consecutive frames. Accepted.

## 2. Proposal
### 2.1 Plain-language summary
- The current digest and timing scenes are a gradient with noise. They under-measure content-dependent effects (Data Mosh about 15 times, ASCII +36 %, Melt overdraw 3.2 times instead of 1.4 times in the sandbox), so they cannot judge Melt or a realistic cost.
- `--scene face` is a deterministic moving face-like picture made by code. The agent verifies with it in the sandbox. It never needs your face.
- `--scene real` replaces only the frame source with frames of your clip (`real_frames.npy`, lossless, 640 by 480 BGR, read with `mmap_mode="r"`, not loaded into RAM), **untouched**. Knob vectors, seeds, hashing and output format stay.
- Without the flag, every command keeps today's scenes, output format, digests and references. The one default change is B17: timing now seeds numpy before each measured block, so packet_corruption becomes repeatable (its numbers may differ slightly from older runs). The timing reference is not updated in this stage (D69).
- `pi-check <ID> --scene real` adds one row, "T4 digest, scene real": it compares with the same stage's BEFORE and with the scene reference when they exist, otherwise it records the digest and says `NO REFERENCE (recorded only)`. It also writes the scene digest to its **own** result file (`docs/stages/.pi_result_pi_scene_real_<ID>.json`), which a later `--live` run cannot overwrite. With `--timing` the scene timing is shown as information only.
- New references live under a new optional key `scene_digests.<scene>` in the `pi` and `sandbox` sections of `reference.json`, written only by `ref --update <ID> --scene real` (usual diff, null protection, you type `yes`). It cannot be combined with `--include-timing` or `--include-live`. On the Pi the result file has to be copied to the Mac first (section 2.4), because `ref` runs on the Mac only.
- B17: `timing` seeds numpy per measurement like `digest` does, so `packet_corruption` stops varying between runs on identical code.
- `tools/record_scene.py` recorded the clip on the Pi through the same camera path as the booth (copy of `hardware/camera.py`: V4L2 index 0 to 2, one read, then width, height, fps, buffer size 1, same resize) and refuses to write inside the repo. The clip is done; the script is kept for later.
- Same Pi session also takes the new live reference and the zero-code residual-gap snapshot (section 2.4).
- No booth code changes, so the pixel digest, the ledger and the live behaviour cannot move.
- Rollback: one revert; the booth is not affected.

### 2.2 Scope and exact changes
**New file `tools/record_scene.py`** (exact; black-formatted at 88 columns, imports sorted, no import-time side effects, reads `FRAME_W`, `FRAME_H` and `CAMERA_FPS` from `tuning.py` and falls back to 640 by 480 at 15 fps with a printed note if it is run as a copy outside the repo). The clip of 15 Dec was recorded with this script (checked on both machines, decision 10); the guards (refuses to write inside the repo, refuses to overwrite without `--force`, works from a copy outside the repo) were tested with a fake camera.

```python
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
```

**`tools/baseline.py` (exact diff, against `dev` @ a034186, file hash `b1ea60097df62336`, 1,761 lines).** 222 lines are added (blank lines included); **one existing line is replaced** (`frames[i % 8]`, decision 9); nothing else is edited, in particular not `watchdog`, `live`, `ledger`, `_run_t1`, `_run_t2`, `_latest_pi_result`, `_save_pi_result`, `--diag`, the thresholds, `tools/proof.py` and `reference.json`. After the change the file has 1,982 lines, hash `5d837b60d761524b` (to be re-derived by the agent).

| # | Where | What |
|---|---|---|
| 1 | after `_synthetic_base` | `SCENES`, `_scene_dir` (`GB_SCENE_DIR`, default `~/glitchbooth-scenes`), `_face_frame` (numpy only; frame n is always the same: moving head, eyes, mouth, striped background, small noise from `RandomState(1000 + n)`), `_load_real_clip` (memory map; one line and a non-zero exit for a missing, unreadable, empty, wrong-shaped, wrong-typed or zero-frame clip), `_scene_source`, `_scene_frames` |
| 2 | `cmd_digest` | `source = _scene_source(...)`; one inserted block after the line that fills the buffer: with a scene the frame is replaced by `source(n)` (`real` is `clip[n % N]`, untouched); a last line `scene: <name>` so `\| head -1` still shows the digest line |
| 3 | `cmd_timing` | with a scene, `frames` is 95 consecutive scene frames (`n_frames + warm`); `np.random.seed(11)` as the first line of `timed()` (B17); the one touched line `frames[i % len(frames)]` |
| 4 | before `cmd_ref` | `_ref_update_scene`: the `--scene` branch of `ref --update`; reads only the scene result file, shows the diff, asks for `yes`, writes only `scene_digests.<scene>` |
| 5 | before `cmd_pi_check` | `_run_scene_check`: runs `digest --scene X` in the work copy and compares with BEFORE and with the reference (decision 8) |
| 6 | `cmd_pi_check` | the scene row after T11 and before T5; with `--timing` the scene timing as information (stored in the BEFORE snapshot as `scene_<name>_timing`); the scene digest in the BEFORE snapshot as `scene_<name>_digest`; a separate result file, written after the normal one |
| 7 | `main()` | `--scene face\|real` for `digest`, `timing` (added through `sub.choices`, so the two existing `add_parser` lines are not edited), `ref` and `pi-check`; `pi-check --scene` is refused together with `--live` or `--soak` |

```diff
--- a/tools/baseline.py
+++ b/tools/baseline.py
@@ -64,6 +64,75 @@
     ).astype(np.uint8)
 
 
+SCENES = ("face", "real")
+
+
+def _scene_dir():
+    """Folder of the owner's clip: GB_SCENE_DIR, default ~/glitchbooth-scenes."""
+    return Path(os.environ.get("GB_SCENE_DIR", "~/glitchbooth-scenes")).expanduser()
+
+
+def _face_frame(np, h, w, n):
+    """Deterministic moving face-like picture (OPT0): frame n is always the same."""
+    yy, xx = np.mgrid[0:h, 0:w]
+    img = np.empty((h, w, 3), np.int16)
+    img[:] = (70, 60, 50)
+    img += (((xx // 32) % 2) * 14 + (yy * 20 // h))[..., None]
+    img[int(h * 0.79) :] = (90, 60, 50)
+    cx = w // 2 + int(round(90 * math.sin(n / 6.0)))
+    cy = h // 2 + int(round(30 * math.cos(n / 5.0)))
+    a, b = 120, 160
+    img[(xx - cx) ** 2 * b * b + (yy - cy) ** 2 * a * a <= a * a * b * b] = (
+        190,
+        200,
+        225,
+    )
+    for dx in (-40, 40):
+        img[(xx - cx - dx) ** 2 + (yy - cy + 40) ** 2 <= 18 * 18] = (30, 30, 30)
+    mb = 8 + int(round(6 * (1 + math.sin(n / 3.0))))
+    img[(xx - cx) ** 2 * mb * mb + (yy - cy - 70) ** 2 * 36 * 36 <= 36 * 36 * mb * mb] = (
+        40,
+        40,
+        90,
+    )
+    noise = np.random.RandomState(1000 + n).randint(-6, 7, img.shape)
+    return (img + noise).clip(0, 255).astype(np.uint8)
+
+
+def _load_real_clip(np, h, w):
+    """Memory-map the owner's clip; one clear line and a non-zero exit if unusable."""
+    path = _scene_dir() / "real_frames.npy"
+    if not path.is_file():
+        sys.exit(f"scene real: no clip at {path} (record it with tools/record_scene.py)")
+    try:
+        clip = np.load(path, mmap_mode="r")
+    except Exception as exc:  # not a .npy, empty or truncated file
+        sys.exit(f"scene real: cannot read {path}: {exc}")
+    if clip.dtype != np.uint8 or clip.ndim != 4 or clip.shape[1:] != (h, w, 3):
+        sys.exit(
+            f"scene real: {path} must be uint8 (N, {h}, {w}, 3), "
+            f"found {clip.dtype} {clip.shape}"
+        )
+    if len(clip) == 0:
+        sys.exit(f"scene real: {path} holds no frames")
+    return clip
+
+
+def _scene_source(np, scene, h, w):
+    """frame(n) for a scene option, or None for the default (gradient) scenes."""
+    if not scene:
+        return None
+    if scene == "face":
+        return lambda n: _face_frame(np, h, w, n)
+    clip = _load_real_clip(np, h, w)
+    return lambda n: clip[n % len(clip)]
+
+
+def _scene_frames(np, scene, h, w, count):
+    source = _scene_source(np, scene, h, w)
+    return [source(k) for k in range(count)]
+
+
 def _digest_scenes():
     """The 11 fixed knob vectors used by Script C (275 frames total) and L0."""
     scenes = [[0] * 6, [1023] * 6, [512] * 6]
@@ -88,6 +157,7 @@
     rs = np.random.RandomState(7)
     base = _synthetic_base(np, h, w)
     scenes = _digest_scenes()
+    source = _scene_source(np, getattr(_args, "scene", None), h, w)
     digest = hashlib.sha256()
     t, n = 1000.0, 0
     for knobs in scenes:
@@ -98,6 +168,8 @@
             f[r : r + 40] = 255 - f[r : r + 40]
             noisy = f.astype(np.int16) + rs.randint(-12, 12, f.shape)
             state.MUTABLE_PROCESSING_BUFFER[:] = noisy.clip(0, 255).astype(np.uint8)
+            if source is not None:
+                state.MUTABLE_PROCESSING_BUFFER[:] = source(n)
             n += 1
             t += 1 / 15
             server.apply_glitch_pipeline(
@@ -107,6 +179,8 @@
     print("frames", n, "pixel digest", digest.hexdigest()[:24])
     print("disabled effects:", sorted(server.DISABLED_EFFECTS))
     print("labels:", server.get_knob_labels())
+    if getattr(_args, "scene", None):
+        print("scene:", _args.scene)
 
 
 # =========================================================================
@@ -137,15 +211,19 @@
         for _ in range(8)
     ]
     n_frames, warm = 80, 15
+    scene = getattr(_args, "scene", None)
+    if scene:
+        frames = _scene_frames(np, scene, h, w, n_frames + warm)
 
     def stats(xs):
         xs = sorted(xs)
         return sum(xs) / len(xs), xs[int(len(xs) * 0.95) - 1], xs[-1]
 
     def timed(call):
+        np.random.seed(11)
         ts, t = [], 1000.0
         for i in range(n_frames + warm):
-            state.MUTABLE_PROCESSING_BUFFER[:] = frames[i % 8]
+            state.MUTABLE_PROCESSING_BUFFER[:] = frames[i % len(frames)]
             t += 1 / 15
             a = time.perf_counter()
             call(t)
@@ -616,6 +694,56 @@
     path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
 
 
+def _ref_update_scene(args):
+    """ref --update <ID> --scene X: store scene_digests.X from the scene result file."""
+    if args.include_timing or args.include_live:
+        print(
+            "Ref update refused: --scene cannot be combined with "
+            "--include-timing or --include-live."
+        )
+        return 1
+    mode = "sandbox" if args.sandbox else "pi"
+    result = _latest_pi_result(
+        args.stage, f"{mode}_scene_{args.scene}", allow_failed=args.allow_failed
+    )
+    if result is None:
+        print(
+            f"Ref update refused: no pi-check result for scene '{args.scene}' of "
+            f"stage '{args.stage}' ({mode}). Run pi-check {args.stage} --scene "
+            f"{args.scene} first; on the Pi, copy docs/stages/"
+            f".pi_result_{mode}_scene_{args.scene}_{args.stage}.json to this machine."
+        )
+        return 1
+    candidate, source = result
+    new_value = candidate.get("scene_digest")
+    if _empty_value(new_value):
+        print("Ref update refused: the scene result holds no digest.")
+        return 1
+    refs = _load_refs()
+    section = refs.setdefault(mode, {})
+    old_digests = section.get("scene_digests") or {}
+    old_value = old_digests.get(args.scene)
+    print(f"Proposed update for '{mode}', stage '{args.stage}', in {REF_PATH}")
+    print(f"Value source: {source}")
+    print("Diff (old -> new):")
+    print(
+        f"- scene_digests.{args.scene}: "
+        f"{_ref_diff_value(old_value)} -> {_ref_diff_value(new_value)}"
+    )
+    print("All other reference fields are left unchanged.")
+    try:
+        answer = input("Type 'yes' to write docs/baseline/reference.json: ").strip()
+    except EOFError:
+        answer = ""
+    if answer != "yes":
+        print("Aborted: reference.json unchanged.")
+        return 0
+    section["scene_digests"] = {**old_digests, args.scene: new_value}
+    _save_refs(refs)
+    print(f"Updated '{mode}' scene reference in {REF_PATH}.")
+    return 0
+
+
 def cmd_ref(args):
     refs = _load_refs()
     if not args.update:
@@ -630,6 +758,9 @@
         )
         return 1
 
+    if args.scene:
+        return _ref_update_scene(args)
+
     mode = "sandbox" if args.sandbox else "pi"
     result = _latest_pi_result(
         args.stage, mode, allow_failed=args.allow_failed
@@ -1388,6 +1519,33 @@
     return [name.strip() for name in value.split(",") if name.strip()]
 
 
+def _run_scene_check(work, scene, ref_section, before_data, recording_before):
+    """T4 on a scene (OPT0): the scene digest against BEFORE and the reference."""
+    res = _run_sub(
+        [sys.executable, str(work / "tools" / "baseline.py"), "digest", "--scene", scene],
+        work,
+        timeout=240,
+    )
+    digest, _disabled, _labels = _parse_digest_out(res.stdout)
+    expected = []
+    before_value = (before_data or {}).get(f"scene_{scene}_digest")
+    ref_value = (ref_section.get("scene_digests") or {}).get(scene)
+    if before_value and not recording_before:
+        expected.append(("BEFORE", before_value))
+    if ref_value:
+        expected.append(("reference", ref_value))
+    lines = [res.stdout.strip() or res.stderr.strip()]
+    if res.returncode != 0 or digest is None:
+        ok = False
+    elif not expected:
+        ok = None
+        lines.append("NO REFERENCE (recorded only)")
+    else:
+        ok = all(digest == value for _name, value in expected)
+        lines.extend(f"expected ({name}): {value}" for name, value in expected)
+    return ok, "\n".join(lines), digest
+
+
 def cmd_pi_check(args):
     sandbox = args.sandbox
     mode = "sandbox" if sandbox else "pi"
@@ -1395,6 +1553,7 @@
     t_hash = _tuning_hash()
     online_mode = args.live or (args.soak is not None)
     result_values = {}
+    scene_saved = None
 
     try:
         before_data = _read_before_snapshot(args.stage, mode)
@@ -1568,6 +1727,16 @@
             )
             overall_ok = overall_ok and ok11
 
+            if args.scene:
+                ok_s, out_s, scene_digest = _run_scene_check(
+                    work, args.scene, ref_sec, before_data, args.before
+                )
+                result_values[f"scene_{args.scene}_digest"] = scene_digest
+                scene_saved = (ok_s, scene_digest)
+                results.append((f"T4 digest, scene {args.scene}", ok_s))
+                logs.append((f"tools/baseline.py digest --scene {args.scene}", out_s))
+                overall_ok = overall_ok and ok_s is not False
+
             if args.timing:
                 ok5, out5, thr5, fail5 = _run_timing_check(work, refs)
                 if sandbox and not ok5:
@@ -1590,6 +1759,33 @@
                 thresholds_used.append(thr5)
                 overall_ok = overall_ok and ok5
 
+            if args.scene and args.timing:
+                st_res = _run_sub(
+                    [
+                        sys.executable,
+                        str(work / "tools" / "baseline.py"),
+                        "timing",
+                        "--scene",
+                        args.scene,
+                    ],
+                    work,
+                    timeout=300,
+                )
+                st_out = st_res.stdout.strip() or st_res.stderr.strip()
+                logs.append(
+                    (
+                        f"tools/baseline.py timing --scene {args.scene} "
+                        "(information only)",
+                        st_out,
+                    )
+                )
+                st_effects, st_whole = _parse_timing_out(st_out)
+                if st_effects or st_whole:
+                    result_values[f"scene_{args.scene}_timing"] = {
+                        "effects_mean_ms": st_effects,
+                        "whole_pipeline_ms": st_whole,
+                    }
+
     if args.before:
         result_values.setdefault("tuning_hash", t_hash)
         if not args.live and args.soak is None:
@@ -1656,6 +1852,13 @@
         return 0 if overall_ok else 1
 
     _save_pi_result(args.stage, mode, overall_ok, result_values)
+    if scene_saved is not None:
+        _save_pi_result(
+            args.stage,
+            f"{mode}_scene_{args.scene}",
+            scene_saved[0] is not False,
+            {"scene_digest": scene_saved[1], "tuning_hash": t_hash},
+        )
     out_file = _append_stage_results(args.stage, section_md)
     print(f"Appended results to {out_file} ({final_status})")
     return 0 if overall_ok else 1
@@ -1667,6 +1870,12 @@
 
     sub.add_parser("digest", help="275-frame pixel digest (Script C)")
     sub.add_parser("timing", help="Per-effect and pipeline timing (Script B)")
+    for _name in ("digest", "timing"):
+        sub.choices[_name].add_argument(
+            "--scene",
+            choices=SCENES,
+            help="Use frames of a test scene instead of the gradient (OPT0)",
+        )
 
     p_live = sub.add_parser("live", help="Live /state FPS/RSS/temp (Script A)")
     p_live.add_argument("url", nargs="?", default="http://localhost:5000")
@@ -1703,6 +1912,11 @@
         help="Stage ID required with --update (e.g. Task0)",
     )
     p_ref.add_argument("--sandbox", action="store_true", help="Target sandbox section")
+    p_ref.add_argument(
+        "--scene",
+        choices=SCENES,
+        help="With --update: store the scene digest from the scene result file",
+    )
 
     p_pi = sub.add_parser("pi-check", help="Run Pi verification suite (Plan 12.10)")
     p_pi.add_argument("stage", help="Stage ID (e.g. E1, S6, Task0b)")
@@ -1735,12 +1949,19 @@
     p_pi.add_argument("--soak", type=float, default=None, help="Run T12 soak for N min")
     p_pi.add_argument("--sandbox", action="store_true", help="Sandbox mode (skip systemctl)")
     p_pi.add_argument("--url", default="http://localhost:5000", help="Booth base URL")
+    p_pi.add_argument(
+        "--scene",
+        choices=SCENES,
+        help="Also run the digest (and with --timing the timing) on a test scene",
+    )
 
     args = parser.parse_args()
     if args.cmd == "pi-check" and args.label and not (args.live and args.diag):
         parser.error("--label requires pi-check --live --diag")
     if args.cmd == "pi-check" and args.diag and not args.live:
         parser.error("--diag requires pi-check --live")
+    if args.cmd == "pi-check" and args.scene and (args.live or args.soak is not None):
+        parser.error("--scene cannot be combined with --live or --soak")
     if args.cmd == "digest":
         cmd_digest(args)
     elif args.cmd == "timing":
```

**Why the default path cannot move:** with no `--scene`, `source` is `None`, `frames` is the list the code builds today, and `len(frames)` is 8, so every digest, ledger and warm-up value and the layout of every output are unchanged. B17 is the one deliberate default change (timing seeds numpy per measured block).

### 2.3 Verification plan
- Mac (agent): T1; default `digest` `d84ed20a07e6e5b9f6b05560`, `ledger` `0c768d564d82eac4623d2586`, `ledger --warmup` `52085fa024a839a02323b545` unchanged against the BEFORE of the same machine; `digest --scene face` and `--scene real` identical across two separate processes (`real` on a **dummy noise clip made in `/tmp`**, not your clip); the negative clips; B17 shown; `watchdog` PASS; `tools/proof.py undefined` and the T1 compile scan on both tool files; `ref --update ... --scene` only on a scratch copy of the repo, and the SHA-256 of the real `reference.json` shown unchanged.
- Pi (you): T1, T2, T4 (`26e04a98e011eb3979c89bfd`), T11; the scene row of `pi-check --scene real` (recorded only); `digest --scene face` and `--scene real` twice by hand (same line both times); timing on real frames; the live reading with `--diag`.
- Not run: T6 as a pass/fail (the new run is taken as the new live reference), anything that opens the clip's content.

**Already checked in the planning chat** (scratch repo with a stub booth: stub `server.py`, `state.py`, `core/pipeline.py`, overlays; the real `tools/proof.py`, the real `reference.json`; Python 3.12, NumPy 2.5.4; **not your repo, not the real pipeline**):
- the diff applies cleanly to your `baseline.py` and reproduces the tested file;
- default `digest` output old file versus new file: identical; default `timing` output format: identical;
- `digest --scene face` and `--scene real` (dummy noise clip): same digest in two separate processes; the last line is `scene: <name>`;
- seven negative clips (missing, empty file, text file, wrong shape, wrong dtype, zero frames, object array): each exits 1 with one line, no traceback;
- B17: the old `timing` gives different random draws on two runs, the new one the same draws;
- `timing --scene real`: the first 95 logged frames equal clip frames 0 to 94 (consecutive);
- `pi-check --sandbox` with `--scene face`: BEFORE row INCONCLUSIVE (recorded only), AFTER row PASS against BEFORE, and FAIL after the stub booth was changed; the scene result file is separate from the normal one; `--scene` with `--live` is refused;
- `ref --update OPT0 --scene face --sandbox`: refused when the latest scene run failed, aborted on any answer but `yes`, and after `yes` the only change in `reference.json` is the new key (the rest compared equal to your file); refused with `--include-live`; `proof.py undefined` PASS on both tool files; the recorder works from a copy.
**Not checked:** the real `server.py` import chain and the real digests (the stub booth gives other values), `pi-check` T2 and T11 against real references, the Pi, your clip, your camera.

### 2.4 OWNER COMMANDS
Run only after `APPROVED OPT0`. The clip already exists on both machines (decision 10), so there is no recording step. Stop at the first unexpected result.

**Mac: start**
```bash
cd /Users/gelerli/Desktop/glitch-booth-git
git switch dev && git pull --ff-only && git status -sb      # clean (docs/stages/OPT0.md may show); HEAD a034186 or later
git tag pre-OPT0 && git push origin pre-OPT0
git switch -c stage/OPT0
git add docs/stages/OPT0.md && git commit -m "OPT0: proposal approved" && git push -u origin stage/OPT0
shasum -a 256 tools/baseline.py tools/proof.py tuning.py      # b1ea60097df62336..., 0a5118c3ca6efdbb..., 275a7e187eeade13...
venv/bin/python tools/baseline.py pi-check OPT0 --before --sandbox
```
**Agent (after APPROVED OPT0, no git):** writes `tools/record_scene.py` exactly as in 2.2 and the `tools/baseline.py` diff of 2.2 on top of the current file, runs the tests of 2.3 (the real clip is not touched: it uses a dummy clip in `/tmp` and the code-made `face` scene), then
```bash
venv/bin/python tools/baseline.py pi-check OPT0 --sandbox                  # T1, T2, T4, T11 PASS; digests equal to BEFORE
venv/bin/python tools/baseline.py pi-check OPT0 --sandbox --scene face     # the scene row: PASS or NO REFERENCE (recorded only)
venv/bin/python tools/baseline.py watchdog                                 # PASS
```
and writes section 4 (report) with the exact `git diff` (added lines, plus the one touched line `frames[i % 8]`).
**Mac: review and commit**
```bash
git diff --stat                                              # tools/baseline.py, tools/record_scene.py, docs/stages/OPT0.md only
git add tools/baseline.py tools/record_scene.py docs/stages/OPT0.md
git commit -m "OPT0: realistic scenes (face, real), clip recorder, B17" && git push
# your clip on the Mac, one run through the tool (you, not the agent; no output of the pictures):
venv/bin/python tools/baseline.py digest --scene real | head -1     # twice; the same line both times; write it down
```
**Pi: BEFORE on dev** (the scene option does not exist on `dev`, so BEFORE is the usual one)
```bash
cd ~/glitchbooth && git switch dev && git pull --ff-only && git status -sb    # clean
sudo systemctl stop glitchbooth.service
LOG_DIR=/tmp/gb_check .venv/bin/python tools/baseline.py pi-check OPT0 --before   # all PASS
mv docs/stages/OPT0.md /tmp/OPT0_before.md
git fetch && git switch stage/OPT0 && git pull --ff-only
cat /tmp/OPT0_before.md >> docs/stages/OPT0.md
```
**Pi: AFTER**
```bash
LOG_DIR=/tmp/gb_check .venv/bin/python tools/baseline.py pi-check OPT0 --timing --scene real
# expected: T1, T2, T4 digest 26e04a98e011eb3979c89bfd, T11 PASS (the stage changes no booth code);
#           "INCONCLUSIVE T4 digest, scene real" with the line NO REFERENCE (recorded only) (the first run has nothing to compare with);
#           the scene timing block marked "(information only)": the first per-effect milliseconds on real frames
for i in 1 2; do LOG_DIR=/tmp/gb_check .venv/bin/python tools/baseline.py digest --scene face | head -1; done   # the same line twice
for i in 1 2; do LOG_DIR=/tmp/gb_check .venv/bin/python tools/baseline.py digest --scene real | head -1; done   # the same line twice; equal to the pi-check line; write it down
```
**Pi: live reference and the zero-code residual-gap snapshot** (same run; service started, one preview tab, all knobs as the tool asks)
```bash
sudo systemctl start glitchbooth.service
.venv/bin/python tools/baseline.py pi-check OPT0 --live --runs 3 --diag --label residual
# expected: max FPS about 8.85 or higher (DISP2 reference run 8.85), idle about 14.97; the --diag blocks list top -H, clocks, throttling
# optional, same state: 30 s lock profile at max knobs (py-spy is an outside diagnostic tool, D73):
sudo py-spy record --gil -d 30 -r 100 -o /tmp/max_gil.svg -p "$(systemctl show -p MainPID --value glitchbooth.service)"
```
Paste what you want to keep into section 7 of this file (never separate `.txt` files).
**Pi: push the record**
```bash
git add docs/stages/OPT0.md && git commit -m "OPT0: Pi results" && git push origin stage/OPT0
```
**After `accepted OPT0` (Mac)**
```bash
# bring both result files of the Pi (the live run is the last pi-check there; the scene file is separate and is not overwritten)
scp 'glitchbooth@<pi-address>:~/glitchbooth/docs/stages/.pi_result_pi_*OPT0.json' docs/stages/
venv/bin/python tools/baseline.py ref --update OPT0 --scene real            # shows scene_digests.real <null> -> <digest>; type yes
venv/bin/python tools/baseline.py ref --update OPT0 --include-live          # shows the live diff only (8.36 -> the new numbers); type yes
git add docs/baseline/reference.json && git commit -m "OPT0: scene and live references" && git push
```
then 13.1 steps 9 to 12 (prompt F, merge, sync). A second `pi-check <ID> --scene real` on the Pi in any later stage now compares with this reference.

### 2.5 Rollback
Before merge: `git switch dev` on either machine. After merge: `git revert --no-edit pre-OPT0..dev`, push, `git pull --ff-only` on the Pi. The stage changes only tools and one new tool file, so the booth never needs a restart for it. The clip and `reference.json` keys (new, optional) are harmless if the tool is reverted.

### 2.6 Risks and open decisions
| ID | Risk | Likelihood | Mitigation |
|---|---|---|---|
| R-1 | The recorder differs from the booth's real read path (colour conversion, size) | Low (copied step by step from `camera.py`, 15 Dec) | the first output line shows the negotiated mode; contact sheet check |
| R-2 | A digest on the clip differs between Mac and Pi (expected: Pi and Mac digests already differ for the default scenes, P3) | Certain | compare only before/after on the same machine; the Pi reference is taken on the Pi |
| R-3 | The clip is not representative (one person, one background) | Medium | `face` scene as a second view; re-record at the event |
| R-4 | The tool change breaks `pi-check` or `ref` | Low | add-on-top rule, default path tested, `watchdog` and all existing commands re-run |
| R-5 | The clip leaks (git, iCloud, Time Machine) | Low | recorder refuses to write inside the repo; folder outside; exclusions are yours |
| R-6 | `docs/PLAN.md` still says "two tool files only" | Done by the owner, 16 Dec | check only (section 8) |
| R-7 | The first scene digest has no BEFORE (the option does not exist on `dev`) | Certain | recorded only; determinism shown by two hand runs; the reference is set after acceptance |
| R-8 | The Pi result files are not on the Mac when `ref --update` runs | Medium | the explicit `scp` line in 2.4; the tool refuses and prints the path when the file is missing |
| R-9 | The stub-booth tests do not cover the real pipeline | Certain | the default path is unchanged by construction (2.2); Pi T4 and T11 against the real references |

**Decided (15 and 16 Dec 2026):** see section 1. **Open:** none.

## 3. Review (second agent)

## 4. Report (agent)  and  Pi verdict (agent, after the Pi record)

## 5. Sandbox record (MacBook)  <!-- written by pi-check --sandbox; do not edit -->

## 6. Pi record  <!-- written by pi-check on the Pi; do not edit -->

## 7. Manual runs and diagnostics

## 8. Acceptance (owner; agent drafts)
Date, accepted references (live reference, `scene_digests.real`), waivers, follow-ups.
**Plan updates for the owner exception (D88; done by the owner on 16 Dec 2026, check only):** **D88** in section 8 Decisions ("`tools/record_scene.py` is a third tool file by owner exception: it records the real test clip and is kept for later; D54 otherwise stands"); amend D54 where it is quoted: "Decided and in force" line (two tool files only), section 3.1 layout (`tools/ baseline.py proof.py`, and the mermaid box `tools/`), 12.0 rule 5, 13.4 review checklist ("no new test file"), and Part 0 rule 8 in section 15's copy and in Appendix C (and your local `AGENTS.md`), where "at most one extra file" already covers it once named. Also section 12.6/Appendix B if a new tool command is listed; the S12 docs tool listing.
Other plan sections made stale: 8b backlog (B17 done), 11 roadmap (OPT0 done), 12.9 row, 8a progress; `docs/BASELINE.md` (How to use: `--scene`).

## Pi results — BEFORE

- **Stage:** `OPT0`
- **Timestamp:** 2026-12-16 10:43:32
- **Mode:** pi
- **`tuning.py` hash:** `275a7e187eeade13`

| Check | Result |
|---|---|
| T1 py_compile | PASS |
| T2 import + startup | PASS |
| T4 digest | PASS |
| T11 ledger + warmup | PASS |

### `py_compile (54 files)`
```
compiled 54 file(s)
```
### `/home/glitchbooth/glitchbooth/.venv/bin/python -X importtime -c "..."`
```
GB_SYS_MODULES_ORDER=["config", "config.paths", "telemetry", "ops", "ops.logging_setup", "config.env", "config.settings", "tuning", "state", "core", "core.effects", "core.scale", "core.effects.ascii_matrix", "hardware", "hardware.camera", "ops.fsutil", "ops.shutdown", "ops.power", "ops.notice", "hardware.knobs", "ops.sysinfo", "core.effects.crt", "core.noise", "core.effects.bitwise_databend", "core.effects.block_shuffle", "core.effects.chroma_bleed", "core.effects.chroma_shift", "core.effects.contour_ripple", "core.effects.data_mosh", "core.effects.fisheye", "core.effects.jpeg_crush", "core.effects.melt", "core.effects.moire_overlay", "core.effects.packet_corruption", "core.effects.pixellation", "core.palettes", "core.effects.posterize", "core.effects.scanline_ridge", "core.effects.signal_drift", "core.effects.slice_glitch", "core.effects.vertical_roll", "core.pipeline", "ops.health", "server"]
disabled effects: []
legacy -X importtime order (diagnostic only): config, config.paths, telemetry, ops, ops.logging_setup, config.env, config.settings, tuning, state, core, core.effects, core.scale, core.effects.ascii_matrix, hardware.camera, ops.fsutil, ops.shutdown, ops.power, ops.notice, hardware.knobs, ops.sysinfo, core.effects.crt, core.noise, core.palettes, core.pipeline, ops.health, server
```
### `tools/baseline.py digest`
```
frames 275 pixel digest 26e04a98e011eb3979c89bfd
disabled effects: []
labels: ['ASCII Matrix', 'Signal Drift', 'Posterize', 'Scanline Ridge', 'Pixel Damage', 'Chroma Shift']
expected digest: 26e04a98e011eb3979c89bfd
```
### `tools/baseline.py ledger (+ --warmup)`
```
ledger vectors 60 digest 0c768d564d82eac4623d2586
wiring: 0:ascii_matrix|1:signal_drift+contour_ripple+fisheye+vertical_roll|2:posterize|3:scanline_ridge|4:pixel_damage+melt+data_mosh|5:chroma_shift+slice_glitch+packet_corruption+block_shuffle+chroma_bleed+bitwise_databend|w:vertical_roll=0.9-1,signal_drift=0-0.8,fisheye=0.7-1,contour_ripple=0.8-1,melt=0.35-1,data_mosh=0.2-1,packet_corruption=0.1-1,block_shuffle=0.7-1,bitwise_databend=0.9-1,chroma_bleed=0.5-1,chroma_shift=0.2-1
labels: ['ASCII Matrix', 'Signal Drift', 'Posterize', 'Scanline Ridge', 'Pixel Damage', 'Chroma Shift']
warmup frames 12 pixel digest ba3557c4f70739fcfbb01e30
expected ledger: 0c768d564d82eac4623d2586 | expected warmup: ba3557c4f70739fcfbb01e30
```

## Pi results

- **Stage:** `OPT0`
- **Timestamp:** 2026-12-16 10:49:55
- **Mode:** pi
- **`tuning.py` hash:** `275a7e187eeade13`

| Check | Result |
|---|---|
| T1 py_compile | PASS |
| T2 import + startup | PASS |
| T4 digest | PASS |
| T11 ledger + warmup | PASS |
| T4 digest, scene real | INCONCLUSIVE |
| T5 timing | PASS |

**Thresholds used:**
- Proposal P7 (Plan 12.5): per-effect mean <= ref + max(10%, 0.5 ms); whole pipeline@1023 <= ref + 5%

### `py_compile (54 files)`
```
compiled 54 file(s)
```
### `/home/glitchbooth/glitchbooth/.venv/bin/python -X importtime -c "..."`
```
GB_SYS_MODULES_ORDER=["config", "config.paths", "telemetry", "ops", "ops.logging_setup", "config.env", "config.settings", "tuning", "state", "core", "core.effects", "core.scale", "core.effects.ascii_matrix", "hardware", "hardware.camera", "ops.fsutil", "ops.shutdown", "ops.power", "ops.notice", "hardware.knobs", "ops.sysinfo", "core.effects.crt", "core.noise", "core.effects.bitwise_databend", "core.effects.block_shuffle", "core.effects.chroma_bleed", "core.effects.chroma_shift", "core.effects.contour_ripple", "core.effects.data_mosh", "core.effects.fisheye", "core.effects.jpeg_crush", "core.effects.melt", "core.effects.moire_overlay", "core.effects.packet_corruption", "core.effects.pixellation", "core.palettes", "core.effects.posterize", "core.effects.scanline_ridge", "core.effects.signal_drift", "core.effects.slice_glitch", "core.effects.vertical_roll", "core.pipeline", "ops.health", "server"]
disabled effects: []
legacy -X importtime order (diagnostic only): config, config.paths, telemetry, ops, ops.logging_setup, config.env, config.settings, tuning, state, core, core.effects, core.scale, core.effects.ascii_matrix, hardware.camera, ops.fsutil, ops.shutdown, ops.power, ops.notice, hardware.knobs, ops.sysinfo, core.effects.crt, core.noise, core.palettes, core.pipeline, ops.health, server
```
### `tools/baseline.py digest`
```
frames 275 pixel digest 26e04a98e011eb3979c89bfd
disabled effects: []
labels: ['ASCII Matrix', 'Signal Drift', 'Posterize', 'Scanline Ridge', 'Pixel Damage', 'Chroma Shift']
expected digest: 26e04a98e011eb3979c89bfd
```
### `tools/baseline.py ledger (+ --warmup)`
```
ledger vectors 60 digest 0c768d564d82eac4623d2586
wiring: 0:ascii_matrix|1:signal_drift+contour_ripple+fisheye+vertical_roll|2:posterize|3:scanline_ridge|4:pixel_damage+melt+data_mosh|5:chroma_shift+slice_glitch+packet_corruption+block_shuffle+chroma_bleed+bitwise_databend|w:vertical_roll=0.9-1,signal_drift=0-0.8,fisheye=0.7-1,contour_ripple=0.8-1,melt=0.35-1,data_mosh=0.2-1,packet_corruption=0.1-1,block_shuffle=0.7-1,bitwise_databend=0.9-1,chroma_bleed=0.5-1,chroma_shift=0.2-1
labels: ['ASCII Matrix', 'Signal Drift', 'Posterize', 'Scanline Ridge', 'Pixel Damage', 'Chroma Shift']
warmup frames 12 pixel digest ba3557c4f70739fcfbb01e30
expected ledger: 0c768d564d82eac4623d2586 | expected warmup: ba3557c4f70739fcfbb01e30
```
### `tools/baseline.py digest --scene real`
```
frames 275 pixel digest 59ec3628338bb6a400cbebd5
disabled effects: []
labels: ['ASCII Matrix', 'Signal Drift', 'Posterize', 'Scanline Ridge', 'Pixel Damage', 'Chroma Shift']
scene: real
NO REFERENCE (recorded only)
```
### `tools/baseline.py timing`
```
effect timing, 80 frames each, milliseconds per call (effect code only)
effect              knob     mean      p95      max   mean@512
scanline_ridge         3    13.19    13.24    13.37      20.33
pixellation            4     0.62     0.63     0.63       0.63
vertical_roll          1     0.08     0.08     0.08       0.00
signal_drift           1     1.47     1.51     1.51       1.44
fisheye                1     8.00     8.03     8.72       0.00
contour_ripple         1     5.24     5.27     5.37       0.00
melt                   4    15.92    16.30    16.46       2.97
data_mosh              4     0.22     0.24     0.25       0.21
packet_corruption      5     1.41     2.08     2.11       1.13
block_shuffle          5     0.22     0.53     1.00       0.00
ascii_matrix           0     7.40     7.55     7.58       7.40
bitwise_databend       5     1.87     1.92     2.00       0.00
posterize              2     8.31     8.37     8.54       8.20
chroma_bleed           5     4.60     5.50     5.51       0.00
chroma_shift           5     2.58     2.62     2.65       2.52
slice_glitch           5     0.03     0.08     0.09       0.01
crt overlay            -     0.70     0.72     0.73
moire overlay          -     0.00     0.00     0.00
sum of the effects above at max + crt + moire: 71.85 ms
whole pipeline, all knobs 1023  mean   83.48  p95   84.43  max   85.03 ms  -> at most 12.0 frames per second
whole pipeline, all knobs 512   mean   55.96  p95   57.70  max   57.76 ms  -> at most 17.9 frames per second
whole pipeline, all knobs 0     mean    0.74  p95    0.76  max    0.80 ms  -> at most 1354.7 frames per second
```
### `tools/baseline.py timing --scene real (information only)`
```
effect timing, 80 frames each, milliseconds per call (effect code only)
effect              knob     mean      p95      max   mean@512
scanline_ridge         3    13.65    13.71    13.79      20.66
pixellation            4     0.62     0.63     0.66       0.63
vertical_roll          1     0.08     0.09     0.09       0.00
signal_drift           1     1.47     1.50     1.51       1.43
fisheye                1     8.07     8.14     8.34       0.00
contour_ripple         1     5.31     5.35     5.48       0.00
melt                   4    17.51    17.99    18.06       2.34
data_mosh              4     8.73     9.11     9.83       8.27
packet_corruption      5     1.42     2.11     2.13       1.14
block_shuffle          5     0.22     0.53     0.99       0.00
ascii_matrix           0     6.91     7.04     7.08       6.96
bitwise_databend       5     1.87     1.95     1.96       0.00
posterize              2     8.30     8.34     8.49       8.22
chroma_bleed           5     4.64     5.47     5.55       0.00
chroma_shift           5     2.60     2.65     2.70       2.55
slice_glitch           5     0.03     0.08     0.10       0.01
crt overlay            -     0.70     0.72     0.73
moire overlay          -     0.00     0.00     0.00
sum of the effects above at max + crt + moire: 82.13 ms
whole pipeline, all knobs 1023  mean   84.23  p95   85.42  max   86.54 ms  -> at most 11.9 frames per second
whole pipeline, all knobs 512   mean   55.27  p95   56.34  max   56.69 ms  -> at most 18.1 frames per second
whole pipeline, all knobs 0     mean    0.74  p95    0.76  max    0.78 ms  -> at most 1352.4 frames per second
```

## Pi results

- **Stage:** `OPT0`
- **Timestamp:** 2026-12-16 11:01:02
- **Mode:** pi
- **`tuning.py` hash:** `275a7e187eeade13`

| Check | Result |
|---|---|
| T6 live | FAIL |

**Thresholds used:**
- D27 (Plan 12.5), median of 3 runs: FPS >= 90% of reference, RSS <= +10 MB, temperature <= +3 C for max and idle

### `tools/baseline.py pi-check --live --runs 3 --diag --label residual`
```
FAIL live: cannot reach http://localhost:5000/state (<urlopen error [Errno 111] Connection refused>)
```

## Pi results

- **Stage:** `OPT0`
- **Timestamp:** 2026-12-16 12:11:55
- **Mode:** pi
- **`tuning.py` hash:** `275a7e187eeade13`

| Check | Result |
|---|---|
| T6 live | INCONCLUSIVE |

**Thresholds used:**
- D27 (Plan 12.5), median of 3 runs: FPS >= 90% of reference, RSS <= +10 MB, temperature <= +3 C for max and idle

### `tools/baseline.py pi-check --live --runs 3 --diag --label residual`
```
Service control: the tool does not start or stop the service.
run 1 max: {'fps': 0.0, 'frame_id_advanced': False, 'rss': 304.89, 'temp': 63.1, 'elapsed': 60.00226545333862}
NO PREVIEW TAB? frame_id did not move
=== RUN 1/3 MAX diagnostics [residual] ===
top -H, second snapshot (first 25 lines):
top - 11:04:03 up  1:00,  2 users,  load average: 0.97, 0.37, 0.29
Threads: 184 total,   2 running, 182 sleeping,   0 stopped,   0 zombie
%Cpu(s): 34.6 us,  2.4 sy,  0.0 ni, 62.3 id,  0.0 wa,  0.0 hi,  0.7 si,  0.0 st 
MiB Mem :    988.5 total,    140.5 free,    490.2 used,    469.4 buff/cache     
MiB Swap:    988.0 total,    988.0 free,      0.0 used.    498.3 avail Mem 

    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND
   2368 glitchb+  20   0 2536208 312560 101840 R  92.4  30.9   0:46.10 python
   2356 glitchb+  20   0 2536208 312560 101840 S  40.8  30.9   1:10.59 python
   2370 glitchb+  20   0 2536208 312560 101840 S   3.0  30.9   0:04.18 python
   2390 root       0 -20       0      0      0 I   2.0   0.0   0:01.42 kworker/u17:0-uvcvideo
   2397 root       0 -20       0      0      0 I   2.0   0.0   0:02.48 kworker/u17:1-uvcvideo
   2523 root       0 -20       0      0      0 I   1.4   0.0   0:00.56 kworker/u17:2-uvcvideo
   2388 glitchb+  20   0 2536208 312560 101840 S   0.8  30.9   0:01.11 SDLAudioP2
   2088 root       0 -20       0      0      0 I   0.6   0.0   0:03.47 kworker/u17:3-brcmf_wq/mmc1:0001:1
    994 glitchb+  20   0   22288   8144   5232 S   0.4   0.8   0:00.11 sshd-session
   2346 root      20   0       0      0      0 I   0.4   0.0   0:00.04 kworker/0:0-events_power_efficient
      1 root      20   0   25936  15296  10352 S   0.2   1.5   0:02.52 systemd
     16 root      20   0       0      0      0 I   0.2   0.0   0:01.64 rcu_preempt
   1685 root      20   0       0      0      0 I   0.2   0.0   0:00.74 kworker/u16:1-v3d_render
   2372 glitchb+  20   0 2536208 312560 101840 S   0.2  30.9   0:00.07 python
   2387 glitchb+  39  19 2536208 312560 101840 S   0.2  30.9   0:00.59 SDLHotplugALSA
   2389 glitchb+  20   0 2536208 312560 101840 S   0.2  30.9   0:00.07 python
   2392 root      20   0       0      0      0 I   0.2   0.0   0:00.17 kworker/u16:3-v3d_render
   2536 glitchb+  20   0   10512   5680   3328 R   0.2   0.6   0:00.02 top
whole-system top, second snapshot (header and first 15 processes):
top - 11:04:08 up  1:01,  2 users,  load average: 1.05, 0.40, 0.30
Tasks: 151 total,   1 running, 150 sleeping,   0 stopped,   0 zombie
%Cpu(s): 34.6 us,  1.7 sy,  0.1 ni, 63.0 id,  0.0 wa,  0.0 hi,  0.6 si,  0.0 st 
MiB Mem :    988.5 total,    144.9 free,    490.6 used,    464.6 buff/cache     
MiB Swap:    988.0 total,    988.0 free,      0.0 used.    497.9 avail Mem 

    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND
   2356 glitchb+  20   0 2536208 312160 101440 S 137.7  30.8   2:10.31 python
   2397 root       0 -20       0      0      0 I   2.8   0.0   0:02.63 kworker/u17:1-uvcvideo
   2390 root       0 -20       0      0      0 I   2.0   0.0   0:01.52 kworker/u17:0-uvcvideo
   2523 root       0 -20       0      0      0 I   1.2   0.0   0:00.62 kworker/u17:2-uvcvideo
     16 root      20   0       0      0      0 I   0.2   0.0   0:01.65 rcu_preempt
   1685 root      20   0       0      0      0 I   0.2   0.0   0:00.75 kworker/u16:1-v3d_render
   2392 root      20   0       0      0      0 I   0.2   0.0   0:00.18 kworker/u16:3-v3d_render
   2540 glitchb+  20   0   10496   5696   3312 R   0.2   0.6   0:00.01 top
      1 root      20   0   25936  15296  10352 S   0.0   1.5   0:02.52 systemd
      2 root      20   0       0      0      0 S   0.0   0.0   0:00.00 kthreadd
      3 root      20   0       0      0      0 S   0.0   0.0   0:00.00 pool_workqueue_release
      4 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-rcu_gp
      5 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-sync_wq
      6 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-kvfree_rcu_reclaim
      7 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-slub_flushwq
vcgencmd samples (three each):
sample 1 get_throttled: throttled=0x0
sample 1 measure_clock arm: frequency(0)=2400030464
sample 1 measure_temp: temp=62.0'C
sample 2 get_throttled: throttled=0x0
sample 2 measure_clock arm: frequency(0)=2400037120
sample 2 measure_temp: temp=61.5'C
sample 3 get_throttled: throttled=0x0
sample 3 measure_clock arm: frequency(0)=2400037120
sample 3 measure_temp: temp=61.5'C
kernel under-voltage/throttling check: no matching lines found
run 1 idle: {'fps': 0.0, 'frame_id_advanced': False, 'rss': 305.78, 'temp': 55.4, 'elapsed': 60.00168061256409}
NO PREVIEW TAB? frame_id did not move
=== RUN 1/3 IDLE diagnostics [residual] ===
top -H, second snapshot (first 25 lines):
top - 11:05:24 up  1:02,  2 users,  load average: 1.18, 0.60, 0.38
Threads: 185 total,   1 running, 184 sleeping,   0 stopped,   0 zombie
%Cpu(s): 10.8 us,  1.1 sy,  0.2 ni, 87.5 id,  0.0 wa,  0.0 hi,  0.4 si,  0.0 st 
MiB Mem :    988.5 total,    147.8 free,    487.4 used,    464.8 buff/cache     
MiB Swap:    988.0 total,    988.0 free,      0.0 used.    501.1 avail Mem 

    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND
   2356 glitchb+  20   0 2537120 313120 101440 S  36.7  30.9   1:42.61 python
   2368 glitchb+  20   0 2537120 313120 101440 S   3.0  30.9   1:48.69 python
   2370 glitchb+  20   0 2537120 313120 101440 S   2.0  30.9   0:06.51 python
   2397 root       0 -20       0      0      0 I   2.0   0.0   0:03.50 kworker/u17:1-uvcvideo
   2390 root       0 -20       0      0      0 I   1.8   0.0   0:02.58 kworker/u17:0-uvcvideo
   2088 root       0 -20       0      0      0 I   1.0   0.0   0:04.45 kworker/u17:3-uvcvideo
   2388 glitchb+  20   0 2537120 313120 101440 S   0.8  30.9   0:01.73 SDLAudioP2
   2387 glitchb+  39  19 2537120 313120 101440 S   0.4  30.9   0:00.94 SDLHotplugALSA
     16 root      20   0       0      0      0 I   0.2   0.0   0:01.76 rcu_preempt
    994 glitchb+  20   0   22288   8144   5232 S   0.2   0.8   0:00.12 sshd-session
   2318 root      20   0       0      0      0 I   0.2   0.0   0:00.08 kworker/u16:2-v3d_render
   2362 glitchb+  20   0 2537120 313120 101440 S   0.2  30.9   0:00.02 python
   2523 root       0 -20       0      0      0 I   0.2   0.0   0:01.85 kworker/u17:2-uvcvideo
   2590 glitchb+  20   0   10512   5680   3344 R   0.2   0.6   0:00.01 top
      1 root      20   0   25936  15296  10352 S   0.0   1.5   0:02.54 systemd
      2 root      20   0       0      0      0 S   0.0   0.0   0:00.00 kthreadd
      3 root      20   0       0      0      0 S   0.0   0.0   0:00.00 pool_workqueue_release
      4 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-rcu_gp
whole-system top, second snapshot (header and first 15 processes):
top - 11:05:29 up  1:02,  2 users,  load average: 1.17, 0.60, 0.38
Tasks: 153 total,   1 running, 152 sleeping,   0 stopped,   0 zombie
%Cpu(s): 10.7 us,  1.6 sy,  0.1 ni, 87.5 id,  0.0 wa,  0.0 hi,  0.3 si,  0.0 st 
MiB Mem :    988.5 total,    147.2 free,    488.0 used,    464.8 buff/cache     
MiB Swap:    988.0 total,    988.0 free,      0.0 used.    500.5 avail Mem 

    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND
   2356 glitchb+  20   0 2537120 313120 101440 S  43.0  30.9   3:43.46 python
   2390 root       0 -20       0      0      0 I   1.8   0.0   0:02.68 kworker/u17:0-uvcvideo
   2088 root       0 -20       0      0      0 I   1.4   0.0   0:04.52 kworker/u17:3-uvcvideo
   2523 root       0 -20       0      0      0 I   1.2   0.0   0:01.91 kworker/u17:2-uvcvideo
      1 root      20   0   25936  15296  10352 S   0.2   1.5   0:02.55 systemd
   1685 root      20   0       0      0      0 I   0.2   0.0   0:00.85 kworker/u16:1-v3d_render
   2399 glitchb+  20   0   36528  29616  12288 S   0.2   2.9   0:00.16 python
      2 root      20   0       0      0      0 S   0.0   0.0   0:00.00 kthreadd
      3 root      20   0       0      0      0 S   0.0   0.0   0:00.00 pool_workqueue_release
      4 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-rcu_gp
      5 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-sync_wq
      6 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-kvfree_rcu_reclaim
      7 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-slub_flushwq
      8 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-netns
      9 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-quota_events_unbound
vcgencmd samples (three each):
sample 1 get_throttled: throttled=0x0
sample 1 measure_clock arm: frequency(0)=1800018688
sample 1 measure_temp: temp=57.1'C
sample 2 get_throttled: throttled=0x0
sample 2 measure_clock arm: frequency(0)=1800028544
sample 2 measure_temp: temp=58.7'C
sample 3 get_throttled: throttled=0x0
sample 3 measure_clock arm: frequency(0)=1800018688
sample 3 measure_temp: temp=57.1'C
kernel under-voltage/throttling check: no matching lines found
run 2 max: {'fps': 0.0, 'frame_id_advanced': False, 'rss': 306.41, 'temp': 62.0, 'elapsed': 60.00243258476257}
NO PREVIEW TAB? frame_id did not move
=== RUN 2/3 MAX diagnostics [residual] ===
top -H, second snapshot (first 25 lines):
top - 11:11:41 up  1:08,  2 users,  load average: 1.25, 0.76, 0.50
Threads: 186 total,   3 running, 183 sleeping,   0 stopped,   0 zombie
%Cpu(s): 34.7 us,  1.7 sy,  0.1 ni, 62.8 id,  0.0 wa,  0.0 hi,  0.8 si,  0.0 st 
MiB Mem :    988.5 total,    125.1 free,    506.7 used,    495.6 buff/cache     
MiB Swap:    988.0 total,    962.3 free,     25.7 used.    481.8 avail Mem 

    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND
   2787 glitchb+  20   0 2537648 313712 101632 R  92.0  31.0   0:54.30 python
   2776 glitchb+  20   0 2537648 313712 101632 R  41.7  31.0   0:31.50 python
   2788 glitchb+  20   0 2537648 313712 101632 S   3.2  31.0   0:02.23 python
   2390 root       0 -20       0      0      0 I   3.0   0.0   0:07.97 kworker/u17:0-uvcvideo
   2397 root       0 -20       0      0      0 I   1.8   0.0   0:08.55 kworker/u17:1-uvcvideo
   2836 root       0 -20       0      0      0 I   1.4   0.0   0:00.36 kworker/u17:4-uvcvideo
   2807 glitchb+  20   0 2537648 313712 101632 S   0.8  31.0   0:00.58 SDLAudioP2
   2806 glitchb+  39  19 2537648 313712 101632 S   0.6  31.0   0:00.27 SDLHotplugALSA
     16 root      20   0       0      0      0 I   0.2   0.0   0:02.08 rcu_preempt
    515 root      20   0       0      0      0 S   0.2   0.0   0:00.13 brcmf_wdog/mmc1:0001:1
    641 avahi     20   0    6080   3600   2976 S   0.2   0.4   0:00.44 avahi-daemon
    994 glitchb+  20   0   22288   7376   5232 S   0.2   0.7   0:00.15 sshd-session
   1685 root      20   0       0      0      0 I   0.2   0.0   0:01.11 kworker/u16:1-v3d_render
   2714 root      20   0       0      0      0 I   0.2   0.0   0:00.07 kworker/0:1-events_power_efficient
   2845 glitchb+  20   0   10512   5696   3344 R   0.2   0.6   0:00.02 top
      1 root      20   0   25936  14512  10352 S   0.0   1.4   0:02.67 systemd
      2 root      20   0       0      0      0 S   0.0   0.0   0:00.01 kthreadd
      3 root      20   0       0      0      0 S   0.0   0.0   0:00.00 pool_workqueue_release
whole-system top, second snapshot (header and first 15 processes):
top - 11:11:47 up  1:08,  2 users,  load average: 1.23, 0.77, 0.50
Tasks: 154 total,   2 running, 152 sleeping,   0 stopped,   0 zombie
%Cpu(s): 33.5 us,  1.6 sy,  0.0 ni, 64.1 id,  0.0 wa,  0.0 hi,  0.7 si,  0.0 st 
MiB Mem :    988.5 total,    125.0 free,    506.7 used,    495.6 buff/cache     
MiB Swap:    988.0 total,    962.3 free,     25.7 used.    481.8 avail Mem 

    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND
   2776 glitchb+  20   0 2537648 313728 101632 R 135.8  31.0   1:36.53 python
   2836 root       0 -20       0      0      0 I   3.0   0.0   0:00.51 kworker/u17:4-uvcvideo
   2390 root       0 -20       0      0      0 I   1.6   0.0   0:08.06 kworker/u17:0-uvcvideo
   2397 root       0 -20       0      0      0 I   0.8   0.0   0:08.59 kworker/u17:1-uvcvideo
      1 root      20   0   25936  14512  10352 S   0.2   1.4   0:02.67 systemd
     16 root      20   0       0      0      0 I   0.2   0.0   0:02.09 rcu_preempt
   1685 root      20   0       0      0      0 I   0.2   0.0   0:01.12 kworker/u16:1-v3d_render
   2392 root      20   0       0      0      0 I   0.2   0.0   0:00.41 kworker/u16:3-v3d_render
   2848 glitchb+  20   0   10496   5680   3344 R   0.2   0.6   0:00.01 top
      2 root      20   0       0      0      0 S   0.0   0.0   0:00.01 kthreadd
      3 root      20   0       0      0      0 S   0.0   0.0   0:00.00 pool_workqueue_release
      4 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-rcu_gp
      5 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-sync_wq
      6 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-kvfree_rcu_reclaim
      7 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-slub_flushwq
vcgencmd samples (three each):
sample 1 get_throttled: throttled=0x0
sample 1 measure_clock arm: frequency(0)=2400027136
sample 1 measure_temp: temp=61.5'C
sample 2 get_throttled: throttled=0x0
sample 2 measure_clock arm: frequency(0)=2400020480
sample 2 measure_temp: temp=61.5'C
sample 3 get_throttled: throttled=0x0
sample 3 measure_clock arm: frequency(0)=2400020480
sample 3 measure_temp: temp=62.0'C
kernel under-voltage/throttling check: no matching lines found
run 2 idle: {'fps': 0.0, 'frame_id_advanced': False, 'rss': 307.14, 'temp': 57.6, 'elapsed': 60.00274705886841}
NO PREVIEW TAB? frame_id did not move
=== RUN 2/3 IDLE diagnostics [residual] ===
top -H, second snapshot (first 25 lines):
top - 11:24:10 up  1:21,  2 users,  load average: 1.26, 1.34, 1.02
Threads: 181 total,   1 running, 180 sleeping,   0 stopped,   0 zombie
%Cpu(s): 10.4 us,  1.3 sy,  0.1 ni, 87.8 id,  0.0 wa,  0.0 hi,  0.5 si,  0.0 st 
MiB Mem :    988.5 total,    149.7 free,    473.4 used,    472.2 buff/cache     
MiB Swap:    988.0 total,    962.3 free,     25.7 used.    515.1 avail Mem 

    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND
   2776 glitchb+  20   0 2537648 314512 101776 S  36.1  31.1   5:33.25 python
   2787 glitchb+  20   0 2537648 314512 101776 S   3.0  31.1  12:14.21 python
   2523 root       0 -20       0      0      0 I   2.4   0.0   0:09.81 kworker/u17:2-uvcvideo
   2788 glitchb+  20   0 2537648 314512 101776 S   2.0  31.1   0:25.65 python
   2390 root       0 -20       0      0      0 I   1.6   0.0   0:15.97 kworker/u17:0-uvcvideo
   2807 glitchb+  20   0 2537648 314512 101776 S   0.6  31.1   0:06.79 SDLAudioP2
   2806 glitchb+  39  19 2537648 314512 101776 S   0.4  31.1   0:03.45 SDLHotplugALSA
    994 glitchb+  20   0   22288   7360   5216 S   0.2   0.7   0:00.16 sshd-session
   2397 root       0 -20       0      0      0 I   0.2   0.0   0:17.45 kworker/u17:1-uvcvideo
   2739 root      20   0       0      0      0 I   0.2   0.0   0:00.06 kworker/2:1-mm_percpu_wq
      1 root      20   0   25936  14448  10288 S   0.0   1.4   0:02.96 systemd
      2 root      20   0       0      0      0 S   0.0   0.0   0:00.01 kthreadd
      3 root      20   0       0      0      0 S   0.0   0.0   0:00.00 pool_workqueue_release
      4 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-rcu_gp
      5 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-sync_wq
      6 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-kvfree_rcu_reclaim
      7 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-slub_flushwq
      8 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-netns
whole-system top, second snapshot (header and first 15 processes):
top - 11:24:15 up  1:21,  2 users,  load average: 1.16, 1.31, 1.01
Tasks: 149 total,   1 running, 148 sleeping,   0 stopped,   0 zombie
%Cpu(s): 10.7 us,  1.4 sy,  0.1 ni, 87.5 id,  0.0 wa,  0.0 hi,  0.2 si,  0.0 st 
MiB Mem :    988.5 total,    148.6 free,    474.5 used,    472.2 buff/cache     
MiB Swap:    988.0 total,    962.3 free,     25.7 used.    514.0 avail Mem 

    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND
   2776 glitchb+  20   0 2537648 314512 101776 S  42.3  31.1  18:27.77 python
   2523 root       0 -20       0      0      0 I   3.0   0.0   0:09.96 kworker/u17:2-uvcvideo
   2390 root       0 -20       0      0      0 I   1.2   0.0   0:16.04 kworker/u17:0-uvcvideo
     16 root      20   0       0      0      0 I   0.2   0.0   0:03.24 rcu_preempt
   1685 root      20   0       0      0      0 I   0.2   0.0   0:01.91 kworker/u16:1-v3d_render
   2664 root      20   0       0      0      0 I   0.2   0.0   0:00.58 kworker/u16:0-v3d_bin
      1 root      20   0   25936  14448  10288 S   0.0   1.4   0:02.96 systemd
      2 root      20   0       0      0      0 S   0.0   0.0   0:00.01 kthreadd
      3 root      20   0       0      0      0 S   0.0   0.0   0:00.00 pool_workqueue_release
      4 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-rcu_gp
      5 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-sync_wq
      6 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-kvfree_rcu_reclaim
      7 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-slub_flushwq
      8 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-netns
      9 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-quota_events_unbound
vcgencmd samples (three each):
sample 1 get_throttled: throttled=0x0
sample 1 measure_clock arm: frequency(0)=1900022784
sample 1 measure_temp: temp=59.3'C
sample 2 get_throttled: throttled=0x0
sample 2 measure_clock arm: frequency(0)=1800022016
sample 2 measure_temp: temp=59.8'C
sample 3 get_throttled: throttled=0x0
sample 3 measure_clock arm: frequency(0)=1800015360
sample 3 measure_temp: temp=59.3'C
kernel under-voltage/throttling check: no matching lines found
run 3 max: {'fps': 0.0, 'frame_id_advanced': False, 'rss': 305.8, 'temp': 63.1, 'elapsed': 60.00466799736023}
NO PREVIEW TAB? frame_id did not move
=== RUN 3/3 MAX diagnostics [residual] ===
top -H, second snapshot (first 25 lines):
top - 11:40:30 up  1:37,  2 users,  load average: 0.71, 0.61, 0.71
Threads: 182 total,   3 running, 179 sleeping,   0 stopped,   0 zombie
%Cpu(s): 33.6 us,  1.6 sy,  0.1 ni, 64.1 id,  0.0 wa,  0.0 hi,  0.7 si,  0.0 st 
MiB Mem :    988.5 total,    126.0 free,    473.4 used,    496.0 buff/cache     
MiB Swap:    988.0 total,    962.3 free,     25.7 used.    515.2 avail Mem 

    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND
   3773 glitchb+  20   0 2537216 311056 101552 R  92.6  30.7   0:14.39 python
   3761 glitchb+  20   0 2537216 311056 101552 R  35.9  30.7   0:10.11 python
   3774 glitchb+  20   0 2537216 311056 101552 S   3.0  30.7   0:00.63 python
   3749 root       0 -20       0      0      0 I   2.0   0.0   0:00.36 kworker/u17:4-uvcvideo
   2397 root       0 -20       0      0      0 I   1.6   0.0   0:25.65 kworker/u17:1-uvcvideo
   2523 root       0 -20       0      0      0 I   1.6   0.0   0:16.93 kworker/u17:2-uvcvideo
   3792 glitchb+  20   0 2537216 311056 101552 S   1.0  30.7   0:00.17 SDLAudioP2
   3450 root      20   0       0      0      0 I   0.4   0.0   0:00.07 kworker/0:2-events_power_efficient
   3791 glitchb+  39  19 2537216 311056 101552 S   0.4  30.7   0:00.09 SDLHotplugALSA
     16 root      20   0       0      0      0 I   0.2   0.0   0:03.92 rcu_preempt
    994 glitchb+  20   0   22288   7360   5216 S   0.2   0.7   0:00.18 sshd-session
   3330 root      20   0       0      0      0 I   0.2   0.0   0:00.46 kworker/u16:3-v3d_render
   3805 glitchb+  20   0   10512   5728   3328 R   0.2   0.6   0:00.01 top
      1 root      20   0   25936  14448  10288 S   0.0   1.4   0:03.24 systemd
      2 root      20   0       0      0      0 S   0.0   0.0   0:00.01 kthreadd
      3 root      20   0       0      0      0 S   0.0   0.0   0:00.00 pool_workqueue_release
      4 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-rcu_gp
      5 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-sync_wq
whole-system top, second snapshot (header and first 15 processes):
top - 11:40:36 up  1:37,  2 users,  load average: 0.74, 0.62, 0.71
Tasks: 151 total,   1 running, 150 sleeping,   0 stopped,   0 zombie
%Cpu(s): 33.8 us,  1.3 sy,  0.1 ni, 64.2 id,  0.1 wa,  0.0 hi,  0.5 si,  0.0 st 
MiB Mem :    988.5 total,    121.7 free,    477.7 used,    496.1 buff/cache     
MiB Swap:    988.0 total,    962.3 free,     25.7 used.    510.8 avail Mem 

    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND
   3761 glitchb+  20   0 2537216 312112 101552 S 135.6  30.8   0:32.89 python
   2523 root       0 -20       0      0      0 I   2.4   0.0   0:17.06 kworker/u17:2-uvcvideo
   2390 root       0 -20       0      0      0 I   1.2   0.0   0:29.35 kworker/u17:0-uvcvideo
   3749 root       0 -20       0      0      0 I   0.6   0.0   0:00.39 kworker/u17:4-uvcvideo
   2397 root       0 -20       0      0      0 I   0.4   0.0   0:25.67 kworker/u17:1-uvcvideo
     16 root      20   0       0      0      0 I   0.2   0.0   0:03.93 rcu_preempt
     50 root      20   0       0      0      0 S   0.2   0.0   0:00.13 kcompactd0
   3596 root      20   0       0      0      0 I   0.2   0.0   0:00.31 kworker/u16:0-v3d_render
      1 root      20   0   25936  14448  10288 S   0.0   1.4   0:03.24 systemd
      2 root      20   0       0      0      0 S   0.0   0.0   0:00.01 kthreadd
      3 root      20   0       0      0      0 S   0.0   0.0   0:00.00 pool_workqueue_release
      4 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-rcu_gp
      5 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-sync_wq
      6 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-kvfree_rcu_reclaim
      7 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-slub_flushwq
vcgencmd samples (three each):
sample 1 get_throttled: throttled=0x0
sample 1 measure_clock arm: frequency(0)=2400027136
sample 1 measure_temp: temp=62.6'C
sample 2 get_throttled: throttled=0x0
sample 2 measure_clock arm: frequency(0)=2400023808
sample 2 measure_temp: temp=62.0'C
sample 3 get_throttled: throttled=0x0
sample 3 measure_clock arm: frequency(0)=2400027136
sample 3 measure_temp: temp=63.1'C
kernel under-voltage/throttling check: no matching lines found
run 3 idle: {'fps': 0.0, 'frame_id_advanced': False, 'rss': 304.09, 'temp': 58.7, 'elapsed': 60.00163722038269}
NO PREVIEW TAB? frame_id did not move
=== RUN 3/3 IDLE diagnostics [residual] ===
top -H, second snapshot (first 25 lines):
top - 12:03:10 up  2:00,  2 users,  load average: 1.15, 1.35, 1.26
Threads: 180 total,   3 running, 177 sleeping,   0 stopped,   0 zombie
%Cpu(s):  9.5 us,  1.6 sy,  0.0 ni, 88.4 id,  0.0 wa,  0.0 hi,  0.4 si,  0.0 st 
MiB Mem :    988.5 total,    171.2 free,    461.1 used,    460.7 buff/cache     
MiB Swap:    988.0 total,    948.6 free,     39.4 used.    527.4 avail Mem 

    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND
   3761 glitchb+  20   0 2537216 311344  98048 R  32.3  30.8   8:21.38 python
   3773 glitchb+  20   0 2537216 311344  98048 S   3.2  30.8  21:04.90 python
   2523 root       0 -20       0      0      0 I   2.2   0.0   0:37.24 kworker/u17:2-uvcvideo
   3774 glitchb+  20   0 2537216 311344  98048 S   1.8  30.8   0:39.60 python
   4396 root       0 -20       0      0      0 R   1.4   0.0   0:03.17 kworker/u17:0+uvcvideo
   3749 root       0 -20       0      0      0 I   0.6   0.0   0:15.14 kworker/u17:4-brcmf_wq/mmc1:0001:1
   3791 glitchb+  39  19 2537216 311344  98048 S   0.6  30.8   0:05.40 SDLHotplugALSA
   3792 glitchb+  20   0 2537216 311344  98048 S   0.6  30.8   0:09.93 SDLAudioP2
    641 avahi     20   0    6080   3600   2976 S   0.2   0.4   0:00.89 avahi-daemon
   3025 root      20   0       0      0      0 I   0.2   0.0   0:02.42 kworker/u16:2-v3d_render
   4113 root      20   0       0      0      0 I   0.2   0.0   0:00.60 kworker/u16:1-v3d_render
   4515 glitchb+  20   0   10512   5648   3312 R   0.2   0.6   0:00.01 top
      1 root      20   0   25936  14144  10192 S   0.0   1.4   0:03.71 systemd
      2 root      20   0       0      0      0 S   0.0   0.0   0:00.01 kthreadd
      3 root      20   0       0      0      0 S   0.0   0.0   0:00.00 pool_workqueue_release
      4 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-rcu_gp
      5 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-sync_wq
      6 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-kvfree_rcu_reclaim
whole-system top, second snapshot (header and first 15 processes):
top - 12:03:15 up  2:00,  2 users,  load average: 1.14, 1.34, 1.26
Tasks: 148 total,   1 running, 147 sleeping,   0 stopped,   0 zombie
%Cpu(s):  9.4 us,  1.2 sy,  0.1 ni, 89.0 id,  0.0 wa,  0.0 hi,  0.4 si,  0.0 st 
MiB Mem :    988.5 total,    171.5 free,    460.8 used,    460.7 buff/cache     
MiB Swap:    988.0 total,    948.6 free,     39.4 used.    527.7 avail Mem 

    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND
   3761 glitchb+  20   0 2537216 311344  98048 S  38.5  30.8  30:26.28 python
   4396 root       0 -20       0      0      0 I   3.0   0.0   0:03.32 kworker/u17:0-uvcvideo
   2523 root       0 -20       0      0      0 I   0.8   0.0   0:37.28 kworker/u17:2-uvcvideo
     16 root      20   0       0      0      0 I   0.2   0.0   0:05.78 rcu_preempt
      1 root      20   0   25936  14144  10192 S   0.0   1.4   0:03.71 systemd
      2 root      20   0       0      0      0 S   0.0   0.0   0:00.01 kthreadd
      3 root      20   0       0      0      0 S   0.0   0.0   0:00.00 pool_workqueue_release
      4 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-rcu_gp
      5 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-sync_wq
      6 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-kvfree_rcu_reclaim
      7 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-slub_flushwq
      8 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-netns
      9 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-quota_events_unbound
     14 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-mm_percpu_wq
     15 root      20   0       0      0      0 S   0.0   0.0   0:00.95 ksoftirqd/0
vcgencmd samples (three each):
sample 1 get_throttled: throttled=0x0
sample 1 measure_clock arm: frequency(0)=1800025216
sample 1 measure_temp: temp=60.9'C
sample 2 get_throttled: throttled=0x0
sample 2 measure_clock arm: frequency(0)=1800015360
sample 2 measure_temp: temp=60.4'C
sample 3 get_throttled: throttled=0x0
sample 3 measure_clock arm: frequency(0)=1800025216
sample 3 measure_temp: temp=60.4'C
kernel under-voltage/throttling check: no matching lines found
memory_rss_mb after captures: {3: 304.09, 6: 304.09, 10: 304.09}
max fps: INCONCLUSIVE; no preview frame advance in run(s) 1, 2, 3
max rss: PASS; median=305.80, reference=323.09
max temp: PASS; median=63.10, reference=63.10
idle fps: INCONCLUSIVE; no preview frame advance in run(s) 1, 2, 3
idle rss: PASS; median=305.78, reference=326.61
idle temp: PASS; median=57.60, reference=58.20
median readings: {'max': {'fps': None, 'rss': 305.8, 'temp': 63.1}, 'idle': {'fps': None, 'rss': 305.78, 'temp': 57.6}}
```
