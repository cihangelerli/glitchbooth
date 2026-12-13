# CostRecal: effect cost weights from measured milliseconds (method A)

> One consolidated record per stage (plan v5, section 13). Merged on 9 Dec 2026 from the MacBook and Pi copies; nothing was removed, sections were renamed (`Pi results (sandbox)` became `Sandbox results (MacBook)`).

## 0. Record

| | |
|---|---|
| **Status** | ACCEPTED 6 Dec 2026 |

- Pi `tuning.py` hash after: `275a7e187eeade13` (only the 16 `cost` cells changed; sum 1.000; `jpeg_crush` stays 0.100)
- Pixel digest unchanged; ledger digest changed on purpose to `0c768d564d82eac4623d2586`
- T5 PASS (86.85 / 87.36 ms), T6 median FPS 5.55 / 14.90, manual mid-knob readings 8.67, 7.66, 6.09 fps
- Caveat: `data_mosh` and `ascii_matrix` weights come from synthetic-frame timings; a realistic-scene re-run is planned after the effects work

---

## A. Stage brief, proposal, report and sandbox record (MacBook)

1. This stage recalculates how the booth estimates each effect's workload.
2. It uses measured Pi timings to make the 16 on-knob weights add to exactly 1.000.
3. The unattached JPEG Crush weight stays at 0.100.
4. Effect order, knob wiring, windows, names, labels, and guard rules stay unchanged.
5. The pixel output should stay the same; only workload estimates change.
6. The 12 fps and 10 fps slowdowns should happen at higher knob settings.
7. The live preview may keep better quality and full width for longer.
8. These weights do not directly change the saved photo.
9. Mac checks used the owner's Python 3.14.6 and NumPy 2.4.4 in temporary copies.
10. Pi timing, live checks, knob sweep, and capture still need the owner's booth.

# CostRecal — stage brief and Proposal

## Stage brief

- **ID:** `CostRecal`
- **Goal:** Recalculate the `cost` column of the 16 knob-attached rows in
  [`tuning.py`](../../tuning.py), using method A: each effect's median measured
  milliseconds at maximum divided by the sum of those 16 medians.
- **Not in scope:** Any change to effect code, effect order, knob attachments,
  windows, labels, statistics names, `GOVERNOR_STEPS`, guard tables, or the
  unattached `jpeg_crush` cost.
- **Phase status:** Proposal only. Do not change project code or the reference
  file until the owner sends exactly `APPROVED CostRecal`.

### Plan alignment

Plan v2.4 now includes both Task 0f and CostRecal in section 7a, and records
D62 in the CostRecal row. The row matches the proposal's method A, cost-only
scope, unchanged pixel digest, intentional T11 ledger change, and requested
Pi checks. Section 6.5a confirms what the cost controls and that it does not
change the saved photo.

The CostRecal row names the 22 November reference plus E1 session runs as
timing inputs. The full per-effect tables from those E1 sessions are not
available locally. The owner has confirmed in chat to use the 22 November
reference plus the three complete tables in `E1_manual_runs.txt` only. This is
the confirmed basis for the proposal; it is an explicit clarification of the
row's input wording, not a pending question.

The row's two-decimal preview is approximate. In particular, this proposal's
three-decimal `packet_corruption` value is `0.027` (which rounds to `0.03` at
two decimals), not the preview's `0.02`.

The roadmap also says the owner commits Task 0f before the Pi BEFORE run so
the Pi has the updated tools. The checklist below makes that prerequisite
explicit. The earlier plan-clarification note in `Task0.md` records the plan
state at the time it was written; the plan now has the rows.

## Proposal

### 1. Scope, file manifest, and startup impact

- **Implementation file:** only the `cost` values in 16 rows of
  [`tuning.py`](../../tuning.py).
- **Stage record:** this local file,
  [`CostRecal.md`](./CostRecal.md); it is not for the Pi or remote repository.
- **Move manifest:** none.
- **Startup/thread record:** no imports, startup statements, or threads change.
  The paired sandbox T2 check passes.
- `jpeg_crush` remains `0.100`; it is not attached to a knob and has no timing
  in the selected input data.
- No other file, reference value, or tool will be changed in the implementation
  phase.

### 2. Timing inputs and calculation

For each on-knob effect, the proposed calculation is:

`cost = median(per-effect mean ms from available full runs) / sum of the 16 medians`

The four complete tables used, as confirmed by the owner, are the Pi 22 November
`effects_mean_ms` table in [`reference.json`](../baseline/reference.json) and
the three 80-frame tables in [`E1_manual_runs.txt`](./E1_manual_runs.txt), in
file order. The table shows every input value and its median. The manual-run
file has no run dates or tuning hashes. The available E1 session summaries are
listed below but excluded because their full per-effect tables are unavailable.

