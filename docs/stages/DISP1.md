# DISP1: display tick rate, time-based ticker, cached text

> One consolidated record per stage (plan v5, section 13). Rebuilt on 11 Dec 2026 from the stage file as it came back from the Pi (proposal, appendices, report and the Pi blocks). Nothing was removed: the proposal and report moved under part A with their headings lowered one level (numbered proposal sections are prefixed `Proposal`), the appendices moved to part D, and the Pi blocks to part B (`## Pi results` became `### Pi results`). **Added (marked as such):** section 0, report sections 4.1 to 4.8, the owner-supplied output in B and part E. The layout follows `ENV1.md` (parts 0, A, B, D, E); I have not seen plan 13.7.


## 0. Record

| | |
|---|---|
| **Status** | ACCEPTED and merged to `dev` on 10 Dec 2026 (owner's report). One pass rule is still OPEN: the screen-identity comparison output was not recorded (section E) |

- **Change:** `pygame_display.py` only: `TARGET_FPS` 60 to 30, ticker by time (54 px/s), cached text (`ui_text`, 256 entries). Hash `d0eede399ea8c3f1` (1009 lines) to `45b73c234ac3954c` (1033 lines).
- **Result:** max fps median **5.83 to 8.36 (+43.4 %)**, idle 14.90 to 14.95; display thread CPU 99.2 to 53.2 % at max and 86.5 to 40.5 % at idle; effect loop CPU at max 72.9 to 88.4 %; RSS 334.39 to 323.09 MB at max; digest, ledger and warm-up unchanged; facade 38/38 before and after.
- **Ticker:** constant 54.0 px/s (old build 44 to 56 px/s depending on load).
- **Live reference re-taken** (`ref --update DISP1 --include-live`, section 4.7); the timing reference is unchanged on purpose (D69).
- **References:** Pi blocks in section B are cited by time stamp, for example `[B 14:57:47]`.
- **Follow-up:** DISP2 (draw only what changed; the gallery band is the floor, see `DISP2.md`); the governor's 10 fps ceiling needs a second look after DISP2.

---

## A. Stage brief, proposal, report and sandbox record (MacBook)

Original title of this file: DISP1: display tick rate, time-based ticker, cached text (proposal) (proposal)

Earlier status line (superseded by section 0): **IMPLEMENTED on `stage/DISP1` (MacBook sandbox verified; waiting for Pi verification).**
Drafted: 9 Dec 2026, in the planning chat, from `PERF-E6_results_analysis.md` and `DISP0_profile_analysis.md`.
Lane: S (display module), but **not a split stage**: the merge-window rule applies (plan section 16). One committed file: `pygame_display.py`.
Screen: **unchanged by design.** The only intended difference a visitor could notice is that the ticker moves at a constant speed (section 1.2).

---

### Stage brief

```
STAGE BRIEF DISP1   plan v2.4 + section 16   base: dev (after the ENV1/OPT1 decisions)
Goal (one sentence): lift the live frame rate at max knobs from about 5.6 to about 8 fps by making the display do less work per
  second, without changing what the screen looks like.
Files the agent may change:   pygame_display.py (three changes: tick target, time-based ticker, cached text)
Files it must not touch:      server.py, state.py, tuning.py, every core/ file, tools/*, docs other than docs/stages/DISP1.md
Names read from `server`:     the 38 manifest entries (36 direct, 2 by name) must not change (no new reads; tools/proof.py facade before and after)
Decisions already made (with the reason):
  - Tick target 30 (measured +43 % at max knobs in PERF-E6; the video changes at most 15 times a second).
  - Ticker speed 54 pixels per second = today's nominal speed (0.9 pixel per tick at 60 ticks per second), now independent of the tick rate.
  - Text cache keyed by (text, colour), same render call as before, bounded at 256 surfaces.
Open decisions: see section 7 (each has a recommended default).
Names that must stay: every module-level name that exists today (TICKER_SPEED keeps its name; its meaning becomes pixels per second).
Tests and pass rule: T1, T2, T4 (Pi digest identical), T11, tools/proof.py (facade, undefined, loggers, imports-exist, cycles, side-effects, layering),
  screen identity (canvas comparison outside the video window and the ticker, 0 different pixels), ticker speed 54 +/- 3 px/s,
  live: max fps >= 7.5 and at least 30 % above the same-session BEFORE, idle fps >= 90 % of the reference; booth checklist.
Stop rule: anything outside pygame_display.py, or a new read from server, is stopped and reported, not done.
Phase 1 first: write the Proposal and wait for APPROVED DISP1.
```

### Plain-language summary

1. The screen is redrawn up to 60 times a second although the camera picture changes at most 15 times a second. That keeps one CPU core busy and slows the effects down to about 5.6 frames per second at max knobs.
2. This stage makes three small changes in one file: redraw 30 times a second instead of 60, move the ticker by elapsed time instead of by tick count, and keep the rendered text between ticks instead of rendering it again every tick.
3. The measured effect of the first change alone was **7.95 fps** instead of 5.56 (PERF-E6, tick 30). The text cache removes a little more work.
4. Nothing on the screen moves, changes colour or changes text. The only difference you may see is that the ticker now runs at one constant speed (54 pixels per second). Today it runs at 47 to 56 pixels per second, depending on how busy the booth is.
5. A throwaway check saves the picture of the screen (before it is turned for the monitor) from the old and the new program and compares every pixel outside the video window and the ticker. It must find zero differences.
6. The text cache keeps at most 256 rendered lines (about 2 MB); when it is full it is emptied. Memory stays flat.
7. No new reads from `server.py`: the display facade stays exactly as it is (checked by `tools/proof.py facade` and by a count in this proposal).
8. Everything that follows (redraw only what changed, no whole-canvas rotation) is DISP2 and is not in this stage.
9. Rollback: one git revert, or `git switch dev` on the Pi.
10. After the merge the live-frame-rate reference is re-taken (plan rule), because the frame rate at max knobs changes on purpose.

---

### Proposal 0. Preconditions, order, windows

| #   | Precondition                                                                              | Why                                                                     |
| --- | ----------------------------------------------------------------------------------------- | ----------------------------------------------------------------------- |
| P-1 | OPT1 and ENV1 are accepted and merged, or you decide in writing which branch the Pi is on | D75: never mix an environment or effect change into a BEFORE/AFTER pair |
| P-2 | PERF-E6 and DISP0 are done (they are)                                                     | They are the evidence for this stage                                    |
| P-3 | No split stage between its BEFORE run and its acceptance                                  | Merge-window rule                                                       |
| P-4 | The two throwaway checks (Appendices B and C) are saved under `/tmp` on the Pi            | Section 3                                                               |

You can do the sandbox part (steps 1 to 3 of section 3) any time. Every Pi step is for a merge window. The branch can wait parked.

---

### Proposal 1. Scope

#### 1.1 The three changes (exact diff in Appendix A)

| ID  | Change                                                                                                                                                                                                                                            | Why it is safe                                                                                                                                           |
| --- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------- |
| C1  | `TARGET_FPS = 60` becomes `30`                                                                                                                                                                                                                    | PERF-E6 measured it. The video never changes more than 15 times a second, so at 30 ticks every new camera picture is shown within 33 ms instead of 17 ms |
| C2  | The ticker moves by time: `TICKER_SPEED` becomes 54.0 pixels per second and each tick adds `TICKER_SPEED x elapsed seconds` (the elapsed time is capped at 0.1 s per tick)                                                                        | At 60 ticks per second 54 pixels per second is exactly today's 0.9 pixel per tick. The cap stops a jump after a stall                                    |
| C3  | Text that is rendered every tick today (header, six knob labels, six values, glow, eight instruction lines, and on the review screen the session line, the two status lines and the footer) is rendered once per text and colour and then re-used | The same `ui_font.render(text, True, colour)` call produces the surface; only the number of calls changes. Blitting a surface does not change it         |

#### 1.2 The one visible difference

Today the ticker speed is 0.9 pixel per tick, so it follows the tick rate that the booth actually reaches: about 56 pixels per second at idle (62 ticks per second) and about 47 at max knobs (52 ticks). After C2 it is 54 pixels per second always. If you want another speed, change the constant `TICKER_SPEED` (pixels per second).

#### 1.3 Not in scope

- Redrawing only what changed, laying the screen out without the whole-canvas rotation, removing the full fill, partial screen updates: **DISP2**.
- The "Impact" font (the booth falls back to a default font today; installing it would change the look).
- Any change in `server.py`, `state.py`, `tuning.py`, effects, tools or the governor ceiling.
- The real size of the surface the program gets under `SDL_VIDEO_KMSDRM_SCALING=1` (the program sets this; my earlier test did not). It is a DISP2 prerequisite and is measured there.

#### 1.4 Facts checked

- The base file is the recorded one: `pygame_display.py` SHA-256 (first 16) `d0eede399ea8c3f1`, 1009 lines (the hash in `BASELINE.md`).
- Expected after the change: `45b73c234ac3954c`, 1033 lines.
- `tools/proof.py facade`, run during drafting on the old and on the new file: **PASS (38/38 resolved) for both**. My own count of `server.<name>` reads agrees: 37 distinct names and 76 reads before and after, none added or removed. `undefined`, `imports-exist`, `cycles` and `layering` also PASS on both.
- The display's health heartbeat limit is 15 seconds (`DISPLAY_HEARTBEAT_MAX_AGE`); 30 ticks per second is far inside it.
- `ui_text`, `_TEXT_CACHE`, `_TEXT_CACHE_MAX`, `TICKER_MAX_STEP_SECONDS` and `ticker_last_tick` are new names inside the display module only; no Python module imports `pygame_display.py` (the tools only read it as a file).

---

### Proposal 2. Verification plan

#### 2.1 Sandbox (MacBook, agent, after approval)

| Check                                                                                        | Pass rule                                                                                                                                               |
| -------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------- |
| T1 `py_compile` of `server.py`, `core/`, `config/`, `ops/`, `pygame_display.py`              | no error                                                                                                                                                |
| `tools/proof.py facade` before and after                                                     | PASS, the same count (37 names)                                                                                                                         |
| `tools/proof.py undefined`, `loggers`, `imports-exist`, `cycles`, `side-effects`, `layering` | PASS                                                                                                                                                    |
| T4 sandbox digest, T11                                                                       | identical (no effect file changes)                                                                                                                      |
| Cache helper test with a stand-in font (Appendix D, a throwaway in `/tmp`)                   | passes: same surface for the same text and colour, different for a different colour, size stays at or under 256 after a full sweep of 1,024 knob values |
| Ticker arithmetic (Appendix D)                                                               | 540 pixels in 10 seconds at 60, 30 and 15 ticks per second; a 0.5 s stall moves it by at most 5.4 pixels                                                |

Not run in the sandbox: the screen itself (no `kmsdrm` display, and pygame is not in the sandbox I used for drafting; the agent runs the Appendix D test with whatever Python the Mac venv has, using the stand-in font).

#### 2.2 Pi (owner, in a window)

| Check                                                                                                    | Pass rule                                                                                                                                                                                                                                                                      |
| -------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| `pi-check DISP1` (T1, T2, T4, T11)                                                                       | PASS; **digest identical** to `26e04a98e011eb3979c89bfd`                                                                                                                                                                                                                       |
| Screen identity: canvas comparison (Appendices B and C)                                                  | **0 different pixels** outside the video window and the ticker band                                                                                                                                                                                                            |
| Ticker speed (the `[CHECK]` log lines of the new build)                                                  | 54 +/- 3 pixels per second                                                                                                                                                                                                                                                     |
| Live `pi-check DISP1 --live --runs 3 --diag --label disp1-after`, against the BEFORE of the same session | max fps **>= 7.5** and **at least 30 percent above** the BEFORE reading; idle fps at least 90 percent of 14.9; RSS within +10 MB; display thread CPU at idle **<= 55 percent**, at max **<= 70 percent**; effect loop CPU at max **>= 80 percent**; temperature advisory (D70) |
| Booth checklist (section 4)                                                                              | all ticked                                                                                                                                                                                                                                                                     |

---

### Proposal 3. Procedure (Pi, in a window; every command is copy-paste)

**For steps 3 and 5:** turn all six knobs fully to the same end (for example all fully left) and do not touch them during either capture, so that the knob values on the screen are identical in both.

**Step 1: BEFORE on `dev`, service stopped, then a live reading with the old build**

```
cd ~/glitchbooth
sudo systemctl stop glitchbooth.service
git switch dev && git pull --ff-only && git status -sb
LOG_DIR=/tmp/gb_check .venv/bin/python tools/baseline.py pi-check DISP1 --before
sudo systemctl start glitchbooth.service
# open ONE preview tab, then run the tool and follow its prompts for the max and idle minutes:
.venv/bin/python tools/baseline.py pi-check DISP1 --live --runs 3 --diag --label disp1-before
sudo systemctl stop glitchbooth.service
```

**Step 2: save the two helper scripts** from Appendices B and C as `/tmp/disp1_check_patch.py` and `/tmp/disp1_compare.py` (for example `cat > /tmp/disp1_check_patch.py` ... `EOF`).

**Step 3: screen capture of the OLD build (about 25 seconds)**

```
cd ~/glitchbooth
python3 /tmp/disp1_check_patch.py old
.venv/bin/python pygame_display.py
```

Wait for the line `[CHECK] canvas saved to /tmp/disp1_canvas_old.png` (about 8 seconds after the screen appears) and one or two `[CHECK] ticker speed` lines, then press **Ctrl+C**. Then:

```
git checkout -- pygame_display.py
git status -sb
```

`git status -sb` must show no change to `pygame_display.py`.

**Step 4: switch to the new build and run the static checks**

```
git fetch && git switch stage/DISP1 && git pull --ff-only
LOG_DIR=/tmp/gb_check .venv/bin/python tools/baseline.py pi-check DISP1
```

**Step 5: screen capture of the NEW build**

```
python3 /tmp/disp1_check_patch.py new
.venv/bin/python pygame_display.py
```

Wait for `[CHECK] canvas saved to /tmp/disp1_canvas_new.png` and the `[CHECK] ticker speed` lines (expect about 54), press **Ctrl+C**, then `git checkout -- pygame_display.py` and `git status -sb` (clean).

**Step 6: compare**

```
.venv/bin/python /tmp/disp1_compare.py /tmp/disp1_canvas_old.png /tmp/disp1_canvas_new.png
```

Expected output: `IDENTICAL outside the video window and the ticker band`. If it prints DIFFERENT, paste the line and send both PNG files; the usual cause is a knob that moved between the two runs (the bounding box will then sit on a knob value).

**Step 7: live reading with the new build**

```
sudo systemctl start glitchbooth.service
# open ONE preview tab, then:
.venv/bin/python tools/baseline.py pi-check DISP1 --live --runs 3 --diag --label disp1-after
```

Then the booth checklist (section 4). Paste the tool output and the compare line.

**Step 8: accept and merge (same window, only if everything passes)**

- MacBook: `git switch dev && git merge --ff-only stage/DISP1 && git push origin dev`
- Pi: `git switch dev && git pull --ff-only`, then restart the service.
- Re-take the live reference (plan section 16): `.venv/bin/python tools/baseline.py ref --update DISP1 --include-live` (type `yes` after reading the diff). This updates only the live values, from the passing AFTER result.

---

### Proposal 4. Booth checklist (tick)

- [ ] Live screen looks like before: header, ONLINE mark, PRINTS and UPLOADS marks, six knob rows (labels left, values right), the line of instructions, the green video border, the QR guide square.
- [ ] Turn one knob: its row lights up (the highlight and its shadow), the value changes at once, and after a moment the row returns to normal green. A knob whose effect is switched off still shows the warning text in red.
- [ ] The ticker moves smoothly with no jumps. With a stopwatch: one photo width (250 pixels) takes about 4.6 seconds to pass a fixed point.
- [ ] Press the button: the countdown digits appear in the corner, the flash is shown, the PRINTING text appears, then the review screen with the session line, the two status lines, the QR and the footer text; the button returns to live.
- [ ] Glitch audio plays.
- [ ] 10 to 15 minute run: no `[HEALTH]` line, memory flat (`memory_rss_mb` in the log or the tool output).

---

### Proposal 5. Rollback

- Before merge (Pi): `git switch dev`, restart the service.
- After merge: MacBook `git revert --no-edit <stage commit>` (one commit, one file), push; Pi `git pull --ff-only`, restart.
- Emergency: `git checkout pre-DISP1` (tag the agent creates at the start).
- Live reference: if it was updated and you roll back, run `ref --update <ID> --include-live` again after the rollback's own passing run.

### Proposal 6. Risks

| ID  | Risk                                                                                                                                      | Mitigation                                                                                                                                                                                                    |
| --- | ----------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| R-1 | At 30 ticks per second the ticker steps 1.8 pixels per tick instead of 0.9 and may look less smooth                                       | It is a constant: set `TARGET_FPS` to 40 and `TICKER_SPEED` unchanged if you prefer (estimated max fps about 7.1 at 40, interpolated from 7.95 at 30 and 5.56 at 60; not measured). The booth check judges it |
| R-2 | The screen differs somewhere I did not compare (the countdown, flash, PRINTING and review screens are checked by eye, not pixel-compared) | They use the same cached helper and untouched drawing code; the checklist covers them. The pixel comparison covers the live screen's text regions, which are the cached ones in the live path                 |
| R-3 | The two screen captures differ because a knob moved                                                                                       | Section 3 says to leave the knobs; the compare output shows where the difference sits                                                                                                                         |
| R-4 | The cache grows                                                                                                                           | Bounded at 256 entries (emptied when full), about 2 MB; a full sweep of one knob (1,024 values) tested                                                                                                        |
| R-5 | A stalled display makes the ticker jump                                                                                                   | The step is capped at 0.1 s (5.4 pixels)                                                                                                                                                                      |
| R-6 | The throwaway patch is left in `pygame_display.py`                                                                                        | The steps end with `git checkout` and `git status -sb`; the patch script refuses to patch twice                                                                                                               |
| R-7 | Ticker speed differs from the one people are used to (today 47 to 56 px/s)                                                                | Constant 54 is the nominal value; the check log shows today's value for comparison                                                                                                                            |

### Proposal 7. Open decisions (recommended defaults)

| ID  | Decision                                         | Default                                                                                                                                      |
| --- | ------------------------------------------------ | -------------------------------------------------------------------------------------------------------------------------------------------- |
| D-1 | Tick target                                      | **30**. Alternatives: 20 (fewer ticks: estimated max fps about 8.8 and ticker steps of 2.7 pixels, not measured) or 40 (estimated about 7.1) |
| D-2 | Ticker speed                                     | **54 px/s** (nominal today). Change the constant if you want slower or faster                                                                |
| D-3 | Re-take the live reference after the merge       | **Yes** (`ref --update DISP1 --include-live`), per plan section 16                                                                           |
| D-4 | Keep the throwaway check scripts after the stage | **No**; they live in `/tmp`; DISP2 will need a variant of the canvas comparison, which can become a `tools/baseline.py` subcommand then      |

### Proposal 8. Expected results (estimates; not measurements)

- Max knobs: **about 7.9 to 8.3 fps** (PERF-E6 tick 30 measured 7.95; the text cache removes about 0.5 ms of CPU and about 0.4 ms of lock per tick).
- Display thread CPU: about 40 percent at idle and 55 to 60 percent at max (tick 30 measured 42 and 58).
- Effect loop CPU at max: about 87 percent (measured 86.8).
- Idle fps unchanged (14.9); idle temperature about 4 to 5 C lower than at tick 60.

### Proposal 9. What comes next (not part of this approval)

1. **DISP2:** redraw only what changed (video when a new camera picture arrives, ticker on its own timer, text on change), lay the screen out directly for the landscape monitor (no whole-canvas rotation, no whole-canvas fill), and test partial screen updates. It targets the remaining 15 to 19 ms per tick, of which the rotation and the flip are about 70 percent. Prerequisite measurement: the real surface size under `SDL_VIDEO_KMSDRM_SCALING=1`.
2. **Governor ceiling and cost weights:** once the display work is done the frame rate at max knobs will approach the 10 fps ceiling (all-knobs-max intensity is 1.0), while the effects need about 83 ms (12 fps). Reviewing the ceiling steps is a tuning decision for you, together with CostRecal2.
3. **Effect optimizations (OPT0, OPT2, ...)** count for more after DISP1/DISP2: the effect loop becomes almost the whole pass.

---


---

### Report (plan 13.3)

#### 1. Summary & Hashes

Implemented **DISP1** (`C1`, `C2`, `C3`) on `stage/DISP1` (from `pre-DISP1`) with Section 7 defaults (`TARGET_FPS = 30`, `TICKER_SPEED = 54.0` px/s, `TICKER_MAX_STEP_SECONDS = 0.1` s, `_TEXT_CACHE_MAX = 256`). Only `pygame_display.py` was modified.

| File                | Before SHA-256 (first 16) | Before Lines | After SHA-256 (first 16) | After Lines |
| ------------------- | ------------------------- | ------------ | ------------------------ | ----------- |
| `pygame_display.py` | `d0eede399ea8c3f1`        | 1009         | `45b73c234ac3954c`       | 1033        |

The after-hash and line count match Section 1.4 identically.

#### 2. MacBook Sandbox Verification Results

Environment: `/Users/gelerli/Desktop/glitch-booth-git/venv/bin/python`

| Check                                                                                                | Result           | Output / Evidence                                                                                                                                    |
| ---------------------------------------------------------------------------------------------------- | ---------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------- |
| **T1** (`py_compile` on `server.py`, `pygame_display.py`, `core/`, `config/`, `ops/`)                | **PASS**         | `T1_PY_COMPILE_OK` (exit code 0)                                                                                                                     |
| **T2** (`import core.pipeline, tuning`)                                                              | **PASS**         | `T2_OK disabled effects: []`                                                                                                                         |
| **`tools/proof.py facade`** (BEFORE & AFTER)                                                         | **PASS**         | `PASS facade (38/38 resolved)` (36 direct + 2 `getattr`, unchanged)                                                                                  |
| **`tools/proof.py`** (`undefined`, `loggers`, `imports-exist`, `cycles`, `side-effects`, `layering`) | **PASS**         | All 6 checks PASS (4 known logger exceptions)                                                                                                        |
| **T4** (`tools/baseline.py digest`) BEFORE & AFTER                                                   | **PASS (EQUAL)** | BEFORE & AFTER: `frames 275 pixel digest d84ed20a07e6e5b9f6b05560`, `disabled effects: []`                                                           |
| **T11** (`tools/baseline.py ledger`) BEFORE & AFTER                                                  | **PASS (EQUAL)** | BEFORE & AFTER: `ledger vectors 60 digest 0c768d564d82eac4623d2586`                                                                                  |
| **Appendix D cache helper test** (AST-extracted `ui_text` with stand-in font)                        | **PASS**         | Same `(text, colour)` returns same surface object; different colour returns different surface; across 1,024 knob values `max_len=256`, `final_len=2` |
| **Appendix D ticker arithmetic test** (`TICKER_SPEED = 54.0`, `TICKER_MAX_STEP_SECONDS = 0.1`)       | **PASS**         | 10 s moves `540.00 px` at 60, 30, and 15 ticks/s; 0.5 s stall step capped at `5.4 px` (total `543.60 px`)                                            |

#### 3. What could not be tested on the MacBook

- Raspberry Pi `kmsdrm` display rendering, `pi-check DISP1` (T4 against Pi reference), screen-identity canvas comparison (`/tmp/disp1_check_patch.py` + `/tmp/disp1_compare.py`), `[CHECK]` ticker speed measurement, live FPS/CPU reading (`pi-check DISP1 --live --runs 3 --diag --label disp1-after`), and the Section 4 booth checklist.

#### 4. Raspberry Pi verification results

##### 4.1 Static checks (references: `[B 14:07:07]` BEFORE on `dev`, `[B 14:29:59]` AFTER on `stage/DISP1`)

| Check | BEFORE | AFTER | Values (identical before and after) |
|---|---|---|---|
| T1 `py_compile` (46 files) | PASS | PASS | |
| T2 import and start-up | PASS | PASS | `disabled effects: []` |
| **T4 Pi digest** | PASS | PASS | `26e04a98e011eb3979c89bfd` (275 frames) |
| T11 ledger and warm-up | PASS | PASS | ledger `0c768d564d82eac4623d2586`, warm-up `ba3557c4f70739fcfbb01e30` |

`tuning.py` hash `275a7e187eeade13` in every block.

##### 4.2 Live readings (`--live --runs 3 --diag`; BEFORE `[B 14:26:55]`, AFTER `[B 14:57:47]`)

| | BEFORE (`dev`, 60 ticks per second) | AFTER (`stage/DISP1`, 30 ticks per second) |
|---|---|---|
| Max fps, runs 1 / 2 / 3 | 5.85 / 5.83 / 5.75 | 8.36 / 8.14 / 8.37 |
| **Max fps, median** | **5.83** | **8.36 (+43.4 %)** |
| Idle fps, runs 1 / 2 / 3 | 14.90 / 14.90 / 14.89 | 14.95 / 14.95 / 14.95 |
| Idle fps, median | 14.90 | 14.95 |
| RSS max, runs 1 / 2 / 3 (MB) | 325.59 / 335.14 / 334.39 | 322.39 / 323.78 / 323.09 |
| RSS max / idle, median (MB) | 334.39 / 330.75 | 323.09 / 326.61 |
| Temperature max / idle, median (C) | 66.40 / 62.60 | 63.10 / 58.20 |
| T6 | FAIL (temperature only; advisory, D70) | PASS |

- The first AFTER live attempt `[B 14:37:42]` is not a measurement: the tool could not reach `localhost:5000/state` (connection refused, the service was not running). The repeat at 14:57:47 is the valid one.
- Throttle flags and the ARM clock are in the `--diag` blocks of section B.

##### 4.3 Per-thread CPU (`top -H`, by thread id: display = main thread, effect loop = the next one, camera = the third)

| | Display, max (runs 1 / 2 / 3) | Display, idle | Effect loop, max | Camera, max |
|---|---|---|---|---|
| BEFORE | 99.0 / 99.6 / 99.2 % (median 99.2) | 91.8 / 82.4 / 86.5 % (median 86.5) | 72.9 / 72.5 / 73.1 % (median 72.9) | 3.0 to 3.4 % |
| AFTER | 52.8 / 54.7 / 53.2 % (**median 53.2**) | 40.5 / 40.5 / 40.7 % (**median 40.5**) | 88.6 / 88.4 / 88.4 % (**median 88.4**) | 3.0 to 3.2 % |

##### 4.4 The pass rules of the stage brief against the results

| Rule | Result | Verdict |
|---|---|---|
| T1, T2, T4 (digest identical), T11 | all PASS, digest and ledger unchanged | PASS |
| `tools/proof.py` facade 38/38 and the other six checks | PASS before and after (4.1 and the sandbox table above) | PASS |
| Max fps at least 7.5 and at least 30 % above the same-session BEFORE | 8.36; +43.4 % | PASS |
| Idle fps at least 90 % of the reference (14.9) | 14.95 | PASS |
| RSS within +10 MB of the reference | 323.09 and 326.61 MB against 331.14 and 331.55 | PASS |
| Display thread CPU at idle at most 55 %, at max at most 70 % | 40.5 % and 53.2 % | PASS |
| Effect loop CPU at max at least 80 % | 88.4 % | PASS |
| Ticker speed 54 +/- 3 px/s | 54.0 px/s (4.5) | PASS |
| Screen identity: 0 different pixels outside the video window and the ticker | **comparison output not recorded** (4.6) | OPEN |
| Booth checklist | owner reported "everything seems to be in order" on 10 Dec; the individual items were not recorded | reported by the owner |
| Temperature | advisory (D70): 63.1 / 58.2 C against 66.4 / 62.6 C before | n/a |

Against the estimates of Proposal 8: max fps 8.36 (estimate 7.9 to 8.3), display thread 53.2 % at max and 40.5 % at idle (estimate about 55 to 60 % and 40 %), effect loop 88.4 % (estimate about 87 %), idle temperature 4.4 C lower (estimate 4 to 5 C).

##### 4.5 Ticker speed (`[CHECK]` lines of the throwaway patch, owner-supplied, section B)
- **Old build** (11 lines, 14:27:40 to 14:28:30): 55.3, 53.9, 56.0, 56.1, 53.3, 49.2, 48.4, 47.6, 49.5, 47.1, 44.4 px/s: the speed followed the load and fell by about 20 % during the run.
- **New build** (19 lines, 14:32:06 to 14:33:37): 54.1, 53.2, then 54.0 on all 17 following lines: constant, inside 54 +/- 3.

##### 4.6 Screen identity (canvas comparison)
The two canvases were saved (`[CHECK] canvas saved` for the old build at 14:27:43 and for the new build at 14:32:09, section B). **The output of `/tmp/disp1_compare.py` is not in the evidence I have**, so the pass rule "0 different pixels" is recorded as OPEN until the owner adds the line (section E). The comparison masks the video window and the ticker band; the gallery photos are chosen at random on every start, which is why the band is masked in this stage.

##### 4.7 Reference update (owner-supplied output, section B)
`ref --update DISP1 --include-live`, source: the latest passed `pi-check` result. Live values changed: `fps_max` 5.5 to 8.360403263609776; `fps_idle` 14.9 to 14.954634656085073; `rss_max_mb` 331.14 to 323.09; `rss_idle_mb` 331.55 to 326.61; `temp_max_c` 62.0 to 63.1; `temp_idle_c` 59.8 to 58.2. Unchanged: digest, disabled effects, labels, ledger digest, warm-up digest, tuning hash and the timing block (deliberately, D69). The resulting `reference.json` was supplied as `reference_1.json` and matches this diff.

##### 4.8 Merge
Merged to `dev` by the owner on 10 Dec 2026 (reported in the chat). The merge commit hash was not supplied.
The `[CHECK]` lines the owner saw in a log afterwards came from the throwaway patch only; the owner removed it.


---

## B. Pi record (results appended by `pi-check` on the Pi)

### Source: Pi, DISP1

### Pi results — BEFORE

- **Timestamp:** 2026-12-10 14:07:07
- **Mode:** pi
- **`tuning.py` hash:** `275a7e187eeade13`

| Check | Result |
|---|---|
| T1 py_compile | PASS |
| T2 import + startup | PASS |
| T4 digest | PASS |
| T11 ledger + warmup | PASS |

### `py_compile (46 files)`
```
compiled 46 file(s)
```
### `/home/glitchbooth/glitchbooth/.venv/bin/python -X importtime -c "..."`
```
GB_SYS_MODULES_ORDER=["config", "config.paths", "telemetry", "ops", "ops.logging_setup", "config.env", "config.settings", "tuning", "state", "core", "core.effects", "core.scale", "core.effects.ascii_matrix", "ops.notice", "ops.fsutil", "core.effects.crt", "core.noise", "core.effects.bitwise_databend", "core.effects.block_shuffle", "core.effects.chroma_bleed", "core.effects.chroma_shift", "core.effects.contour_ripple", "core.effects.data_mosh", "core.effects.fisheye", "core.effects.jpeg_crush", "core.effects.melt", "core.effects.moire_overlay", "core.effects.packet_corruption", "core.effects.pixellation", "core.palettes", "core.effects.posterize", "core.effects.scanline_ridge", "core.effects.signal_drift", "core.effects.slice_glitch", "core.effects.vertical_roll", "core.pipeline", "server"]
disabled effects: []
legacy -X importtime order (diagnostic only): config, config.paths, telemetry, ops, ops.logging_setup, config.env, config.settings, tuning, state, core, core.effects, core.scale, core.effects.ascii_matrix, ops.notice, ops.fsutil, core.effects.crt, core.noise, core.palettes, core.pipeline, server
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

### Pi results

- **Timestamp:** 2026-12-10 14:26:55
- **Mode:** pi
- **`tuning.py` hash:** `275a7e187eeade13`

| Check | Result |
|---|---|
| T6 live | FAIL |

**Thresholds used:**
- D27 (Plan 12.5), median of 3 runs: FPS >= 90% of reference, RSS <= +10 MB, temperature <= +3 C for max and idle

### `tools/baseline.py pi-check --live --runs 3 --diag --label disp1-before`
```
Service control: the tool does not start or stop the service.
run 1 max: {'fps': 5.851345242189079, 'frame_id_advanced': True, 'rss': 325.59, 'temp': 65.9, 'elapsed': 60.00454592704773}
=== RUN 1/3 MAX diagnostics [disp1-before] ===
top -H, second snapshot (first 25 lines):
top - 14:09:49 up 14 min,  2 users,  load average: 1.57, 1.08, 0.68
Threads: 183 total,   3 running, 180 sleeping,   0 stopped,   0 zombie
%Cpu(s): 44.8 us,  2.6 sy,  0.1 ni, 51.8 id,  0.1 wa,  0.0 hi,  0.6 si,  0.0 st 
MiB Mem :    988.5 total,    191.4 free,    479.0 used,    397.4 buff/cache     
MiB Swap:    988.0 total,    988.0 free,      0.0 used.    509.5 avail Mem 

    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND
   1660 glitchb+  20   0 2540656 333232 101424 R  99.0  32.9   2:06.27 python
   1671 glitchb+  20   0 2540656 333232 101424 R  72.9  32.9   0:33.10 python
   1673 glitchb+  20   0 2540656 333232 101424 S   3.4  32.9   0:03.53 python
    600 root       0 -20       0      0      0 I   2.0   0.0   0:09.97 kworker/u17:2-uvcvideo
   1560 root       0 -20       0      0      0 I   2.0   0.0   0:01.34 kworker/u17:1-uvcvideo
   1270 root       0 -20       0      0      0 I   1.8   0.0   0:07.66 kworker/u17:5-uvcvideo
   1686 glitchb+  20   0 2540656 333232 101424 S   1.8  32.9   0:01.16 python
     72 root       0 -20       0      0      0 I   1.6   0.0   0:05.32 kworker/u17:0-uvcvideo
     50 root      20   0       0      0      0 S   1.0   0.0   0:00.13 kcompactd3
   1691 glitchb+  20   0 2540656 333232 101424 S   1.0  32.9   0:01.08 SDLAudioP2
   1233 glitchb+  20   0   22288   8128   5216 S   0.4   0.8   0:00.09 sshd-session
   1416 root      20   0       0      0      0 I   0.4   0.0   0:00.31 kworker/0:0-events_power_efficient
   1690 glitchb+  39  19 2540656 333232 101424 S   0.4  32.9   0:00.53 SDLHotplugALSA
      1 root      20   0   26016  15312  10304 S   0.2   1.5   0:02.53 systemd
     16 root      20   0       0      0      0 I   0.2   0.0   0:00.96 rcu_preempt
     44 root      20   0       0      0      0 I   0.2   0.0   0:00.70 kworker/u16:1-v3d_render
   1610 root      20   0       0      0      0 I   0.2   0.0   0:00.18 kworker/u16:0-v3d_render
   1692 glitchb+  20   0 2540656 333232 101424 S   0.2  32.9   0:00.08 python
whole-system top, second snapshot (header and first 15 processes):
top - 14:09:54 up 14 min,  2 users,  load average: 1.69, 1.11, 0.69
Tasks: 151 total,   3 running, 148 sleeping,   0 stopped,   0 zombie
%Cpu(s): 43.7 us,  2.2 sy,  0.1 ni, 53.3 id,  0.0 wa,  0.0 hi,  0.7 si,  0.0 st 
MiB Mem :    988.5 total,    190.1 free,    480.2 used,    397.6 buff/cache     
MiB Swap:    988.0 total,    988.0 free,      0.0 used.    508.3 avail Mem 

    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND
   1660 glitchb+  20   0 2540656 333232 101424 R 179.0  32.9   2:55.86 python
   1270 root       0 -20       0      0      0 I   3.0   0.0   0:07.81 kworker/u17:5-uvcvideo
     72 root       0 -20       0      0      0 I   1.2   0.0   0:05.38 kworker/u17:0-uvcvideo
    600 root       0 -20       0      0      0 R   1.2   0.0   0:10.04 kworker/u17:2-uvcvideo
   1747 root       0 -20       0      0      0 I   1.2   0.0   0:00.19 kworker/u17:4-uvcvideo
     15 root      20   0       0      0      0 S   0.2   0.0   0:00.13 ksoftirqd/0
     16 root      20   0       0      0      0 I   0.2   0.0   0:00.97 rcu_preempt
     44 root      20   0       0      0      0 I   0.2   0.0   0:00.71 kworker/u16:1-v3d_render
    510 root      20   0       0      0      0 S   0.2   0.0   0:00.09 brcmf_wdog/mmc1:0001:1
   1416 root      20   0       0      0      0 I   0.2   0.0   0:00.32 kworker/0:0-events
   1610 root      20   0       0      0      0 I   0.2   0.0   0:00.20 kworker/u16:0-v3d_render
      1 root      20   0   26016  15312  10304 S   0.0   1.5   0:02.52 systemd
      2 root      20   0       0      0      0 S   0.0   0.0   0:00.00 kthreadd
      3 root      20   0       0      0      0 S   0.0   0.0   0:00.00 pool_workqueue_release
      4 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-rcu_gp
vcgencmd samples (three each):
sample 1 get_throttled: throttled=0x0
sample 1 measure_clock arm: frequency(0)=2400037120
sample 1 measure_temp: temp=64.2'C
sample 2 get_throttled: throttled=0x0
sample 2 measure_clock arm: frequency(0)=2400037120
sample 2 measure_temp: temp=64.2'C
sample 3 get_throttled: throttled=0x0
sample 3 measure_clock arm: frequency(0)=2400020480
sample 3 measure_temp: temp=63.7'C
kernel under-voltage/throttling check: no matching lines found
run 1 idle: {'fps': 14.90487038376438, 'frame_id_advanced': True, 'rss': 328.94, 'temp': 60.4, 'elapsed': 60.004629611968994}
=== RUN 1/3 IDLE diagnostics [disp1-before] ===
top -H, second snapshot (first 25 lines):
top - 14:11:24 up 15 min,  2 users,  load average: 1.72, 1.29, 0.80
Threads: 184 total,   2 running, 182 sleeping,   0 stopped,   0 zombie
%Cpu(s): 25.0 us,  1.5 sy,  0.1 ni, 73.1 id,  0.0 wa,  0.0 hi,  0.3 si,  0.0 st 
MiB Mem :    988.5 total,    184.4 free,    482.8 used,    400.8 buff/cache     
MiB Swap:    988.0 total,    988.0 free,      0.0 used.    505.7 avail Mem 

    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND
   1660 glitchb+  20   0 2540656 336832 101424 R  91.8  33.3   3:37.64 python
   1671 glitchb+  20   0 2540656 336832 101424 S   6.0  33.3   1:28.88 python
   1560 root       0 -20       0      0      0 I   2.4   0.0   0:02.63 kworker/u17:1-brcmf_wq/mmc1:0001:1
   1673 glitchb+  20   0 2540656 336832 101424 S   2.4  33.3   0:06.45 python
   1203 root       0 -20       0      0      0 I   1.6   0.0   0:10.02 kworker/u17:3-uvcvideo
   1686 glitchb+  20   0 2540656 336832 101424 S   1.2  33.3   0:02.59 python
   1747 root       0 -20       0      0      0 I   1.2   0.0   0:01.71 kworker/u17:4-uvcvideo
   1691 glitchb+  20   0 2540656 336832 101424 S   0.6  33.3   0:01.96 SDLAudioP2
      1 root      20   0   26016  15312  10304 S   0.2   1.5   0:02.58 systemd
     55 root      20   0       0      0      0 I   0.2   0.0   0:00.97 kworker/u16:2-v3d_render
    642 avahi     20   0    6080   3616   2976 S   0.2   0.4   0:00.15 avahi-daemon
   1233 glitchb+  20   0   22288   8128   5216 S   0.2   0.8   0:00.11 sshd-session
   1610 root      20   0       0      0      0 I   0.2   0.0   0:00.25 kworker/u16:0-v3d_render
   1690 glitchb+  39  19 2540656 336832 101424 S   0.2  33.3   0:01.00 SDLHotplugALSA
   1784 root      20   0       0      0      0 I   0.2   0.0   0:00.24 kworker/0:1-events
      2 root      20   0       0      0      0 S   0.0   0.0   0:00.00 kthreadd
      3 root      20   0       0      0      0 S   0.0   0.0   0:00.00 pool_workqueue_release
      4 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-rcu_gp
whole-system top, second snapshot (header and first 15 processes):
top - 14:11:29 up 15 min,  2 users,  load average: 1.75, 1.30, 0.80
Tasks: 151 total,   2 running, 149 sleeping,   0 stopped,   0 zombie
%Cpu(s): 25.0 us,  1.8 sy,  0.0 ni, 72.9 id,  0.0 wa,  0.0 hi,  0.3 si,  0.0 st 
MiB Mem :    988.5 total,    185.0 free,    482.2 used,    400.8 buff/cache     
MiB Swap:    988.0 total,    988.0 free,      0.0 used.    506.3 avail Mem 

    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND
   1660 glitchb+  20   0 2540656 336832 101424 R 102.6  33.3   5:25.26 python
   1747 root       0 -20       0      0      0 I   2.2   0.0   0:01.83 kworker/u17:4-uvcvideo
   1203 root       0 -20       0      0      0 I   1.4   0.0   0:10.09 kworker/u17:3-uvcvideo
   1560 root       0 -20       0      0      0 I   1.2   0.0   0:02.69 kworker/u17:1-uvcvideo
     16 root      20   0       0      0      0 I   0.2   0.0   0:01.18 rcu_preempt
    510 root      20   0       0      0      0 S   0.2   0.0   0:00.15 brcmf_wdog/mmc1:0001:1
   1784 root      20   0       0      0      0 I   0.2   0.0   0:00.25 kworker/0:1-events
      1 root      20   0   26016  15312  10304 S   0.0   1.5   0:02.58 systemd
      2 root      20   0       0      0      0 S   0.0   0.0   0:00.00 kthreadd
      3 root      20   0       0      0      0 S   0.0   0.0   0:00.00 pool_workqueue_release
      4 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-rcu_gp
      5 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-sync_wq
      6 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-kvfree_rcu_reclaim
      7 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-slub_flushwq
      8 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-netns
vcgencmd samples (three each):
sample 1 get_throttled: throttled=0x0
sample 1 measure_clock arm: frequency(0)=2400030464
sample 1 measure_temp: temp=62.6'C
sample 2 get_throttled: throttled=0x0
sample 2 measure_clock arm: frequency(0)=2400023808
sample 2 measure_temp: temp=62.6'C
sample 3 get_throttled: throttled=0x0
sample 3 measure_clock arm: frequency(0)=2400033792
sample 3 measure_temp: temp=61.5'C
kernel under-voltage/throttling check: no matching lines found
run 2 max: {'fps': 5.834907559091378, 'frame_id_advanced': True, 'rss': 335.14, 'temp': 66.4, 'elapsed': 60.00818085670471}
=== RUN 2/3 MAX diagnostics [disp1-before] ===
top -H, second snapshot (first 25 lines):
top - 14:15:25 up 19 min,  2 users,  load average: 1.54, 1.29, 0.91
Threads: 184 total,   2 running, 182 sleeping,   0 stopped,   0 zombie
%Cpu(s): 44.5 us,  2.4 sy,  0.1 ni, 52.2 id,  0.0 wa,  0.0 hi,  0.9 si,  0.0 st 
MiB Mem :    988.5 total,    172.5 free,    487.2 used,    409.1 buff/cache     
MiB Swap:    988.0 total,    988.0 free,      0.0 used.    501.3 avail Mem 

    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND
   1927 glitchb+  20   0 2541984 342976 101536 R  99.6  33.9   1:41.24 python
   1938 glitchb+  20   0 2541984 342976 101536 S  72.5  33.9   0:33.92 python
   1940 glitchb+  20   0 2541984 342976 101536 S   3.0  33.9   0:02.84 python
     72 root       0 -20       0      0      0 I   2.6   0.0   0:09.14 kworker/u17:0-uvcvideo
   1747 root       0 -20       0      0      0 I   2.2   0.0   0:03.98 kworker/u17:4-uvcvideo
   1560 root       0 -20       0      0      0 I   1.8   0.0   0:05.25 kworker/u17:1-uvcvideo
   1948 glitchb+  20   0 2541984 342976 101536 S   1.6  33.9   0:01.53 python
   1958 glitchb+  20   0 2541984 342976 101536 S   1.0  33.9   0:00.88 SDLAudioP2
   1957 glitchb+  39  19 2541984 342976 101536 S   0.6  33.9   0:00.44 SDLHotplugALSA
   1203 root       0 -20       0      0      0 I   0.4   0.0   0:13.10 kworker/u17:3-uvcvideo
   1233 glitchb+  20   0   22288   8128   5216 S   0.4   0.8   0:00.14 sshd-session
   1784 root      20   0       0      0      0 I   0.4   0.0   0:00.70 kworker/0:1-events
     15 root      20   0       0      0      0 S   0.2   0.0   0:00.21 ksoftirqd/0
     16 root      20   0       0      0      0 I   0.2   0.0   0:01.55 rcu_preempt
     55 root      20   0       0      0      0 I   0.2   0.0   0:01.17 kworker/u16:2-v3d_render
   1610 root      20   0       0      0      0 I   0.2   0.0   0:00.62 kworker/u16:0-v3d_bin
   1941 glitchb+  20   0 2541984 342976 101536 S   0.2  33.9   0:00.13 python
      1 root      20   0   26016  15312  10304 S   0.0   1.5   0:02.67 systemd
whole-system top, second snapshot (header and first 15 processes):
top - 14:15:30 up 19 min,  2 users,  load average: 1.57, 1.30, 0.92
Tasks: 153 total,   2 running, 151 sleeping,   0 stopped,   0 zombie
%Cpu(s): 44.2 us,  2.2 sy,  0.1 ni, 53.1 id,  0.0 wa,  0.0 hi,  0.4 si,  0.0 st 
MiB Mem :    988.5 total,    168.4 free,    491.3 used,    408.3 buff/cache     
MiB Swap:    988.0 total,    988.0 free,      0.0 used.    497.2 avail Mem 

    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND
   1927 glitchb+  20   0 2540944 342992 101536 R 178.6  33.9   2:31.16 python
   1747 root       0 -20       0      0      0 I   2.4   0.0   0:04.10 kworker/u17:4-brcmf_wq/mmc1:0001:1
     72 root       0 -20       0      0      0 I   2.2   0.0   0:09.26 kworker/u17:0-uvcvideo
   1560 root       0 -20       0      0      0 I   2.2   0.0   0:05.36 kworker/u17:1-uvcvideo
     16 root      20   0       0      0      0 I   0.2   0.0   0:01.56 rcu_preempt
     55 root      20   0       0      0      0 I   0.2   0.0   0:01.18 kworker/u16:2-v3d_render
    510 root      20   0       0      0      0 S   0.2   0.0   0:00.28 brcmf_wdog/mmc1:0001:1
   1610 root      20   0       0      0      0 I   0.2   0.0   0:00.63 kworker/u16:0-v3d_bin
      1 root      20   0   26016  15312  10304 S   0.0   1.5   0:02.67 systemd
      2 root      20   0       0      0      0 S   0.0   0.0   0:00.00 kthreadd
      3 root      20   0       0      0      0 S   0.0   0.0   0:00.00 pool_workqueue_release
      4 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-rcu_gp
      5 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-sync_wq
      6 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-kvfree_rcu_reclaim
      7 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-slub_flushwq
vcgencmd samples (three each):
sample 1 get_throttled: throttled=0x0
sample 1 measure_clock arm: frequency(0)=2400020480
sample 1 measure_temp: temp=64.8'C
sample 2 get_throttled: throttled=0x0
sample 2 measure_clock arm: frequency(0)=2400027136
sample 2 measure_temp: temp=64.8'C
sample 3 get_throttled: throttled=0x0
sample 3 measure_clock arm: frequency(0)=2400037120
sample 3 measure_temp: temp=64.8'C
kernel under-voltage/throttling check: no matching lines found
run 2 idle: {'fps': 14.904130852727008, 'frame_id_advanced': True, 'rss': 336.67, 'temp': 62.6, 'elapsed': 60.002076148986816}
=== RUN 2/3 IDLE diagnostics [disp1-before] ===
top -H, second snapshot (first 25 lines):
top - 14:17:47 up 22 min,  2 users,  load average: 1.87, 1.54, 1.06
Threads: 183 total,   2 running, 181 sleeping,   0 stopped,   0 zombie
%Cpu(s): 22.9 us,  2.3 sy,  0.1 ni, 74.0 id,  0.0 wa,  0.0 hi,  0.7 si,  0.0 st 
MiB Mem :    988.5 total,    165.4 free,    494.4 used,    408.4 buff/cache     
MiB Swap:    988.0 total,    988.0 free,      0.0 used.    494.1 avail Mem 

    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND
   1927 glitchb+  20   0 2540944 344736 101536 R  82.4  34.1   3:58.64 python
   1938 glitchb+  20   0 2540944 344736 101536 S   6.6  34.1   2:00.05 python
   1940 glitchb+  20   0 2540944 344736 101536 S   2.4  34.1   0:07.17 python
   1270 root       0 -20       0      0      0 I   1.8   0.0   0:12.33 kworker/u17:5-brcmf_wq/mmc1:0001:1
   1948 glitchb+  20   0 2540944 344736 101536 S   1.6  34.1   0:03.80 python
     72 root       0 -20       0      0      0 I   1.2   0.0   0:10.74 kworker/u17:0-uvcvideo
   1203 root       0 -20       0      0      0 I   1.0   0.0   0:14.92 kworker/u17:3-uvcvideo
   1747 root       0 -20       0      0      0 I   1.0   0.0   0:05.95 kworker/u17:4-uvcvideo
   1958 glitchb+  20   0 2540944 344736 101536 S   0.6  34.1   0:02.23 SDLAudioP2
   1957 glitchb+  39  19 2540944 344736 101536 S   0.4  34.1   0:01.14 SDLHotplugALSA
   2075 root       0 -20       0      0      0 I   0.4   0.0   0:00.66 kworker/u17:2-uvcvideo
     15 root      20   0       0      0      0 S   0.2   0.0   0:00.27 ksoftirqd/0
     16 root      20   0       0      0      0 I   0.2   0.0   0:01.89 rcu_preempt
     28 root      20   0       0      0      0 S   0.2   0.0   0:00.03 ksoftirqd/2
     55 root      20   0       0      0      0 I   0.2   0.0   0:01.32 kworker/u16:2-v3d_render
   1233 glitchb+  20   0   22288   8128   5216 S   0.2   0.8   0:00.15 sshd-session
   1610 root      20   0       0      0      0 I   0.2   0.0   0:00.92 kworker/u16:0-v3d_render
   1941 glitchb+  20   0 2540944 344736 101536 S   0.2  34.1   0:00.30 python
whole-system top, second snapshot (header and first 15 processes):
top - 14:17:53 up 22 min,  2 users,  load average: 1.80, 1.53, 1.06
Tasks: 152 total,   2 running, 150 sleeping,   0 stopped,   0 zombie
%Cpu(s): 22.8 us,  1.8 sy,  0.1 ni, 74.3 id,  0.0 wa,  0.0 hi,  1.1 si,  0.0 st 
MiB Mem :    988.5 total,    168.1 free,    491.5 used,    408.4 buff/cache     
MiB Swap:    988.0 total,    988.0 free,      0.0 used.    497.0 avail Mem 

    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND
   1927 glitchb+  20   0 2540944 344736 101536 R  93.8  34.1   6:19.68 python
   1270 root       0 -20       0      0      0 I   2.0   0.0   0:12.44 kworker/u17:5-uvcvideo
     72 root       0 -20       0      0      0 I   1.6   0.0   0:10.82 kworker/u17:0-uvcvideo
   1203 root       0 -20       0      0      0 I   0.8   0.0   0:14.96 kworker/u17:3-uvcvideo
   1747 root       0 -20       0      0      0 I   0.6   0.0   0:05.98 kworker/u17:4-brcmf_wq/mmc1:0001:1
     16 root      20   0       0      0      0 I   0.2   0.0   0:01.90 rcu_preempt
     55 root      20   0       0      0      0 I   0.2   0.0   0:01.33 kworker/u16:2-v3d_render
     90 root     -51   0       0      0      0 S   0.2   0.0   0:00.18 irq/161-mmc1
   1610 root      20   0       0      0      0 I   0.2   0.0   0:00.93 kworker/u16:0-kvfree_rcu_reclaim
   2020 root      20   0       0      0      0 I   0.2   0.0   0:00.25 kworker/0:2-events
      1 root      20   0   26016  15312  10304 S   0.0   1.5   0:02.73 systemd
      2 root      20   0       0      0      0 S   0.0   0.0   0:00.00 kthreadd
      3 root      20   0       0      0      0 S   0.0   0.0   0:00.00 pool_workqueue_release
      4 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-rcu_gp
      5 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-sync_wq
vcgencmd samples (three each):
sample 1 get_throttled: throttled=0x0
sample 1 measure_clock arm: frequency(0)=2400027136
sample 1 measure_temp: temp=63.1'C
sample 2 get_throttled: throttled=0x0
sample 2 measure_clock arm: frequency(0)=2400023808
sample 2 measure_temp: temp=64.2'C
sample 3 get_throttled: throttled=0x0
sample 3 measure_clock arm: frequency(0)=2400027136
sample 3 measure_temp: temp=63.1'C
kernel under-voltage/throttling check: no matching lines found
run 3 max: {'fps': 5.7516711868796975, 'frame_id_advanced': True, 'rss': 334.39, 'temp': 67.0, 'elapsed': 60.00777769088745}
=== RUN 3/3 MAX diagnostics [disp1-before] ===
top -H, second snapshot (first 25 lines):
top - 14:22:10 up 26 min,  2 users,  load average: 1.45, 1.35, 1.09
Threads: 184 total,   3 running, 181 sleeping,   0 stopped,   0 zombie
%Cpu(s): 44.0 us,  2.6 sy,  0.1 ni, 52.6 id,  0.0 wa,  0.0 hi,  0.8 si,  0.0 st 
MiB Mem :    988.5 total,    170.6 free,    491.0 used,    406.6 buff/cache     
MiB Swap:    988.0 total,    988.0 free,      0.0 used.    497.5 avail Mem 

    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND
   2217 glitchb+  20   0 2540720 342416 101344 R  99.2  33.8   1:25.61 python
   2228 glitchb+  20   0 2540720 342416 101344 R  73.1  33.8   0:24.93 python
   2229 glitchb+  20   0 2540720 342416 101344 S   3.2  33.8   0:02.49 python
   1747 root       0 -20       0      0      0 I   2.2   0.0   0:09.65 kworker/u17:4-uvcvideo
   2075 root       0 -20       0      0      0 I   2.0   0.0   0:03.19 kworker/u17:2-uvcvideo
   1203 root       0 -20       0      0      0 I   1.4   0.0   0:15.55 kworker/u17:3-uvcvideo
   2243 glitchb+  20   0 2540720 342416 101344 S   1.4  33.8   0:01.31 python
   1270 root       0 -20       0      0      0 I   1.0   0.0   0:15.79 kworker/u17:5-uvcvideo
   2248 glitchb+  20   0 2540720 342416 101344 S   1.0  33.8   0:00.74 SDLAudioP2
   2247 glitchb+  39  19 2540720 342416 101344 S   0.6  33.8   0:00.36 SDLHotplugALSA
   1610 root      20   0       0      0      0 I   0.4   0.0   0:01.03 kworker/u16:0-v3d_render
     16 root      20   0       0      0      0 I   0.2   0.0   0:02.28 rcu_preempt
   1233 glitchb+  20   0   22288   8128   5216 S   0.2   0.8   0:00.18 sshd-session
   2111 root      20   0       0      0      0 I   0.2   0.0   0:00.37 kworker/u16:1-v3d_render
   2224 glitchb+  20   0 2540720 342416 101344 S   0.2  33.8   0:00.05 python
   2236 glitchb+  20   0 2540720 342416 101344 S   0.2  33.8   0:00.02 python
   2244 glitchb+  20   0 2540720 342416 101344 S   0.2  33.8   0:00.02 python
   2255 root      20   0       0      0      0 I   0.2   0.0   0:00.16 kworker/0:1-events
whole-system top, second snapshot (header and first 15 processes):
top - 14:22:15 up 26 min,  2 users,  load average: 1.41, 1.34, 1.09
Tasks: 152 total,   3 running, 149 sleeping,   0 stopped,   0 zombie
%Cpu(s): 44.3 us,  2.1 sy,  0.1 ni, 52.8 id,  0.0 wa,  0.0 hi,  0.6 si,  0.0 st 
MiB Mem :    988.5 total,    170.0 free,    491.5 used,    406.6 buff/cache     
MiB Swap:    988.0 total,    988.0 free,      0.0 used.    497.0 avail Mem 

    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND
   2217 glitchb+  20   0 2540720 342416 101344 R 179.2  33.8   2:05.72 python
   1270 root       0 -20       0      0      0 I   2.8   0.0   0:15.93 kworker/u17:5-uvcvideo
   2075 root       0 -20       0      0      0 I   2.2   0.0   0:03.30 kworker/u17:2-uvcvideo
   1747 root       0 -20       0      0      0 I   1.6   0.0   0:09.75 kworker/u17:4-uvcvideo
     16 root      20   0       0      0      0 I   0.4   0.0   0:02.30 rcu_preempt
      1 root      20   0   26016  15232  10224 S   0.2   1.5   0:02.84 systemd
     15 root      20   0       0      0      0 S   0.2   0.0   0:00.33 ksoftirqd/0
    510 root      20   0       0      0      0 R   0.2   0.0   0:00.53 brcmf_wdog/mmc1:0001:1
    712 root      20   0  343200  19520  14448 S   0.2   1.9   0:00.33 NetworkManager
   1610 root      20   0       0      0      0 I   0.2   0.0   0:01.04 kworker/u16:0-v3d_render
   2111 root      20   0       0      0      0 I   0.2   0.0   0:00.38 kworker/u16:1-v3d_render
   2255 root      20   0       0      0      0 I   0.2   0.0   0:00.17 kworker/0:1-events
      2 root      20   0       0      0      0 S   0.0   0.0   0:00.00 kthreadd
      3 root      20   0       0      0      0 S   0.0   0.0   0:00.00 pool_workqueue_release
      4 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-rcu_gp
vcgencmd samples (three each):
sample 1 get_throttled: throttled=0x0
sample 1 measure_clock arm: frequency(0)=2400020480
sample 1 measure_temp: temp=64.8'C
sample 2 get_throttled: throttled=0x0
sample 2 measure_clock arm: frequency(0)=2400023808
sample 2 measure_temp: temp=64.8'C
sample 3 get_throttled: throttled=0x0
sample 3 measure_clock arm: frequency(0)=2400033792
sample 3 measure_temp: temp=64.8'C
kernel under-voltage/throttling check: no matching lines found
run 3 idle: {'fps': 14.88829309105183, 'frame_id_advanced': True, 'rss': 330.75, 'temp': 63.1, 'elapsed': 60.00153875350952}
=== RUN 3/3 IDLE diagnostics [disp1-before] ===
top -H, second snapshot (first 25 lines):
top - 14:25:57 up 30 min,  2 users,  load average: 1.56, 1.57, 1.24
Threads: 183 total,   2 running, 181 sleeping,   0 stopped,   0 zombie
%Cpu(s): 24.4 us,  1.9 sy,  0.1 ni, 73.2 id,  0.0 wa,  0.0 hi,  0.4 si,  0.0 st 
MiB Mem :    988.5 total,    152.0 free,    491.4 used,    424.8 buff/cache     
MiB Swap:    988.0 total,    988.0 free,      0.0 used.    497.1 avail Mem 

    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND
   2217 glitchb+  20   0 2540720 338688  97296 R  86.5  33.5   5:09.77 python
   2228 glitchb+  20   0 2540720 338688  97296 S   6.2  33.5   2:58.21 python
   2075 root       0 -20       0      0      0 I   2.4   0.0   0:06.99 kworker/u17:2-brcmf_wq/mmc1:0001:1
   1270 root       0 -20       0      0      0 I   2.2   0.0   0:19.37 kworker/u17:5-uvcvideo
   2229 glitchb+  20   0 2540720 338688  97296 S   2.2  33.5   0:10.00 python
   2243 glitchb+  20   0 2540720 338688  97296 S   1.4  33.5   0:04.72 python
   1747 root       0 -20       0      0      0 I   0.8   0.0   0:13.07 kworker/u17:4-uvcvideo
   2248 glitchb+  20   0 2540720 338688  97296 S   0.6  33.5   0:02.90 SDLAudioP2
   1233 glitchb+  20   0   22288   8112   5200 S   0.4   0.8   0:00.21 sshd-session
     16 root      20   0       0      0      0 I   0.2   0.0   0:02.83 rcu_preempt
   1874 root      20   0       0      0      0 I   0.2   0.0   0:01.10 kworker/u16:3-v3d_render
   2111 root      20   0       0      0      0 I   0.2   0.0   0:00.85 kworker/u16:1-v3d_render
   2231 glitchb+  20   0 2540720 338688  97296 S   0.2  33.5   0:00.32 python
   2238 glitchb+  20   0 2540720 338688  97296 S   0.2  33.5   0:00.08 python
   2247 glitchb+  39  19 2540720 338688  97296 S   0.2  33.5   0:01.50 SDLHotplugALSA
   2270 root      20   0       0      0      0 I   0.2   0.0   0:00.02 kworker/3:0-mm_percpu_wq
   2478 root      20   0       0      0      0 I   0.2   0.0   0:00.01 kworker/0:2-mm_percpu_wq
      1 root      20   0   26016  15216  10208 S   0.0   1.5   0:02.97 systemd
whole-system top, second snapshot (header and first 15 processes):
top - 14:26:02 up 30 min,  2 users,  load average: 1.68, 1.59, 1.25
Tasks: 151 total,   1 running, 150 sleeping,   0 stopped,   0 zombie
%Cpu(s): 22.9 us,  1.9 sy,  0.1 ni, 74.6 id,  0.0 wa,  0.0 hi,  0.5 si,  0.0 st 
MiB Mem :    988.5 total,    152.5 free,    490.9 used,    424.8 buff/cache     
MiB Swap:    988.0 total,    988.0 free,      0.0 used.    497.6 avail Mem 

    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND
   2217 glitchb+  20   0 2540720 338688  97296 S  93.0  33.5   8:33.97 python
   1747 root       0 -20       0      0      0 I   2.0   0.0   0:13.17 kworker/u17:4-uvcvideo
   1203 root       0 -20       0      0      0 I   1.8   0.0   0:17.86 kworker/u17:3-uvcvideo
   1270 root       0 -20       0      0      0 I   1.0   0.0   0:19.42 kworker/u17:5-uvcvideo
     72 root       0 -20       0      0      0 I   0.4   0.0   0:12.37 kworker/u17:0-uvcvideo
   1874 root      20   0       0      0      0 I   0.2   0.0   0:01.11 kworker/u16:3-v3d_bin
   2111 root      20   0       0      0      0 I   0.2   0.0   0:00.86 kworker/u16:1-v3d_render
   2478 root      20   0       0      0      0 I   0.2   0.0   0:00.02 kworker/0:2-events_power_efficient
      1 root      20   0   26016  15216  10208 S   0.0   1.5   0:02.97 systemd
      2 root      20   0       0      0      0 S   0.0   0.0   0:00.00 kthreadd
      3 root      20   0       0      0      0 S   0.0   0.0   0:00.00 pool_workqueue_release
      4 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-rcu_gp
      5 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-sync_wq
      6 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-kvfree_rcu_reclaim
      7 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-slub_flushwq
vcgencmd samples (three each):
sample 1 get_throttled: throttled=0x0
sample 1 measure_clock arm: frequency(0)=2400023808
sample 1 measure_temp: temp=61.5'C
sample 2 get_throttled: throttled=0x0
sample 2 measure_clock arm: frequency(0)=2400027136
sample 2 measure_temp: temp=62.6'C
sample 3 get_throttled: throttled=0x0
sample 3 measure_clock arm: frequency(0)=2400030464
sample 3 measure_temp: temp=62.0'C
kernel under-voltage/throttling check: no matching lines found
memory_rss_mb after captures: {3: 330.75, 6: 330.75, 10: 330.75}
max fps: PASS; median=5.83, reference=5.50
max rss: PASS; median=334.39, reference=331.14
max temp: FAIL; temperature above reference + 3 C; median=66.40, reference=62.00
idle fps: PASS; median=14.90, reference=14.90
idle rss: PASS; median=330.75, reference=331.55
idle temp: PASS; median=62.60, reference=59.80
median readings: {'max': {'fps': 5.834907559091378, 'rss': 334.39, 'temp': 66.4}, 'idle': {'fps': 14.904130852727008, 'rss': 330.75, 'temp': 62.6}}
```

### Pi results

- **Timestamp:** 2026-12-10 14:29:59
- **Mode:** pi
- **`tuning.py` hash:** `275a7e187eeade13`

| Check | Result |
|---|---|
| T1 py_compile | PASS |
| T2 import + startup | PASS |
| T4 digest | PASS |
| T11 ledger + warmup | PASS |

### `py_compile (46 files)`
```
compiled 46 file(s)
```
### `/home/glitchbooth/glitchbooth/.venv/bin/python -X importtime -c "..."`
```
GB_SYS_MODULES_ORDER=["config", "config.paths", "telemetry", "ops", "ops.logging_setup", "config.env", "config.settings", "tuning", "state", "core", "core.effects", "core.scale", "core.effects.ascii_matrix", "ops.notice", "ops.fsutil", "core.effects.crt", "core.noise", "core.effects.bitwise_databend", "core.effects.block_shuffle", "core.effects.chroma_bleed", "core.effects.chroma_shift", "core.effects.contour_ripple", "core.effects.data_mosh", "core.effects.fisheye", "core.effects.jpeg_crush", "core.effects.melt", "core.effects.moire_overlay", "core.effects.packet_corruption", "core.effects.pixellation", "core.palettes", "core.effects.posterize", "core.effects.scanline_ridge", "core.effects.signal_drift", "core.effects.slice_glitch", "core.effects.vertical_roll", "core.pipeline", "server"]
disabled effects: []
legacy -X importtime order (diagnostic only): config, config.paths, telemetry, ops, ops.logging_setup, config.env, config.settings, tuning, state, core, core.effects, core.scale, core.effects.ascii_matrix, ops.notice, ops.fsutil, core.effects.crt, core.noise, core.palettes, core.pipeline, server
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

### Pi results

- **Timestamp:** 2026-12-10 14:37:42
- **Mode:** pi
- **`tuning.py` hash:** `275a7e187eeade13`

| Check | Result |
|---|---|
| T6 live | FAIL |

**Thresholds used:**
- D27 (Plan 12.5), median of 3 runs: FPS >= 90% of reference, RSS <= +10 MB, temperature <= +3 C for max and idle

### `tools/baseline.py pi-check --live --runs 3 --diag --label disp1-after`
```
FAIL live: cannot reach http://localhost:5000/state (<urlopen error [Errno 111] Connection refused>)
```

### Pi results

- **Timestamp:** 2026-12-10 14:57:47
- **Mode:** pi
- **`tuning.py` hash:** `275a7e187eeade13`

| Check | Result |
|---|---|
| T6 live | PASS |

**Thresholds used:**
- D27 (Plan 12.5), median of 3 runs: FPS >= 90% of reference, RSS <= +10 MB, temperature <= +3 C for max and idle

### `tools/baseline.py pi-check --live --runs 3 --diag --label disp1-after`
```
Service control: the tool does not start or stop the service.
run 1 max: {'fps': 8.360403263609776, 'frame_id_advanced': True, 'rss': 322.39, 'temp': 63.1, 'elapsed': 60.002137184143066}
=== RUN 1/3 MAX diagnostics [disp1-after] ===
top -H, second snapshot (first 25 lines):
top - 14:39:48 up 44 min,  2 users,  load average: 1.02, 0.71, 0.91
Threads: 185 total,   2 running, 183 sleeping,   0 stopped,   0 zombie
%Cpu(s): 37.3 us,  1.6 sy,  0.1 ni, 60.3 id,  0.0 wa,  0.0 hi,  0.8 si,  0.0 st 
MiB Mem :    988.5 total,    151.9 free,    516.3 used,    434.3 buff/cache     
MiB Swap:    988.0 total,    988.0 free,      0.0 used.    472.2 avail Mem 

    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND
   2873 glitchb+  20   0 2540928 330000  97568 R  88.6  32.6   0:46.77 python
   2861 glitchb+  20   0 2540928 330000  97568 S  52.8  32.6   0:48.48 python
   2874 glitchb+  20   0 2540928 330000  97568 S   3.2  32.6   0:02.33 python
   1203 root       0 -20       0      0      0 I   2.0   0.0   0:20.42 kworker/u17:3-uvcvideo
   2887 glitchb+  20   0 2540928 330000  97568 S   1.6  32.6   0:01.38 python
   1270 root       0 -20       0      0      0 I   1.4   0.0   0:23.42 kworker/u17:5-uvcvideo
   1560 root       0 -20       0      0      0 I   1.4   0.0   0:15.39 kworker/u17:1-uvcvideo
   2718 root       0 -20       0      0      0 I   1.0   0.0   0:02.29 kworker/u17:2-uvcvideo
   2892 glitchb+  20   0 2540928 330000  97568 S   1.0  32.6   0:00.70 SDLAudioP2
   2891 glitchb+  39  19 2540928 330000  97568 S   0.4  32.6   0:00.34 SDLHotplugALSA
      1 root      20   0   26016  15216  10208 S   0.2   1.5   0:03.11 systemd
     16 root      20   0       0      0      0 I   0.2   0.0   0:03.38 rcu_preempt
   1610 root      20   0       0      0      0 I   0.2   0.0   0:01.64 kworker/u16:0-v3d_render
   2255 root      20   0       0      0      0 I   0.2   0.0   0:00.99 kworker/0:1-events_power_efficient
   2868 glitchb+  20   0 2540928 330000  97568 S   0.2  32.6   0:00.04 python
   2875 glitchb+  20   0 2540928 330000  97568 S   0.2  32.6   0:00.09 python
   2882 glitchb+  20   0 2540928 330000  97568 S   0.2  32.6   0:00.02 python
   2893 glitchb+  20   0 2540928 330000  97568 S   0.2  32.6   0:00.04 python
whole-system top, second snapshot (header and first 15 processes):
top - 14:39:53 up 44 min,  2 users,  load average: 1.02, 0.71, 0.91
Tasks: 153 total,   3 running, 150 sleeping,   0 stopped,   0 zombie
%Cpu(s): 37.3 us,  2.4 sy,  0.2 ni, 59.6 id,  0.1 wa,  0.0 hi,  0.5 si,  0.0 st 
MiB Mem :    988.5 total,    148.2 free,    519.4 used,    434.8 buff/cache     
MiB Swap:    988.0 total,    988.0 free,      0.0 used.    469.1 avail Mem 

    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND
   2861 glitchb+  20   0 2540928 330000  97568 R 148.9  32.6   1:48.59 python
   1203 root       0 -20       0      0      0 R   2.0   0.0   0:20.53 kworker/u17:3-uvcvideo
   2718 root       0 -20       0      0      0 I   1.8   0.0   0:02.39 kworker/u17:2-uvcvideo
   1270 root       0 -20       0      0      0 I   1.0   0.0   0:23.47 kworker/u17:5-uvcvideo
   1560 root       0 -20       0      0      0 I   0.6   0.0   0:15.42 kworker/u17:1-uvcvideo
      1 root      20   0   26016  15216  10208 S   0.4   1.5   0:03.12 systemd
     15 root      20   0       0      0      0 S   0.2   0.0   0:00.52 ksoftirqd/0
    645 message+  20   0    8736   4864   3424 S   0.2   0.5   0:00.29 dbus-daemon
   2255 root      20   0       0      0      0 I   0.2   0.0   0:01.00 kworker/0:1-events_power_efficient
   2270 root      20   0       0      0      0 I   0.2   0.0   0:00.05 kworker/3:0-mm_percpu_wq
      2 root      20   0       0      0      0 S   0.0   0.0   0:00.00 kthreadd
      3 root      20   0       0      0      0 S   0.0   0.0   0:00.00 pool_workqueue_release
      4 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-rcu_gp
      5 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-sync_wq
      6 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-kvfree_rcu_reclaim
vcgencmd samples (three each):
sample 1 get_throttled: throttled=0x0
sample 1 measure_clock arm: frequency(0)=2400030464
sample 1 measure_temp: temp=63.7'C
sample 2 get_throttled: throttled=0x0
sample 2 measure_clock arm: frequency(0)=2400020480
sample 2 measure_temp: temp=63.1'C
sample 3 get_throttled: throttled=0x0
sample 3 measure_clock arm: frequency(0)=2400027136
sample 3 measure_temp: temp=62.6'C
kernel under-voltage/throttling check: no matching lines found
run 1 idle: {'fps': 14.954816706977136, 'frame_id_advanced': True, 'rss': 326.61, 'temp': 57.6, 'elapsed': 60.00206661224365}
=== RUN 1/3 IDLE diagnostics [disp1-after] ===
top -H, second snapshot (first 25 lines):
top - 14:42:40 up 46 min,  2 users,  load average: 1.39, 1.09, 1.03
Threads: 185 total,   1 running, 184 sleeping,   0 stopped,   0 zombie
%Cpu(s): 12.6 us,  1.4 sy,  0.0 ni, 85.5 id,  0.0 wa,  0.0 hi,  0.4 si,  0.0 st 
MiB Mem :    988.5 total,    146.1 free,    521.2 used,    435.2 buff/cache     
MiB Swap:    988.0 total,    988.0 free,      0.0 used.    467.3 avail Mem 

    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND
   2861 glitchb+  20   0 2540928 334448  97568 S  40.5  33.0   2:17.95 python
   2873 glitchb+  20   0 2540928 334448  97568 S   5.6  33.0   3:04.55 python
   1203 root       0 -20       0      0      0 I   1.8   0.0   0:22.32 kworker/u17:3-uvcvideo
   2874 glitchb+  20   0 2540928 334448  97568 S   1.8  33.0   0:07.12 python
   2943 root       0 -20       0      0      0 I   1.6   0.0   0:01.32 kworker/u17:4-uvcvideo
   2887 glitchb+  20   0 2540928 334448  97568 S   1.2  33.0   0:03.81 python
   1270 root       0 -20       0      0      0 I   1.0   0.0   0:25.35 kworker/u17:5-uvcvideo
   1233 glitchb+  20   0   22288   8112   5200 S   0.4   0.8   0:00.30 sshd-session
   2255 root      20   0       0      0      0 I   0.4   0.0   0:01.27 kworker/0:1-events
   2892 glitchb+  20   0 2540928 334448  97568 S   0.4  33.0   0:02.08 SDLAudioP2
     16 root      20   0       0      0      0 I   0.2   0.0   0:03.64 rcu_preempt
   1610 root      20   0       0      0      0 I   0.2   0.0   0:01.79 kworker/u16:0-v3d_render
   2867 glitchb+  20   0 2540928 334448  97568 S   0.2  33.0   0:00.02 python
   2875 glitchb+  20   0 2540928 334448  97568 S   0.2  33.0   0:00.27 python
   2878 glitchb+  20   0 2540928 334448  97568 S   0.2  33.0   0:00.07 python
   2891 glitchb+  39  19 2540928 334448  97568 S   0.2  33.0   0:01.09 SDLHotplugALSA
   2893 glitchb+  20   0 2540928 334448  97568 S   0.2  33.0   0:00.11 python
   3048 glitchb+  20   0   10512   5616   3264 R   0.2   0.6   0:00.01 top
whole-system top, second snapshot (header and first 15 processes):
top - 14:42:45 up 47 min,  2 users,  load average: 1.27, 1.07, 1.03
Tasks: 153 total,   2 running, 151 sleeping,   0 stopped,   0 zombie
%Cpu(s): 13.0 us,  1.9 sy,  0.1 ni, 84.6 id,  0.0 wa,  0.0 hi,  0.5 si,  0.0 st 
MiB Mem :    988.5 total,    148.3 free,    519.0 used,    435.2 buff/cache     
MiB Swap:    988.0 total,    988.0 free,      0.0 used.    469.5 avail Mem 

    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND
   2861 glitchb+  20   0 2540928 334448  97568 R  53.1  33.0   5:41.13 python
   2943 root       0 -20       0      0      0 I   2.2   0.0   0:01.43 kworker/u17:4-uvcvideo
   1203 root       0 -20       0      0      0 I   1.2   0.0   0:22.38 kworker/u17:3-uvcvideo
   1270 root       0 -20       0      0      0 I   0.8   0.0   0:25.40 kworker/u17:5-brcmf_wq/mmc1:0001:1
      1 root      20   0   26016  15216  10208 S   0.2   1.5   0:03.19 systemd
    642 avahi     20   0    6080   3600   2960 S   0.2   0.4   0:00.42 avahi-daemon
   1874 root      20   0       0      0      0 I   0.2   0.0   0:01.63 kworker/u16:3-v3d_render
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
sample 1 measure_clock arm: frequency(0)=1900026112
sample 1 measure_temp: temp=59.3'C
sample 2 get_throttled: throttled=0x0
sample 2 measure_clock arm: frequency(0)=1900029440
sample 2 measure_temp: temp=60.4'C
sample 3 get_throttled: throttled=0x0
sample 3 measure_clock arm: frequency(0)=1900022784
sample 3 measure_temp: temp=60.4'C
kernel under-voltage/throttling check: no matching lines found
run 2 max: {'fps': 8.135953370464044, 'frame_id_advanced': True, 'rss': 323.78, 'temp': 63.1, 'elapsed': 60.00294542312622}
=== RUN 2/3 MAX diagnostics [disp1-after] ===
top -H, second snapshot (first 25 lines):
top - 14:45:26 up 49 min,  2 users,  load average: 1.26, 1.07, 1.02
Threads: 184 total,   3 running, 181 sleeping,   0 stopped,   0 zombie
%Cpu(s): 37.2 us,  2.1 sy,  0.0 ni, 60.0 id,  0.0 wa,  0.0 hi,  0.6 si,  0.0 st 
MiB Mem :    988.5 total,    144.8 free,    547.6 used,    441.9 buff/cache     
MiB Swap:    988.0 total,    988.0 free,      0.0 used.    440.9 avail Mem 

    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND
   3124 glitchb+  20   0 2541216 330704  97552 R  88.4  32.7   0:34.59 python
   3113 glitchb+  20   0 2541216 330704  97552 R  54.7  32.7   0:45.93 python
   2718 root       0 -20       0      0      0 I   3.0   0.0   0:05.81 kworker/u17:2-uvcvideo
   3125 glitchb+  20   0 2541216 330704  97552 S   3.0  32.7   0:02.07 python
   1203 root       0 -20       0      0      0 I   1.6   0.0   0:22.93 kworker/u17:3-uvcvideo
     72 root       0 -20       0      0      0 I   1.2   0.0   0:19.23 kworker/u17:0-uvcvideo
   3138 glitchb+  20   0 2541216 330704  97552 S   1.2  32.7   0:01.10 python
   3144 glitchb+  20   0 2541216 330704  97552 S   0.8  32.7   0:00.65 SDLAudioP2
   3143 glitchb+  39  19 2541216 330704  97552 S   0.6  32.7   0:00.34 SDLHotplugALSA
    510 root      20   0       0      0      0 S   0.2   0.0   0:01.08 brcmf_wdog/mmc1:0001:1
   1233 glitchb+  20   0   22288   8112   5200 S   0.2   0.8   0:00.32 sshd-session
   1874 root      20   0       0      0      0 I   0.2   0.0   0:01.79 kworker/u16:3-v3d_render
   2255 root      20   0       0      0      0 I   0.2   0.0   0:01.49 kworker/0:1-events
   3117 glitchb+  20   0 2541216 330704  97552 S   0.2  32.7   0:00.17 python
   3120 glitchb+  20   0 2541216 330704  97552 S   0.2  32.7   0:00.04 python
   3127 glitchb+  20   0 2541216 330704  97552 S   0.2  32.7   0:00.08 python
   3129 glitchb+  20   0 2541216 330704  97552 S   0.2  32.7   0:00.02 python
   3133 glitchb+  20   0 2541216 330704  97552 S   0.2  32.7   0:00.02 python
whole-system top, second snapshot (header and first 15 processes):
top - 14:45:32 up 49 min,  2 users,  load average: 1.48, 1.12, 1.04
Tasks: 152 total,   2 running, 150 sleeping,   0 stopped,   0 zombie
%Cpu(s): 37.5 us,  2.2 sy,  0.1 ni, 59.6 id,  0.0 wa,  0.0 hi,  0.5 si,  0.0 st 
MiB Mem :    988.5 total,    143.9 free,    548.5 used,    441.9 buff/cache     
MiB Swap:    988.0 total,    988.0 free,      0.0 used.    440.0 avail Mem 

    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND
   3113 glitchb+  20   0 2541216 331248  97552 R 149.7  32.7   1:33.40 python
     72 root       0 -20       0      0      0 I   2.2   0.0   0:19.35 kworker/u17:0-brcmf_wq/mmc1:0001:1
   2718 root       0 -20       0      0      0 I   1.8   0.0   0:05.90 kworker/u17:2-uvcvideo
   1203 root       0 -20       0      0      0 I   1.6   0.0   0:23.01 kworker/u17:3-uvcvideo
     16 root      20   0       0      0      0 I   0.2   0.0   0:03.79 rcu_preempt
   1560 root       0 -20       0      0      0 I   0.2   0.0   0:16.27 kworker/u17:1-uvcvideo
   2255 root      20   0       0      0      0 I   0.2   0.0   0:01.50 kworker/0:1-events
   2895 root      20   0       0      0      0 I   0.2   0.0   0:00.29 kworker/u16:2-v3d_render
      1 root      20   0   26016  15216  10208 S   0.0   1.5   0:03.24 systemd
      2 root      20   0       0      0      0 S   0.0   0.0   0:00.00 kthreadd
      3 root      20   0       0      0      0 S   0.0   0.0   0:00.00 pool_workqueue_release
      4 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-rcu_gp
      5 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-sync_wq
      6 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-kvfree_rcu_reclaim
      7 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-slub_flushwq
vcgencmd samples (three each):
sample 1 get_throttled: throttled=0x0
sample 1 measure_clock arm: frequency(0)=2400033792
sample 1 measure_temp: temp=63.7'C
sample 2 get_throttled: throttled=0x0
sample 2 measure_clock arm: frequency(0)=2400027136
sample 2 measure_temp: temp=62.6'C
sample 3 get_throttled: throttled=0x0
sample 3 measure_clock arm: frequency(0)=2400030464
sample 3 measure_temp: temp=62.0'C
kernel under-voltage/throttling check: no matching lines found
run 2 idle: {'fps': 14.954521663256427, 'frame_id_advanced': True, 'rss': 326.81, 'temp': 58.7, 'elapsed': 60.003066062927246}
=== RUN 2/3 IDLE diagnostics [disp1-after] ===
top -H, second snapshot (first 25 lines):
top - 14:48:32 up 52 min,  2 users,  load average: 0.87, 1.07, 1.04
Threads: 184 total,   2 running, 182 sleeping,   0 stopped,   0 zombie
%Cpu(s): 12.3 us,  1.4 sy,  0.0 ni, 85.7 id,  0.0 wa,  0.0 hi,  0.6 si,  0.0 st 
MiB Mem :    988.5 total,    176.1 free,    486.0 used,    406.8 buff/cache     
MiB Swap:    988.0 total,    979.2 free,      8.8 used.    502.5 avail Mem 

    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND
   3113 glitchb+  20   0 2544416 334640  97296 R  40.5  33.1   2:14.95 python
   3124 glitchb+  20   0 2544416 334640  97296 S   6.0  33.1   1:59.84 python
   1270 root       0 -20       0      0      0 I   2.2   0.0   0:27.74 kworker/u17:5-brcmf_wq/mmc1:0001:1
   3125 glitchb+  20   0 2544416 334640  97296 S   1.8  33.1   0:06.31 python
   1560 root       0 -20       0      0      0 I   1.6   0.0   0:18.28 kworker/u17:1-uvcvideo
   3138 glitchb+  20   0 2544416 334640  97296 S   1.2  33.1   0:03.59 python
   2718 root       0 -20       0      0      0 I   0.6   0.0   0:08.06 kworker/u17:2-uvcvideo
   3144 glitchb+  20   0 2544416 334640  97296 S   0.4  33.1   0:01.95 SDLAudioP2
      1 root      20   0   26016  15120  10192 S   0.2   1.5   0:03.30 systemd
     16 root      20   0       0      0      0 I   0.2   0.0   0:04.00 rcu_preempt
     50 root      20   0       0      0      0 S   0.2   0.0   0:00.28 kcompactd3
   1874 root      20   0       0      0      0 I   0.2   0.0   0:01.88 kworker/u16:3-events_unbound
   2255 root      20   0       0      0      0 I   0.2   0.0   0:01.58 kworker/0:1-events
   3128 glitchb+  20   0 2544416 334640  97296 S   0.2  33.1   0:00.10 python
   3137 glitchb+  20   0 2544416 334640  97296 S   0.2  33.1   0:00.07 python
   3143 glitchb+  39  19 2544416 334640  97296 S   0.2  33.1   0:01.03 SDLHotplugALSA
   3299 glitchb+  20   0   10512   5664   3296 R   0.2   0.6   0:00.02 top
      2 root      20   0       0      0      0 S   0.0   0.0   0:00.01 kthreadd
whole-system top, second snapshot (header and first 15 processes):
top - 14:48:38 up 52 min,  2 users,  load average: 0.96, 1.09, 1.05
Tasks: 152 total,   2 running, 150 sleeping,   0 stopped,   0 zombie
%Cpu(s): 13.1 us,  1.4 sy,  0.0 ni, 84.9 id,  0.0 wa,  0.0 hi,  0.6 si,  0.0 st 
MiB Mem :    988.5 total,    175.9 free,    486.2 used,    406.9 buff/cache     
MiB Swap:    988.0 total,    979.2 free,      8.8 used.    502.3 avail Mem 

    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND
   3113 glitchb+  20   0 2544416 334640  97296 R  53.8  33.1   4:32.26 python
   1270 root       0 -20       0      0      0 I   1.8   0.0   0:27.83 kworker/u17:5-uvcvideo
   1560 root       0 -20       0      0      0 I   1.4   0.0   0:18.36 kworker/u17:1-uvcvideo
   2718 root       0 -20       0      0      0 I   0.6   0.0   0:08.09 kworker/u17:2-uvcvideo
     16 root      20   0       0      0      0 I   0.2   0.0   0:04.00 rcu_preempt
   2255 root      20   0       0      0      0 I   0.2   0.0   0:01.59 kworker/0:1-events
   2895 root      20   0       0      0      0 I   0.2   0.0   0:00.47 kworker/u16:2-v3d_render
      1 root      20   0   26016  15120  10192 S   0.0   1.5   0:03.30 systemd
      2 root      20   0       0      0      0 S   0.0   0.0   0:00.00 kthreadd
      3 root      20   0       0      0      0 S   0.0   0.0   0:00.00 pool_workqueue_release
      4 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-rcu_gp
      5 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-sync_wq
      6 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-kvfree_rcu_reclaim
      7 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-slub_flushwq
      8 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-netns
vcgencmd samples (three each):
sample 1 get_throttled: throttled=0x0
sample 1 measure_clock arm: frequency(0)=2400027136
sample 1 measure_temp: temp=59.3'C
sample 2 get_throttled: throttled=0x0
sample 2 measure_clock arm: frequency(0)=2400030464
sample 2 measure_temp: temp=57.6'C
sample 3 get_throttled: throttled=0x0
sample 3 measure_clock arm: frequency(0)=2400030464
sample 3 measure_temp: temp=57.6'C
kernel under-voltage/throttling check: no matching lines found
run 3 max: {'fps': 8.369522121746742, 'frame_id_advanced': True, 'rss': 323.09, 'temp': 63.1, 'elapsed': 60.003050088882446}
=== RUN 3/3 MAX diagnostics [disp1-after] ===
top -H, second snapshot (first 25 lines):
top - 14:54:26 up 58 min,  2 users,  load average: 1.01, 1.00, 1.01
Threads: 181 total,   3 running, 178 sleeping,   0 stopped,   0 zombie
%Cpu(s): 37.1 us,  2.2 sy,  0.1 ni, 59.7 id,  0.0 wa,  0.0 hi,  0.9 si,  0.0 st 
MiB Mem :    988.5 total,    182.1 free,    505.7 used,    413.3 buff/cache     
MiB Swap:    988.0 total,    979.2 free,      8.8 used.    482.8 avail Mem 

    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND
   3529 glitchb+  20   0 2541760 319216  97344 R  88.4  31.5   0:25.00 python
   3517 glitchb+  20   0 2541760 319216  97344 S  53.2  31.5   0:35.19 python
   3530 glitchb+  20   0 2541760 319216  97344 S   3.0  31.5   0:01.56 python
   2718 root       0 -20       0      0      0 I   1.8   0.0   0:11.53 kworker/u17:2-uvcvideo
   3543 glitchb+  20   0 2541760 319216  97344 S   1.6  31.5   0:00.85 python
   1203 root       0 -20       0      0      0 D   1.4   0.0   0:27.17 kworker/u17:3+brcmf_wq/mmc1:0001:1
   1270 root       0 -20       0      0      0 I   1.4   0.0   0:31.53 kworker/u17:5-uvcvideo
   1560 root       0 -20       0      0      0 I   1.2   0.0   0:19.97 kworker/u17:1-uvcvideo
   3548 glitchb+  20   0 2541760 319216  97344 S   1.0  31.5   0:00.49 SDLAudioP2
   1233 glitchb+  20   0   22288   7552   5200 S   0.4   0.7   0:00.35 sshd-session
   3461 root      20   0       0      0      0 D   0.4   0.0   0:00.17 kworker/0:0+events
   3547 glitchb+  39  19 2541760 319216  97344 S   0.4  31.5   0:00.25 SDLHotplugALSA
     16 root      20   0       0      0      0 I   0.2   0.0   0:04.27 rcu_preempt
   2895 root      20   0       0      0      0 I   0.2   0.0   0:00.79 kworker/u16:2-v3d_bin
   3531 glitchb+  20   0 2541760 319216  97344 R   0.2  31.5   0:00.06 python
   3539 glitchb+  20   0 2541760 319216  97344 S   0.2  31.5   0:00.02 python
   3584 glitchb+  20   0   10512   5632   3280 R   0.2   0.6   0:00.02 top
      1 root      20   0   26016  15120  10192 S   0.0   1.5   0:03.40 systemd
whole-system top, second snapshot (header and first 15 processes):
top - 14:54:31 up 58 min,  2 users,  load average: 1.09, 1.02, 1.01
Tasks: 149 total,   2 running, 147 sleeping,   0 stopped,   0 zombie
%Cpu(s): 37.4 us,  2.1 sy,  0.1 ni, 59.7 id,  0.0 wa,  0.0 hi,  0.7 si,  0.0 st 
MiB Mem :    988.5 total,    182.5 free,    505.3 used,    413.3 buff/cache     
MiB Swap:    988.0 total,    979.2 free,      8.8 used.    483.2 avail Mem 

    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND
   3517 glitchb+  20   0 2541760 320352  97344 R 149.7  31.6   1:11.95 python
   1203 root       0 -20       0      0      0 I   2.0   0.0   0:27.28 kworker/u17:3-uvcvideo
   1270 root       0 -20       0      0      0 I   1.8   0.0   0:31.63 kworker/u17:5-uvcvideo
   2718 root       0 -20       0      0      0 I   1.0   0.0   0:11.58 kworker/u17:2-uvcvideo
     72 root       0 -20       0      0      0 I   0.8   0.0   0:25.39 kworker/u17:0-uvcvideo
   1560 root       0 -20       0      0      0 I   0.2   0.0   0:19.98 kworker/u17:1-uvcvideo
   1874 root      20   0       0      0      0 I   0.2   0.0   0:02.03 kworker/u16:3-events_unbound
   3461 root      20   0       0      0      0 I   0.2   0.0   0:00.18 kworker/0:0-events_power_efficient
   3588 glitchb+  20   0   10496   5664   3280 R   0.2   0.6   0:00.01 top
      1 root      20   0   26016  15120  10192 S   0.0   1.5   0:03.41 systemd
      2 root      20   0       0      0      0 S   0.0   0.0   0:00.00 kthreadd
      3 root      20   0       0      0      0 S   0.0   0.0   0:00.00 pool_workqueue_release
      4 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-rcu_gp
      5 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-sync_wq
      6 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-kvfree_rcu_reclaim
vcgencmd samples (three each):
sample 1 get_throttled: throttled=0x0
sample 1 measure_clock arm: frequency(0)=2400023808
sample 1 measure_temp: temp=61.5'C
sample 2 get_throttled: throttled=0x0
sample 2 measure_clock arm: frequency(0)=2400027136
sample 2 measure_temp: temp=63.1'C
sample 3 get_throttled: throttled=0x0
sample 3 measure_clock arm: frequency(0)=2400033792
sample 3 measure_temp: temp=62.0'C
kernel under-voltage/throttling check: no matching lines found
run 3 idle: {'fps': 14.954634656085073, 'frame_id_advanced': True, 'rss': 325.03, 'temp': 58.2, 'elapsed': 60.0032172203064}
=== RUN 3/3 IDLE diagnostics [disp1-after] ===
top -H, second snapshot (first 25 lines):
top - 14:56:48 up  1:01,  2 users,  load average: 0.85, 1.01, 1.02
Threads: 182 total,   2 running, 180 sleeping,   0 stopped,   0 zombie
%Cpu(s): 12.4 us,  1.3 sy,  0.0 ni, 85.8 id,  0.0 wa,  0.0 hi,  0.4 si,  0.0 st 
MiB Mem :    988.5 total,    167.8 free,    519.8 used,    414.4 buff/cache     
MiB Swap:    988.0 total,    979.2 free,      8.8 used.    468.8 avail Mem 

    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND
   3517 glitchb+  20   0 2542800 332800  97344 S  40.7  32.9   1:43.09 python
   3529 glitchb+  20   0 2542800 332800  97344 R   5.8  32.9   1:28.31 python
   3530 glitchb+  20   0 2542800 332800  97344 S   2.0  32.9   0:04.83 python
   3613 root       0 -20       0      0      0 I   1.6   0.0   0:01.28 kworker/u17:4-uvcvideo
   1203 root       0 -20       0      0      0 I   1.2   0.0   0:29.57 kworker/u17:3-uvcvideo
   1560 root       0 -20       0      0      0 I   0.8   0.0   0:20.92 kworker/u17:1-uvcvideo
   3543 glitchb+  20   0 2542800 332800  97344 S   0.8  32.9   0:02.59 python
   3548 glitchb+  20   0 2542800 332800  97344 S   0.6  32.9   0:01.51 SDLAudioP2
   1233 glitchb+  20   0   22288   7552   5200 S   0.4   0.7   0:00.37 sshd-session
   2718 root       0 -20       0      0      0 I   0.4   0.0   0:12.54 kworker/u17:2-uvcvideo
   3547 glitchb+  39  19 2542800 332800  97344 S   0.4  32.9   0:00.78 SDLHotplugALSA
    510 root      20   0       0      0      0 S   0.2   0.0   0:01.42 brcmf_wdog/mmc1:0001:1
   3461 root      20   0       0      0      0 I   0.2   0.0   0:00.30 kworker/0:0-events_power_efficient
   3544 glitchb+  20   0 2542800 332800  97344 S   0.2  32.9   0:00.05 python
      1 root      20   0   26016  15120  10192 S   0.0   1.5   0:03.45 systemd
      2 root      20   0       0      0      0 S   0.0   0.0   0:00.01 kthreadd
      3 root      20   0       0      0      0 S   0.0   0.0   0:00.00 pool_workqueue_release
      4 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-rcu_gp
whole-system top, second snapshot (header and first 15 processes):
top - 14:56:53 up  1:01,  2 users,  load average: 0.87, 1.01, 1.02
Tasks: 151 total,   1 running, 150 sleeping,   0 stopped,   0 zombie
%Cpu(s): 12.9 us,  1.0 sy,  0.0 ni, 85.8 id,  0.0 wa,  0.0 hi,  0.2 si,  0.0 st 
MiB Mem :    988.5 total,    169.5 free,    518.0 used,    413.6 buff/cache     
MiB Swap:    988.0 total,    979.2 free,      8.8 used.    470.6 avail Mem 

    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND
   3517 glitchb+  20   0 2541760 332800  97344 S  52.1  32.9   3:25.29 python
   3613 root       0 -20       0      0      0 I   1.8   0.0   0:01.37 kworker/u17:4-uvcvideo
   2718 root       0 -20       0      0      0 I   1.6   0.0   0:12.62 kworker/u17:2-uvcvideo
   1203 root       0 -20       0      0      0 I   0.8   0.0   0:29.62 kworker/u17:3-uvcvideo
    510 root      20   0       0      0      0 S   0.2   0.0   0:01.43 brcmf_wdog/mmc1:0001:1
   2895 root      20   0       0      0      0 I   0.2   0.0   0:00.95 kworker/u16:2-v3d_render
   3112 root      20   0       0      0      0 I   0.2   0.0   0:00.44 kworker/u16:1-v3d_render
   3461 root      20   0       0      0      0 I   0.2   0.0   0:00.31 kworker/0:0-events
   3674 glitchb+  20   0   10496   5632   3296 R   0.2   0.6   0:00.01 top
      1 root      20   0   26016  15120  10192 S   0.0   1.5   0:03.45 systemd
      2 root      20   0       0      0      0 S   0.0   0.0   0:00.00 kthreadd
      3 root      20   0       0      0      0 S   0.0   0.0   0:00.00 pool_workqueue_release
      4 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-rcu_gp
      5 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-sync_wq
      6 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-kvfree_rcu_reclaim
vcgencmd samples (three each):
sample 1 get_throttled: throttled=0x0
sample 1 measure_clock arm: frequency(0)=2400030464
sample 1 measure_temp: temp=58.2'C
sample 2 get_throttled: throttled=0x0
sample 2 measure_clock arm: frequency(0)=2400033792
sample 2 measure_temp: temp=58.2'C
sample 3 get_throttled: throttled=0x0
sample 3 measure_clock arm: frequency(0)=2400020480
sample 3 measure_temp: temp=57.1'C
kernel under-voltage/throttling check: no matching lines found
memory_rss_mb after captures: {3: 325.03, 6: 325.03, 10: 325.03}
max fps: PASS; median=8.36, reference=5.50
max rss: PASS; median=323.09, reference=331.14
max temp: PASS; median=63.10, reference=62.00
idle fps: PASS; median=14.95, reference=14.90
idle rss: PASS; median=326.61, reference=331.55
idle temp: PASS; median=58.20, reference=59.80
median readings: {'max': {'fps': 8.360403263609776, 'rss': 323.09, 'temp': 63.1}, 'idle': {'fps': 14.954634656085073, 'rss': 326.61, 'temp': 58.2}}
```

### Owner-supplied Pi output (pasted in the chat on 10 Dec 2026; not written by `pi-check`)

#### `[CHECK]` lines of the throwaway patch, old build (service stopped, foreground run)
```
2026-12-10 14:27:40.593 INFO     [MainThread] glitchbooth.display: [CHECK] ticker speed 55.3 px/s over 5.0 s
2026-12-10 14:27:43.763 INFO     [MainThread] glitchbooth.display: [CHECK] canvas saved to /tmp/disp1_canvas_old.png
2026-12-10 14:27:45.598 INFO     [MainThread] glitchbooth.display: [CHECK] ticker speed 53.9 px/s over 5.0 s
2026-12-10 14:27:50.611 INFO     [MainThread] glitchbooth.display: [CHECK] ticker speed 56.0 px/s over 5.0 s
2026-12-10 14:27:55.621 INFO     [MainThread] glitchbooth.display: [CHECK] ticker speed 56.1 px/s over 5.0 s
2026-12-10 14:28:00.635 INFO     [MainThread] glitchbooth.display: [CHECK] ticker speed 53.3 px/s over 5.0 s
2026-12-10 14:28:05.645 INFO     [MainThread] glitchbooth.display: [CHECK] ticker speed 49.2 px/s over 5.0 s
2026-12-10 14:28:10.666 INFO     [MainThread] glitchbooth.display: [CHECK] ticker speed 48.4 px/s over 5.0 s
2026-12-10 14:28:15.672 INFO     [MainThread] glitchbooth.display: [CHECK] ticker speed 47.6 px/s over 5.0 s
2026-12-10 14:28:20.672 INFO     [MainThread] glitchbooth.display: [CHECK] ticker speed 49.5 px/s over 5.0 s
2026-12-10 14:28:25.678 INFO     [MainThread] glitchbooth.display: [CHECK] ticker speed 47.1 px/s over 5.0 s
2026-12-10 14:28:30.690 INFO     [MainThread] glitchbooth.display: [CHECK] ticker speed 44.4 px/s over 5.0 s
```

#### `[CHECK]` lines of the throwaway patch, new build
```
2026-12-10 14:32:06.640 INFO     [MainThread] glitchbooth.display: [CHECK] ticker speed 54.1 px/s over 5.0 s
2026-12-10 14:32:09.775 INFO     [MainThread] glitchbooth.display: [CHECK] canvas saved to /tmp/disp1_canvas_new.png
2026-12-10 14:32:11.645 INFO     [MainThread] glitchbooth.display: [CHECK] ticker speed 53.2 px/s over 5.0 s
2026-12-10 14:32:16.671 INFO     [MainThread] glitchbooth.display: [CHECK] ticker speed 54.0 px/s over 5.0 s
2026-12-10 14:32:21.699 INFO     [MainThread] glitchbooth.display: [CHECK] ticker speed 54.0 px/s over 5.0 s
2026-12-10 14:32:26.727 INFO     [MainThread] glitchbooth.display: [CHECK] ticker speed 54.0 px/s over 5.0 s
2026-12-10 14:32:31.755 INFO     [MainThread] glitchbooth.display: [CHECK] ticker speed 54.0 px/s over 5.0 s
2026-12-10 14:32:36.757 INFO     [MainThread] glitchbooth.display: [CHECK] ticker speed 54.0 px/s over 5.0 s
2026-12-10 14:32:41.787 INFO     [MainThread] glitchbooth.display: [CHECK] ticker speed 54.0 px/s over 5.0 s
2026-12-10 14:32:46.815 INFO     [MainThread] glitchbooth.display: [CHECK] ticker speed 54.0 px/s over 5.0 s
2026-12-10 14:32:51.840 INFO     [MainThread] glitchbooth.display: [CHECK] ticker speed 54.0 px/s over 5.0 s
2026-12-10 14:32:56.865 INFO     [MainThread] glitchbooth.display: [CHECK] ticker speed 54.0 px/s over 5.0 s
2026-12-10 14:33:01.891 INFO     [MainThread] glitchbooth.display: [CHECK] ticker speed 54.0 px/s over 5.0 s
2026-12-10 14:33:06.926 INFO     [MainThread] glitchbooth.display: [CHECK] ticker speed 54.0 px/s over 5.0 s
2026-12-10 14:33:11.956 INFO     [MainThread] glitchbooth.display: [CHECK] ticker speed 54.0 px/s over 5.0 s
2026-12-10 14:33:16.985 INFO     [MainThread] glitchbooth.display: [CHECK] ticker speed 54.0 px/s over 5.0 s
2026-12-10 14:33:21.985 INFO     [MainThread] glitchbooth.display: [CHECK] ticker speed 54.0 px/s over 5.0 s
2026-12-10 14:33:27.008 INFO     [MainThread] glitchbooth.display: [CHECK] ticker speed 54.0 px/s over 5.0 s
2026-12-10 14:33:32.039 INFO     [MainThread] glitchbooth.display: [CHECK] ticker speed 54.0 px/s over 5.0 s
2026-12-10 14:33:37.073 INFO     [MainThread] glitchbooth.display: [CHECK] ticker speed 54.0 px/s over 5.0 s
```

#### `ref --update DISP1 --include-live` (result: `Updated 'pi' references in docs/baseline/reference.json`)
```
- live: {"fps_idle": 14.9, "fps_max": 5.5, "rss_idle_mb": 331.55, "rss_max_mb": 331.14, "temp_idle_c": 59.8, "temp_max_c": 62.0} -> {"fps_idle": 14.954634656085073, "fps_max": 8.360403263609776, "rss_idle_mb": 326.61, "rss_max_mb": 323.09, "temp_idle_c": 58.2, "temp_max_c": 63.1}
Fields left unchanged: digest, disabled_effects, labels, ledger_digest, warmup_digest, tuning_hash, timing
```
(The other diff lines of the tool show identical old and new values and are not repeated.)


---

## D. Appendices

### Appendix A. The exact change (unified diff against `pygame_display.py`, base hash `d0eede399ea8c3f1`)

```diff
--- a/pygame_display.py
+++ b/pygame_display.py
@@ -76,7 +76,7 @@
 #   (server.NETWORK_ONLINE, server.NETWORK_CHECKED).
 # Only values this screen alone needs are set below.
 DISPLAY_W, DISPLAY_H = 768, 1365  # the portrait screen, in pixels
-TARGET_FPS = 60
+TARGET_FPS = 30  # the video changes at most 15 times a second, so 30 ticks are enough

 # Video render frame target properties: the same size the server produces
 VIDEO_RENDER_W = server.FRAME_W
@@ -154,7 +154,8 @@

 # Ticker tape of photos under the video, and the glitch sound loop
 TICKER_MAX_ITEMS = 100  # photos kept in the ticker (also the most picked at start)
-TICKER_SPEED = 0.9  # pixels per frame
+TICKER_SPEED = 54.0  # pixels per second (was 0.9 pixels per tick at 60 ticks a second)
+TICKER_MAX_STEP_SECONDS = 0.1  # after a stall the ticker moves at most this long a step
 AUDIO_DIR = "static/sounds"
 AUDIO_PATTERN = "glitch-*.wav"
 AUDIO_PAUSE_SECONDS = (0.5, 1.2)  # random pause between two sounds
@@ -256,6 +257,24 @@
 except Exception:
     ui_font = pygame.font.Font(None, UI_FONT_SIZE)

+# Rendered text is kept between ticks: the same render call as before, made once per
+# text and colour instead of every tick. When full the cache is emptied, so memory
+# stays bounded.
+_TEXT_CACHE = {}
+_TEXT_CACHE_MAX = 256
+
+
+def ui_text(text, colour):
+    key = (text, colour)
+    surf = _TEXT_CACHE.get(key)
+    if surf is None:
+        if len(_TEXT_CACHE) >= _TEXT_CACHE_MAX:
+            _TEXT_CACHE.clear()
+        surf = ui_font.render(text, True, colour)
+        _TEXT_CACHE[key] = surf
+    return surf
+
+
 flags = pygame.DOUBLEBUF | pygame.HWSURFACE | pygame.FULLSCREEN

 logger.info(
@@ -535,6 +554,7 @@

 ticker_scroll_x = 0.0
 ticker_velocity = TICKER_SPEED
+ticker_last_tick = time.monotonic()

 logger.info(
     "[DISPLAY INIT] System pre-cached. Ribbon tape references: %d",
@@ -583,7 +603,7 @@


 # ==============================================================================
-# PRIMARY 60Hz PRESENTATION MAIN LOOP
+# PRIMARY PRESENTATION MAIN LOOP (TARGET_FPS ticks per second)
 # ==============================================================================
 try:
     server.DISPLAY_HEARTBEAT = (
@@ -591,6 +611,10 @@
     )  # from here on the health monitor watches this loop
     while not server.SHUTDOWN_EVENT.is_set():
         server.DISPLAY_HEARTBEAT = time.monotonic()
+        # Time since the last tick: the ticker moves by time, not by tick count
+        now_tick = time.monotonic()
+        tick_dt = min(now_tick - ticker_last_tick, TICKER_MAX_STEP_SECONDS)
+        ticker_last_tick = now_tick
         # Handle structural Pygame inputs and physical terminal interrupts
         for event in pygame.event.get():
             if event.type == pygame.QUIT:
@@ -701,7 +725,7 @@
                 virtual_canvas.blit(qr_guide_surface, QR_GUIDE_POS)

             # Compute Ticker Tape Ribbon Physics
-            ticker_scroll_x += ticker_velocity
+            ticker_scroll_x += ticker_velocity * tick_dt

             if ticker_surface_array:
                 base_x = -(ticker_scroll_x % TICKER_STRIDE)
@@ -743,7 +767,7 @@
                 )

             # Draw Header Title above the video stream
-            header_surf = ui_font.render(UI_HEADER, True, UI_GREEN)
+            header_surf = ui_text(UI_HEADER, UI_GREEN)
             virtual_canvas.blit(header_surf, (PADDING_LEFT, HEADER_ROW1_Y))

             # ONLINE / OFFLINE mark, opposite corner of the header (nothing until the
@@ -784,7 +808,7 @@
                 if is_changing:
                     color = UI_HIGHLIGHT  # High-contrast highlight color (#d1ffc9)
                     # Create a subtle glow offset to replicate text-shadow
-                    glow_surf = ui_font.render(f"> {label}", True, UI_GLOW_DIM)
+                    glow_surf = ui_text(f"> {label}", UI_GLOW_DIM)
                     virtual_canvas.blit(
                         glow_surf,
                         (
@@ -796,14 +820,14 @@
                     color = UI_GREEN  # Standard matrix terminal green

                 # Render label text
-                lbl_surf = ui_font.render(f"> {label}", True, color)
+                lbl_surf = ui_text(f"> {label}", color)
                 virtual_canvas.blit(lbl_surf, (PADDING_LEFT, row_y))

                 # Render value right-aligned (a warning instead, if the effect is switched off)
                 if _knob_failed[k_id]:
-                    val_surf = ui_font.render(UI_KNOB_ERROR, True, UI_ALERT)
+                    val_surf = ui_text(UI_KNOB_ERROR, UI_ALERT)
                 else:
-                    val_surf = ui_font.render(str(val), True, color)
+                    val_surf = ui_text(str(val), color)
                 val_x = DISPLAY_W - PADDING_LEFT - val_surf.get_width()
                 virtual_canvas.blit(val_surf, (val_x, row_y))

@@ -823,7 +847,7 @@
             panel_y += LINE_PADDING

             for line in UI_INSTRUCTIONS:
-                inst_surf = ui_font.render(line, True, UI_GREEN)
+                inst_surf = ui_text(line, UI_GREEN)
                 virtual_canvas.blit(inst_surf, (PADDING_LEFT, panel_y))
                 panel_y += CLEARANCE_MARGIN

@@ -915,9 +939,9 @@
                     upload_status, UI_LATEST_UPLOAD_PENDING
                 )

-                sys_surf = ui_font.render(sys_id_text, True, UI_GREEN)
-                status_surf = ui_font.render(status_text, True, UI_GREEN)
-                upload_surf = ui_font.render(upload_text, True, UI_GREEN)
+                sys_surf = ui_text(sys_id_text, UI_GREEN)
+                status_surf = ui_text(status_text, UI_GREEN)
+                upload_surf = ui_text(upload_text, UI_GREEN)

                 virtual_canvas.blit(sys_surf, (PADDING_LEFT, HEADER_ROW1_Y))
                 virtual_canvas.blit(
@@ -945,7 +969,7 @@
                 if current_notice:
                     draw_notice(virtual_canvas, current_notice, "top")
                 # Render terminal footer copy below the scannable area
-                footer_surf = ui_font.render(UI_LATEST_FOOTER, True, UI_GREEN)
+                footer_surf = ui_text(UI_LATEST_FOOTER, UI_GREEN)
                 virtual_canvas.blit(
                     footer_surf,
                     (
```

### Appendix B. Throwaway screen-capture patch (`/tmp/disp1_check_patch.py`, never committed)

Tested on both the old and the new file: anchors found exactly once, both patched files compile, a second run is refused. Undo: `git checkout -- pygame_display.py`.

```python
"""THROWAWAY check patch for pygame_display.py (DISP1). Never commit.
Usage:  python3 /tmp/disp1_check_patch.py <label>        (label: old or new)
What it adds: one dump of the portrait canvas (before the rotation) 8 seconds after the
loop starts, to /tmp/disp1_canvas_<label>.png, and a log line every 5 seconds with the
ticker speed in pixels per second.
Undo:   git checkout -- pygame_display.py
"""
import sys

path = "pygame_display.py"
label = sys.argv[1]
src = open(path, encoding="utf-8").read()
if "[CHECK]" in src:
    sys.exit("already patched: run  git checkout -- pygame_display.py  first")


def once(text, anchor, name):
    if text.count(anchor) != 1:
        sys.exit(f"anchor for {name} found {text.count(anchor)} times (need 1): {anchor!r}")


a1 = "    while not server.SHUTDOWN_EVENT.is_set():\n"
once(src, a1, "loop start")
pre = (
    "    # THROWAWAY check (DISP1)\n"
    "    _c_t0 = time.monotonic()\n"
    "    _c_rep = _c_t0\n"
    "    _c_x = ticker_scroll_x\n"
    "    _c_dumped = False\n"
)
src = src.replace(a1, pre + a1)

a2 = "        rotated_canvas = pygame.transform.rotate(virtual_canvas, -90)\n"
once(src, a2, "rotation")
chk = (
    "        _c_now = time.monotonic()\n"
    "        if not _c_dumped and _c_now - _c_t0 > 8.0:\n"
    f"            pygame.image.save(virtual_canvas, '/tmp/disp1_canvas_{label}.png')\n"
    "            _c_dumped = True\n"
    f"            logger.info('[CHECK] canvas saved to /tmp/disp1_canvas_{label}.png')\n"
    "        if _c_now - _c_rep >= 5.0:\n"
    "            logger.info(\n"
    "                '[CHECK] ticker speed %.1f px/s over %.1f s',\n"
    "                (ticker_scroll_x - _c_x) / (_c_now - _c_rep),\n"
    "                _c_now - _c_rep,\n"
    "            )\n"
    "            _c_rep = _c_now\n"
    "            _c_x = ticker_scroll_x\n"
)
src = src.replace(a2, chk + a2)
open(path, "w", encoding="utf-8").write(src)
print(f"patched ({label}): canvas dump after 8 s, ticker speed every 5 s")
```

### Appendix C. Throwaway comparison (`/tmp/disp1_compare.py`, never committed)

Tested with synthetic images: differences inside the video window or the ticker band are ignored, a single different pixel anywhere else is reported with exit code 1. The layout numbers are those of `pygame_display.py` (video window 64,64 to 704,544; ticker band from y = 544 + 32 = 576, height 180).

```python
"""THROWAWAY comparison (DISP1). Never commit.
Usage:  .venv/bin/python /tmp/disp1_compare.py /tmp/disp1_canvas_old.png /tmp/disp1_canvas_new.png
Compares the two portrait canvases everywhere except the video window and the ticker
band, which move by nature. Layout numbers are those of pygame_display.py.
"""
import sys

import numpy as np
from PIL import Image

VIDEO = (64, 64, 704, 544)  # left, top, right, bottom of the video window
TICKER = (0, 576, 768, 756)  # full width band under the video (576 = 544 + 32; height 180)

a = np.asarray(Image.open(sys.argv[1]).convert("RGB")).astype(int)
b = np.asarray(Image.open(sys.argv[2]).convert("RGB")).astype(int)
if a.shape != b.shape:
    sys.exit(f"DIFFERENT SIZE: {a.shape} against {b.shape}")
h, w = a.shape[:2]
keep = np.ones((h, w), dtype=bool)
for left, top, right, bottom in (VIDEO, TICKER):
    keep[top:bottom, left:right] = False
diff = (a != b).any(axis=2) & keep
count = int(diff.sum())
print(f"image {w}x{h}, compared pixels {int(keep.sum())}, different pixels {count}")
if count == 0:
    print("IDENTICAL outside the video window and the ticker band")
else:
    ys, xs = np.nonzero(diff)
    print(f"DIFFERENT: bounding box x {xs.min()}..{xs.max()}, y {ys.min()}..{ys.max()}")
    sys.exit(1)
```

### Appendix D. Throwaway logic tests (the agent runs these in `/tmp`; results already seen in drafting)

1. **Cache helper** with a stand-in font object: the same `(text, colour)` returns the same surface object; a different colour returns a different one; after 1,028 calls including a sweep of 1,024 knob values the cache held 4 entries (the sweep fills and empties it) and never exceeded 256.
2. **Ticker step**: with the speed of 54 px/s and the elapsed-time step, 10 seconds move the ticker **540.00 pixels at 60, 30 and 15 ticks per second**; a 0.5 s stall at 30 ticks per second adds at most 5.4 pixels (total 543.6 in the 10 seconds).

---


---

## E. Acceptance

- The status line in section 0 is the acceptance record: accepted and merged by the owner on 10 Dec 2026. No waivers. The live reference was updated (4.7). Merge commit: not supplied.
- **Open item, owner to add one line here:** the output of the screen comparison, if the two canvases still exist (`/tmp` is cleared on reboot):
```bash
cd ~/glitchbooth
ls -l /tmp/disp1_canvas_old.png /tmp/disp1_canvas_new.png
.venv/bin/python /tmp/disp1_compare.py /tmp/disp1_canvas_old.png /tmp/disp1_canvas_new.png
```
Expected: `IDENTICAL outside the video window and the ticker band`. If the files are gone, write `Screen comparison: output not kept; accepted on the booth checklist and the owner's inspection`.
- **Draft for `docs/BASELINE.md` (record table row):** `| DISP1 accepted | 10 Dec 2026 | <merge commit> | 275a7e187eeade13 | 26e04a98e011eb3979c89bfd | not measured in this stage (effect code unchanged since ENV1) | 8.36 / 14.95 | 323.09 MB / 63.1 C | Display only: 30 ticks per second, ticker by time at 54 px/s, cached text. Same-day BEFORE on dev: 5.83 / 14.90, display thread CPU 99.2 % at max and 86.5 % at idle, effect loop 72.9 %. AFTER: display 53.2 % at max and 40.5 % at idle, effect loop 88.4 %. Live reference re-taken (ref --update DISP1 --include-live); timing reference intentionally unchanged (D69). |` and, in the Pi reference table, the live row: max 8.36 fps, 323.09 MB RSS, 63.1 C; idle 14.95 fps, 326.61 MB RSS, 58.2 C.
- **Plan text made stale:** the display ticks at 30 per second, not 60; the ticker moves by time (`TICKER_SPEED` is now pixels per second); live references changed; the governor ceiling review is now due after DISP2.

