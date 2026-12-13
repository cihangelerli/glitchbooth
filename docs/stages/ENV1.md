# ENV1: clean-up of duplicate OpenCV and pygame packages on the Pi

> One consolidated record per stage (plan v5, section 13). Merged on 9 Dec 2026 from the MacBook and Pi copies; nothing was removed, sections were renamed (`Pi results (sandbox)` became `Sandbox results (MacBook)`).

## 0. Record

| | |
|---|---|
| **Status** | ACCEPTED 8 Dec 2026 (owner waiver for T5 packet_corruption, see Acceptance) |

- Kept `opencv-python-headless==5.0.0.93` and `pygame-ce==2.5.8`; removed `opencv-python` 4.13.0.92 and `pygame` 2.6.1; `requirements.txt` lists each once; backup `~/venv_backup_env1` kept until the next window
- Pixel digest unchanged (`26e04a98e011eb3979c89bfd`); T1, T2, T4, T11 PASS
- T5: `packet_corruption` mean 2.11 and 1.97 ms against a 1.86 ms limit, accepted by the owner (the effect uses the unseeded global numpy generator, so its mean varies between runs); whole pipeline at max +0.4 % to +1.6 % (limit +5 %); live FPS unchanged (5.83 vs 5.80)
- Follow-up (next tool touch): seed numpy in the timing command or judge stochastic effects by the median of several runs

---

## A. Stage brief, proposal, report and sandbox record (MacBook)

Status: **Pi verification recorded (T1, T2, T4, T11, T6 PASS; T5 12:14 PASS, 12:43 & 12:49 FAIL on `packet_corruption` jitter).**
Proposal source: `docs/stages/ENV1_PERF-E6_DISP0.md` (sections 1–2, approved `APPROVED ENV1` on 8 Dec 2026).
Base: `dev @ ba5ab14` (after E2 and OPT1 accepted and merged).

---

## Stage brief

```
STAGE BRIEF ENV1   plan v2.4 + section 16   base: dev @ ba5ab14 (after E2 and OPT1 merged)
Goal: one OpenCV and one pygame installed in the booth's environment, the same two that run today
  (opencv-python-headless 5.0.0.93, pygame-ce 2.5.8); requirements.txt lists each once.
Committed change:   requirements.txt only (remove the lines opencv-python==4.13.0.92 and pygame==2.6.1)
Not committed:     the virtual environment on the Pi (.venv), the backup, the downloaded wheels
Must not touch:    every .py file, tuning.py, tools/*, docs other than docs/stages/ENV1.md. py-spy is a diagnostic tool
                   installed under the user account; it is never added to requirements.txt.
Tests and pass rule: T1, T2, T4 (Pi digest IDENTICAL), T11, T5 (nothing slower than the same-day BEFORE), T6 (temperature is advisory, D70),
                   pip check clean, exactly one OpenCV and one pygame installed, tools/proof.py facade unchanged, booth checklist.
Stop rule: any digest difference or import error: roll back (section 2.6) and report; do not merge.
```

---

## Report (plan 13.3)

### 1. Summary of change

Removed the two duplicate package lines from `requirements.txt` (137 -> 135 lines):
- Removed `opencv-python==4.13.0.92` (kept `opencv-python-headless==5.0.0.93`)
- Removed `pygame==2.6.1` (kept `pygame-ce==2.5.8`)
- Confirmed `py-spy` is not in `requirements.txt`.
- No `.py` file, `tuning.py`, or `tools/*` was modified.

### 2. MacBook sandbox verification

Environment: `/Users/gelerli/Desktop/glitch-booth-git/venv/bin/python`

| Check | Result | Output / Evidence |
|---|---|---|
| `git diff requirements.txt` | **PASS** | Only `-opencv-python==4.13.0.92` and `-pygame==2.6.1` removed (135 lines remaining) |
| **T1** (`py_compile` on `server.py`, `core/`, `config/`, `ops/`) | **PASS** | `T1_OK` (exit code 0) |
| **`tools/proof.py facade`** | **PASS** | `PASS facade (38/38 resolved)` (36 direct + 2 `getattr`, unchanged) |
| **T4** (`tools/baseline.py digest`) | **PASS** | `frames 275 pixel digest d84ed20a07e6e5b9f6b05560`, `disabled effects: []` |
| **T11** (`tools/baseline.py ledger`) | **PASS** | `ledger vectors 60 digest 0c768d564d82eac4623d2586` |

### 3. What could not be tested on the MacBook

- The Raspberry Pi `.venv` package uninstall/reinstall, `pip check`, `site-packages` inspection, and `cv2` / `pygame` import verification.
- Pi `pi-check ENV1 --before`, `pi-check ENV1`, `pi-check ENV1 --timing`, and `pi-check ENV1 --live --runs 3 --diag --label env1-clean`.
- Booth hardware checklist (knobs, camera, thermal printer, ImageKit upload).

---

## How this was done (for `docs/OPERATIONS.md`, D72)

Commands run on the Pi (`~/glitchbooth`, service stopped) to clean up duplicate OpenCV/pygame installs safely:

1. **BEFORE record:**
   ```bash
   sudo systemctl stop glitchbooth.service
   LOG_DIR=/tmp/gb_check .venv/bin/python tools/baseline.py pi-check ENV1 --before
   LOG_DIR=/tmp/gb_check .venv/bin/python tools/baseline.py pi-check ENV1 --timing
   ```
2. **Download wheels and back up `.venv` before uninstalling:**
   ```bash
   mkdir -p ~/wheels_env1
   .venv/bin/python -m pip download --no-deps -d ~/wheels_env1 opencv-python-headless==5.0.0.93 pygame-ce==2.5.8
   ls -la ~/wheels_env1
   cp -a .venv ~/venv_backup_env1
   du -sh ~/venv_backup_env1
   ```
3. **Remove all four and reinstall only the two kept packages from local wheels:**
   ```bash
   .venv/bin/python -m pip uninstall -y opencv-python opencv-python-headless pygame pygame-ce
   .venv/bin/python -m pip install --no-index --find-links ~/wheels_env1 opencv-python-headless==5.0.0.93 pygame-ce==2.5.8
   ```
4. **Verify packages and imports:**
   ```bash
   .venv/bin/python -m pip list 2>/dev/null | grep -i -E "opencv|pygame|numpy|pillow"
   .venv/bin/python -m pip check
   ls .venv/lib/python3.13/site-packages | grep -i -E "^(cv2|opencv|pygame)"
   .venv/bin/python -c "import cv2, pygame; print(cv2.__version__, cv2.__file__, 'optimized:', cv2.useOptimized()); print('pygame', pygame.version.ver, 'CE:', getattr(pygame, 'IS_CE', False))"
   ```
5. **Switch to `stage/ENV1`, run AFTER offline checks, then live check:**
   ```bash
   git fetch && git switch stage/ENV1 && git pull --ff-only
   LOG_DIR=/tmp/gb_check .venv/bin/python tools/baseline.py pi-check ENV1
   LOG_DIR=/tmp/gb_check .venv/bin/python tools/baseline.py pi-check ENV1 --timing
   sudo systemctl start glitchbooth.service
   .venv/bin/python tools/baseline.py pi-check ENV1 --live --runs 3 --diag --label env1-clean
   ```
6. **Rollback (if digest differs or import fails):**
   ```bash
   sudo systemctl stop glitchbooth.service
   cd ~/glitchbooth && rm -rf .venv && mv ~/venv_backup_env1 .venv
   git switch dev && sudo systemctl start glitchbooth.service
   ```

---

## Pi results summary (8 Dec 2026)

| Run | Timestamp | T1 | T2 | T4 | T11 | T5 | T6 | Notes |
|---|---|---|---|---|---|---|---|---|
| BEFORE (`--before`) | 2026-12-08 12:13:50 | PASS | PASS | PASS (`26e04a98e011eb3979c89bfd`) | PASS (`0c768d564d82eac4623d2586`) | — | — | `tuning.py` `275a7e187eeade13` |
| AFTER #1 | 2026-12-08 12:14:31 | PASS | PASS | PASS | PASS | **PASS** (sum `71.40 ms`, pipe@1023 `82.92 ms`) | — | |
| LIVE (`--runs 3 --diag --label env1-clean`) | 2026-12-08 12:32:42 | — | — | — | — | — | **PASS** | max median `5.83 fps`, `328.30 MB`, `62.60 C`; idle median `14.90 fps`, `328.08 MB`, `59.80 C`; `throttled=0x0`, `2.40 GHz` |
| AFTER #2 (offline) | 2026-12-08 12:42:12 | PASS | PASS | PASS | PASS | — | — | |
| AFTER #3 (`--timing`) | 2026-12-08 12:43:07 | PASS | PASS | PASS | PASS | **FAIL** (`packet_corruption` `2.11 ms` vs `1.86 ms` limit; sum `72.80 ms`, pipe@1023 `84.23 ms`) | — | Whole pipeline faster than 86.57 ms ref |
| AFTER #4 (`--timing`) | 2026-12-08 12:49:28 | PASS | PASS | PASS | PASS | **FAIL** (`packet_corruption` `1.97 ms` vs `1.86 ms` limit; sum `72.19 ms`, pipe@1023 `83.29 ms`) | — | Whole pipeline faster than 86.57 ms ref |

### Full Pi `pi-check` logs (8 Dec 2026)

