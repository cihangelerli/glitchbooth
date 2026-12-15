# OPT0: realistic test scenes for the baseline tool (and the clip recorder)

> Plan v6. One file per stage; tracked in git. Writers: agents (sections 1 to 4, draft of 8), tools (5 and 6), you (7 and 8). Sections 1 and 2 were written in the planning chat (v1, 15 Dec 2026). **Status of 2.2: `tools/record_scene.py` is exact; the `tools/baseline.py` change list and its exact diff (2.2, written 15 Dec 2026) are against dev @ `a034186` (1,761 lines, hash `b1ea60097df62336`). The agent applies the diff, or re-derives it if the file differs, and reports every touched line outside new code. Owner decisions A and B approved 15 Dec 2026 (see 2.6).**

## 0. Record  <!-- updated at acceptance -->
| | |
|---|---|
| Status | proposed (S7 accepted 15 Dec 2026; `baseline.py` diff written; waits for `APPROVED OPT0`) |
| Base | dev @ `a034186`, tag pre-OPT0 (refill if more commits land first) |
| tuning.py hash before / after | 275a7e187eeade13 / must be the same |
| Merge commit | |

## 1. Stage brief
**Goal:** add realistic test scenes to the baseline tool as a new option (`--scene face|real` for `digest` and `timing`, passed through by `pi-check`), add the recorder for the real clip, and fix B17 (timing seeding); every default scene, digest, command and reference stays as it is, except that `timing` is now seeded (B17).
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
7. **Scene runs are extra, never replacements (15 Dec 2026).** With `--scene`, `pi-check` runs the default T4 and T5 exactly as today and adds a scene step. The scene digest is compared with the same stage's BEFORE snapshot (PASS or FAIL); with no BEFORE scene and no reference it prints `NO REFERENCE (recorded only)`. Scene timing is information only.
8. **`real` frames are the clip frames untouched** (no inverted band, no added noise).

## 2. Proposal
### 2.1 Plain-language summary
- The current digest and timing scenes are a gradient with noise. They under-measure content-dependent effects (Data Mosh about 15 times, ASCII +36 %, Melt overdraw 3.2 times instead of 1.4 times in the sandbox), so they cannot judge Melt or a realistic cost.
- `--scene face` is a deterministic moving face-like picture made by code. The agent verifies with it in the sandbox. It never needs your face.
- `--scene real` replaces only the frame source with consecutive frames of your clip (`real_frames.npy`, lossless, 640 by 480 BGR, read with `mmap_mode="r"`, not loaded into RAM), untouched. Knob vectors, seeds, hashing and output format stay. The clip has 120 frames and the digest uses 275, so it wraps once or twice with a jump cut; this affects only the digest (timing uses 95 frames). Accepted.
- Without the flag, every command keeps today's scenes, output format, digests and references. The one default change is B17: `timing` now seeds numpy before each measured block, so `packet_corruption` becomes repeatable (its numbers may differ slightly from older runs). The timing reference is not updated in this stage (D69).
- New references (the real-scene digest) live under new optional keys in `reference.json`, written only by `ref --update <ID> --scene real` after you type `yes`. A missing key prints `NO REFERENCE (recorded only)`, never PASS.
- B17: `timing` seeds numpy per measurement like `digest` does, so `packet_corruption` stops varying between runs on identical code.
- `tools/record_scene.py` records the clip on the Pi through the same camera path as the booth (copy of `hardware/camera.py`: V4L2 index 0 to 2, one read, then width, height, fps, buffer size 1, same resize) and refuses to write inside the repo.
- Same Pi session also takes the new live reference and the zero-code residual-gap snapshot (section 2.4).
- No booth code changes, so the pixel digest, the ledger and the live behaviour cannot move.
- Rollback: one revert; the booth is not affected.

### 2.2 Scope and exact changes
**New file `tools/record_scene.py`** (exact; black-formatted at 88 columns, imports sorted, no import-time side effects, reads `FRAME_W`, `FRAME_H` and `CAMERA_FPS` from `tuning.py` and falls back to 640 by 480 at 15 fps with a printed note if it is run as a copy outside the repo). Tested here only with a fake camera (guards: refuses to write inside the repo, refuses to overwrite without `--force`, works from a copy outside the repo); **not tested with your camera**.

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

