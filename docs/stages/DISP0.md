# DISP0: display tick measurement

> One consolidated record per stage (plan v5, section 13). Merged on 9 Dec 2026 from the MacBook and Pi copies; nothing was removed, sections were renamed (`Pi results (sandbox)` became `Sandbox results (MacBook)`). **Filled in on 11 Dec 2026** (the empty tables of section 2, the status, section 3, and the new part B and report 2.3 to 2.5); everything else is as it came back from the agent.

## 0. Record

| | |
|---|---|
| **Status** | DONE 9 Dec 2026 (measurement only, nothing committed): static inventory on dev `ba5ab14`; Pi measurements taken (PERF-E6 variants with `[DIAG]` and six py-spy recordings). **Two recording labels are inferred and need the owner's confirmation** (section 3) |

- Plan: `docs/stages/ENV1.md` (appendix: the combined session plan, Appendix A has the throwaway patch script `/tmp/e6_patch.py`, never committed); the variants and their live results are in `docs/stages/PERF-E6.md`
- **Result:** one display tick costs **15 to 19 ms** whatever the booth is doing, and **about 70 % of it is the whole-canvas rotation (6.5 to 7.6 ms) plus the whole-screen `flip` (4.5 to 5.4 ms)**; text rendering is only about 3 %. The display holds the Python lock about 30 % of the time at 60 ticks per second and 8 % at 15. See sections 2.3 to 2.5.
- **Decision taken from it:** DISP1 (30 ticks per second, ticker by time, cached text; merged 10 Dec 2026: 8.36 fps at max) and DISP2 (draw only what changed; see `docs/stages/DISP2.md`).
- **Correction to the column "Redundant ticks" (section 2.1):** it counts ticks **without a new camera picture**. The photo gallery moves on every tick, so the screen itself changes on every tick (by about 13 % of its area, the gallery band); the unchanged part is the other 87 %.

---

## A. Stage brief, proposal, report and sandbox record (MacBook)

Status: **Static inventory verified on MacBook (`dev @ ba5ab14`); awaiting Pi PERF-E6 / `[DIAG]` / `py-spy` measurements.**
Proposal source: `docs/stages/ENV1_PERF-E6_DISP0.md` (sections 3, 5, 9, Appendix B).
Committed change: **none** (read-only static audit, throwaway `[DIAG]` patch on the Pi, and `py-spy` recordings).

---

## Stage brief

```
STAGE BRIEF DISP0   Goal: measure what the display does per tick and where its time and Python-lock time go, before any display change.
Committed change:   none (read-only audits, the same throwaway diagnostic as PERF-E6, and py-spy recordings).
Deliverable:        docs/stages/DISP0.md Report with the tables of section 5.
```

---

## 1. Static inventory of `pygame_display.py` main loop (verified on `dev @ ba5ab14`)

Counted across `while not server.SHUTDOWN_EVENT.is_set():` (line 592) through `clock.tick(TARGET_FPS)` (line 965):

| Item | Call sites in loop | Notes |
|---|---|---|
| Text rendering (`.render(`) | 10 | 6 knob rows (label + value), highlighted row(s), instruction lines; none cached |
| Blits (`.blit(`) | 21 | Video, text surfaces, ticker strip loop, countdown corner, final rotated canvas blit |
| Canvas fill (`.fill(`) | 2 | Full-canvas fill at top of tick |
| Drawing calls (`pygame.draw.`) | 6 | Border, divider lines, guide rectangles |
| Transforms (`pygame.transform.`) | 9 | 2 per new video frame (flip/scale); 1 every tick (full-canvas rotation); rest in review screen |
| Display flip (`pygame.display.flip(`) | 1 | Once per tick |

---

## 2. Section 5 tables (to be filled from Pi PERF-E6 + `py-spy` runs)

### 2.1 Variant measurements (`[DIAG]` + `pi-check PERF-E6 --live --runs 2 --diag`)

| Variant | Max fps (median) | Idle fps | Display thread CPU max / idle | Effect loop CPU at max | `[DIAG]` ticks/s | busy mean / max (ms) | new video frames/s | Redundant ticks |
|---|---|---|---|---|---|---|---|---|
| E0 tick 60 | 5.56 | 14.92 | 99.5 % / 87.5 % | 72.6 % | about 52 (max) / about 62 (idle) | about 19 / 23 to 27 (max); about 13.7 / 16 to 19 (idle) | about 5.6 (max) / 15.0 (idle) | about 89 % (max) / about 76 % (idle) |
| E1 tick 30 | 7.95 | 14.95 | 58.3 % / 42.3 % | 86.8 % | 30.2 / 30.2 | about 18.5 / 23 to 27 (max); about 14.5 / 16 to 17 (idle) | about 8.0 (max) / 14.9 (idle) | about 74 % (max) / about 51 % (idle) |
| E2 tick 15 | 9.25 | 14.98 | 28.6 % / 25.5 % | 93.5 % | 15.1 / 15.1 | about 19.3 / 23 to 28 (max); about 17.6 / 18 to 24 (idle) | about 9.2 (max) / 14.9 (idle) | about 39 % (max) / about 1 % (idle) |
| E3 tick 60 + 1 ms | 5.67 | 14.93 | 98.5 % / 86.4 % | 75.0 % | about 50 (max) / about 62 (idle) | about 19.7 / 24 to 27 (max); about 13.8 / 16 to 19 (idle) | about 5.6 (max) / 15.0 (idle) | about 89 % (max) / about 76 % (idle) |

