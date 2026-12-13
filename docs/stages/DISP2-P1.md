# Stage DISP2-P1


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