| Effect            | 22 Nov reference ms | Manual 1 ms | Manual 2 ms | Manual 3 ms | Median ms | Old cost | Proposed cost |
| ----------------- | ------------------: | ----------: | ----------: | ----------: | --------: | -------: | ------------: |
| scanline_ridge    |               13.06 |       13.02 |       13.19 |       13.05 |    13.055 |    0.210 |         0.173 |
| pixellation       |                0.62 |        0.62 |        0.62 |        0.62 |     0.620 |    0.070 |         0.008 |
| vertical_roll     |                0.08 |        0.08 |        0.08 |        0.08 |     0.080 |    0.020 |         0.001 |
| signal_drift      |                1.44 |        1.43 |        1.43 |        1.43 |     1.430 |    0.070 |         0.019 |
| fisheye           |                8.01 |        8.14 |        8.01 |        8.07 |     8.040 |    0.080 |         0.107 |
| contour_ripple    |                5.32 |        5.28 |        5.29 |        5.30 |     5.295 |    0.100 |         0.070 |
| melt              |               16.06 |       15.84 |       15.96 |       15.86 |    15.910 |    0.200 |         0.211 |
| data_mosh         |                0.22 |        0.22 |        0.24 |        0.23 |     0.225 |    0.150 |         0.003 |
| packet_corruption |                1.36 |        1.97 |        2.60 |        2.05 |     2.010 |    0.000 |         0.027 |
| block_shuffle     |                0.22 |        0.22 |        0.23 |        0.22 |     0.220 |    0.060 |         0.003 |
| ascii_matrix      |                7.59 |        7.54 |        7.59 |        7.60 |     7.590 |    0.100 |         0.101 |
| bitwise_databend  |                2.59 |        2.78 |        2.75 |        2.65 |     2.700 |    0.050 |         0.036 |
| posterize         |                8.29 |        8.58 |        8.55 |        8.54 |     8.545 |    0.150 |         0.113 |
| chroma_bleed      |                7.05 |        7.00 |        7.07 |        6.96 |     7.025 |    0.060 |         0.093 |
| chroma_shift      |                2.62 |        2.62 |        2.57 |        2.62 |     2.620 |    0.050 |         0.035 |
| slice_glitch      |                0.03 |        0.03 |        0.03 |        0.03 |     0.030 |    0.020 |         0.000 |

The 16 medians total **75.395 ms**. The old 16 on-knob costs total **1.390**;
the proposed three-decimal costs total exactly **1.000**. `jpeg_crush` remains
`0.100` and is excluded from both sums.

#### Missing E1 session timing tables — basis confirmed

[`E1.md`](./E1.md) identifies an E1 BEFORE timing run on 30 November at 11:24:45
with tuning hash `115a11711d039cdb`, and AFTER runs at 16:00:40 and 19:28:03
with tuning hash `e5beba032cba099a`. It does not contain their complete
per-effect tables. It reports AFTER whole-pipeline means of 87.49 and 86.91 ms
and packet-corruption means of 1.81 and 1.82 ms, but those partial values are
not enough to calculate all 16 medians. Only one matching
`E1_manual_runs*.txt` file exists locally. Its three full runs have no dates or
tuning hashes; its first whole-pipeline maximum mean is also 86.57 ms, the
22 November reference value.

The owner confirmed to use the four complete tables shown above and exclude
the incomplete E1 session summaries. No further timing-data decision is
pending. If the missing tables are later supplied before approval, recalculate
the proposal before implementation.

### 3. Who reads the cost and what it affects

- [`core/pipeline.py`](../../core/pipeline.py), `compute_effect_intensity`
  (line 395), sums each attached effect's cost times its normalized,
  windowed knob level, then clamps the result from 0 to 1.
- [`server.py`](../../server.py) calls that function at line 2708. The result
  affects:
  - **Loop speed:** `GOVERNOR_STEPS` at line 2937. The unchanged thresholds in
    [`tuning.py`](../../tuning.py), line 58, are 0.55 for 12 fps and 0.75 for
    10 fps; otherwise the loop can run up to 15 fps.
  - **Live preview JPEG quality:** `server.py` lines 2741 and 2748, using the
    65-to-35 range in `tuning.py` lines 60-61.
  - **Live preview downscaling:** `server.py` line 2758, using the unchanged
    0.55 threshold in `tuning.py` lines 63-65.
- The capture path copies the processed frame into the frozen photo buffer at
  `server.py` line 2847 and passes image-buffer copies to storage at line 2885.
  The intensity number is not passed to image processing or capture encoding,
  so it does not directly alter saved-photo pixels or quality. It can indirectly
  change when the frame loop reaches a capture because it changes loop speed.

### 4. Old and proposed intensity for real knob scenes

These are calculated through the public
`compute_effect_intensity()` function, after importing `server` to initialize
the effect plan. FPS uses the unchanged 15/12/10 governor steps. Knobs are
numbered 0-5.

