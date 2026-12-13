# DISP2: the display draws only what changed (stage file)

This is the **single record of the DISP2 round**. It lives in `docs/stages/DISP2.md`, is tracked in git and travels with the code. Everything about the round is appended here: proposal, owner commands, tool results, recordings (as tables), review, acceptance. No other file is created for this round (the probe script in section 2.9 lives only in `/tmp` on the Pi).

Status: **PROPOSAL, phase 0 (measurement) ready for `APPROVED DISP2 P0`.** Phases 1 and 2 are a design for review; their exact diffs are added to section 2 after the phase 0 results and need their own approval. No project file has been changed.
Drafted: 11 Dec 2026 by the planning chat acting as the author session. **Template note:** AGENTS.md rule 14 names the owners of sections 1 to 6 and 8; I have not seen plan 13.7, so the headings below are my reading of rule 14. If 13.7 words them differently, only the headings change.

## Baton: who writes what (AGENTS.md rule 14)

| Section | Owner | State |
|---|---|---|
| 1 Stage brief | author (agent) | written |
| 2 Proposal | author (agent) | written for phase 0; phases 1 and 2 are designs |
| 3 Owner commands | author (agent) | written |
| 4 Report | author (agent) | **empty until the phase 0 results are in section 6** |
| 5 Sandbox results (MacBook) | tool (`tools/baseline.py pi-check DISP2 --sandbox`) | none for phase 0 (no code changes) |
| 6 Pi results | tool or the owner's append commands (Pi); appended at the end of the file under `## Pi results` headings | **empty: the owner runs section 3** |
| 7 Review | reviewer session (appends only) | empty |
| 8 Acceptance | draft by author, acceptance by the owner | draft at the end |

**Rules for this file:** never edit a section that belongs to the other machine or to the owner. The baton passes by the owner's push and pull. If the file arrives with conflict markers, stop, keep both sides and tell the owner.

---

## 1. Stage brief

```
STAGE BRIEF DISP2   plan v2.4 + section 16 (D70 to D75)   base: dev after DISP1 (merged 10 Dec 2026)
Round: the display does not redraw, turn and send to the screen what has not changed.
  Phase 0: measure on the Pi what a partial screen update and a gallery tick really cost (throwaway probe, nothing committed).
  Phase 1: retained canvas, redraw only changed regions, turn only changed rectangles, whole flip   (design; exact diff after phase 0)
  Phase 2: partial screen updates instead of the whole flip                                         (design; exact diff after phase 0)
Goal (one sentence): lower the display's cost per tick from 15 to 19 ms to about 6 to 7.5 ms (phase 1) and about 2.5 to 3.5 ms (phase 2)
  without changing a single pixel of the screen.
Files the agent may change after approval: phase 0: none. Phases 1 and 2: pygame_display.py only.
Files it must not touch: server.py, state.py, tuning.py, core/*, tools/* (the harness of phase 1 may extend tools/baseline.py only if the proposal says so and the owner approves), docs other than docs/stages/DISP2.md.
Names read from server: the 38 manifest entries must not change (tools/proof.py facade before and after).
Decisions already made: tick target 30 and the time-based ticker (DISP1); only the live path is optimised; the review screen keeps the full redraw.
Open decisions: section 2.10 (each has a recommended default).
Tests and pass rule: phase 0: none to pass, the results are the deliverable. Phases 1 and 2: T1, T2, T4 (digest identical), T11, proof.py facade, screen identity (section 2.8), live reading.
Stop rule: anything outside the files above, a new read from server, or a result that contradicts section 2.7 is stopped and reported, not worked around.
Approval phrases: APPROVED DISP2 P0 (now), APPROVED DISP2 P1, APPROVED DISP2 P2 (later, after their exact diffs are in section 2).
```

---

## 2. Proposal

### 2.1 Plain-language summary
1. The display thread still uses 41 percent of a core at idle and 54 percent at max, after DISP1.
2. Each screen tick costs 15 to 19 ms because it repaints, turns for the monitor and sends the whole screen, although most of it does not change.
3. One part changes on every tick: the photo gallery under the video. It moves 1.8 pixels per tick and is a fixed 13 percent of the screen.
4. The gallery makes the whole-screen send the floor of the cost, so partial screen updates are where most of the gain is.
5. Phase 0 is a measurement only: a throwaway script, run on the Pi with the booth stopped, times each step on the real driver and shows whether partial updates work.
6. Nothing in the repository changes in phase 0 except this file.
7. The gallery photos are chosen at random on every start, so every screen comparison is made repeatable (same seed, ticker frozen) or ignores the gallery.
8. Phases 1 and 2 change one file and must leave the screen pixel-identical; this is proven tick by tick in a sandbox harness and on the real surface on the Pi.
9. Memory stays flat: only the turned form of the gallery photos is kept.
10. Rollback: nothing to undo in phase 0 but starting the booth; phases 1 and 2 are one git revert each.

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

