# Glitch Booth Baseline References

Recorded in **Task 0** on unmodified `dev` (`8f593a74845a5297d022eac18093816ea0bd8f7e`).

- **Current `tuning.py` SHA-256 (first 16 hex):** `275a7e187eeade13` (updated at CostRecal; Task 0 original was `115a11711d039cdb`, 1,337 lines)

---

## Sandbox References (MacBook, Plan P3)

Compare sandbox runs **only against sandbox runs** on the same machine before and after a stage.

- **Platform:** `macOS-27.2.1-arm64-arm-64bit-Mach-O`
- **Python:** `3.14.6`
- **NumPy:** `2.4.4`
- **OpenCV (`cv2`):** `4.13.0`

| Check                               | Output (verified identical across 2 separate processes)  | Notes                                                                                                                                                                                                            |
| ----------------------------------- | -------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `tools/baseline.py digest`          | `frames 275 pixel digest d84ed20a07e6e5b9f6b05560`       | Does **not** equal Pi digest `26e04a98e011eb3979c89bfd` (expected per Plan P3). `disabled effects: []`, labels `['ASCII Matrix', 'Signal Drift', 'Posterize', 'Scanline Ridge', 'Pixel Damage', 'Chroma Shift']` |
| `tools/baseline.py ledger`          | `ledger vectors 60 digest 0c768d564d82eac4623d2586`      | 11 digest scenes + 49 vectors from `random.Random(2026)` (updated at CostRecal; Task 0 original was `3e516be3cf6de7e3f31cae00`) |
| `tools/baseline.py ledger --warmup` | `warmup frames 12 pixel digest 52085fa024a839a02323b545` | 12 frames at all knobs 1023                                                                                                                                                                                      |

---

## Static Checks

`tools/proof.py` also checks project imports, module-import cycles, literal
logger names, and module-level import side effects. Known logger-name
exceptions are the intentional root `glitchbooth` logger in
`ops/logging_setup.py` and `glitchbooth.display` in `pygame_display.py`.
`side-effects core` has no exceptions: it checks only statements that run at
module import. The `ASCII font loaded.` log is inside `init_ascii_tiles()` and
comes from the `server.py` start-up call, not from importing
`core/effects/ascii_matrix.py`.

---

## Pi Reference Values (Plan 12.2, 22 Nov 2026)

| Item                          | Reference                                                                                                                                                                         |
| ----------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Pixel digest** (script C)   | `frames 275 pixel digest 26e04a98e011eb3979c89bfd`, `disabled effects: []`                                                                                                        |
| **Realistic scene digest** (`--scene real`) | `frames 275 pixel digest 59ec3628338bb6a400cbebd5`, `scene: real` (OPT0, 16 Dec 2026)                                                                               |
| **Knob labels**               | `['ASCII Matrix', 'Signal Drift', 'Posterize', 'Scanline Ridge', 'Pixel Damage', 'Chroma Shift']`                                                                                 |
| **Boot lines**                | `[CONFIG] Glitch Booth beta 04`, `mode=EVENT MODE (testfest) ...`, `Restored 1329 historical captures`, `ASCII font loaded`, the two CRT lines; no `WARNING`, `ERROR`, `CRITICAL` |
| **Whole pipeline (script B)** | all knobs 1023: mean 86.57 ms (p95 87.70, max 94.37), at most 11.6 fps; all 512: mean 56.27 ms; all 0: mean 0.73 ms. Sum of single effects at max + CRT + moire: 75.27 ms         |
| **Live reading (script A)**   | OPT0 accepted Pi reference (16 Dec 2026): max 8.99 fps, 313.12 MB RSS, 64.2 C; idle 14.97 fps, 324.44 MB RSS, 58.2 C (DISP1 was 8.36 / 14.95; E1 was 5.50 / 14.90).              |

Per-effect timing on Pi (milliseconds per call, 80 frames, effect code only):

