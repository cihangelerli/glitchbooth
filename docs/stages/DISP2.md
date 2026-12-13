# DISP2: the display draws only what changed (stage file)

This is the **single tracked record of the DISP2 round**. It lives in `docs/stages/DISP2.md` and travels with the code. The original rejected-P1 source `DISP2-P1.md` is retained. All readable results belong in this file; only temporary machine-readable JSON comparison snapshots may exist outside it. The Pi probe script in section 2.9 lives only in `/tmp`.

Status: **P1 NOT ACCEPTED; P1R APPROVED; Pi static/T6 and Mac sandbox checks PASS; follow-up text-retention fix awaits Pi visual confirmation.** The owner reported stale knob pixels and worse-looking text on the dedicated Pi screen. The rejected P1 results have been copied from `DISP2-P1.md` below with their original timestamps; that source file is retained. The owner approved P1R on 13 Dec 2026. Pi BEFORE and AFTER static/T6 results and Mac sandbox results are recorded below. After P1R, the owner reported the screen looked correct; a Mac review found static instruction text was being blitted repeatedly, so the follow-up fix draws it only on a full canvas redraw. The owner requested no further live T6 run. Confirm the follow-up on the Pi screen before acceptance. Q-9 is resolved at 5%.
Phase 0 measured: 13 Dec 2026. Drafted: 11 Dec 2026 by the planning chat acting as the author session.

## Baton: who writes what (AGENTS.md rule 14)

| Section | Owner | State |
|---|---|---|
| 1 Stage brief | author (agent) | written |
| 2 Proposal | author (agent) | phase 0 recorded; old P1 rejected; P1R approved |
| 3 Owner commands | author (agent) | P1R command sequence ready for owner execution |
| 4 Report | author (agent) | phase 0, rejected P1, tool fix, P1R implementation, and text-retention fix recorded |
| 5 Sandbox results (MacBook) | tool (`tools/baseline.py pi-check DISP2 --sandbox`) | phase 0, rejected P1, P1R AFTER, and follow-up static checks |
| 6 Pi results | tool or owner-provided Pi output, appended under timestamped headings | phase 0, rejected P1, P1R BEFORE and AFTER |
| 7 Review | reviewer session (appends only) | empty |
| 8 Acceptance | draft by author, acceptance by the owner | draft at the end |

**Rules for this file:** never edit a section that belongs to the other machine or to the owner. The baton passes by the owner's push and pull. If the file arrives with conflict markers, stop, keep both sides and tell the owner.

---

## 1. Stage brief

```
STAGE BRIEF DISP2   plan v6 workflow   base: accepted dev after DISP1
Round: optimize the dedicated Pi display without stale pixels or a visual change.
  Phase 0: measured on the Pi; partial updates were not faster than a whole flip.
  P1: implemented, measured and explicitly NOT ACCEPTED due to display defects.
  P1R: proposed corrected dirty-region drawing plus a before-recording tool fix.
Goal (one sentence): show that each changing display region is cleared and redrawn correctly, preserve the existing screen appearance, and achieve at least a 5% paired improvement in max-knob FPS without a D27 regression.
Files changed for this approved work: tools/baseline.py (BEFORE recording only), .gitignore (ignore JSON snapshots), local docs/PLAN.md section 12.10 (owner-approved correction), pygame_display.py (P1R, implemented locally), and this stage file. The JSON comparison snapshots are temporary and are not staged.
Files it must not touch: server.py, state.py, tuning.py, core/*, any other tool, baseline references, website/UI wording, unit files or files outside this stage.
Names read from server: the 38 manifest entries must not change (tools/proof.py facade before and after).
Decisions already made: preserve rejected P1 history; use accepted dev for BEFORE; retain whole-screen pygame.display.flip; do not lower gallery rate or use partial display updates.
Open decisions: none. P1R is approved; the implementation and Mac checks pass locally. The owner can publish it for Pi AFTER checks on `stage/DISP2`.
Tests and pass rule: T1, T2, T4 (unchanged), T11, proof.py facade and focused static checks; Pi T6 (3-run paired median) plus the dedicated-screen manual checklist in 2.11.3. No reference updates.
Stop rule: do not change another file, tune a value, or proceed past an unresolved question without owner approval.
Approval phrase for this amended proposal: APPROVED DISP2 P1R.
```

---

## 2. Proposal

### 2.1 Plain-language summary of corrected P1R
1. The first P1 is rejected: changing knob text was painted over old pixels, so values left ghosts and became rectangles. There is no 10-second repaint timer.
2. Phase 0 found that partial screen updates cost the same as a whole-screen flip on this Pi. P1R keeps the existing whole flip and does not use partial display updates.
3. P1R clears and redraws each changed portrait area before painting its current contents. A knob's whole row is redrawn when its value/state changes; the moving ticker band is redrawn each tick.
4. Keep the existing font, coordinates, colors, layout, layering, capture/review paths and browser preview behavior. If clean region redraw changes appearance, stop and amend instead of accepting it.
5. The BEFORE tool fix comes first so the accepted `dev` checks can be compared honestly with P1R on `stage/DISP2`; Pi and sandbox results stay in this one stage file.
6. Pass requires a clean dedicated screen, unchanged digest/references, T1/T2/T4/T11 and the approved P1R performance gate. Screen correctness is mandatory regardless of FPS.
7. Rollback means stop the booth, switch the Pi back to accepted `dev`, and restart it. Rejected P1 history remains intact.

Sections 2.2–2.10 retain the original investigation, phase-0 evidence and rejected P1 history. For implementation decisions, the corrected P1R scope in 2.11 supersedes the earlier partial-update and phase-1/phase-2 proposal.

### 2.2 Evidence from the earlier rounds
Per tick today (DISP0, tick 60 profile, milliseconds): rotating the whole 768x1365 canvas 6.5 to 7.6; the whole-screen `flip` 4.5 to 5.4; the blit of the rotated canvas 0.9 to 1.0; the full fill 0.6 to 0.8; video, blits, text and gallery 2 to 3. At 30 ticks per second the display thread used 41 percent (idle) and 54 percent (max) of a core (DISP1, Pi). Frame rate at max knobs: 5.56 (tick 60), 7.95 (tick 30), 9.25 (tick 15) in PERF-E6; 8.36 after DISP1. Detail: `PERF-E6_results_analysis.md` and `DISP0_profile_analysis.md`.

**Correction.** Earlier notes described 51 to 89 percent of the ticks as "redrawing an unchanged picture". That counted ticks without a new camera picture. The gallery moves on every tick, so the screen changes on every tick by about 13 percent of its area; the other 87 percent is what stays unchanged in most ticks.

### 2.3 The gallery in detail (read from `pygame_display.py`)

| Fact | From the code | Consequence |
|---|---|---|
| What it is | Up to 100 photos (`TICKER_MAX_ITEMS`), each pre-scaled once to 240x180 and converted, kept as a list of surfaces (about 17 MB) | A second copy would add 17 MB and break the live check's +10 MB limit |
| **Random on every start** | `random.sample` over the `.jpg/.jpeg/.png` files of the archive folder, topped up from the captures folder when fewer than 100: "Selected 100 random photos from the archive (out of 752)" | No two runs show the same photos in the same order. **Any pixel comparison that includes the band is meaningless unless the selection is seeded and the position frozen** |
| Where | Only in the live branch (live, pre-capture countdown, countdown), after the video: `x = -(scroll mod 250) + 250 k` while `x < 768`, at `y = 576`; 4 or 5 blits of 240x180 per tick. Rows 576 to 755, full width. Not drawn on the review screen | A fixed rectangle of 768x180 = 138,240 pixels = **13.2 percent of the canvas** |
| Gaps | 240 wide, 250 stride: 10 black columns between photos, black only because the canvas is filled every tick | **A partial redraw must clear the band first** |
| Movement | `ticker_scroll_x` advances every tick (54 px/s, 1.8 px per tick at 30 ticks) | **The whole band changes on every tick** |
| Overlaps | The countdown digit, flash, PRINTING and notice are placed relative to the video window; the header rows are above the video; the knob panel starts below the band | The band overlaps nothing |
| Edge clipping | Photos start at negative x and end beyond x = 768 | The turned screen clips at rows 0 and 767 the same way; must be tested |
| New capture | The new photo is inserted at index 0 (the last one dropped above 100) | The photos shift one slot when the live view returns; the test scenario includes it |
| DISP1 comparison | My DISP1 canvas comparison masked the band (rows 576 to 755) and the video window for this reason | For phases 1 and 2 the band is drawn by new code and is compared too (2.8) |

**What the moving gallery means:** it is a floor. With a whole-screen `flip` (phase 1) the 4.5 to 5.4 ms flip is paid on every tick, so phase 1 alone cannot go below about 6 ms. With partial updates (phase 2) the band costs its share of the flip (about 0.7 ms). If partial updates do not help on this driver, the remaining lever is the number of band updates per second.

### 2.4 Phase 0 scope (measurement, throwaway)
**In scope:** one throwaway script (Appendix, section 2.9) run on the Pi with the booth stopped; results appended to section 6 by the commands of section 3; the report in section 4 after the results arrive.
**Not in scope:** any change to `pygame_display.py` or any other project file; any change to the booth's behaviour.
**What it answers:**
1. What surface does the booth really get under its own settings (`SDL_VIDEO_KMSDRM_SCALING=1`)? My earlier check did not set it.
2. Does turning only a part give the same pixels as the same part of the whole rotation, and does a gallery photo turned once and drawn straight on the screen equal the canvas route, inside and cut at both edges, starting from a dirty surface?
3. What does a gallery tick cost in three variants: drawn in the canvas, band turned, whole flip; photos pre-turned, whole flip; photos pre-turned, partial update?
4. Does a partial update cost much less than a whole `flip`, and does the screen keep its content between updates (visual test)?
5. Is the whole `flip` CPU work or waiting (wall and thread CPU time are printed side by side)?

### 2.5 Rejected P1 design and implementation (historical)
**Not accepted.** The owner approved this first P1, but rejected the result after the Pi screen showed stale knob pixels and worse-looking text. Its retained portrait canvas was conditionally cleared, while changing knob rows were drawn again over old pixels. Do not reuse this design for P1R.

The historical implementation did the following:
1. Add a retained copy of the last fully rendered `virtual_canvas` and reusable region surfaces inside `pygame_display.py`.
2. In `live`, `pre-capture-countdown` and `countdown`, refresh only the regions whose signatures change, then render the retained canvas once and keep the existing whole quarter-turn and `pygame.display.flip` path.
3. Cache the header/network/status text surfaces and knob rows already present in local presentation state; redraw a row only when its value or highlight state changes.
4. Redraw the video region only on a new camera sequence or an overlay signature change.
5. Keep the gallery moving every tick. Keep the existing canvas-route blits and whole turn/flip; do not turn gallery items once or call `pygame.display.update` in phase 1.
6. Repaint the complete canvas and turn/flip once on first tick, mode change and shutdown/restart. The review/latest screen keeps the existing full redraw.
7. No cache may use a second copy of the 100 gallery surfaces. The gallery remains the existing surface list only.
8. The implementation changed only `pygame_display.py`; the Pi screen behavior made the stage fail acceptance.

| Region | Contents | Changes when | Treatment |
|---|---|---|---|
| **Gallery band** (canvas y 576 to 755, full width) | the photo ribbon | **every tick** | Redraw in the retained canvas as today; keep it in the canvas-route whole turn |
| Video window (64,64 to 704,544) | video, border, QR guide, countdown digit, flash, PRINTING, notice | a new camera picture or an overlay change | Cache and refresh only the region changed |
| Header | title, ONLINE/OFFLINE | network state | redraw on change |
| Status marks | PRINTS, UPLOADS | the two switches | redraw on change |
| Knob rows (6) | label, value, glow | per row: value, colour state, glow, effect-off warning | redraw one row on change |
| Instructions | divider and lines | never | retain after first full canvas |

**Phase-0 measurement, not a P1R result.** The probe used the real KMSDRM scaling surface (`1368 x 768`) and a `768 x 1365` portrait canvas. The measured whole operation from fill through quarter-turn, blit and `flip` was 11.14 ms wall / 11.10 ms CPU. The flip alone was 3.96 ms wall / 2.85 ms CPU.

| Gallery tick variant | Wall mean | Thread CPU mean |
|---|---:|---:|
| Draw in canvas, turn band, whole flip | 4.78 ms | 4.45 ms |
| Pre-turned items, whole flip | 4.45 ms | 3.74 ms |
| Pre-turned items, partial update | 4.45 ms | 3.73 ms |
| Ticker only, partial-update style | 4.61 ms | 4.08 ms |
| Ticker plus video, partial-update style | 6.08 ms | 6.09 ms |

Partial update is 100 percent of the pre-turned whole-flip wall cost (4.45 ms / 4.45 ms), with no saving. Phase 2 is therefore withdrawn: the remaining gallery lever is ticker update frequency or tick rate, not partial screen updates.

### 2.6 Historical P1 verification (not acceptance)
| Phase | Check | Pass rule |
|---|---|---|
| 0 | the probe's correctness lines (2.4, point 2) | all `True`; any `False` changes the design before code is written |
| 0 | the visual test | red; red with green; red with green and blue (the screen keeps its content) |
| P1 | Mac T1, T2, T4, T11 and static proofs | PASS; these checks did not detect the display ghosting |
| P1 | Pi T6 live measurements | D27 numeric thresholds passed, but the max-knob median improved only slightly |
| P1 | dedicated Pi screen behavior | **FAIL by owner observation:** knob pixels accumulated into rectangles and text looked worse; P1 is not accepted |
| P1 | screen-identity proof and Pi AFTER T1/T2/T4/T11 | not recorded; do not infer a pass |

Phase 0 tests are recorded above. The rejected P1's exact Pi output is copied from `DISP2-P1.md` at the end of this file; this historical record does not satisfy the P1R gates.

### 2.7 Decision rules for phase 0 (how the numbers are used)
| Result | Decision |
|---|---|
| All correctness lines `True` | Required for phases 1 and 2. Any `False`: that route is dropped and the design changes first |
| Visual test: red, then red with green, then red with green and blue | The screen keeps its content: drawing only changed parts is safe. Otherwise phase 2 is dropped and phase 1 redesigned |
| Partial update of the gallery band costs **40 percent or less** of a whole `flip` | Phase 2 is worth doing (most of the benefit) |
| 40 to 70 percent | Phase 2 optional |
| 70 percent or more | Partial updates do not help; the floor is the flip and the choice is the number of band updates per second (tick rate or a lower band rate) |
| **Measured result: 100 percent wall, 99.7 percent CPU** | **Phase 2 is withdrawn.** The correctness and visual checks remain valid evidence for a retained-canvas phase 1 only |
| Real surface is 768x1365 instead of 1368x768 | The mapping above is re-derived before any code |

### 2.8 Screen-identity gate for phase 1 (rebuilt around the random gallery)
1. **Repeatable gallery.** Both builds select their photos with the same seed: the throwaway check patch inserts `random.seed(<fixed>)` right after `import random`. Do both runs back to back without a capture in between (the archive must not change).
2. **Frozen gallery.** At the dump moment the throwaway patch sets the ticker speed to zero and the scroll to a fixed value for one tick.
3. **Compare the screen, not the canvas.** The patch saves the hardware screen surface (as drawn, before the flip) from both builds; only the video window is masked (a live camera picture). **Pass: 0 different pixels**, including the gallery band.
4. **Sandbox harness (MacBook, throwaway):** run the DISP1 display and the new display under SDL's `dummy` video driver with a stand-in `server` (the 38 manifest entries), a virtual clock, a fixed archive folder of generated images and seeded `random`, and a scripted scenario: idle, knobs moving, new camera pictures, the ticker running long enough to wrap around the 100 photos, countdown, flash, PRINTING, a notice appearing and clearing, network and switch changes, **a capture with the insertion of a photo**, the review screen and back. Compare the hardware surface bytes after **every tick**. Pass: identical on every tick.
5. **Pi booth checklist** and a photo before and after; a 15 minute run with no stale pixels (watch the 10-pixel gaps and the left and right edges of the band).

### 2.9 Appendix: the throwaway probe (`/tmp/disp2_probe.py`, never committed)
Written for the Pi's pygame-ce 2.5.8. It compiles and its control flow ran with a stand-in pygame (typing errors caught); every real pygame call, `True` and timing is untested until the owner runs it. Section 3 extracts it from this file with one command.