| Scene          | Knob values                            | Old intensity / FPS | Proposed intensity / FPS |
| -------------- | -------------------------------------- | ------------------: | -----------------------: |
| all zero       | `(0, 0, 0, 0, 0, 0)`                   |       0.000000 / 15 |            0.000000 / 15 |
| knob 0 maximum | `(1023, 0, 0, 0, 0, 0)`                |       0.100000 / 15 |            0.101000 / 15 |
| knob 1 maximum | `(0, 1023, 0, 0, 0, 0)`                |       0.270000 / 15 |            0.197000 / 15 |
| knob 2 maximum | `(0, 0, 1023, 0, 0, 0)`                |       0.150000 / 15 |            0.113000 / 15 |
| knob 3 maximum | `(0, 0, 0, 1023, 0, 0)`                |       0.210000 / 15 |            0.173000 / 15 |
| knob 4 maximum | `(0, 0, 0, 0, 1023, 0)`                |       0.420000 / 15 |            0.222000 / 15 |
| knob 5 maximum | `(0, 0, 0, 0, 0, 1023)`                |       0.240000 / 15 |            0.194000 / 15 |
| all half       | `(512, 512, 512, 512, 512, 512)`       |       0.440547 / 15 |            0.284809 / 15 |
| mixed A        | `(300, 700, 150, 900, 40, 1000)`       |       0.518390 / 15 |            0.394793 / 15 |
| mixed B        | `(85, 504, 1023, 0, 305, 558)`         |       0.278644 / 15 |            0.172778 / 15 |
| all maximum    | `(1023, 1023, 1023, 1023, 1023, 1023)` |       1.000000 / 10 |            1.000000 / 10 |

Threshold examples show the later slowdown directly:

| All six knobs set to | Old intensity / FPS | Proposed intensity / FPS |
| -------------------: | ------------------: | -----------------------: |
|                  600 |       0.553681 / 12 |            0.371421 / 15 |
|                  800 |       0.849079 / 10 |            0.598339 / 12 |
|                  900 |       1.000000 / 10 |            0.758627 / 10 |

### 5. What the owner will notice and risks

The current weights add to 1.390 and are capped at 1.0. The proposed weights
add to 1.000, so maximum knobs still reach the 10 fps step, but the 12 fps and
10 fps steps happen later for many settings. For example, all knobs at 600
would remain at 15 fps rather than dropping to 12 fps; at 800 they would use
12 fps rather than 10 fps. Lower intensity also means the live preview should
retain better JPEG quality and full width longer.

Risks: the effect timing data are Pi measurements, but the E1 session's full
tables are missing and the manual file lacks run metadata. `packet_corruption`
also varies more between the four available runs than most effects. Rounding
small weights to three decimals makes `slice_glitch` zero and leaves
`vertical_roll`, `data_mosh`, and `block_shuffle` close to zero. The Pi checks
must confirm that the later slowdowns do not make the loop or temperature
unacceptable. The effect code and its pixel output are not changed.

### 6. Sandbox verification already performed

All commands below used the owner's
`/Users/gelerli/Desktop/glitch-booth-git/venv/bin/python`, with
`PYTHONDONTWRITEBYTECODE=1`; the version header was Python 3.14.6 and NumPy
2.4.4. Tests used disposable source copies and the throwaway stage ID
`tmp-costrecal`.

- Paired sandbox BEFORE with the existing costs: T1, T2, T4, and T11 **PASS**.
- Paired sandbox AFTER with the proposed costs: T1, T2, and T4 **PASS**;
  T11 **FAIL by design** because the intensity part of the ledger changes.
- Proposed-cost pixel digest: `d84ed20a07e6e5b9f6b05560`, equal to the current
  sandbox reference.
- Proposed-cost 12-frame warm-up digest:
  `52085fa024a839a02323b545`, unchanged.
- Official `ledger` command with the proposed costs:
  `ledger vectors 60 digest 0c768d564d82eac4623d2586`.
- Direct comparison of the 60 L0 vectors: labels **unchanged**; failures
  **unchanged**; wiring **unchanged**; plan tuples **unchanged**; active-effect
  lists **unchanged** for all 60 vectors; intensity values changed for 58 of
  60 vectors. No reference file was changed.
- No Pi test, live reading, timing run, knob sweep, or capture was performed.

### 7. Verification plan after approval

The implementation will run only after `APPROVED CostRecal`, using the owner's
`venv/bin/python` for every Mac-side Python command. The code change is limited
to the 16 approved cost cells. Re-run sandbox T1, T2, and T4; confirm the pixel
digest remains `d84ed20a07e6e5b9f6b05560`; and record T11's expected ledger
change and unchanged warm-up digest. Do not modify the reference file in this
session.

#### Owner's Pi checklist

The Pi's Python executable is not accessible from this Mac. Substitute the
Pi's verified booth-venv executable for `<PI_PYTHON>` below; do not use the
Mac's `venv` path on the Pi or assume a system Python.

