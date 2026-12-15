# OPT0: realistic test scenes for the baseline tool (and the clip recorder)

> Plan v6. One file per stage; tracked in git. Writers: agents (sections 1 to 4, draft of 8), tools (5 and 6), you (7 and 8). Sections 1 and 2 were written in the planning chat (v1, 15 Dec 2026). **Status of 2.2: the new file `tools/record_scene.py` is exact; the diff of `tools/baseline.py` is written after S7 is merged, against the then-current file (owner decision), so this proposal is approved after S7.**

## 0. Record  <!-- updated at acceptance -->
| | |
|---|---|
| Status | proposed (waits for `accepted S7`, then the exact `baseline.py` diff, then `APPROVED OPT0`) |
| Base | dev @ <fill: git rev-parse --short HEAD, after the S7 merge>, tag pre-OPT0 |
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

## 2. Proposal
### 2.1 Plain-language summary
- The current digest and timing scenes are a gradient with noise. They under-measure content-dependent effects (Data Mosh about 15 times, ASCII +36 %, Melt overdraw 3.2 times instead of 1.4 times in the sandbox), so they cannot judge Melt or a realistic cost.
- `--scene face` is a deterministic moving face-like picture made by code. The agent verifies with it in the sandbox. It never needs your face.
- `--scene real` replaces only the frame source with consecutive frames of your clip (`real_frames.npy`, lossless, 640 by 480 BGR, read with `mmap_mode="r"`, not loaded into RAM). Knob vectors, seeds, hashing and output format stay.
- Without the flag, every command keeps today's scenes, output format, digests and references. The one default change is B17: timing now seeds numpy before each measured block, so packet_corruption becomes repeatable (its numbers may differ slightly from older runs). The timing reference is not updated in this stage (D69).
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

**`tools/baseline.py` (exact diff: pending the then-current file; hash recorded then).** Design, checked against the S7-base file (1,716 lines, hash `2fafdfcba5053b8e`); the agent re-derives every anchor on the file it receives:
1. `cmd_digest`: the line that fills `MUTABLE_PROCESSING_BUFFER` with the synthetic frame becomes `source(n)`; default (no flag) is today's code path. `face`: generator in the tool (moving ellipse, eyes, band, noise from a `RandomState(7)`). `real`: `np.load(GB_SCENE_DIR/real_frames.npy, mmap_mode="r")`, frame `n` is `clip[n % N]`. `GB_SCENE_DIR` defaults to `~/glitchbooth-scenes`.
2. `cmd_timing`: with a scene option, `frames` are consecutive frames of the source (not 8 unrelated noisy copies), so motion-dependent effects see motion; output format unchanged, so `_parse_timing_out` keeps working. B17: `np.random.seed(11)` before each measured block.
3. Checks on the clip: missing, empty, wrong shape or dtype gives one clear message and a non-zero exit, no traceback; the default commands never read it.
4. `main()` and `pi-check`: `--scene face|real` is accepted by `digest`, `timing` and `pi-check`, passed to the `_run_sub` calls, and the result blocks carry the label `scene real`. `ref --update <ID> --scene real` stores `scene_digests.real` after the usual diff and `yes`.
5. Not touched: `watchdog`, `live`, `ledger`, `ref` defaults, `--diag`, `--before`, the thresholds, the start-up record.

