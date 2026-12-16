# OPT0: realistic test scenes for the baseline tool (and the clip recorder)

> Plan v6. One file per stage; tracked in git. Writers: agents (sections 1 to 4, draft of 8), tools (5 and 6), you (7 and 8). Sections 1 and 2 were written in the planning chat (v1 15 Dec 2026, **v2 16 Dec 2026: the exact `tools/baseline.py` diff, written against `dev` after S7, and the owner decisions A and B**). **Status: complete; ready for `APPROVED OPT0`.**

## 0. Record  <!-- updated at acceptance -->
| | |
|---|---|
| Status | ACCEPTED 16 Dec 2026 |
| Base | dev @ a034186 (docs-only commits after `S7 accepted`), tag pre-OPT0; `tools/baseline.py` hash `b1ea60097df62336` (1,761 lines), `tools/proof.py` `0a5118c3ca6efdbb` |
| tuning.py hash before / after | 275a7e187eeade13 / 275a7e187eeade13 |
| Merge commit | |

- Default Pi digest (`26e04a98e011eb3979c89bfd`), ledger (`0c768d564d82eac4623d2586`), and warm-up (`ba3557c4f70739fcfbb01e30`) unchanged (all `PASS`).
- New Pi `scene_digests.real` reference accepted: `59ec3628338bb6a400cbebd5` (`timing --scene real` `82.13 / 84.23 ms`, info only).
- Pi `T5 timing` (default): `PASS` (`71.85 ms` effects sum / `83.48 ms` whole pipeline at max).
- Pi `T6 live` re-run (`2026-12-16 13:17:24`, preview tab open): `PASS` (`8.99 / 14.97` fps, RSS `313.12 / 324.44` MB, temp `64.2 / 58.2` C, `throttled=0x0`); live reference updated.
- Waivers: none.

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


### Pi verdict
- **Offline checks (`2026-12-16 10:49:55`, `.pi_result_pi_scene_real_OPT0.json`):**
  - **T1 (`py_compile`)**: **PASS** (`54` files).
  - **T2 (`import + startup`)**: **PASS** (module load order and boot lines match BEFORE).
  - **T4 (`digest`, default)**: **PASS** (`26e04a98e011eb3979c89bfd`, matches reference).
  - **T11 (`ledger + warmup`)**: **PASS** (`0c768d564d82eac4623d2586` / warmup `ba3557c4f70739fcfbb01e30`, matches reference).
  - **T4 (`digest --scene real`)**: **INCONCLUSIVE** (`59ec3628338bb6a400cbebd5`, `NO REFERENCE (recorded only)`; `passed: true` in `.pi_result_pi_scene_real_OPT0.json`).
  - **T5 (`timing`, default)**: **PASS** (`71.85 ms` effects sum / `83.48 ms` whole pipeline at max; vs reference `75.27 / 86.57 ms`).
  - **T5 (`timing --scene real`, info only)**: `82.13 ms` effects sum / `84.23 ms` whole pipeline at max (`data_mosh` 0.22 → 8.73 ms, `melt` 15.92 → 17.51 ms, `ascii_matrix` 7.40 → 6.91 ms).
- **Live check (`2026-12-16 12:11:55`, `.pi_result_pi_OPT0.json`):**
  - **T6 (`live --runs 3 --diag --label residual`)**: **INCONCLUSIVE** (`passed: false` in `.pi_result_pi_OPT0.json`) — no preview tab was open (`frame_id_advanced: False`, `fps_max: null`, `fps_idle: null`).
  - **RSS & temperature**: **PASS** (`rss_max_mb` 305.80 vs 323.09, `temp_max_c` 63.1 vs 63.1; `rss_idle_mb` 305.78 vs 326.61, `temp_idle_c` 57.6 vs 58.2; `throttled=0x0`, `2.4 GHz` ARM clock).
- **Live check re-run (`2026-12-16 13:17:24`, preview tab open):**
  - **T6 (`live --runs 3 --diag --label residual`)**: **PASS** — max `8.99` fps (ref `8.36`), RSS `313.12` MB (ref `323.09`), temp `64.20` C (ref `63.10`); idle `14.97` fps (ref `14.95`), RSS `324.44` MB (ref `326.61`), temp `58.20` C (ref `58.20`); `throttled=0x0`, `2.4 GHz` ARM clock, no under-voltage/throttling lines.
  - Both `scene_digests.real` (`59ec3628338bb6a400cbebd5`) and `live` references have been updated in `docs/baseline/reference.json`.

## 5. Sandbox record (MacBook)  <!-- written by pi-check --sandbox; do not edit -->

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

## 6. Pi record  <!-- written by pi-check on the Pi; do not edit -->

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
- **Timestamp:** 2026-12-16 13:17:24
- **Mode:** pi
- **`tuning.py` hash:** `275a7e187eeade13`

| Check | Result |
|---|---|
| T6 live | PASS |

**Thresholds used:**
- D27 (Plan 12.5), median of 3 runs: FPS >= 90% of reference, RSS <= +10 MB, temperature <= +3 C for max and idle