**Prerequisite:** the owner commits/deploys the completed Task 0f tool changes
before taking this Pi BEFORE reading, as required by the roadmap. The service
must be stopped for the offline `pi-check`.

**Before the cost change:**

```sh
LOG_DIR=/tmp/gb_check <PI_PYTHON> tools/baseline.py pi-check CostRecal --before --timing
LOG_DIR=/tmp/gb_check <PI_PYTHON> tools/baseline.py pi-check CostRecal --live --runs 3
```

**After the code change** (service stopped for the first command):

```sh
LOG_DIR=/tmp/gb_check <PI_PYTHON> tools/baseline.py pi-check CostRecal --timing
LOG_DIR=/tmp/gb_check <PI_PYTHON> tools/baseline.py ref --update CostRecal --allow-failed
LOG_DIR=/tmp/gb_check <PI_PYTHON> tools/baseline.py pi-check CostRecal --live --runs 3
```

The first AFTER command includes T1, T2, T4, T11, and T5. Expected: T4 PASS;
T11 FAIL because the old ledger digest differs, while the warm-up digest stays
the same. Review the full reference diff and type `yes` only if you approve
the values.

For the sandbox reference path, first run the real-stage sandbox check, then
review the diff before confirming:

```sh
venv/bin/python tools/baseline.py pi-check CostRecal --sandbox
venv/bin/python tools/baseline.py ref --update CostRecal --allow-failed --sandbox
```

Then measure idle, half (all knobs at 512), and maximum (all knobs at 1023)
live FPS three times each using
`<PI_PYTHON> tools/baseline.py live http://localhost:5000`; record the median
for each state. `pi-check --live --runs 3` separately compares its maximum and
idle readings and asks the owner to restart the service between runs. Finally,
sweep the knobs and make one capture. The owner performs all Pi and hardware
checks.

### 8. Rollback

Restore the old cost values shown in the table for the 16 rows; leave every
other setting untouched. Re-run T1, T2, T4, and T11. If the owner has already
approved and updated a reference, reference-file recovery is the owner's
decision and action; this session will not edit the protected reference file.

### 9. Remaining question

Please confirm the deployed Pi booth-venv executable before running the Pi
commands. Default: use the Pi's verified booth environment; the Mac checks
remain on the owner's `venv`.

## Report

### 1. Base and result

- Base commit: `1425ca7eaead99666197bca2ee8094fc4580eba7`.
- `tuning.py` before: SHA-256
  `e5beba032cba099aa3ae48db56b886ccc85988f3297cd6046aefddd5c478b511`,
  1,276 lines.
- `tuning.py` after: SHA-256
  `275a7e187eeade13ea2131bf623a833ede66f30b8649f61fdecac0a420f3db73`,
  1,276 lines.
- `docs/stages/CostRecal.md` was 274 lines before this report was appended.
  Its final line count and SHA-256 are in the completion message; the hash
  cannot be embedded here without changing the file again.
- Scoped `git status --short -- tuning.py docs/stages/CostRecal.md`:

  ```text
   M tuning.py
  ```

- Scoped `git diff --stat -- tuning.py`:

  ```text
   tuning.py | 32 ++++++++++++++++----------------
   1 file changed, 16 insertions(+), 16 deletions(-)
  ```

  The stage file is local/ignored and does not appear in Git status.

### 2. What changed

- `tuning.py`: changed only the 16 approved `EFFECT_SETTINGS` cost values.
  The knob-attached weights now total `1.000`; unattached `jpeg_crush` stays
  `0.100`. Effect order, knob wiring, windows, labels, statistics names,
  governor steps, and guard tables did not change.
- `docs/stages/CostRecal.md`: appended this implementation report.
- No definitions were moved or renamed; no dependency or test file was added.

### 3. Move manifest

There were no code moves, so an AST-identity check is not applicable.

### 4. Tests and measured results

All Python execution used the owner interpreter. The version header printed at
the start of the paired sandbox run was:

```text
Python 3.14.6
NumPy 2.4.4
Executable /Users/gelerli/Desktop/glitch-booth-git/venv/bin/python
```

In a disposable source copy, with the throwaway stage ID `tmp-costrecal`, the
commands were:

```sh
/Users/gelerli/Desktop/glitch-booth-git/venv/bin/python /private/var/folders/hf/lphkyv855gqbf1wyctp8_2400000gn/T/costrecal-report-_zvvpxnl/repo/tools/baseline.py pi-check tmp-costrecal --before --sandbox
/Users/gelerli/Desktop/glitch-booth-git/venv/bin/python /private/var/folders/hf/lphkyv855gqbf1wyctp8_2400000gn/T/costrecal-report-_zvvpxnl/repo/tools/proof.py startup
/Users/gelerli/Desktop/glitch-booth-git/venv/bin/python /private/var/folders/hf/lphkyv855gqbf1wyctp8_2400000gn/T/costrecal-report-_zvvpxnl/repo/tools/baseline.py pi-check tmp-costrecal --sandbox
/Users/gelerli/Desktop/glitch-booth-git/venv/bin/python /private/var/folders/hf/lphkyv855gqbf1wyctp8_2400000gn/T/costrecal-report-_zvvpxnl/repo/tools/proof.py startup
```