**`tools/baseline.py` (change list).** Written against dev @ `a034186`: 1,761 lines, hash `b1ea60097df62336`. About 150 to 200 new lines. Line numbers are of that file; the agent re-derives them. Default path of every command is unchanged except B17.
1. **Helpers**, new, after `_synthetic_base` (line 58):
   - scene folder reader (`GB_SCENE_DIR`, default `~/glitchbooth-scenes`);
   - `face` generator, numpy only; frame `n` is always the same picture (moving ellipse, eyes, mouth, striped background, noise from `RandomState(7)`);
   - clip loader with `np.load(..., mmap_mode="r")`. A missing, empty, wrong-shape (not `(N, h, w, 3)` for the booth buffer's `h`, `w`, i.e. 480 by 640) or non-`uint8` clip gives one clear message and exit code 1, no traceback.
2. **`cmd_digest`** (line 85): one inserted block after line 100 (the line that fills `MUTABLE_PROCESSING_BUFFER`), before `n += 1`. With a scene, the buffer is overwritten with scene frame `n`; `real` is `clip[n % N]`. The default lines stay. Scene runs print `scene: <name>` as the last line, so `| head -1` still shows the digest. The `def` line is not changed (the new code reads `getattr(_args, "scene", None)`).
3. **`cmd_timing`** (line 124):
   - With a scene, `frames` (line 133) becomes 95 consecutive scene frames.
   - Line 148, `frames[i % 8]`, becomes `frames[i % len(frames)]`. This is the **only touched existing line** (same result for the default 8 frames).
   - B17: `np.random.seed(11)` as the first statement of `timed()` (line 145).
   - Output format unchanged; the scene name is printed on its own header line that `_parse_timing_out` does not match (tested).
4. **`pi-check`** (line 1391): new `--scene face|real`, refused together with `--live` or `--soak`. A scene step is inserted before `if args.timing:` (line 1571).
   - Runs `digest --scene X`; with `--timing` also `timing --scene X`, information only.
   - Compares the scene digest with the same stage's BEFORE snapshot (new key `scene_digests`); `--before --scene X` stores it there.
   - Writes the value, through the existing `_save_pi_result`, to its own file `.pi_result_pi_scene_real_<ID>.json` (sandbox: `.pi_result_sandbox_scene_real_<ID>.json`), so a later `--live` run cannot overwrite it. The name starts like the existing result files, and its JSON `mode` is `pi_scene_real`, so `_latest_pi_result` never picks it up (tested). The agent confirms with `git check-ignore` that the file is ignored; `.gitignore` must not change, and if it is not ignored, stop and ask.
5. **`ref`** (line 619): `ref --update <ID> --scene real` is a separate branch at the top of `cmd_ref`. It reads the scene file, shows the usual diff, keeps the null protection, asks `yes`, and changes only `scene_digests.real` in the chosen section. It refuses `--include-timing` and `--include-live` with it. Without `--scene`, `ref` is unchanged.
6. **`main()`** (line 1664): `--scene` (choices `face`, `real`) is added to `digest`, `timing`, `pi-check` and `ref` with a loop over `sub.choices[...]`, so lines 1668 and 1669 stay byte-identical.
7. **Not touched:** `watchdog`, `live`, `ledger`, `_run_t1`, `_run_t2`, `_latest_pi_result`, `_save_pi_result`, `--diag`, the thresholds, the start-up record, `tools/proof.py`, `reference.json`.

**`tools/baseline.py` (exact diff).** Written 15 Dec 2026 against `tools/baseline.py` at dev @ `a034186` (1,761 lines, sha256 starts `b1ea60097df62336`). Result: 1,956 lines, sha256 starts `30912a4ad977fa8a`; 196 lines added, 1 line changed (the `frames[i % 8]` line, decision B). Also supplied as the file `OPT0_baseline.diff` (apply from the repo root: `git apply --check OPT0_baseline.diff && git apply OPT0_baseline.diff`).

Differences from the change list, all by construction: the clip shape is compared with the booth buffer's `h` and `w` (the same 480 by 640); the digest prints `scene: <name>` as its last line and timing prints it before its header line.

```diff
diff --git a/tools/baseline.py b/tools/baseline.py
index 1f42ca3..26fd8d6 100644
--- a/tools/baseline.py
+++ b/tools/baseline.py
@@ -64,6 +64,65 @@ def _synthetic_base(np, h, w):
     ).astype(np.uint8)
 
 
+# Realistic test scenes (OPT0): --scene face|real for digest, timing, pi-check, ref.
+SCENE_CHOICES = ("face", "real")
+
+
+def _scene_dir():
+    return Path(os.environ.get("GB_SCENE_DIR", "~/glitchbooth-scenes")).expanduser()
+
+
+def _scene_fail(message):
+    print("ERROR: " + message)
+    sys.exit(1)
+
+
+def _scene_face_frame(np, h, w, n):
+    """Face-like picture made by code; frame n is always the same picture."""
+    yy, xx = np.mgrid[0:h, 0:w]
+    f = np.empty((h, w, 3), np.uint8)
+    f[...] = (40 + 30 * (((xx + 3 * n) // 24) % 2))[..., None]
+    cx = int(w * (0.5 + 0.18 * math.sin(n / 9.0)))
+    cy = int(h * (0.5 + 0.06 * math.sin(n / 5.0)))
+    rx, ry = w // 5, h // 3
+    f[((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2 <= 1.0] = (150, 170, 210)
+    for side in (-1, 1):
+        ex, ey = cx + side * rx // 2, cy - ry // 4
+        f[(xx - ex) ** 2 + (yy - ey) ** 2 <= (rx // 8) ** 2] = (20, 20, 20)
+    gap = 4 + int(10 * abs(math.sin(n / 4.0)))
+    f[(abs(xx - cx) <= rx // 3) & (abs(yy - (cy + ry // 2)) <= gap)] = (30, 30, 120)
+    noise = np.random.RandomState(1000 + n).randint(-8, 9, f.shape)
+    return (f.astype(np.int16) + noise).clip(0, 255).astype(np.uint8)
+
+
+def _load_scene_clip(np, h, w):
+    """Open the recorded clip read-only (mmap); one clear message if unusable."""
+    path = _scene_dir() / "real_frames.npy"
+    if not path.is_file():
+        _scene_fail("scene clip not found: %s (record it with tools/record_scene.py)" % path)
+    try:
+        clip = np.load(path, mmap_mode="r")
+    except Exception as exc:
+        _scene_fail("scene clip cannot be read: %s (%s)" % (path, exc))
+    if clip.dtype != np.uint8:
+        _scene_fail("scene clip must be uint8, found %s" % clip.dtype)
+    if clip.ndim != 4 or clip.shape[1:] != (h, w, 3):
+        _scene_fail("scene clip shape %s, expected (N, %d, %d, 3)" % (clip.shape, h, w))
+    if clip.shape[0] < 1:
+        _scene_fail("scene clip has no frames")
+    return clip
+
+
+def _scene_source(np, scene, h, w):
+    """Return source(n) giving scene frame n, or None for the default scene."""
+    if not scene:
+        return None
+    if scene == "face":
+        return lambda n: _scene_face_frame(np, h, w, n)
+    clip = _load_scene_clip(np, h, w)
+    return lambda n: clip[n % len(clip)]
+
+
 def _digest_scenes():
     """The 11 fixed knob vectors used by Script C (275 frames total) and L0."""
     scenes = [[0] * 6, [1023] * 6, [512] * 6]
@@ -88,6 +147,8 @@ def cmd_digest(_args):
     rs = np.random.RandomState(7)
     base = _synthetic_base(np, h, w)
     scenes = _digest_scenes()
+    scene = getattr(_args, "scene", None)
+    source = _scene_source(np, scene, h, w)
     digest = hashlib.sha256()
     t, n = 1000.0, 0
     for knobs in scenes:
@@ -98,6 +159,8 @@ def cmd_digest(_args):
             f[r : r + 40] = 255 - f[r : r + 40]
             noisy = f.astype(np.int16) + rs.randint(-12, 12, f.shape)
             state.MUTABLE_PROCESSING_BUFFER[:] = noisy.clip(0, 255).astype(np.uint8)
+            if source is not None:
+                state.MUTABLE_PROCESSING_BUFFER[:] = source(n)
             n += 1
             t += 1 / 15
             server.apply_glitch_pipeline(
@@ -107,6 +170,8 @@ def cmd_digest(_args):
     print("frames", n, "pixel digest", digest.hexdigest()[:24])
     print("disabled effects:", sorted(server.DISABLED_EFFECTS))
     print("labels:", server.get_knob_labels())
+    if scene:
+        print("scene:", scene)
 
 
 # =========================================================================
@@ -137,15 +202,20 @@ def cmd_timing(_args):
         for _ in range(8)
     ]
     n_frames, warm = 80, 15
+    scene = getattr(_args, "scene", None)
+    source = _scene_source(np, scene, h, w)
+    if source is not None:
+        frames = [source(i) for i in range(n_frames + warm)]
 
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
@@ -155,6 +225,8 @@ def cmd_timing(_args):
         return stats(ts)
 
     plan = P.effect_plan() if hasattr(P, "effect_plan") else P._EFFECT_PLAN
+    if scene:
+        print("scene:", scene)
     print(
         "effect timing, %d frames each, milliseconds per call (effect code only)"
         % n_frames
@@ -616,6 +688,65 @@ def _save_pi_result(stage_id, mode, passed, values):
     path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
 
 
+def _ref_update_scene(args, refs):
+    """ref --update <ID> --scene X: store scene_digests.X from the scene result file."""
+    scene = args.scene
+    if args.include_timing or args.include_live:
+        print("Ref update refused: --scene cannot be combined with --include-timing or --include-live.")
+        return 1
+    mode = "sandbox" if args.sandbox else "pi"
+    path = (
+        ROOT_DIR
+        / "docs"
+        / "stages"
+        / f".pi_result_{mode}_scene_{scene}_{args.stage}.json"
+    )
+    if not path.exists():
+        print(
+            f"Ref update refused: {path.name} not found. Run "
+            f"'pi-check {args.stage} --scene {scene}' first (copy the file "
+            "from the Pi to docs/stages/ on this machine)."
+        )
+        return 1
+    try:
+        data = json.loads(path.read_text(encoding="utf-8"))
+    except (OSError, json.JSONDecodeError) as exc:
+        print(f"Ref update refused: could not read {path.name}: {exc}")
+        return 1
+    if data.get("stage") != args.stage or data.get("mode") != f"{mode}_scene_{scene}":
+        print(f"Ref update refused: {path.name} is not a {mode} {scene} result for '{args.stage}'.")
+        return 1
+    if data.get("passed") is not True and not args.allow_failed:
+        print(f"Ref update refused: {path.name} is a failed result (use --allow-failed to override).")
+        return 1
+    new_value = ((data.get("values") or {}).get("scene_digests") or {}).get(scene)
+    if _empty_value(new_value):
+        print(f"Ref update refused: {path.name} has no {scene} digest.")
+        return 1
+    section = refs.setdefault(mode, {})
+    old_map = dict(section.get("scene_digests") or {})
+    print(f"Proposed update for '{mode}', stage '{args.stage}', in {REF_PATH}")
+    print(f"Value source: {path.name}")
+    print("Diff (old -> new):")
+    print(
+        f"- scene_digests.{scene}: "
+        f"{_ref_diff_value(old_map.get(scene))} -> {_ref_diff_value(new_value)}"
+    )
+    print("Fields left unchanged: everything else")
+    try:
+        answer = input("Type 'yes' to write docs/baseline/reference.json: ").strip()
+    except EOFError:
+        answer = ""
+    if answer != "yes":
+        print("Aborted: reference.json unchanged.")
+        return 0
+    old_map[scene] = new_value
+    section["scene_digests"] = old_map
+    _save_refs(refs)
+    print(f"Updated '{mode}' scene_digests.{scene} in {REF_PATH}.")
+    return 0
+
+
 def cmd_ref(args):
     refs = _load_refs()
     if not args.update:
@@ -630,6 +761,9 @@ def cmd_ref(args):
         )
         return 1
 
+    if getattr(args, "scene", None):
+        return _ref_update_scene(args, refs)
+
     mode = "sandbox" if args.sandbox else "pi"
     result = _latest_pi_result(
         args.stage, mode, allow_failed=args.allow_failed
@@ -1395,6 +1529,8 @@ def cmd_pi_check(args):
     t_hash = _tuning_hash()
     online_mode = args.live or (args.soak is not None)
     result_values = {}
+    scene = getattr(args, "scene", None)
+    scene_value, scene_ok = None, True
 
     try:
         before_data = _read_before_snapshot(args.stage, mode)
@@ -1568,6 +1704,49 @@ def cmd_pi_check(args):
             )
             overall_ok = overall_ok and ok11
 
+            if scene:
+                tool = str(work / "tools" / "baseline.py")
+                sc_res = _run_sub([sys.executable, tool, "digest", "--scene", scene], work)
+                scene_value = _parse_digest_out(sc_res.stdout)[0]
+                scene_good = sc_res.returncode == 0 and scene_value is not None
+                if scene_value is not None:
+                    result_values["scene_digests"] = {scene: scene_value}
+                scene_ref, scene_from = None, "BEFORE"
+                if not args.before and before_data:
+                    scene_ref = (before_data.get("scene_digests") or {}).get(scene)
+                if scene_ref is None:
+                    scene_from = "reference.json"
+                    scene_ref = (refs.get(mode, {}).get("scene_digests") or {}).get(scene)
+                if scene_ref is not None:
+                    scene_ok = scene_good and scene_value == scene_ref
+                    results.append((f"T4 scene {scene}", scene_ok))
+                    overall_ok = overall_ok and scene_ok
+                    scene_note = f"expected {scene_from}: {scene_ref}"
+                elif scene_good:
+                    print(f"NO REFERENCE (recorded only) T4 scene {scene}")
+                    scene_note = "NO REFERENCE (recorded only)"
+                else:
+                    scene_ok = False
+                    results.append((f"T4 scene {scene}", False))
+                    overall_ok = False
+                    scene_note = "scene digest failed: " + sc_res.stderr.strip()[-300:]
+                logs.append(
+                    (
+                        f"tools/baseline.py digest --scene {scene}",
+                        f"{sc_res.stdout.strip()}\n{scene_note}",
+                    )
+                )
+                if args.timing:
+                    tm_res = _run_sub(
+                        [sys.executable, tool, "timing", "--scene", scene], work, timeout=900
+                    )
+                    logs.append(
+                        (
+                            f"tools/baseline.py timing --scene {scene} (information only)",
+                            tm_res.stdout.strip() or tm_res.stderr.strip()[-300:],
+                        )
+                    )
+
             if args.timing:
                 ok5, out5, thr5, fail5 = _run_timing_check(work, refs)
                 if sandbox and not ok5:
@@ -1656,6 +1835,13 @@ def cmd_pi_check(args):
         return 0 if overall_ok else 1
 
     _save_pi_result(args.stage, mode, overall_ok, result_values)
+    if scene and scene_value is not None:
+        _save_pi_result(
+            args.stage,
+            f"{mode}_scene_{scene}",
+            scene_ok,
+            {"scene_digests": {scene: scene_value}},
+        )
     out_file = _append_stage_results(args.stage, section_md)
     print(f"Appended results to {out_file} ({final_status})")
     return 0 if overall_ok else 1
@@ -1736,7 +1922,16 @@ def main():
     p_pi.add_argument("--sandbox", action="store_true", help="Sandbox mode (skip systemctl)")
     p_pi.add_argument("--url", default="http://localhost:5000", help="Booth base URL")
 
+    for name in ("digest", "timing", "pi-check", "ref"):
+        sub.choices[name].add_argument(
+            "--scene",
+            choices=SCENE_CHOICES,
+            help="Test scene: face (made by code) or real (clip in GB_SCENE_DIR)",
+        )
+
     args = parser.parse_args()
+    if args.cmd == "pi-check" and args.scene and (args.live or args.soak is not None):
+        parser.error("--scene cannot be combined with --live or --soak")
     if args.cmd == "pi-check" and args.label and not (args.live and args.diag):
         parser.error("--label requires pi-check --live --diag")
     if args.cmd == "pi-check" and args.diag and not args.live:
```

### 2.3 Verification plan
- **Mac (agent):**
  - T1; default `digest` `d84ed20a07e6e5b9f6b05560`, `ledger` `0c768d564d82eac4623d2586`, `ledger --warmup` `52085fa024a839a02323b545` unchanged.
  - `digest --scene face` and `timing --scene face` identical across two separate processes.
  - The `real` code path proven on a **dummy clip made in `/tmp` from random noise** (not your clip), including `n % N` wrap.
  - Negative tests: missing, empty, wrong-shaped, wrong-typed clip.
  - B17: two `timing` runs give the same `packet_corruption` draw sequence.
  - `_parse_timing_out` still parses a scene header.
  - Scene compare logic (PASS, FAIL, `NO REFERENCE`) on a scratch copy of the repo; `ref --update ... --scene real` also only on that scratch copy, and the hash of the real `reference.json` is shown unchanged.
  - Scene file name vs `.gitignore` check (item 4).
  - `watchdog` passes; `tools/proof.py undefined` includes `record_scene.py`; T1 compiles it.
- **Pi (you):** T1, T2, T4 (`26e04a98e011eb3979c89bfd`), T11, all through `pi-check OPT0 --scene real`; `digest --scene face` and `--scene real` twice each (same value both times); `timing --scene real`; live reading with `--diag`.
- **Not run:** T5 against references (no effect code changes; information only), T6 as pass/fail (taken as the new live reference), anything that opens the content of your clip.
- **Checked in the planning chat (15 Dec 2026), on a stub repo, not on your repo:** the diff applies with `git apply` to hash `b1ea60097df62336` and gives hash `30912a4ad977fa8a` (1,956 lines); default `digest` output byte-identical to the original; default `pi-check` output, stage text and result file identical to the original; `face` and `real` digests repeatable across processes; the frame fed to the pipeline is `clip[n % N]` for all 275 frames; seven negative clips give one message, exit 1, no traceback; B17 makes the `packet_corruption` draws identical across processes (the original differs); the timing parser ignores the scene line; `pi-check` scene step (recorded only, PASS, FAIL, failed run) and `ref --update --scene` (refusals, `no`, `yes`, only `scene_digests.real` added); `proof.py undefined` passes.
- **Not checked yet:** the diff on your real repo (real `server.py`, `watchdog`, T1, T2, T11), anything on the Pi, your camera.

### 2.4 OWNER COMMANDS
Run only after `accepted S7`, its merge, and `APPROVED OPT0`. Stop at the first unexpected result.

**Mac: start**
```bash
cd /Users/gelerli/Desktop/glitch-booth-git
git switch dev && git pull --ff-only && git status -sb      # clean (docs/stages/OPT0.md may show)
git tag pre-OPT0 && git push origin pre-OPT0
git switch -c stage/OPT0
git add docs/stages/OPT0.md && git commit -m "OPT0: proposal approved" && git push -u origin stage/OPT0
shasum -a 256 tools/baseline.py tools/proof.py tuning.py      # recorded in the report; tuning 275a7e187eeade13
venv/bin/python tools/baseline.py pi-check OPT0 --before --sandbox
```
**Agent (after APPROVED OPT0, no git):** first applies the diff of section 2.2 (checks `shasum -a 256 tools/baseline.py` starts with `b1ea60097df62336`; if not, re-derives the diff and says so), writes `tools/record_scene.py` exactly as in 2.2, runs the tests of 2.3, then
```bash
venv/bin/python tools/baseline.py pi-check OPT0 --sandbox --scene face   # T1, T2, T4, T11 PASS; digests equal to BEFORE
venv/bin/python tools/baseline.py watchdog                    # PASS
```
and writes section 4 (report) with the exact `git diff` (added lines, plus every touched line outside new code).
**Mac: review and commit**
```bash
git diff --stat                                              # tools/baseline.py, tools/record_scene.py, docs/stages/OPT0.md only
git add tools/baseline.py tools/record_scene.py docs/stages/OPT0.md
git commit -m "OPT0: realistic scenes (face, real), clip recorder, B17" && git push
```
**Pi: BEFORE on dev**
```bash
cd ~/glitchbooth && git switch dev && git pull --ff-only && git status -sb    # clean
sudo systemctl stop glitchbooth.service
LOG_DIR=/tmp/gb_check .venv/bin/python tools/baseline.py pi-check OPT0 --before   # all PASS
mv docs/stages/OPT0.md /tmp/OPT0_before.md
git fetch && git switch stage/OPT0 && git pull --ff-only
cat /tmp/OPT0_before.md >> docs/stages/OPT0.md
```
**Clip: already recorded and verified (15 Dec 2026).** Recorded on the Pi with a copy of the script before this stage, copied to the Mac, identical on both: sha256 `1e6b67e8d6c1c7ebd055f6f0afa2fb1ac89ed38a3681d70a6ae6be1a4aa6e3af`, shape `(120, 480, 640, 3)`, `uint8`, 110,592,128 bytes, in `~/glitchbooth-scenes/` on both machines. Frame gaps and failed reads were not recorded (accepted). `tools/record_scene.py` stays in the repo for future recordings. Once, on the Mac:
```bash
tmutil addexclusion ~/glitchbooth-scenes      # keep the clip out of Time Machine
```
**Pi: AFTER**
```bash
LOG_DIR=/tmp/gb_check .venv/bin/python tools/baseline.py pi-check OPT0 --scene real
# expected: T1, T2, T4 digest 26e04a98e011eb3979c89bfd, T11 PASS; scene real: digest recorded (NO REFERENCE, no BEFORE scene in this stage)
for i in 1 2; do LOG_DIR=/tmp/gb_check .venv/bin/python tools/baseline.py digest --scene face | head -1; done   # the same line twice
for i in 1 2; do LOG_DIR=/tmp/gb_check .venv/bin/python tools/baseline.py digest --scene real | head -1; done   # the same line twice; write it down
LOG_DIR=/tmp/gb_check .venv/bin/python tools/baseline.py timing --scene real                                    # per-effect ms on real frames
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
**After `accepted OPT0` (Mac):**
```bash
scp glitchbooth@<pi-address>:~/glitchbooth/docs/stages/.pi_result_pi_scene_real_OPT0.json docs/stages/
scp glitchbooth@<pi-address>:~/glitchbooth/docs/stages/.pi_result_pi_OPT0.json docs/stages/     # the live reading
venv/bin/python tools/baseline.py ref --update OPT0 --include-live      # shows its diff; type yes
venv/bin/python tools/baseline.py ref --update OPT0 --scene real        # shows its diff; type yes
```
Then 13.1 steps 9 to 12. (If you already have your own way of bringing the live file over, keep it.)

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
| R-6 | `docs/PLAN.md` still says "two tool files only" | Certain | update the plan (section 8) |
| R-7 | `dev` has no `--scene`, so OPT0 has no BEFORE scene digest and the scene compare cannot run in this stage | Certain | scene digest recorded as the first reference (`ref --update OPT0 --scene real`); the compare works from OPT2 on |

**Decided (15 Dec 2026):** see section 1; A (scene BEFORE/AFTER compare) and B (touch line 148) approved. **Recommended defaults still open:** none.

## 3. Review (second agent)

## 4. Report (agent)  and  Pi verdict (agent, after the Pi record)

## 5. Sandbox record (MacBook)  <!-- written by pi-check --sandbox; do not edit -->

## 6. Pi record  <!-- written by pi-check on the Pi; do not edit -->

## 7. Manual runs and diagnostics

## 8. Acceptance (owner; agent drafts)
Date, accepted references (live reference, `scene_digests.real`), waivers, follow-ups.
**Plan updates for the owner exception (D88, 15 Dec 2026):** **D88** in section 8 Decisions ("`tools/record_scene.py` is a third tool file by owner exception: it records the real test clip and is kept for later; D54 otherwise stands"); amend D54 where it is quoted: "Decided and in force" line (two tool files only), section 3.1 layout (`tools/ baseline.py proof.py`, and the mermaid box `tools/`), 12.0 rule 5, 13.4 review checklist ("no new test file"), and Part 0 rule 8 in section 15's copy and in Appendix C (and your local `AGENTS.md`), where "at most one extra file" already covers it once named. Also section 12.6/Appendix B if a new tool command is listed; the S12 docs tool listing.
Other plan sections made stale: 8b backlog (B17 done), 11 roadmap (OPT0 done), 12.9 row, 8a progress; `docs/BASELINE.md` (How to use: `--scene`).
- D88 as written in section 1, decision 5; Part 0 rule 8 note.
- 8b backlog: B17 done. The one-time `ref --update --include-timing` after seeding is **not** part of OPT0 (decision 4, D69).
- `docs/PLAN.md` "two tool files only" updated (R-6).