### `tools/baseline.py pi-check --live --runs 3 --diag --label residual`
```
Service control: the tool does not start or stop the service.
run 1 max: {'fps': 9.019598540542173, 'frame_id_advanced': True, 'rss': 309.52, 'temp': 65.9, 'elapsed': 60.00284242630005}
=== RUN 1/3 MAX diagnostics [residual] ===
top -H, second snapshot (first 25 lines):
top - 13:08:25 up  3:05,  2 users,  load average: 1.58, 1.43, 1.38
Threads: 180 total,   2 running, 178 sleeping,   0 stopped,   0 zombie
%Cpu(s): 33.7 us,  2.0 sy,  0.0 ni, 63.5 id,  0.0 wa,  0.0 hi,  0.6 si,  0.0 st 
MiB Mem :    988.5 total,    169.9 free,    440.2 used,    450.6 buff/cache     
MiB Swap:    988.0 total,    952.8 free,     35.2 used.    548.3 avail Mem 

    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND
   6670 glitchb+  20   0 2537728 315056  97920 R  91.8  31.1   0:47.20 python
   6659 glitchb+  20   0 2537728 315056  97920 S  37.1  31.1   0:21.24 python
   6671 glitchb+  20   0 2537728 315056  97920 S   2.8  31.1   0:01.49 python
   6501 root       0 -20       0      0      0 I   2.4   0.0   0:04.82 kworker/u17:3-uvcvideo
   6713 root       0 -20       0      0      0 I   1.8   0.0   0:00.22 kworker/u17:2-uvcvideo
   6680 glitchb+  20   0 2537728 315056  97920 S   1.4  31.1   0:00.28 python
   5992 root       0 -20       0      0      0 I   1.0   0.0   0:16.62 kworker/u17:0-uvcvideo
   6690 glitchb+  20   0 2537728 315056  97920 S   0.8  31.1   0:00.41 SDLAudioP2
   3886 root       0 -20       0      0      0 I   0.6   0.0   0:51.22 kworker/u17:5-uvcvideo
   6689 glitchb+  39  19 2537728 315056  97920 S   0.6  31.1   0:00.22 SDLHotplugALSA
   6607 root      20   0       0      0      0 I   0.4   0.0   0:00.08 kworker/0:1-events
   6719 glitchb+  20   0   10512   5664   3312 R   0.4   0.6   0:00.02 top
     16 root      20   0       0      0      0 I   0.2   0.0   0:09.85 rcu_preempt
    994 glitchb+  20   0   22288   6256   5216 S   0.2   0.6   0:00.58 sshd-session
   5545 root      20   0       0      0      0 I   0.2   0.0   0:01.96 kworker/u16:1-v3d_render
   6482 root      20   0       0      0      0 I   0.2   0.0   0:00.07 kworker/u16:0-v3d_bin
   6673 glitchb+  20   0 2537728 315056  97920 S   0.2  31.1   0:00.03 python
      1 root      20   0   25936  14176  10192 S   0.0   1.4   0:05.03 systemd
whole-system top, second snapshot (header and first 15 processes):
top - 13:08:30 up  3:05,  2 users,  load average: 1.61, 1.44, 1.38
Tasks: 148 total,   2 running, 146 sleeping,   0 stopped,   0 zombie
%Cpu(s): 33.5 us,  1.7 sy,  0.1 ni, 64.1 id,  0.1 wa,  0.0 hi,  0.6 si,  0.0 st 
MiB Mem :    988.5 total,    159.8 free,    450.3 used,    450.6 buff/cache     
MiB Swap:    988.0 total,    952.8 free,     35.2 used.    538.2 avail Mem 

    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND
   6659 glitchb+  20   0 2544672 322448  97920 R 134.2  31.9   1:18.47 python
   6713 root       0 -20       0      0      0 I   2.2   0.0   0:00.34 kworker/u17:2-uvcvideo
   3886 root       0 -20       0      0      0 I   2.0   0.0   0:51.32 kworker/u17:5-uvcvideo
   6501 root       0 -20       0      0      0 I   1.2   0.0   0:04.88 kworker/u17:3-uvcvideo
     16 root      20   0       0      0      0 I   0.2   0.0   0:09.86 rcu_preempt
     50 root      20   0       0      0      0 S   0.2   0.0   0:00.17 kcompactd0
    698 root      20   0  343056  15024  13072 S   0.2   1.5   0:01.21 NetworkManager
   6607 root      20   0       0      0      0 I   0.2   0.0   0:00.09 kworker/0:1-events
      1 root      20   0   25936  14176  10192 S   0.0   1.4   0:05.03 systemd
      2 root      20   0       0      0      0 S   0.0   0.0   0:00.01 kthreadd
      3 root      20   0       0      0      0 S   0.0   0.0   0:00.00 pool_workqueue_release
      4 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-rcu_gp
      5 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-sync_wq
      6 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-kvfree_rcu_reclaim
      7 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-slub_flushwq
vcgencmd samples (three each):
sample 1 get_throttled: throttled=0x0
sample 1 measure_clock arm: frequency(0)=2400033792
sample 1 measure_temp: temp=66.4'C
sample 2 get_throttled: throttled=0x0
sample 2 measure_clock arm: frequency(0)=2400037120
sample 2 measure_temp: temp=66.4'C
sample 3 get_throttled: throttled=0x0
sample 3 measure_clock arm: frequency(0)=2400027136
sample 3 measure_temp: temp=64.8'C
kernel under-voltage/throttling check: no matching lines found
run 1 idle: {'fps': 14.971116628114446, 'frame_id_advanced': True, 'rss': 324.44, 'temp': 59.3, 'elapsed': 60.00170707702637}
=== RUN 1/3 IDLE diagnostics [residual] ===
top -H, second snapshot (first 25 lines):
top - 13:09:43 up  3:06,  2 users,  load average: 1.17, 1.36, 1.36
Threads: 181 total,   3 running, 178 sleeping,   0 stopped,   0 zombie
%Cpu(s): 11.2 us,  1.4 sy,  0.1 ni, 86.7 id,  0.0 wa,  0.0 hi,  0.6 si,  0.0 st 
MiB Mem :    988.5 total,    157.8 free,    457.3 used,    445.7 buff/cache     
MiB Swap:    988.0 total,    952.8 free,     35.2 used.    531.2 avail Mem 

    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND
   6659 glitchb+  20   0 2537728 332224  97920 R  34.1  32.8   0:49.21 python
   6670 glitchb+  20   0 2537728 332224  97920 S   6.8  32.8   1:46.96 python
   6671 glitchb+  20   0 2537728 332224  97920 S   2.0  32.8   0:03.53 python
   6713 root       0 -20       0      0      0 I   1.8   0.0   0:01.37 kworker/u17:2-uvcvideo
   6168 root       0 -20       0      0      0 R   1.4   0.0   0:11.30 kworker/u17:1+uvcvideo
   5992 root       0 -20       0      0      0 I   1.2   0.0   0:17.43 kworker/u17:0-uvcvideo
   6680 glitchb+  20   0 2537728 332224  97920 S   1.0  32.8   0:01.23 python
   6690 glitchb+  20   0 2537728 332224  97920 S   0.6  32.8   0:01.00 SDLAudioP2
   6689 glitchb+  39  19 2537728 332224  97920 S   0.4  32.8   0:00.49 SDLHotplugALSA
     15 root      20   0       0      0      0 S   0.2   0.0   0:01.61 ksoftirqd/0
     16 root      20   0       0      0      0 I   0.2   0.0   0:09.96 rcu_preempt
   6438 root      20   0       0      0      0 I   0.2   0.0   0:00.20 kworker/0:3-events_power_efficient
   6685 glitchb+  20   0 2537728 332224  97920 S   0.2  32.8   0:00.03 python
      1 root      20   0   25936  14176  10192 S   0.0   1.4   0:05.05 systemd
      2 root      20   0       0      0      0 S   0.0   0.0   0:00.01 kthreadd
      3 root      20   0       0      0      0 S   0.0   0.0   0:00.00 pool_workqueue_release
      4 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-rcu_gp
      5 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-sync_wq
whole-system top, second snapshot (header and first 15 processes):
top - 13:09:48 up  3:06,  2 users,  load average: 1.23, 1.37, 1.36
Tasks: 149 total,   4 running, 145 sleeping,   0 stopped,   0 zombie
%Cpu(s): 11.0 us,  1.3 sy,  0.0 ni, 87.1 id,  0.0 wa,  0.0 hi,  0.6 si,  0.0 st 
MiB Mem :    988.5 total,    158.1 free,    457.0 used,    445.7 buff/cache     
MiB Swap:    988.0 total,    952.8 free,     35.2 used.    531.5 avail Mem 

    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND
   6659 glitchb+  20   0 2537728 332224  97920 R  44.9  32.8   2:45.80 python
   6713 root       0 -20       0      0      0 I   2.4   0.0   0:01.49 kworker/u17:2-uvcvideo
   6168 root       0 -20       0      0      0 I   1.4   0.0   0:11.38 kworker/u17:1-uvcvideo
   5992 root       0 -20       0      0      0 I   0.4   0.0   0:17.46 kworker/u17:0-uvcvideo
     94 root     -51   0       0      0      0 S   0.2   0.0   0:00.03 irq/161-mmc1
    515 root      20   0       0      0      0 S   0.2   0.0   0:00.53 brcmf_wdog/mmc1:0001:1
    698 root      20   0  343056  15024  13072 S   0.2   1.5   0:01.22 NetworkManager
   6438 root      20   0       0      0      0 R   0.2   0.0   0:00.21 kworker/0:3+events
   6482 root      20   0       0      0      0 I   0.2   0.0   0:00.17 kworker/u16:0-v3d_render
      1 root      20   0   25936  14176  10192 S   0.0   1.4   0:05.05 systemd
      2 root      20   0       0      0      0 S   0.0   0.0   0:00.01 kthreadd
      3 root      20   0       0      0      0 S   0.0   0.0   0:00.00 pool_workqueue_release
      4 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-rcu_gp
      5 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-sync_wq
      6 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-kvfree_rcu_reclaim
vcgencmd samples (three each):
sample 1 get_throttled: throttled=0x0
sample 1 measure_clock arm: frequency(0)=1800018688
sample 1 measure_temp: temp=60.9'C
sample 2 get_throttled: throttled=0x0
sample 2 measure_clock arm: frequency(0)=1800018688
sample 2 measure_temp: temp=60.9'C
sample 3 get_throttled: throttled=0x0
sample 3 measure_clock arm: frequency(0)=1800022016
sample 3 measure_temp: temp=61.5'C
kernel under-voltage/throttling check: no matching lines found
run 2 max: {'fps': 8.909729165834174, 'frame_id_advanced': True, 'rss': 318.41, 'temp': 64.2, 'elapsed': 60.00225853919983}
=== RUN 2/3 MAX diagnostics [residual] ===
top -H, second snapshot (first 25 lines):
top - 13:11:44 up  3:08,  2 users,  load average: 1.04, 1.22, 1.30
Threads: 183 total,   2 running, 181 sleeping,   0 stopped,   0 zombie
%Cpu(s): 33.5 us,  2.0 sy,  0.1 ni, 63.8 id,  0.0 wa,  0.0 hi,  0.6 si,  0.0 st 
MiB Mem :    988.5 total,    168.0 free,    444.3 used,    448.5 buff/cache     
MiB Swap:    988.0 total,    952.8 free,     35.2 used.    544.2 avail Mem 

    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND
   6851 glitchb+  20   0 2536944 315360  97968 R  92.2  31.2   0:26.97 python
   6840 glitchb+  20   0 2536944 315360  97968 S  35.6  31.2   0:17.17 python
   6852 glitchb+  20   0 2536944 315360  97968 S   3.0  31.2   0:01.13 python
   3886 root       0 -20       0      0      0 I   2.2   0.0   0:53.00 kworker/u17:5-uvcvideo
   5992 root       0 -20       0      0      0 I   1.6   0.0   0:18.38 kworker/u17:0-uvcvideo
   6751 root       0 -20       0      0      0 I   1.4   0.0   0:00.52 kworker/u17:4-uvcvideo
   6866 glitchb+  20   0 2536944 315360  97968 S   1.2  31.2   0:00.52 python
   6871 glitchb+  20   0 2536944 315360  97968 S   0.8  31.2   0:00.32 SDLAudioP2
   6870 glitchb+  39  19 2536944 315360  97968 S   0.4  31.2   0:00.17 SDLHotplugALSA
     16 root      20   0       0      0      0 I   0.2   0.0   0:10.06 rcu_preempt
    994 glitchb+  20   0   22288   6256   5216 S   0.2   0.6   0:00.62 sshd-session
   6168 root       0 -20       0      0      0 I   0.2   0.0   0:12.89 kworker/u17:1-uvcvideo
   6438 root      20   0       0      0      0 I   0.2   0.0   0:00.36 kworker/0:3-mm_percpu_wq
   6713 root       0 -20       0      0      0 I   0.2   0.0   0:02.94 kworker/u17:2-uvcvideo
   6854 glitchb+  20   0 2536944 315360  97968 S   0.2  31.2   0:00.04 python
   6865 glitchb+  20   0 2536944 315360  97968 S   0.2  31.2   0:00.01 python
      1 root      20   0   25936  14176  10192 S   0.0   1.4   0:05.10 systemd
      2 root      20   0       0      0      0 S   0.0   0.0   0:00.01 kthreadd
whole-system top, second snapshot (header and first 15 processes):
top - 13:11:49 up  3:08,  2 users,  load average: 1.11, 1.23, 1.30
Tasks: 151 total,   1 running, 150 sleeping,   0 stopped,   0 zombie
%Cpu(s): 33.6 us,  2.0 sy,  0.1 ni, 63.9 id,  0.0 wa,  0.0 hi,  0.4 si,  0.0 st 
MiB Mem :    988.5 total,    170.9 free,    441.5 used,    448.5 buff/cache     
MiB Swap:    988.0 total,    952.8 free,     35.2 used.    547.1 avail Mem 

    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND
   6840 glitchb+  20   0 2536944 315392  97968 S 135.4  31.2   0:53.95 python
   6751 root       0 -20       0      0      0 I   2.6   0.0   0:00.66 kworker/u17:4-uvcvideo
   5992 root       0 -20       0      0      0 I   1.4   0.0   0:18.45 kworker/u17:0-uvcvideo
   3886 root       0 -20       0      0      0 I   0.8   0.0   0:53.04 kworker/u17:5-uvcvideo
   6713 root       0 -20       0      0      0 I   0.6   0.0   0:02.97 kworker/u17:2-uvcvideo
     16 root      20   0       0      0      0 I   0.2   0.0   0:10.07 rcu_preempt
   3025 root      20   0       0      0      0 I   0.2   0.0   0:05.19 kworker/u16:2-v3d_bin
   6438 root      20   0       0      0      0 I   0.2   0.0   0:00.37 kworker/0:3-events
   6482 root      20   0       0      0      0 I   0.2   0.0   0:00.29 kworker/u16:0-v3d_bin
      1 root      20   0   25936  14176  10192 S   0.0   1.4   0:05.10 systemd
      2 root      20   0       0      0      0 S   0.0   0.0   0:00.01 kthreadd
      3 root      20   0       0      0      0 S   0.0   0.0   0:00.00 pool_workqueue_release
      4 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-rcu_gp
      5 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-sync_wq
      6 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-kvfree_rcu_reclaim
vcgencmd samples (three each):
sample 1 get_throttled: throttled=0x0
sample 1 measure_clock arm: frequency(0)=2400023808
sample 1 measure_temp: temp=64.8'C
sample 2 get_throttled: throttled=0x0
sample 2 measure_clock arm: frequency(0)=2400027136
sample 2 measure_temp: temp=64.2'C
sample 3 get_throttled: throttled=0x0
sample 3 measure_clock arm: frequency(0)=2400033792
sample 3 measure_temp: temp=64.2'C
kernel under-voltage/throttling check: no matching lines found
run 2 idle: {'fps': 14.954416925238691, 'frame_id_advanced': True, 'rss': 322.84, 'temp': 58.2, 'elapsed': 60.00411653518677}
=== RUN 2/3 IDLE diagnostics [residual] ===
top -H, second snapshot (first 25 lines):
top - 13:13:16 up  3:10,  2 users,  load average: 1.31, 1.30, 1.32
Threads: 183 total,   2 running, 181 sleeping,   0 stopped,   0 zombie
%Cpu(s): 11.3 us,  1.4 sy,  0.0 ni, 86.6 id,  0.0 wa,  0.0 hi,  0.6 si,  0.0 st 
MiB Mem :    988.5 total,    153.8 free,    458.5 used,    448.5 buff/cache     
MiB Swap:    988.0 total,    952.8 free,     35.2 used.    530.0 avail Mem 

    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND
   6840 glitchb+  20   0 2536944 330480  97968 R  34.5  32.6   0:50.36 python
   6851 glitchb+  20   0 2536944 330480  97968 S   6.6  32.6   1:31.10 python
   6751 root       0 -20       0      0      0 I   2.4   0.0   0:01.60 kworker/u17:4-brcmf_wq/mmc1:0001:1
   6852 glitchb+  20   0 2536944 330480  97968 S   2.0  32.6   0:03.57 python
   3886 root       0 -20       0      0      0 I   1.0   0.0   0:53.71 kworker/u17:5-uvcvideo
   6866 glitchb+  20   0 2536944 330480  97968 S   1.0  32.6   0:01.64 python
   6168 root       0 -20       0      0      0 I   0.8   0.0   0:13.61 kworker/u17:1-uvcvideo
   6871 glitchb+  20   0 2536944 330480  97968 S   0.8  32.6   0:01.00 SDLAudioP2
   5992 root       0 -20       0      0      0 I   0.4   0.0   0:19.45 kworker/u17:0-uvcvideo
     16 root      20   0       0      0      0 I   0.2   0.0   0:10.18 rcu_preempt
   3025 root      20   0       0      0      0 I   0.2   0.0   0:05.29 kworker/u16:2-v3d_render
   6438 root      20   0       0      0      0 I   0.2   0.0   0:00.51 kworker/0:3-events
   6870 glitchb+  39  19 2536944 330480  97968 S   0.2  32.6   0:00.53 SDLHotplugALSA
   6952 glitchb+  20   0   10512   5632   3280 R   0.2   0.6   0:00.01 top
      1 root      20   0   25936  14176  10192 S   0.0   1.4   0:05.12 systemd
      2 root      20   0       0      0      0 S   0.0   0.0   0:00.01 kthreadd
      3 root      20   0       0      0      0 S   0.0   0.0   0:00.00 pool_workqueue_release
      4 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-rcu_gp
whole-system top, second snapshot (header and first 15 processes):
top - 13:13:21 up  3:10,  2 users,  load average: 1.29, 1.29, 1.32
Tasks: 151 total,   1 running, 150 sleeping,   0 stopped,   0 zombie
%Cpu(s): 10.9 us,  0.9 sy,  0.1 ni, 87.8 id,  0.0 wa,  0.0 hi,  0.3 si,  0.0 st 
MiB Mem :    988.5 total,    153.1 free,    459.2 used,    448.5 buff/cache     
MiB Swap:    988.0 total,    952.8 free,     35.2 used.    529.3 avail Mem 

    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND
   6840 glitchb+  20   0 2536944 330480  97968 S  45.1  32.6   2:31.58 python
   6168 root       0 -20       0      0      0 I   2.0   0.0   0:13.71 kworker/u17:1-uvcvideo
   6751 root       0 -20       0      0      0 I   1.4   0.0   0:01.68 kworker/u17:4-uvcvideo
   3886 root       0 -20       0      0      0 I   0.8   0.0   0:53.75 kworker/u17:5-uvcvideo
      1 root      20   0   25936  14176  10192 S   0.2   1.4   0:05.13 systemd
   5463 root      20   0       0      0      0 I   0.2   0.0   0:00.22 kworker/1:0-events_power_efficient
   5545 root      20   0       0      0      0 I   0.2   0.0   0:02.07 kworker/u16:1-v3d_render
   6438 root      20   0       0      0      0 I   0.2   0.0   0:00.52 kworker/0:3-events
   6713 root       0 -20       0      0      0 I   0.2   0.0   0:04.14 kworker/u17:2-uvcvideo
      2 root      20   0       0      0      0 S   0.0   0.0   0:00.01 kthreadd
      3 root      20   0       0      0      0 S   0.0   0.0   0:00.00 pool_workqueue_release
      4 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-rcu_gp
      5 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-sync_wq
      6 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-kvfree_rcu_reclaim
      7 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-slub_flushwq
vcgencmd samples (three each):
sample 1 get_throttled: throttled=0x0
sample 1 measure_clock arm: frequency(0)=1800018688
sample 1 measure_temp: temp=59.8'C
sample 2 get_throttled: throttled=0x0
sample 2 measure_clock arm: frequency(0)=1800022016
sample 2 measure_temp: temp=60.4'C
sample 3 get_throttled: throttled=0x0
sample 3 measure_clock arm: frequency(0)=1800022016
sample 3 measure_temp: temp=59.8'C
kernel under-voltage/throttling check: no matching lines found
run 3 max: {'fps': 8.98591411477118, 'frame_id_advanced': True, 'rss': 313.12, 'temp': 63.1, 'elapsed': 60.00220584869385}
=== RUN 3/3 MAX diagnostics [residual] ===
top -H, second snapshot (first 25 lines):
top - 13:14:59 up  3:11,  2 users,  load average: 0.88, 1.13, 1.26
Threads: 183 total,   3 running, 180 sleeping,   0 stopped,   0 zombie
%Cpu(s): 33.9 us,  1.9 sy,  0.2 ni, 63.5 id,  0.1 wa,  0.0 hi,  0.6 si,  0.0 st 
MiB Mem :    988.5 total,    135.1 free,    466.4 used,    459.5 buff/cache     
MiB Swap:    988.0 total,    952.8 free,     35.2 used.    522.1 avail Mem 

    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND
   7026 glitchb+  20   0 2553392 332000  98000 R  92.0  32.8   0:14.85 python
   7014 glitchb+  20   0 2553392 332000  98000 S  35.7  32.8   0:13.60 python
   7027 glitchb+  20   0 2553392 332000  98000 S   3.2  32.8   0:00.84 python
   5992 root       0 -20       0      0      0 I   2.0   0.0   0:19.96 kworker/u17:0-uvcvideo
   6168 root       0 -20       0      0      0 I   1.8   0.0   0:14.77 kworker/u17:1-uvcvideo
   6751 root       0 -20       0      0      0 I   1.8   0.0   0:02.50 kworker/u17:4-uvcvideo
   7037 glitchb+  20   0 2553392 332000  98000 S   1.4  32.8   0:00.35 python
   7045 glitchb+  20   0 2553392 332000  98000 S   1.0  32.8   0:00.26 SDLAudioP2
   7044 glitchb+  39  19 2553392 332000  98000 S   0.4  32.8   0:00.12 SDLHotplugALSA
     16 root      20   0       0      0      0 I   0.2   0.0   0:10.26 rcu_preempt
    994 glitchb+  20   0   22288   6256   5216 S   0.2   0.6   0:00.65 sshd-session
   5545 root      20   0       0      0      0 R   0.2   0.0   0:02.16 kworker/u16:1-v3d_bin
   6438 root      20   0       0      0      0 I   0.2   0.0   0:00.59 kworker/0:3-events
   6482 root      20   0       0      0      0 I   0.2   0.0   0:00.42 kworker/u16:0-v3d_render
   7021 glitchb+  20   0 2553392 332000  98000 S   0.2  32.8   0:00.02 python
      1 root      20   0   25936  14176  10192 S   0.0   1.4   0:05.16 systemd
      2 root      20   0       0      0      0 S   0.0   0.0   0:00.01 kthreadd
      3 root      20   0       0      0      0 S   0.0   0.0   0:00.00 pool_workqueue_release
whole-system top, second snapshot (header and first 15 processes):
top - 13:15:05 up  3:11,  2 users,  load average: 0.89, 1.12, 1.25
Tasks: 151 total,   2 running, 149 sleeping,   0 stopped,   0 zombie
%Cpu(s): 33.0 us,  1.7 sy,  0.0 ni, 64.7 id,  0.0 wa,  0.0 hi,  0.5 si,  0.0 st 
MiB Mem :    988.5 total,    151.6 free,    449.9 used,    459.5 buff/cache     
MiB Swap:    988.0 total,    952.8 free,     35.2 used.    538.6 avail Mem 

    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND
   7014 glitchb+  20   0 2536848 316688  98000 R 133.2  31.3   0:37.53 python
   5992 root       0 -20       0      0      0 I   2.8   0.0   0:20.10 kworker/u17:0-brcmf_wq/mmc1:0001:1
   6751 root       0 -20       0      0      0 I   2.2   0.0   0:02.61 kworker/u17:4-uvcvideo
   6168 root       0 -20       0      0      0 I   0.6   0.0   0:14.80 kworker/u17:1-uvcvideo
     16 root      20   0       0      0      0 I   0.2   0.0   0:10.27 rcu_preempt
    515 root      20   0       0      0      0 S   0.2   0.0   0:00.68 brcmf_wdog/mmc1:0001:1
   5545 root      20   0       0      0      0 I   0.2   0.0   0:02.17 kworker/u16:1-v3d_render
   6438 root      20   0       0      0      0 I   0.2   0.0   0:00.60 kworker/0:3-events
   6482 root      20   0       0      0      0 I   0.2   0.0   0:00.43 kworker/u16:0-v3d_render
      1 root      20   0   25936  14176  10192 S   0.0   1.4   0:05.16 systemd
      2 root      20   0       0      0      0 S   0.0   0.0   0:00.01 kthreadd
      3 root      20   0       0      0      0 S   0.0   0.0   0:00.00 pool_workqueue_release
      4 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-rcu_gp
      5 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-sync_wq
      6 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-kvfree_rcu_reclaim
vcgencmd samples (three each):
sample 1 get_throttled: throttled=0x0
sample 1 measure_clock arm: frequency(0)=2400023808
sample 1 measure_temp: temp=61.5'C
sample 2 get_throttled: throttled=0x0
sample 2 measure_clock arm: frequency(0)=2400033792
sample 2 measure_temp: temp=61.5'C
sample 3 get_throttled: throttled=0x0
sample 3 measure_clock arm: frequency(0)=2400037120
sample 3 measure_temp: temp=61.5'C
kernel under-voltage/throttling check: no matching lines found
run 3 idle: {'fps': 14.971271646914374, 'frame_id_advanced': True, 'rss': 333.05, 'temp': 56.5, 'elapsed': 60.00183129310608}
=== RUN 3/3 IDLE diagnostics [residual] ===
top -H, second snapshot (first 25 lines):
top - 13:16:25 up  3:13,  2 users,  load average: 1.33, 1.23, 1.28
Threads: 183 total,   1 running, 182 sleeping,   0 stopped,   0 zombie
%Cpu(s): 11.1 us,  1.3 sy,  0.0 ni, 86.8 id,  0.0 wa,  0.0 hi,  0.7 si,  0.0 st 
MiB Mem :    988.5 total,    145.8 free,    469.6 used,    445.6 buff/cache     
MiB Swap:    988.0 total,    952.8 free,     35.2 used.    518.9 avail Mem 

    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND
   7014 glitchb+  20   0 2536848 340992  97600 S  33.7  33.7   0:43.65 python
   7026 glitchb+  20   0 2536848 340992  97600 S   7.4  33.7   1:20.91 python
   6751 root       0 -20       0      0      0 I   2.8   0.0   0:03.55 kworker/u17:4-uvcvideo
   7027 glitchb+  20   0 2536848 340992  97600 S   2.0  33.7   0:03.09 python
   5992 root       0 -20       0      0      0 I   1.0   0.0   0:21.16 kworker/u17:0-uvcvideo
   6168 root       0 -20       0      0      0 I   1.0   0.0   0:15.60 kworker/u17:1-brcmf_wq/mmc1:0001:1
   7037 glitchb+  20   0 2536848 340992  97600 S   0.8  33.7   0:01.40 python
   7045 glitchb+  20   0 2536848 340992  97600 S   0.6  33.7   0:00.90 SDLAudioP2
    994 glitchb+  20   0   22288   6256   5216 S   0.4   0.6   0:00.67 sshd-session
   7044 glitchb+  39  19 2536848 340992  97600 S   0.4  33.7   0:00.43 SDLHotplugALSA
   6886 root      20   0       0      0      0 I   0.2   0.0   0:00.11 kworker/0:0-events
   7031 glitchb+  20   0 2536848 340992  97600 S   0.2  33.7   0:00.01 python
   7034 glitchb+  20   0 2536848 340992  97600 S   0.2  33.7   0:00.01 python
   7120 glitchb+  20   0   10512   5648   3296 R   0.2   0.6   0:00.01 top
      1 root      20   0   25936  14176  10192 S   0.0   1.4   0:05.19 systemd
      2 root      20   0       0      0      0 S   0.0   0.0   0:00.01 kthreadd
      3 root      20   0       0      0      0 S   0.0   0.0   0:00.00 pool_workqueue_release
      4 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-rcu_gp
whole-system top, second snapshot (header and first 15 processes):
top - 13:16:30 up  3:13,  2 users,  load average: 1.30, 1.23, 1.28
Tasks: 151 total,   1 running, 150 sleeping,   0 stopped,   0 zombie
%Cpu(s): 11.2 us,  1.6 sy,  0.1 ni, 86.5 id,  0.0 wa,  0.0 hi,  0.5 si,  0.0 st 
MiB Mem :    988.5 total,    147.7 free,    467.8 used,    445.6 buff/cache     
MiB Swap:    988.0 total,    952.8 free,     35.2 used.    520.7 avail Mem 

    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND
   7014 glitchb+  20   0 2536848 341008  97600 S  45.5  33.7   2:13.60 python
   5992 root       0 -20       0      0      0 I   2.4   0.0   0:21.28 kworker/u17:0-uvcvideo
   6168 root       0 -20       0      0      0 I   1.2   0.0   0:15.67 kworker/u17:1-uvcvideo
   6751 root       0 -20       0      0      0 I   0.6   0.0   0:03.59 kworker/u17:4-uvcvideo
    644 message+  20   0    8752   4512   3456 S   0.2   0.4   0:00.35 dbus-daemon
   3025 root      20   0       0      0      0 I   0.2   0.0   0:05.40 kworker/u16:2-v3d_render
   5545 root      20   0       0      0      0 I   0.2   0.0   0:02.27 kworker/u16:1-v3d_render
   6886 root      20   0       0      0      0 I   0.2   0.0   0:00.12 kworker/0:0-mm_percpu_wq
      1 root      20   0   25936  14176  10192 S   0.0   1.4   0:05.19 systemd
      2 root      20   0       0      0      0 S   0.0   0.0   0:00.01 kthreadd
      3 root      20   0       0      0      0 S   0.0   0.0   0:00.00 pool_workqueue_release
      4 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-rcu_gp
      5 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-sync_wq
      6 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-kvfree_rcu_reclaim
      7 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-slub_flushwq
vcgencmd samples (three each):
sample 1 get_throttled: throttled=0x0
sample 1 measure_clock arm: frequency(0)=1800022016
sample 1 measure_temp: temp=59.3'C
sample 2 get_throttled: throttled=0x0
sample 2 measure_clock arm: frequency(0)=1800022016
sample 2 measure_temp: temp=59.3'C
sample 3 get_throttled: throttled=0x0
sample 3 measure_clock arm: frequency(0)=1800025216
sample 3 measure_temp: temp=60.4'C
kernel under-voltage/throttling check: no matching lines found
memory_rss_mb after captures: {3: 333.05, 6: 333.05, 10: 333.05}
max fps: PASS; median=8.99, reference=8.36
max rss: PASS; median=313.12, reference=323.09
max temp: PASS; median=64.20, reference=63.10
idle fps: PASS; median=14.97, reference=14.95
idle rss: PASS; median=324.44, reference=326.61
idle temp: PASS; median=58.20, reference=58.20
median readings: {'max': {'fps': 8.98591411477118, 'rss': 313.12, 'temp': 64.2}, 'idle': {'fps': 14.971116628114446, 'rss': 324.44, 'temp': 58.2}}
```