The paired check output was:

```text
=== BEFORE: original tuning ===
PASS T1 py_compile
PASS T2 import + startup
PASS T4 digest
PASS T11 ledger + warmup
Appended results to /private/var/folders/hf/lphkyv855gqbf1wyctp8_2400000gn/T/costrecal-report-_zvvpxnl/repo/docs/stages/tmp-costrecal.md (PASS)

=== Startup manifest BEFORE ===
PASS startup

=== AFTER: approved costs ===
PASS T1 py_compile
PASS T2 import + startup
PASS T4 digest
FAIL T11 ledger + warmup
Appended results to /private/var/folders/hf/lphkyv855gqbf1wyctp8_2400000gn/T/costrecal-report-_zvvpxnl/repo/docs/stages/tmp-costrecal.md (FAIL)

=== Startup manifest AFTER ===
PASS startup
```

The temporary copy and its test outputs were removed when the run completed.
T11's AFTER failure is expected: the ledger includes the cost-derived
intensity, which intentionally changed.

| L0/check value                                            | Before                     | After                      |
| --------------------------------------------------------- | -------------------------- | -------------------------- |
| Pixel digest                                              | `d84ed20a07e6e5b9f6b05560` | `d84ed20a07e6e5b9f6b05560` |
| Warm-up digest                                            | `52085fa024a839a02323b545` | `52085fa024a839a02323b545` |
| Ledger digest, 60 vectors                                 | `3e516be3cf6de7e3f31cae00` | `0c768d564d82eac4623d2586` |
| Labels / failures / active effects / wiring / plan tuples | unchanged                  | unchanged                  |
| Intensity vectors                                         | existing values            | 58 of 60 changed           |

The full old/new intensity and loop-speed table is in Proposal section 4
above. T2 recorded 37 repository modules in the same `sys.modules` insertion
order before and after (order hash `27272feb15d75923`); its boot-log comparison
had no difference. T1, T2, and T4 pass after the change; T11 changes only as
expected.

### 5. Startup order and thread manifest

`tools/proof.py startup` returned `PASS startup` both before and after. The
module-level sequence is unchanged, including `load_dotenv`, OpenCV thread
configuration, logging setup, Flask and directory initialization,
`init_ascii_tiles`, CRT mask initialization, effect-plan rebuild, and effect
table validation.

The static thread-start/worker manifest was identical before and after:

- Worker configuration: `UploadWorker`, `PrintWorker`, `TelemetryWorker`.
- `CameraThread` -> `camera_io_worker`, no args, daemon (`server.py:2615`).
- `WaitressWebServer` -> `serve(app, host='0.0.0.0', port=5000, threads=8)`,
  daemon (`server.py:3699`).
- Dynamic `name` -> `target_func`, no args, daemon (`server.py:3691`).
- `UnitCheck` -> `check_service_unit`, no args, daemon (`server.py:3709`);
  `NetworkStatusWorker` -> `network_status_worker`, no args, daemon
  (`server.py:3711`).
- `PowerAction` -> `_run_power_command`, args `(args,)` at `server.py:4143`
  and `(['reboot'], ['enable', unit])` at `server.py:4217`; both daemon.
- `CleanUpload` -> `_clean_upload_job`, args `(ts, slug)` at
  `server.py:2501` and `server.py:2589`; both daemon.
- `CaptureStorage-{high_res_id}` -> `async_storage_worker`, args
  `(high_res_id, FROZEN_DISPLAY_BUFFER.copy(), FROZEN_PRINT_BUFFER.copy(),
captured_knobs, NAKED_FRAME_BUFFER.copy() if NAKED_CAPTURE_ENABLED else
None)`, daemon (`server.py:2880`).

No startup statement, thread, worker configuration, or argument was changed.

### 6. Out-of-scope findings and suggested text

- `data_mosh` (`0.003`) and `ascii_matrix` (`0.101`) weights use synthetic-frame
  timing. A rerun with realistic booth scenes is planned; it has not been run.
- No other out-of-scope code changes were made. No Plan or AGENTS file was
  edited. The Pi executable path is still unconfirmed; the owner supplied its
  Python version as 3.13.5.
- Suggested Plan text only: in section 6.5a or the CostRecal stage row, record
  the four complete timing sources used, the exact new weights, and that
  `data_mosh`/`ascii_matrix` are synthetic-frame estimates awaiting a
  realistic-scene rerun. After Pi acceptance, the owner can decide whether to
  update any reference ledger.