Sources: live fps, CPU shares and medians from `docs/stages/PERF-E6.md` (sections A.2, A.3 and B); `[DIAG]` values from its appendix D.2 (typical values per 5-second window, rounded; the raw lines are not stored). "Redundant ticks" = share of ticks without a new camera picture (see the correction in section 0).

### 2.1b `py-spy` recordings (30 s each, separate from fps runs)

| Recording | State | Notes |
|---|---|---|
| CPU max, tick 60 | max knobs, patched file (tick 60) | `~/disp0_cpu_max_tick60.svg` (35,032 bytes): 3,848 samples, display thread 2,932 (97.5 % of 3,000 possible) |
| CPU idle, tick 60 | idle, **unpatched file** (native 60 Hz; line numbers differ from the patched ones by 8) | `~/disp0_cpu_idle_tick60.svg` (36,670 bytes): 4,307 samples, display thread 2,849 |
| Lock max, best | max knobs, patched file; **tick 15 inferred** (section 3) | `~/disp0_gil_max_best.svg` (114,085 bytes): 657 samples (22 % of the time some thread holds the lock); display 256, effect loop 366 |
| Lock idle, best | idle, patched file; tick 15 inferred | `~/disp0_gil_idle_best.svg` (47,944 bytes): 281 samples (9.4 %); display 232, effect loop 17 |
| (extra) CPU max, tick 60, earlier | max knobs, **unpatched file** | `~/disp0_cpu_max_tick60_old.svg` (57,708 bytes): 8,974 samples (idle threads included), display thread 2,915 |
| (extra) `disp0_gil_max_tick15.svg` | **looks like idle, not max** (effect pipeline only 13 samples; inferred) | (34,940 bytes): 257 samples; display 221, other threads 36 |

For comparison, the lock recordings of 6 Dec at tick 60 (outside this stage): idle 912 samples (30 % of the time, display 850), max 1,285 samples (43 %, display 907, effect loop 334).


### 2.2 How the recordings were identified (added 11 Dec 2026)
The patch adds 8 lines inside the display loop, so a patched file shows the rotation at line 970 and an unpatched one at line 962; the state (max or idle) follows from how many samples the effect pipeline holds. The three labels `tick 15` (the "best" pair) and the state of `disp0_gil_max_tick15.svg` are **inferences** (the lock share of the display is 28 % of the tick-60 value, and tick 15 divided by the 52 ticks per second reached at tick 60 is 29 %).

#### 2.3 Where the display's CPU time goes (tick 60, CPU profiles) [Pi]

Share of the display thread's samples, with milliseconds per tick (milliseconds per second divided by the `[DIAG]` ticks per second: 52 at max, 62 at idle) **[derived]**:

| Operation | Max (patched) | Max (unpatched) | Idle (unpatched) | Per tick at max | Per tick at idle |
|---|---|---|---|---|---|
| **Whole-canvas rotation** | 40.5 % | 44.4 % | 42.5 % | **7.6 ms** | **6.5 ms** |
| **`display.flip`** | 28.9 % | 30.9 % | 29.3 % | **5.4 ms** | **4.5 ms** |
| Video mirror, scale, blit | 8.4 % | 5.2 % | 7.1 % | 1.6 ms | 1.1 ms |
| Other blits | 6.4 % | 3.9 % | 5.1 % | 1.2 ms | 0.8 ms |
| Blit of the rotated canvas to the screen | 5.6 % | 6.1 % | 5.8 % | 1.0 ms | 0.9 ms |
| Canvas fill | 4.1 % | 4.2 % | 3.9 % | 0.8 ms | 0.6 ms |
| Text rendering | 3.2 % | 3.4 % | 3.3 % | 0.6 ms | 0.5 ms |
| Ticker | 1.7 % | 1.3 % | 1.6 % | 0.3 ms | 0.2 ms |
| `clock.tick` (the only sleep) | 0.5 % | 0.5 % | 0.7 % | | |
| **Total** | 100 % | 100 % | 100 % | **18.8 ms** | **15.2 ms** |