- **12:13:50 (BEFORE):** T1 `compiled 46 file(s)` PASS, T2 `disabled effects: []` PASS, T4 `26e04a98e011eb3979c89bfd` PASS, T11 `ledger 0c768d564d82eac4623d2586` / `warmup ba3557c4f70739fcfbb01e30` PASS.
- **12:14:31 (AFTER #1):** T1/T2/T4/T11 PASS; T5 PASS — `ascii_matrix 6.78 ms`, `bitwise_databend 1.88 ms`, `chroma_bleed 4.56 ms`, `packet_corruption 1.23 ms`, sum `71.40 ms`, whole pipeline@1023 `mean 82.92 p95 83.92 max 84.28 ms` (12.1 fps), @512 `55.24 ms`, @0 `0.74 ms`.
- **12:32:42 (T6 LIVE `--runs 3 --diag --label env1-clean`):** PASS — max runs `[5.67, 5.88, 5.83]` (median `5.83 fps`, ref `5.50`), RSS median `328.30 MB` (ref `331.14`), temp median `62.60 C` (ref `62.00`); idle runs `[14.90, 14.89, 14.90]` (median `14.90 fps`, ref `14.90`), RSS median `328.08 MB` (ref `331.55`), temp median `59.80 C` (ref `59.80`); `throttled=0x0`, `arm=2.40 GHz`, no under-voltage/throttling in kernel log, `memory_rss_mb after captures: {3: 354.41, 6: 354.41, 10: 354.41}`. `top -H` thread CPU: display thread `99.4–99.8%` max / `82.2–83.2%` idle; effect loop thread `72.9–73.3%` max / `6.0–6.6%` idle.
- **12:42:12 (AFTER #2):** T1/T2/T4/T11 PASS.
- **12:43:07 (AFTER #3):** T1/T2/T4/T11 PASS; T5 FAIL (`packet_corruption 2.11 ms` vs `1.86 ms` limit; sum `72.80 ms`, whole pipeline@1023 `84.23 ms`).
- **12:49:28 (AFTER #4):** T1/T2/T4/T11 PASS; T5 FAIL (`packet_corruption 1.97 ms` vs `1.86 ms` limit; sum `72.19 ms`, whole pipeline@1023 `83.29 ms`).

---

## B. Pi record (results appended by `pi-check` on the Pi)

### Source: Pi, ENV1

### Pi results — BEFORE

- **Timestamp:** 2026-12-08 12:13:50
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

- **Timestamp:** 2026-12-08 12:14:31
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
scanline_ridge         3    13.12    13.20    13.32      20.21
pixellation            4     0.62     0.63     0.65       0.63
vertical_roll          1     0.08     0.08     0.09       0.00
signal_drift           1     1.44     1.47     1.48       1.41
fisheye                1     8.15     8.17     9.86       0.00
contour_ripple         1     5.34     5.39     5.46       0.00
melt                   4    15.97    16.40    16.47       2.92
data_mosh              4     0.22     0.24     0.24       0.21
packet_corruption      5     1.23     1.83     2.04       1.37
block_shuffle          5     0.22     0.54     1.00       0.00
ascii_matrix           0     6.78     6.91     6.97       6.79
bitwise_databend       5     1.88     1.94     1.96       0.00
posterize              2     8.41     8.46     8.49       8.32
chroma_bleed           5     4.56     5.45     5.58       0.00
chroma_shift           5     2.65     2.70     2.78       2.57
slice_glitch           5     0.03     0.08     0.09       0.01
crt overlay            -     0.70     0.72     0.73
moire overlay          -     0.00     0.00     0.00
sum of the effects above at max + crt + moire: 71.40 ms
whole pipeline, all knobs 1023  mean   82.92  p95   83.92  max   84.28 ms  -> at most 12.1 frames per second
whole pipeline, all knobs 512   mean   55.24  p95   55.87  max   56.12 ms  -> at most 18.1 frames per second
whole pipeline, all knobs 0     mean    0.74  p95    0.77  max    0.78 ms  -> at most 1342.6 frames per second
```

### Pi results

- **Timestamp:** 2026-12-08 12:32:42
- **Mode:** pi
- **`tuning.py` hash:** `275a7e187eeade13`

| Check | Result |
|---|---|
| T6 live | PASS |

**Thresholds used:**
- D27 (Plan 12.5), median of 3 runs: FPS >= 90% of reference, RSS <= +10 MB, temperature <= +3 C for max and idle

### `tools/baseline.py pi-check --live --runs 3 --diag --label env1-clean`
```
Service control: the tool does not start or stop the service.
run 1 max: {'fps': 5.668416937218203, 'frame_id_advanced': True, 'rss': 328.3, 'temp': 61.5, 'elapsed': 60.01156139373779}
=== RUN 1/3 MAX diagnostics [env1-clean] ===
top -H, second snapshot (first 25 lines):
top - 12:19:36 up  1:34,  1 user,  load average: 1.08, 0.46, 0.20
Threads: 188 total,   3 running, 185 sleeping,   0 stopped,   0 zombie
%Cpu(s): 45.0 us,  3.0 sy,  0.1 ni, 51.0 id,  0.0 wa,  0.0 hi,  1.0 si,  0.0 st 
MiB Mem :    988.5 total,    181.5 free,    471.0 used,    424.9 buff/cache     
MiB Swap:    988.0 total,    988.0 free,      0.0 used.    517.5 avail Mem 

    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND
   1932 glitchb+  20   0 2541088 321328 102480 R  99.8  31.7   1:24.21 python
   1943 glitchb+  20   0 2541088 321328 102480 R  73.3  31.7   0:25.92 python
     70 root       0 -20       0      0      0 I   3.4   0.0   0:08.17 kworker/u17:0-uvcvideo
   1945 glitchb+  20   0 2541088 321328 102480 S   3.2  31.7   0:02.38 python
   2011 root       0 -20       0      0      0 I   2.2   0.0   0:00.16 kworker/u17:5-uvcvideo
   1959 glitchb+  20   0 2541088 321328 102480 S   1.8  31.7   0:00.29 python
    584 root       0 -20       0      0      0 I   1.4   0.0   0:08.41 kworker/u17:1-uvcvideo
   1963 glitchb+  20   0 2541088 321328 102480 S   1.2  31.7   0:00.70 SDLAudioP2
   1388 glitchb+  20   0   22272   8160   5248 S   0.6   0.8   0:00.28 sshd-session
   1962 glitchb+  39  19 2541088 321328 102480 S   0.6  31.7   0:00.34 SDLHotplugALSA
   1967 root       0 -20       0      0      0 I   0.6   0.0   0:01.72 kworker/u17:3-uvcvideo
   1755 root      20   0       0      0      0 I   0.4   0.0   0:00.07 kworker/0:0-events
   1939 glitchb+  20   0 2541088 321328 102480 S   0.4  31.7   0:00.05 python
   2012 glitchb+  20   0   10496   5760   3360 R   0.4   0.6   0:00.04 top
     15 root      20   0       0      0      0 S   0.2   0.0   0:00.17 ksoftirqd/0
     16 root      20   0       0      0      0 I   0.2   0.0   0:01.14 rcu_preempt
    515 root      20   0       0      0      0 S   0.2   0.0   0:00.15 brcmf_wdog/mmc1:0001:1
   1702 root      20   0       0      0      0 I   0.2   0.0   0:00.15 kworker/u16:1-v3d_bin
whole-system top, second snapshot (header and first 15 processes):
top - 12:19:42 up  1:34,  1 user,  load average: 1.15, 0.49, 0.20
Tasks: 156 total,   3 running, 153 sleeping,   0 stopped,   0 zombie
%Cpu(s): 44.6 us,  2.4 sy,  0.0 ni, 52.1 id,  0.1 wa,  0.0 hi,  0.8 si,  0.0 st 
MiB Mem :    988.5 total,    180.0 free,    472.4 used,    425.0 buff/cache     
MiB Swap:    988.0 total,    988.0 free,      0.0 used.    516.1 avail Mem 

    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND
   1932 glitchb+  20   0 2541088 322144 102480 R 178.3  31.8   2:03.74 python
    584 root       0 -20       0      0      0 I   2.6   0.0   0:08.54 kworker/u17:1-uvcvideo
     70 root       0 -20       0      0      0 D   2.2   0.0   0:08.28 kworker/u17:0+brcmf_wq/mmc1:0001:1
   2011 root       0 -20       0      0      0 I   1.2   0.0   0:00.23 kworker/u17:5-uvcvideo
   1967 root       0 -20       0      0      0 R   1.0   0.0   0:01.77 kworker/u17:3-uvcvideo
     16 root      20   0       0      0      0 I   0.4   0.0   0:01.16 rcu_preempt
     47 root      20   0       0      0      0 S   0.4   0.0   0:00.14 kcompactd0
     49 root      20   0       0      0      0 S   0.4   0.0   0:00.24 kcompactd2
   1777 root      20   0       0      0      0 I   0.4   0.0   0:00.26 kworker/u16:0-v3d_bin
     23 root      20   0       0      0      0 S   0.2   0.0   0:00.01 ksoftirqd/1
     33 root      20   0       0      0      0 S   0.2   0.0   0:00.01 ksoftirqd/3
     48 root      20   0       0      0      0 S   0.2   0.0   0:00.23 kcompactd1
   1735 root      20   0       0      0      0 I   0.2   0.0   0:00.03 kworker/1:2-events
   1755 root      20   0       0      0      0 I   0.2   0.0   0:00.08 kworker/0:0-events
   1908 root      20   0       0      0      0 I   0.2   0.0   0:00.12 kworker/u16:3-v3d_render
vcgencmd samples (three each):
sample 1 get_throttled: throttled=0x0
sample 1 measure_clock arm: frequency(0)=2400033792
sample 1 measure_temp: temp=62.6'C
sample 2 get_throttled: throttled=0x0
sample 2 measure_clock arm: frequency(0)=2400020480
sample 2 measure_temp: temp=62.6'C
sample 3 get_throttled: throttled=0x0
sample 3 measure_clock arm: frequency(0)=2400033792
sample 3 measure_temp: temp=62.0'C
kernel under-voltage/throttling check: no matching lines found
run 1 idle: {'fps': 14.904888987029443, 'frame_id_advanced': True, 'rss': 328.08, 'temp': 59.8, 'elapsed': 60.002164125442505}
=== RUN 1/3 IDLE diagnostics [env1-clean] ===
top -H, second snapshot (first 25 lines):
top - 12:20:50 up  1:35,  1 user,  load average: 1.54, 0.77, 0.33
Threads: 182 total,   2 running, 180 sleeping,   0 stopped,   0 zombie
%Cpu(s): 23.4 us,  2.0 sy,  0.1 ni, 74.0 id,  0.0 wa,  0.0 hi,  0.6 si,  0.0 st 
MiB Mem :    988.5 total,    175.7 free,    476.2 used,    425.2 buff/cache     
MiB Swap:    988.0 total,    988.0 free,      0.0 used.    512.3 avail Mem 

    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND
   1932 glitchb+  20   0 2541088 326000 102480 R  82.6  32.2   2:36.54 python
   1943 glitchb+  20   0 2541088 326000 102480 S   6.0  32.2   1:15.18 python
   1945 glitchb+  20   0 2541088 326000 102480 S   2.2  32.2   0:04.69 python
    584 root       0 -20       0      0      0 I   2.0   0.0   0:09.36 kworker/u17:1-brcmf_wq/mmc1:0001:1
   1967 root       0 -20       0      0      0 I   2.0   0.0   0:03.14 kworker/u17:3-uvcvideo
   1959 glitchb+  20   0 2541088 326000 102480 S   1.2  32.2   0:01.46 python
     70 root       0 -20       0      0      0 I   0.8   0.0   0:09.59 kworker/u17:0-uvcvideo
   1963 glitchb+  20   0 2541088 326000 102480 S   0.8  32.2   0:01.42 SDLAudioP2
   1755 root      20   0       0      0      0 I   0.4   0.0   0:00.23 kworker/0:0-events
   1962 glitchb+  39  19 2541088 326000 102480 S   0.4  32.2   0:00.70 SDLHotplugALSA
   2005 root       0 -20       0      0      0 I   0.4   0.0   0:01.18 kworker/u17:4-uvcvideo
   1388 glitchb+  20   0   22272   8160   5248 S   0.2   0.8   0:00.39 sshd-session
   1777 root      20   0       0      0      0 I   0.2   0.0   0:00.43 kworker/u16:0-v3d_bin
   1908 root      20   0       0      0      0 I   0.2   0.0   0:00.29 kworker/u16:3-v3d_render
   1946 glitchb+  20   0 2541088 326000 102480 S   0.2  32.2   0:00.12 python
      1 root      20   0   25936  15184  10240 S   0.0   1.5   0:02.59 systemd
      2 root      20   0       0      0      0 S   0.0   0.0   0:00.00 kthreadd
      3 root      20   0       0      0      0 S   0.0   0.0   0:00.00 pool_workqueue_release
whole-system top, second snapshot (header and first 15 processes):
top - 12:20:56 up  1:36,  1 user,  load average: 1.50, 0.78, 0.33
Tasks: 150 total,   2 running, 148 sleeping,   0 stopped,   0 zombie
%Cpu(s): 23.2 us,  2.4 sy,  0.0 ni, 73.9 id,  0.0 wa,  0.0 hi,  0.5 si,  0.0 st 
MiB Mem :    988.5 total,    174.0 free,    478.0 used,    425.2 buff/cache     
MiB Swap:    988.0 total,    988.0 free,      0.0 used.    510.5 avail Mem 

    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND
   1932 glitchb+  20   0 2541088 326832 102480 R  94.0  32.3   4:05.93 python
     70 root       0 -20       0      0      0 I   2.4   0.0   0:09.71 kworker/u17:0-uvcvideo
    584 root       0 -20       0      0      0 I   1.4   0.0   0:09.44 kworker/u17:1-uvcvideo
   1967 root       0 -20       0      0      0 I   1.2   0.0   0:03.20 kworker/u17:3-uvcvideo
    515 root      20   0       0      0      0 S   0.2   0.0   0:00.20 brcmf_wdog/mmc1:0001:1
   1755 root      20   0       0      0      0 I   0.2   0.0   0:00.24 kworker/0:0-events
   1908 root      20   0       0      0      0 I   0.2   0.0   0:00.30 kworker/u16:3-v3d_render
   2005 root       0 -20       0      0      0 I   0.2   0.0   0:01.20 kworker/u17:4-uvcvideo
   2065 glitchb+  20   0   10480   5680   3344 R   0.2   0.6   0:00.01 top
      1 root      20   0   25936  15184  10240 S   0.0   1.5   0:02.59 systemd
      2 root      20   0       0      0      0 S   0.0   0.0   0:00.00 kthreadd
      3 root      20   0       0      0      0 S   0.0   0.0   0:00.00 pool_workqueue_release
      4 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-rcu_gp
      5 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-sync_wq
      6 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-kvfree_rcu_reclaim
vcgencmd samples (three each):
sample 1 get_throttled: throttled=0x0
sample 1 measure_clock arm: frequency(0)=2400023808
sample 1 measure_temp: temp=58.7'C
sample 2 get_throttled: throttled=0x0
sample 2 measure_clock arm: frequency(0)=2400027136
sample 2 measure_temp: temp=59.8'C
sample 3 get_throttled: throttled=0x0
sample 3 measure_clock arm: frequency(0)=2400023808
sample 3 measure_temp: temp=60.9'C
kernel under-voltage/throttling check: no matching lines found
run 2 max: {'fps': 5.878487133139118, 'frame_id_advanced': True, 'rss': 335.31, 'temp': 63.1, 'elapsed': 60.00718402862549}
=== RUN 2/3 MAX diagnostics [env1-clean] ===
top -H, second snapshot (first 25 lines):
top - 12:25:09 up  1:40,  2 users,  load average: 1.68, 1.13, 0.58
Threads: 185 total,   2 running, 183 sleeping,   0 stopped,   0 zombie
%Cpu(s): 44.2 us,  2.6 sy,  0.1 ni, 52.5 id,  0.0 wa,  0.0 hi,  0.6 si,  0.0 st 
MiB Mem :    988.5 total,    114.6 free,    512.1 used,    459.7 buff/cache     
MiB Swap:    988.0 total,    988.0 free,      0.0 used.    476.4 avail Mem 

    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND
   2191 glitchb+  20   0 2541232 343600 103664 R  99.4  33.9   1:41.88 python
   2203 glitchb+  20   0 2541232 343600 103664 S  72.9  33.9   0:48.47 python
   2204 glitchb+  20   0 2541232 343600 103664 S   3.4  33.9   0:03.01 python
   2011 root       0 -20       0      0      0 I   2.4   0.0   0:03.34 kworker/u17:5-uvcvideo
   1967 root       0 -20       0      0      0 I   1.6   0.0   0:06.76 kworker/u17:3-uvcvideo
   2217 glitchb+  20   0 2541232 343600 103664 S   1.6  33.9   0:01.90 python
    584 root       0 -20       0      0      0 I   1.4   0.0   0:11.84 kworker/u17:1-uvcvideo
   2005 root       0 -20       0      0      0 I   1.0   0.0   0:03.83 kworker/u17:4-uvcvideo
   2222 glitchb+  20   0 2541232 343600 103664 S   1.0  33.9   0:00.92 SDLAudioP2
     70 root       0 -20       0      0      0 I   0.4   0.0   0:10.96 kworker/u17:0-uvcvideo
   2221 glitchb+  39  19 2541232 343600 103664 S   0.4  33.9   0:00.42 SDLHotplugALSA
     16 root      20   0       0      0      0 I   0.2   0.0   0:01.76 rcu_preempt
   1388 glitchb+  20   0   22272   8160   5248 S   0.2   0.8   0:00.41 sshd-session
   1908 root      20   0       0      0      0 I   0.2   0.0   0:00.59 kworker/u16:3-v3d_bin
   2198 glitchb+  20   0 2541232 343600 103664 S   0.2  33.9   0:00.07 python
   2205 glitchb+  20   0 2541232 343600 103664 S   0.2  33.9   0:00.15 python
   2209 glitchb+  20   0 2541232 343600 103664 S   0.2  33.9   0:00.03 python
   2218 glitchb+  20   0 2541232 343600 103664 S   0.2  33.9   0:00.03 python
whole-system top, second snapshot (header and first 15 processes):
top - 12:25:14 up  1:40,  2 users,  load average: 1.79, 1.16, 0.59
Tasks: 153 total,   2 running, 151 sleeping,   0 stopped,   0 zombie
%Cpu(s): 43.9 us,  2.4 sy,  0.1 ni, 52.9 id,  0.0 wa,  0.0 hi,  0.7 si,  0.0 st 
MiB Mem :    988.5 total,    134.1 free,    511.5 used,    441.7 buff/cache     
MiB Swap:    988.0 total,    988.0 free,      0.0 used.    477.0 avail Mem 

    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND
   2191 glitchb+  20   0 2541232 343360 103424 R 179.4  33.9   2:47.01 python
     70 root       0 -20       0      0      0 D   2.8   0.0   0:11.11 kworker/u17:0+brcmf_wq/mmc1:0001:1
   1967 root       0 -20       0      0      0 I   1.8   0.0   0:06.86 kworker/u17:3-uvcvideo
    584 root       0 -20       0      0      0 I   1.4   0.0   0:11.91 kworker/u17:1-uvcvideo
   2005 root       0 -20       0      0      0 I   0.6   0.0   0:03.86 kworker/u17:4-uvcvideo
      1 root      20   0   25936  15184  10240 S   0.2   1.5   0:02.70 systemd
     16 root      20   0       0      0      0 I   0.2   0.0   0:01.77 rcu_preempt
     28 root      20   0       0      0      0 S   0.2   0.0   0:00.04 ksoftirqd/2
     63 root      20   0       0      0      0 S   0.2   0.0   0:00.07 kswapd1
   1737 root      20   0       0      0      0 I   0.2   0.0   0:00.05 kworker/0:3-events
   1908 root      20   0       0      0      0 I   0.2   0.0   0:00.60 kworker/u16:3-v3d_render
   2226 root      20   0       0      0      0 I   0.2   0.0   0:00.15 kworker/u16:2-v3d_render
   2283 glitchb+  20   0   10480   5664   3328 R   0.2   0.6   0:00.01 top
      2 root      20   0       0      0      0 S   0.0   0.0   0:00.00 kthreadd
      3 root      20   0       0      0      0 S   0.0   0.0   0:00.00 pool_workqueue_release
vcgencmd samples (three each):
sample 1 get_throttled: throttled=0x0
sample 1 measure_clock arm: frequency(0)=2400030464
sample 1 measure_temp: temp=62.0'C
sample 2 get_throttled: throttled=0x0
sample 2 measure_clock arm: frequency(0)=2400017408
sample 2 measure_temp: temp=63.7'C
sample 3 get_throttled: throttled=0x0
sample 3 measure_clock arm: frequency(0)=2400030464
sample 3 measure_temp: temp=62.6'C
kernel under-voltage/throttling check: no matching lines found
run 2 idle: {'fps': 14.887955437948747, 'frame_id_advanced': True, 'rss': 336.08, 'temp': 60.9, 'elapsed': 60.00608491897583}
=== RUN 2/3 IDLE diagnostics [env1-clean] ===
top -H, second snapshot (first 25 lines):
top - 12:27:22 up  1:42,  2 users,  load average: 1.76, 1.39, 0.76
Threads: 184 total,   2 running, 182 sleeping,   0 stopped,   0 zombie
%Cpu(s): 23.6 us,  2.1 sy,  0.0 ni, 73.7 id,  0.0 wa,  0.0 hi,  0.6 si,  0.0 st 
MiB Mem :    988.5 total,    161.1 free,    502.0 used,    414.2 buff/cache     
MiB Swap:    988.0 total,    988.0 free,      0.0 used.    486.5 avail Mem 

    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND
   2191 glitchb+  20   0 2541232 344144 103344 R  82.2  34.0   3:52.25 python
   2203 glitchb+  20   0 2541232 344144 103344 S   6.6  34.0   2:13.51 python
   1966 root       0 -20       0      0      0 I   2.2   0.0   0:03.37 kworker/u17:2-uvcvideo
   2204 glitchb+  20   0 2541232 344144 103344 S   2.0  34.0   0:07.18 python
   2005 root       0 -20       0      0      0 I   1.6   0.0   0:05.69 kworker/u17:4-uvcvideo
   2217 glitchb+  20   0 2541232 344144 103344 S   1.4  34.0   0:04.42 python
   1967 root       0 -20       0      0      0 I   1.0   0.0   0:08.64 kworker/u17:3-uvcvideo
   2011 root       0 -20       0      0      0 I   0.6   0.0   0:05.47 kworker/u17:5-uvcvideo
   2222 glitchb+  20   0 2541232 344144 103344 S   0.6  34.0   0:02.19 SDLAudioP2
   1388 glitchb+  20   0   22272   8160   5248 S   0.4   0.8   0:00.43 sshd-session
   1737 root      20   0       0      0      0 I   0.4   0.0   0:00.41 kworker/0:3-events_power_efficient
      1 root      20   0   25936  15184  10240 S   0.2   1.5   0:02.76 systemd
   1777 root      20   0       0      0      0 I   0.2   0.0   0:00.90 kworker/u16:0-v3d_render
   1908 root      20   0       0      0      0 I   0.2   0.0   0:00.90 kworker/u16:3-v3d_render
   2206 glitchb+  20   0 2541232 344144 103344 S   0.2  34.0   0:00.13 python
   2207 glitchb+  20   0 2541232 344144 103344 S   0.2  34.0   0:00.07 python
   2212 glitchb+  20   0 2541232 344144 103344 S   0.2  34.0   0:00.07 python
   2221 glitchb+  39  19 2541232 344144 103344 S   0.2  34.0   0:01.09 SDLHotplugALSA
whole-system top, second snapshot (header and first 15 processes):
top - 12:27:27 up  1:42,  2 users,  load average: 1.70, 1.38, 0.76
Tasks: 153 total,   2 running, 151 sleeping,   0 stopped,   0 zombie
%Cpu(s): 23.6 us,  1.8 sy,  0.1 ni, 74.0 id,  0.0 wa,  0.0 hi,  0.5 si,  0.0 st 
MiB Mem :    988.5 total,    161.6 free,    501.5 used,    414.2 buff/cache     
MiB Swap:    988.0 total,    988.0 free,      0.0 used.    487.0 avail Mem 

    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND
   2191 glitchb+  20   0 2541232 344144 103344 R  94.8  34.0   6:27.47 python
   1966 root       0 -20       0      0      0 I   2.4   0.0   0:03.49 kworker/u17:2-uvcvideo
   2011 root       0 -20       0      0      0 I   1.6   0.0   0:05.55 kworker/u17:5-uvcvideo
   1967 root       0 -20       0      0      0 I   1.2   0.0   0:08.70 kworker/u17:3-brcmf_wq/mmc1:0001:1
     16 root      20   0       0      0      0 I   0.2   0.0   0:02.09 rcu_preempt
    515 root      20   0       0      0      0 S   0.2   0.0   0:00.45 brcmf_wdog/mmc1:0001:1
   1737 root      20   0       0      0      0 I   0.2   0.0   0:00.42 kworker/0:3-events
   1777 root      20   0       0      0      0 I   0.2   0.0   0:00.91 kworker/u16:0-v3d_render
   1908 root      20   0       0      0      0 I   0.2   0.0   0:00.91 kworker/u16:3-v3d_render
   2361 glitchb+  20   0   10480   5664   3328 R   0.2   0.6   0:00.01 top
      1 root      20   0   25936  15184  10240 S   0.0   1.5   0:02.76 systemd
      2 root      20   0       0      0      0 S   0.0   0.0   0:00.00 kthreadd
      3 root      20   0       0      0      0 S   0.0   0.0   0:00.00 pool_workqueue_release
      4 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-rcu_gp
      5 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-sync_wq
vcgencmd samples (three each):
sample 1 get_throttled: throttled=0x0
sample 1 measure_clock arm: frequency(0)=2400023808
sample 1 measure_temp: temp=60.9'C
sample 2 get_throttled: throttled=0x0
sample 2 measure_clock arm: frequency(0)=2400030464
sample 2 measure_temp: temp=60.4'C
sample 3 get_throttled: throttled=0x0
sample 3 measure_clock arm: frequency(0)=2400020480
sample 3 measure_temp: temp=60.4'C
kernel under-voltage/throttling check: no matching lines found
run 3 max: {'fps': 5.828628199026457, 'frame_id_advanced': True, 'rss': 321.84, 'temp': 62.6, 'elapsed': 60.00290822982788}
=== RUN 3/3 MAX diagnostics [env1-clean] ===
top -H, second snapshot (first 25 lines):
top - 12:29:44 up  1:44,  2 users,  load average: 1.54, 1.34, 0.83
Threads: 183 total,   4 running, 179 sleeping,   0 stopped,   0 zombie
%Cpu(s): 44.3 us,  2.4 sy,  0.1 ni, 52.4 id,  0.0 wa,  0.0 hi,  0.9 si,  0.0 st 
MiB Mem :    988.5 total,    160.0 free,    484.5 used,    432.9 buff/cache     
MiB Swap:    988.0 total,    988.0 free,      0.0 used.    504.0 avail Mem 

    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND
   2440 glitchb+  20   0 2541040 324960 103360 R  99.4  32.1   0:36.56 python
   2451 glitchb+  20   0 2541040 324960 103360 R  72.9  32.1   0:14.48 python
   2453 glitchb+  20   0 2541040 324960 103360 S   3.4  32.1   0:01.04 python
     70 root       0 -20       0      0      0 I   2.6   0.0   0:13.20 kworker/u17:0-uvcvideo
   1967 root       0 -20       0      0      0 I   2.0   0.0   0:10.42 kworker/u17:3-brcmf_wq/mmc1:0001:1
   2005 root       0 -20       0      0      0 I   2.0   0.0   0:06.76 kworker/u17:4-uvcvideo
   2466 glitchb+  20   0 2541040 324960 103360 S   1.4  32.1   0:00.54 python
   2471 glitchb+  20   0 2541040 324960 103360 S   0.8  32.1   0:00.30 SDLAudioP2
     16 root      20   0       0      0      0 I   0.4   0.0   0:02.30 rcu_preempt
    584 root       0 -20       0      0      0 I   0.4   0.0   0:13.13 kworker/u17:1-uvcvideo
   1388 glitchb+  20   0   22272   8160   5248 S   0.4   0.8   0:00.46 sshd-session
   2454 glitchb+  20   0 2541040 324960 103360 S   0.4  32.1   0:00.04 python
   2470 glitchb+  39  19 2541040 324960 103360 S   0.4  32.1   0:00.13 SDLHotplugALSA
      1 root      20   0   25936  15184  10240 S   0.2   1.5   0:02.83 systemd
     92 root     -51   0       0      0      0 S   0.2   0.0   0:00.34 irq/161-mmc1
    515 root      20   0       0      0      0 S   0.2   0.0   0:00.53 brcmf_wdog/mmc1:0001:1
   1777 root      20   0       0      0      0 I   0.2   0.0   0:01.13 kworker/u16:0-v3d_render
   1908 root      20   0       0      0      0 I   0.2   0.0   0:01.13 kworker/u16:3-v3d_render
whole-system top, second snapshot (header and first 15 processes):
top - 12:29:50 up  1:44,  2 users,  load average: 1.54, 1.35, 0.83
Tasks: 151 total,   3 running, 148 sleeping,   0 stopped,   0 zombie
%Cpu(s): 44.5 us,  2.3 sy,  0.1 ni, 52.2 id,  0.0 wa,  0.0 hi,  0.8 si,  0.0 st 
MiB Mem :    988.5 total,    160.1 free,    484.4 used,    432.9 buff/cache     
MiB Swap:    988.0 total,    988.0 free,      0.0 used.    504.1 avail Mem 

    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND
   2440 glitchb+  20   0 2541040 324960 103360 R 178.8  32.1   1:03.03 python
   1967 root       0 -20       0      0      0 R   2.8   0.0   0:10.56 kworker/u17:3-uvcvideo
     70 root       0 -20       0      0      0 I   2.2   0.0   0:13.31 kworker/u17:0-uvcvideo
   2005 root       0 -20       0      0      0 I   1.2   0.0   0:06.83 kworker/u17:4-uvcvideo
    584 root       0 -20       0      0      0 D   0.8   0.0   0:13.17 kworker/u17:1+brcmf_wq/mmc1:0001:1
   1777 root      20   0       0      0      0 I   0.4   0.0   0:01.15 kworker/u16:0-v3d_render
     16 root      20   0       0      0      0 I   0.2   0.0   0:02.31 rcu_preempt
    720 root      20   0  343136  20624  15664 S   0.2   2.0   0:00.50 NetworkManager
   1908 root      20   0       0      0      0 I   0.2   0.0   0:01.14 kworker/u16:3-v3d_render
   1991 glitchb+  20   0   35920  28960  12256 S   0.2   2.9   0:00.33 python
   2249 root      20   0       0      0      0 I   0.2   0.0   0:00.20 kworker/0:1-events
   2495 glitchb+  20   0   10480   5648   3312 R   0.2   0.6   0:00.01 top
      1 root      20   0   25936  15184  10240 S   0.0   1.5   0:02.83 systemd
      2 root      20   0       0      0      0 S   0.0   0.0   0:00.00 kthreadd
      3 root      20   0       0      0      0 S   0.0   0.0   0:00.00 pool_workqueue_release
vcgencmd samples (three each):
sample 1 get_throttled: throttled=0x0
sample 1 measure_clock arm: frequency(0)=2400030464
sample 1 measure_temp: temp=63.1'C
sample 2 get_throttled: throttled=0x0
sample 2 measure_clock arm: frequency(0)=2400023808
sample 2 measure_temp: temp=61.5'C
sample 3 get_throttled: throttled=0x0
sample 3 measure_clock arm: frequency(0)=2400033792
sample 3 measure_temp: temp=62.0'C
kernel under-voltage/throttling check: no matching lines found
run 3 idle: {'fps': 14.904682872555126, 'frame_id_advanced': True, 'rss': 322.36, 'temp': 59.3, 'elapsed': 60.00223469734192}
=== RUN 3/3 IDLE diagnostics [env1-clean] ===
top -H, second snapshot (first 25 lines):
top - 12:31:10 up  1:46,  2 users,  load average: 1.72, 1.47, 0.92
Threads: 183 total,   2 running, 181 sleeping,   0 stopped,   0 zombie
%Cpu(s): 24.0 us,  1.9 sy,  0.1 ni, 73.4 id,  0.0 wa,  0.0 hi,  0.5 si,  0.0 st 
MiB Mem :    988.5 total,    162.4 free,    482.2 used,    432.9 buff/cache     
MiB Swap:    988.0 total,    988.0 free,      0.0 used.    506.3 avail Mem 

    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND
   2440 glitchb+  20   0 2541040 325552 103360 R  83.2  32.2   2:00.22 python
   2451 glitchb+  20   0 2541040 325552 103360 S   6.4  32.2   1:10.98 python
   2011 root       0 -20       0      0      0 I   2.4   0.0   0:08.25 kworker/u17:5-uvcvideo
   2453 glitchb+  20   0 2541040 325552 103360 S   2.2  32.2   0:03.75 python
   1966 root       0 -20       0      0      0 I   1.6   0.0   0:06.24 kworker/u17:2-uvcvideo
     70 root       0 -20       0      0      0 I   1.2   0.0   0:14.24 kworker/u17:0-brcmf_wq/mmc1:0001:1
   2466 glitchb+  20   0 2541040 325552 103360 S   1.0  32.2   0:01.89 python
   2471 glitchb+  20   0 2541040 325552 103360 S   0.8  32.2   0:01.11 SDLAudioP2
   2470 glitchb+  39  19 2541040 325552 103360 S   0.6  32.2   0:00.57 SDLHotplugALSA
   1388 glitchb+  20   0   22272   8160   5248 S   0.4   0.8   0:00.48 sshd-session
    515 root      20   0       0      0      0 S   0.2   0.0   0:00.60 brcmf_wdog/mmc1:0001:1
    800 root      20   0  343136  20624  15664 S   0.2   2.0   0:00.06 gmain
   1777 root      20   0       0      0      0 I   0.2   0.0   0:01.27 kworker/u16:0-v3d_render
   2226 root      20   0       0      0      0 I   0.2   0.0   0:00.39 kworker/u16:2-v3d_render
   2249 root      20   0       0      0      0 I   0.2   0.0   0:00.40 kworker/0:1-events
   2447 glitchb+  20   0 2541040 325552 103360 S   0.2  32.2   0:00.09 python
   2462 glitchb+  20   0 2541040 325552 103360 S   0.2  32.2   0:00.03 python
      1 root      20   0   25936  15184  10240 S   0.0   1.5   0:02.86 systemd
whole-system top, second snapshot (header and first 15 processes):
top - 12:31:15 up  1:46,  2 users,  load average: 1.58, 1.45, 0.92
Tasks: 151 total,   2 running, 149 sleeping,   0 stopped,   0 zombie
%Cpu(s): 23.6 us,  1.8 sy,  0.1 ni, 74.0 id,  0.0 wa,  0.0 hi,  0.5 si,  0.0 st 
MiB Mem :    988.5 total,    160.0 free,    484.5 used,    432.9 buff/cache     
MiB Swap:    988.0 total,    988.0 free,      0.0 used.    504.0 avail Mem 

    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND
   2440 glitchb+  20   0 2541040 329040 103360 R  94.2  32.5   3:24.58 python
     70 root       0 -20       0      0      0 I   2.4   0.0   0:14.36 kworker/u17:0-uvcvideo
   2011 root       0 -20       0      0      0 I   1.6   0.0   0:08.34 kworker/u17:5-uvcvideo
   1966 root       0 -20       0      0      0 I   1.4   0.0   0:06.31 kworker/u17:2-uvcvideo
     16 root      20   0       0      0      0 I   0.2   0.0   0:02.51 rcu_preempt
     92 root     -51   0       0      0      0 S   0.2   0.0   0:00.38 irq/161-mmc1
   1777 root      20   0       0      0      0 I   0.2   0.0   0:01.28 kworker/u16:0-v3d_bin
   2226 root      20   0       0      0      0 I   0.2   0.0   0:00.40 kworker/u16:2-v3d_render
   2249 root      20   0       0      0      0 I   0.2   0.0   0:00.42 kworker/0:1-events
   2550 glitchb+  20   0   10480   5664   3328 R   0.2   0.6   0:00.01 top
      1 root      20   0   25936  15184  10240 S   0.0   1.5   0:02.86 systemd
      2 root      20   0       0      0      0 S   0.0   0.0   0:00.00 kthreadd
      3 root      20   0       0      0      0 S   0.0   0.0   0:00.00 pool_workqueue_release
      4 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-rcu_gp
      5 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-sync_wq
vcgencmd samples (three each):
sample 1 get_throttled: throttled=0x0
sample 1 measure_clock arm: frequency(0)=2400033792
sample 1 measure_temp: temp=62.0'C
sample 2 get_throttled: throttled=0x0
sample 2 measure_clock arm: frequency(0)=2400027136
sample 2 measure_temp: temp=62.6'C
sample 3 get_throttled: throttled=0x0
sample 3 measure_clock arm: frequency(0)=2400030464
sample 3 measure_temp: temp=61.5'C
kernel under-voltage/throttling check: no matching lines found
memory_rss_mb after captures: {3: 354.41, 6: 354.41, 10: 354.41}
max fps: PASS; median=5.83, reference=5.50
max rss: PASS; median=328.30, reference=331.14
max temp: PASS; median=62.60, reference=62.00
idle fps: PASS; median=14.90, reference=14.90
idle rss: PASS; median=328.08, reference=331.55
idle temp: PASS; median=59.80, reference=59.80
median readings: {'max': {'fps': 5.828628199026457, 'rss': 328.3, 'temp': 62.6}, 'idle': {'fps': 14.904682872555126, 'rss': 328.08, 'temp': 59.8}}
```

### Pi results

- **Timestamp:** 2026-12-08 12:42:12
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

- **Timestamp:** 2026-12-08 12:43:07
- **Mode:** pi
- **`tuning.py` hash:** `275a7e187eeade13`

| Check | Result |
|---|---|
| T1 py_compile | PASS |
| T2 import + startup | PASS |
| T4 digest | PASS |
| T11 ledger + warmup | PASS |
| T5 timing | FAIL |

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
scanline_ridge         3    13.17    13.21    13.32      20.19
pixellation            4     0.62     0.62     0.63       0.63
vertical_roll          1     0.08     0.08     0.11       0.00
signal_drift           1     1.47     1.49     1.53       1.43
fisheye                1     7.98     8.03     8.10       0.00
contour_ripple         1     5.33     5.37     5.38       0.00
melt                   4    15.97    16.28    16.46       2.94
data_mosh              4     0.23     0.24     0.25       0.21
packet_corruption      5     2.11     2.70     2.73       0.50
block_shuffle          5     0.22     0.54     1.00       0.00
ascii_matrix           0     7.46     7.58     7.63       7.46
bitwise_databend       5     1.89     1.94     2.01       0.00
posterize              2     8.29     8.35     8.41       8.18
chroma_bleed           5     4.63     5.49     5.55       0.00
chroma_shift           5     2.62     2.67     2.69       2.56
slice_glitch           5     0.03     0.09     0.09       0.01
crt overlay            -     0.70     0.73     0.73
moire overlay          -     0.00     0.00     0.00
sum of the effects above at max + crt + moire: 72.80 ms
whole pipeline, all knobs 1023  mean   84.23  p95   85.41  max   85.99 ms  -> at most 11.9 frames per second
whole pipeline, all knobs 512   mean   56.27  p95   57.05  max   58.57 ms  -> at most 17.8 frames per second
whole pipeline, all knobs 0     mean    0.74  p95    0.76  max    0.78 ms  -> at most 1345.7 frames per second
```

### Pi results

- **Timestamp:** 2026-12-08 12:49:28
- **Mode:** pi
- **`tuning.py` hash:** `275a7e187eeade13`

| Check | Result |
|---|---|
| T1 py_compile | PASS |
| T2 import + startup | PASS |
| T4 digest | PASS |
| T11 ledger + warmup | PASS |
| T5 timing | FAIL |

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
scanline_ridge         3    13.06    13.15    13.31      20.18
pixellation            4     0.62     0.62     0.65       0.63
vertical_roll          1     0.08     0.08     0.08       0.00
signal_drift           1     1.44     1.46     1.57       1.40
fisheye                1     8.07     8.12     8.16       0.00
contour_ripple         1     5.34     5.39     5.43       0.00
melt                   4    15.98    16.33    16.54       2.97
data_mosh              4     0.24     0.25     0.27       0.22
packet_corruption      5     1.97     2.52     2.65       0.89
block_shuffle          5     0.22     0.55     1.02       0.00
ascii_matrix           0     6.83     6.97     7.01       6.83
bitwise_databend       5     1.98     2.03     2.06       0.00
posterize              2     8.47     8.51     8.53       8.38
chroma_bleed           5     4.58     5.48     5.53       0.00
chroma_shift           5     2.57     2.62     2.64       2.53
slice_glitch           5     0.03     0.08     0.11       0.01
crt overlay            -     0.71     0.75     0.77
moire overlay          -     0.00     0.00     0.00
sum of the effects above at max + crt + moire: 72.19 ms
whole pipeline, all knobs 1023  mean   83.29  p95   84.47  max   84.83 ms  -> at most 12.0 frames per second
whole pipeline, all knobs 512   mean   55.69  p95   56.30  max   56.37 ms  -> at most 18.0 frames per second
whole pipeline, all knobs 0     mean    0.75  p95    0.78  max    0.80 ms  -> at most 1333.9 frames per second
```

---

## D. Appendices

### Combined session plan for ENV1, PERF-E6 and DISP0 (written by another agent, used on 8 Dec 2026)

Status: **PROPOSAL. Waiting for approval.** No project file has been changed.
Drafted: 7 Dec 2026, in the planning chat. Three stage IDs, one Pi session. Approve them separately or together: `APPROVED ENV1`, `APPROVED PERF-E6`, `APPROVED DISP0` (you may reply with all three on one line).
Lane: ENV1 touches only `requirements.txt` (and the Pi's virtual environment, which is not in git). PERF-E6 and DISP0 change **no committed file at all**: they use a throwaway edit of `pygame_display.py` on the Pi that is reverted with `git checkout`.
Based on: `glitchbooth-pi-evidence-addendum.md` (sections 7 to 9), `glitchbooth-performance-and-display-plan.md`, and the plan decisions you reported for section 16 (D71 to D73).

**Revised 7 Dec 2026 after reading the newest plan (`PLAN_069c82.md`, section 16, D70 to D75) and today's `pygame_display.py`.** The proposal agrees with D71 to D75. Today's `pygame_display.py` is byte-identical to the 2 Dec copy I tested; the patch script in Appendix A was re-run against it for all four variants (60, 30, 15, and 60 with the switch interval) and compiles each time. Differences from the plan text are listed in section 9.

---

### Stage briefs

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

### Plain-language summary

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

### 0. Order, preconditions, windows

#### 0.1 Preconditions

| # | Precondition | Why |
|---|---|---|
| P-1 | E2 accepted and merged to `dev` | Done (you said so) |
| P-2 | **OPT1 accepted and merged** (its manual checklist ticked) before ENV1 starts | ENV1 changes the environment under every branch; OPT1's Pi results were taken with today's environment. If you prefer to run ENV1 first, take its BEFORE on the branch the Pi is on and note it in the Report |
| P-3 | No split stage between its BEFORE run and its acceptance (merge-window rule) | ENV1 and the experiments use the Pi |
| P-4 | The Pi has internet and enough disk | pip downloads; the backup copy of `.venv` |
| P-5 | `py-spy` is installed (it is, at `~/.local/bin/py-spy`) | DISP0 recordings |

#### 0.2 Session order (one visit)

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

### 1. Block A: read-only audits (about 10 minutes, nothing changes)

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

### 2. ENV1: clean-up of the OpenCV and pygame installs

#### 2.1 The committed change (`requirements.txt`)

The file is a pinned list of 137 lines (in my copy). Remove exactly these two whole lines (the agent confirms each appears exactly once before removing):

```
opencv-python==4.13.0.92
pygame==2.6.1
```

Keep `opencv-python-headless==5.0.0.93` and `pygame-ce==2.5.8`. Nothing else in the file changes. (The file also contains `types-*` stub packages that a booth does not need; that is a separate tidy-up and not part of this stage.)

#### 2.1a Documentation (D72)
The ENV1 Report ends with a short "how this was done" block (the commands of 2.3 and the checks of 2.4) that can be copied into `docs/OPERATIONS.md` when S12 is written.

#### 2.2 Why these two are the ones to keep
They are the ones that run: `cv2` reports 5.0.0 (the headless build), the start-up banner reports pygame-ce 2.5.8, and every reference you have (digest, timing, live) was taken with exactly them. The headless build is also the right kind: neither `server.py` nor `pygame_display.py` opens an OpenCV window.

#### 2.3 Steps on the Pi (service stopped)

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

#### 2.4 Pass rule

| Check | Pass |
|---|---|
| T1, T2 (including module load order), T11 | PASS, equal to BEFORE |
| **T4 Pi digest** | **identical** to `26e04a98e011eb3979c89bfd`. Any difference: stop, roll back, report |
| T5 timing | no effect slower than the same-day BEFORE by more than the larger of 10 percent or 0.5 ms; whole pipeline not above BEFORE + 5 percent |
| T6 live | max and idle fps at least 90 percent of the reference; RSS within +10 MB; temperature is **advisory** (reported, never the reason for a FAIL, D70), with `get_throttled` and the ARM clock from `--diag` as the real thermal check |
| Packages | exactly as in step 4 |
| Booth checklist | all ticked |

#### 2.5 Merge (only if everything passes, in the same window)
MacBook: `git switch dev`, `git merge --ff-only stage/ENV1`, `git push origin dev`. Pi: `git switch dev`, `git pull --ff-only`, restart the service. Keep `~/venv_backup_env1` until the next window; it can be deleted afterwards.

#### 2.6 Rollback
```
sudo systemctl stop glitchbooth.service
cd ~/glitchbooth
rm -rf .venv
mv ~/venv_backup_env1 .venv
git switch dev
sudo systemctl start glitchbooth.service
```
Then run `.venv/bin/python -m pip list 2>/dev/null | grep -i -E "opencv|pygame"`; it must show the original four lines again. (Offline reinstall of the two kept packages, if ever needed: `pip install --no-index --find-links ~/wheels_env1 ...`.)

#### 2.7 Risks

| ID | Risk | Mitigation |
|---|---|---|
| R-1 | The download or install fails midway | Wheels are downloaded and listed before the uninstall; full backup of `.venv`; installation from local files only |
| R-2 | Files that silently came from the leftover packages were in use, so something changes (digest, fonts, audio) | The digest gate, the timing gate and the booth checklist; rollback is a folder swap |
| R-3 | Disk space for the backup | `df -h /` and `du -sh .venv` in block A; stop if free space is under twice the size of `.venv` |
| R-4 | `py-spy` accidentally ends up in the environment or the list | It is installed under `~/.local/bin`, outside the venv; the agent checks that `requirements.txt` does not mention it |

---

### 3. PERF-E6 and DISP0: throwaway experiment and measurement

#### 3.1 What is changed (throwaway, never committed)
`pygame_display.py` on the Pi, by the script in Appendix A, which makes three edits and refuses to run unless each anchor line is found exactly once:
1. `TARGET_FPS = 60` becomes the tested value (60, 30 or 15).
2. A statistics block before the display loop and a time stamp at the start of each tick.
3. Just before the tick wait, a block that every 5 seconds writes one `[DIAG]` log line: ticks per second, mean and maximum busy time of a tick (the wall time of the drawing, which may include a wait for the screen refresh inside `flip`), the share of time the display is busy, and the number of **new video frames per second** (the rest of the ticks redraw an unchanged picture).

An optional second argument (0.001) also sets Python's thread switch interval to 1 ms for the variant E3 below. Nothing else in the file changes; the ticker moves a fixed 0.9 pixels per tick (`TICKER_SPEED`), so at a lower tick rate it moves proportionally slower. Every other animation is time-based.

#### 3.2 One-time preparation (Pi)
Create the script `/tmp/e6_patch.py` from Appendix A (copy the block into `cat > /tmp/e6_patch.py` ... `EOF`, or save the text with an editor), then:

```
cd ~/glitchbooth
git status -sb
```
The only changes may be untracked or modified files under `docs/stages/`.

#### 3.3 Variants (each about 5 minutes: two 60-second max and idle readings and the restarts the tool asks for)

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
## open ONE preview tab in the browser, then:
.venv/bin/python tools/baseline.py pi-check PERF-E6 --live --runs 2 --diag --label tick30
grep -h "\[DIAG\]" "$(ls -t ~/glitchbooth/logs/glitchbooth-*.log | head -1)" | tail -n 60
```

Paste: the whole output of the tool and of the `grep`. (The tool measures one max minute and one idle minute per run and asks you to restart the service between runs; with the patch applied, restarting keeps the same value.) The `[DIAG]` lines carry time stamps that line up with the tool's blocks.

#### 3.4 How to read the result (decision rule)
Compare every variant with **E0 of the same session** (not with the old reference):

| Result at max knobs | Meaning |
|---|---|
| fps rises by **10 percent or more** at tick 30, or **15 percent or more** at tick 15, and the effect loop's CPU share in the `top -H` snapshot rises with it | **The display limits the effects.** Go to DISP1 (section 7) |
| fps rises by 3 to 10 percent | Partly the display; DISP work still pays, and the other half of the gap needs the next experiments (E3, OpenCV threads) |
| fps rises by **less than 3 percent** while the display thread's CPU clearly falls | The tick rate is **not** the limit; the hypothesis is wrong or incomplete. Do not start DISP1 on this evidence; look at cache and memory behaviour next |
| `[DIAG]` shows mean busy time above 16.7 ms at tick 60 | The display cannot reach 60 ticks per second at all today (it is saturated) |
| E3 changes fps by 5 percent or more | Python lock hand-off latency matters; add it to the thread discussion (T-2) |

My prediction if the hypothesis is right: roughly 6.5 to 7.5 fps at tick 30 and 7 to 9 fps at tick 15 (today 5.6 to 5.9; the upper bound is about 10.5). That is a prediction, not a result.

#### 3.5 DISP0 recordings (py-spy; same commands you already ran)
Take them **after** the E variants, at the baseline and at the best variant, each 30 seconds. Set all knobs to max (or leave them at 0 for the idle ones) first. Use separate runs; do not mix them with the fps readings (the profiler adds a small load).

```
PID=$(pgrep -f "[p]ygame_display.py" | head -n 1)
echo "PID=$PID"
## CPU time (no lock option), at max and at idle:
sudo ~/.local/bin/py-spy record -o ~/disp0_cpu_max_tick60.svg  --pid "$PID" --duration 30
sudo ~/.local/bin/py-spy record -o ~/disp0_cpu_idle_tick60.svg --pid "$PID" --duration 30
## Python-lock time (lock option), at the best variant (patch applied with the best tick value):
sudo ~/.local/bin/py-spy record --gil -o ~/disp0_gil_max_best.svg  --pid "$PID" --duration 30
sudo ~/.local/bin/py-spy record --gil -o ~/disp0_gil_idle_best.svg --pid "$PID" --duration 30
```

The baseline CPU recordings need the service running with `python3 /tmp/e6_patch.py 60`; the "best" ones with the winning tick value. Say which state each file was taken in (idle or max, which tick target). I analyse the `.svg` files exactly as before.

#### 3.6 Revert and confirm (block F)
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

### 4. Verification summary

| Stage | Checks | Not run |
|---|---|---|
| ENV1 | T1, T2, T4 (identical), T11, T5, T6, `pip check`, package list, booth checklist; `tools/proof.py facade` before and after (it exists, plan 16.3; expected unchanged because no `.py` file changes and the throwaway edit is never committed) | Any display change, any effect change |
| PERF-E6 | Measurement only | |
| DISP0 | Measurement only; the report states what was and was not measured | The screen's look is not changed in any step, so no screen comparison is needed; ENV1's checklist covers the library change |

---

### 5. Results to fill in (the agent builds `docs/stages/DISP0.md` and the E6 table from them)

#### ENV1 Pi results (8 Dec 2026, `tuning.py` `275a7e187eeade13`)

| Run | Timestamp | T1 / T2 / T4 / T11 | T5 timing | T6 live (`--runs 3 --diag --label env1-clean`) |
|---|---|---|---|---|
| BEFORE (`--before`) | 2026-12-08 12:13:50 | PASS (`26e04a98e011eb3979c89bfd`, `0c768d564d82eac4623d2586`) | — | — |
| AFTER #1 | 2026-12-08 12:14:31 | PASS | **PASS** (sum `71.40 ms`, pipe@1023 `82.92 ms`) | — |
| LIVE | 2026-12-08 12:32:42 | — | — | **PASS**: max `5.83 fps` / `328.30 MB` / `62.60 C`; idle `14.90 fps` / `328.08 MB` / `59.80 C`; `throttled=0x0`, `2.40 GHz`; `top -H` display `99.4–99.8%` max / `82.2–83.2%` idle, effect loop `72.9–73.3%` max / `6.0–6.6%` idle |
| AFTER #2 | 2026-12-08 12:42:12 | PASS | — | — |
| AFTER #3 | 2026-12-08 12:43:07 | PASS | **FAIL** (`packet_corruption` `2.11 ms` > `1.86 ms` limit; sum `72.80 ms`, pipe@1023 `84.23 ms`) | — |
| AFTER #4 | 2026-12-08 12:49:28 | PASS | **FAIL** (`packet_corruption` `1.97 ms` > `1.86 ms` limit; sum `72.19 ms`, pipe@1023 `83.29 ms`) | — |

#### DISP0 static inventory (`pygame_display.py` lines 592–965, verified on `dev @ ba5ab14`)

| Item | Call sites in loop | Notes |
|---|---|---|
| Text rendering (`.render(`) | 10 | 6 knob rows (label + value), highlighted row(s), instruction lines; none cached |
| Blits (`.blit(`) | 21 | Video, text surfaces, ticker strip loop, countdown corner, final rotated canvas blit |
| Canvas fill (`.fill(`) | 2 | Full-canvas fill at top of tick |
| Drawing calls (`pygame.draw.`) | 6 | Border, divider lines, guide rectangles |
| Transforms (`pygame.transform.`) | 9 | 2 per new video frame (flip/scale); 1 every tick (full-canvas rotation); rest in review screen |
| Display flip (`pygame.display.flip(`) | 1 | Once per tick |

#### PERF-E6 / DISP0 Pi measurements (`[DIAG]` + `py-spy`, awaiting Pi runs)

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

### 6. Booth checklist (ENV1; tick the items)
- [ ] Screen header, video, knob rows and the ticker look exactly as before (compare with a photo or memory of the old screen).
- [ ] Text is crisp and the same font as before (the "Impact" font fallback is unchanged).
- [ ] Glitch audio plays.
- [ ] Knob sweep on all six knobs, no error line.
- [ ] One capture, print and upload.
- [ ] 10 to 15 minute run with no `[HEALTH]` line.
- [ ] The first lines of the new log still show `pygame-ce 2.5.8 (SDL 2.32.10, Python 3.13.5)` and `SDL_VIDEODRIVER=kmsdrm`.

---

### 7. What comes next (not part of this approval)

1. **DISP1** (code, own proposal, screen identical): cache the rendered text, set the tick rate chosen from E6, and convert the ticker speed from pixels per tick to pixels per second (0.9 per tick at 60 ticks is 54 pixels per second) so that the look does not change when the tick rate does. Gate: screen identical, `proof.py facade` unchanged, fps and display CPU re-measured.
2. **DISP2:** redraw only what changed, then lay the interface out directly in the landscape screen's coordinates (no whole-canvas fill, rotation or blit).
3. **DISP3:** graphics-chip drawing or a separate process, only if still needed.
4. **Decision on the "Impact" font:** installing the font changes the look of the text, so it needs your approval as a screen change.
5. **OPT0** (realistic test scenes) and the Melt stage stay as planned.

### 8. Open decisions (recommended defaults)

| ID | Decision | Recommended default |
|---|---|---|
| D-1 | Run ENV1 before the experiments? | **Yes**, so all later numbers come from the clean environment; if ENV1 is rolled back, still run PERF-E6 |
| D-2 | Include the optional E3 (switch interval)? | Yes, it costs one more 5-minute variant and answers the lock hand-off question |
| D-3 | Include an OpenCV thread-count variant? | **No** (it edits `server.py`; ask for it separately if the results point to it) |
| D-4 | Delete `~/venv_backup_env1` and `~/wheels_env1` | After the next window, not before |

---

### 9. Differences from the plan text (section 16) and how they are handled

| Plan says | This proposal | Reason |
|---|---|---|
| DISP0 is an agent and sandbox measurement | DISP0 is mostly **Pi** measurement (the throwaway `[DIAG]` line and py-spy), plus a **static inventory** made from the source (Appendix B); the agent writes the Report from your pasted results | The sandbox has no kmsdrm display, so it cannot measure the Pi's tick cost. The static part needs no Pi |
| D75 order: OPT1 pair, then ENV1, then PERF-E6 | Same | |
| "Never mix an environment or display change into a BEFORE/AFTER pair" | Respected: ENV1 has its own BEFORE and AFTER; the experiments run only after ENV1 is accepted and merged (or after its rollback) and never change a BEFORE/AFTER pair | |
| D70 temperature advisory | Used in the ENV1 pass rule | |
| Facade: no new reads from `server` | The throwaway diagnostic reads `server.UI_FRAME_SEQ`, a name the display already reads (so it is not a new read), and it is never committed | |

---

### Appendix A. The throwaway patch script (`/tmp/e6_patch.py`, never committed)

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


## 1) the tick target
a1 = "TARGET_FPS = 60\n"
once(src, a1, "TARGET_FPS")
src = src.replace(a1, f"TARGET_FPS = {target}  # THROWAWAY experiment value, revert with git checkout\n")

## 2) measurement state before the loop, and the start-of-tick time stamp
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

## 3) the statistics, just before the tick wait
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

### Appendix B. Static inventory of the display's per-tick work (from the source, today's file; no Pi needed)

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

### Owner and agent session notes of 8 Dec 2026: Pi audit output, timing analysis, waiver wording

Status: **PROPOSAL. Waiting for approval.** No project file has been changed.
Drafted: 7 Dec 2026, in the planning chat. Three stage IDs, one Pi session. Approve them separately or together: `APPROVED ENV1`, `APPROVED PERF-E6`, `APPROVED DISP0` (you may reply with all three on one line).
Lane: ENV1 touches only `requirements.txt` (and the Pi's virtual environment, which is not in git). PERF-E6 and DISP0 change **no committed file at all**: they use a throwaway edit of `pygame_display.py` on the Pi that is reverted with `git checkout`.
Based on: `glitchbooth-pi-evidence-addendum.md` (sections 7 to 9), `glitchbooth-performance-and-display-plan.md`, and the plan decisions you reported for section 16 (D71 to D73).

**Revised 7 Dec 2026 after reading the newest plan (`PLAN_069c82.md`, section 16, D70 to D75) and today's `pygame_display.py`.** The proposal agrees with D71 to D75. Today's `pygame_display.py` is byte-identical to the 2 Dec copy I tested; the patch script in Appendix A was re-run against it for all four variants (60, 30, 15, and 60 with the switch interval) and compiles each time. Differences from the plan text are listed in section 9.

---

### Stage briefs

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

### Plain-language summary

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

### 0. Order, preconditions, windows

#### 0.1 Preconditions

| # | Precondition | Why |
|---|---|---|
| P-1 | E2 accepted and merged to `dev` | Done (you said so) |
| P-2 | **OPT1 accepted and merged** (its manual checklist ticked) before ENV1 starts | ENV1 changes the environment under every branch; OPT1's Pi results were taken with today's environment. If you prefer to run ENV1 first, take its BEFORE on the branch the Pi is on and note it in the Report |
| P-3 | No split stage between its BEFORE run and its acceptance (merge-window rule) | ENV1 and the experiments use the Pi |
| P-4 | The Pi has internet and enough disk | pip downloads; the backup copy of `.venv` |
| P-5 | `py-spy` is installed (it is, at `~/.local/bin/py-spy`) | DISP0 recordings |

#### 0.2 Session order (one visit)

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

### 1. Block A: read-only audits (about 10 minutes, nothing changes)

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

### 2. ENV1: clean-up of the OpenCV and pygame installs

#### 2.1 The committed change (`requirements.txt`)

The file is a pinned list of 137 lines (in my copy). Remove exactly these two whole lines (the agent confirms each appears exactly once before removing):

```
opencv-python==4.13.0.92
pygame==2.6.1
```

Keep `opencv-python-headless==5.0.0.93` and `pygame-ce==2.5.8`. Nothing else in the file changes. (The file also contains `types-*` stub packages that a booth does not need; that is a separate tidy-up and not part of this stage.)

#### 2.1a Documentation (D72)
The ENV1 Report ends with a short "how this was done" block (the commands of 2.3 and the checks of 2.4) that can be copied into `docs/OPERATIONS.md` when S12 is written.

#### 2.2 Why these two are the ones to keep
They are the ones that run: `cv2` reports 5.0.0 (the headless build), the start-up banner reports pygame-ce 2.5.8, and every reference you have (digest, timing, live) was taken with exactly them. The headless build is also the right kind: neither `server.py` nor `pygame_display.py` opens an OpenCV window.

#### 2.3 Steps on the Pi (service stopped)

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

#### 2.4 Pass rule

| Check | Pass |
|---|---|
| T1, T2 (including module load order), T11 | PASS, equal to BEFORE |
| **T4 Pi digest** | **identical** to `26e04a98e011eb3979c89bfd`. Any difference: stop, roll back, report |
| T5 timing | no effect slower than the same-day BEFORE by more than the larger of 10 percent or 0.5 ms; whole pipeline not above BEFORE + 5 percent |
| T6 live | max and idle fps at least 90 percent of the reference; RSS within +10 MB; temperature is **advisory** (reported, never the reason for a FAIL, D70), with `get_throttled` and the ARM clock from `--diag` as the real thermal check |
| Packages | exactly as in step 4 |
| Booth checklist | all ticked |

#### 2.5 Merge (only if everything passes, in the same window)
MacBook: `git switch dev`, `git merge --ff-only stage/ENV1`, `git push origin dev`. Pi: `git switch dev`, `git pull --ff-only`, restart the service. Keep `~/venv_backup_env1` until the next window; it can be deleted afterwards.

#### 2.6 Rollback
```
sudo systemctl stop glitchbooth.service
cd ~/glitchbooth
rm -rf .venv
mv ~/venv_backup_env1 .venv
git switch dev
sudo systemctl start glitchbooth.service
```
Then run `.venv/bin/python -m pip list 2>/dev/null | grep -i -E "opencv|pygame"`; it must show the original four lines again. (Offline reinstall of the two kept packages, if ever needed: `pip install --no-index --find-links ~/wheels_env1 ...`.)

#### 2.7 Risks

| ID | Risk | Mitigation |
|---|---|---|
| R-1 | The download or install fails midway | Wheels are downloaded and listed before the uninstall; full backup of `.venv`; installation from local files only |
| R-2 | Files that silently came from the leftover packages were in use, so something changes (digest, fonts, audio) | The digest gate, the timing gate and the booth checklist; rollback is a folder swap |
| R-3 | Disk space for the backup | `df -h /` and `du -sh .venv` in block A; stop if free space is under twice the size of `.venv` |
| R-4 | `py-spy` accidentally ends up in the environment or the list | It is installed under `~/.local/bin`, outside the venv; the agent checks that `requirements.txt` does not mention it |

---

### 3. PERF-E6 and DISP0: throwaway experiment and measurement

#### 3.1 What is changed (throwaway, never committed)
`pygame_display.py` on the Pi, by the script in Appendix A, which makes three edits and refuses to run unless each anchor line is found exactly once:
1. `TARGET_FPS = 60` becomes the tested value (60, 30 or 15).
2. A statistics block before the display loop and a time stamp at the start of each tick.
3. Just before the tick wait, a block that every 5 seconds writes one `[DIAG]` log line: ticks per second, mean and maximum busy time of a tick (the wall time of the drawing, which may include a wait for the screen refresh inside `flip`), the share of time the display is busy, and the number of **new video frames per second** (the rest of the ticks redraw an unchanged picture).

An optional second argument (0.001) also sets Python's thread switch interval to 1 ms for the variant E3 below. Nothing else in the file changes; the ticker moves a fixed 0.9 pixels per tick (`TICKER_SPEED`), so at a lower tick rate it moves proportionally slower. Every other animation is time-based.

#### 3.2 One-time preparation (Pi)
Create the script `/tmp/e6_patch.py` from Appendix A (copy the block into `cat > /tmp/e6_patch.py` ... `EOF`, or save the text with an editor), then:

```
cd ~/glitchbooth
git status -sb
```
The only changes may be untracked or modified files under `docs/stages/`.

#### 3.3 Variants (each about 5 minutes: two 60-second max and idle readings and the restarts the tool asks for)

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
## open ONE preview tab in the browser, then:
.venv/bin/python tools/baseline.py pi-check PERF-E6 --live --runs 2 --diag --label tick30
grep -h "\[DIAG\]" "$(ls -t ~/glitchbooth/logs/glitchbooth-*.log | head -1)" | tail -n 60
```

Paste: the whole output of the tool and of the `grep`. (The tool measures one max minute and one idle minute per run and asks you to restart the service between runs; with the patch applied, restarting keeps the same value.) The `[DIAG]` lines carry time stamps that line up with the tool's blocks.

#### 3.4 How to read the result (decision rule)
Compare every variant with **E0 of the same session** (not with the old reference):

| Result at max knobs | Meaning |
|---|---|
| fps rises by **10 percent or more** at tick 30, or **15 percent or more** at tick 15, and the effect loop's CPU share in the `top -H` snapshot rises with it | **The display limits the effects.** Go to DISP1 (section 7) |
| fps rises by 3 to 10 percent | Partly the display; DISP work still pays, and the other half of the gap needs the next experiments (E3, OpenCV threads) |
| fps rises by **less than 3 percent** while the display thread's CPU clearly falls | The tick rate is **not** the limit; the hypothesis is wrong or incomplete. Do not start DISP1 on this evidence; look at cache and memory behaviour next |
| `[DIAG]` shows mean busy time above 16.7 ms at tick 60 | The display cannot reach 60 ticks per second at all today (it is saturated) |
| E3 changes fps by 5 percent or more | Python lock hand-off latency matters; add it to the thread discussion (T-2) |

My prediction if the hypothesis is right: roughly 6.5 to 7.5 fps at tick 30 and 7 to 9 fps at tick 15 (today 5.6 to 5.9; the upper bound is about 10.5). That is a prediction, not a result.

#### 3.5 DISP0 recordings (py-spy; same commands you already ran)
Take them **after** the E variants, at the baseline and at the best variant, each 30 seconds. Set all knobs to max (or leave them at 0 for the idle ones) first. Use separate runs; do not mix them with the fps readings (the profiler adds a small load).

```
PID=$(pgrep -f "[p]ygame_display.py" | head -n 1)
echo "PID=$PID"
## CPU time (no lock option), at max and at idle:
sudo ~/.local/bin/py-spy record -o ~/disp0_cpu_max_tick60.svg  --pid "$PID" --duration 30
sudo ~/.local/bin/py-spy record -o ~/disp0_cpu_idle_tick60.svg --pid "$PID" --duration 30
## Python-lock time (lock option), at the best variant (patch applied with the best tick value):
sudo ~/.local/bin/py-spy record --gil -o ~/disp0_gil_max_best.svg  --pid "$PID" --duration 30
sudo ~/.local/bin/py-spy record --gil -o ~/disp0_gil_idle_best.svg --pid "$PID" --duration 30
```

The baseline CPU recordings need the service running with `python3 /tmp/e6_patch.py 60`; the "best" ones with the winning tick value. Say which state each file was taken in (idle or max, which tick target). I analyse the `.svg` files exactly as before.

#### 3.6 Revert and confirm (block F)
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

### 4. Verification summary

| Stage | Checks | Not run |
|---|---|---|
| ENV1 | T1, T2, T4 (identical), T11, T5, T6, `pip check`, package list, booth checklist; `tools/proof.py facade` before and after (it exists, plan 16.3; expected unchanged because no `.py` file changes and the throwaway edit is never committed) | Any display change, any effect change |
| PERF-E6 | Measurement only | |
| DISP0 | Measurement only; the report states what was and was not measured | The screen's look is not changed in any step, so no screen comparison is needed; ENV1's checklist covers the library change |

---

### 5. Results to fill in (the agent builds `docs/stages/DISP0.md` and the E6 table from them)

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

### 6. Booth checklist (ENV1; tick the items)
- [ ] Screen header, video, knob rows and the ticker look exactly as before (compare with a photo or memory of the old screen).
- [ ] Text is crisp and the same font as before (the "Impact" font fallback is unchanged).
- [ ] Glitch audio plays.
- [ ] Knob sweep on all six knobs, no error line.
- [ ] One capture, print and upload.
- [ ] 10 to 15 minute run with no `[HEALTH]` line.
- [ ] The first lines of the new log still show `pygame-ce 2.5.8 (SDL 2.32.10, Python 3.13.5)` and `SDL_VIDEODRIVER=kmsdrm`.

---

### 7. What comes next (not part of this approval)

1. **DISP1** (code, own proposal, screen identical): cache the rendered text, set the tick rate chosen from E6, and convert the ticker speed from pixels per tick to pixels per second (0.9 per tick at 60 ticks is 54 pixels per second) so that the look does not change when the tick rate does. Gate: screen identical, `proof.py facade` unchanged, fps and display CPU re-measured.
2. **DISP2:** redraw only what changed, then lay the interface out directly in the landscape screen's coordinates (no whole-canvas fill, rotation or blit).
3. **DISP3:** graphics-chip drawing or a separate process, only if still needed.
4. **Decision on the "Impact" font:** installing the font changes the look of the text, so it needs your approval as a screen change.
5. **OPT0** (realistic test scenes) and the Melt stage stay as planned.

### 8. Open decisions (recommended defaults)

| ID | Decision | Recommended default |
|---|---|---|
| D-1 | Run ENV1 before the experiments? | **Yes**, so all later numbers come from the clean environment; if ENV1 is rolled back, still run PERF-E6 |
| D-2 | Include the optional E3 (switch interval)? | Yes, it costs one more 5-minute variant and answers the lock hand-off question |
| D-3 | Include an OpenCV thread-count variant? | **No** (it edits `server.py`; ask for it separately if the results point to it) |
| D-4 | Delete `~/venv_backup_env1` and `~/wheels_env1` | After the next window, not before |

---

### 9. Differences from the plan text (section 16) and how they are handled

| Plan says | This proposal | Reason |
|---|---|---|
| DISP0 is an agent and sandbox measurement | DISP0 is mostly **Pi** measurement (the throwaway `[DIAG]` line and py-spy), plus a **static inventory** made from the source (Appendix B); the agent writes the Report from your pasted results | The sandbox has no kmsdrm display, so it cannot measure the Pi's tick cost. The static part needs no Pi |
| D75 order: OPT1 pair, then ENV1, then PERF-E6 | Same | |
| "Never mix an environment or display change into a BEFORE/AFTER pair" | Respected: ENV1 has its own BEFORE and AFTER; the experiments run only after ENV1 is accepted and merged (or after its rollback) and never change a BEFORE/AFTER pair | |
| D70 temperature advisory | Used in the ENV1 pass rule | |
| Facade: no new reads from `server` | The throwaway diagnostic reads `server.UI_FRAME_SEQ`, a name the display already reads (so it is not a new read), and it is never committed | |

---

### Appendix A. The throwaway patch script (`/tmp/e6_patch.py`, never committed)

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


## 1) the tick target
a1 = "TARGET_FPS = 60\n"
once(src, a1, "TARGET_FPS")
src = src.replace(a1, f"TARGET_FPS = {target}  # THROWAWAY experiment value, revert with git checkout\n")

## 2) measurement state before the loop, and the start-of-tick time stamp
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

## 3) the statistics, just before the tick wait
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

### Appendix B. Static inventory of the display's per-tick work (from the source, today's file; no Pi needed)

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

---

## E. Acceptance

- Status line in section 0 is the acceptance record. Waivers, reference updates and the merge commit are noted there. (New stages: fill in the template of plan 13.7.)