### 2.5 Phases 1 and 2: design for review (exact diffs are added here after phase 0)
**Principles.** The screen stays identical in every mode (portrait canvas 768x1365, clockwise quarter turn). Only the live path is optimised. No new reads from `server` (facade 38/38). A region is repainted completely whenever its signature changes; the whole screen is repainted on the first tick, every mode change and (optionally) every 10 seconds.

| Region | Contents | Changes when | Treatment |
|---|---|---|---|
| **Gallery band** (canvas y 576 to 755, full width) | the photo ribbon | **every tick** | Always redrawn; cleared first; drawn **straight on the screen** from photos turned once at load; never on the canvas |
| Video window (64,64 to 704,544) | video, border, QR guide, countdown digit, flash, PRINTING, notice | a new camera picture or an overlay change | Redrawn on change, turned, blitted |
| Header | title, ONLINE/OFFLINE | network state | on change |
| Status marks | PRINTS, UPLOADS | the two switches | on change |
| Knob rows (6) | label, value, glow | per row: value, colour state, glow, effect-off warning | on change |
| Instructions | divider and lines | never | once |

**Mapping.** A canvas rectangle (x, y, w, h) lands at **(1365 - y - h, x, h, w)** on the turned screen; the band lands at (609, 0, 180, 768).
**Gallery.** At load each photo is scaled as today and turned once (180x240); only the turned form is kept. Each tick: clear the band rectangle on the screen, blit the 4 or 5 turned photos at `(609, x_k)`. The whole-repaint path draws the canvas without the band, turns and blits it, then draws the band on top (same pixels, nothing overlaps). The capture insertion turns the new photo once.

**Estimated cost per tick at 30 ticks per second** (estimates from the DISP0 profile, cost proportional to area; phase 0 replaces them with measurements; areas: canvas 1.05 Mpixel, video 29 percent, band 13 percent):

| ms per tick | Today | Phase 1 (whole flip) | Phase 2 (partial update) |
|---|---|---|---|
| Gallery band: clear + 4 or 5 blits | 0.3 | 0.35 | 0.35 |
| Gallery band: send to screen | in the flip | in the flip | about 0.7 |
| Video window on a new picture (a quarter to a half of the ticks) | in the whole rotation | 0.9 to 1.6 averaged | 1.3 to 2.4 averaged |
| Other regions (on change) | 2 to 3 | about 0.1 | about 0.1 |
| Whole fill + rotation + blit | 8 to 9.4 | none | none |
| Whole-screen `flip` | 4.5 to 5.4 | 4.5 to 5.4 (paid every tick) | none |
| **Total** | **15 to 19** | **about 6 to 7.5** | **about 2.5 to 3.5** |
| Display thread at 30 ticks per second | 41 % idle, 54 % max | about 18 to 26 % | about 7 to 11 % |

The frame rate at max knobs should approach the governor's 10 fps ceiling (tick 15, with the display at 29 percent, gave 9.25 fps).

### 2.6 Verification plan
| Phase | Check | Pass rule |
|---|---|---|
| 0 | the probe's correctness lines (2.4, point 2) | all `True`; any `False` changes the design before code is written |
| 0 | the visual test | red; red with green; red with green and blue (the screen keeps its content) |
| 1, 2 | T1, T2, T4 (Pi digest identical), T11, `tools/proof.py` facade, undefined, loggers, imports-exist, cycles, side-effects, layering | PASS, facade unchanged at 38/38 |
| 1, 2 | screen identity (2.8) | identical on every compared tick and in the Pi screen dump |
| 1, 2 | live: `pi-check DISP2 --live --runs 3 --diag --label disp2-after` against its BEFORE | max fps at least 9.0, display thread CPU at idle at most 30 percent (phase 1) or 15 percent (phase 2), effect loop CPU at max at least 90 percent; idle fps at least 90 percent of reference; RSS within +10 MB; temperature advisory (D70) |