```python
# BEGIN-PROBE (everything between BEGIN-PROBE and END-PROBE is the file /tmp/disp2_probe.py)
"""THROWAWAY probe for DISP2-0 (display measurement). Never commit.
Run with the booth service STOPPED:  .venv/bin/python /tmp/disp2_probe.py
It opens the screen the way the booth does, prints what the program really gets, times
the drawing steps, and shows a short visual test. Afterwards start the service again.
"""
import os
import statistics
import time

os.environ["SDL_VIDEODRIVER"] = "kmsdrm"
os.environ["SDL_VIDEO_KMSDRM_SCALING"] = "1"

import pygame  # noqa: E402

W, H = 768, 1365  # the portrait canvas of the booth
VIDEO = pygame.Rect(64, 64, 640, 480)  # video window in the canvas
TICKER = pygame.Rect(0, 576, 768, 180)  # ticker band in the canvas
TEXT = pygame.Rect(64, 800, 400, 50)  # a text row in the canvas


def mapped(r):
    """Canvas rectangle -> position in the canvas rotated by -90 degrees (clockwise)."""
    return pygame.Rect(H - r.y - r.height, r.x, r.height, r.width)


def timeit(label, fn, n=120, warm=10):
    for _ in range(warm):
        fn()
    wall, cpu = [], []
    for _ in range(n):
        c0 = time.thread_time()
        w0 = time.perf_counter()
        fn()
        wall.append((time.perf_counter() - w0) * 1000.0)
        cpu.append((time.thread_time() - c0) * 1000.0)
    wall.sort()
    print(
        f"{label:46s} wall mean {statistics.mean(wall):6.2f} ms  "
        f"p95 {wall[int(0.95 * len(wall)) - 1]:6.2f}  cpu mean {statistics.mean(cpu):6.2f} ms"
    )


def main():
    pygame.display.init()
    flags = pygame.DOUBLEBUF | pygame.HWSURFACE | pygame.FULLSCREEN
    screen = pygame.display.set_mode((W, H), flags)
    print("--- what the program gets")
    print("driver:", pygame.display.get_driver())
    print("requested:", (W, H), "flags", flags)
    print("surface size:", screen.get_size(), " window size:", pygame.display.get_window_size())
    print("desktop sizes:", pygame.display.get_desktop_sizes())
    print("bits per pixel:", screen.get_bitsize(), " masks:", screen.get_masks())
    info = pygame.display.Info()
    print("display info:", info.current_w, "x", info.current_h)

    canvas = pygame.Surface((W, H))
    noise = pygame.image.frombuffer(os.urandom(W * H * 3), (W, H), "RGB").convert()
    canvas.blit(noise, (0, 0))
    full_rot = pygame.transform.rotate(canvas, -90)
    print("rotated canvas size:", full_rot.get_size())

    print("--- correctness: rotating a part gives the same pixels as the same part of the whole")
    for name, r in (("video", VIDEO), ("ticker", TICKER), ("text", TEXT)):
        part = pygame.transform.rotate(canvas.subsurface(r), -90)
        same = pygame.image.tostring(part, "RGB") == pygame.image.tostring(
            full_rot.subsurface(mapped(r)), "RGB"
        )
        print(f"{name:8s} rotated part equals the part of the whole rotation:", same)

    print("--- correctness: gallery items turned once and drawn straight on the screen")
    items = []
    for i in range(6):
        item = pygame.Surface((240, 180))
        item.blit(noise, (0, 0), pygame.Rect(i * 40, i * 30, 240, 180))
        items.append(item)
    pre = [pygame.transform.rotate(it, -90) for it in items]
    band_m = mapped(TICKER)
    for label, base in (("inside", 30), ("cut at the left edge", -120), ("cut at the right edge", 560)):
        canvas.fill((0, 0, 0))
        direct = pygame.Surface(full_rot.get_size())
        direct.fill((90, 90, 90))  # stale pixels from an earlier tick
        direct.fill((0, 0, 0), band_m)  # the band is cleared before the photos are drawn
        for k in range(5):
            x = base + 250 * k
            canvas.blit(items[k], (x, TICKER.y))
            direct.blit(pre[k], (H - TICKER.y - TICKER.height, x))
        via_canvas = pygame.transform.rotate(canvas, -90).subsurface(band_m)
        same = pygame.image.tostring(via_canvas, "RGB") == pygame.image.tostring(
            direct.subsurface(band_m), "RGB"
        )
        print(f"gallery band, items {label:22s}: straight on the screen equals the canvas route:", same)
    canvas.blit(noise, (0, 0))

    print("--- timings (wall and thread CPU, milliseconds)")
    black = (0, 0, 0)

    def whole_tick():
        canvas.fill(black)
        rot = pygame.transform.rotate(canvas, -90)
        screen.blit(rot, (0, 0))
        pygame.display.flip()

    timeit("today: fill + rotate all + blit + flip", whole_tick)
    timeit("canvas fill", lambda: canvas.fill(black))
    timeit("rotate the whole canvas", lambda: pygame.transform.rotate(canvas, -90))
    screen.blit(full_rot, (0, 0))
    timeit("blit the rotated canvas to the screen", lambda: screen.blit(full_rot, (0, 0)))
    timeit("display.flip (whole screen)", pygame.display.flip)
    for name, r in (("video", VIDEO), ("ticker", TICKER), ("text", TEXT)):
        sub = canvas.subsurface(r)
        timeit(f"rotate only the {name} part", lambda sub=sub: pygame.transform.rotate(sub, -90))
        m = mapped(r)
        rot_part = pygame.transform.rotate(sub, -90)

        def part_tick(rot_part=rot_part, m=m):
            screen.blit(rot_part, m.topleft)
            pygame.display.update(m)

        timeit(f"blit + display.update only the {name} part", part_tick)

    ticker_m, video_m = mapped(TICKER), mapped(VIDEO)
    rot_ticker = pygame.transform.rotate(canvas.subsurface(TICKER), -90)
    rot_video = pygame.transform.rotate(canvas.subsurface(VIDEO), -90)

    def tick_ticker_only():
        r = pygame.transform.rotate(canvas.subsurface(TICKER), -90)
        screen.blit(r, ticker_m.topleft)
        pygame.display.update(ticker_m)

    def tick_ticker_and_video():
        r1 = pygame.transform.rotate(canvas.subsurface(TICKER), -90)
        r2 = pygame.transform.rotate(canvas.subsurface(VIDEO), -90)
        screen.blit(r1, ticker_m.topleft)
        screen.blit(r2, video_m.topleft)
        pygame.display.update([ticker_m, video_m])

    state = {"n": 0}

    def band_direct(update):
        state["n"] += 1
        base = -((state["n"] * 1.8) % 250)
        screen.fill((0, 0, 0), band_m)  # the 10 pixel gaps between photos are black
        for k in range(5):
            screen.blit(pre[k], (band_m.x, int(base + 250 * k)))
        if update:
            pygame.display.update(band_m)
        else:
            pygame.display.flip()

    def tick_band_in_canvas_flip():
        state["n"] += 1
        base = -((state["n"] * 1.8) % 250)
        canvas.fill((0, 0, 0), TICKER)  # the 10 pixel gaps between photos are black
        for k in range(5):
            canvas.blit(items[k], (int(base + 250 * k), TICKER.y))
        r = pygame.transform.rotate(canvas.subsurface(TICKER), -90)
        screen.blit(r, band_m.topleft)
        pygame.display.flip()

    timeit("gallery tick: drawn in canvas, band turned, whole flip", tick_band_in_canvas_flip)
    timeit("gallery tick: pre-turned items, whole flip", lambda: band_direct(False))
    timeit("gallery tick: pre-turned items, partial update", lambda: band_direct(True))
    timeit("new-style tick: ticker only", tick_ticker_only)
    timeit("new-style tick: ticker + video (a new camera picture)", tick_ticker_and_video)
    del rot_ticker, rot_video

    print("--- visual test (look at the screen; each step stays about 3 seconds)")
    steps = []
    screen.fill((200, 0, 0))
    pygame.display.flip()
    print("step 1: whole screen RED")
    time.sleep(3)
    green = pygame.Rect(100, 100, 400, 300)
    screen.fill((0, 200, 0), green)
    pygame.display.update(green)
    print("step 2: a GREEN rectangle added with a partial update (red should remain around it)")
    time.sleep(3)
    blue = pygame.Rect(700, 300, 300, 200)
    screen.fill((0, 0, 200), blue)
    pygame.display.flip()
    print("step 3: a BLUE rectangle added with a full flip (red, green and blue should all stay)")
    time.sleep(3)
    screen.fill((0, 0, 0))
    pygame.display.flip()
    pygame.quit()
    print("done. Start the booth again:  sudo systemctl start glitchbooth.service")


if __name__ == "__main__":
    main()
# END-PROBE
```

### 2.10 Risks and open decisions
| ID | Risk | Mitigation |
|---|---|---|
| R-1 | Stale pixels from a missing dirty-state input or a row not cleared before drawing | Clear each changed region before drawing; test knobs from maximum back to zero on the dedicated display |
| R-2 | Old photo pixels remain in the gaps or at the band edges | Band cleared before every redraw; the probe's test starts from a dirty surface; harness covers it |
| R-3 | Photos clip differently at the screen edges than on the canvas | Probe test with photos cut at both edges; harness wrap scenario |
| R-4 | The screen does not keep its content between updates | Visual test; phase 2 dropped and phase 1 redesigned |
| R-5 | Whole-screen partial updates do not save time on this driver | Keep the measured whole-screen `pygame.display.flip`; do not use partial display updates |
| R-6 | A comparison includes the random photos and gives a false result | Seeded selection and frozen position in every gate; the video window is the only masked area |
| R-7 | A second copy of the gallery costs 17 MB | Only the turned form is kept |
| R-8 | Phase 0 leaves the Pi screen blank | Section 3 ends with the service start; the probe prints the same reminder |

| ID | Question | Default |
|---|---|---|
| Q-1 | Approve phase 0 now | **Resolved:** phase 0 was run and recorded |
| Q-2 | Full repaint every 10 seconds as a safety net | **No.** There is no such timer in the current code; correct clearing/redrawing on each state change is required, not a periodic repaint to hide ghosts |
| Q-3 | Countdown, flash and PRINTING overlays belong to the video window region | **Yes** (same branch); the review screen keeps the full redraw |
| Q-4 | Add a new screen-test harness or subcommand | **No for P1R.** Use current checks plus the explicit Pi screen checklist; a harness is a separate proposal |
| Q-5 | Update the gallery at a lower rate than the other regions if partial updates do not help | **Not unless phase 0 says so** (coarser ticker steps) |
| Q-6 | Flame graphs (`.svg`, 30 to 100 KB each) | **Stay outside the repo** (`~/disp2_*.svg` on the Pi); this file gets their file names, sizes and the summary tables, never the raw files |
| Q-7 | BEFORE-run behavior needed for the requested `dev_before` flow | **Resolved:** `pi-check --before` appends its timestamped results directly to this stage file and keeps only the ignored JSON comparison snapshot. |
| Q-8 | Where the approved tool fix must land before the Pi BEFORE run | **Resolved by owner:** tool-only commit on `stage/DISP2`, then owner cherry-picks that single commit to `dev`; rejected P1 history remains intact and the display fix stays on `stage/DISP2`. |
| Q-9 | Minimum paired max-knob FPS gain for P1R acceptance | **Resolved by owner:** require at least 5% median gain over the same-day BEFORE median. D27 also applies and screen correctness is an unconditional gate. |
| Q-10 | Sidecar files used by the requested BEFORE flow | **Resolved:** retain only ignored JSON comparison snapshots; do not create Markdown result sidecars. Preserve `DISP2-P1.md`. |

### 2.11 Revised P1 proposal (P1R; replaces the rejected P1 design)

#### 2.11.1 What failed and what P1R changes
The current display code has no 10-second repaint timer. It fully clears `virtual_canvas` only when `canvas_dirty` is set by a mode or notice change, or on the latest screen. Knob text is drawn again without first clearing its row. The old P1 changed the clear condition, but left the knob rows drawing onto retained pixels; this explains the stale text and filled rectangles. The quarter-turn and `pygame.display.flip()` were unchanged, so there is no evidence that the flip caused the text-quality change.

P1R will:
1. Keep the existing portrait drawing coordinates, font rendering, colors, layout, and region order.
2. Keep a persistent landscape backing surface for the Pi's `1368 x 768` display. For each changed portrait region, clear its full bounds to the original background, redraw all current contents in that region, rotate that region using the phase-0-verified mapping, and replace that region in the backing surface.
3. Treat each knob row as a complete region. Its redraw signature includes the displayed value, highlight/glow state, label, and disabled-effect warning. When it changes, clear the whole row before drawing the current label/value; when a knob returns to zero, no old glyph may remain.
4. Clear and redraw the whole ticker band on every tick because its photos move. Clear video, countdown, flash, PRINTING and notice bounds before replacing/removing those overlays. Redraw dependent overlapping content together in the existing order.
5. Fully rebuild the backing surface on first draw, mode change, and review/latest mode. Keep the whole `pygame.display.flip()`; phase 0 showed no saving from `pygame.display.update()`.
6. Reuse allocated surfaces and avoid a new full-screen surface/array allocation each tick. Do not add a thread, queue hop, log-per-frame, timer-based repaint, or another gallery copy.

No P1R rendering code is written until `APPROVED DISP2 P1R`. If a region cannot be isolated without changing font rasterization, placement, layering, or screen pixels, stop and amend this proposal instead of approximating.

#### 2.11.2 `pi-check --before` recording fix
The earlier BEFORE-recording attempts split human-readable results across files.
The corrected behavior keeps every human-readable result in this stage file:
1. `pi-check DISP2 --before` appends its complete timestamped Markdown output
   directly to `docs/stages/DISP2.md`. It keeps only the ignored JSON snapshot
   needed for comparisons; it creates no `.before_*.md` file.
2. Static and live BEFORE invocations each append their own block, preserving
   all results. A stage-ID mismatch in the JSON snapshot remains an explicit
   error.
3. AFTER appends its result directly to the same stage file. Static startup
   checks compare against the JSON snapshot where supported; T6 still uses
   D27, and its median is paired with the latest BEFORE T6 result by the
   owner. No Markdown is folded or duplicated.
4. The owner-supplied Pi BEFORE output is recorded below with its original
   timestamps. The 17:20 sandbox snapshot matches the Mac-specific references.
5. After Pi T6 AFTER has been recorded, remove the exact ignored JSON
   comparison files; no human-readable result remains outside this file.

#### 2.11.3 Verification and acceptance gates
| Area | Pass rule |
|---|---|
| Before-recording tool fix | T1/T2/T4/T11 pass; BEFORE appends directly to `DISP2.md`; AFTER appends once; no Markdown sidecar is created |
| Code/static checks | T1, T2 with no unexpected `[CONFIG]` warning, T4 digest identical to the existing reference, T11 identical; proof `facade` 38/38, `undefined pygame_display.py`, `imports-exist pygame_display.py`, `layering pygame_display.py`, `cycles`, `loggers`, and `side-effects` PASS |
| Dedicated Pi screen | No stale pixels while all six knobs move 0 → middle → 1023 → 0; labels/values remain legible and return cleanly; no filled rectangles; gallery, live feed, capture/latest, countdown, flash and printing overlay still look correct |
| T6 live numbers | Three-run paired median; max FPS at least 5% above BEFORE, idle FPS at least 90% of reference, RSS no more than +10 MB, temperature reported per D70; no camera frame-ID stall |
| References | No `ref --update`; Pi and sandbox references remain exactly as they are |

Manual screen check (Pi, dedicated display—not browser preview):
1. Start at all knobs 0 and confirm all six labels and values are clean.
2. Move each knob through a middle value to 1023; confirm its row updates without old digits or rectangles.
3. Return every knob to 0; confirm all rows clear to the current zero value.
4. Watch the moving gallery and live feed, then exercise countdown, flash, print overlay, capture/latest, and return to live.
5. Compare text sharpness and placement with the working `dev` screen; record PASS/FAIL and any affected row or state in this file.

#### 2.11.4 Not in scope, rollback, and risks
Not run: effect timing T5, any tuning/reference update, partial display updates, a new screen harness/subcommand, or a Pi measurement by the author. The owner performs all Pi checks. P1R rollback is operational: on the Pi stop the service, switch back to `dev`, pull, and restart. Do not revert or rewrite the rejected P1 commits; do not merge DISP2 until the owner accepts it. The 5% FPS gate is confirmed as an acceptance threshold, not an observed result.

---

## 3. Owner commands (copy-paste, in execution order)

**P1R was approved by the owner on 13 Dec 2026.** The Pi and sandbox BEFORE checks have passed and are recorded in this file. Steps 1–7 below describe completed setup; do not repeat them. Continue at Step 8. The revised tool writes readable BEFORE and AFTER results directly to this file; no Markdown results sidecar is used. Preserve `DISP2-P1.md`; do not run `ref --update`. Only the owner performs Git write operations. Stop on any failed gate.

<details>
<summary>Completed BEFORE setup instructions — historical; do not rerun</summary>

### Step 1: Mac — verify the approved proposal and current branch
```bash
set -e
cd /Users/gelerli/Desktop/glitch-booth-git
git status --short --branch
git diff -- docs/stages/DISP2.md
```
Expected: branch is `stage/DISP2`; confirm the copied Pi result blocks and source attribution match `DISP2-P1.md`. Approval is already recorded; do not make further implementation changes until the BEFORE checks pass.

### Step 2: Mac — publish the approved proposal on the stage branch
```bash
set -e
cd /Users/gelerli/Desktop/glitch-booth-git
git status --short --branch
git diff --cached --exit-code
git add docs/stages/DISP2.md
git diff --cached --name-status
git commit -m "DISP2: propose corrected display P1"
git push origin stage/DISP2
```
Expected: the first staged-file listing is empty; after `git add`, the only staged path is `docs/stages/DISP2.md`; push ends with `stage/DISP2 -> stage/DISP2`. If any listing differs, stop. The approved tool changes in `.gitignore` and `tools/baseline.py` are already prepared in the working tree; proceed to their checks and separate tool-only commit.

### Step 3: Mac — commit the approved BEFORE-tool correction
Run only after the author reports that `tools/baseline.py` and `.gitignore` are ready and their Mac syntax check passes.
```bash
set -e
cd /Users/gelerli/Desktop/glitch-booth-git
/Users/gelerli/Desktop/glitch-booth-git/venv/bin/python -c 'from pathlib import Path; p = Path("tools/baseline.py"); compile(p.read_text(encoding="utf-8"), str(p), "exec"); print("syntax PASS")'
git diff --check -- .gitignore tools/baseline.py
git diff -- .gitignore tools/baseline.py
```
Expected: `syntax PASS` prints; `git diff --check` prints no errors; the diff contains only the approved BEFORE recording/folding fix and precise ignore patterns. Then commit:
Before committing, use a throwaway stage ID to verify the BEFORE/AFTER tool behavior without losing the existing DISP2 sandbox snapshot:
```bash
set -e
cd /Users/gelerli/Desktop/glitch-booth-git
test ! -e docs/stages/tmp-test.md
test ! -e docs/stages/.pi_result_sandbox_tmp-test.json
test ! -e /tmp/disp2-before-sandbox-before-tooltest.json
test ! -e /tmp/disp2-before-sandbox-md-before-tooltest.md
test ! -e /tmp/disp2-tooltest-pycache
cp -p docs/stages/.before_sandbox.json /tmp/disp2-before-sandbox-before-tooltest.json
if test -e docs/stages/.before_sandbox.md; then
  cp -p docs/stages/.before_sandbox.md /tmp/disp2-before-sandbox-md-before-tooltest.md
fi
cleanup() {
  if test -f /tmp/disp2-before-sandbox-before-tooltest.json; then
    cp -p /tmp/disp2-before-sandbox-before-tooltest.json docs/stages/.before_sandbox.json
    rm -f /tmp/disp2-before-sandbox-before-tooltest.json
  fi
  if test -f /tmp/disp2-before-sandbox-md-before-tooltest.md; then
    cp -p /tmp/disp2-before-sandbox-md-before-tooltest.md docs/stages/.before_sandbox.md
    rm -f /tmp/disp2-before-sandbox-md-before-tooltest.md
  else
    rm -f docs/stages/.before_sandbox.md
  fi
  rm -f docs/stages/tmp-test.md
  rm -f docs/stages/.pi_result_sandbox_tmp-test.json
  rm -rf /tmp/disp2-tooltest-pycache
}
trap cleanup EXIT
rm -f docs/stages/.before_sandbox.json docs/stages/.before_sandbox.md
PYTHONPYCACHEPREFIX=/tmp/disp2-tooltest-pycache /Users/gelerli/Desktop/glitch-booth-git/venv/bin/python tools/baseline.py pi-check tmp-test --before --sandbox
git diff --exit-code -- docs/stages/DISP2.md
PYTHONPYCACHEPREFIX=/tmp/disp2-tooltest-pycache /Users/gelerli/Desktop/glitch-booth-git/venv/bin/python tools/baseline.py pi-check tmp-test --sandbox
/Users/gelerli/Desktop/glitch-booth-git/venv/bin/python - <<'PY'
from pathlib import Path

stage = Path("docs/stages/tmp-test.md").read_text(encoding="utf-8")
before = "## Pi results (sandbox) — BEFORE"
after = "## Pi results (sandbox)\n"
assert stage.count(before) == 1
assert stage.find(before) < stage.find(after)
print("PASS: one BEFORE block appears before the AFTER block")
PY
cleanup
trap - EXIT
git diff --exit-code -- docs/stages/DISP2.md
```
Expected: BEFORE leaves the canonical stage file unchanged; AFTER creates exactly one BEFORE block before its AFTER block; temporary `tmp-test` artifacts are removed and the prior DISP2 sandbox snapshot is restored. If any test fails, stop and do not commit.

