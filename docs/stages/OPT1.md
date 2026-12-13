# OPT1: effects optimization phase 1 (A1 ASCII, A3 Chroma Bleed, A4 Bitwise Databend; pixel-identical)

> One consolidated record per stage (plan v5, section 13). Merged on 9 Dec 2026 from the MacBook and Pi copies; nothing was removed, sections were renamed (`Pi results (sandbox)` became `Sandbox results (MacBook)`).

## 0. Record

| | |
|---|---|
| **Status** | ACCEPTED 8 Dec 2026, merged to dev (`ba5ab14`) |

- A5 (Signal Drift) dropped: measured slower
- Pixel digest unchanged (Mac `d84ed20a07e6e5b9f6b05560`, Pi `26e04a98e011eb3979c89bfd`); 27 differential scenes identical
- Same-day Pi timing: effects sum / whole pipeline at max 75.64 / 87.06 ms before, 71.93 / 83.80 ms after; live FPS 5.80 / 14.90

---

## A. Stage brief, proposal, report and sandbox record (MacBook)

Status: **IMPLEMENTED on `stage/OPT1` (MacBook sandbox verified; waiting for Pi merge-window verification).**
Drafted: 2 Dec 2026, in the planning chat, from the report `glitchbooth-effects-optimization-report.md` and `docs/PLAN.md` v2.4.
Implemented: 7 Dec 2026, on `stage/OPT1` branched from `dev @ 67e1cc8` (tag `pre-OPT1`).
Lane: **E** (effects). It never touches lane S files and never touches `tuning.py`.
Plan name: this is **Opt-A** in `PLAN.md` (D67); the ID `OPT1` is used in this file, use whichever you prefer. **Difference from the plan text: A5 (Signal Drift) is dropped** (decision D-1), so Opt-A is A1, A3 and A4.

---

## Stage brief (plan 13.2)

```
STAGE BRIEF OPT1   plan v2.4   base: dev @ 67e1cc8 (tag pre-OPT1)   tuning.py hash: 275a7e187eeade13   (agent: no git, no AGENTS.md)
Goal (one sentence): make Chroma Bleed, ASCII Matrix and Bitwise Databend cheaper per frame with output that is
  byte-for-byte identical (pixel digest unchanged), without changing any tunable, name or look.
Files the agent may change:   core/effects/ascii_matrix.py, core/effects/chroma_bleed.py, core/effects/bitwise_databend.py
Files it must not touch:      tuning.py, core/pipeline.py, core/effects/* (all others), tools/*, server.py, every lane S file, docs other than docs/stages/OPT1.md
Decisions already made (with the reason):
  - Pixel-identical only (Tier A). Digest must stay equal; owner rule 2 of the parallel-run rules.
  - Signal Drift (A5) is NOT in this stage: measured, it does not pay (section 1, decision D-1).
Open decisions: none (the agent stops and asks if it finds one). The ones below carry a recommended default.
Names that must stay importable (12.6): apply_ascii_matrix, _acts_ascii_matrix, init_ascii_tiles, apply_chroma_bleed,
  _acts_chroma_bleed, apply_bitwise_databend, _acts_bitwise_databend, and every module-level constant that exists today.
Tests the agent runs (IDs) and the pass rule: T1, T2, T4 (sandbox before = after), T10, T11 (equal), plus
  proof.py side-effects, cycles, undefined; and the throwaway differential check of Appendix A (all identical).
Negative tests (T9): a bad value in tuning for the touched effects still disables the effect, not the booth (nothing changes there; shown once).
Phase 1 first: write the Proposal and wait for APPROVED OPT1.
Stop rule: anything outside the files above is stopped and reported, not done.
```

## Plain-language summary

1. Three effects waste time on housekeeping: a full-picture yes/no mask in ASCII Matrix (sparks), a slow gather in Chroma Bleed (colour slabs), and temporary copies in Bitwise Databend (the sideways shifts and a constant bit pattern).
2. This stage replaces exactly those spots with cheaper equivalents. Every changed line was proven to give the **same bytes** as the old line, on 27 test scenes (about 2,400 frames) including odd settings and options that are off today.
3. Nothing about the look, the knobs, the tuning values, the names or the order of random numbers changes. The pixel digest must come out identical.
4. Measured in the author's sandbox (an x86 machine, about twice as fast as the Pi): ASCII 3.03 to 2.39 ms, Chroma Bleed 2.86 to 1.81 ms, Bitwise Databend 1.23 to 0.88 ms. Together about 2 ms there. **On the Pi I expect roughly 3 to 4 ms of the 87 ms at max knobs** (an estimate, not a measurement). You will not see it by eye; it is the first small, safe step of the series.
5. Memory stays about the same (one flat colour buffer is added, one constant-pattern buffer is removed).
6. Signal Drift was tested too (it was on the list as A5) and is **left out**: the faster-looking version was identical but slower.
7. It touches only three effect files and no tuning, so it cannot disturb the cost recalibration agent or any split stage, and it can wait on a branch until you have a free window.
8. Pi tests only in a window (section 0): after a split stage is accepted and before the next one takes its BEFORE.
9. Rollback: one git revert (or `git switch dev` on the Pi). Nothing else is affected.
10. Phases after this one (Melt, tools, Tier B, weakening) are in section 9. None of them starts without its own proposal.

---

## 1. Scope

### In scope (three files)

| ID | File | What | Why it is safe |
|---|---|---|---|
| A1 | `core/effects/ascii_matrix.py` | Spark colouring: build the mask with in-place OpenCV passes and copy a flat colour through it | Same pixels as the boolean-mask line it replaces |
| A3 | `core/effects/chroma_bleed.py` | Colour slabs: gather the two colour planes of a pixel as one 16-bit value, with a flat precomputed index | Same bytes as the `take_along_axis` line it replaces |
| A4 | `bitwise_databend.py` | Sideways shifts written straight into the work buffer (no temporary copies); the constant bit pattern passed as a constant instead of a filled picture | Same bytes as `np.roll` plus the filled buffer |

### Not in scope (listed, not done)
- **A5 Signal Drift** (decision D-1: dropped).
- Melt (A2, A2b), the remaining clean-ups (A6, A7, A8), all Tier B items, and all weakening options: later phases.
- Any change to tunables, labels, costs, windows, the pipeline, tools or the server.

---

## Report (plan 13.3)

### 1. Summary & Hashes

Implemented OPT1 (`A1`, `A3`, `A4`) on branch `stage/OPT1` (from `dev @ 67e1cc8`, tag `pre-OPT1`). Only the three permitted effect files were modified; `tuning.py` was not touched.

