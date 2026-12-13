# ENV1 + PERF-E6 + DISP0: one Pi session (proposal)

Status: **PROPOSAL. Waiting for approval.** No project file has been changed.
Drafted: 7 Dec 2026, in the planning chat. Three stage IDs, one Pi session. Approve them separately or together: `APPROVED ENV1`, `APPROVED PERF-E6`, `APPROVED DISP0` (you may reply with all three on one line).
Lane: ENV1 touches only `requirements.txt` (and the Pi's virtual environment, which is not in git). PERF-E6 and DISP0 change **no committed file at all**: they use a throwaway edit of `pygame_display.py` on the Pi that is reverted with `git checkout`.
Based on: `glitchbooth-pi-evidence-addendum.md` (sections 7 to 9), `glitchbooth-performance-and-display-plan.md`, and the plan decisions you reported for section 16 (D71 to D73).

**Revised 7 Dec 2026 after reading the newest plan (`PLAN_069c82.md`, section 16, D70 to D75) and today's `pygame_display.py`.** The proposal agrees with D71 to D75. Today's `pygame_display.py` is byte-identical to the 2 Dec copy I tested; the patch script in Appendix A was re-run against it for all four variants (60, 30, 15, and 60 with the switch interval) and compiles each time. Differences from the plan text are listed in section 9.

---

## Stage briefs

```
STAGE BRIEF ENV1   plan v2.4 + section 16   base: dev after E2 and (preferably) OPT1 are merged
Goal: one OpenCV and one pygame installed in the booth's environment, the same two that run today
  (opencv-python-headless 5.0.0.93, pygame-ce 2.5.8); requirements.txt lists each once.
Committed change:   requirements.txt only (remove the lines opencv-python==4.13.0.92 and pygame==2.6.1)
Not committed:     the virtual environment on the Pi (.venv), the backup, the downloaded wheels
Must not touch:    every .py file, tuning.py, tools/*, docs other than docs/stages/ENV1.md. py-spy is a diagnostic tool
                   installed under the user account; it is never added to requirements.txt.
Tests and pass rule: T1, T2, T4 (Pi digest IDENTICAL), T11, T5 (nothing slower than the same-day BEFORE), T6 (temperature is advisory, D70),
                   pip check clean, exactly one OpenCV and one pygame installed, tools/proof.py facade unchanged, booth checklist.
Stop rule: any digest difference or import error: roll back (section 2.6) and report; do not merge.

STAGE BRIEF PERF-E6   Goal: find out whether the display's tick rate limits the effect loop (throwaway experiment).
Committed change:   none. Throwaway edit of pygame_display.py on the Pi, reverted with: git checkout -- pygame_display.py
Tests and pass rule: none to pass; the result is the measurement (section 3.4 says how to read it).

STAGE BRIEF DISP0   Goal: measure what the display does per tick and where its time and Python-lock time go, before any display change.
Committed change:   none (read-only audits, the same throwaway diagnostic as PERF-E6, and py-spy recordings).
Deliverable:        docs/stages/DISP0.md Report with the tables of section 5.
```

## Plain-language summary

1. Your booth has two copies of each of two libraries installed on top of each other. This session removes the extra ones and keeps exactly the ones that run today.
2. Because the kept versions are the ones already running, the booth should look and behave the same: the pixel digest must stay identical, or we roll back.
3. A backup of the environment and the downloaded installation files are made first, so a failed clean-up can be undone even without internet.
4. Then comes the experiment you approved: lower how often the screen is redrawn (60 times per second today) and watch whether the effects speed up.
5. The same temporary edit also prints, every 5 seconds, how many redraws happen, how long each takes and how many of them show a new camera picture. That is the first real number for how wasteful the redraw is.
6. A few py-spy recordings (the tool you already used) complete the picture: where the display's CPU time goes at max and idle, and who holds the Python lock once the tick rate is lower.
7. The temporary edit is never committed. One command removes it, and a final check confirms that the Pi's files are clean before the booth is used normally.
8. The ticker (the moving picture band) moves a fixed distance per redraw, so it will visibly slow down during the experiment. That is expected.
9. Nothing in this session changes how the booth looks in normal use. It ends with a clear yes or no on "is the display the main limit", and a proposal for the first real display change (DISP1).
10. Order of work: finish OPT1 first, then ENV1, then PERF-E6 and DISP0, all in one visit.

---

## 0. Order, preconditions, windows

### 0.1 Preconditions

| # | Precondition | Why |
|---|---|---|
| P-1 | E2 accepted and merged to `dev` | Done (you said so) |
| P-2 | **OPT1 accepted and merged** (its manual checklist ticked) before ENV1 starts | ENV1 changes the environment under every branch; OPT1's Pi results were taken with today's environment. If you prefer to run ENV1 first, take its BEFORE on the branch the Pi is on and note it in the Report |
| P-3 | No split stage between its BEFORE run and its acceptance (merge-window rule) | ENV1 and the experiments use the Pi |
| P-4 | The Pi has internet and enough disk | pip downloads; the backup copy of `.venv` |
| P-5 | `py-spy` is installed (it is, at `~/.local/bin/py-spy`) | DISP0 recordings |

### 0.2 Session order (one visit)

| Block | What | Service | Where |
|---|---|---|---|
| A | Read-only audits (section 1) | running or stopped | Pi (SSH is enough) |
| B | ENV1: BEFORE record, backup, wheels, clean-up, AFTER checks (section 2) | **stopped** | Pi |
| C | ENV1: live reading and booth checklist | running | Pi + the booth |
| D | **Decision point:** ENV1 accepted? Merge it (section 2.5). If not, roll back and continue with E in the old environment | | |
| E | PERF-E6 and DISP0 (section 3): patched runs at tick 60, 30, 15 (and optionally the switch-interval variant), py-spy recordings | stopped and started per variant | Pi |
| F | Revert the temporary edit, confirm clean files, start the booth normally | | Pi |

If anything in block B fails and is rolled back, blocks E and F still run (nothing in them depends on ENV1).

---

## 1. Block A: read-only audits (about 10 minutes, nothing changes)

Run on the Pi, in `~/glitchbooth`. Paste all output.

```
cd ~/glitchbooth
git status -sb
git log --oneline -3
python3 --version
df -h /
du -sh .venv
du -sh logs captures* 2>/dev/null
.venv/bin/python -m pip check
.venv/bin/python -m pip list 2>/dev/null | grep -i -E "opencv|pygame|numpy|pillow"
cat /sys/devices/system/cpu/cpu0/cpufreq/scaling_governor
cat /sys/devices/system/cpu/cpu0/cpufreq/scaling_cur_freq
grep -c "Frame copy latency spike" logs/*.log
fc-list 2>/dev/null | grep -i impact || echo "Impact font: not installed"
v4l2-ctl --list-devices 2>/dev/null || echo "v4l2-ctl not installed: skip"
v4l2-ctl -d /dev/video0 --list-formats-ext 2>/dev/null | head -40
```

What they are for: the free disk space for the backup; whether `pip check` already complains; the CPU governor; how often the display already warned about slow frame copies; whether the "Impact" font exists (the booth falls back to a default font today); which pixel formats the camera offers (none is requested by the program). If `v4l2-ctl` is missing, skip those two lines; **do not install anything for this**.

---

## 2. ENV1: clean-up of the OpenCV and pygame installs

### 2.1 The committed change (`requirements.txt`)

The file is a pinned list of 137 lines (in my copy). Remove exactly these two whole lines (the agent confirms each appears exactly once before removing):

```
opencv-python==4.13.0.92
pygame==2.6.1
```

Keep `opencv-python-headless==5.0.0.93` and `pygame-ce==2.5.8`. Nothing else in the file changes. (The file also contains `types-*` stub packages that a booth does not need; that is a separate tidy-up and not part of this stage.)

### 2.1a Documentation (D72)
The ENV1 Report ends with a short "how this was done" block (the commands of 2.3 and the checks of 2.4) that can be copied into `docs/OPERATIONS.md` when S12 is written.

### 2.2 Why these two are the ones to keep
They are the ones that run: `cv2` reports 5.0.0 (the headless build), the start-up banner reports pygame-ce 2.5.8, and every reference you have (digest, timing, live) was taken with exactly them. The headless build is also the right kind: neither `server.py` nor `pygame_display.py` opens an OpenCV window.

### 2.3 Steps on the Pi (service stopped)

**Step 1, BEFORE record on the current branch (`dev`):**

```
cd ~/glitchbooth
sudo systemctl stop glitchbooth.service
LOG_DIR=/tmp/gb_check .venv/bin/python tools/baseline.py pi-check ENV1 --before
LOG_DIR=/tmp/gb_check .venv/bin/python tools/baseline.py pi-check ENV1 --timing
```

**Step 2, safety copies (before anything is removed).** The wheels are downloaded first, so that a reinstall works even if the internet drops after the uninstall.

```
mkdir -p ~/wheels_env1
.venv/bin/python -m pip download --no-deps -d ~/wheels_env1 opencv-python-headless==5.0.0.93 pygame-ce==2.5.8
ls -la ~/wheels_env1
cp -a .venv ~/venv_backup_env1
du -sh ~/venv_backup_env1
```

Stop here if the download failed or the two wheel files are not listed.

**Step 3, remove all four, install the two (removing only one of a pair would delete files the other uses):**

```
.venv/bin/python -m pip uninstall -y opencv-python opencv-python-headless pygame pygame-ce
.venv/bin/python -m pip install --no-index --find-links ~/wheels_env1 opencv-python-headless==5.0.0.93 pygame-ce==2.5.8
```

**Step 4, verify:**

```
.venv/bin/python -m pip list 2>/dev/null | grep -i -E "opencv|pygame|numpy|pillow"
.venv/bin/python -m pip check
ls .venv/lib/python3.13/site-packages | grep -i -E "^(cv2|opencv|pygame)"
.venv/bin/python -c "import cv2, pygame; print(cv2.__version__, cv2.__file__, 'optimized:', cv2.useOptimized()); print('pygame', pygame.version.ver, 'CE:', getattr(pygame, 'IS_CE', False))"
```

Expected: one `opencv-python-headless` 5.0.0.93, one `pygame-ce` 2.5.8, no `opencv-python` or `pygame` lines, `pip check` clean, one `dist-info` folder each, `cv2` 5.0.0 optimized True, pygame 2.5.8 CE True.

**Step 5, `requirements.txt` (MacBook).** Branch `stage/ENV1` from `dev`, the two lines removed (2.1), commit, push. On the Pi: `git fetch`, `git switch stage/ENV1`, `git pull --ff-only`.

**Step 6, AFTER checks (service still stopped):**

```
LOG_DIR=/tmp/gb_check .venv/bin/python tools/baseline.py pi-check ENV1
LOG_DIR=/tmp/gb_check .venv/bin/python tools/baseline.py pi-check ENV1 --timing
```

**Step 7, live (service started, one preview tab open):**

```
sudo systemctl start glitchbooth.service
.venv/bin/python tools/baseline.py pi-check ENV1 --live --runs 3 --diag --label env1-clean
```

Then the booth checklist (section 6).

### 2.4 Pass rule

| Check | Pass |
|---|---|
| T1, T2 (including module load order), T11 | PASS, equal to BEFORE |
| **T4 Pi digest** | **identical** to `26e04a98e011eb3979c89bfd`. Any difference: stop, roll back, report |
| T5 timing | no effect slower than the same-day BEFORE by more than the larger of 10 percent or 0.5 ms; whole pipeline not above BEFORE + 5 percent |
| T6 live | max and idle fps at least 90 percent of the reference; RSS within +10 MB; temperature is **advisory** (reported, never the reason for a FAIL, D70), with `get_throttled` and the ARM clock from `--diag` as the real thermal check |
| Packages | exactly as in step 4 |
| Booth checklist | all ticked |

### 2.5 Merge (only if everything passes, in the same window)
MacBook: `git switch dev`, `git merge --ff-only stage/ENV1`, `git push origin dev`. Pi: `git switch dev`, `git pull --ff-only`, restart the service. Keep `~/venv_backup_env1` until the next window; it can be deleted afterwards.

### 2.6 Rollback
```
sudo systemctl stop glitchbooth.service
cd ~/glitchbooth
rm -rf .venv
mv ~/venv_backup_env1 .venv
git switch dev
sudo systemctl start glitchbooth.service
```
Then run `.venv/bin/python -m pip list 2>/dev/null | grep -i -E "opencv|pygame"`; it must show the original four lines again. (Offline reinstall of the two kept packages, if ever needed: `pip install --no-index --find-links ~/wheels_env1 ...`.)

### 2.7 Risks

| ID | Risk | Mitigation |
|---|---|---|
| R-1 | The download or install fails midway | Wheels are downloaded and listed before the uninstall; full backup of `.venv`; installation from local files only |
| R-2 | Files that silently came from the leftover packages were in use, so something changes (digest, fonts, audio) | The digest gate, the timing gate and the booth checklist; rollback is a folder swap |
| R-3 | Disk space for the backup | `df -h /` and `du -sh .venv` in block A; stop if free space is under twice the size of `.venv` |
| R-4 | `py-spy` accidentally ends up in the environment or the list | It is installed under `~/.local/bin`, outside the venv; the agent checks that `requirements.txt` does not mention it |

---

## 3. PERF-E6 and DISP0: throwaway experiment and measurement

### 3.1 What is changed (throwaway, never committed)
`pygame_display.py` on the Pi, by the script in Appendix A, which makes three edits and refuses to run unless each anchor line is found exactly once:
1. `TARGET_FPS = 60` becomes the tested value (60, 30 or 15).
2. A statistics block before the display loop and a time stamp at the start of each tick.
3. Just before the tick wait, a block that every 5 seconds writes one `[DIAG]` log line: ticks per second, mean and maximum busy time of a tick (the wall time of the drawing, which may include a wait for the screen refresh inside `flip`), the share of time the display is busy, and the number of **new video frames per second** (the rest of the ticks redraw an unchanged picture).

An optional second argument (0.001) also sets Python's thread switch interval to 1 ms for the variant E3 below. Nothing else in the file changes; the ticker moves a fixed 0.9 pixels per tick (`TICKER_SPEED`), so at a lower tick rate it moves proportionally slower. Every other animation is time-based.

### 3.2 One-time preparation (Pi)
Create the script `/tmp/e6_patch.py` from Appendix A (copy the block into `cat > /tmp/e6_patch.py` ... `EOF`, or save the text with an editor), then:

```
cd ~/glitchbooth
git status -sb
```
The only changes may be untracked or modified files under `docs/stages/`.

### 3.3 Variants (each about 5 minutes: two 60-second max and idle readings and the restarts the tool asks for)

For each row, run the block below with its tick value and label. Do them in this order, and **always revert before the next patch**.

| Variant | Tick target | Extra | Label |
|---|---|---|---|
| E0 | 60 | diagnostics only (this is the baseline of the session) | `tick60` |
| E1 | 30 | | `tick30` |
| E2 | 15 | | `tick15` |
| E3 (optional) | 60 | switch interval 0.001 | `tick60-sw1ms` |

```
cd ~/glitchbooth
sudo systemctl stop glitchbooth.service
git checkout -- pygame_display.py
python3 /tmp/e6_patch.py 30            # use 60, 30 or 15; for E3 write:  python3 /tmp/e6_patch.py 60 0.001
sudo systemctl start glitchbooth.service
# open ONE preview tab in the browser, then:
.venv/bin/python tools/baseline.py pi-check PERF-E6 --live --runs 2 --diag --label tick30
grep -h "\[DIAG\]" "$(ls -t ~/glitchbooth/logs/glitchbooth-*.log | head -1)" | tail -n 60
```

Paste: the whole output of the tool and of the `grep`. (The tool measures one max minute and one idle minute per run and asks you to restart the service between runs; with the patch applied, restarting keeps the same value.) The `[DIAG]` lines carry time stamps that line up with the tool's blocks.

### 3.4 How to read the result (decision rule)
Compare every variant with **E0 of the same session** (not with the old reference):

| Result at max knobs | Meaning |
|---|---|
| fps rises by **10 percent or more** at tick 30, or **15 percent or more** at tick 15, and the effect loop's CPU share in the `top -H` snapshot rises with it | **The display limits the effects.** Go to DISP1 (section 7) |
| fps rises by 3 to 10 percent | Partly the display; DISP work still pays, and the other half of the gap needs the next experiments (E3, OpenCV threads) |
| fps rises by **less than 3 percent** while the display thread's CPU clearly falls | The tick rate is **not** the limit; the hypothesis is wrong or incomplete. Do not start DISP1 on this evidence; look at cache and memory behaviour next |
| `[DIAG]` shows mean busy time above 16.7 ms at tick 60 | The display cannot reach 60 ticks per second at all today (it is saturated) |
| E3 changes fps by 5 percent or more | Python lock hand-off latency matters; add it to the thread discussion (T-2) |

My prediction if the hypothesis is right: roughly 6.5 to 7.5 fps at tick 30 and 7 to 9 fps at tick 15 (today 5.6 to 5.9; the upper bound is about 10.5). That is a prediction, not a result.

### 3.5 DISP0 recordings (py-spy; same commands you already ran)
Take them **after** the E variants, at the baseline and at the best variant, each 30 seconds. Set all knobs to max (or leave them at 0 for the idle ones) first. Use separate runs; do not mix them with the fps readings (the profiler adds a small load).

```
PID=$(pgrep -f "[p]ygame_display.py" | head -n 1)
echo "PID=$PID"
# CPU time (no lock option), at max and at idle:
sudo ~/.local/bin/py-spy record -o ~/disp0_cpu_max_tick60.svg  --pid "$PID" --duration 30
sudo ~/.local/bin/py-spy record -o ~/disp0_cpu_idle_tick60.svg --pid "$PID" --duration 30
# Python-lock time (lock option), at the best variant (patch applied with the best tick value):
sudo ~/.local/bin/py-spy record --gil -o ~/disp0_gil_max_best.svg  --pid "$PID" --duration 30
sudo ~/.local/bin/py-spy record --gil -o ~/disp0_gil_idle_best.svg --pid "$PID" --duration 30
```

The baseline CPU recordings need the service running with `python3 /tmp/e6_patch.py 60`; the "best" ones with the winning tick value. Say which state each file was taken in (idle or max, which tick target). I analyse the `.svg` files exactly as before.

### 3.6 Revert and confirm (block F)
```
cd ~/glitchbooth
sudo systemctl stop glitchbooth.service
git checkout -- pygame_display.py
git status -sb
git diff --stat
sudo systemctl start glitchbooth.service
```
`git status -sb` must show no change to any `.py` file, and `git diff --stat` must print nothing. **Never leave the patched file in place when the booth is used by visitors.**

---

## 4. Verification summary

| Stage | Checks | Not run |
|---|---|---|
| ENV1 | T1, T2, T4 (identical), T11, T5, T6, `pip check`, package list, booth checklist; `tools/proof.py facade` before and after (it exists, plan 16.3; expected unchanged because no `.py` file changes and the throwaway edit is never committed) | Any display change, any effect change |
| PERF-E6 | Measurement only | |
| DISP0 | Measurement only; the report states what was and was not measured | The screen's look is not changed in any step, so no screen comparison is needed; ENV1's checklist covers the library change |

---

## 5. Results to fill in (the agent builds `docs/stages/DISP0.md` and the E6 table from them)

### ENV1 Pi results (8 Dec 2026, `tuning.py` `275a7e187eeade13`)

| Run | Timestamp | T1 / T2 / T4 / T11 | T5 timing | T6 live (`--runs 3 --diag --label env1-clean`) |
|---|---|---|---|---|
| BEFORE (`--before`) | 2026-12-08 12:13:50 | PASS (`26e04a98e011eb3979c89bfd`, `0c768d564d82eac4623d2586`) | — | — |
| AFTER #1 | 2026-12-08 12:14:31 | PASS | **PASS** (sum `71.40 ms`, pipe@1023 `82.92 ms`) | — |
| LIVE | 2026-12-08 12:32:42 | — | — | **PASS**: max `5.83 fps` / `328.30 MB` / `62.60 C`; idle `14.90 fps` / `328.08 MB` / `59.80 C`; `throttled=0x0`, `2.40 GHz`; `top -H` display `99.4–99.8%` max / `82.2–83.2%` idle, effect loop `72.9–73.3%` max / `6.0–6.6%` idle |
| AFTER #2 | 2026-12-08 12:42:12 | PASS | — | — |
| AFTER #3 | 2026-12-08 12:43:07 | PASS | **FAIL** (`packet_corruption` `2.11 ms` > `1.86 ms` limit; sum `72.80 ms`, pipe@1023 `84.23 ms`) | — |
| AFTER #4 | 2026-12-08 12:49:28 | PASS | **FAIL** (`packet_corruption` `1.97 ms` > `1.86 ms` limit; sum `72.19 ms`, pipe@1023 `83.29 ms`) | — |

### DISP0 static inventory (`pygame_display.py` lines 592–965, verified on `dev @ ba5ab14`)

| Item | Call sites in loop | Notes |
|---|---|---|
| Text rendering (`.render(`) | 10 | 6 knob rows (label + value), highlighted row(s), instruction lines; none cached |
| Blits (`.blit(`) | 21 | Video, text surfaces, ticker strip loop, countdown corner, final rotated canvas blit |
| Canvas fill (`.fill(`) | 2 | Full-canvas fill at top of tick |
| Drawing calls (`pygame.draw.`) | 6 | Border, divider lines, guide rectangles |
| Transforms (`pygame.transform.`) | 9 | 2 per new video frame (flip/scale); 1 every tick (full-canvas rotation); rest in review screen |
| Display flip (`pygame.display.flip(`) | 1 | Once per tick |

### PERF-E6 / DISP0 Pi measurements (`[DIAG]` + `py-spy`, awaiting Pi runs)

| Variant | Max fps (median) | Idle fps | Display thread CPU max / idle | Effect loop CPU at max | `[DIAG]` ticks/s | busy mean / max (ms) | new video frames/s | Redundant ticks |
|---|---|---|---|---|---|---|---|---|
| E0 tick 60 | | | | | | | | |
| E1 tick 30 | | | | | | | | |
| E2 tick 15 | | | | | | | | |
| E3 tick 60 + 1 ms | | | | | | | | |

| Recording | State | Notes |
|---|---|---|
| CPU max, tick 60 | | |
| CPU idle, tick 60 | | |
| Lock max, best | | |
| Lock idle, best | | |

---

## 6. Booth checklist (ENV1; tick the items)
- [ ] Screen header, video, knob rows and the ticker look exactly as before (compare with a photo or memory of the old screen).
- [ ] Text is crisp and the same font as before (the "Impact" font fallback is unchanged).
- [ ] Glitch audio plays.
- [ ] Knob sweep on all six knobs, no error line.
- [ ] One capture, print and upload.
- [ ] 10 to 15 minute run with no `[HEALTH]` line.
- [ ] The first lines of the new log still show `pygame-ce 2.5.8 (SDL 2.32.10, Python 3.13.5)` and `SDL_VIDEODRIVER=kmsdrm`.

---

## 7. What comes next (not part of this approval)

1. **DISP1** (code, own proposal, screen identical): cache the rendered text, set the tick rate chosen from E6, and convert the ticker speed from pixels per tick to pixels per second (0.9 per tick at 60 ticks is 54 pixels per second) so that the look does not change when the tick rate does. Gate: screen identical, `proof.py facade` unchanged, fps and display CPU re-measured.
2. **DISP2:** redraw only what changed, then lay the interface out directly in the landscape screen's coordinates (no whole-canvas fill, rotation or blit).
3. **DISP3:** graphics-chip drawing or a separate process, only if still needed.
4. **Decision on the "Impact" font:** installing the font changes the look of the text, so it needs your approval as a screen change.
5. **OPT0** (realistic test scenes) and the Melt stage stay as planned.

## 8. Open decisions (recommended defaults)

| ID | Decision | Recommended default |
|---|---|---|
| D-1 | Run ENV1 before the experiments? | **Yes**, so all later numbers come from the clean environment; if ENV1 is rolled back, still run PERF-E6 |
| D-2 | Include the optional E3 (switch interval)? | Yes, it costs one more 5-minute variant and answers the lock hand-off question |
| D-3 | Include an OpenCV thread-count variant? | **No** (it edits `server.py`; ask for it separately if the results point to it) |
| D-4 | Delete `~/venv_backup_env1` and `~/wheels_env1` | After the next window, not before |

---

## 9. Differences from the plan text (section 16) and how they are handled

| Plan says | This proposal | Reason |
|---|---|---|
| DISP0 is an agent and sandbox measurement | DISP0 is mostly **Pi** measurement (the throwaway `[DIAG]` line and py-spy), plus a **static inventory** made from the source (Appendix B); the agent writes the Report from your pasted results | The sandbox has no kmsdrm display, so it cannot measure the Pi's tick cost. The static part needs no Pi |
| D75 order: OPT1 pair, then ENV1, then PERF-E6 | Same | |
| "Never mix an environment or display change into a BEFORE/AFTER pair" | Respected: ENV1 has its own BEFORE and AFTER; the experiments run only after ENV1 is accepted and merged (or after its rollback) and never change a BEFORE/AFTER pair | |
| D70 temperature advisory | Used in the ENV1 pass rule | |
| Facade: no new reads from `server` | The throwaway diagnostic reads `server.UI_FRAME_SEQ`, a name the display already reads (so it is not a new read), and it is never committed | |

---

## Appendix A. The throwaway patch script (`/tmp/e6_patch.py`, never committed)

Tested against a copy of the 2 Dec `pygame_display.py`: anchors found exactly once, the result compiles, a second run is refused, and the undo is `git checkout -- pygame_display.py`.

```python
"""THROWAWAY experiment patch for pygame_display.py (PERF-E6 / DISP0). Never commit.
Usage:  python3 /tmp/e6_patch.py <tick_target> [switch_interval_seconds]
Undo:   git checkout -- pygame_display.py
"""
import re
import sys

path = "pygame_display.py"
target = int(sys.argv[1])
switch = float(sys.argv[2]) if len(sys.argv) > 2 else None
src = open(path, encoding="utf-8").read()
if "[DIAG]" in src or "THROWAWAY" in src:
    sys.exit("already patched: run  git checkout -- pygame_display.py  first")


def once(text, anchor, label):
    if text.count(anchor) != 1:
        sys.exit(f"anchor for {label} found {text.count(anchor)} times (need exactly 1): {anchor!r}")


# 1) the tick target
a1 = "TARGET_FPS = 60\n"
once(src, a1, "TARGET_FPS")
src = src.replace(a1, f"TARGET_FPS = {target}  # THROWAWAY experiment value, revert with git checkout\n")

# 2) measurement state before the loop, and the start-of-tick time stamp
a2 = "    while not server.SHUTDOWN_EVENT.is_set():\n"
once(src, a2, "display loop start")
pre = "    # THROWAWAY diagnostic (DISP0): per-5-second tick statistics\n"
if switch is not None:
    pre += f"    import sys as _d_sys\n    _d_sys.setswitchinterval({switch})  # THROWAWAY\n"
pre += (
    "    _d_rep = time.perf_counter()\n"
    "    _d_ticks = 0\n"
    "    _d_sum = 0.0\n"
    "    _d_max = 0.0\n"
    "    _d_new = 0\n"
    "    _d_seq = server.UI_FRAME_SEQ\n"
)
src = src.replace(a2, pre + a2 + "        _d_t0 = time.perf_counter()\n")

# 3) the statistics, just before the tick wait
a3 = "        clock.tick(TARGET_FPS)\n"
once(src, a3, "clock.tick")
diag = (
    "        _d_now = time.perf_counter()\n"
    "        _d_busy = _d_now - _d_t0\n"
    "        _d_ticks += 1\n"
    "        _d_sum += _d_busy\n"
    "        if _d_busy > _d_max:\n"
    "            _d_max = _d_busy\n"
    "        if server.UI_FRAME_SEQ != _d_seq:\n"
    "            _d_seq = server.UI_FRAME_SEQ\n"
    "            _d_new += 1\n"
    "        if _d_now - _d_rep >= 5.0:\n"
    "            _d_span = _d_now - _d_rep\n"
    "            logger.info(\n"
    "                \"[DIAG] ticks/s %.1f | busy mean %.1f ms max %.1f ms | busy share %.0f%% \"\n"
    "                \"| new video frames/s %.1f | target %d\",\n"
    "                _d_ticks / _d_span,\n"
    "                1000.0 * _d_sum / _d_ticks,\n"
    "                1000.0 * _d_max,\n"
    "                100.0 * _d_sum / _d_span,\n"
    "                _d_new / _d_span,\n"
    "                TARGET_FPS,\n"
    "            )\n"
    "            _d_rep = _d_now\n"
    "            _d_ticks = 0\n"
    "            _d_sum = 0.0\n"
    "            _d_max = 0.0\n"
    "            _d_new = 0\n"
)
src = src.replace(a3, diag + a3)
open(path, "w", encoding="utf-8").write(src)
print(f"patched: TARGET_FPS={target}" + (f", switch interval {switch}" if switch else "") + "; [DIAG] line every 5 s")
```

---

## Appendix B. Static inventory of the display's per-tick work (from the source, today's file; no Pi needed)

Counted in the main loop (`while not server.SHUTDOWN_EVENT.is_set():` to `clock.tick(TARGET_FPS)`, lines 592 to 966). These are call sites, not run-time counts; the `[DIAG]` lines and the profiles supply the run-time numbers.

| Item | Call sites in the loop | What they mean in live mode (per tick, regardless of whether the picture changed) |
|---|---|---|
| Text rendering (`ui_font.render`) | 10 | 6 knob rows with a label and a value each (12 renders), plus one more per row that is currently highlighted (up to 6), plus one render per instruction line (`UI_INSTRUCTIONS`): **about 16 to 24 renders per tick**. None is cached |
| Blits | 21 | The video, every text surface, the ticker (a loop that blits one picture per ticker slot across the screen width), the countdown corner, and the final blit of the rotated canvas |
| Canvas fill | 2 | One full-canvas fill at the top of each tick |
| Drawing calls (`pygame.draw`) | 6 | Border, divider lines, guide rectangles |
| Transforms | 9 | Only 2 run per **new video frame** (flip and scale, lines 682 and 685); the rest belong to the review screen; **one runs every tick: the full-canvas rotation (line 962)** |
| Display flip | 1 | Once per tick (line 964) |
| Mode branches | 3 | live and countdown (lines 639 to 729), countdown (730), review (833) |

Two things this makes concrete for DISP1 and DISP2: the knob values change rarely but are re-rendered every tick, and the ticker is re-blitted every tick although it moves less than one pixel per tick. Both are what text caching and redraw-on-change target.