- **The totals agree with the `[DIAG]` busy means** (19.0 ms at max, 13.7 to 15 ms at idle), which validates both the profile and the diagnostic.
- **The split is the same at idle and at max.** A tick costs about the same whatever the booth is doing; the load only changes how many ticks fit.
- **Rotation and flip are about 70 percent of every tick (11 to 13 ms of 15 to 19 ms).** Add the blit of the rotated canvas and the fill, and the whole-canvas handling is about 77 percent. Text rendering, which I had worried about most, is only about 3 percent of the CPU time.
- **`flip` is CPU work, not a wait:** the profile counts only samples where the thread is running, and 4.5 to 5.4 ms per tick is about 4 MB of screen data copied every tick (about 1 GB/s, slow, which suggests an uncached screen buffer). Whether a partial update (only the changed area) would be cheaper on this driver is untested and should be measured in DISP2.

#### 2.4 Who holds the Python lock, and how much less at tick 15 [Pi]

| | Tick 60 idle (6 Dec) | Tick 15 idle | Tick 60 max (6 Dec) | Tick 15 max |
|---|---|---|---|---|
| Lock held by anyone | 30 % | **9.4 %** | 43 % | **21.9 %** |
| Display thread, ms of lock per second | 283 | **77 (-73 %)** | 302 | **85 (-72 %)** |
| Effect loop, ms of lock per second | 6 | 6 | 111 | 122 (at 9.25 instead of 5.56 fps) |

- The display's lock use falls in proportion to its ticks. Per tick it is unchanged: **about 5.7 ms of lock per tick** at tick 15 max (85 ms per second divided by 15.1 ticks), the same as at tick 60 (302 divided by 52). So fewer ticks and a cheaper tick both matter.
- **What holds the lock at tick 15** (share of the display's lock samples, idle / max): blit of the rotated canvas 22 / 26 %, video blit 18 / 16 %, text 15 / 7 %, other blits 14 / 11 %, canvas fill 11 / 12 %, rotation 10 / 14 %, ticker 5 / 6 %. `flip` holds the lock for under half a percent: it waits and copies without the lock.
- **Per tick at max (tick 15)** **[derived]**: blit 1.5 ms, video blit 0.9, rotation 0.8, fill 0.7, other blits 0.6, text 0.4, ticker 0.4: about 5.7 ms of lock per tick.
- The effect loop holds the lock about 12 percent of the time at max and does the rest of its work (about 60 percent of the wall time) outside it, as before.

#### 2.5 Reading
- A tick costs about the same at idle and at max (the split of the CPU time is the same), so the load only changes how many ticks fit.
- The rotation and the flip load the CPU and memory but mostly run without the Python lock; the blit of the rotated canvas, the fill, the text, the video blit and the ticker hold the lock (about 5.7 ms of lock per tick at either rate).
- Per-tick estimates and the gallery's role as a floor are in `docs/stages/DISP2.md`.

---

## 3. What was and was not measured

- **Measured (MacBook):** static call-site inventory of `pygame_display.py` lines 592 to 965 (section 1).
- **Measured (Pi, 9 Dec 2026):** the four PERF-E6 variants with `[DIAG]`, and six py-spy recordings (section 2). The decision rule of the plan (the display limits the effects) is met by a wide margin: +43 % at tick 30 and +66 % at tick 15.
- **To be confirmed by the owner:** (1) the "best" pair of lock recordings was taken at tick 15; (2) `disp0_gil_max_tick15.svg` was recorded at idle and not at max.
- **Not measured:** the real surface size under `SDL_VIDEO_KMSDRM_SCALING=1`, the cost of a partial screen update and of a gallery tick (DISP2 phase 0, `docs/stages/DISP2.md`); the explanation that `flip` is CPU work (about 1 GB/s, uncached screen buffer) is a reading of the numbers, not a measurement.
- **Caveats:** per-tick milliseconds divide recorded time by the `[DIAG]` tick rates of the same variant (not taken in the same 30 seconds); the lock recordings at tick 15 are single 30-second recordings.

## B. Pi record (owner-supplied; not written by `pi-check`)

The raw `pi-check` blocks of the variants are in `docs/stages/PERF-E6.md`, section B. The recordings are `.svg` flame graphs kept outside the repository on the Pi (about 35 to 114 KB each); this file holds their names, sizes and the summary tables of section 2, extracted from the files by the author. Files and sizes: `disp0_cpu_max_tick60.svg` 35,032; `disp0_cpu_idle_tick60.svg` 36,670; `disp0_cpu_max_tick60_old.svg` 57,708; `disp0_gil_max_best.svg` 114,085; `disp0_gil_idle_best.svg` 47,944; `disp0_gil_max_tick15.svg` 34,940 bytes.

---

## E. Acceptance

- Status line in section 0 is the acceptance record. This stage changes no project file and no reference, so there is nothing to merge; it closed on 9 Dec 2026 with the decision to do DISP1, merged on 10 Dec 2026.
- **Owner to confirm** the two inferences of section 3 (one line each here is enough): `best pair = tick 15: yes/no`, `disp0_gil_max_tick15.svg recorded at idle: yes/no`.
- No waivers. (New stages: fill in the template of plan 13.7.)