| File | Before SHA-256 (first 16) | Before Lines | After SHA-256 (first 16) | After Lines |
|---|---|---|---|---|
| `tuning.py` | `275a7e187eeade13` | — | `275a7e187eeade13` | — (unchanged) |
| `core/effects/ascii_matrix.py` | `4d297624edbbaefa` | 233 | `1d800853575df687` | 238 |
| `core/effects/chroma_bleed.py` | `9411d16301037032` | 150 | `e2b9d96cd0ec5e6a` | 157 |
| `core/effects/bitwise_databend.py` | `c9c50a8e54c1fed8` | 91 | `435106ab234baf78` | 107 |

All three after-hashes and line counts match the proposal's expected values identically.

### 2. Reference search (Risk R-6)

Searched all `.py` files in the repository for `slab_idx` and `.bits`:
- `slab_idx` appears only in `core/effects/chroma_bleed.py`
- `.bits` appears only in `core/effects/bitwise_databend.py` (no other project file references `self.bits`)

### 3. MacBook Sandbox Verification Results

Environment: `/Users/gelerli/Desktop/glitch-booth-git/venv/bin/python` (MacBook sandbox).

| Check | Result | Output / Evidence |
|---|---|---|
| **T1** (`py_compile` on `server.py`, `core/`, `config/`, `ops/`) | **PASS** | `T1_PY_COMPILE_OK` (exit code 0) |
| **T2** (`import core.pipeline, tuning`) | **PASS** | `disabled effects: []`, no `[CONFIG]` warnings |
| **T3 / T10** (`tools/proof.py`) | **PASS** | `effects` PASS (17 settings, alphabetical imports, guards, smoke calls), `side-effects` PASS (core, 26 files, 0 exceptions), `cycles` PASS (44 modules), `undefined` PASS (46 files), `imports-exist` PASS (44 files), `loggers` PASS (4 known exceptions), `layering` PASS (44 files) |
| **T4** (`tools/baseline.py digest`) | **PASS (EQUAL)** | BEFORE: `d84ed20a07e6e5b9f6b05560` (275 frames) / AFTER: `d84ed20a07e6e5b9f6b05560` (275 frames) |
| **T11** (`tools/baseline.py ledger`) | **PASS (EQUAL)** | BEFORE: `0c768d564d82eac4623d2586` (60 vectors) / AFTER: `0c768d564d82eac4623d2586` (60 vectors) |
| **T9** (negative test, bad tuning value) | **PASS** | Tested `BLEED_SLAB_ROWS_PX = 0` in an isolated `/tmp` copy: logged `[CONFIG] BLEED_SLAB_ROWS_PX=0 would crash the booth (must be at least 2): the chroma_bleed effect is switched off for this run`, `DISABLED_EFFECTS = ['chroma_bleed']`, exit code 0 |
| **Appendix A differential check** (27 scenes, 90 frames each, `pre-OPT1` vs working copy) | **PASS** | **27 of 27 scenes IDENTICAL** (`ALL IDENTICAL`), covering ASCII Matrix (6 scenes), Chroma Bleed (11 scenes, slabs on/off, trail, long, noise on/off), Bitwise Databend (10 scenes, xor/or/and, noise off, zero/negative/huge shifts, 1 & 8 planes). Temp directory deleted afterwards. |

Startup record & thread manifest: unchanged (no new imports, threads, or log lines; only `ASCII_SPARK_SOLID` added as a preallocated buffer in `ascii_matrix.py`).

Labels list (unchanged): `['ASCII Matrix', 'Signal Drift', 'Posterize', 'Scanline Ridge', 'Pixel Damage', 'Chroma Shift']`
Wiring (unchanged): `0:ascii_matrix|1:signal_drift+contour_ripple+fisheye+vertical_roll|2:posterize|3:scanline_ridge|4:pixel_damage+melt+data_mosh|5:chroma_shift+slice_glitch+packet_corruption+block_shuffle+chroma_bleed+bitwise_databend`

### 4. What could not be tested on the MacBook

- All Raspberry Pi checks: `pi-check OPT1` (T4 against Pi reference), `pi-check OPT1 --timing` (T5 per-effect timings), `pi-check OPT1 --live --runs 3 --diag --label preview-open` (T6), and the 10–15 minute soak / booth hardware checks (camera, serial knobs, thermal printer, ImageKit upload).
- Pi's OpenCV / NumPy versions (Risk R-1: verified by `pi-check OPT1` T4 on the Pi).

### 5. How to test it on the booth (Pi merge window)

1. `cd /home/glitchbooth/glitchbooth && sudo systemctl stop glitchbooth.service`
2. BEFORE on `dev`: `LOG_DIR=/tmp/gb_check .venv/bin/python tools/baseline.py pi-check OPT1 --before` and `... --timing`
3. AFTER on `stage/OPT1`: `git switch stage/OPT1 && git pull --ff-only && LOG_DIR=/tmp/gb_check .venv/bin/python tools/baseline.py pi-check OPT1` and `... --timing`
4. `sudo systemctl start glitchbooth.service`, open one preview tab, run `... pi-check OPT1 --live --runs 3 --diag --label preview-open`
5. Sweep knobs 0 and 5 (ASCII sparks, Chroma Bleed slabs/trails, Bitwise Databend), test all knobs at max for 1 minute, and do one capture/print/upload.

---

## B. Pi record (results appended by `pi-check` on the Pi)

### Source: Pi, OPT1

### Pi results — BEFORE

- **Timestamp:** 2026-12-07 12:42:17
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

- **Timestamp:** 2026-12-07 12:43:10
- **Mode:** pi
- **`tuning.py` hash:** `275a7e187eeade13`