| effect            | knob | mean  | p95   | max   | mean at 512 |
| ----------------- | ---- | ----- | ----- | ----- | ----------- |
| scanline_ridge    | 3    | 13.06 | 13.12 | 13.25 | 20.11       |
| pixellation       | 4    | 0.62  | 0.62  | 0.63  | 0.63        |
| vertical_roll     | 1    | 0.08  | 0.08  | 0.09  | 0.00        |
| signal_drift      | 1    | 1.44  | 1.46  | 1.48  | 1.40        |
| fisheye           | 1    | 8.01  | 8.06  | 8.15  | 0.00        |
| contour_ripple    | 1    | 5.32  | 5.37  | 5.41  | 0.00        |
| melt              | 4    | 16.06 | 16.43 | 16.66 | 2.96        |
| data_mosh         | 4    | 0.22  | 0.24  | 0.25  | 0.21        |
| packet_corruption | 5    | 1.36  | 2.24  | 2.27  | 0.64        |
| block_shuffle     | 5    | 0.22  | 0.54  | 1.03  | 0.00        |
| ascii_matrix      | 0    | 7.59  | 7.74  | 7.89  | 7.49        |
| bitwise_databend  | 5    | 2.59  | 2.62  | 2.70  | 0.00        |
| posterize         | 2    | 8.29  | 8.41  | 8.57  | 8.18        |
| chroma_bleed      | 5    | 7.05  | 7.66  | 7.69  | 0.00        |
| chroma_shift      | 5    | 2.62  | 2.66  | 2.69  | 2.56        |
| slice_glitch      | 5    | 0.03  | 0.08  | 0.10  | 0.01        |
| crt overlay       | -    | 0.70  | 0.72  | 0.73  |             |
| moire overlay     | -    | 0.00  | 0.00  | 0.00  |             |

owner's note: the timing references are still the 22 Nov values, deliberately (D69), and the effects are faster now (see the OPT1 and ENV1 rows).

---

## Record Table (Plan 12.9)