## 7. Manual runs and diagnostics
- `~/glitchbooth-scenes/real_frames.npy` verified on both machines (SHA-256 `1e6b67e8d6c1c7ebd055f6f0afa2fb1ac89ed38a3681d70a6ae6be1a4aa6e3af`, `(120, 480, 640, 3)` `uint8`).

### Performance Profiling Report — `max_gil.svg` (738 samples)

- **Summary:** `background_loop()` accounts for **399 samples (54.07%)** and `apply_glitch_pipeline()` accounts for **372 samples (50.41%)**. Inclusive sample counts overlap between parent and child functions.
- **Top functions:**
  - `background_loop`: `399` (`54.07%`)
  - `apply_glitch_pipeline`: `372` (`50.41%`)
  - `apply_melt`: `81` (`10.98%`) — `apply_melt_pass` `55` (`7.45%`), `_render_melt_drips`, `_collect_melt_drips`
  - `apply_scanline_ridge`: `51` (`6.91%`) — `RidgeEngine.step`, `numpy.percentile` / `_quantile`, noise generation
  - `apply_packet_corruption`: `41` (`5.56%`) — `corruption_render`, `corruption_update`
  - `apply_posterize`: `25` (`3.39%`) — `PosterizeEngine.step`, `interp`
  - `apply_signal_drift`: `18` (`2.44%`)
  - `apply_bitwise_databend`: `17` (`2.30%`)
  - `apply_chroma_bleed`: `12` (`1.63%`)
  - `apply_contour_ripple`: `12` (`1.63%`)
  - `apply_chroma_shift`: `11` (`1.49%`)