| Check | Result |
|---|---|
| T1 py_compile | PASS |
| T2 import + startup | PASS |
| T4 digest | PASS |
| T11 ledger + warmup | PASS |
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
expected ledger: 0c768d564d82eac4623d2586 | expected warmup: ba3557c4f70739fcfbb01e30
```
### `tools/baseline.py timing`
```
effect timing, 80 frames each, milliseconds per call (effect code only)
effect              knob     mean      p95      max   mean@512
scanline_ridge         3    13.07    13.12    13.18      20.25
pixellation            4     0.62     0.63     0.66       0.63
vertical_roll          1     0.08     0.08     0.08       0.00
signal_drift           1     1.44     1.47     1.57       1.40
fisheye                1     7.97     8.02     8.05       0.00
contour_ripple         1     5.28     5.33     5.37       0.00
melt                   4    15.99    16.37    16.54       2.96
data_mosh              4     0.24     0.26     0.27       0.22
packet_corruption      5     1.25     1.84     1.91       0.52
block_shuffle          5     0.22     0.55     1.00       0.00
ascii_matrix           0     7.65     7.76     7.88       7.52
bitwise_databend       5     2.78     2.83     2.86       0.00
posterize              2     8.65     8.70     8.77       8.57
chroma_bleed           5     7.05     7.63     7.67       0.00
chroma_shift           5     2.63     2.68     2.71       2.57
slice_glitch           5     0.03     0.08     0.11       0.01
crt overlay            -     0.70     0.72     0.73
moire overlay          -     0.00     0.00     0.00
sum of the effects above at max + crt + moire: 75.64 ms
whole pipeline, all knobs 1023  mean   87.06  p95   88.08  max   88.60 ms  -> at most 11.5 frames per second
whole pipeline, all knobs 512   mean   56.55  p95   58.56  max   58.73 ms  -> at most 17.7 frames per second
whole pipeline, all knobs 0     mean    0.74  p95    0.76  max    0.77 ms  -> at most 1354.4 frames per second
```

### Pi results

- **Timestamp:** 2026-12-07 12:52:43
- **Mode:** pi
- **`tuning.py` hash:** `275a7e187eeade13`

| Check | Result |
|---|---|
| T6 live | PASS |

**Thresholds used:**
- D27 (Plan 12.5), median of 1 runs: FPS >= 90% of reference, RSS <= +10 MB, temperature <= +3 C for max and idle

### `tools/baseline.py pi-check --live --runs 1`
```
Service control: the tool does not start or stop the service.
run 1 max: {'fps': 5.662276447991193, 'frame_id_advanced': True, 'rss': 322.98, 'temp': 63.7, 'elapsed': 60.003055572509766}
run 1 idle: {'fps': 14.887731231035621, 'frame_id_advanced': True, 'rss': 314.62, 'temp': 59.8, 'elapsed': 60.0022714138031}
memory_rss_mb after captures: {3: 328.67, 6: 328.67, 10: 328.67}
max fps: PASS; median=5.66, reference=5.50
max rss: PASS; median=322.98, reference=331.14
max temp: PASS; median=63.70, reference=62.00
idle fps: PASS; median=14.89, reference=14.90
idle rss: PASS; median=314.62, reference=331.55
idle temp: PASS; median=59.80, reference=59.80
median readings: {'max': {'fps': 5.662276447991193, 'rss': 322.98, 'temp': 63.7}, 'idle': {'fps': 14.887731231035621, 'rss': 314.62, 'temp': 59.8}}
```

### Pi results

- **Timestamp:** 2026-12-07 12:57:56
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

- **Timestamp:** 2026-12-07 12:59:56
- **Mode:** pi
- **`tuning.py` hash:** `275a7e187eeade13`

| Check | Result |
|---|---|
| T1 py_compile | PASS |
| T2 import + startup | PASS |
| T4 digest | PASS |
| T11 ledger + warmup | PASS |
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
expected ledger: 0c768d564d82eac4623d2586 | expected warmup: ba3557c4f70739fcfbb01e30
```
### `tools/baseline.py timing`
```
effect timing, 80 frames each, milliseconds per call (effect code only)
effect              knob     mean      p95      max   mean@512
scanline_ridge         3    13.26    13.32    13.48      20.29
pixellation            4     0.62     0.63     0.64       0.63
vertical_roll          1     0.08     0.08     0.08       0.00
signal_drift           1     1.44     1.47     1.49       1.41
fisheye                1     8.00     8.05     8.16       0.00
contour_ripple         1     5.27     5.32     5.43       0.00
melt                   4    15.88    16.24    17.33       2.91
data_mosh              4     0.22     0.24     0.27       0.21
packet_corruption      5     1.26     1.80     1.86       1.55
block_shuffle          5     0.22     0.54     1.05       0.00
ascii_matrix           0     7.29     7.45     7.58       7.29
bitwise_databend       5     1.88     1.93     2.11       0.00
posterize              2     8.58     8.64     8.70       8.50
chroma_bleed           5     4.59     5.50     5.56       0.00
chroma_shift           5     2.61     2.66     2.71       2.55
slice_glitch           5     0.03     0.08     0.09       0.01
crt overlay            -     0.70     0.72     0.75
moire overlay          -     0.00     0.00     0.00
sum of the effects above at max + crt + moire: 71.93 ms
whole pipeline, all knobs 1023  mean   83.80  p95   84.84  max   88.74 ms  -> at most 11.9 frames per second
whole pipeline, all knobs 512   mean   56.00  p95   57.12  max   57.21 ms  -> at most 17.9 frames per second
whole pipeline, all knobs 0     mean    0.74  p95    0.76  max    0.78 ms  -> at most 1351.9 frames per second
```

### Pi results

- **Timestamp:** 2026-12-07 13:14:51
- **Mode:** pi
- **`tuning.py` hash:** `275a7e187eeade13`

| Check | Result |
|---|---|
| T6 live | PASS |

**Thresholds used:**
- D27 (Plan 12.5), median of 3 runs: FPS >= 90% of reference, RSS <= +10 MB, temperature <= +3 C for max and idle