| Item | Date | Tag / commit | `tuning.py` hash | Pixel digest | Effects sum / whole pipeline at max (ms) | FPS at max / idle | RSS / temperature at max | Notes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| after effects merge, F3, F2 | 22 Nov 2026 | `dev` | `115a11711d039cdb` | `26e04a98e011eb3979c89bfd` | 75.27 / 86.57 | to be taken | to be taken | baseline of this plan; hashes of 26 Nov verified from your files: `server.py` `4b24b9df360ad71a`, `state.py` `e27b5e0586207e8b`, `pygame_display.py` `d0eede399ea8c3f1`, `core/pipeline.py` `efd59a520a6ec37d` |
| E1 accepted | 1 Dec 2026 | `E1` | `e5beba032cba099a` | `26e04a98e011eb3979c89bfd` | 76.01 / 87.39 | 5.50 / 14.90 | 331.14 MB / 62.0 C | accepted E1 Pi record |
| CostRecal accepted | 6 Dec 2026 | not supplied | `275a7e187eeade13` | `26e04a98e011eb3979c89bfd` | 75.49 / 87.11\* | 5.55\* / 14.90 | 325.66 MB / 63.10 C | \*Midpoint of two supplied T5 runs; max FPS median was marked PASS but includes one 0.0 FPS/no-frame-advance sample. Repeat max with preview confirmed. New ledger `0c768d564d82eac4623d2586`; Pi warm-up `ba3557c4f70739fcfbb01e30`; the owner has since updated the sandbox and Pi ledger references to this digest. |
| OPT1 accepted | 8 Dec 2026 | `dev` (`ba5ab14`) | `275a7e187eeade13` | `26e04a98e011eb3979c89bfd` | 71.93 / 83.80 (same-day before 75.64 / 87.06) | 5.80 / 14.90 | 323.69 MB / 63.7 C | A1, A3, A4 (A5 dropped): ASCII Matrix 7.65 to 7.29, Chroma Bleed 7.05 to 4.59, Bitwise Databend 2.78 to 1.88 ms |
| ENV1 accepted | 8 Dec 2026 | `ENV1` | `275a7e187eeade13` | `26e04a98e011eb3979c89bfd` | 72.19 / 83.29 (BEFORE 71.40 / 82.92) | 5.83 / 14.90 | 328.30 MB / 62.6 C | One OpenCV (headless 5.0.0.93) and one pygame (pygame-ce 2.5.8). T5 per-effect miss on `packet_corruption` (2.11 and 1.97 ms against 1.86) accepted by the owner: the effect uses unseeded random numbers in `timing` |
| E2 accepted | 7 Dec 2026 | `dev` (applied 7 Dec; `docs/stages/E2.md`) | `275a7e187eeade13` | `26e04a98e011eb3979c89bfd` | not measured in this stage (effect code unchanged) | not measured in this stage | not measured in this stage | Failure isolation around effect-module imports (`core/pipeline.py`, `server.py`). Pi offline T1, T2, T4 (`26e04a98e011eb3979c89bfd`), T11 (`0c768d564d82eac4623d2586` / warmup `ba3557c4f70739fcfbb01e30`) PASS; owner T8 clear. |
| PERF-E6 / DISP0 | 9 Dec 2026 | none (measurement only) | `275a7e187eeade13` | `26e04a98e011eb3979c89bfd` | not measured (display experiment) | tick 60: 5.56 / 14.92; tick 30: 7.95 / 14.95; tick 15: 9.25 / 14.98 | not recorded in table | Display tick experiment (`docs/stages/PERF-E6.md`) and tick profile (`docs/stages/DISP0.md`): one display tick costs 15–19 ms (~70% full-canvas rotation 6.5–7.6 ms + flip 4.5–5.4 ms); confirmed display rate limited the effect loop and led to DISP1/DISP2. |
| DISP1 accepted | 10 Dec 2026 | `DISP1` (merge commit: `git log --oneline -1` on `dev`) | `275a7e187eeade13` | `26e04a98e011eb3979c89bfd` | not measured in this stage (effect code unchanged since the ENV1 row) | 8.36 / 14.95 | 323.09 MB / 63.1 C | Display only: 30 ticks per second, ticker by time at 54 px/s, cached text. Same-day BEFORE on `dev`: 5.83 / 14.90, display thread CPU 99 % at max and 82 to 92 % at idle, effect loop 73 %. AFTER: display 54 % at max and 41 % at idle, effect loop 88.5 %. Canvas comparison outside the video window and the ticker: identical. Ticker 54.0 px/s (old build 44 to 56 px/s depending on load). Live reference re-taken (`ref --update DISP1 --include-live`); the timing reference is intentionally unchanged (D69). |
| DISP2 accepted | Dec 2026 | `DISP2` (P1R merged before S6; `docs/stages/DISP2.md`) | `275a7e187eeade13` | `26e04a98e011eb3979c89bfd` | not measured in this stage (effect code unchanged since the ENV1 row) | 8.85 / 14.97 (BEFORE 8.27 / 14.95) | 317.30 MB / 62.6 C (BEFORE 319.55 MB / 63.7 C) | Display only (P1R): retained `virtual_canvas` and dirty-region redraw in `pygame_display.py` while keeping whole-screen rotation/flip. Live reference remains the DISP1 reference (`8.36 / 14.95`). |
| S6 accepted | 14 Dec 2026 | `stage/S6` (merge commit: `git log --oneline -1` on `dev`) | `275a7e187eeade13` | `26e04a98e011eb3979c89bfd` | not measured in this stage (effect code unchanged) | not measured in this stage | not measured in this stage | Hardware & sysinfo split: `hardware/__init__.py`, `hardware/camera.py`, `hardware/knobs.py`, `ops/sysinfo.py`; `server.py` 4,399 → 4,000 lines. Pi offline T1, T2 (`--new-modules`, no `bootlog diff`), T4 (`26e04a98e011eb3979c89bfd`), T11 (`0c768d564d82eac4623d2586` / warmup `ba3557c4f70739fcfbb01e30`) PASS; Pi manual checks (T8) 6/6 PASS. |
| S7 accepted | 15 Dec 2026 | `stage/S7` (merge commit: `git log --oneline -1` on `dev`) | `275a7e187eeade13` | `26e04a98e011eb3979c89bfd` | not measured in this stage (effect code unchanged) | not measured in this stage | not measured in this stage | Ops split (`ops/shutdown.py`, `ops/health.py`, `ops/power.py`, `current_notice` + `MSG_CAMERA` in `ops/notice.py`, `SHUTDOWN_REASON`/`SHUTDOWN_DETAIL`/`EXIT_CODE` to `state.py`), `server.py` 4,000 to 3,385 lines, Pi offline T1/T4/T11 PASS with the T2 waiver (load order only), `watchdog` subcommand added, Pi manual checks 7/7 PASS. |
| OPT0 accepted | 16 Dec 2026 | `stage/OPT0` (merge commit: `git log --oneline -1` on `dev`) | `275a7e187eeade13` | `26e04a98e011eb3979c89bfd` | 71.85 / 83.48 (default); 82.13 / 84.23 (`--scene real`, info only) | 8.99 / 14.97 | 313.12 MB / 64.2 C | Realistic scenes (`--scene face\|real`) and B17 timing seeding in `tools/baseline.py`, `tools/record_scene.py` (D88); Pi `scene_digests.real` `59ec3628338bb6a400cbebd5` and live reference updated. |
| S8 accepted | 17 Dec 2026 | `stage/S8` (merge commit: `git log --oneline -1` on `dev`) | `275a7e187eeade13` | `26e04a98e011eb3979c89bfd` | not measured in this stage (effect code unchanged) | not measured in this stage | not measured in this stage | Booth lower split (`booth/event.py`, `booth/session.py`, `booth/uploads/{ledger,imagekit,upload_worker,idle_sync}.py`), `server.py` 3,385 to 2,499 lines; Mac sandbox and Pi offline T1/T2/T4/T11 PASS (`--new-modules`); Pi manual checks 1–9 OK. |