**Not run in phase 0:** every `pi-check` test (no code changes), the sandbox harness, the live reading. **Not run at all by the author:** anything on the Pi (the author has no Pi access); the real `pygame` calls of the probe are untested until the owner runs it.

### 2.7 Decision rules for phase 0 (how the numbers are used)
| Result | Decision |
|---|---|
| All correctness lines `True` | Required for phases 1 and 2. Any `False`: that route is dropped and the design changes first |
| Visual test: red, then red with green, then red with green and blue | The screen keeps its content: drawing only changed parts is safe. Otherwise phase 2 is dropped and phase 1 redesigned |
| Partial update of the gallery band costs **40 percent or less** of a whole `flip` | Phase 2 is worth doing (most of the benefit) |
| 40 to 70 percent | Phase 2 optional |
| 70 percent or more | Partial updates do not help; the floor is the flip and the choice is the number of band updates per second (tick rate or a lower band rate) |
| Real surface is 768x1365 instead of 1368x768 | The mapping above is re-derived before any code |

### 2.8 Screen-identity gates for phases 1 and 2 (rebuilt around the random gallery)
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
| R-1 | Stale pixels (ghosts) from a region whose signature misses an input | Harness compares every tick; optional full repaint every 10 s |
| R-2 | Old photo pixels remain in the gaps or at the band edges | Band cleared before every redraw; the probe's test starts from a dirty surface; harness covers it |
| R-3 | Photos clip differently at the screen edges than on the canvas | Probe test with photos cut at both edges; harness wrap scenario |
| R-4 | The screen does not keep its content between updates | Visual test; phase 2 dropped and phase 1 redesigned |
| R-5 | Partial updates do not save time | Phase 0 numbers; phase 1 still removes about 8 to 9 ms |
| R-6 | A comparison includes the random photos and gives a false result | Seeded selection and frozen position in every gate; the video window is the only masked area |
| R-7 | A second copy of the gallery costs 17 MB | Only the turned form is kept |
| R-8 | Phase 0 leaves the Pi screen blank | Section 3 ends with the service start; the probe prints the same reminder |