### `tools/baseline.py pi-check --live --runs 3 --diag --label preview-open`
```
Service control: the tool does not start or stop the service.
run 1 max: {'fps': 5.801938680901833, 'frame_id_advanced': True, 'rss': 328.17, 'temp': 63.1, 'elapsed': 60.005773305892944}
=== RUN 1/3 MAX diagnostics [preview-open] ===
top -H, second snapshot (first 25 lines):
top - 13:03:24 up  2:19,  1 user,  load average: 1.41, 0.88, 0.79
Threads: 181 total,   3 running, 178 sleeping,   0 stopped,   0 zombie
%Cpu(s): 45.3 us,  2.4 sy,  0.2 ni, 51.2 id,  0.0 wa,  0.0 hi,  1.0 si,  0.0 st 
MiB Mem :    988.5 total,    133.2 free,    477.6 used,    461.4 buff/cache     
MiB Swap:    988.0 total,    962.0 free,     25.9 used.    510.9 avail Mem 

    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND
   4486 glitchb+  20   0 2541360 336048  99792 R  99.4  33.2   1:33.01 python
   4498 glitchb+  20   0 2541360 336048  99792 R  73.1  33.2   0:28.12 python
   4499 glitchb+  20   0 2541360 336048  99792 S   3.2  33.2   0:02.60 python
   3970 root       0 -20       0      0      0 I   3.0   0.0   0:10.78 kworker/u17:1-uvcvideo
   3984 root       0 -20       0      0      0 I   2.6   0.0   0:08.67 kworker/u17:2-uvcvideo
   4506 glitchb+  20   0 2541360 336048  99792 S   1.6  33.2   0:01.45 python
   3480 root       0 -20       0      0      0 I   1.2   0.0   0:14.88 kworker/u17:5-uvcvideo
   4517 glitchb+  20   0 2541360 336048  99792 S   1.2  33.2   0:00.82 SDLAudioP2
   4477 root      20   0       0      0      0 I   0.4   0.0   0:00.08 kworker/0:3-events
   4516 glitchb+  39  19 2541360 336048  99792 S   0.4  33.2   0:00.38 SDLHotplugALSA
      1 root      20   0   26000  14416  10144 S   0.2   1.4   0:04.83 systemd
     16 root      20   0       0      0      0 I   0.2   0.0   0:12.12 rcu_preempt
    477 root      20   0       0      0      0 S   0.2   0.0   0:00.81 brcmf_wdog/mmc1:0001:1
   3982 root      20   0       0      0      0 I   0.2   0.0   0:01.14 kworker/u16:3-v3d_render
   4220 root      20   0       0      0      0 I   0.2   0.0   0:00.39 kworker/u16:4-v3d_bin
   4500 glitchb+  20   0 2541360 336048  99792 S   0.2  33.2   0:00.10 python
   4508 glitchb+  20   0 2541360 336048  99792 S   0.2  33.2   0:00.03 python
   4512 glitchb+  20   0 2541360 336048  99792 S   0.2  33.2   0:00.04 python
whole-system top, second snapshot (header and first 15 processes):
top - 13:03:29 up  2:19,  1 user,  load average: 1.46, 0.90, 0.80
Tasks: 149 total,   2 running, 147 sleeping,   0 stopped,   0 zombie
%Cpu(s): 44.6 us,  2.4 sy,  0.1 ni, 51.9 id,  0.0 wa,  0.0 hi,  1.0 si,  0.0 st 
MiB Mem :    988.5 total,    133.2 free,    477.5 used,    461.7 buff/cache     
MiB Swap:    988.0 total,    962.0 free,     25.9 used.    511.0 avail Mem 

    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND
   4486 glitchb+  20   0 2541360 336048  99792 R 179.4  33.2   2:16.62 python
   4354 root       0 -20       0      0      0 I   2.4   0.0   0:01.89 kworker/u17:0-uvcvideo
   3984 root       0 -20       0      0      0 I   2.2   0.0   0:08.78 kworker/u17:2-uvcvideo
   3970 root       0 -20       0      0      0 I   1.6   0.0   0:10.86 kworker/u17:1-uvcvideo
   3480 root       0 -20       0      0      0 I   0.6   0.0   0:14.91 kworker/u17:5-uvcvideo
     16 root      20   0       0      0      0 I   0.2   0.0   0:12.13 rcu_preempt
   3982 root      20   0       0      0      0 I   0.2   0.0   0:01.15 kworker/u16:3-v3d_render
   4220 root      20   0       0      0      0 I   0.2   0.0   0:00.41 kworker/u16:4-v3d_render
      1 root      20   0   26000  14416  10144 S   0.0   1.4   0:04.83 systemd
      2 root      20   0       0      0      0 S   0.0   0.0   0:00.01 kthreadd
      3 root      20   0       0      0      0 S   0.0   0.0   0:00.00 pool_workqueue_release
      4 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-rcu_gp
      5 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-sync_wq
      6 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-kvfree_rcu_reclaim
      7 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-slub_flushwq
vcgencmd samples (three each):
sample 1 get_throttled: throttled=0x0
sample 1 measure_clock arm: frequency(0)=2400037120
sample 1 measure_temp: temp=64.2'C
sample 2 get_throttled: throttled=0x0
sample 2 measure_clock arm: frequency(0)=2400023808
sample 2 measure_temp: temp=63.1'C
sample 3 get_throttled: throttled=0x0
sample 3 measure_clock arm: frequency(0)=2400033792
sample 3 measure_temp: temp=63.1'C
kernel under-voltage/throttling check: no matching lines found
run 1 idle: {'fps': 14.904443587851338, 'frame_id_advanced': True, 'rss': 339.33, 'temp': 60.4, 'elapsed': 60.005085706710815}
=== RUN 1/3 IDLE diagnostics [preview-open] ===
top -H, second snapshot (first 25 lines):
top - 13:05:13 up  2:20,  2 users,  load average: 1.69, 1.20, 0.92
Threads: 184 total,   2 running, 182 sleeping,   0 stopped,   0 zombie
%Cpu(s): 23.6 us,  1.9 sy,  0.1 ni, 73.7 id,  0.0 wa,  0.0 hi,  0.6 si,  0.0 st 
MiB Mem :    988.5 total,    141.4 free,    495.5 used,    435.5 buff/cache     
MiB Swap:    988.0 total,    962.0 free,     25.9 used.    493.0 avail Mem 

    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND
   4486 glitchb+  20   0 2541360 347536  96384 R  81.8  34.3   3:18.26 python
   4498 glitchb+  20   0 2541360 347536  96384 S   6.2  34.3   1:29.80 python
   4499 glitchb+  20   0 2541360 347536  96384 S   2.4  34.3   0:05.91 python
   3984 root       0 -20       0      0      0 I   2.0   0.0   0:09.80 kworker/u17:2-uvcvideo
   3480 root       0 -20       0      0      0 I   1.6   0.0   0:16.35 kworker/u17:5-uvcvideo
   4354 root       0 -20       0      0      0 I   1.6   0.0   0:03.68 kworker/u17:0-uvcvideo
   4506 glitchb+  20   0 2541360 347536  96384 S   1.2  34.3   0:03.08 python
   4517 glitchb+  20   0 2541360 347536  96384 S   0.6  34.3   0:01.81 SDLAudioP2
   1974 glitchb+  20   0   22272   7248   5040 S   0.4   0.7   0:01.54 sshd-session
   3970 root       0 -20       0      0      0 I   0.4   0.0   0:12.12 kworker/u17:1-uvcvideo
   4516 glitchb+  39  19 2541360 347536  96384 S   0.4  34.3   0:00.90 SDLHotplugALSA
   4659 root      20   0       0      0      0 I   0.4   0.0   0:00.03 kworker/0:1-events_power_efficient
     16 root      20   0       0      0      0 I   0.2   0.0   0:12.36 rcu_preempt
     64 root      20   0       0      0      0 S   0.2   0.0   0:00.20 kswapd0
   4500 glitchb+  20   0 2541360 347536  96384 S   0.2  34.3   0:00.24 python
   4502 glitchb+  20   0 2541360 347536  96384 S   0.2  34.3   0:00.07 python
   4630 root      20   0       0      0      0 I   0.2   0.0   0:00.12 kworker/u16:0-v3d_render
      1 root      20   0   26000  14352  10080 S   0.0   1.4   0:04.88 systemd
whole-system top, second snapshot (header and first 15 processes):
top - 13:05:18 up  2:21,  2 users,  load average: 1.55, 1.18, 0.92
Tasks: 151 total,   1 running, 150 sleeping,   0 stopped,   0 zombie
%Cpu(s): 23.0 us,  1.7 sy,  0.1 ni, 74.8 id,  0.0 wa,  0.0 hi,  0.5 si,  0.0 st 
MiB Mem :    988.5 total,    143.6 free,    493.4 used,    435.5 buff/cache     
MiB Swap:    988.0 total,    962.0 free,     25.9 used.    495.1 avail Mem 

    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND
   4486 glitchb+  20   0 2541360 347536  96384 S  92.2  34.3   5:06.07 python
   3984 root       0 -20       0      0      0 I   1.8   0.0   0:09.89 kworker/u17:2-uvcvideo
   4354 root       0 -20       0      0      0 I   1.8   0.0   0:03.77 kworker/u17:0-uvcvideo
   3480 root       0 -20       0      0      0 I   1.4   0.0   0:16.42 kworker/u17:5-uvcvideo
      1 root      20   0   26000  14352  10080 S   0.2   1.4   0:04.89 systemd
     16 root      20   0       0      0      0 I   0.2   0.0   0:12.37 rcu_preempt
     93 root     -51   0       0      0      0 S   0.2   0.0   0:00.24 irq/161-mmc1
    644 avahi     20   0    6064   3472   2928 S   0.2   0.3   0:01.56 avahi-daemon
   3982 root      20   0       0      0      0 I   0.2   0.0   0:01.36 kworker/u16:3-v3d_render
   4630 root      20   0       0      0      0 I   0.2   0.0   0:00.13 kworker/u16:0-v3d_render
   4659 root      20   0       0      0      0 I   0.2   0.0   0:00.04 kworker/0:1-events
      2 root      20   0       0      0      0 S   0.0   0.0   0:00.01 kthreadd
      3 root      20   0       0      0      0 S   0.0   0.0   0:00.00 pool_workqueue_release
      4 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-rcu_gp
      5 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-sync_wq
vcgencmd samples (three each):
sample 1 get_throttled: throttled=0x0
sample 1 measure_clock arm: frequency(0)=2400027136
sample 1 measure_temp: temp=60.9'C
sample 2 get_throttled: throttled=0x0
sample 2 measure_clock arm: frequency(0)=2400037120
sample 2 measure_temp: temp=60.9'C
sample 3 get_throttled: throttled=0x0
sample 3 measure_clock arm: frequency(0)=2400017408
sample 3 measure_temp: temp=60.4'C
kernel under-voltage/throttling check: no matching lines found
run 2 max: {'fps': 5.9017432379001225, 'frame_id_advanced': True, 'rss': 323.69, 'temp': 63.7, 'elapsed': 60.00616669654846}
=== RUN 2/3 MAX diagnostics [preview-open] ===
top -H, second snapshot (first 25 lines):
top - 13:07:28 up  2:23,  3 users,  load average: 1.32, 1.21, 0.97
Threads: 187 total,   2 running, 185 sleeping,   0 stopped,   0 zombie
%Cpu(s): 45.1 us,  2.5 sy,  0.1 ni, 51.4 id,  0.0 wa,  0.0 hi,  1.0 si,  0.0 st 
MiB Mem :    988.5 total,    163.2 free,    480.7 used,    428.6 buff/cache     
MiB Swap:    988.0 total,    962.0 free,     25.9 used.    507.9 avail Mem 

    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND
   4762 glitchb+  20   0 2540976 323072  96320 R  99.4  31.9   0:45.61 python
   4773 glitchb+  20   0 2540976 323072  96320 S  72.5  31.9   0:15.78 python
   4774 glitchb+  20   0 2540976 323072  96320 S   3.2  31.9   0:01.24 python
   3984 root       0 -20       0      0      0 I   2.2   0.0   0:11.13 kworker/u17:2-uvcvideo
   3970 root       0 -20       0      0      0 I   2.0   0.0   0:13.34 kworker/u17:1-uvcvideo
   4354 root       0 -20       0      0      0 I   2.0   0.0   0:05.38 kworker/u17:0-uvcvideo
   4782 glitchb+  20   0 2540976 323072  96320 S   1.6  31.9   0:00.19 python
   3480 root       0 -20       0      0      0 I   1.2   0.0   0:18.02 kworker/u17:5-uvcvideo
   4793 glitchb+  20   0 2540976 323072  96320 S   1.2  31.9   0:00.38 SDLAudioP2
   4792 glitchb+  39  19 2540976 323072  96320 S   0.8  31.9   0:00.18 SDLHotplugALSA
   4630 root      20   0       0      0      0 I   0.4   0.0   0:00.32 kworker/u16:0-v3d_bin
      1 root      20   0   26000  14288  10016 S   0.2   1.4   0:04.95 systemd
     15 root      20   0       0      0      0 S   0.2   0.0   0:02.27 ksoftirqd/0
     16 root      20   0       0      0      0 I   0.2   0.0   0:12.56 rcu_preempt
   1974 glitchb+  20   0   22272   7248   5040 S   0.2   0.7   0:01.57 sshd-session
   4477 root      20   0       0      0      0 I   0.2   0.0   0:00.39 kworker/0:3-events
   4769 glitchb+  20   0 2540976 323072  96320 S   0.2  31.9   0:00.03 python
   4776 glitchb+  20   0 2540976 323072  96320 S   0.2  31.9   0:00.05 python
whole-system top, second snapshot (header and first 15 processes):
top - 13:07:33 up  2:23,  3 users,  load average: 1.30, 1.20, 0.97
Tasks: 155 total,   2 running, 153 sleeping,   0 stopped,   0 zombie
%Cpu(s): 44.4 us,  2.1 sy,  0.1 ni, 52.7 id,  0.0 wa,  0.0 hi,  0.8 si,  0.0 st 
MiB Mem :    988.5 total,    162.5 free,    481.3 used,    428.6 buff/cache     
MiB Swap:    988.0 total,    962.0 free,     25.9 used.    507.2 avail Mem 

    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND
   4762 glitchb+  20   0 2540976 323936  96320 R 178.4  32.0   1:13.95 python
   3984 root       0 -20       0      0      0 I   2.6   0.0   0:11.27 kworker/u17:2-uvcvideo
   4354 root       0 -20       0      0      0 I   1.6   0.0   0:05.46 kworker/u17:0-uvcvideo
   3480 root       0 -20       0      0      0 I   1.2   0.0   0:18.08 kworker/u17:5-uvcvideo
   3970 root       0 -20       0      0      0 I   1.2   0.0   0:13.41 kworker/u17:1-uvcvideo
     16 root      20   0       0      0      0 I   0.2   0.0   0:12.57 rcu_preempt
    477 root      20   0       0      0      0 S   0.2   0.0   0:00.95 brcmf_wdog/mmc1:0001:1
   4477 root      20   0       0      0      0 I   0.2   0.0   0:00.40 kworker/0:3-events
   4630 root      20   0       0      0      0 I   0.2   0.0   0:00.33 kworker/u16:0-v3d_render
   4812 root      20   0       0      0      0 I   0.2   0.0   0:00.04 kworker/u16:2-v3d_render
      1 root      20   0   26000  14288  10016 S   0.0   1.4   0:04.95 systemd
      2 root      20   0       0      0      0 S   0.0   0.0   0:00.01 kthreadd
      3 root      20   0       0      0      0 S   0.0   0.0   0:00.00 pool_workqueue_release
      4 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-rcu_gp
      5 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-sync_wq
vcgencmd samples (three each):
sample 1 get_throttled: throttled=0x0
sample 1 measure_clock arm: frequency(0)=2400023808
sample 1 measure_temp: temp=62.0'C
sample 2 get_throttled: throttled=0x0
sample 2 measure_clock arm: frequency(0)=2400020480
sample 2 measure_temp: temp=63.7'C
sample 3 get_throttled: throttled=0x0
sample 3 measure_clock arm: frequency(0)=2400023808
sample 3 measure_temp: temp=62.6'C
kernel under-voltage/throttling check: no matching lines found
run 2 idle: {'fps': 14.887816467880034, 'frame_id_advanced': True, 'rss': 331.98, 'temp': 60.4, 'elapsed': 60.003772258758545}
=== RUN 2/3 IDLE diagnostics [preview-open] ===
top -H, second snapshot (first 25 lines):
top - 13:09:29 up  2:25,  3 users,  load average: 1.45, 1.33, 1.05
Threads: 187 total,   3 running, 184 sleeping,   0 stopped,   0 zombie
%Cpu(s): 23.8 us,  2.4 sy,  0.1 ni, 73.2 id,  0.0 wa,  0.0 hi,  0.6 si,  0.0 st 
MiB Mem :    988.5 total,    158.1 free,    492.7 used,    421.6 buff/cache     
MiB Swap:    988.0 total,    962.0 free,     25.9 used.    495.8 avail Mem 

    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND
   4762 glitchb+  20   0 2540976 339936  96320 R  82.4  33.6   2:40.88 python
   4773 glitchb+  20   0 2540976 339936  96320 S   6.0  33.6   1:22.60 python
   3480 root       0 -20       0      0      0 R   2.2   0.0   0:19.53 kworker/u17:5-brcmf_wq/mmc1:0001:1
   4774 glitchb+  20   0 2540976 339936  96320 S   2.2  33.6   0:04.81 python
   3970 root       0 -20       0      0      0 I   2.0   0.0   0:15.11 kworker/u17:1-uvcvideo
   4354 root       0 -20       0      0      0 I   1.8   0.0   0:07.36 kworker/u17:0-uvcvideo
   4782 glitchb+  20   0 2540976 339936  96320 S   1.2  33.6   0:02.01 python
   4793 glitchb+  20   0 2540976 339936  96320 S   0.6  33.6   0:01.46 SDLAudioP2
   1974 glitchb+  20   0   22272   7248   5040 S   0.4   0.7   0:01.59 sshd-session
   4659 root      20   0       0      0      0 I   0.4   0.0   0:00.32 kworker/0:1-events
   4777 glitchb+  20   0 2540976 339936  96320 S   0.4  33.6   0:00.09 python
     16 root      20   0       0      0      0 I   0.2   0.0   0:12.82 rcu_preempt
     93 root     -51   0       0      0      0 S   0.2   0.0   0:00.32 irq/161-mmc1
   4630 root      20   0       0      0      0 I   0.2   0.0   0:00.41 kworker/u16:0-v3d_render
   4785 glitchb+  20   0 2540976 339936  96320 S   0.2  33.6   0:00.06 python
   4786 glitchb+  20   0 2540976 339936  96320 S   0.2  33.6   0:00.05 python
   4789 glitchb+  20   0 2540976 339936  96320 S   0.2  33.6   0:00.05 python
   4792 glitchb+  39  19 2540976 339936  96320 S   0.2  33.6   0:00.75 SDLHotplugALSA
whole-system top, second snapshot (header and first 15 processes):
top - 13:09:34 up  2:25,  3 users,  load average: 1.33, 1.31, 1.04
Tasks: 155 total,   2 running, 153 sleeping,   0 stopped,   0 zombie
%Cpu(s): 24.2 us,  1.4 sy,  0.1 ni, 73.9 id,  0.0 wa,  0.0 hi,  0.5 si,  0.0 st 
MiB Mem :    988.5 total,    156.8 free,    494.0 used,    422.4 buff/cache     
MiB Swap:    988.0 total,    962.0 free,     25.9 used.    494.5 avail Mem 

    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND
   4762 glitchb+  20   0 2542016 339936  96320 R  98.6  33.6   4:19.53 python
   3970 root       0 -20       0      0      0 I   2.4   0.0   0:15.23 kworker/u17:1-uvcvideo
   4354 root       0 -20       0      0      0 I   1.6   0.0   0:07.44 kworker/u17:0-brcmf_wq/mmc1:0001:1
   4810 root       0 -20       0      0      0 I   0.8   0.0   0:01.02 kworker/u17:4-uvcvideo
   3480 root       0 -20       0      0      0 I   0.6   0.0   0:19.56 kworker/u17:5-uvcvideo
     28 root      20   0       0      0      0 S   0.2   0.0   0:00.12 ksoftirqd/2
    477 root      20   0       0      0      0 S   0.2   0.0   0:01.02 brcmf_wdog/mmc1:0001:1
   4630 root      20   0       0      0      0 I   0.2   0.0   0:00.42 kworker/u16:0-v3d_render
   4659 root      20   0       0      0      0 I   0.2   0.0   0:00.34 kworker/0:1-events
   4812 root      20   0       0      0      0 I   0.2   0.0   0:00.27 kworker/u16:2-v3d_render
   4896 glitchb+  20   0   10480   5584   3248 R   0.2   0.6   0:00.01 top
      1 root      20   0   26000  14288  10016 S   0.0   1.4   0:04.99 systemd
      2 root      20   0       0      0      0 S   0.0   0.0   0:00.01 kthreadd
      3 root      20   0       0      0      0 S   0.0   0.0   0:00.00 pool_workqueue_release
      4 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-rcu_gp
vcgencmd samples (three each):
sample 1 get_throttled: throttled=0x0
sample 1 measure_clock arm: frequency(0)=2400017408
sample 1 measure_temp: temp=61.5'C
sample 2 get_throttled: throttled=0x0
sample 2 measure_clock arm: frequency(0)=2400027136
sample 2 measure_temp: temp=60.4'C
sample 3 get_throttled: throttled=0x0
sample 3 measure_clock arm: frequency(0)=2400033792
sample 3 measure_temp: temp=60.4'C
kernel under-voltage/throttling check: no matching lines found
run 3 max: {'fps': 5.695446259032781, 'frame_id_advanced': True, 'rss': 318.27, 'temp': 64.2, 'elapsed': 60.00575613975525}
=== RUN 3/3 MAX diagnostics [preview-open] ===
top -H, second snapshot (first 25 lines):
top - 13:11:34 up  2:27,  3 users,  load average: 1.43, 1.31, 1.07
Threads: 187 total,   2 running, 185 sleeping,   0 stopped,   0 zombie
%Cpu(s): 45.0 us,  2.4 sy,  0.1 ni, 51.7 id,  0.0 wa,  0.0 hi,  0.9 si,  0.0 st 
MiB Mem :    988.5 total,    156.4 free,    490.4 used,    425.7 buff/cache     
MiB Swap:    988.0 total,    962.0 free,     25.9 used.    498.1 avail Mem 

    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND
   4964 glitchb+  20   0 2558512 334336  96320 R  99.4  33.0   0:40.09 python
   4976 glitchb+  20   0 2558512 334336  96320 S  72.5  33.0   0:13.46 python
   4977 glitchb+  20   0 2558512 334336  96320 S   3.0  33.0   0:01.09 python
   3970 root       0 -20       0      0      0 I   2.4   0.0   0:16.88 kworker/u17:1-uvcvideo
   4810 root       0 -20       0      0      0 I   2.2   0.0   0:01.60 kworker/u17:4-uvcvideo
   3984 root       0 -20       0      0      0 I   2.0   0.0   0:14.37 kworker/u17:2-uvcvideo
   4984 glitchb+  20   0 2558512 334336  96320 S   1.6  33.0   0:00.46 python
   4995 glitchb+  20   0 2558512 334336  96320 S   1.0  33.0   0:00.34 SDLAudioP2
   3480 root       0 -20       0      0      0 I   0.6   0.0   0:20.38 kworker/u17:5-uvcvideo
   1974 glitchb+  20   0   22272   7248   5040 S   0.4   0.7   0:01.62 sshd-session
   4940 root      20   0       0      0      0 I   0.4   0.0   0:00.15 kworker/0:0-events
   4994 glitchb+  39  19 2558512 334336  96320 S   0.4  33.0   0:00.16 SDLHotplugALSA
     16 root      20   0       0      0      0 I   0.2   0.0   0:13.00 rcu_preempt
    477 root      20   0       0      0      0 S   0.2   0.0   0:01.09 brcmf_wdog/mmc1:0001:1
   3575 root      20   0       0      0      0 I   0.2   0.0   0:01.96 kworker/u16:1-v3d_render
   4630 root      20   0       0      0      0 I   0.2   0.0   0:00.62 kworker/u16:0-v3d_render
   4989 glitchb+  20   0 2558512 334336  96320 S   0.2  33.0   0:00.01 python
      1 root      20   0   26000  14256   9984 S   0.0   1.4   0:05.04 systemd
whole-system top, second snapshot (header and first 15 processes):
top - 13:11:39 up  2:27,  3 users,  load average: 1.47, 1.33, 1.07
Tasks: 155 total,   3 running, 152 sleeping,   0 stopped,   0 zombie
%Cpu(s): 44.8 us,  2.6 sy,  0.1 ni, 51.6 id,  0.1 wa,  0.0 hi,  1.0 si,  0.0 st 
MiB Mem :    988.5 total,    152.8 free,    494.0 used,    425.7 buff/cache     
MiB Swap:    988.0 total,    962.0 free,     25.9 used.    494.5 avail Mem 

    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND
   4964 glitchb+  20   0 2558512 335120  96320 R 179.2  33.1   1:05.83 python
   3480 root       0 -20       0      0      0 I   2.2   0.0   0:20.49 kworker/u17:5-uvcvideo
   3984 root       0 -20       0      0      0 R   1.8   0.0   0:14.47 kworker/u17:2-uvcvideo
   4810 root       0 -20       0      0      0 I   1.8   0.0   0:01.69 kworker/u17:4-uvcvideo
   3970 root       0 -20       0      0      0 I   1.2   0.0   0:16.95 kworker/u17:1-uvcvideo
   3575 root      20   0       0      0      0 I   0.4   0.0   0:01.98 kworker/u16:1-v3d_render
   4630 root      20   0       0      0      0 I   0.4   0.0   0:00.64 kworker/u16:0-v3d_render
     15 root      20   0       0      0      0 S   0.2   0.0   0:02.35 ksoftirqd/0
     16 root      20   0       0      0      0 I   0.2   0.0   0:13.01 rcu_preempt
     49 root      20   0       0      0      0 S   0.2   0.0   0:00.40 kcompactd0
    644 avahi     20   0    6064   3456   2912 S   0.2   0.3   0:01.64 avahi-daemon
   5020 glitchb+  20   0   10480   5568   3248 R   0.2   0.6   0:00.01 top
      1 root      20   0   26000  14256   9984 S   0.0   1.4   0:05.04 systemd
      2 root      20   0       0      0      0 S   0.0   0.0   0:00.01 kthreadd
      3 root      20   0       0      0      0 S   0.0   0.0   0:00.00 pool_workqueue_release
vcgencmd samples (three each):
sample 1 get_throttled: throttled=0x0
sample 1 measure_clock arm: frequency(0)=2400030464
sample 1 measure_temp: temp=62.6'C
sample 2 get_throttled: throttled=0x0
sample 2 measure_clock arm: frequency(0)=2400030464
sample 2 measure_temp: temp=64.2'C
sample 3 get_throttled: throttled=0x0
sample 3 measure_clock arm: frequency(0)=2400030464
sample 3 measure_temp: temp=64.2'C
kernel under-voltage/throttling check: no matching lines found
run 3 idle: {'fps': 14.904543234571088, 'frame_id_advanced': True, 'rss': 336.8, 'temp': 60.4, 'elapsed': 60.002357721328735}
=== RUN 3/3 IDLE diagnostics [preview-open] ===
top -H, second snapshot (first 25 lines):
top - 13:12:49 up  2:28,  3 users,  load average: 1.67, 1.43, 1.13
Threads: 186 total,   2 running, 184 sleeping,   0 stopped,   0 zombie
%Cpu(s): 23.6 us,  1.8 sy,  0.0 ni, 73.6 id,  0.0 wa,  0.0 hi,  0.9 si,  0.0 st 
MiB Mem :    988.5 total,    151.6 free,    497.2 used,    424.7 buff/cache     
MiB Swap:    988.0 total,    962.0 free,     25.9 used.    491.4 avail Mem 

    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND
   4964 glitchb+  20   0 2542992 344880  96320 R  82.0  34.1   1:52.88 python
   4976 glitchb+  20   0 2542992 344880  96320 S   6.8  34.1   1:01.72 python
   4977 glitchb+  20   0 2542992 344880  96320 S   2.4  34.1   0:03.44 python
   3984 root       0 -20       0      0      0 I   2.0   0.0   0:15.70 kworker/u17:2-uvcvideo
   4354 root       0 -20       0      0      0 I   1.8   0.0   0:10.05 kworker/u17:0-uvcvideo
   4810 root       0 -20       0      0      0 I   1.4   0.0   0:02.33 kworker/u17:4-uvcvideo
   4984 glitchb+  20   0 2542992 344880  96320 S   1.4  34.1   0:01.63 python
   4995 glitchb+  20   0 2542992 344880  96320 S   0.6  34.1   0:01.04 SDLAudioP2
   1974 glitchb+  20   0   22272   7248   5040 S   0.4   0.7   0:01.64 sshd-session
   4940 root      20   0       0      0      0 I   0.4   0.0   0:00.31 kworker/0:0-mm_percpu_wq
   4994 glitchb+  39  19 2542992 344880  96320 S   0.4  34.1   0:00.52 SDLHotplugALSA
     16 root      20   0       0      0      0 I   0.2   0.0   0:13.17 rcu_preempt
    477 root      20   0       0      0      0 S   0.2   0.0   0:01.15 brcmf_wdog/mmc1:0001:1
    693 root      20   0  343264  14688  12416 S   0.2   1.5   0:00.87 NetworkManager
   4630 root      20   0       0      0      0 I   0.2   0.0   0:00.67 kworker/u16:0-v3d_render
   4812 root      20   0       0      0      0 I   0.2   0.0   0:00.57 kworker/u16:2-v3d_render
   4978 glitchb+  20   0 2542992 344880  96320 S   0.2  34.1   0:00.14 python
   4980 glitchb+  20   0 2542992 344880  96320 S   0.2  34.1   0:00.03 python
whole-system top, second snapshot (header and first 15 processes):
top - 13:12:54 up  2:28,  3 users,  load average: 1.62, 1.43, 1.13
Tasks: 154 total,   2 running, 152 sleeping,   0 stopped,   0 zombie
%Cpu(s): 23.5 us,  1.7 sy,  0.1 ni, 74.2 id,  0.0 wa,  0.0 hi,  0.5 si,  0.0 st 
MiB Mem :    988.5 total,    152.2 free,    496.6 used,    423.7 buff/cache     
MiB Swap:    988.0 total,    962.0 free,     25.9 used.    491.9 avail Mem 

    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND
   4964 glitchb+  20   0 2541952 344880  96320 R  93.2  34.1   3:07.41 python
   3984 root       0 -20       0      0      0 I   3.0   0.0   0:15.86 kworker/u17:2-uvcvideo
   4354 root       0 -20       0      0      0 I   1.6   0.0   0:10.14 kworker/u17:0-uvcvideo
    644 avahi     20   0    6064   3456   2912 S   0.4   0.3   0:01.66 avahi-daemon
   4810 root       0 -20       0      0      0 I   0.4   0.0   0:02.36 kworker/u17:4-uvcvideo
      1 root      20   0   26000  14256   9984 S   0.2   1.4   0:05.08 systemd
     15 root      20   0       0      0      0 S   0.2   0.0   0:02.38 ksoftirqd/0
     16 root      20   0       0      0      0 I   0.2   0.0   0:13.18 rcu_preempt
     28 root      20   0       0      0      0 S   0.2   0.0   0:00.14 ksoftirqd/2
   4630 root      20   0       0      0      0 I   0.2   0.0   0:00.68 kworker/u16:0-v3d_render
   4812 root      20   0       0      0      0 I   0.2   0.0   0:00.58 kworker/u16:2-v3d_bin
   4940 root      20   0       0      0      0 I   0.2   0.0   0:00.32 kworker/0:0-events
   5069 glitchb+  20   0   10480   5584   3248 R   0.2   0.6   0:00.01 top
      2 root      20   0       0      0      0 S   0.0   0.0   0:00.01 kthreadd
      3 root      20   0       0      0      0 S   0.0   0.0   0:00.00 pool_workqueue_release
vcgencmd samples (three each):
sample 1 get_throttled: throttled=0x0
sample 1 measure_clock arm: frequency(0)=2400023808
sample 1 measure_temp: temp=62.6'C
sample 2 get_throttled: throttled=0x0
sample 2 measure_clock arm: frequency(0)=2400030464
sample 2 measure_temp: temp=62.0'C
sample 3 get_throttled: throttled=0x0
sample 3 measure_clock arm: frequency(0)=2400020480
sample 3 measure_temp: temp=61.5'C
kernel under-voltage/throttling check: no matching lines found
memory_rss_mb after captures: {3: 349.19, 6: 351.89, 10: 354.69}
max fps: PASS; median=5.80, reference=5.50
max rss: PASS; median=323.69, reference=331.14
max temp: PASS; median=63.70, reference=62.00
idle fps: PASS; median=14.90, reference=14.90
idle rss: PASS; median=336.80, reference=331.55
idle temp: PASS; median=60.40, reference=59.80
median readings: {'max': {'fps': 5.801938680901833, 'rss': 323.69, 'temp': 63.7}, 'idle': {'fps': 14.904443587851338, 'rss': 336.8, 'temp': 60.4}}
```

---

## E. Acceptance

- Status line in section 0 is the acceptance record. Waivers, reference updates and the merge commit are noted there. (New stages: fill in the template of plan 13.7.)
