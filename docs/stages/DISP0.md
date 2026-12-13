# DISP0: display tick measurement (static inventory done; Pi measurements pending)

> One consolidated record per stage (plan v5, section 13). Merged on 9 Dec 2026 from the MacBook and Pi copies; nothing was removed, sections were renamed (`Pi results (sandbox)` became `Sandbox results (MacBook)`).

## 0. Record

| | |
|---|---|
| **Status** | OPEN: static inventory verified on dev `ba5ab14`; PERF-E6 / `[DIAG]` / py-spy results still to be taken on the Pi |

- Plan: `docs/stages/ENV1.md` (appendix: the combined session plan, Appendix A has the throwaway patch script `/tmp/e6_patch.py`, never committed)
- Next: PERF-E6 variants tick 60 / 30 / 15 (and optionally 60 with a 1 ms switch interval), four py-spy recordings, then revert with `git checkout -- pygame_display.py`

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

### Variant measurements (`[DIAG]` + `pi-check PERF-E6 --live --runs 2 --diag`)

| Variant | Max fps (median) | Idle fps | Display thread CPU max / idle | Effect loop CPU at max | `[DIAG]` ticks/s | busy mean / max (ms) | new video frames/s | Redundant ticks |
|---|---|---|---|---|---|---|---|---|
| E0 tick 60 | | | | | | | | |
| E1 tick 30 | | | | | | | | |
| E2 tick 15 | | | | | | | | |
| E3 tick 60 + 1 ms | | | | | | | | |

### `py-spy` recordings (30 s each, separate from fps runs)

| Recording | State | Notes |
|---|---|---|
| CPU max, tick 60 | | `~/disp0_cpu_max_tick60.svg` |
| CPU idle, tick 60 | | `~/disp0_cpu_idle_tick60.svg` |
| Lock max, best | | `~/disp0_gil_max_best.svg` |
| Lock idle, best | | `~/disp0_gil_idle_best.svg` |

---

## 3. What was and was not measured yet

- **Measured (MacBook):** Static call-site inventory of `pygame_display.py` lines 592–965.
- **Not measured (Pi only):** All `[DIAG]` tick timings, PERF-E6 variant FPS/CPU comparisons, and `py-spy` CPU / GIL recordings (the MacBook sandbox has no `kmsdrm` display or Pi hardware). Paste the Pi outputs here and I will fill in the tables and summarize the decision rule (section 3.4).

---

## E. Acceptance

- Status line in section 0 is the acceptance record. Waivers, reference updates and the merge commit are noted there. (New stages: fill in the template of plan 13.7.)