| ID | Question | Default |
|---|---|---|
| Q-1 | Approve phase 0 now | **Yes** (`APPROVED DISP2 P0`) |
| Q-2 | Full repaint every 10 seconds as a safety net | **Yes for the first release; remove it later if nothing shows** |
| Q-3 | Countdown, flash and PRINTING overlays belong to the video window region | **Yes** (same branch); the review screen keeps the full redraw |
| Q-4 | Keep the harness after the stage | **Yes, as a `tools/baseline.py` subcommand** (asks the owner's approval in the phase 1 proposal) |
| Q-5 | Update the gallery at a lower rate than the other regions if partial updates do not help | **Not unless phase 0 says so** (coarser ticker steps) |
| Q-6 | Flame graphs (`.svg`, 30 to 100 KB each) | **Stay outside the repo** (`~/disp2_*.svg` on the Pi); this file gets their file names, sizes and the summary tables, never the raw files |

---

## 3. Owner commands (copy-paste, in execution order)

**Where each command runs is written on its heading.** `Mac` = your MacBook in the repository folder; `Pi` = the booth, in `~/glitchbooth`. The stage file travels by push and pull; nobody else edits it while you do.

### Step 1: Mac: put this file in the repository and push it
```bash
cd /Users/gelerli/Desktop/glitch-booth-git
git switch dev && git pull --ff-only
cp ~/Downloads/DISP2.md docs/stages/DISP2.md      # adjust the source path to where you saved this file
git add docs/stages/DISP2.md
git commit -m "DISP2: stage file, proposal phase 0"
git push origin dev
```
Expected: `git push` ends with `dev -> dev`. If `git pull` reports conflicts, stop and tell the planning chat.

### Step 2: Mac: write the approval (only if you approve phase 0)
Reply in the chat (or in the agent session) with exactly: `APPROVED DISP2 P0`. Nothing else changes in the repository for phase 0.

### Step 3: Pi: pull, stop the booth, extract the probe
```bash
cd ~/glitchbooth
git switch dev && git pull --ff-only
git status -sb
sudo systemctl stop glitchbooth.service
sed -n '/^# BEGIN-PROBE/,/^# END-PROBE/p' docs/stages/DISP2.md > /tmp/disp2_probe.py
.venv/bin/python -m py_compile /tmp/disp2_probe.py && echo "probe extracted and compiles"
wc -l /tmp/disp2_probe.py
```
Expected: `git pull` fast-forwards and shows `docs/stages/DISP2.md`; `git status -sb` shows `## dev...origin/dev` with no modified files; the last two lines are `probe extracted and compiles` and a line count of about 190. If `py_compile` prints an error, paste it and stop (the booth stays stopped: run step 6 to start it again).

### Step 4: Pi: run the probe and keep its output
```bash
.venv/bin/python /tmp/disp2_probe.py 2>&1 | tee /tmp/disp2_probe_out.txt
```
**Look at the monitor during the last part** (three steps of about 3 seconds each) and note what you see: step 1 a red screen; step 2 a green rectangle on the red; step 3 a blue rectangle added while red and green stay.
Expected: it prints `--- what the program gets` (driver, surface size, window size), then `--- correctness` lines ending in `True`, then `--- timings` lines, then the visual test steps, then `done. Start the booth again:  sudo systemctl start glitchbooth.service`. If it stops with a traceback, the output file still holds it: continue with step 5 anyway and say so in the note.

### Step 5: Pi: append the results to section 6 of this file (the Pi writes section 6)
Edit the three observations (and the note) between the `EOF` lines before you run it.
```bash
cd ~/glitchbooth
{
  echo
  echo "## Pi results: phase 0 probe, $(date '+%Y-%m-%d %H:%M:%S') (appended by the owner on the Pi)"
  echo
  echo '```'
  cat /tmp/disp2_probe_out.txt
  echo '```'
  echo
  cat <<'EOF'
Visual test (owner): step 1 (red screen): <what I saw>
Visual test (owner): step 2 (green rectangle added by a partial update): <what I saw>
Visual test (owner): step 3 (blue rectangle added by a full flip, did red and green stay?): <what I saw>
Note: <anything else, for example an error or a blank screen>
EOF
} >> docs/stages/DISP2.md
tail -n 12 docs/stages/DISP2.md
```
Expected: the last lines show your three observations and the note. Like the blocks of `pi-check`, the block is appended at the **end of the file** under a heading that starts with `## Pi results`; that is how this file keeps the Pi's section 6 separate from the author's sections.

### Step 6: Pi: start the booth, commit and push the stage file back
```bash
sudo systemctl start glitchbooth.service
git add docs/stages/DISP2.md
git commit -m "DISP2: Pi results, phase 0 probe (section 6)"
git push origin dev
```
Expected: the screen shows the booth within a few seconds; `git push` ends with `dev -> dev`. If the Pi cannot push, copy the file to the Mac instead (`scp docs/stages/DISP2.md <mac>:...`) and commit it there; the rule is that only one machine writes at a time.

### Step 7: Mac: take the baton back
```bash
cd /Users/gelerli/Desktop/glitch-booth-git
git pull --ff-only
tail -n 40 docs/stages/DISP2.md
```
Expected: a `## Pi results: phase 0 probe` block with the probe output and your observations is at the end of the file. Tell the planning chat (or the author session) that section 6 is in; the author then writes section 4 and, if the numbers allow, adds the exact diffs of phases 1 and 2 to section 2.

---

## 4. Report
*(Author. Empty until the phase 0 results are in section 6. It will contain: the surface the booth gets; the correctness results; the timing table with the measured cost of each step and each gallery tick variant against the estimates in 2.5; the partial-update ratio; the visual test result; the decision according to 2.7; and the exact diffs for phases 1 and 2 with their owner commands.)*

## 5. Sandbox results (MacBook)
*(Tool-written by `tools/baseline.py pi-check DISP2 --sandbox`. None for phase 0: no code changes. Phase 1 and 2 results are appended here.)*

## 6. Pi results
*(Tool-written or appended by the owner's commands on the Pi. Never edited by the author. The blocks are appended at the end of this file, each under a heading that starts with `## Pi results`, exactly as `pi-check` does; none exist yet.)*

## 7. Review
*(Reviewer session only appends here.)*

## 8. Acceptance
*(Draft by the author after phase 2: the record row for `docs/BASELINE.md`, the plan sections made stale, suggested AGENTS.md changes. The acceptance itself is written by the owner.)*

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