Then commit:
```bash
set -e
git diff --cached --exit-code
git rm --cached --force -- docs/stages/.before_pi.json docs/stages/.before_sandbox.json
git add .gitignore tools/baseline.py
git diff --cached --name-status
git commit -m "DISP2: fix baseline BEFORE recording"
git push origin stage/DISP2
```
Expected staged names: `.gitignore`, `tools/baseline.py`, and deletion from Git tracking of only the two named `.before_*.json` files. Their local contents remain in the working tree at this point. If any other path is staged, stop and unstage only that unintended path before committing; never stage `DISP2-P1.md` or result/secret files.

### Step 4: Mac — cherry-pick the tool-only commit to `dev`
Back up the two local sidecars first because `dev` still tracks them before the cherry-pick. These exact copies preserve their current contents outside the repository.
```bash
set -e
cd /Users/gelerli/Desktop/glitch-booth-git
cp -p docs/stages/.before_pi.json /tmp/disp2-before-pi-mac.json
cp -p docs/stages/.before_sandbox.json /tmp/disp2-before-sandbox-mac.json
rm docs/stages/.before_pi.json docs/stages/.before_sandbox.json
git --no-pager show --stat --oneline stage/DISP2
git switch dev
git pull --ff-only
git cherry-pick stage/DISP2
git push origin dev
```
Expected: cherry-pick succeeds as one tool-only commit; push ends with `dev -> dev`. `git status --short --branch` should show a clean `dev` branch. The preserved local copies are `/tmp/disp2-before-pi-mac.json` and `/tmp/disp2-before-sandbox-mac.json`. If the cherry-pick conflicts, stop; do not resolve by guessing.

### Step 5: Pi — return to accepted `dev` and run static BEFORE
This is the non-destructive rollback to the working display: it preserves the rejected P1 commits and changes no history. The Pi must be stopped for the static `pi-check`. Back up the old tracked sidecars before the cherry-picked commit removes them.
```bash
set -e
cd ~/glitchbooth
git status --short --branch
cp -p docs/stages/.before_pi.json /tmp/disp2-before-pi-pi.json
cp -p docs/stages/.before_sandbox.json /tmp/disp2-before-sandbox-pi.json
git restore -- docs/stages/.before_pi.json docs/stages/.before_sandbox.json
sudo -A systemctl stop glitchbooth.service
sudo -A systemctl show -p ActiveState --value glitchbooth.service
git switch dev
git pull --ff-only
git status --short --branch
test ! -e /tmp/disp2-pi-before-pycache
cleanup() {
  rm -rf /tmp/disp2-pi-before-pycache
}
trap cleanup EXIT
PYTHONPYCACHEPREFIX=/tmp/disp2-pi-before-pycache .venv/bin/python tools/baseline.py pi-check DISP2 --before
cleanup
trap - EXIT
```
Expected: before the restore, `git status` shows no changes except the two named sidecars; otherwise stop. Service status is `inactive`; Pi is on clean `dev`; the command finishes with `PASS` for T1/T2/T4/T11 and does not append a Pi result block to `docs/stages/DISP2.md`. Before sidecars are ignored. If any check fails, keep the Pi on `dev`, save the complete output, and stop before stage/AFTER. The old copies remain at `/tmp/disp2-before-pi-pi.json` and `/tmp/disp2-before-sandbox-pi.json`.

### Step 6: Pi — restart accepted `dev`, record its screen, and capture T6 BEFORE
```bash
set -e
cd ~/glitchbooth
sudo -A systemctl start glitchbooth.service
sudo -A systemctl --no-pager --full status glitchbooth.service
```
Expected: `active (running)` and the dedicated screen is back on the accepted `dev` version. Record the baseline appearance for later comparison. With the booth running, capture three T6 readings:
```bash
set -e
.venv/bin/python tools/baseline.py pi-check DISP2 --before --live --runs 3
git status --short --branch
```
Expected: T6 result is recorded in ignored BEFORE sidecars, the tracked stage file is unchanged, and the working tree is clean. If live checks fail, keep the Pi on `dev` and stop before implementing P1R.

### Step 7: Mac — capture the paired sandbox BEFORE on `dev`
```bash
set -e
cd /Users/gelerli/Desktop/glitch-booth-git
test ! -e /tmp/disp2-sandbox-before-pycache
cleanup() {
  rm -rf /tmp/disp2-sandbox-before-pycache
}
trap cleanup EXIT
git switch dev
git pull --ff-only
PYTHONPYCACHEPREFIX=/tmp/disp2-sandbox-before-pycache /Users/gelerli/Desktop/glitch-booth-git/venv/bin/python tools/baseline.py pi-check DISP2 --before --sandbox
git status --short --branch
git diff --exit-code -- docs/stages/DISP2.md
cleanup
trap - EXIT
```
Expected: sandbox checks pass; BEFORE data is kept in ignored sidecars and `docs/stages/DISP2.md` is unchanged. If a BEFORE run edits the stage file or leaves visible tracked changes, stop and report the output rather than switching branches.

</details>

### Owner action before Step 8: publish the consolidated record and recorder fix
The Pi BEFORE measurements are already captured; do not rerun them. On the Mac,
review and publish the three pending files on `stage/DISP2`:
```bash
set -e
cd /Users/gelerli/Desktop/glitch-booth-git
git status --short --branch
git diff --check -- .gitignore tools/baseline.py
git diff -- .gitignore tools/baseline.py docs/stages/DISP2.md
git diff --cached --exit-code
git add .gitignore tools/baseline.py docs/stages/DISP2.md
git diff --cached --name-status
git commit -m "DISP2: keep BEFORE results in stage record"
git push origin stage/DISP2
```
Expected: only `.gitignore`, `tools/baseline.py`, and `docs/stages/DISP2.md`
are committed. `docs/PLAN.md` stays local and is not staged. Do not stage
ignored JSON snapshots or create/commit Markdown sidecars. Stop if the diff
contains another path or the stage record is missing any of the three Pi
BEFORE blocks.

### Current Step 8: Mac — implement P1R and verify it locally
The BEFORE checks are already complete and recorded above. Do not rerun
BEFORE, redo the accepted `dev` checks, or create a `.before_pi.md` file.
Proceed only after the owner has published this consolidated record and the
one-file BEFORE recorder fix on `stage/DISP2`.

On the Mac, confirm the expected branch and clean worktree before editing:
```bash
set -e
cd /Users/gelerli/Desktop/glitch-booth-git
git status --short --branch
```
Expected: `stage/DISP2`, with no unreviewed changes. If Pi's local
`docs/stages/DISP2.md` BEFORE output is still uncommitted, do not switch its
branch or discard it; first verify every Pi block above is present in the
published canonical file.

Implement only the approved P1R changes in `pygame_display.py`: clear and
redraw each changed region's full bounds, including each knob row; repaint the
moving ticker band; preserve the existing text/font, positions, colors,
layering, rotation and whole-screen flip. Do not add a repaint timer, alter
the browser preview, or touch unrelated files.

Run the focused checks and Mac sandbox AFTER:
```bash
set -e
cd /Users/gelerli/Desktop/glitch-booth-git
test ! -e /tmp/disp2-p1r-sandbox-pycache
cleanup() {
  rm -rf /tmp/disp2-p1r-sandbox-pycache
}
trap cleanup EXIT
export PYTHONPYCACHEPREFIX=/tmp/disp2-p1r-sandbox-pycache
/Users/gelerli/Desktop/glitch-booth-git/venv/bin/python -m py_compile pygame_display.py tools/baseline.py
/Users/gelerli/Desktop/glitch-booth-git/venv/bin/python tools/proof.py facade
/Users/gelerli/Desktop/glitch-booth-git/venv/bin/python tools/proof.py undefined pygame_display.py
/Users/gelerli/Desktop/glitch-booth-git/venv/bin/python tools/proof.py imports-exist pygame_display.py
/Users/gelerli/Desktop/glitch-booth-git/venv/bin/python tools/proof.py layering pygame_display.py
/Users/gelerli/Desktop/glitch-booth-git/venv/bin/python tools/proof.py cycles
/Users/gelerli/Desktop/glitch-booth-git/venv/bin/python tools/proof.py loggers
/Users/gelerli/Desktop/glitch-booth-git/venv/bin/python tools/proof.py side-effects
/Users/gelerli/Desktop/glitch-booth-git/venv/bin/python tools/baseline.py pi-check DISP2 --sandbox
git diff --check -- pygame_display.py
test ! -e docs/stages/.before_sandbox.md
cleanup
trap - EXIT
```
Expected: proofs and sandbox T1/T2/T4/T11 all PASS; sandbox digest is
`d84ed20a07e6e5b9f6b05560`; no Markdown sidecar is created; output is appended
to this file. Any failure or digest mismatch stops the flow—do not update a
reference.

### Current Step 9: Owner — publish the display change
Review the diff, then publish only the implementation and this stage record:
```bash
set -e
cd /Users/gelerli/Desktop/glitch-booth-git
git status --short --branch
git diff --stat
git diff -- pygame_display.py docs/stages/DISP2.md
git diff --cached --exit-code
git add pygame_display.py docs/stages/DISP2.md
git diff --cached --name-status
git commit -m "DISP2: redraw changed display regions"
git push origin stage/DISP2
```
Expected: only `pygame_display.py` and `docs/stages/DISP2.md` are committed;
the Pi can then pull the tested AFTER code. If any other path is staged, stop
and review it before committing.

### Current Step 10: Pi — run AFTER checks and inspect the dedicated screen
First confirm the published BEFORE results are in the canonical stage file.
If the Pi still has an uncommitted BEFORE edit to `docs/stages/DISP2.md`, stop
before switching branches. Only if the Pi status shows that file as its sole
local change, and the published stage file contains all three timestamps,
the owner may discard that duplicate local edit:
```bash
set -e
cd ~/glitchbooth
git fetch origin
git status --short --branch
git show origin/stage/DISP2:docs/stages/DISP2.md | grep -F '2026-12-13 16:47:39'
git show origin/stage/DISP2:docs/stages/DISP2.md | grep -F '2026-12-13 17:07:26'
git show origin/stage/DISP2:docs/stages/DISP2.md | grep -F '2026-12-13 17:19:21'
git diff -- docs/stages/DISP2.md
if test -n "$(git status --porcelain | grep -v 'docs/stages/DISP2.md' || true)"; then
  echo "STOP: another local path is modified"
  exit 1
fi
test -n "$(git status --porcelain -- docs/stages/DISP2.md)"
git restore --source=HEAD -- docs/stages/DISP2.md
git status --short --branch
```
Expected: all three grep commands find their timestamps; before `git restore`,
the only modified path is `docs/stages/DISP2.md` and its diff contains only
the BEFORE results already present on `origin/stage/DISP2`. If any condition
differs, stop and do not restore or switch branches. Otherwise:
```bash
set -e
cd ~/glitchbooth
sudo -A systemctl stop glitchbooth.service
sudo -A systemctl show -p ActiveState --value glitchbooth.service
git status --short --branch
git switch stage/DISP2
git pull --ff-only
git status --short --branch
test ! -e /tmp/disp2-p1r-pi-pycache
cleanup() {
  rm -rf /tmp/disp2-p1r-pi-pycache
}
trap cleanup EXIT
PYTHONPYCACHEPREFIX=/tmp/disp2-p1r-pi-pycache \
  .venv/bin/python tools/baseline.py pi-check DISP2
cleanup
trap - EXIT
```
Expected: service reports `inactive`; Pi is on clean `stage/DISP2`; T1/T2/T4/
T11 PASS and are appended to this file. The digest remains
`26e04a98e011eb3979c89bfd`. If any static check fails, leave the booth
stopped, preserve the output, and do not start the service.

After static checks pass:
```bash
set -e
sudo -A systemctl start glitchbooth.service
sudo -A systemctl --no-pager --full status glitchbooth.service
```
Expected: `active (running)`. Check the **dedicated Pi screen**, not just the
browser preview:
1. Compare text sharpness and placement with the working `dev` screen.
2. Move each of the six knobs from 0 through a middle value to 1023, then
   return it to 0; every row must update cleanly with no leftover glyphs or
   filled rectangles.
3. Watch the live feed and ticker for at least 15 seconds; updates must not
   depend on a periodic full-screen repaint.
4. Check gallery ticker, capture-to-latest, countdown, flash, and printing
   overlay; record each result and any visible failure in this file.

If the visual checks pass, run exactly one three-run T6 AFTER set:
```bash
set -e
cd ~/glitchbooth
.venv/bin/python tools/baseline.py pi-check DISP2 --live --runs 3
```
Expected: T6 PASS and results appended to this file. In addition to D27, the
max-knob median must be at least `8.6829 FPS` (5% above the latest BEFORE
median of `8.2694 FPS`); idle FPS must remain at least 90% of reference, RSS
within +10 MB, and temperature is reported (D70: advisory, not a standalone
failure). The earlier
BEFORE max medians differed by 9.8%, so a value near this 5% boundary is a
noisy performance comparison; report the number, do not claim a proven speed
gain. No 15-minute soak is required for this focused display correction.

### Current Step 11: Pi — record the outcome and return to the owner
After Pi static, visual, and T6 evidence is present in this one file:
```bash
set -e
cd ~/glitchbooth
git status --short --branch
git diff -- docs/stages/DISP2.md
git diff --cached --exit-code
```
Expected: the only Pi-side change is this stage record. The owner reviews and
pushes only `docs/stages/DISP2.md`:
```bash
set -e
cd ~/glitchbooth
git add docs/stages/DISP2.md
git diff --cached --name-status
git commit -m "DISP2: record Pi P1R results"
git push origin stage/DISP2
```
Expected: only `docs/stages/DISP2.md` is staged and the push succeeds. Never
change or delete `DISP2-P1.md`. After the result is safely published, remove
only the temporary comparison snapshots:
```bash
rm -f docs/stages/.before_pi.json docs/stages/.pi_result_pi_DISP2.json
test ! -e docs/stages/.before_pi.md
```
Expected: the human-readable evidence remains in `DISP2.md`; no BEFORE
Markdown sidecar exists. If any check or visual item fails, preserve the
failed evidence first and do not update references.

### Current Step 12: Owner — accept or roll back
The owner pulls the Pi's stage-file update on Mac and checks all gates. Any
failed check, stale pixels, poor text, or threshold failure means P1R is NOT
ACCEPTED. First preserve/publish the failure block; then, with the Pi service
stopped, roll back to the accepted `dev` code:
```bash
set -e
cd ~/glitchbooth
sudo -A systemctl stop glitchbooth.service
git switch dev
git pull --ff-only
sudo -A systemctl start glitchbooth.service
sudo -A systemctl --no-pager --full status glitchbooth.service
```
Expected: Pi is back on accepted `dev` and the service is `active (running)`.
Do not rewrite history, update references, or delete rejected-P1 evidence.

After the final stage record is safely on the Mac and no reference update is
planned, remove only the temporary Mac comparison snapshots:
```bash
set -e
cd /Users/gelerli/Desktop/glitch-booth-git
rm -f docs/stages/.before_sandbox.json docs/stages/.pi_result_sandbox_DISP2.json
test ! -e docs/stages/.before_sandbox.md
```
Expected: all readable results remain in `DISP2.md`; no Markdown result
sidecar remains.

<details>
<summary>Superseded C-onward commands from the previous draft — do not run</summary>

### Step 8: Mac — implement P1R on `stage/DISP2` and run AFTER checks
Only after both Pi and sandbox BEFORE pass:
```bash
set -e
cd /Users/gelerli/Desktop/glitch-booth-git
git switch stage/DISP2
git pull --ff-only
git status --short --branch
```
Expected: clean `stage/DISP2`. The author then implements only the approved changes in `pygame_display.py`: clear and redraw each changed dynamic region before painting it (including knob rows); keep full-canvas redraw for mode/notice changes; redraw the moving ticker band; keep the existing quarter-turn, whole-screen flip, and capture/review paths. No periodic timer is used as a substitute for clearing; no preview/browser behavior or unrelated files change.

The author runs the focused static checks, the baseline checks T1/T2/T4/T11 with the same `tuning.py`, and the display proofs named in section 2. Then run the sandbox AFTER:
```bash
set -e
test ! -e /tmp/disp2-sandbox-after-pycache
cleanup() {
  rm -rf /tmp/disp2-sandbox-after-pycache
}
trap cleanup EXIT
PYTHONPYCACHEPREFIX=/tmp/disp2-sandbox-after-pycache /Users/gelerli/Desktop/glitch-booth-git/venv/bin/python tools/baseline.py pi-check DISP2 --sandbox
git diff --check -- pygame_display.py tools/baseline.py .gitignore
git status --short --branch
cleanup
trap - EXIT
```
Expected: sandbox T1/T2/T4/T11 pass; the digest matches BEFORE; the tool folds the captured BEFORE records and AFTER result into `docs/stages/DISP2.md`; `git diff --check` reports no whitespace errors in the changed implementation files. If digest or any check differs, stop and investigate; do not update a reference. The author records the sandbox output in section 5 (tool-written) and returns control for the owner’s review and push.

### Step 9: Mac — publish the display implementation on the stage branch
After reviewing the diff and the complete tool-written sandbox results:
```bash
set -e
cd /Users/gelerli/Desktop/glitch-booth-git
git status --short --branch
git diff --stat
git diff -- pygame_display.py tools/baseline.py .gitignore docs/stages/DISP2.md
git diff --cached --exit-code
git add pygame_display.py docs/stages/DISP2.md
git diff --cached --name-status
git commit -m "DISP2: redraw changed display regions"
git push origin stage/DISP2
```
Expected: only `pygame_display.py` and `docs/stages/DISP2.md` are committed. The tool/ignore changes were committed separately in step 3. The Pi result source `DISP2-P1.md` is not committed as a change. If any other path is staged, stop.

### Step 10: Pi — run AFTER on the stage branch and inspect the dedicated screen
Stop the service before changing code; do not start an untested build if checks fail.
```bash
set -e
cd ~/glitchbooth
sudo -A systemctl stop glitchbooth.service
sudo -A systemctl show -p ActiveState --value glitchbooth.service
git switch stage/DISP2
git pull --ff-only
git status --short --branch
test ! -e /tmp/disp2-pi-after-pycache
cleanup() {
  rm -rf /tmp/disp2-pi-after-pycache
}
trap cleanup EXIT
PYTHONPYCACHEPREFIX=/tmp/disp2-pi-after-pycache .venv/bin/python tools/baseline.py pi-check DISP2
cleanup
trap - EXIT
```
Expected: service is `inactive`; Pi is on clean `stage/DISP2`; T1/T2/T4/T11 pass and the tool folds the Pi BEFORE blocks into section 6 before the AFTER block, preserving original timestamps. If a check fails, leave the booth stopped, save the output, and do not proceed to manual acceptance. If checks pass, start the booth:
```bash
set -e
sudo -A systemctl start glitchbooth.service
sudo -A systemctl --no-pager --full status glitchbooth.service
```
Expected: service is `active (running)` and the dedicated display shows the booth. If not, stop the service with `sudo -A systemctl stop glitchbooth.service`, retain the journal/output, and roll back using step 11.