- **Other notable findings:**
  - `pygame_display.py`: line `1095` (`130` samples, `17.62%`), line `784` (`59`, `7.99%`), line `774` (`47`, `6.37%`), line `824` (`20`, `2.71%`), line `828` (`9`, `1.22%`).
  - Camera processing: `camera_io_worker` (`7`, `0.95%`), `_camera_loop` (`3` at line `102`) — not a primary bottleneck.
  - Threading: `Thread._bootstrap` / `_bootstrap_inner` / `Thread.run` (`410`, `55.56%`) are overlapping thread-stack entries, not overhead.
- **Recommended priority:** `1` Melt, `2` Scanline Ridge, `3` Packet Corruption, `4` `pygame_display.py` line `1095`, `5` Posterize, `6` Signal Drift, `7` Bitwise Databend.
- **Limitations:** Sample counts show sampled execution share, not wall-clock ms, FPS, frame-time consistency, or isolated vs combined effect costs.

## 8. Acceptance (owner; agent drafts)
- **Accepted:** `accepted OPT0` on **16 Dec 2026** (base `dev @ a034186`, tag `pre-OPT0`; merge commit: _filled after merge_).
- **Accepted Pi references (`docs/baseline/reference.json`):**
  - `pi.scene_digests.real`: `59ec3628338bb6a400cbebd5`
  - `pi.live`: `fps_max: 8.99` (`8.9859`), `fps_idle: 14.97` (`14.9711`), `rss_max_mb: 313.12`, `rss_idle_mb: 324.44`, `temp_max_c: 64.2`, `temp_idle_c: 58.2`
  - Unchanged: `pi.digest` (`26e04a98e011eb3979c89bfd`), `pi.ledger_digest` (`0c768d564d82eac4623d2586`), `pi.warmup_digest` (`ba3557c4f70739fcfbb01e30`), `pi.timing` (22 Nov reference), `tuning_hash` (`275a7e187eeade13`).
- **Waivers:** none.
- **Follow-ups:** none (`docs/PLAN.md` and `docs/BASELINE.md` updated for `OPT0` and `B17`).
- **Suggested `AGENTS.md` changes:** none (`D88` is already present in `AGENTS.md`).
- **Plan updates for the owner exception (D88; done by the owner on 16 Dec 2026, check only):** **D88** in section 8 Decisions ("`tools/record_scene.py` is a third tool file by owner exception: it records the real test clip and is kept for later; D54 otherwise stands"); amend D54 where it is quoted: "Decided and in force" line (two tool files only), section 3.1 layout (`tools/ baseline.py proof.py`, and the mermaid box `tools/`), 12.0 rule 5, 13.4 review checklist ("no new test file"), and Part 0 rule 8 in section 15's copy and in Appendix C (and your local `AGENTS.md`), where "at most one extra file" already covers it once named. Also section 12.6/Appendix B if a new tool command is listed; the S12 docs tool listing.
- Other plan sections made stale: 8b backlog (B17 done), 11 roadmap (OPT0 done), 12.9 row, 8a progress; `docs/BASELINE.md` (How to use: `--scene`) — all updated 16 Dec 2026.