- Suggested AGENTS text only, if this limitation should become a standing
  rule: “For timing-derived costs, record whether each measurement used
  synthetic or realistic booth frames; data_mosh and ascii_matrix currently
  use synthetic frames and need a realistic-scene rerun.”

### 7. Not tested

No Raspberry Pi, camera, printer, live server, ImageKit upload, temperature,
or other hardware-dependent check was run. No Pi timing, live FPS, knob sweep,
or capture result is claimed. The owner reported Pi Python 3.13.5; it was not
available to this session.

### 8. Pi command list

Substitute the Pi booth-venv executable verified as Python 3.13.5 for
`<PI_PYTHON>`. The owner must first deploy the approved code and Task 0f tools.
Stop the service for offline checks; `--live` and manual live FPS checks need
the service running. Review the diff before confirming any reference update.

Expected results: BEFORE offline checks pass T1/T2/T4/T11; BEFORE live checks
report three runs and median max/idle values. AFTER offline checks pass T1/T2/T4
and report the intentional T11 ledger mismatch. Each reference-update command
shows the full diff and asks for `yes`; the owner must review it. AFTER live
checks report medians and compare them with references, or say `NO REFERENCE`
where none exists. The manual idle/half/max readings are recorded for review.

```sh
# BEFORE: with Task 0f tools deployed and the service stopped
LOG_DIR=/tmp/gb_check .venv/bin/python tools/baseline.py pi-check CostRecal --before --timing
LOG_DIR=/tmp/gb_check .venv/bin/python tools/baseline.py pi-check CostRecal --live --runs 3

# AFTER: approved costs deployed; service stopped for offline checks
LOG_DIR=/tmp/gb_check .venv/bin/python tools/baseline.py pi-check CostRecal --timing
LOG_DIR=/tmp/gb_check .venv/bin/python tools/baseline.py ref --update CostRecal --allow-failed
# Review the full diff and type yes only if the new ledger is approved.
LOG_DIR=/tmp/gb_check .venv/bin/python tools/baseline.py ref --update CostRecal --allow-failed --sandbox
# Review the full sandbox diff and type yes only if approved.
LOG_DIR=/tmp/gb_check .venv/bin/python tools/baseline.py pi-check CostRecal --live --runs 3
```

Then, with the service running, run
`<PI_PYTHON> tools/baseline.py live http://localhost:5000` three times at
idle, all knobs at 512, and all knobs at 1023; record each median FPS. Finish
with a knob sweep and one capture. Expected: T1/T2/T4 pass; T11 reports the
intentional ledger change until the owner updates the reference; the pixel
digest remains `d84ed20a07e6e5b9f6b05560` and warm-up digest remains
`52085fa024a839a02323b545`.

## Pi follow-up and acceptance record

The owner supplied the Pi reports in `CostRecal.md`,
`CostRecal_manual.txt`, and `Diag0_manual.txt`, and accepted CostRecal. The
Pi runtime was reported as Python 3.13.5. The Pi tuning hash
`275a7e187eeade13` matches this stage's approved `tuning.py`.

The two offline timing reports (6 Dec, 12:38 and 12:41) each report T1, T2,
T4, and T5 PASS, with T11 FAIL against the old ledger reference as expected
for this cost change. Both report the Pi pixel digest
`26e04a98e011eb3979c89bfd`. Their effect sums and all-knob pipeline means
were, respectively, `75.79 / 86.85 ms` and `75.19 / 87.36 ms`. The midpoint
of these two runs is `75.49 / 87.105 ms`; this is descriptive only, not a
third measured run. The reported Pi warm-up digest is
`ba3557c4f70739fcfbb01e30`; it differs from the Mac sandbox warm-up digest
`52085fa024a839a02323b545`, as expected across platforms. The Pi's new ledger
digest is `0c768d564d82eac4623d2586`, while the check still expected the old
`3e516be3cf6de7e3f31cae00`.

The 13:17 live attempt could not connect to `/state` and is a failed attempt,
not a booth measurement. The 13:41 three-run live attempt was reported PASS:
max median FPS `5.55` (reference `5.50`), RSS `325.66 MB`, temperature
`63.10 C`; idle median FPS `14.90` (reference `14.90`), RSS `327.66 MB`,
temperature `60.40 C`. However, max run 1 reported `frame_id`-derived FPS
`0.0`; only runs 2 and 3 advanced frames (`5.55` and `5.58` FPS). With the
Task 0g no-preview rule, the max FPS result from that set is **inconclusive**
and needs a repeat with a confirmed preview tab. Other reported live medians
are recorded as supplied. The separate `CostRecal_manual.txt` values `8.67`,
`7.66`, and `6.09` FPS have no phase, knob setting, or run metadata, so they
are not used as the max/idle reference.