Manual dedicated-screen acceptance (not the browser preview):
1. Observe all labels and knob values at idle; text must be as legible as accepted `dev`.
2. Move each knob from 0 to maximum and back while the display updates; confirm every old glyph is erased and no filled rectangles remain.
3. Leave the live/ticker screen active through at least 15 seconds; confirm it redraws correctly without waiting for a full-screen repaint timer.
4. Confirm gallery ticker, capture-to-latest, countdown, flash, and printing overlay still look correct.
5. Record whether each item passes and the exact visible failure if any. Visual failure means **NOT ACCEPTED**, even if numeric thresholds pass.

Then run the three-reading T6 AFTER and the 15-minute soak with the service running:
```bash
set -e
.venv/bin/python tools/baseline.py pi-check DISP2 --live --runs 3
.venv/bin/python tools/baseline.py pi-check DISP2 --soak 15
```
For the soak, keep a second Pi terminal open to watch the service journal:
```bash
sudo -A journalctl -fu glitchbooth.service --since=now --no-pager
```
Stop the journal view with Ctrl+C after the soak. Expected: T6 and T12 pass; no unexpected `[HEALTH]` line appears during the soak. Compare paired three-run max-FPS medians; P1R must reach the Q-9 threshold while also meeting the idle/RSS/D27 gates. Do not invent values or update references. The tools write section 6; the owner records the manual-screen and health observations and the final PASS/FAIL in owner-owned section 8.

### Step 11: Pi — return the stage file and results
After capturing the results in section 6, push only the stage file:
```bash
set -e
cd ~/glitchbooth
git status --short --branch
git diff --cached --exit-code
git add docs/stages/DISP2.md
git diff --cached --name-status
git commit -m "DISP2: record Pi P1R results"
git push origin stage/DISP2
```
Expected: staged path is only `docs/stages/DISP2.md`; push ends with `stage/DISP2 -> stage/DISP2`. If any other path is staged, stop. Do not change or delete `DISP2-P1.md`.

### Step 12: Mac — inspect results and roll back to `dev` if any gate fails
```bash
set -e
cd /Users/gelerli/Desktop/glitch-booth-git
git switch stage/DISP2
git pull --ff-only
git status --short --branch
```
Expected: Pi results appear in section 6 with their real timestamps; the working tree is clean. A failure at any check or visual item means **P1R NOT ACCEPTED**: keep the evidence, make no reference changes, and use the accepted commit on `dev` for rollback. Do not rewrite history or delete the rejected P1 files.

Pi rollback (run only if P1R fails, with the service stopped):
```bash
set -e
cd ~/glitchbooth
sudo -A systemctl stop glitchbooth.service
git switch dev
git pull --ff-only
sudo -A systemctl start glitchbooth.service
sudo -A systemctl --no-pager --full status glitchbooth.service
```
Expected: Pi returns to the accepted `dev` commit and the service is `active (running)`. This preserves the rejected P1 history; it does not use `git revert` or rewrite history.

The final Mac command may commit and push the updated stage file only after review:
```bash
set -e
git diff --cached --exit-code
git add docs/stages/DISP2.md
git diff --cached --name-status
git commit -m "DISP2: finalize P1R report"
git push origin stage/DISP2
```
Expected: only `docs/stages/DISP2.md` is committed. The owner makes the final acceptance decision; no merge or reference update is authorized by this proposal.

</details>

---

## 4. Report
**Phase 0 author report**

- Base: `dev @ d849b57`, tuning hash `275a7e187eeade13`.
- Hardware surface: KMSDRM `1368 x 768`, 32 bpp, with the portrait canvas rotated to `1365 x 768`.
- The real surface is not `768 x 1365`; the probe's mapping was still verified against that real surface.
- All six pixel-correctness routes passed (`True`): video, ticker and text partial rotation; gallery items inside, cut at the left edge and cut at the right edge.
- Visual retention passed: the Pi showed red, then green added over red, then blue added while red and green remained.
- Whole fill + rotate + blit + flip: 11.14 ms wall / 11.10 ms CPU.
- Whole `flip`: 3.96 ms wall / 2.85 ms CPU.
- Pre-turned gallery whole flip: 4.45 ms wall / 3.74 ms CPU.
- Pre-turned gallery partial update: 4.45 ms wall / 3.73 ms CPU.
- Partial-update ratio: 100.0 percent wall and 99.7 percent CPU. This is at or above the plan's 70-percent drop-off, so phase 2 does not reduce cost on this driver.
- Decision: **phase 1 is the only implementation proposal; phase 2 is withdrawn unless the owner later approves a separate ticker-rate experiment.**
- No project code changed in phase 0. The probe was throwaway `/tmp/disp2_probe.py`.

**Rejected P1 implementation record**

- Changed only `pygame_display.py`; added retained-canvas state (`last_canvas_mode`, `canvas_dirty`, `last_notice_signature`).
- The full portrait canvas was cleared on first tick, mode/notice change, or latest mode, while knob values were drawn repeatedly without clearing their rows.
- Existing quarter-turn, hardware blit, and whole `pygame.display.flip()` were unchanged.
- The old implementation passed the recorded Mac T1/T2/T4/T11 and static proofs, but those did not test stale display pixels.
- The owner reported stale knob pixels/filled rectangles and worse text on the dedicated display. This is a visual FAIL; the old P1 is NOT ACCEPTED.
- Pi T6 numeric checks met D27, but max FPS changed only from 8.27 to 8.42 FPS; this is below the P1R 5% paired gate. Idle FPS was 14.97 in both runs.
- The copied Pi output below is the complete historical evidence. No Pi AFTER T1/T2/T4/T11 or screen-identity proof was recorded. No references were updated.
- The previous stage text incorrectly said Pi live checks and screen-identity checks had not run; the consolidated source records what actually ran.

**P1R BEFORE results and recording correction**

- Owner approval: `APPROVED DISP2 P1R`, 13 Dec 2026. At the time these BEFORE
  results were collected, the display implementation was unchanged.
- Pi static T1/T2/T4/T11 passed at 16:47:39. Pi T6 passed at 17:07:26 and
  17:19:21; both met D27. Mac sandbox T1/T2/T4/T11 passed at 17:20:15.
- Pi max-FPS medians are 9.17 and 8.27, a 0.90 FPS spread (9.8% of the
  earlier median). Both runs meet D27. The 5% performance target is therefore
  noisy relative to the observed baseline spread; the latest-baseline target
  is 8.6829 FPS.
- The Mac digest `d84ed20a07e6e5b9f6b05560` and Pi digest
  `26e04a98e011eb3979c89bfd` each match their platform-specific reference
  (Plan P3). This is not a cross-platform digest failure.
- The owner supplied the Pi output in chat; all three blocks are copied into
  this file with their original timestamps. The available Mac sandbox snapshot
  values are summarized here; its full 17:20:15 console output was not
  retained.
- The published `tools/baseline.py` change appends BEFORE and AFTER Markdown
  directly to this stage file; only the ignored JSON comparison snapshot is
  temporary. No `.before_*.md` result file is part of the flow.
- A throwaway `tmp-test` check of the pending recorder change passed: static
  BEFORE, live BEFORE and AFTER each appended once to one stage file; the JSON
  snapshot accumulated both BEFORE values; no Markdown sidecar was created.
- The Mac `py_compile` check for `tools/baseline.py` passed with bytecode
  redirected outside the repository. The display fix and its verification
  results are recorded below.
- The Mac snapshot at 17:20:15 records tuning hash
  `275a7e187eeade13`, digest `d84ed20a07e6e5b9f6b05560`, ledger
  `0c768d564d82eac4623d2586`, and warm-up
  `52085fa024a839a02323b545`. The full raw console block for that timestamp
  is not present in the stage record; these exact values came from the
  saved JSON snapshot.
- At this point in the original implementation report, the Pi AFTER and
  dedicated-screen checks were still pending. The owner subsequently recorded
  Pi static and T6 passes and reported that the screen looked correct; those
  results are in section 6.

**P1R implementation report**

- Base commit: `47f1e4e8751275b166296414839556c4fc45bdbe`; tuning hash:
  `275a7e187eeade13`.
- `pygame_display.py`: SHA-256
  `40b4002df7d4ebf7ba24b3d997ae2425a2ad983ad23a24b5d89a3c64f905476c`,
  1138 lines. The stage file is not self-hashed; its line count is recorded
  below: 2255 lines.
- In plain language, the display now clears knob rows before repainting them,
  keeps a reusable rotated screen surface, and updates only the changed
  portrait regions plus the moving ticker. It preserves the existing
  coordinates, font rendering, colors, and whole-screen flip.
- Rotation mapping was checked on synthetic Pygame surfaces; incremental
  preallocated region copies matched a fresh `pygame.transform.rotate(-90)`
  exactly. Mac commands run: `python -m py_compile pygame_display.py`;
  `tools/proof.py facade`, `undefined pygame_display.py`,
  `imports-exist pygame_display.py`, `layering pygame_display.py`, `cycles`,
  `loggers`, `side-effects`; and `tools/baseline.py pi-check DISP2 --sandbox`.
  They passed; the baseline output is in section 5.
- `black --check pygame_display.py` reports that it would reformat the file;
  the HEAD version also fails, and Black's diff shows only the existing
  startup-assert and notice-position formatting. No unrelated reformat was
  made; the new lines follow the file's Black formatting.
- Mac sandbox T1/T2/T4/T11 results are in section 5 (timestamp
  `2026-12-13 18:15:33`); no digest or reference was changed.
- No Pi result is claimed. The Pi display, camera, printer, Pi performance,
  and dedicated-screen visual checklist remain untested here. No other code
  file was changed; startup and thread behavior are unchanged.
- Read-only worktree before this report was appended: branch `stage/DISP2`, with
  `docs/stages/DISP2.md` modified in both the index and worktree and
  `pygame_display.py` modified in the worktree. `git diff --stat` showed
  `docs/stages/DISP2.md | 40 +++++++++++` and
  `pygame_display.py | 169 +++++++++++++++++++++++++++++++++++----------------`.
  The stage file must be staged again with the display file; section 3 has
  the owner publish commands. The stage file is not SHA-256 hashed because
  that would make its own report self-referential.
- Out of scope: none. Pi-specific checks and acceptance belong to the owner;
  no references, other plans, or files were changed for this implementation.

**P1R follow-up: retain static instruction text**

- Review found that the static instruction panel was being blitted on every
  live tick onto the retained canvas. With antialiased fonts, repeated blits
  change edge pixels. This was the display issue identified after the owner
  reported no visible fault.
- `pygame_display.py` now draws the divider and instruction text only when
  `full_canvas_redraw` is true. Mode changes and first draw still repaint it;
  ordinary live ticks leave its pixels untouched. This follows the approved
  proposal to retain static instructions after the full redraw.
- The owner requested no more live T6 runs. No T6 was run for this correction;
  the previously recorded Pi T6 median remains 8.85 FPS and meets the gate.
- Hotfix file: `pygame_display.py`, SHA-256
  `8e4fc22f9c75f5b4a63997750914d6e696868226226673a694f284e190a47f01`,
  1139 lines. The Mac py_compile, display proofs, and sandbox T1/T2/T4/T11
  pass; the sandbox output is appended below with its timestamp.
- The owner reported the existing Pi screen looked correct. The follow-up
  code has not yet been pulled or visually rechecked on the Pi; that simple
  screen confirmation remains before the owner records acceptance. No code
  change, measurement, or result is claimed for the Pi follow-up.

## 5. Sandbox results (MacBook)
*(Tool-written by `tools/baseline.py pi-check DISP2 --sandbox`; P1R AFTER results are recorded below.)*