CostRecal Pi timing summary: the two reported runs were `75.79 / 86.85 ms`
and `75.19 / 87.36 ms` (effects sum / whole pipeline at all knobs max).
Their midpoint is shown in the record row, not a separately measured value.
`data_mosh` and `ascii_matrix` cost weights use synthetic-frame timings; a
realistic-scene rerun is planned. The accepted cost values and full Pi
qualification are recorded in the local `docs/stages/CostRecal.md`.

Live reference values (re-taken at OPT0, 16 Dec 2026): fps_max 8.99, fps_idle 14.97, rss_max_mb 313.12, rss_idle_mb 324.44, temp_max_c 64.2, temp_idle_c 58.2. (DISP1, 10 Dec: 8.36, 14.95, 323.09, 326.61, 63.1, 58.2; E1, 1 Dec: 5.50, 14.90, 331.14, 331.55, 62.0, 59.8.)

---

## How to Use `pi-check` (Plan 13.6, Step 5)

With the service stopped (`sudo systemctl stop glitchbooth.service`), run the stage checks on the Pi:

```bash
LOG_DIR=/tmp/gb_check .venv/bin/python tools/baseline.py pi-check <ID> [--scene face|real]
```

Optional `--scene face|real` (OPT0) runs `digest` (and with `--timing`, `timing` as
information only) on a deterministic face-like picture (`face`) or the owner's
out-of-repo clip (`real`, read from `GB_SCENE_DIR` / `~/glitchbooth-scenes/real_frames.npy`,
recorded with `tools/record_scene.py`). `--scene` cannot be combined with `--live`
or `--soak`, and writes its digest to a separate `.pi_result_<mode>_scene_<scene>_<ID>.json`.

Before a stage, record the BEFORE snapshot (never touches `reference.json`):

```bash
LOG_DIR=/tmp/gb_check .venv/bin/python tools/baseline.py pi-check <ID> --before
```

The snapshot is written to `docs/stages/.before_<mode>.json` (git-ignored).
The next run of `pi-check <ID>` (without `--before`) compares the in-repository
module load order recorded from `sys.modules` and the normalized boot log.
The older `-X importtime` list remains diagnostic only. An older snapshot
without the `sys_modules_order` key is noted, and just that comparison is
skipped. If the stage ID does not match, a note is printed and the diff is
skipped — the checks still run. Add `--timing` for T5.

Then start the service (`sudo systemctl start glitchbooth.service`) for the
manual checklist and live reading:

```bash
.venv/bin/python tools/baseline.py pi-check <ID> --live --runs 3
```

`--runs N` repeats the max/idle measurements and compares their medians. The
tool asks you to restart the service between runs; it never starts or stops
the service. A missing reference is reported as `NO REFERENCE (recorded only)`
and is not a pass. If `frame_id` does not advance, the tool prints
`NO PREVIEW TAB? frame_id did not move` and reports that FPS sample as
inconclusive rather than as an FPS failure.

To collect extra Pi diagnostics inside each measured max and idle minute, use:

```bash
.venv/bin/python tools/baseline.py pi-check <ID> --live --runs 3 --diag --label preview-open
```

The labeled results are appended with the live readings. On Linux they include
the second `top` snapshots, three samples each of throttling/ARM clock/CPU
temperature, and a kernel-log under-voltage/throttling check. Whole-system
`top` includes its header and first 15 process rows. Missing or
timed-out commands are recorded as skipped; diagnostics are always skipped on
macOS and in `--sandbox`, and do not affect the live check result.

Results are appended automatically as a `## Pi results` section to
`docs/stages/<ID>.md`. **`reference.json` is never written by any `pi-check`
run** — only `ref --update` (with `'yes'` confirmation) may update it. Normal
updates use only a passing `pi-check` result; `--allow-failed` explicitly
permits using the latest failed result, while retaining the full diff and
refusing null/empty replacements. By default, `ref --update` changes only
digest, disabled effects, labels, ledger digest, warm-up digest, and tuning
hash. Timing and live readings are left unchanged unless you explicitly add
`--include-timing` or `--include-live`. The same failed-result option works
with `--sandbox`.
To inspect or update accepted references, run:

```bash
python3 tools/baseline.py ref
python3 tools/baseline.py ref --update <ID> [--allow-failed] [--include-timing] [--include-live] [--sandbox]
python3 tools/baseline.py ref --update <ID> --scene <face|real> [--allow-failed] [--sandbox]
```
