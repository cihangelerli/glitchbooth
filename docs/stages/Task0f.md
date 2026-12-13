# Stage Task0f


## Pi results — BEFORE

- **Timestamp:** 2026-12-06 12:12:21
- **Mode:** pi
- **`tuning.py` hash:** `e5beba032cba099a`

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
ledger vectors 60 digest 3e516be3cf6de7e3f31cae00
wiring: 0:ascii_matrix|1:signal_drift+contour_ripple+fisheye+vertical_roll|2:posterize|3:scanline_ridge|4:pixel_damage+melt+data_mosh|5:chroma_shift+slice_glitch+packet_corruption+block_shuffle+chroma_bleed+bitwise_databend|w:vertical_roll=0.9-1,signal_drift=0-0.8,fisheye=0.7-1,contour_ripple=0.8-1,melt=0.35-1,data_mosh=0.2-1,packet_corruption=0.1-1,block_shuffle=0.7-1,bitwise_databend=0.9-1,chroma_bleed=0.5-1,chroma_shift=0.2-1
labels: ['ASCII Matrix', 'Signal Drift', 'Posterize', 'Scanline Ridge', 'Pixel Damage', 'Chroma Shift']
warmup frames 12 pixel digest ba3557c4f70739fcfbb01e30
expected ledger: 3e516be3cf6de7e3f31cae00 | expected warmup: ba3557c4f70739fcfbb01e30
```

## Pi results

- **Timestamp:** 2026-12-06 12:13:19
- **Mode:** pi
- **`tuning.py` hash:** `e5beba032cba099a`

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
ledger vectors 60 digest 3e516be3cf6de7e3f31cae00
wiring: 0:ascii_matrix|1:signal_drift+contour_ripple+fisheye+vertical_roll|2:posterize|3:scanline_ridge|4:pixel_damage+melt+data_mosh|5:chroma_shift+slice_glitch+packet_corruption+block_shuffle+chroma_bleed+bitwise_databend|w:vertical_roll=0.9-1,signal_drift=0-0.8,fisheye=0.7-1,contour_ripple=0.8-1,melt=0.35-1,data_mosh=0.2-1,packet_corruption=0.1-1,block_shuffle=0.7-1,bitwise_databend=0.9-1,chroma_bleed=0.5-1,chroma_shift=0.2-1
labels: ['ASCII Matrix', 'Signal Drift', 'Posterize', 'Scanline Ridge', 'Pixel Damage', 'Chroma Shift']
warmup frames 12 pixel digest ba3557c4f70739fcfbb01e30
expected ledger: 3e516be3cf6de7e3f31cae00 | expected warmup: ba3557c4f70739fcfbb01e30
```

## Pi results

- **Timestamp:** 2026-12-06 12:13:54
- **Mode:** pi
- **`tuning.py` hash:** `e5beba032cba099a`

| Check | Result |
|---|---|
| T6 live | FAIL |

**Thresholds used:**
- D27 (Plan 12.5), median of 3 runs: FPS >= 90% of reference, RSS <= +10 MB, temperature <= +3 C for max and idle

### `tools/baseline.py pi-check --live --runs 3`
```
FAIL live: cannot reach http://localhost:5000/state (<urlopen error [Errno 111] Connection refused>)
```

## Pi results

- **Timestamp:** 2026-12-06 12:33:23
- **Mode:** pi
- **`tuning.py` hash:** `e5beba032cba099a`

| Check | Result |
|---|---|
| T6 live | FAIL |

**Thresholds used:**
- D27 (Plan 12.5), median of 3 runs: FPS >= 90% of reference, RSS <= +10 MB, temperature <= +3 C for max and idle

### `tools/baseline.py pi-check --live --runs 3`
```
Service control: the tool does not start or stop the service.
run 1 max: {'fps': 0.0, 'rss': 313.25, 'temp': 64.2, 'elapsed': 60.00297403335571}
run 1 idle: {'fps': 0.0, 'rss': 313.64, 'temp': 58.7, 'elapsed': 60.002087354660034}
run 2 max: {'fps': 0.0, 'rss': 307.48, 'temp': 64.8, 'elapsed': 60.00714182853699}
run 2 idle: {'fps': 0.0, 'rss': 307.69, 'temp': 59.8, 'elapsed': 60.00257134437561}
run 3 max: {'fps': 0.0, 'rss': 308.88, 'temp': 62.6, 'elapsed': 60.01142907142639}
run 3 idle: {'fps': 0.0, 'rss': 309.44, 'temp': 60.9, 'elapsed': 60.00210356712341}
memory_rss_mb after captures: {3: 321.59, 6: 323.77, 10: 325.19}
max fps: FAIL; FPS below 90% of reference; median=0.00, reference=5.50
max rss: PASS; median=308.88, reference=331.14
max temp: PASS; median=64.20, reference=62.00
idle fps: FAIL; FPS below 90% of reference; median=0.00, reference=14.90
idle rss: PASS; median=309.44, reference=331.55
idle temp: PASS; median=59.80, reference=59.80
median readings: {'max': {'fps': 0.0, 'rss': 308.88, 'temp': 64.2}, 'idle': {'fps': 0.0, 'rss': 309.44, 'temp': 59.8}}
```