The supplied Diag0 capture contains max and idle per-thread `top` excerpts,
max whole-system `top`, max throttling/clock/temperature samples, and a max
`/video_feed` frame count. It shows `get_throttled=0x0` and ARM clock samples
near 2.4 GHz at 65.3-65.9 C during the captured max interval. It does not
include a kernel-log result, idle whole-system `top`, idle sensor samples, or
a full, clearly attributable pair of diagnostic minutes. The thread rows do
not identify which thread is the display versus processing loop. Treat these
as observations, not proof of the cause of the live/isolated timing gap.

No evidence was supplied for the planned knob sweep, a capture, or an
`--allow-failed` reference update. `docs/baseline/reference.json` was not
read or changed in this session; the available Pi output still shows the
pre-CostRecal ledger as its expected value, so the owner should confirm the
reference update separately.

### Attached reports reviewed, not adopted as plan changes

The 95 ms investigation and effects-optimization report agree that isolated
effect timings do not explain all of the live max-knob frame time; they
describe the display loop, Python lock contention, and many small image
operations as hypotheses, not confirmed causes. The performance/display plan
adds package-audit and display measurements as future work. These are useful
follow-ups, but they are not adopted into the plan by this acceptance update.
The existing note that `data_mosh` and `ascii_matrix` costs use synthetic
frames remains: realistic-scene timing is planned, not measured.

Suggested AGENTS.md text remains a suggestion only: “For timing-derived costs,
record whether each measurement used synthetic or realistic booth frames;
data_mosh and ascii_matrix currently use synthetic frames and need a
realistic-scene rerun.” No AGENTS file was edited.

## Sandbox results (MacBook)

- **Timestamp:** 2026-12-06 12:58:22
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

## B. Pi record (results appended by `pi-check` on the Pi)

### Source: Pi, CostRecal

### Pi results — BEFORE

- **Timestamp:** 2026-12-06 12:38:24
- **Mode:** pi
- **`tuning.py` hash:** `275a7e187eeade13`

| Check | Result |
|---|---|
| T1 py_compile | PASS |
| T2 import + startup | PASS |
| T4 digest | PASS |
| T11 ledger + warmup | FAIL |
| T5 timing | PASS |

**Thresholds used:**
- Proposal P7 (Plan 12.5): per-effect mean <= ref + max(10%, 0.5 ms); whole pipeline@1023 <= ref + 5%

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
expected ledger: 3e516be3cf6de7e3f31cae00 | expected warmup: ba3557c4f70739fcfbb01e30
```
### `tools/baseline.py timing`
```
effect timing, 80 frames each, milliseconds per call (effect code only)
effect              knob     mean      p95      max   mean@512
scanline_ridge         3    13.08    13.12    13.14      20.16
pixellation            4     0.62     0.63     0.65       0.63
vertical_roll          1     0.07     0.07     0.08       0.00
signal_drift           1     1.44     1.47     1.52       1.41
fisheye                1     7.95     8.00     8.04       0.00
contour_ripple         1     5.31     5.35     5.66       0.00
melt                   4    16.01    16.32    16.54       2.95
data_mosh              4     0.23     0.24     0.25       0.21
packet_corruption      5     1.52     2.13     2.16       0.68
block_shuffle          5     0.22     0.55     1.02       0.00
ascii_matrix           0     7.63     7.72     7.89       7.53
bitwise_databend       5     2.79     2.83     2.88       0.00
posterize              2     8.53     8.58     8.64       8.54
chroma_bleed           5     7.06     7.66     7.72       0.00
chroma_shift           5     2.60     2.65     2.67       2.54
slice_glitch           5     0.03     0.08     0.09       0.01
crt overlay            -     0.70     0.72     0.73
moire overlay          -     0.00     0.00     0.00
sum of the effects above at max + crt + moire: 75.79 ms
whole pipeline, all knobs 1023  mean   86.85  p95   87.76  max  100.68 ms  -> at most 11.5 frames per second
whole pipeline, all knobs 512   mean   56.71  p95   58.82  max   59.01 ms  -> at most 17.6 frames per second
whole pipeline, all knobs 0     mean    0.74  p95    0.77  max    0.78 ms  -> at most 1346.6 frames per second
```

### Pi results

- **Timestamp:** 2026-12-06 12:41:56
- **Mode:** pi
- **`tuning.py` hash:** `275a7e187eeade13`

| Check | Result |
|---|---|
| T1 py_compile | PASS |
| T2 import + startup | PASS |
| T4 digest | PASS |
| T11 ledger + warmup | FAIL |
| T5 timing | PASS |

**Thresholds used:**
- Proposal P7 (Plan 12.5): per-effect mean <= ref + max(10%, 0.5 ms); whole pipeline@1023 <= ref + 5%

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
expected ledger: 3e516be3cf6de7e3f31cae00 | expected warmup: ba3557c4f70739fcfbb01e30
```
### `tools/baseline.py timing`
```
effect timing, 80 frames each, milliseconds per call (effect code only)
effect              knob     mean      p95      max   mean@512
scanline_ridge         3    13.10    13.16    13.18      20.09
pixellation            4     0.62     0.63     0.64       0.63
vertical_roll          1     0.07     0.08     0.08       0.00
signal_drift           1     1.44     1.48     1.49       1.41
fisheye                1     7.97     8.01     8.09       0.00
contour_ripple         1     5.33     5.39     5.42       0.00
melt                   4    15.94    16.27    16.52       2.97
data_mosh              4     0.26     0.28     0.29       0.23
packet_corruption      5     1.07     2.22     2.29       1.50
block_shuffle          5     0.22     0.53     1.01       0.00
ascii_matrix           0     7.65     7.76     7.93       7.53
bitwise_databend       5     2.74     2.78     2.80       0.00
posterize              2     8.35     8.41     8.69       8.25
chroma_bleed           5     7.06     7.66     7.69       0.00
chroma_shift           5     2.63     2.68     2.70       2.56
slice_glitch           5     0.03     0.08     0.09       0.01
crt overlay            -     0.70     0.71     0.73
moire overlay          -     0.00     0.00     0.00
sum of the effects above at max + crt + moire: 75.19 ms
whole pipeline, all knobs 1023  mean   87.36  p95   88.22  max  100.90 ms  -> at most 11.4 frames per second
whole pipeline, all knobs 512   mean   55.76  p95   56.95  max   57.09 ms  -> at most 17.9 frames per second
whole pipeline, all knobs 0     mean    0.74  p95    0.77  max    0.83 ms  -> at most 1344.9 frames per second
```