## 6. Pi results
*(Tool-written or appended by the owner's commands on the Pi. Never edited by the author. Historical phase-0 and rejected-P1 results follow; no P1R AFTER results have been run yet.)*

## 7. Review
*(Reviewer session only appends here.)*

## 8. Acceptance
*(Draft by the author after P1R results. The owner writes the final ACCEPTED / NOT ACCEPTED decision.)*

## Pi results: phase 0 probe, 2026-12-13 14:43:26 (appended by the owner on the Pi)

```
/tmp/disp2_probe.py:66: DeprecationWarning: pygame.image.tostring deprecated since 2.3.0
  same = pygame.image.tostring(part, "RGB") == pygame.image.tostring(
/tmp/disp2_probe.py:89: DeprecationWarning: pygame.image.tostring deprecated since 2.3.0
  same = pygame.image.tostring(via_canvas, "RGB") == pygame.image.tostring(
pygame-ce 2.5.8 (SDL 2.32.10, Python 3.13.5)
--- what the program gets
driver: KMSDRM
requested: (768, 1365) flags -1073741823
surface size: (1368, 768)  window size: (1368, 768)
desktop sizes: [(1368, 768)]
bits per pixel: 32  masks: (16711680, 65280, 255, 0)
display info: 1368 x 768
rotated canvas size: (1365, 768)
--- correctness: rotating a part gives the same pixels as the same part of the whole
video    rotated part equals the part of the whole rotation: True
ticker   rotated part equals the part of the whole rotation: True
text     rotated part equals the part of the whole rotation: True
--- correctness: gallery items turned once and drawn straight on the screen
gallery band, items inside                : straight on the screen equals the canvas route: True
gallery band, items cut at the left edge  : straight on the screen equals the canvas route: True
gallery band, items cut at the right edge : straight on the screen equals the canvas route: True
--- timings (wall and thread CPU, milliseconds)
today: fill + rotate all + blit + flip         wall mean  11.14 ms  p95  11.69  cpu mean  11.10 ms
canvas fill                                    wall mean   0.44 ms  p95   0.44  cpu mean   0.44 ms
rotate the whole canvas                        wall mean   5.34 ms  p95   5.35  cpu mean   5.34 ms
blit the rotated canvas to the screen          wall mean   0.77 ms  p95   0.99  cpu mean   0.77 ms
display.flip (whole screen)                    wall mean   3.96 ms  p95   4.04  cpu mean   2.85 ms
rotate only the video part                     wall mean   0.81 ms  p95   0.82  cpu mean   0.81 ms
blit + display.update only the video part      wall mean   4.36 ms  p95   4.38  cpu mean   3.15 ms
rotate only the ticker part                    wall mean   0.29 ms  p95   0.29  cpu mean   0.29 ms
blit + display.update only the ticker part     wall mean   4.37 ms  p95   4.39  cpu mean   3.45 ms
rotate only the text part                      wall mean   0.03 ms  p95   0.03  cpu mean   0.03 ms
blit + display.update only the text part       wall mean   3.06 ms  p95   3.08  cpu mean   1.56 ms
gallery tick: drawn in canvas, band turned, whole flip wall mean   4.78 ms  p95   4.81  cpu mean   4.45 ms
gallery tick: pre-turned items, whole flip     wall mean   4.45 ms  p95   4.48  cpu mean   3.74 ms
gallery tick: pre-turned items, partial update wall mean   4.45 ms  p95   4.47  cpu mean   3.73 ms
new-style tick: ticker only                    wall mean   4.61 ms  p95   4.64  cpu mean   4.08 ms
new-style tick: ticker + video (a new camera picture) wall mean   6.08 ms  p95   6.14  cpu mean   6.09 ms
--- visual test (look at the screen; each step stays about 3 seconds)
step 1: whole screen RED
step 2: a GREEN rectangle added with a partial update (red should remain around it)
step 3: a BLUE rectangle added with a full flip (red, green and blue should all stay)
done. Start the booth again:  sudo systemctl start glitchbooth.service
```

Visual test (owner): step 1 (red screen): <saw entire red screen>
Visual test (owner): step 2 (green rectangle added by a partial update): <saw green rectangle added to entire red screen>
Visual test (owner): step 3 (blue rectangle added by a full flip, did red and green stay?): <blue rectangle added by a full flip, red and green stayed>
Note: <before the three steps with red, green and blue rectangles, whole screen parts were working as noise filled rectangles>

## Pi results (sandbox) — BEFORE

- **Timestamp:** 2026-12-13 14:49:26
- **Mode:** sandbox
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
### `/Users/gelerli/Desktop/glitch-booth-git/venv/bin/python -X importtime -c "..."`
```
GB_SYS_MODULES_ORDER=["config", "config.paths", "telemetry", "ops", "ops.logging_setup", "config.env", "config.settings", "tuning", "state", "core", "core.effects", "core.scale", "core.effects.ascii_matrix", "ops.notice", "ops.fsutil", "core.effects.crt", "core.noise", "core.effects.bitwise_databend", "core.effects.block_shuffle", "core.effects.chroma_bleed", "core.effects.chroma_shift", "core.effects.contour_ripple", "core.effects.data_mosh", "core.effects.fisheye", "core.effects.jpeg_crush", "core.effects.melt", "core.effects.moire_overlay", "core.effects.packet_corruption", "core.effects.pixellation", "core.palettes", "core.effects.posterize", "core.effects.scanline_ridge", "core.effects.signal_drift", "core.effects.slice_glitch", "core.effects.vertical_roll", "core.pipeline", "server"]
disabled effects: []
legacy -X importtime order (diagnostic only): config, config.paths, telemetry, ops, ops.logging_setup, config.env, config.settings, tuning, state, core, core.effects, core.scale, core.effects.ascii_matrix, ops.notice, ops.fsutil, core.effects.crt, core.noise, core.palettes, core.pipeline, server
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

- **Timestamp:** 2026-12-13 14:50:33
- **Mode:** sandbox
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
### `/Users/gelerli/Desktop/glitch-booth-git/venv/bin/python -X importtime -c "..."`
```
GB_SYS_MODULES_ORDER=["config", "config.paths", "telemetry", "ops", "ops.logging_setup", "config.env", "config.settings", "tuning", "state", "core", "core.effects", "core.scale", "core.effects.ascii_matrix", "ops.notice", "ops.fsutil", "core.effects.crt", "core.noise", "core.effects.bitwise_databend", "core.effects.block_shuffle", "core.effects.chroma_bleed", "core.effects.chroma_shift", "core.effects.contour_ripple", "core.effects.data_mosh", "core.effects.fisheye", "core.effects.jpeg_crush", "core.effects.melt", "core.effects.moire_overlay", "core.effects.packet_corruption", "core.effects.pixellation", "core.palettes", "core.effects.posterize", "core.effects.scanline_ridge", "core.effects.signal_drift", "core.effects.slice_glitch", "core.effects.vertical_roll", "core.pipeline", "server"]
disabled effects: []
legacy -X importtime order (diagnostic only): config, config.paths, telemetry, ops, ops.logging_setup, config.env, config.settings, tuning, state, core, core.effects, core.scale, core.effects.ascii_matrix, ops.notice, ops.fsutil, core.effects.crt, core.noise, core.palettes, core.pipeline, server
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


---

## Pi results copied from `DISP2-P1.md` (source retained)

> Source: `DISP2-P1.md`. Pi result blocks copied verbatim; original timestamps retained. The source file remains unchanged.

## Pi results — BEFORE

- **Timestamp:** 2026-12-13 14:58:31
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

## Pi results — BEFORE

- **Timestamp:** 2026-12-13 15:14:48
- **Mode:** pi
- **`tuning.py` hash:** `275a7e187eeade13`

| Check | Result |
|---|---|
| T6 live | PASS |

**Thresholds used:**
- D27 (Plan 12.5), median of 3 runs: FPS >= 90% of reference, RSS <= +10 MB, temperature <= +3 C for max and idle

### `tools/baseline.py pi-check --live --runs 3 --diag --label disp2-p1-before`
```
Service control: the tool does not start or stop the service.
run 1 max: {'fps': 8.32664335171694, 'frame_id_advanced': True, 'rss': 326.72, 'temp': 63.7, 'elapsed': 60.00207805633545}
=== RUN 1/3 MAX diagnostics [disp2-p1-before] ===
top -H, second snapshot (first 25 lines):
top - 15:02:25 up 38 min,  2 users,  load average: 1.01, 0.69, 0.45
Threads: 186 total,   2 running, 184 sleeping,   0 stopped,   0 zombie
%Cpu(s): 37.2 us,  2.1 sy,  0.1 ni, 59.8 id,  0.2 wa,  0.0 hi,  0.6 si,  0.0 st 
MiB Mem :    988.5 total,    176.9 free,    507.1 used,    411.6 buff/cache     
MiB Swap:    988.0 total,    966.0 free,     22.0 used.    481.4 avail Mem 

    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND
   2086 glitchb+  20   0 2541296 334336  96736 R  87.3  33.0   0:28.76 python
   2074 glitchb+  20   0 2541296 334336  96736 S  54.6  33.0   1:30.45 python
   2087 glitchb+  20   0 2541296 334336  96736 S   3.2  33.0   0:04.06 python
   1562 root       0 -20       0      0      0 I   2.4   0.0   0:05.72 kworker/u17:1-uvcvideo
    602 root       0 -20       0      0      0 I   2.2   0.0   0:11.61 kworker/u17:2-uvcvideo
   2097 glitchb+  20   0 2541296 334336  96736 S   1.6  33.0   0:02.02 python
     50 root      20   0       0      0      0 S   1.0   0.0   0:00.15 kcompactd3
     76 root       0 -20       0      0      0 I   1.0   0.0   0:13.53 kworker/u17:0-uvcvideo
   2106 glitchb+  20   0 2541296 334336  96736 S   0.8  33.0   0:01.24 SDLAudioP2
     49 root      20   0       0      0      0 S   0.6   0.0   0:00.19 kcompactd2
   1582 root       0 -20       0      0      0 I   0.6   0.0   0:12.03 kworker/u17:3-uvcvideo
   2105 glitchb+  39  19 2541296 334336  96736 S   0.4  33.0   0:00.66 SDLHotplugALSA
     16 root      20   0       0      0      0 I   0.2   0.0   0:00.87 rcu_preempt
   1244 glitchb+  20   0   22288   7968   5120 S   0.2   0.8   0:00.31 sshd-session
   1600 root      20   0       0      0      0 I   0.2   0.0   0:00.35 kworker/u16:0-v3d_render
   2015 root      20   0       0      0      0 I   0.2   0.0   0:00.28 kworker/0:0-events_power_efficient
   2082 glitchb+  20   0 2541296 334336  96736 S   0.2  33.0   0:00.08 python
   2089 glitchb+  20   0 2541296 334336  96736 S   0.2  33.0   0:00.17 python
whole-system top, second snapshot (header and first 15 processes):
top - 15:02:30 up 38 min,  2 users,  load average: 1.09, 0.71, 0.46
Tasks: 154 total,   1 running, 153 sleeping,   0 stopped,   0 zombie
%Cpu(s): 37.3 us,  1.9 sy,  0.1 ni, 60.2 id,  0.0 wa,  0.0 hi,  0.6 si,  0.0 st 
MiB Mem :    988.5 total,    179.0 free,    504.8 used,    411.8 buff/cache     
MiB Swap:    988.0 total,    966.0 free,     22.0 used.    483.7 avail Mem 

    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND
   2074 glitchb+  20   0 2541296 334336  96736 S 148.7  33.0   2:16.06 python
     76 root       0 -20       0      0      0 I   2.8   0.0   0:13.67 kworker/u17:0-uvcvideo
   1562 root       0 -20       0      0      0 I   1.4   0.0   0:05.79 kworker/u17:1-uvcvideo
   1582 root       0 -20       0      0      0 I   1.0   0.0   0:12.09 kworker/u17:3-uvcvideo
    602 root       0 -20       0      0      0 I   0.6   0.0   0:11.64 kworker/u17:2-uvcvideo
     15 root      20   0       0      0      0 S   0.2   0.0   0:00.12 ksoftirqd/0
     16 root      20   0       0      0      0 I   0.2   0.0   0:00.88 rcu_preempt
    464 root      20   0       0      0      0 S   0.2   0.0   0:00.16 brcmf_wdog/mmc1:0001:1
   1600 root      20   0       0      0      0 I   0.2   0.0   0:00.36 kworker/u16:0-v3d_render
   1922 root      20   0       0      0      0 I   0.2   0.0   0:00.28 kworker/u16:2-v3d_render
   2015 root      20   0       0      0      0 I   0.2   0.0   0:00.29 kworker/0:0-events
   2214 glitchb+  20   0   10496   5616   3280 R   0.2   0.6   0:00.02 top
      1 root      20   0   25952  13936  10096 S   0.0   1.4   0:02.63 systemd
      2 root      20   0       0      0      0 S   0.0   0.0   0:00.00 kthreadd
      3 root      20   0       0      0      0 S   0.0   0.0   0:00.00 pool_workqueue_release
vcgencmd samples (three each):
sample 1 get_throttled: throttled=0x0
sample 1 measure_clock arm: frequency(0)=2400027136
sample 1 measure_temp: temp=60.4'C
sample 2 get_throttled: throttled=0x0
sample 2 measure_clock arm: frequency(0)=2400030464
sample 2 measure_temp: temp=60.4'C
sample 3 get_throttled: throttled=0x0
sample 3 measure_clock arm: frequency(0)=2400037120
sample 3 measure_temp: temp=60.9'C
kernel under-voltage/throttling check: no matching lines found
run 1 idle: {'fps': 14.95471249922154, 'frame_id_advanced': True, 'rss': 344.64, 'temp': 57.1, 'elapsed': 60.00143241882324}
=== RUN 1/3 IDLE diagnostics [disp2-p1-before] ===
top -H, second snapshot (first 25 lines):
top - 15:04:30 up 40 min,  2 users,  load average: 1.25, 0.95, 0.58
Threads: 186 total,   1 running, 185 sleeping,   0 stopped,   0 zombie
%Cpu(s): 13.4 us,  1.7 sy,  0.1 ni, 84.5 id,  0.0 wa,  0.0 hi,  0.3 si,  0.0 st 
MiB Mem :    988.5 total,    158.4 free,    525.0 used,    426.3 buff/cache     
MiB Swap:    988.0 total,    966.0 free,     22.0 used.    463.5 avail Mem 

    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND
   2074 glitchb+  20   0 2541296 338656  96736 S  43.3  33.5   2:36.34 python
   2086 glitchb+  20   0 2541296 338656  96736 S   6.6  33.5   2:06.89 python
     76 root       0 -20       0      0      0 I   2.0   0.0   0:15.55 kworker/u17:0-uvcvideo
   1582 root       0 -20       0      0      0 I   2.0   0.0   0:13.67 kworker/u17:3-brcmf_wq/mmc1:0001:1
   2087 glitchb+  20   0 2541296 338656  96736 S   2.0  33.5   0:07.50 python
   2101 glitchb+  20   0 2541296 338656  96736 S   1.2  33.5   0:00.35 python
    602 root       0 -20       0      0      0 I   0.6   0.0   0:13.12 kworker/u17:2-uvcvideo
   2106 glitchb+  20   0 2541296 338656  96736 S   0.6  33.5   0:02.22 SDLAudioP2
   2105 glitchb+  39  19 2541296 338656  96736 S   0.4  33.5   0:01.21 SDLHotplugALSA
     16 root      20   0       0      0      0 I   0.2   0.0   0:01.05 rcu_preempt
     57 root      20   0       0      0      0 I   0.2   0.0   0:01.16 kworker/u16:4-v3d_render
   1244 glitchb+  20   0   22288   7968   5120 S   0.2   0.8   0:00.32 sshd-session
   2015 root      20   0       0      0      0 I   0.2   0.0   0:00.43 kworker/0:0-events
   2287 glitchb+  20   0   10512   5600   3264 R   0.2   0.6   0:00.01 top
      1 root      20   0   25952  13936  10096 S   0.0   1.4   0:02.67 systemd
      2 root      20   0       0      0      0 S   0.0   0.0   0:00.00 kthreadd
      3 root      20   0       0      0      0 S   0.0   0.0   0:00.00 pool_workqueue_release
      4 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-rcu_gp
whole-system top, second snapshot (header and first 15 processes):
top - 15:04:35 up 40 min,  2 users,  load average: 1.15, 0.94, 0.58
Tasks: 154 total,   2 running, 152 sleeping,   0 stopped,   0 zombie
%Cpu(s): 12.4 us,  1.1 sy,  0.1 ni, 85.8 id,  0.1 wa,  0.0 hi,  0.7 si,  0.0 st 
MiB Mem :    988.5 total,    183.5 free,    507.5 used,    404.7 buff/cache     
MiB Swap:    988.0 total,    966.0 free,     22.0 used.    481.0 avail Mem 

    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND
   2074 glitchb+  20   0 2541296 338624  96704 R  49.3  33.5   5:01.60 python
   1582 root       0 -20       0      0      0 I   2.6   0.0   0:13.80 kworker/u17:3-uvcvideo
    602 root       0 -20       0      0      0 I   1.2   0.0   0:13.18 kworker/u17:2-brcmf_wq/mmc1:0001:1
     76 root       0 -20       0      0      0 I   0.4   0.0   0:15.57 kworker/u17:0-uvcvideo
     49 root      20   0       0      0      0 S   0.2   0.0   0:00.20 kcompactd2
   1424 glitchb+  20   0   22288   8064   5152 S   0.2   0.8   0:00.01 sshd-session
   1772 root      20   0       0      0      0 I   0.2   0.0   0:00.04 kworker/3:1-events_power_efficient
   1922 root      20   0       0      0      0 I   0.2   0.0   0:00.38 kworker/u16:2-v3d_render
   2015 root      20   0       0      0      0 I   0.2   0.0   0:00.44 kworker/0:0-events
      1 root      20   0   25952  13936  10096 S   0.0   1.4   0:02.67 systemd
      2 root      20   0       0      0      0 S   0.0   0.0   0:00.00 kthreadd
      3 root      20   0       0      0      0 S   0.0   0.0   0:00.00 pool_workqueue_release
      4 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-rcu_gp
      5 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-sync_wq
      6 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-kvfree_rcu_reclaim
vcgencmd samples (three each):
sample 1 get_throttled: throttled=0x0
sample 1 measure_clock arm: frequency(0)=2400017408
sample 1 measure_temp: temp=59.3'C
sample 2 get_throttled: throttled=0x0
sample 2 measure_clock arm: frequency(0)=2400030464
sample 2 measure_temp: temp=58.7'C
sample 3 get_throttled: throttled=0x0
sample 3 measure_clock arm: frequency(0)=2400027136
sample 3 measure_temp: temp=59.3'C
kernel under-voltage/throttling check: no matching lines found
run 2 max: {'fps': 8.210209995706716, 'frame_id_advanced': True, 'rss': 318.48, 'temp': 63.7, 'elapsed': 60.00305461883545}
=== RUN 2/3 MAX diagnostics [disp2-p1-before] ===
top -H, second snapshot (first 25 lines):
top - 15:07:27 up 43 min,  2 users,  load average: 1.19, 0.99, 0.66
Threads: 184 total,   2 running, 182 sleeping,   0 stopped,   0 zombie
%Cpu(s): 37.1 us,  1.9 sy,  0.2 ni, 60.1 id,  0.0 wa,  0.0 hi,  0.8 si,  0.0 st 
MiB Mem :    988.5 total,    186.1 free,    490.8 used,    418.5 buff/cache     
MiB Swap:    988.0 total,    966.0 free,     22.0 used.    497.7 avail Mem 

    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND
   2375 glitchb+  20   0 2541136 320704  97152 R  88.4  31.7   0:46.81 python
   2364 glitchb+  20   0 2541136 320704  97152 S  52.8  31.7   0:42.65 python
   2376 glitchb+  20   0 2541136 320704  97152 S   2.6  31.7   0:02.03 python
   1582 root       0 -20       0      0      0 I   2.4   0.0   0:15.07 kworker/u17:3-uvcvideo
   1562 root       0 -20       0      0      0 I   2.0   0.0   0:08.32 kworker/u17:1-uvcvideo
   2389 glitchb+  20   0 2541136 320704  97152 S   1.4  31.7   0:01.11 python
   2229 root       0 -20       0      0      0 I   1.2   0.0   0:02.16 kworker/u17:5-brcmf_wq/mmc1:0001:1
   2395 glitchb+  20   0 2541136 320704  97152 S   1.0  31.7   0:00.62 SDLAudioP2
   2394 glitchb+  39  19 2541136 320704  97152 S   0.6  31.7   0:00.33 SDLHotplugALSA
   2289 root      20   0       0      0      0 I   0.4   0.0   0:00.06 kworker/0:2-events
     15 root      20   0       0      0      0 S   0.2   0.0   0:00.18 ksoftirqd/0
     16 root      20   0       0      0      0 I   0.2   0.0   0:01.21 rcu_preempt
     76 root       0 -20       0      0      0 I   0.2   0.0   0:17.02 kworker/u17:0-uvcvideo
   1244 glitchb+  20   0   22288   7968   5120 S   0.2   0.8   0:00.34 sshd-session
   1600 root      20   0       0      0      0 I   0.2   0.0   0:00.60 kworker/u16:0-v3d_render
   2378 glitchb+  20   0 2541136 320704  97152 S   0.2  31.7   0:00.10 python
   2379 glitchb+  20   0 2541136 320704  97152 S   0.2  31.7   0:00.04 python
   2384 glitchb+  20   0 2541136 320704  97152 S   0.2  31.7   0:00.02 python
whole-system top, second snapshot (header and first 15 processes):
top - 15:07:32 up 43 min,  2 users,  load average: 1.25, 1.01, 0.67
Tasks: 152 total,   3 running, 149 sleeping,   0 stopped,   0 zombie
%Cpu(s): 36.4 us,  2.2 sy,  0.0 ni, 60.7 id,  0.0 wa,  0.0 hi,  0.6 si,  0.0 st 
MiB Mem :    988.5 total,    185.8 free,    491.2 used,    418.5 buff/cache     
MiB Swap:    988.0 total,    966.0 free,     22.0 used.    497.3 avail Mem 

    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND
   2364 glitchb+  20   0 2541136 320832  97152 R 146.9  31.7   1:42.06 python
   1562 root       0 -20       0      0      0 I   2.2   0.0   0:08.44 kworker/u17:1-uvcvideo
   2229 root       0 -20       0      0      0 I   2.0   0.0   0:02.26 kworker/u17:5-uvcvideo
     76 root       0 -20       0      0      0 I   0.6   0.0   0:17.05 kworker/u17:0-uvcvideo
   1582 root       0 -20       0      0      0 I   0.6   0.0   0:15.10 kworker/u17:3-uvcvideo
      1 root      20   0   25952  13936  10096 S   0.2   1.4   0:02.74 systemd
     15 root      20   0       0      0      0 S   0.2   0.0   0:00.18 ksoftirqd/0
     16 root      20   0       0      0      0 R   0.2   0.0   0:01.22 rcu_preempt
   1600 root      20   0       0      0      0 I   0.2   0.0   0:00.61 kworker/u16:0-v3d_render
   1772 root      20   0       0      0      0 I   0.2   0.0   0:00.05 kworker/3:1-events_power_efficient
   1922 root      20   0       0      0      0 I   0.2   0.0   0:00.55 kworker/u16:2-v3d_render
   2289 root      20   0       0      0      0 I   0.2   0.0   0:00.07 kworker/0:2-events
      2 root      20   0       0      0      0 S   0.0   0.0   0:00.00 kthreadd
      3 root      20   0       0      0      0 S   0.0   0.0   0:00.00 pool_workqueue_release
      4 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-rcu_gp
vcgencmd samples (three each):
sample 1 get_throttled: throttled=0x0
sample 1 measure_clock arm: frequency(0)=2400030464
sample 1 measure_temp: temp=63.1'C
sample 2 get_throttled: throttled=0x0
sample 2 measure_clock arm: frequency(0)=2400033792
sample 2 measure_temp: temp=64.2'C
sample 3 get_throttled: throttled=0x0
sample 3 measure_clock arm: frequency(0)=2400027136
sample 3 measure_temp: temp=62.6'C
kernel under-voltage/throttling check: no matching lines found
run 2 idle: {'fps': 14.971388880154054, 'frame_id_advanced': True, 'rss': 274.55, 'temp': 57.6, 'elapsed': 60.001580238342285}
=== RUN 2/3 IDLE diagnostics [disp2-p1-before] ===
top -H, second snapshot (first 25 lines):
top - 15:09:39 up 45 min,  2 users,  load average: 0.93, 1.03, 0.73
Threads: 183 total,   1 running, 182 sleeping,   0 stopped,   0 zombie
%Cpu(s): 13.4 us,  1.5 sy,  0.1 ni, 84.7 id,  0.0 wa,  0.0 hi,  0.3 si,  0.0 st 
MiB Mem :    988.5 total,    209.4 free,    458.7 used,    427.5 buff/cache     
MiB Swap:    988.0 total,    966.0 free,     22.0 used.    529.8 avail Mem 

    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND
   2513 glitchb+  20   0 2540352 280064  92848 S  43.1  27.7   0:16.81 python
   2524 glitchb+  20   0 2540352 280064  92848 S   6.4  27.7   0:01.93 python
     76 root       0 -20       0      0      0 I   2.0   0.0   0:18.18 kworker/u17:0-uvcvideo
   2525 glitchb+  20   0 2540352 280064  92848 S   1.8  27.7   0:00.68 python
   1582 root       0 -20       0      0      0 I   1.6   0.0   0:16.68 kworker/u17:3-uvcvideo
   2229 root       0 -20       0      0      0 I   0.8   0.0   0:03.29 kworker/u17:5-uvcvideo
   2539 glitchb+  20   0 2540352 280064  92848 S   0.8  27.7   0:00.34 python
   2544 glitchb+  20   0 2540352 280064  92848 S   0.6  27.7   0:00.21 SDLAudioP2
   2543 glitchb+  39  19 2540352 280064  92848 S   0.4  27.7   0:00.10 SDLHotplugALSA
     16 root      20   0       0      0      0 I   0.2   0.0   0:01.36 rcu_preempt
     57 root      20   0       0      0      0 I   0.2   0.0   0:01.32 kworker/u16:4-v3d_bin
   1600 root      20   0       0      0      0 I   0.2   0.0   0:00.74 kworker/u16:0-v3d_render
   1772 root      20   0       0      0      0 I   0.2   0.0   0:00.06 kworker/3:1-events_power_efficient
   2527 glitchb+  20   0 2540352 280064  92848 S   0.2  27.7   0:00.02 python
   2563 glitchb+  20   0   10512   5632   3280 R   0.2   0.6   0:00.01 top
      1 root      20   0   25952  13936  10096 S   0.0   1.4   0:02.78 systemd
      2 root      20   0       0      0      0 S   0.0   0.0   0:00.00 kthreadd
      3 root      20   0       0      0      0 S   0.0   0.0   0:00.00 pool_workqueue_release
whole-system top, second snapshot (header and first 15 processes):
top - 15:09:44 up 46 min,  2 users,  load average: 0.93, 1.03, 0.73
Tasks: 152 total,   1 running, 151 sleeping,   0 stopped,   0 zombie
%Cpu(s): 13.6 us,  1.4 sy,  0.0 ni, 84.4 id,  0.0 wa,  0.0 hi,  0.4 si,  0.0 st 
MiB Mem :    988.5 total,    202.7 free,    465.3 used,    435.6 buff/cache     
MiB Swap:    988.0 total,    966.0 free,     22.0 used.    523.2 avail Mem 

    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND
   2513 glitchb+  20   0 2540352 280576  92848 S  54.7  27.7   0:23.48 python
     76 root       0 -20       0      0      0 I   2.6   0.0   0:18.32 kworker/u17:0-uvcvideo
   1582 root       0 -20       0      0      0 I   1.0   0.0   0:16.73 kworker/u17:3-uvcvideo
   2229 root       0 -20       0      0      0 I   0.6   0.0   0:03.32 kworker/u17:5-uvcvideo
   2015 root      20   0       0      0      0 I   0.2   0.0   0:00.64 kworker/0:0-events
   2567 glitchb+  20   0   10496   5632   3280 R   0.2   0.6   0:00.01 top
      1 root      20   0   25952  13936  10096 S   0.0   1.4   0:02.78 systemd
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
sample 1 measure_clock arm: frequency(0)=1900016256
sample 1 measure_temp: temp=57.1'C
sample 2 get_throttled: throttled=0x0
sample 2 measure_clock arm: frequency(0)=1900019584
sample 2 measure_temp: temp=57.6'C
sample 3 get_throttled: throttled=0x0
sample 3 measure_clock arm: frequency(0)=1900019584
sample 3 measure_temp: temp=58.2'C
kernel under-voltage/throttling check: no matching lines found
run 3 max: {'fps': 8.269081593162575, 'frame_id_advanced': True, 'rss': 316.78, 'temp': 64.2, 'elapsed': 60.00208520889282}
=== RUN 3/3 MAX diagnostics [disp2-p1-before] ===
top -H, second snapshot (first 25 lines):
top - 15:11:43 up 48 min,  2 users,  load average: 0.91, 0.95, 0.74
Threads: 188 total,   5 running, 183 sleeping,   0 stopped,   0 zombie
%Cpu(s): 37.7 us,  2.0 sy,  0.1 ni, 59.5 id,  0.0 wa,  0.0 hi,  0.6 si,  0.0 st 
MiB Mem :    988.5 total,    157.4 free,    513.0 used,    439.5 buff/cache     
MiB Swap:    988.0 total,    966.0 free,     22.0 used.    475.6 avail Mem 

    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND
   2639 glitchb+  20   0 2541392 324256  93600 S  87.8  32.0   0:21.01 python
   2627 glitchb+  20   0 2541392 324256  93600 R  55.9  32.0   0:28.53 python
   2641 glitchb+  20   0 2541392 324256  93600 S   2.8  32.0   0:01.24 python
     76 root       0 -20       0      0      0 R   2.2   0.0   0:19.80 kworker/u17:0-uvcvideo
   1562 root       0 -20       0      0      0 I   1.8   0.0   0:09.55 kworker/u17:1-uvcvideo
   2229 root       0 -20       0      0      0 R   1.6   0.0   0:04.89 kworker/u17:5+uvcvideo
   2653 glitchb+  20   0 2541392 324256  93600 R   1.6  32.0   0:00.70 python
   2659 glitchb+  20   0 2541392 324256  93600 S   0.8  32.0   0:00.38 SDLAudioP2
   1244 glitchb+  20   0   22288   7968   5120 S   0.4   0.8   0:00.39 sshd-session
   1776 root      20   0       0      0      0 I   0.4   0.0   0:00.24 kworker/0:1-events
   2658 glitchb+  39  19 2541392 324256  93600 S   0.4  32.0   0:00.18 SDLHotplugALSA
     15 root      20   0       0      0      0 S   0.2   0.0   0:00.22 ksoftirqd/0
     16 root      20   0       0      0      0 I   0.2   0.0   0:01.46 rcu_preempt
   1582 root       0 -20       0      0      0 I   0.2   0.0   0:17.63 kworker/u17:3-uvcvideo
   2688 glitchb+  20   0   10512   5664   3280 R   0.2   0.6   0:00.01 top
      1 root      20   0   25952  13936  10096 S   0.0   1.4   0:02.83 systemd
      2 root      20   0       0      0      0 S   0.0   0.0   0:00.00 kthreadd
      3 root      20   0       0      0      0 S   0.0   0.0   0:00.00 pool_workqueue_release
whole-system top, second snapshot (header and first 15 processes):
top - 15:11:48 up 48 min,  2 users,  load average: 1.08, 0.98, 0.75
Tasks: 156 total,   2 running, 154 sleeping,   0 stopped,   0 zombie
%Cpu(s): 36.7 us,  1.9 sy,  0.0 ni, 60.5 id,  0.0 wa,  0.0 hi,  0.9 si,  0.0 st 
MiB Mem :    988.5 total,    157.1 free,    513.1 used,    440.5 buff/cache     
MiB Swap:    988.0 total,    966.0 free,     22.0 used.    475.4 avail Mem 

    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND
   2627 glitchb+  20   0 2541392 324272  93600 R 147.5  32.0   1:00.43 python
   1582 root       0 -20       0      0      0 I   1.8   0.0   0:17.72 kworker/u17:3-uvcvideo
   2229 root       0 -20       0      0      0 I   1.6   0.0   0:04.98 kworker/u17:5-uvcvideo
     76 root       0 -20       0      0      0 I   1.2   0.0   0:19.87 kworker/u17:0-uvcvideo
   1562 root       0 -20       0      0      0 I   0.8   0.0   0:09.60 kworker/u17:1-uvcvideo
    464 root      20   0       0      0      0 S   0.2   0.0   0:00.42 brcmf_wdog/mmc1:0001:1
   1772 root      20   0       0      0      0 I   0.2   0.0   0:00.07 kworker/3:1-events_power_efficient
   1776 root      20   0       0      0      0 I   0.2   0.0   0:00.25 kworker/0:1-events
   2628 root      20   0       0      0      0 I   0.2   0.0   0:00.06 kworker/u16:1-v3d_render
      1 root      20   0   25952  13936  10096 S   0.0   1.4   0:02.83 systemd
      2 root      20   0       0      0      0 S   0.0   0.0   0:00.00 kthreadd
      3 root      20   0       0      0      0 S   0.0   0.0   0:00.00 pool_workqueue_release
      4 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-rcu_gp
      5 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-sync_wq
      6 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-kvfree_rcu_reclaim
vcgencmd samples (three each):
sample 1 get_throttled: throttled=0x0
sample 1 measure_clock arm: frequency(0)=2400023808
sample 1 measure_temp: temp=60.9'C
sample 2 get_throttled: throttled=0x0
sample 2 measure_clock arm: frequency(0)=2400023808
sample 2 measure_temp: temp=60.9'C
sample 3 get_throttled: throttled=0x0
sample 3 measure_clock arm: frequency(0)=2400027136
sample 3 measure_temp: temp=61.5'C
kernel under-voltage/throttling check: no matching lines found
run 3 idle: {'fps': 14.971136979727763, 'frame_id_advanced': True, 'rss': 321.88, 'temp': 58.2, 'elapsed': 60.00282955169678}
=== RUN 3/3 IDLE diagnostics [disp2-p1-before] ===
top -H, second snapshot (first 25 lines):
top - 15:13:09 up 49 min,  2 users,  load average: 1.25, 1.08, 0.81
Threads: 189 total,   1 running, 188 sleeping,   0 stopped,   0 zombie
%Cpu(s): 13.4 us,  1.4 sy,  0.1 ni, 84.7 id,  0.0 wa,  0.0 hi,  0.5 si,  0.0 st 
MiB Mem :    988.5 total,    166.7 free,    503.6 used,    425.4 buff/cache     
MiB Swap:    988.0 total,    966.0 free,     22.0 used.    484.9 avail Mem 

    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND
   2627 glitchb+  20   0 2541392 328976  93600 S  43.1  32.5   1:13.40 python
   2639 glitchb+  20   0 2541392 328976  93600 S   6.6  32.5   1:22.77 python
   2641 glitchb+  20   0 2541392 328976  93600 S   2.0  32.5   0:03.55 python
   1582 root       0 -20       0      0      0 I   1.8   0.0   0:18.73 kworker/u17:3-uvcvideo
    602 root       0 -20       0      0      0 I   1.4   0.0   0:15.95 kworker/u17:2-uvcvideo
   2229 root       0 -20       0      0      0 I   1.4   0.0   0:06.12 kworker/u17:5-uvcvideo
   2653 glitchb+  20   0 2541392 328976  93600 S   1.2  32.5   0:01.88 python
   2659 glitchb+  20   0 2541392 328976  93600 S   0.6  32.5   0:01.04 SDLAudioP2
   2658 glitchb+  39  19 2541392 328976  93600 S   0.4  32.5   0:00.50 SDLHotplugALSA
     16 root      20   0       0      0      0 I   0.2   0.0   0:01.58 rcu_preempt
     94 root     -51   0       0      0      0 S   0.2   0.0   0:00.20 irq/161-mmc1
    639 avahi     20   0    6080   3504   3008 S   0.2   0.3   0:00.29 avahi-daemon
   1244 glitchb+  20   0   22288   7968   5120 S   0.2   0.8   0:00.40 sshd-session
   1600 root      20   0       0      0      0 I   0.2   0.0   0:00.96 kworker/u16:0-v3d_render
   1776 root      20   0       0      0      0 I   0.2   0.0   0:00.29 kworker/0:1-events
   2744 glitchb+  20   0   10512   5616   3264 R   0.2   0.6   0:00.01 top
      1 root      20   0   25952  13936  10096 S   0.0   1.4   0:02.86 systemd
      2 root      20   0       0      0      0 S   0.0   0.0   0:00.00 kthreadd
whole-system top, second snapshot (header and first 15 processes):
top - 15:13:14 up 49 min,  2 users,  load average: 1.15, 1.07, 0.81
Tasks: 157 total,   1 running, 156 sleeping,   0 stopped,   0 zombie
%Cpu(s): 13.5 us,  1.2 sy,  0.0 ni, 84.8 id,  0.0 wa,  0.0 hi,  0.4 si,  0.0 st 
MiB Mem :    988.5 total,    165.9 free,    504.3 used,    425.4 buff/cache     
MiB Swap:    988.0 total,    966.0 free,     22.0 used.    484.2 avail Mem 

    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND
   2627 glitchb+  20   0 2541392 329888  93600 S  53.9  32.6   2:47.02 python
   2229 root       0 -20       0      0      0 I   1.8   0.0   0:06.22 kworker/u17:5-uvcvideo
    602 root       0 -20       0      0      0 I   1.4   0.0   0:16.02 kworker/u17:2-uvcvideo
   1582 root       0 -20       0      0      0 I   1.2   0.0   0:18.79 kworker/u17:3-uvcvideo
     28 root      20   0       0      0      0 S   0.2   0.0   0:00.03 ksoftirqd/2
   1776 root      20   0       0      0      0 I   0.2   0.0   0:00.30 kworker/0:1-events
   1922 root      20   0       0      0      0 I   0.2   0.0   0:00.64 kworker/u16:2-v3d_render
   2748 glitchb+  20   0   10496   5584   3248 R   0.2   0.6   0:00.01 top
      1 root      20   0   25952  13936  10096 S   0.0   1.4   0:02.86 systemd
      2 root      20   0       0      0      0 S   0.0   0.0   0:00.00 kthreadd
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
sample 2 measure_clock arm: frequency(0)=1800025216
sample 2 measure_temp: temp=59.3'C
sample 3 get_throttled: throttled=0x0
sample 3 measure_clock arm: frequency(0)=1900026112
sample 3 measure_temp: temp=58.7'C
kernel under-voltage/throttling check: no matching lines found
memory_rss_mb after captures: {3: 345.88, 6: 345.88, 10: 347.27}
max fps: PASS; median=8.27, reference=8.36
max rss: PASS; median=318.48, reference=323.09
max temp: PASS; median=63.70, reference=63.10
idle fps: PASS; median=14.97, reference=14.95
idle rss: PASS; median=321.88, reference=326.61
idle temp: PASS; median=57.60, reference=58.20
median readings: {'max': {'fps': 8.269081593162575, 'rss': 318.48, 'temp': 63.7}, 'idle': {'fps': 14.971136979727763, 'rss': 321.88, 'temp': 57.6}}
```

## Pi results

- **Timestamp:** 2026-12-13 15:36:34
- **Mode:** pi
- **`tuning.py` hash:** `275a7e187eeade13`

| Check | Result |
|---|---|
| T6 live | PASS |

**Thresholds used:**
- D27 (Plan 12.5), median of 3 runs: FPS >= 90% of reference, RSS <= +10 MB, temperature <= +3 C for max and idle

### `tools/baseline.py pi-check --live --runs 3 --diag --label disp2-p1-after`
```
Service control: the tool does not start or stop the service.
run 1 max: {'fps': 8.469257942529753, 'frame_id_advanced': True, 'rss': 317.38, 'temp': 63.7, 'elapsed': 60.00241422653198}
=== RUN 1/3 MAX diagnostics [disp2-p1-after] ===
top -H, second snapshot (first 25 lines):
top - 15:24:42 up  1:01,  2 users,  load average: 0.64, 0.60, 0.68
Threads: 187 total,   4 running, 183 sleeping,   0 stopped,   0 zombie
%Cpu(s): 36.9 us,  2.3 sy,  0.1 ni, 59.8 id,  0.0 wa,  0.0 hi,  0.8 si,  0.0 st 
MiB Mem :    988.5 total,    163.2 free,    525.7 used,    439.0 buff/cache     
MiB Swap:    988.0 total,    966.0 free,     22.0 used.    462.8 avail Mem 

    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND
   3103 glitchb+  20   0 2540384 316464  93392 R  89.6  31.3   0:28.68 python
   3092 glitchb+  20   0 2540384 316464  93392 R  52.7  31.3   0:46.69 python
   3105 glitchb+  20   0 2540384 316464  93392 S   3.0  31.3   0:02.22 python
   1582 root       0 -20       0      0      0 I   2.4   0.0   0:23.19 kworker/u17:3-uvcvideo
   1562 root       0 -20       0      0      0 I   2.2   0.0   0:15.73 kworker/u17:1-uvcvideo
   3118 glitchb+  20   0 2540384 316464  93392 S   1.6  31.3   0:01.11 python
   3149 root       0 -20       0      0      0 I   1.0   0.0   0:00.56 kworker/u17:2-uvcvideo
   3123 glitchb+  20   0 2540384 316464  93392 S   0.8  31.3   0:00.65 SDLAudioP2
   1244 glitchb+  20   0   22288   7968   5120 S   0.6   0.8   0:00.49 sshd-session
   3122 glitchb+  39  19 2540384 316464  93392 S   0.6  31.3   0:00.34 SDLHotplugALSA
   2229 root       0 -20       0      0      0 I   0.4   0.0   0:11.88 kworker/u17:5-uvcvideo
   2942 root      20   0       0      0      0 I   0.4   0.0   0:00.03 kworker/0:2-events
     15 root      20   0       0      0      0 S   0.2   0.0   0:00.31 ksoftirqd/0
     16 root      20   0       0      0      0 I   0.2   0.0   0:01.99 rcu_preempt
     76 root       0 -20       0      0      0 R   0.2   0.0   0:25.19 kworker/u17:0-uvcvideo
   3115 glitchb+  20   0 2540384 316464  93392 S   0.2  31.3   0:00.02 python
   3116 glitchb+  20   0 2540384 316464  93392 S   0.2  31.3   0:00.03 python
   3124 glitchb+  20   0 2540384 316464  93392 S   0.2  31.3   0:00.04 python
whole-system top, second snapshot (header and first 15 processes):
top - 15:24:47 up  1:01,  2 users,  load average: 0.67, 0.61, 0.69
Tasks: 155 total,   1 running, 154 sleeping,   0 stopped,   0 zombie
%Cpu(s): 36.9 us,  2.2 sy,  0.0 ni, 60.2 id,  0.0 wa,  0.0 hi,  0.6 si,  0.0 st 
MiB Mem :    988.5 total,    160.7 free,    528.2 used,    440.0 buff/cache     
MiB Swap:    988.0 total,    966.0 free,     22.0 used.    460.3 avail Mem 

    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND
   3092 glitchb+  20   0 2541424 317776  93392 S 149.5  31.4   1:28.23 python
     76 root       0 -20       0      0      0 I   1.8   0.0   0:25.28 kworker/u17:0-uvcvideo
   1562 root       0 -20       0      0      0 I   1.8   0.0   0:15.83 kworker/u17:1-uvcvideo
   2229 root       0 -20       0      0      0 I   1.8   0.0   0:11.97 kworker/u17:5-uvcvideo
     16 root      20   0       0      0      0 I   0.2   0.0   0:02.00 rcu_preempt
     94 root     -51   0       0      0      0 S   0.2   0.0   0:00.35 irq/161-mmc1
    464 root      20   0       0      0      0 S   0.2   0.0   0:00.72 brcmf_wdog/mmc1:0001:1
   1582 root       0 -20       0      0      0 I   0.2   0.0   0:23.20 kworker/u17:3-brcmf_wq/mmc1:0001:1
   2628 root      20   0       0      0      0 I   0.2   0.0   0:00.56 kworker/u16:1-v3d_render
   2942 root      20   0       0      0      0 I   0.2   0.0   0:00.04 kworker/0:2-events
   3046 root      20   0       0      0      0 I   0.2   0.0   0:00.06 kworker/u16:3-v3d_render
      1 root      20   0   25952  13936  10096 S   0.0   1.4   0:03.08 systemd
      2 root      20   0       0      0      0 S   0.0   0.0   0:00.00 kthreadd
      3 root      20   0       0      0      0 S   0.0   0.0   0:00.00 pool_workqueue_release
      4 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-rcu_gp
vcgencmd samples (three each):
sample 1 get_throttled: throttled=0x0
sample 1 measure_clock arm: frequency(0)=2400023808
sample 1 measure_temp: temp=63.1'C
sample 2 get_throttled: throttled=0x0
sample 2 measure_clock arm: frequency(0)=2400033792
sample 2 measure_temp: temp=64.2'C
sample 3 get_throttled: throttled=0x0
sample 3 measure_clock arm: frequency(0)=2400020480
sample 3 measure_temp: temp=63.7'C
kernel under-voltage/throttling check: no matching lines found
run 1 idle: {'fps': 14.97159591734937, 'frame_id_advanced': True, 'rss': 318.36, 'temp': 57.6, 'elapsed': 60.001672983169556}
=== RUN 1/3 IDLE diagnostics [disp2-p1-after] ===
top -H, second snapshot (first 25 lines):
top - 15:26:37 up  1:02,  2 users,  load average: 1.23, 0.90, 0.79
Threads: 184 total,   2 running, 182 sleeping,   0 stopped,   0 zombie
%Cpu(s): 12.9 us,  1.8 sy,  0.0 ni, 84.7 id,  0.0 wa,  0.0 hi,  0.4 si,  0.0 st 
MiB Mem :    988.5 total,    159.2 free,    531.7 used,    438.1 buff/cache     
MiB Swap:    988.0 total,    966.0 free,     22.0 used.    456.8 avail Mem 

    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND
   3092 glitchb+  20   0 2541424 323072  93392 R  41.9  31.9   1:45.05 python
   3103 glitchb+  20   0 2541424 323072  93392 S   6.2  31.9   1:54.15 python
   1562 root       0 -20       0      0      0 I   2.8   0.0   0:16.96 kworker/u17:1-uvcvideo
   3105 glitchb+  20   0 2541424 323072  93392 S   2.0  31.9   0:05.40 python
     76 root       0 -20       0      0      0 I   1.0   0.0   0:26.79 kworker/u17:0-uvcvideo
   3118 glitchb+  20   0 2541424 323072  93392 S   1.0  31.9   0:02.63 python
   3123 glitchb+  20   0 2541424 323072  93392 S   0.8  31.9   0:01.53 SDLAudioP2
   1582 root       0 -20       0      0      0 I   0.4   0.0   0:24.47 kworker/u17:3-uvcvideo
   3122 glitchb+  39  19 2541424 323072  93392 S   0.4  31.9   0:00.83 SDLHotplugALSA
    464 root      20   0       0      0      0 S   0.2   0.0   0:00.79 brcmf_wdog/mmc1:0001:1
   2628 root      20   0       0      0      0 I   0.2   0.0   0:00.69 kworker/u16:1-v3d_render
   3080 root      20   0       0      0      0 I   0.2   0.0   0:00.01 kworker/3:0-events_power_efficient
   3108 glitchb+  20   0 2541424 323072  93392 S   0.2  31.9   0:00.05 python
   3115 glitchb+  20   0 2541424 323072  93392 S   0.2  31.9   0:00.06 python
   3116 glitchb+  20   0 2541424 323072  93392 S   0.2  31.9   0:00.06 python
   3138 root      20   0       0      0      0 I   0.2   0.0   0:00.11 kworker/0:3-events
      1 root      20   0   25952  13936  10096 S   0.0   1.4   0:03.12 systemd
      2 root      20   0       0      0      0 S   0.0   0.0   0:00.00 kthreadd
whole-system top, second snapshot (header and first 15 processes):
top - 15:26:42 up  1:03,  2 users,  load average: 1.14, 0.89, 0.79
Tasks: 152 total,   2 running, 150 sleeping,   0 stopped,   0 zombie
%Cpu(s): 12.2 us,  1.1 sy,  0.0 ni, 85.9 id,  0.0 wa,  0.0 hi,  0.7 si,  0.0 st 
MiB Mem :    988.5 total,    157.0 free,    533.9 used,    437.1 buff/cache     
MiB Swap:    988.0 total,    966.0 free,     22.0 used.    454.6 avail Mem 

    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND
   3092 glitchb+  20   0 2540384 325984  93392 R  50.3  32.2   3:53.49 python
   1582 root       0 -20       0      0      0 I   1.6   0.0   0:24.56 kworker/u17:3-uvcvideo
   1562 root       0 -20       0      0      0 I   1.4   0.0   0:17.03 kworker/u17:1-brcmf_wq/mmc1:0001:1
   2229 root       0 -20       0      0      0 I   0.8   0.0   0:13.60 kworker/u17:5-uvcvideo
     76 root       0 -20       0      0      0 I   0.6   0.0   0:26.82 kworker/u17:0-uvcvideo
   1600 root      20   0       0      0      0 I   0.2   0.0   0:01.31 kworker/u16:0-v3d_render
   3138 root      20   0       0      0      0 I   0.2   0.0   0:00.12 kworker/0:3-events
      1 root      20   0   25952  13936  10096 S   0.0   1.4   0:03.13 systemd
      2 root      20   0       0      0      0 S   0.0   0.0   0:00.00 kthreadd
      3 root      20   0       0      0      0 S   0.0   0.0   0:00.00 pool_workqueue_release
      4 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-rcu_gp
      5 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-sync_wq
      6 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-kvfree_rcu_reclaim
      7 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-slub_flushwq
      8 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-netns
vcgencmd samples (three each):
sample 1 get_throttled: throttled=0x0
sample 1 measure_clock arm: frequency(0)=1900026112
sample 1 measure_temp: temp=59.8'C
sample 2 get_throttled: throttled=0x0
sample 2 measure_clock arm: frequency(0)=1900026112
sample 2 measure_temp: temp=59.3'C
sample 3 get_throttled: throttled=0x0
sample 3 measure_clock arm: frequency(0)=1900026112
sample 3 measure_temp: temp=59.3'C
kernel under-voltage/throttling check: no matching lines found
run 2 max: {'fps': 8.385943703993146, 'frame_id_advanced': True, 'rss': 310.98, 'temp': 63.1, 'elapsed': 60.001837730407715}
=== RUN 2/3 MAX diagnostics [disp2-p1-after] ===
top -H, second snapshot (first 25 lines):
top - 15:28:17 up  1:04,  2 users,  load average: 0.95, 0.87, 0.79
Threads: 187 total,   3 running, 184 sleeping,   0 stopped,   0 zombie
%Cpu(s): 37.6 us,  2.0 sy,  0.1 ni, 59.7 id,  0.0 wa,  0.0 hi,  0.7 si,  0.0 st 
MiB Mem :    988.5 total,    152.8 free,    532.3 used,    442.9 buff/cache     
MiB Swap:    988.0 total,    966.0 free,     22.0 used.    456.2 avail Mem 

    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND
   3323 glitchb+  20   0 2555264 323760  93392 R  90.2  32.0   0:20.84 python
   3310 glitchb+  20   0 2555264 323760  93392 R  51.9  32.0   0:18.60 python
   3324 glitchb+  20   0 2555264 323760  93392 S   3.0  32.0   0:00.86 python
   1582 root       0 -20       0      0      0 I   2.2   0.0   0:25.52 kworker/u17:3-uvcvideo
   3149 root       0 -20       0      0      0 I   1.6   0.0   0:01.92 kworker/u17:2-uvcvideo
   3331 glitchb+  20   0 2555264 323760  93392 S   1.4  32.0   0:00.42 python
   2229 root       0 -20       0      0      0 I   1.2   0.0   0:14.73 kworker/u17:5-uvcvideo
     76 root       0 -20       0      0      0 I   1.0   0.0   0:27.05 kworker/u17:0-uvcvideo
   3342 glitchb+  20   0 2555264 323760  93392 S   1.0  32.0   0:00.27 SDLAudioP2
   3341 glitchb+  39  19 2555264 323760  93392 S   0.4  32.0   0:00.11 SDLHotplugALSA
     16 root      20   0       0      0      0 I   0.2   0.0   0:02.24 rcu_preempt
   1244 glitchb+  20   0   22288   7968   5120 S   0.2   0.8   0:00.52 sshd-session
   2628 root      20   0       0      0      0 I   0.2   0.0   0:00.78 kworker/u16:1-v3d_render
   3138 root      20   0       0      0      0 I   0.2   0.0   0:00.23 kworker/0:3-events
   3290 root      20   0       0      0      0 I   0.2   0.0   0:00.01 kworker/u16:2-v3d_render
   3325 glitchb+  20   0 2555264 323760  93392 S   0.2  32.0   0:00.03 python
   3328 glitchb+  20   0 2555264 323760  93392 S   0.2  32.0   0:00.01 python
      1 root      20   0   25952  13936  10096 S   0.0   1.4   0:03.17 systemd
whole-system top, second snapshot (header and first 15 processes):
top - 15:28:23 up  1:04,  2 users,  load average: 1.04, 0.89, 0.80
Tasks: 155 total,   2 running, 153 sleeping,   0 stopped,   0 zombie
%Cpu(s): 36.8 us,  1.7 sy,  0.0 ni, 60.8 id,  0.0 wa,  0.0 hi,  0.5 si,  0.0 st 
MiB Mem :    988.5 total,    152.2 free,    533.0 used,    442.9 buff/cache     
MiB Swap:    988.0 total,    966.0 free,     22.0 used.    455.5 avail Mem 

    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND
   3310 glitchb+  20   0 2557104 324848  93392 R 147.2  32.1   0:49.39 python
   3149 root       0 -20       0      0      0 I   2.4   0.0   0:02.04 kworker/u17:2-uvcvideo
   1582 root       0 -20       0      0      0 I   1.6   0.0   0:25.60 kworker/u17:3-uvcvideo
     76 root       0 -20       0      0      0 I   1.0   0.0   0:27.11 kworker/u17:0-uvcvideo
   2229 root       0 -20       0      0      0 I   0.6   0.0   0:14.76 kworker/u17:5-uvcvideo
   3365 glitchb+  20   0   10496   5584   3248 R   0.4   0.6   0:00.02 top
   2628 root      20   0       0      0      0 I   0.2   0.0   0:00.79 kworker/u16:1-v3d_render
   3138 root      20   0       0      0      0 I   0.2   0.0   0:00.24 kworker/0:3-events
   3290 root      20   0       0      0      0 I   0.2   0.0   0:00.02 kworker/u16:2-v3d_render
      1 root      20   0   25952  13936  10096 S   0.0   1.4   0:03.17 systemd
      2 root      20   0       0      0      0 S   0.0   0.0   0:00.00 kthreadd
      3 root      20   0       0      0      0 S   0.0   0.0   0:00.00 pool_workqueue_release
      4 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-rcu_gp
      5 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-sync_wq
      6 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-kvfree_rcu_reclaim
vcgencmd samples (three each):
sample 1 get_throttled: throttled=0x0
sample 1 measure_clock arm: frequency(0)=2400030464
sample 1 measure_temp: temp=63.1'C
sample 2 get_throttled: throttled=0x0
sample 2 measure_clock arm: frequency(0)=2400020480
sample 2 measure_temp: temp=62.6'C
sample 3 get_throttled: throttled=0x0
sample 3 measure_clock arm: frequency(0)=2400020480
sample 3 measure_temp: temp=62.0'C
kernel under-voltage/throttling check: no matching lines found
run 2 idle: {'fps': 14.954090251798066, 'frame_id_advanced': True, 'rss': 318.48, 'temp': 59.3, 'elapsed': 60.00139379501343}
=== RUN 2/3 IDLE diagnostics [disp2-p1-after] ===
top -H, second snapshot (first 25 lines):
top - 15:30:12 up  1:06,  2 users,  load average: 1.29, 1.08, 0.88
Threads: 187 total,   4 running, 183 sleeping,   0 stopped,   0 zombie
%Cpu(s): 11.8 us,  1.4 sy,  0.0 ni, 86.0 id,  0.0 wa,  0.0 hi,  0.7 si,  0.0 st 
MiB Mem :    988.5 total,    146.3 free,    543.8 used,    451.9 buff/cache     
MiB Swap:    988.0 total,    966.0 free,     22.0 used.    444.7 avail Mem 

    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND
   3310 glitchb+  20   0 2540576 324464  93392 R  38.7  32.1   1:16.45 python
   3323 glitchb+  20   0 2540576 324464  93392 S   5.2  32.1   1:53.32 python
   3390 root       0 -20       0      0      0 I   2.0   0.0   0:01.56 kworker/u17:4-uvcvideo
   2229 root       0 -20       0      0      0 I   1.8   0.0   0:15.91 kworker/u17:5-brcmf_wq/mmc1:0001:1
   3324 glitchb+  20   0 2540576 324464  93392 S   1.4  32.1   0:03.90 python
   3331 glitchb+  20   0 2540576 324464  93392 R   1.0  32.1   0:01.97 python
   3149 root       0 -20       0      0      0 I   0.8   0.0   0:03.43 kworker/u17:2-uvcvideo
   3138 root      20   0       0      0      0 I   0.4   0.0   0:00.42 kworker/0:3-events
   3341 glitchb+  39  19 2540576 324464  93392 S   0.4  32.1   0:00.56 SDLHotplugALSA
   3342 glitchb+  20   0 2540576 324464  93392 S   0.4  32.1   0:01.17 SDLAudioP2
   1244 glitchb+  20   0   22288   7968   5120 S   0.2   0.8   0:00.53 sshd-session
   3325 glitchb+  20   0 2540576 324464  93392 S   0.2  32.1   0:00.17 python
      1 root      20   0   25952  13936  10096 S   0.0   1.4   0:03.20 systemd
      2 root      20   0       0      0      0 S   0.0   0.0   0:00.00 kthreadd
      3 root      20   0       0      0      0 S   0.0   0.0   0:00.00 pool_workqueue_release
      4 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-rcu_gp
      5 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-sync_wq
      6 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-kvfree_rcu_reclaim
whole-system top, second snapshot (header and first 15 processes):
top - 15:30:17 up  1:06,  2 users,  load average: 1.19, 1.06, 0.88
Tasks: 155 total,   2 running, 153 sleeping,   0 stopped,   0 zombie
%Cpu(s): 12.9 us,  1.5 sy,  0.0 ni, 85.0 id,  0.0 wa,  0.0 hi,  0.5 si,  0.0 st 
MiB Mem :    988.5 total,    158.4 free,    531.7 used,    438.0 buff/cache     
MiB Swap:    988.0 total,    966.0 free,     22.0 used.    456.8 avail Mem 

    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND
   3310 glitchb+  20   0 2540576 324464  93392 R  51.9  32.1   3:21.21 python
   1562 root       0 -20       0      0      0 I   2.0   0.0   0:18.84 kworker/u17:1-uvcvideo
   2229 root       0 -20       0      0      0 I   1.8   0.0   0:16.00 kworker/u17:5-uvcvideo
   3149 root       0 -20       0      0      0 I   0.8   0.0   0:03.47 kworker/u17:2-uvcvideo
      1 root      20   0   25952  13936  10096 S   0.2   1.4   0:03.21 systemd
     16 root      20   0       0      0      0 I   0.2   0.0   0:02.41 rcu_preempt
     94 root     -51   0       0      0      0 S   0.2   0.0   0:00.43 irq/161-mmc1
   2628 root      20   0       0      0      0 I   0.2   0.0   0:00.93 kworker/u16:1-v3d_render
   3290 root      20   0       0      0      0 I   0.2   0.0   0:00.16 kworker/u16:2-v3d_render
      2 root      20   0       0      0      0 S   0.0   0.0   0:00.00 kthreadd
      3 root      20   0       0      0      0 S   0.0   0.0   0:00.00 pool_workqueue_release
      4 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-rcu_gp
      5 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-sync_wq
      6 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-kvfree_rcu_reclaim
      7 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-slub_flushwq
vcgencmd samples (three each):
sample 1 get_throttled: throttled=0x0
sample 1 measure_clock arm: frequency(0)=1900019584
sample 1 measure_temp: temp=60.4'C
sample 2 get_throttled: throttled=0x0
sample 2 measure_clock arm: frequency(0)=1900026112
sample 2 measure_temp: temp=59.8'C
sample 3 get_throttled: throttled=0x0
sample 3 measure_clock arm: frequency(0)=1900022784
sample 3 measure_temp: temp=60.9'C
kernel under-voltage/throttling check: no matching lines found
run 3 max: {'fps': 8.419164331637507, 'frame_id_advanced': True, 'rss': 318.16, 'temp': 64.2, 'elapsed': 60.00271916389465}
=== RUN 3/3 MAX diagnostics [disp2-p1-after] ===
top -H, second snapshot (first 25 lines):
top - 15:32:53 up  1:09,  2 users,  load average: 1.15, 1.02, 0.89
Threads: 184 total,   2 running, 182 sleeping,   0 stopped,   0 zombie
%Cpu(s): 36.6 us,  1.9 sy,  0.1 ni, 60.8 id,  0.0 wa,  0.0 hi,  0.6 si,  0.0 st 
MiB Mem :    988.5 total,    165.1 free,    489.1 used,    441.9 buff/cache     
MiB Swap:    988.0 total,    966.0 free,     22.0 used.    499.4 avail Mem 

    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND
   3519 glitchb+  20   0 2541616 314064  93376 R  90.0  31.0   0:22.16 python
   3507 glitchb+  20   0 2541616 314064  93376 S  51.1  31.0   0:31.40 python
   3520 glitchb+  20   0 2541616 314064  93376 S   2.8  31.0   0:01.52 python
   1562 root       0 -20       0      0      0 I   1.6   0.0   0:20.95 kworker/u17:1-uvcvideo
   1582 root       0 -20       0      0      0 I   1.4   0.0   0:27.20 kworker/u17:3-uvcvideo
   3149 root       0 -20       0      0      0 I   1.4   0.0   0:04.99 kworker/u17:2-uvcvideo
   2229 root       0 -20       0      0      0 I   1.2   0.0   0:17.71 kworker/u17:5-uvcvideo
   3532 glitchb+  20   0 2541616 314064  93376 S   1.2  31.0   0:00.80 python
   3538 glitchb+  20   0 2541616 314064  93376 S   0.8  31.0   0:00.44 SDLAudioP2
   3138 root      20   0       0      0      0 I   0.4   0.0   0:00.54 kworker/0:3-events
   3537 glitchb+  39  19 2541616 314064  93376 S   0.4  31.0   0:00.22 SDLHotplugALSA
     16 root      20   0       0      0      0 I   0.2   0.0   0:02.53 rcu_preempt
   1244 glitchb+  20   0   22288   7968   5120 S   0.2   0.8   0:00.56 sshd-session
   3046 root      20   0       0      0      0 I   0.2   0.0   0:00.25 kworker/u16:3-v3d_render
   3290 root      20   0       0      0      0 I   0.2   0.0   0:00.21 kworker/u16:2-v3d_render
   3514 glitchb+  20   0 2541616 314064  93376 S   0.2  31.0   0:00.02 python
      1 root      20   0   25952  13952  10096 S   0.0   1.4   0:03.26 systemd
      2 root      20   0       0      0      0 S   0.0   0.0   0:00.00 kthreadd
whole-system top, second snapshot (header and first 15 processes):
top - 15:32:58 up  1:09,  2 users,  load average: 1.06, 1.01, 0.89
Tasks: 151 total,   2 running, 149 sleeping,   0 stopped,   0 zombie
%Cpu(s): 37.3 us,  1.7 sy,  0.1 ni, 60.2 id,  0.0 wa,  0.0 hi,  0.7 si,  0.0 st 
MiB Mem :    988.5 total,    165.0 free,    489.3 used,    441.9 buff/cache     
MiB Swap:    988.0 total,    966.0 free,     22.0 used.    499.2 avail Mem 

    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND
   3507 glitchb+  20   0 2541616 315232  93376 R 148.5  31.1   1:04.98 python
   1582 root       0 -20       0      0      0 I   2.2   0.0   0:27.32 kworker/u17:3-uvcvideo
   1562 root       0 -20       0      0      0 I   1.6   0.0   0:21.04 kworker/u17:1-uvcvideo
   2229 root       0 -20       0      0      0 I   1.0   0.0   0:17.76 kworker/u17:5-uvcvideo
   3149 root       0 -20       0      0      0 I   1.0   0.0   0:05.04 kworker/u17:2-uvcvideo
     15 root      20   0       0      0      0 S   0.2   0.0   0:00.41 ksoftirqd/0
     16 root      20   0       0      0      0 I   0.2   0.0   0:02.54 rcu_preempt
    464 root      20   0       0      0      0 S   0.2   0.0   0:00.98 brcmf_wdog/mmc1:0001:1
   3046 root      20   0       0      0      0 I   0.2   0.0   0:00.26 kworker/u16:3-v3d_bin
   3290 root      20   0       0      0      0 I   0.2   0.0   0:00.22 kworker/u16:2-events_unbound
      1 root      20   0   25952  13952  10096 S   0.0   1.4   0:03.26 systemd
      2 root      20   0       0      0      0 S   0.0   0.0   0:00.00 kthreadd
      3 root      20   0       0      0      0 S   0.0   0.0   0:00.00 pool_workqueue_release
      4 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-rcu_gp
      5 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-sync_wq
vcgencmd samples (three each):
sample 1 get_throttled: throttled=0x0
sample 1 measure_clock arm: frequency(0)=2400023808
sample 1 measure_temp: temp=63.7'C
sample 2 get_throttled: throttled=0x0
sample 2 measure_clock arm: frequency(0)=2400020480
sample 2 measure_temp: temp=63.7'C
sample 3 get_throttled: throttled=0x0
sample 3 measure_clock arm: frequency(0)=2400030464
sample 3 measure_temp: temp=63.1'C
kernel under-voltage/throttling check: no matching lines found
run 3 idle: {'fps': 14.971283370155723, 'frame_id_advanced': True, 'rss': 325.17, 'temp': 58.2, 'elapsed': 60.00407838821411}
=== RUN 3/3 IDLE diagnostics [disp2-p1-after] ===
top -H, second snapshot (first 25 lines):
top - 15:34:35 up  1:10,  2 users,  load average: 1.42, 1.18, 0.97
Threads: 183 total,   2 running, 181 sleeping,   0 stopped,   0 zombie
%Cpu(s): 12.9 us,  1.6 sy,  0.0 ni, 85.0 id,  0.0 wa,  0.0 hi,  0.4 si,  0.0 st 
MiB Mem :    988.5 total,    140.8 free,    513.4 used,    441.9 buff/cache     
MiB Swap:    988.0 total,    966.0 free,     22.0 used.    475.1 avail Mem 

    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND
   3507 glitchb+  20   0 2541616 332912  93376 S  41.8  32.9   1:22.37 python
   3519 glitchb+  20   0 2541616 332912  93376 R   6.6  32.9   1:40.07 python
   2229 root       0 -20       0      0      0 I   2.0   0.0   0:18.69 kworker/u17:5-uvcvideo
   3520 glitchb+  20   0 2541616 332912  93376 S   1.8  32.9   0:04.28 python
   1582 root       0 -20       0      0      0 I   1.6   0.0   0:28.10 kworker/u17:3-uvcvideo
   3532 glitchb+  20   0 2541616 332912  93376 S   1.0  32.9   0:02.20 python
   3390 root       0 -20       0      0      0 I   0.8   0.0   0:02.96 kworker/u17:4-uvcvideo
   3538 glitchb+  20   0 2541616 332912  93376 S   0.8  32.9   0:01.25 SDLAudioP2
   3537 glitchb+  39  19 2541616 332912  93376 S   0.4  32.9   0:00.63 SDLHotplugALSA
      1 root      20   0   25952  13952  10096 S   0.2   1.4   0:03.30 systemd
     94 root     -51   0       0      0      0 S   0.2   0.0   0:00.50 irq/161-mmc1
    736 root      20   0  343056  15584  13600 S   0.2   1.5   0:00.07 gmain
   1244 glitchb+  20   0   22288   7968   5120 S   0.2   0.8   0:00.57 sshd-session
   3149 root       0 -20       0      0      0 I   0.2   0.0   0:06.16 kworker/u17:2-uvcvideo
   3531 glitchb+  20   0 2541616 332912  93376 S   0.2  32.9   0:00.04 python
   3602 root      20   0       0      0      0 I   0.2   0.0   0:00.05 kworker/0:2-events
      2 root      20   0       0      0      0 S   0.0   0.0   0:00.00 kthreadd
      3 root      20   0       0      0      0 S   0.0   0.0   0:00.00 pool_workqueue_release
whole-system top, second snapshot (header and first 15 processes):
top - 15:34:40 up  1:10,  2 users,  load average: 1.31, 1.16, 0.96
Tasks: 151 total,   1 running, 150 sleeping,   0 stopped,   0 zombie
%Cpu(s): 12.7 us,  1.1 sy,  0.1 ni, 85.8 id,  0.0 wa,  0.0 hi,  0.3 si,  0.0 st 
MiB Mem :    988.5 total,    144.4 free,    509.8 used,    441.9 buff/cache     
MiB Swap:    988.0 total,    966.0 free,     22.0 used.    478.7 avail Mem 

    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND
   3507 glitchb+  20   0 2541616 332928  93376 S  52.1  32.9   3:14.70 python
   1582 root       0 -20       0      0      0 I   2.0   0.0   0:28.20 kworker/u17:3-uvcvideo
   3149 root       0 -20       0      0      0 I   1.4   0.0   0:06.24 kworker/u17:2-uvcvideo
   3390 root       0 -20       0      0      0 I   0.6   0.0   0:02.99 kworker/u17:4-uvcvideo
   2229 root       0 -20       0      0      0 I   0.4   0.0   0:18.71 kworker/u17:5-uvcvideo
     16 root      20   0       0      0      0 I   0.2   0.0   0:02.68 rcu_preempt
   2628 root      20   0       0      0      0 I   0.2   0.0   0:01.07 kworker/u16:1-v3d_render
   3046 root      20   0       0      0      0 I   0.2   0.0   0:00.37 kworker/u16:3-v3d_bin
      1 root      20   0   25952  13952  10096 S   0.0   1.4   0:03.30 systemd
      2 root      20   0       0      0      0 S   0.0   0.0   0:00.00 kthreadd
      3 root      20   0       0      0      0 S   0.0   0.0   0:00.00 pool_workqueue_release
      4 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-rcu_gp
      5 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-sync_wq
      6 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-kvfree_rcu_reclaim
      7 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-slub_flushwq
vcgencmd samples (three each):
sample 1 get_throttled: throttled=0x0
sample 1 measure_clock arm: frequency(0)=1900022784
sample 1 measure_temp: temp=59.8'C
sample 2 get_throttled: throttled=0x0
sample 2 measure_clock arm: frequency(0)=1900022784
sample 2 measure_temp: temp=59.3'C
sample 3 get_throttled: throttled=0x0
sample 3 measure_clock arm: frequency(0)=1900029440
sample 3 measure_temp: temp=60.4'C
kernel under-voltage/throttling check: no matching lines found
memory_rss_mb after captures: {3: 332.3, 6: 332.3, 10: 332.3}
max fps: PASS; median=8.42, reference=8.36
max rss: PASS; median=317.38, reference=323.09
max temp: PASS; median=63.70, reference=63.10
idle fps: PASS; median=14.97, reference=14.95
idle rss: PASS; median=318.48, reference=326.61
idle temp: PASS; median=58.20, reference=58.20
median readings: {'max': {'fps': 8.419164331637507, 'rss': 317.38, 'temp': 63.7}, 'idle': {'fps': 14.971283370155723, 'rss': 318.48, 'temp': 58.2}}
```

## Pi results — P1R BEFORE (owner-supplied; original output)

- **Stage:** `DISP2`
- **Timestamp:** 2026-12-13 16:47:39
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

## Pi results — P1R BEFORE T6 (owner-supplied; original output)

- **Stage:** `DISP2`
- **Timestamp:** 2026-12-13 17:07:26
- **Mode:** pi
- **`tuning.py` hash:** `275a7e187eeade13`

| Check | Result |
|---|---|
| T6 live | PASS |

**Thresholds used:**
- D27 (Plan 12.5), median of 3 runs: FPS >= 90% of reference, RSS <= +10 MB, temperature <= +3 C for max and idle

### `tools/baseline.py pi-check --live --runs 3`
```
Service control: the tool does not start or stop the service.
run 1 max: {'fps': 9.169369911720317, 'frame_id_advanced': True, 'rss': 313.25, 'temp': 63.1, 'elapsed': 60.00292420387268}
run 1 idle: {'fps': 14.954604310398015, 'frame_id_advanced': True, 'rss': 311.72, 'temp': 58.2, 'elapsed': 60.004982709884644}
run 2 max: {'fps': 8.426545005049274, 'frame_id_advanced': True, 'rss': 315.3, 'temp': 64.2, 'elapsed': 60.00279784202576}
run 2 idle: {'fps': 14.97115923564894, 'frame_id_advanced': True, 'rss': 315.73, 'temp': 58.2, 'elapsed': 60.00183963775635}
run 3 max: {'fps': 9.619571938376332, 'frame_id_advanced': True, 'rss': 328.56, 'temp': 62.0, 'elapsed': 60.003211975097656}
run 3 idle: {'fps': 14.954491381705974, 'frame_id_advanced': True, 'rss': 328.77, 'temp': 58.2, 'elapsed': 60.00197100639343}
memory_rss_mb after captures: {3: 363.91, 6: 363.91, 10: 363.91}
max fps: PASS; median=9.17, reference=8.36
max rss: PASS; median=315.30, reference=323.09
max temp: PASS; median=63.10, reference=63.10
idle fps: PASS; median=14.95, reference=14.95
idle rss: PASS; median=315.73, reference=326.61
idle temp: PASS; median=58.20, reference=58.20
median readings: {'max': {'fps': 9.169369911720317, 'rss': 315.3, 'temp': 63.1}, 'idle': {'fps': 14.954604310398015, 'rss': 315.73, 'temp': 58.2}}
```

## Pi results — P1R BEFORE T6 (owner-supplied; original output)

- **Stage:** `DISP2`
- **Timestamp:** 2026-12-13 17:19:21
- **Mode:** pi
- **`tuning.py` hash:** `275a7e187eeade13`

| Check | Result |
|---|---|
| T6 live | PASS |

**Thresholds used:**
- D27 (Plan 12.5), median of 3 runs: FPS >= 90% of reference, RSS <= +10 MB, temperature <= +3 C for max and idle

### `tools/baseline.py pi-check --live --runs 3`
```
Service control: the tool does not start or stop the service.
run 1 max: {'fps': 7.935721129875964, 'frame_id_advanced': True, 'rss': 367.8, 'temp': 65.3, 'elapsed': 60.00322820377368}
run 1 idle: {'fps': 14.971381798500163, 'frame_id_advanced': True, 'rss': 372.69, 'temp': 59.3, 'elapsed': 60.003278255462646}
run 2 max: {'fps': 8.30267943585071, 'frame_id_advanced': True, 'rss': 310.17, 'temp': 62.6, 'elapsed': 60.002869606018066}
run 2 idle: {'fps': 14.954610430468817, 'frame_id_advanced': True, 'rss': 318.28, 'temp': 58.2, 'elapsed': 60.002089738845825}
run 3 max: {'fps': 8.269437174226724, 'frame_id_advanced': True, 'rss': 319.55, 'temp': 63.7, 'elapsed': 60.00212478637695}
run 3 idle: {'fps': 14.954648075210208, 'frame_id_advanced': True, 'rss': 320.06, 'temp': 59.3, 'elapsed': 60.002068281173706}
memory_rss_mb after captures: {3: 320.06, 6: 320.06, 10: 320.06}
max fps: PASS; median=8.27, reference=8.36
max rss: PASS; median=319.55, reference=323.09
max temp: PASS; median=63.70, reference=63.10
idle fps: PASS; median=14.95, reference=14.95
idle rss: PASS; median=320.06, reference=326.61
idle temp: PASS; median=59.30, reference=58.20
median readings: {'max': {'fps': 8.269437174226724, 'rss': 319.55, 'temp': 63.7}, 'idle': {'fps': 14.954648075210208, 'rss': 320.06, 'temp': 59.3}}
```

## Pi results (sandbox)

- **Stage:** `DISP2`
- **Timestamp:** 2026-12-13 18:06:59
- **Mode:** sandbox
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
### `/Users/gelerli/Desktop/glitch-booth-git/venv/bin/python -X importtime -c "..."`
```
GB_SYS_MODULES_ORDER=["config", "config.paths", "telemetry", "ops", "ops.logging_setup", "config.env", "config.settings", "tuning", "state", "core", "core.effects", "core.scale", "core.effects.ascii_matrix", "ops.notice", "ops.fsutil", "core.effects.crt", "core.noise", "core.effects.bitwise_databend", "core.effects.block_shuffle", "core.effects.chroma_bleed", "core.effects.chroma_shift", "core.effects.contour_ripple", "core.effects.data_mosh", "core.effects.fisheye", "core.effects.jpeg_crush", "core.effects.melt", "core.effects.moire_overlay", "core.effects.packet_corruption", "core.effects.pixellation", "core.palettes", "core.effects.posterize", "core.effects.scanline_ridge", "core.effects.signal_drift", "core.effects.slice_glitch", "core.effects.vertical_roll", "core.pipeline", "server"]
disabled effects: []
legacy -X importtime order (diagnostic only): config, config.paths, telemetry, ops, ops.logging_setup, config.env, config.settings, tuning, state, core, core.effects, core.scale, core.effects.ascii_matrix, ops.notice, ops.fsutil, core.effects.crt, core.noise, core.palettes, core.pipeline, server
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

- **Stage:** `DISP2`
- **Timestamp:** 2026-12-13 18:15:33
- **Mode:** sandbox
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
### `/Users/gelerli/Desktop/glitch-booth-git/venv/bin/python -X importtime -c "..."`
```
GB_SYS_MODULES_ORDER=["config", "config.paths", "telemetry", "ops", "ops.logging_setup", "config.env", "config.settings", "tuning", "state", "core", "core.effects", "core.scale", "core.effects.ascii_matrix", "ops.notice", "ops.fsutil", "core.effects.crt", "core.noise", "core.effects.bitwise_databend", "core.effects.block_shuffle", "core.effects.chroma_bleed", "core.effects.chroma_shift", "core.effects.contour_ripple", "core.effects.data_mosh", "core.effects.fisheye", "core.effects.jpeg_crush", "core.effects.melt", "core.effects.moire_overlay", "core.effects.packet_corruption", "core.effects.pixellation", "core.palettes", "core.effects.posterize", "core.effects.scanline_ridge", "core.effects.signal_drift", "core.effects.slice_glitch", "core.effects.vertical_roll", "core.pipeline", "server"]
disabled effects: []
legacy -X importtime order (diagnostic only): config, config.paths, telemetry, ops, ops.logging_setup, config.env, config.settings, tuning, state, core, core.effects, core.scale, core.effects.ascii_matrix, ops.notice, ops.fsutil, core.effects.crt, core.noise, core.palettes, core.pipeline, server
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

## Pi results

- **Stage:** `DISP2`
- **Timestamp:** 2026-12-13 18:30:21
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

## Pi results

- **Stage:** `DISP2`
- **Timestamp:** 2026-12-13 18:48:06
- **Mode:** pi
- **`tuning.py` hash:** `275a7e187eeade13`

| Check | Result |
|---|---|
| T6 live | PASS |

**Thresholds used:**
- D27 (Plan 12.5), median of 3 runs: FPS >= 90% of reference, RSS <= +10 MB, temperature <= +3 C for max and idle

### `tools/baseline.py pi-check --live --runs 3`
```
Service control: the tool does not start or stop the service.
run 1 max: {'fps': 8.85272812694084, 'frame_id_advanced': True, 'rss': 317.3, 'temp': 62.6, 'elapsed': 60.008819341659546}
run 1 idle: {'fps': 14.971227729554165, 'frame_id_advanced': True, 'rss': 320.58, 'temp': 57.6, 'elapsed': 60.001612424850464}
run 2 max: {'fps': 8.802738396250515, 'frame_id_advanced': True, 'rss': 312.22, 'temp': 62.0, 'elapsed': 60.00240468978882}
run 2 idle: {'fps': 14.97123814353904, 'frame_id_advanced': True, 'rss': 312.66, 'temp': 56.5, 'elapsed': 60.00311899185181}
run 3 max: {'fps': 8.919396731422058, 'frame_id_advanced': True, 'rss': 317.67, 'temp': 64.2, 'elapsed': 60.00312423706055}
run 3 idle: {'fps': 14.98781720313068, 'frame_id_advanced': True, 'rss': 313.08, 'temp': 57.6, 'elapsed': 60.00251007080078}
memory_rss_mb after captures: {3: 345.98, 6: 345.98, 10: 348.23}
max fps: PASS; median=8.85, reference=8.36
max rss: PASS; median=317.30, reference=323.09
max temp: PASS; median=62.60, reference=63.10
idle fps: PASS; median=14.97, reference=14.95
idle rss: PASS; median=313.08, reference=326.61
idle temp: PASS; median=57.60, reference=58.20
median readings: {'max': {'fps': 8.85272812694084, 'rss': 317.3, 'temp': 62.6}, 'idle': {'fps': 14.97123814353904, 'rss': 313.08, 'temp': 57.6}}
```

## Pi results (sandbox)

- **Stage:** `DISP2`
- **Timestamp:** 2026-12-13 18:56:32
- **Mode:** sandbox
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
### `/Users/gelerli/Desktop/glitch-booth-git/venv/bin/python -X importtime -c "..."`
```
GB_SYS_MODULES_ORDER=["config", "config.paths", "telemetry", "ops", "ops.logging_setup", "config.env", "config.settings", "tuning", "state", "core", "core.effects", "core.scale", "core.effects.ascii_matrix", "ops.notice", "ops.fsutil", "core.effects.crt", "core.noise", "core.effects.bitwise_databend", "core.effects.block_shuffle", "core.effects.chroma_bleed", "core.effects.chroma_shift", "core.effects.contour_ripple", "core.effects.data_mosh", "core.effects.fisheye", "core.effects.jpeg_crush", "core.effects.melt", "core.effects.moire_overlay", "core.effects.packet_corruption", "core.effects.pixellation", "core.palettes", "core.effects.posterize", "core.effects.scanline_ridge", "core.effects.signal_drift", "core.effects.slice_glitch", "core.effects.vertical_roll", "core.pipeline", "server"]
disabled effects: []
legacy -X importtime order (diagnostic only): config, config.paths, telemetry, ops, ops.logging_setup, config.env, config.settings, tuning, state, core, core.effects, core.scale, core.effects.ascii_matrix, ops.notice, ops.fsutil, core.effects.crt, core.noise, core.palettes, core.pipeline, server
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

## Pi results

- **Stage:** `DISP2`
- **Timestamp:** 2026-12-13 18:59:43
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