### 2.3 Verification plan
- Mac (agent): T1; default `digest` `d84ed20a07e6e5b9f6b05560`, `ledger` `0c768d564d82eac4623d2586`, `ledger --warmup` `52085fa024a839a02323b545` unchanged; `digest --scene face` and `timing --scene face` identical across two separate processes; the `real` code path proven on a **dummy clip made in `/tmp` from random noise** (not your clip); negative tests for a missing, empty, wrong-shaped and wrong-typed clip; B17 shown: two `timing` runs give the same `packet_corruption` draw sequence; `watchdog` still passes; `tools/proof.py` static checks.
- Pi (you): T1, T2, T4 (`26e04a98e011eb3979c89bfd`), T11; `digest --scene face` and `--scene real` twice each (same value both times); `timing --scene real`; live reading with `--diag`.
- Not run: T5 against references (no effect code changes; it runs for information only), T6 as a pass/fail (it is taken as the new live reference), anything involving the content of your clip.
**Already checked in the planning chat:** the recorder only (see 2.2). **Not checked:** the `baseline.py` changes (not yet written), anything on the Pi, your camera.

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
**Agent (after APPROVED OPT0, no git):** writes `tools/record_scene.py` exactly as in 2.2, the `tools/baseline.py` changes on top of the current file, runs the tests of 2.3, then
```bash
venv/bin/python tools/baseline.py pi-check OPT0 --sandbox     # T1, T2, T4, T11 PASS; digests equal to BEFORE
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
**Pi: record the clip** (service stopped; skip if you already recorded it earlier with a copy of the script, see below)
```bash
.venv/bin/python tools/record_scene.py --seconds 8
# expected: "camera index 0: negotiated 640x480 at 15.0 fps", an 8 s countdown, RECORDING,
#           "saved /home/glitchbooth/glitchbooth-scenes/real_frames.npy shape (120, 480, 640, 3) ~110 MB",
#           frame gaps mean about 66 ms, failed reads 0, a sha256 line (write it down)
# In front of the camera: normal booth position and event lighting; turn the head left and right,
# lean in and out, raise a hand and wave, one fast movement.
# Errors: "no camera could be opened" = the service is still running; a size other than 640x480 = send me the lines.
ls -l ~/glitchbooth-scenes/        # real_frames.npy and real_frames_contact.png (6 stills: check you are in frame)
```
*Earlier recording (before S7's BEFORE run, while the window is open):* copy the script to the Pi (`scp record_scene.py glitchbooth@<pi-address>:/tmp/`), stop the service, run `.venv/bin/python /tmp/record_scene.py --seconds 8`, start the service. The script works from a copy and uses 640 by 480 at 15 fps when `tuning.py` is not next to it.
**Mac: bring the clip over (outside the repo folder)**
```bash
mkdir -p ~/glitchbooth-scenes && scp 'glitchbooth@<pi-address>:~/glitchbooth-scenes/*' ~/glitchbooth-scenes/
shasum -a 256 ~/glitchbooth-scenes/real_frames.npy            # the same file hash as on the Pi (shasum -a 256 there)
open ~/glitchbooth-scenes/real_frames_contact.png            # check the picture; re-record with --force if needed
```
Exclude `~/glitchbooth-scenes` from iCloud and Time Machine (owner decision); keep a copy of `record_scene.py` there if you like.
**Pi: AFTER**
```bash
LOG_DIR=/tmp/gb_check .venv/bin/python tools/baseline.py pi-check OPT0
# expected: T1, T2, T4 digest 26e04a98e011eb3979c89bfd, T11 PASS (the stage changes no booth code)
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
After `accepted OPT0`: on the Mac, `ref --update OPT0 --include-live` and `ref --update OPT0 --scene real` (each shows its diff; type `yes`); then 13.1 steps 9 to 12. (The `--scene` spelling of `ref` is confirmed in the report.)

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

**Decided (15 Dec 2026):** see section 1. **Recommended defaults still open:** none.

## 3. Review (second agent)

## 4. Report (agent)  and  Pi verdict (agent, after the Pi record)

## 5. Sandbox record (MacBook)  <!-- written by pi-check --sandbox; do not edit -->

## 6. Pi record  <!-- written by pi-check on the Pi; do not edit -->

## 7. Manual runs and diagnostics

## 8. Acceptance (owner; agent drafts)
Date, accepted references (live reference, `scene_digests.real`), waivers, follow-ups.
**Plan updates for the owner exception (D88, 15 Dec 2026):** **D88** in section 8 Decisions ("`tools/record_scene.py` is a third tool file by owner exception: it records the real test clip and is kept for later; D54 otherwise stands"); amend D54 where it is quoted: "Decided and in force" line (two tool files only), section 3.1 layout (`tools/ baseline.py proof.py`, and the mermaid box `tools/`), 12.0 rule 5, 13.4 review checklist ("no new test file"), and Part 0 rule 8 in section 15's copy and in Appendix C (and your local `AGENTS.md`), where "at most one extra file" already covers it once named. Also section 12.6/Appendix B if a new tool command is listed; the S12 docs tool listing.
Other plan sections made stale: 8b backlog (B17 done), 11 roadmap (OPT0 done), 12.9 row, 8a progress; `docs/BASELINE.md` (How to use: `--scene`).