### Pi results

- **Timestamp:** 2026-12-06 13:17:04
- **Mode:** pi
- **`tuning.py` hash:** `275a7e187eeade13`

| Check | Result |
|---|---|
| T6 live | FAIL |

**Thresholds used:**
- D27 (Plan 12.5), median of 3 runs: FPS >= 90% of reference, RSS <= +10 MB, temperature <= +3 C for max and idle

### `tools/baseline.py pi-check --live --runs 3`
```
FAIL live: cannot reach http://localhost:5000/state (<urlopen error [Errno 111] Connection refused>)
```

### Pi results

- **Timestamp:** 2026-12-06 13:41:58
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
run 1 max: {'fps': 0.0, 'rss': 307.06, 'temp': 63.1, 'elapsed': 60.00810933113098}
run 1 idle: {'fps': 14.888079277775796, 'rss': 324.25, 'temp': 60.4, 'elapsed': 60.001938819885254}
run 2 max: {'fps': 5.551740628238715, 'rss': 325.66, 'temp': 62.6, 'elapsed': 60.00818181037903}
run 2 idle: {'fps': 14.905632444688987, 'rss': 327.66, 'temp': 61.5, 'elapsed': 60.00497627258301}
run 3 max: {'fps': 5.584994151681006, 'rss': 327.19, 'temp': 63.1, 'elapsed': 60.00542664527893}
run 3 idle: {'fps': 14.904572737838887, 'rss': 340.05, 'temp': 59.8, 'elapsed': 60.00429725646973}
memory_rss_mb after captures: {3: 339.25, 6: 339.25, 10: 339.25}
max fps: PASS; median=5.55, reference=5.50
max rss: PASS; median=325.66, reference=331.14
max temp: PASS; median=63.10, reference=62.00
idle fps: PASS; median=14.90, reference=14.90
idle rss: PASS; median=327.66, reference=331.55
idle temp: PASS; median=60.40, reference=59.80
median readings: {'max': {'fps': 5.551740628238715, 'rss': 325.66, 'temp': 63.1}, 'idle': {'fps': 14.904572737838887, 'rss': 327.66, 'temp': 60.4}}
```

---

## C. Manual runs and diagnostics

### CostRecal manual live readings (mid-knob positions)

```
frame_id A/B: 11541 12061 | last_frame_time A/B: 1796553767.0963993 1796553827.0787458
FPS: 8.67   (over 60.0 s of booth time, 60.0 s on the clock)
memory_rss_mb: 338.28 | cpu_temp: 64.2'C
frame_id A/B: 12475 12935 | last_frame_time A/B: 1796553876.2629502 1796553936.3112497
FPS: 7.66   (over 60.0 s of booth time, 60.0 s on the clock)
memory_rss_mb: 339.52 | cpu_temp: 65.9'C
frame_id A/B: 14525 14890 | last_frame_time A/B: 1796554150.7131488 1796554210.6941192
FPS: 6.09   (over 60.0 s of booth time, 60.0 s on the clock)
memory_rss_mb: 342.67 | cpu_temp: 65.3'C
```

---

## E. Acceptance

- Status line in section 0 is the acceptance record. Waivers, reference updates and the merge commit are noted there. (New stages: fill in the template of plan 13.7.)
