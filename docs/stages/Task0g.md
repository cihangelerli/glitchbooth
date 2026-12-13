# Stage Task0g


## Pi results

- **Timestamp:** 2026-12-06 15:03:30
- **Mode:** pi
- **`tuning.py` hash:** `275a7e187eeade13`

| Check | Result |
|---|---|
| T6 live | FAIL |

**Thresholds used:**
- D27 (Plan 12.5), median of 3 runs: FPS >= 90% of reference, RSS <= +10 MB, temperature <= +3 C for max and idle

### `tools/baseline.py pi-check --live --runs 3 --diag --label preview-open`
```
Service control: the tool does not start or stop the service.
run 1 max: {'fps': 5.501318699317048, 'frame_id_advanced': True, 'rss': 335.53, 'temp': 64.2, 'elapsed': 60.00610542297363}
=== RUN 1/3 MAX diagnostics [preview-open] ===
top -H, second snapshot (first 25 lines):
top - 14:53:01 up  2:47,  2 users,  load average: 1.38, 0.59, 0.26
Threads: 184 total,   4 running, 180 sleeping,   0 stopped,   0 zombie
%Cpu(s): 44.5 us,  2.6 sy,  0.1 ni, 52.2 id,  0.0 wa,  0.0 hi,  0.7 si,  0.0 st 
MiB Mem :    988.5 total,    139.1 free,    491.6 used,    442.1 buff/cache     
MiB Swap:    988.0 total,    961.0 free,     27.0 used.    496.9 avail Mem 

    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND
  12841 glitchb+  20   0 2540704 343520  98608 R  99.2  33.9   2:11.02 python
  12852 glitchb+  20   0 2540704 343520  98608 R  72.3  33.9   1:03.74 python
  12854 glitchb+  20   0 2540704 343520  98608 S   3.2  33.9   0:03.92 python
  11103 root       0 -20       0      0      0 I   2.8   0.0   0:32.64 kworker/u17:0-uvcvideo
  12894 root       0 -20       0      0      0 I   1.8   0.0   0:01.32 kworker/u17:5-uvcvideo
  12867 glitchb+  20   0 2540704 343520  98608 S   1.6  33.9   0:01.90 python
  12882 root       0 -20       0      0      0 I   1.4   0.0   0:01.25 kworker/u17:2-uvcvideo
  11146 root       0 -20       0      0      0 I   1.2   0.0   0:30.90 kworker/u17:4-uvcvideo
  12872 glitchb+  20   0 2540704 343520  98608 S   1.0  33.9   0:01.17 SDLAudioP2
  12871 glitchb+  39  19 2540704 343520  98608 S   0.6  33.9   0:00.57 SDLHotplugALSA
     15 root      20   0       0      0      0 I   0.4   0.0   0:08.07 rcu_preempt
  10199 root      20   0       0      0      0 I   0.4   0.0   0:05.11 kworker/u16:0-v3d_render
  12930 root      20   0       0      0      0 I   0.4   0.0   0:00.09 kworker/0:0-events_power_efficient
      1 root      20   0   26000  13584   9696 S   0.2   1.3   0:04.82 systemd
   1174 glitchb+  20   0   22272   5200   4032 S   0.2   0.5   0:00.93 sshd-session
  12246 root      20   0       0      0      0 R   0.2   0.0   0:00.95 kworker/u16:1-v3d_render
  12848 glitchb+  20   0 2540704 343520  98608 S   0.2  33.9   0:00.09 python
      2 root      20   0       0      0      0 S   0.0   0.0   0:00.01 kthreadd
whole-system top, second snapshot (header and first 15 processes):
top - 14:53:06 up  2:47,  2 users,  load average: 1.51, 0.63, 0.27
Tasks: 152 total,   2 running, 150 sleeping,   0 stopped,   0 zombie
%Cpu(s): 45.7 us,  2.2 sy,  0.2 ni, 51.2 id,  0.0 wa,  0.0 hi,  0.7 si,  0.0 st 
MiB Mem :    988.5 total,    137.2 free,    493.4 used,    442.1 buff/cache     
MiB Swap:    988.0 total,    961.0 free,     27.0 used.    495.1 avail Mem 

    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND
  12841 glitchb+  20   0 2540704 343520  98608 R 180.0  33.9   3:32.83 python
  11103 root       0 -20       0      0      0 I   2.2   0.0   0:32.76 kworker/u17:0-uvcvideo
  12882 root       0 -20       0      0      0 I   2.0   0.0   0:01.35 kworker/u17:2-uvcvideo
  11146 root       0 -20       0      0      0 I   1.8   0.0   0:30.99 kworker/u17:4-uvcvideo
  12894 root       0 -20       0      0      0 I   0.8   0.0   0:01.36 kworker/u17:5-brcmf_wq/mmc1:0001:1
     15 root      20   0       0      0      0 I   0.4   0.0   0:08.08 rcu_preempt
    500 root      20   0       0      0      0 S   0.2   0.0   0:01.81 brcmf_wdog/mmc1:0001:1
  10199 root      20   0       0      0      0 I   0.2   0.0   0:05.12 kworker/u16:0-v3d_render
  12246 root      20   0       0      0      0 I   0.2   0.0   0:00.96 kworker/u16:1-v3d_render
  12930 root      20   0       0      0      0 I   0.2   0.0   0:00.10 kworker/0:0-events
  12954 glitchb+  20   0   10480   5536   3216 R   0.2   0.5   0:00.01 top
      1 root      20   0   26000  13584   9696 S   0.0   1.3   0:04.82 systemd
      2 root      20   0       0      0      0 S   0.0   0.0   0:00.01 kthreadd
      3 root      20   0       0      0      0 S   0.0   0.0   0:00.00 pool_workqueue_release
      4 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-rcu_gp
vcgencmd samples (three each):
sample 1 get_throttled: throttled=0x0
sample 1 measure_clock arm: frequency(0)=2400027136
sample 1 measure_temp: temp=63.1'C
sample 2 get_throttled: throttled=0x0
sample 2 measure_clock arm: frequency(0)=2400033792
sample 2 measure_temp: temp=62.6'C
sample 3 get_throttled: throttled=0x0
sample 3 measure_clock arm: frequency(0)=2400033792
sample 3 measure_temp: temp=62.0'C
kernel under-voltage/throttling check: no matching lines found
run 1 idle: {'fps': 14.90457244162076, 'frame_id_advanced': True, 'rss': 339.23, 'temp': 60.9, 'elapsed': 60.00383687019348}
=== RUN 1/3 IDLE diagnostics [preview-open] ===
top -H, second snapshot (first 25 lines):
top - 14:54:35 up  2:48,  2 users,  load average: 1.41, 0.86, 0.39
Threads: 184 total,   3 running, 181 sleeping,   0 stopped,   0 zombie
%Cpu(s): 23.9 us,  1.9 sy,  0.0 ni, 73.6 id,  0.0 wa,  0.0 hi,  0.5 si,  0.0 st 
MiB Mem :    988.5 total,    133.7 free,    497.3 used,    443.0 buff/cache     
MiB Swap:    988.0 total,    961.0 free,     27.0 used.    491.2 avail Mem 

    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND
  12841 glitchb+  20   0 2541744 347376  98608 R  82.8  34.3   3:40.73 python
  12852 glitchb+  20   0 2541744 347376  98608 S   5.8  34.3   1:53.35 python
  12894 root       0 -20       0      0      0 D   2.6   0.0   0:02.80 kworker/u17:5+brcmf_wq/mmc1:0001:1
  12854 glitchb+  20   0 2541744 347376  98608 S   2.0  34.3   0:06.76 python
  12867 glitchb+  20   0 2541744 347376  98608 S   1.4  34.3   0:03.30 python
  12872 glitchb+  20   0 2541744 347376  98608 S   1.0  34.3   0:02.01 SDLAudioP2
  12882 root       0 -20       0      0      0 I   1.0   0.0   0:02.18 kworker/u17:2-uvcvideo
  11103 root       0 -20       0      0      0 I   0.8   0.0   0:34.39 kworker/u17:0-uvcvideo
  11146 root       0 -20       0      0      0 R   0.6   0.0   0:31.86 kworker/u17:4-uvcvideo
     15 root      20   0       0      0      0 I   0.2   0.0   0:08.27 rcu_preempt
     93 root     -51   0       0      0      0 S   0.2   0.0   0:00.87 irq/161-mmc1
    643 avahi     20   0    6064   3360   2864 S   0.2   0.3   0:01.54 avahi-daemon
   1174 glitchb+  20   0   22272   5200   4032 S   0.2   0.5   0:00.94 sshd-session
  10199 root      20   0       0      0      0 I   0.2   0.0   0:05.29 kworker/u16:0-v3d_render
  12855 glitchb+  20   0 2541744 347376  98608 S   0.2  34.3   0:00.27 python
  12860 glitchb+  20   0 2541744 347376  98608 S   0.2  34.3   0:00.08 python
  12871 glitchb+  39  19 2541744 347376  98608 S   0.2  34.3   0:00.99 SDLHotplugALSA
  12919 root      20   0       0      0      0 I   0.2   0.0   0:00.17 kworker/u16:2-v3d_render
whole-system top, second snapshot (header and first 15 processes):
top - 14:54:40 up  2:48,  2 users,  load average: 1.38, 0.86, 0.39
Tasks: 152 total,   1 running, 151 sleeping,   0 stopped,   0 zombie
%Cpu(s): 23.3 us,  1.7 sy,  0.1 ni, 74.5 id,  0.0 wa,  0.0 hi,  0.5 si,  0.0 st 
MiB Mem :    988.5 total,    134.0 free,    496.5 used,    442.2 buff/cache     
MiB Swap:    988.0 total,    961.0 free,     27.0 used.    492.0 avail Mem 

    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND
  12841 glitchb+  20   0 2540704 347376  98608 S  93.6  34.3   5:53.64 python
  11103 root       0 -20       0      0      0 I   2.2   0.0   0:34.50 kworker/u17:0-uvcvideo
  12882 root       0 -20       0      0      0 I   1.6   0.0   0:02.26 kworker/u17:2-uvcvideo
  11146 root       0 -20       0      0      0 I   0.4   0.0   0:31.88 kworker/u17:4-brcmf_wq/mmc1:0001:1
  12890 root       0 -20       0      0      0 I   0.4   0.0   0:02.03 kworker/u17:3-uvcvideo
  12894 root       0 -20       0      0      0 I   0.4   0.0   0:02.83 kworker/u17:5-uvcvideo
  12930 root      20   0       0      0      0 I   0.4   0.0   0:00.28 kworker/0:0-events
      1 root      20   0   26000  13584   9696 S   0.2   1.3   0:04.86 systemd
     14 root      20   0       0      0      0 S   0.2   0.0   0:01.38 ksoftirqd/0
    500 root      20   0       0      0      0 S   0.2   0.0   0:01.88 brcmf_wdog/mmc1:0001:1
  10199 root      20   0       0      0      0 I   0.2   0.0   0:05.30 kworker/u16:0-v3d_render
  12919 root      20   0       0      0      0 I   0.2   0.0   0:00.18 kworker/u16:2-v3d_render
      2 root      20   0       0      0      0 S   0.0   0.0   0:00.01 kthreadd
      3 root      20   0       0      0      0 S   0.0   0.0   0:00.00 pool_workqueue_release
      4 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-rcu_gp
vcgencmd samples (three each):
sample 1 get_throttled: throttled=0x0
sample 1 measure_clock arm: frequency(0)=2400023808
sample 1 measure_temp: temp=60.9'C
sample 2 get_throttled: throttled=0x0
sample 2 measure_clock arm: frequency(0)=2400027136
sample 2 measure_temp: temp=60.9'C
sample 3 get_throttled: throttled=0x0
sample 3 measure_clock arm: frequency(0)=2400030464
sample 3 measure_temp: temp=60.4'C
kernel under-voltage/throttling check: no matching lines found
run 2 max: {'fps': 5.5455614043858965, 'frame_id_advanced': True, 'rss': 318.91, 'temp': 65.3, 'elapsed': 60.00584888458252}
=== RUN 2/3 MAX diagnostics [preview-open] ===
top -H, second snapshot (first 25 lines):
top - 14:56:24 up  2:50,  2 users,  load average: 1.23, 0.94, 0.47
Threads: 183 total,   2 running, 181 sleeping,   0 stopped,   0 zombie
%Cpu(s): 44.9 us,  2.8 sy,  0.1 ni, 51.5 id,  0.0 wa,  0.0 hi,  0.9 si,  0.0 st 
MiB Mem :    988.5 total,    150.3 free,    473.8 used,    448.7 buff/cache     
MiB Swap:    988.0 total,    961.0 free,     27.0 used.    514.7 avail Mem 

    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND
  13071 glitchb+  20   0 2541392 319680  98608 R  99.4  31.6   0:37.82 python
  13082 glitchb+  20   0 2541392 319680  98608 S  72.5  31.6   0:13.29 python
  13083 glitchb+  20   0 2541392 319680  98608 S   3.4  31.6   0:01.04 python
  12894 root       0 -20       0      0      0 I   3.0   0.0   0:03.31 kworker/u17:5-brcmf_wq/mmc1:0001:1
  13122 root       0 -20       0      0      0 I   2.0   0.0   0:00.12 kworker/u17:1-uvcvideo
  11103 root       0 -20       0      0      0 I   1.6   0.0   0:35.71 kworker/u17:0-uvcvideo
  13097 glitchb+  20   0 2541392 319680  98608 S   1.6  31.6   0:00.57 python
  13102 glitchb+  20   0 2541392 319680  98608 S   0.8  31.6   0:00.32 SDLAudioP2
  12882 root       0 -20       0      0      0 I   0.6   0.0   0:03.29 kworker/u17:2-uvcvideo
  12930 root      20   0       0      0      0 I   0.6   0.0   0:00.44 kworker/0:0-events
   1174 glitchb+  20   0   22272   5200   4032 S   0.4   0.5   0:00.97 sshd-session
  13101 glitchb+  39  19 2541392 319680  98608 S   0.4  31.6   0:00.18 SDLHotplugALSA
     15 root      20   0       0      0      0 I   0.2   0.0   0:08.43 rcu_preempt
    500 root      20   0       0      0      0 S   0.2   0.0   0:01.94 brcmf_wdog/mmc1:0001:1
  12246 root      20   0       0      0      0 I   0.2   0.0   0:01.07 kworker/u16:1-v3d_bin
  12831 root      20   0       0      0      0 I   0.2   0.0   0:00.04 kworker/1:2-events_power_efficient
  12890 root       0 -20       0      0      0 I   0.2   0.0   0:03.42 kworker/u17:3-uvcvideo
  12919 root      20   0       0      0      0 I   0.2   0.0   0:00.35 kworker/u16:2-v3d_render
whole-system top, second snapshot (header and first 15 processes):
top - 14:56:30 up  2:50,  2 users,  load average: 1.30, 0.96, 0.48
Tasks: 151 total,   2 running, 149 sleeping,   0 stopped,   0 zombie
%Cpu(s): 43.9 us,  2.2 sy,  0.1 ni, 53.2 id,  0.0 wa,  0.0 hi,  0.5 si,  0.0 st 
MiB Mem :    988.5 total,    153.3 free,    470.8 used,    448.7 buff/cache     
MiB Swap:    988.0 total,    961.0 free,     27.0 used.    517.7 avail Mem 

    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND
  13071 glitchb+  20   0 2541392 319696  98608 R 178.0  31.6   1:03.18 python
  12882 root       0 -20       0      0      0 I   3.0   0.0   0:03.44 kworker/u17:2-brcmf_wq/mmc1:0001:1
  13122 root       0 -20       0      0      0 I   2.6   0.0   0:00.25 kworker/u17:1-uvcvideo
  12894 root       0 -20       0      0      0 I   0.8   0.0   0:03.36 kworker/u17:5-uvcvideo
     15 root      20   0       0      0      0 I   0.2   0.0   0:08.44 rcu_preempt
  12246 root      20   0       0      0      0 I   0.2   0.0   0:01.08 kworker/u16:1-v3d_bin
  12919 root      20   0       0      0      0 I   0.2   0.0   0:00.36 kworker/u16:2-v3d_render
      1 root      20   0   26000  13584   9696 S   0.0   1.3   0:04.91 systemd
      2 root      20   0       0      0      0 S   0.0   0.0   0:00.01 kthreadd
      3 root      20   0       0      0      0 S   0.0   0.0   0:00.00 pool_workqueue_release
      4 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-rcu_gp
      5 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-sync_wq
      6 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-kvfree_rcu_reclaim
      7 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-slub_flushwq
      8 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-netns
vcgencmd samples (three each):
sample 1 get_throttled: throttled=0x0
sample 1 measure_clock arm: frequency(0)=2400027136
sample 1 measure_temp: temp=62.0'C
sample 2 get_throttled: throttled=0x0
sample 2 measure_clock arm: frequency(0)=2400020480
sample 2 measure_temp: temp=62.6'C
sample 3 get_throttled: throttled=0x0
sample 3 measure_clock arm: frequency(0)=2400020480
sample 3 measure_temp: temp=63.1'C
kernel under-voltage/throttling check: no matching lines found
run 2 idle: {'fps': 14.905338975055573, 'frame_id_advanced': True, 'rss': 338.69, 'temp': 61.5, 'elapsed': 60.0020809173584}
=== RUN 2/3 IDLE diagnostics [preview-open] ===
top -H, second snapshot (first 25 lines):
top - 14:57:45 up  2:51,  2 users,  load average: 1.63, 1.15, 0.59
Threads: 182 total,   2 running, 180 sleeping,   0 stopped,   0 zombie
%Cpu(s): 24.0 us,  1.6 sy,  0.1 ni, 73.8 id,  0.0 wa,  0.0 hi,  0.6 si,  0.0 st 
MiB Mem :    988.5 total,    141.8 free,    499.6 used,    432.4 buff/cache     
MiB Swap:    988.0 total,    961.0 free,     27.0 used.    488.9 avail Mem 

    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND
  13071 glitchb+  20   0 2542432 346624  98608 S  85.6  34.2   1:57.26 python
  13082 glitchb+  20   0 2542432 346624  98608 S   7.0  34.2   1:06.76 python
  13083 glitchb+  20   0 2542432 346624  98608 S   2.4  34.2   0:03.59 python
  11103 root       0 -20       0      0      0 I   1.6   0.0   0:36.99 kworker/u17:0-uvcvideo
  12882 root       0 -20       0      0      0 R   1.6   0.0   0:04.57 kworker/u17:2-uvcvideo
  13122 root       0 -20       0      0      0 I   1.6   0.0   0:01.16 kworker/u17:1-uvcvideo
  13097 glitchb+  20   0 2542432 346624  98608 S   1.2  34.2   0:01.79 python
  13102 glitchb+  20   0 2542432 346624  98608 S   0.6  34.2   0:01.07 SDLAudioP2
  12890 root       0 -20       0      0      0 I   0.4   0.0   0:04.36 kworker/u17:3-uvcvideo
     15 root      20   0       0      0      0 I   0.2   0.0   0:08.62 rcu_preempt
   1174 glitchb+  20   0   22272   5200   4032 S   0.2   0.5   0:00.98 sshd-session
  12919 root      20   0       0      0      0 I   0.2   0.0   0:00.53 kworker/u16:2-v3d_render
  12930 root      20   0       0      0      0 I   0.2   0.0   0:00.59 kworker/0:0-events
  13094 glitchb+  20   0 2542432 346624  98608 S   0.2  34.2   0:00.04 python
  13101 glitchb+  39  19 2542432 346624  98608 S   0.2  34.2   0:00.58 SDLHotplugALSA
  13177 glitchb+  20   0   10496   5536   3200 R   0.2   0.5   0:00.01 top
      1 root      20   0   26000  13584   9696 S   0.0   1.3   0:04.95 systemd
      2 root      20   0       0      0      0 S   0.0   0.0   0:00.01 kthreadd
whole-system top, second snapshot (header and first 15 processes):
top - 14:57:50 up  2:51,  2 users,  load average: 1.58, 1.14, 0.59
Tasks: 150 total,   2 running, 148 sleeping,   0 stopped,   0 zombie
%Cpu(s): 23.3 us,  1.8 sy,  0.1 ni, 74.4 id,  0.1 wa,  0.0 hi,  0.5 si,  0.0 st 
MiB Mem :    988.5 total,    144.1 free,    497.5 used,    431.4 buff/cache     
MiB Swap:    988.0 total,    961.0 free,     27.0 used.    491.0 avail Mem 

    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND
  13071 glitchb+  20   0 2541392 346624  98608 R  95.2  34.2   3:17.14 python
  12890 root       0 -20       0      0      0 I   2.2   0.0   0:04.48 kworker/u17:3-brcmf_wq/mmc1:0001:1
  11103 root       0 -20       0      0      0 I   1.8   0.0   0:37.08 kworker/u17:0-uvcvideo
  12882 root       0 -20       0      0      0 I   0.8   0.0   0:04.62 kworker/u17:2-uvcvideo
     48 root      20   0       0      0      0 S   0.2   0.0   0:00.46 kcompactd2
    500 root      20   0       0      0      0 S   0.2   0.0   0:02.00 brcmf_wdog/mmc1:0001:1
  10199 root      20   0       0      0      0 I   0.2   0.0   0:05.47 kworker/u16:0-v3d_render
  12831 root      20   0       0      0      0 I   0.2   0.0   0:00.06 kworker/1:2-events_power_efficient
  12919 root      20   0       0      0      0 I   0.2   0.0   0:00.54 kworker/u16:2-v3d_render
  12930 root      20   0       0      0      0 I   0.2   0.0   0:00.60 kworker/0:0-events
      1 root      20   0   26000  13584   9696 S   0.0   1.3   0:04.95 systemd
      2 root      20   0       0      0      0 S   0.0   0.0   0:00.01 kthreadd
      3 root      20   0       0      0      0 S   0.0   0.0   0:00.00 pool_workqueue_release
      4 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-rcu_gp
      5 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-sync_wq
vcgencmd samples (three each):
sample 1 get_throttled: throttled=0x0
sample 1 measure_clock arm: frequency(0)=2400017408
sample 1 measure_temp: temp=62.6'C
sample 2 get_throttled: throttled=0x0
sample 2 measure_clock arm: frequency(0)=2400023808
sample 2 measure_temp: temp=62.6'C
sample 3 get_throttled: throttled=0x0
sample 3 measure_clock arm: frequency(0)=2400033792
sample 3 measure_temp: temp=62.0'C
kernel under-voltage/throttling check: no matching lines found
run 3 max: {'fps': 5.6516649913422, 'frame_id_advanced': True, 'rss': 322.34, 'temp': 65.3, 'elapsed': 60.00756859779358}
=== RUN 3/3 MAX diagnostics [preview-open] ===
top -H, second snapshot (first 25 lines):
top - 15:00:15 up  2:54,  2 users,  load average: 1.43, 1.21, 0.70
Threads: 183 total,   3 running, 180 sleeping,   0 stopped,   0 zombie
%Cpu(s): 45.2 us,  2.8 sy,  0.1 ni, 51.1 id,  0.0 wa,  0.0 hi,  0.9 si,  0.0 st 
MiB Mem :    988.5 total,    154.9 free,    476.5 used,    441.5 buff/cache     
MiB Swap:    988.0 total,    961.0 free,     27.0 used.    512.0 avail Mem 

    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND
  13248 glitchb+  20   0 2540240 328928  98608 R  99.4  32.5   1:03.96 python
  13259 glitchb+  20   0 2540240 328928  98608 R  73.3  32.5   0:33.15 python
  13260 glitchb+  20   0 2540240 328928  98608 S   3.2  32.5   0:01.89 python
  12890 root       0 -20       0      0      0 I   3.0   0.0   0:06.20 kworker/u17:3-uvcvideo
  12894 root       0 -20       0      0      0 I   2.0   0.0   0:04.83 kworker/u17:5-uvcvideo
  11103 root       0 -20       0      0      0 I   1.8   0.0   0:39.30 kworker/u17:0-uvcvideo
  13274 glitchb+  20   0 2540240 328928  98608 S   1.6  32.5   0:01.03 python
  13279 glitchb+  20   0 2540240 328928  98608 S   1.0  32.5   0:00.58 SDLAudioP2
   1174 glitchb+  20   0   22272   5200   4032 S   0.6   0.5   0:01.02 sshd-session
  13278 glitchb+  39  19 2540240 328928  98608 S   0.6  32.5   0:00.29 SDLHotplugALSA
  12882 root       0 -20       0      0      0 I   0.4   0.0   0:06.50 kworker/u17:2-uvcvideo
  13198 root      20   0       0      0      0 I   0.4   0.0   0:00.11 kworker/0:2-events
     15 root      20   0       0      0      0 I   0.2   0.0   0:08.87 rcu_preempt
     49 root      20   0       0      0      0 S   0.2   0.0   0:00.48 kcompactd3
    500 root      20   0       0      0      0 S   0.2   0.0   0:02.09 brcmf_wdog/mmc1:0001:1
  10199 root      20   0       0      0      0 I   0.2   0.0   0:05.59 kworker/u16:0-events_unbound
  12246 root      20   0       0      0      0 I   0.2   0.0   0:01.43 kworker/u16:1-v3d_render
  12936 glitchb+  20   0   35920  28736  12096 S   0.2   2.8   0:00.28 python
whole-system top, second snapshot (header and first 15 processes):
top - 15:00:20 up  2:54,  2 users,  load average: 1.48, 1.23, 0.71
Tasks: 151 total,   3 running, 148 sleeping,   0 stopped,   0 zombie
%Cpu(s): 45.2 us,  2.5 sy,  0.2 ni, 51.4 id,  0.0 wa,  0.0 hi,  0.8 si,  0.0 st 
MiB Mem :    988.5 total,    152.3 free,    479.1 used,    441.5 buff/cache     
MiB Swap:    988.0 total,    961.0 free,     27.0 used.    509.4 avail Mem 

    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND
  13248 glitchb+  20   0 2540240 329696  98608 R 179.8  32.6   1:51.13 python
  12882 root       0 -20       0      0      0 I   2.4   0.0   0:06.62 kworker/u17:2-uvcvideo
  11103 root       0 -20       0      0      0 R   2.2   0.0   0:39.41 kworker/u17:0+uvcvideo
  12894 root       0 -20       0      0      0 I   1.4   0.0   0:04.90 kworker/u17:5-uvcvideo
  12890 root       0 -20       0      0      0 I   1.2   0.0   0:06.27 kworker/u17:3-uvcvideo
  10199 root      20   0       0      0      0 I   0.4   0.0   0:05.61 kworker/u16:0-v3d_bin
  12246 root      20   0       0      0      0 I   0.4   0.0   0:01.45 kworker/u16:1-v3d_bin
     15 root      20   0       0      0      0 I   0.2   0.0   0:08.88 rcu_preempt
  13198 root      20   0       0      0      0 I   0.2   0.0   0:00.12 kworker/0:2-events
  13315 glitchb+  20   0   10480   5552   3216 R   0.2   0.5   0:00.02 top
      1 root      20   0   26000  13584   9696 S   0.0   1.3   0:05.01 systemd
      2 root      20   0       0      0      0 S   0.0   0.0   0:00.01 kthreadd
      3 root      20   0       0      0      0 S   0.0   0.0   0:00.00 pool_workqueue_release
      4 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-rcu_gp
      5 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-sync_wq
vcgencmd samples (three each):
sample 1 get_throttled: throttled=0x0
sample 1 measure_clock arm: frequency(0)=2400020480
sample 1 measure_temp: temp=65.3'C
sample 2 get_throttled: throttled=0x0
sample 2 measure_clock arm: frequency(0)=2400020480
sample 2 measure_temp: temp=63.7'C
sample 3 get_throttled: throttled=0x0
sample 3 measure_clock arm: frequency(0)=2400027136
sample 3 measure_temp: temp=63.7'C
kernel under-voltage/throttling check: no matching lines found
run 3 idle: {'fps': 14.887884386147539, 'frame_id_advanced': True, 'rss': 331.2, 'temp': 62.0, 'elapsed': 60.00474977493286}
=== RUN 3/3 IDLE diagnostics [preview-open] ===
top -H, second snapshot (first 25 lines):
top - 15:01:57 up  2:56,  2 users,  load average: 1.43, 1.31, 0.80
Threads: 182 total,   2 running, 180 sleeping,   0 stopped,   0 zombie
%Cpu(s): 24.6 us,  1.7 sy,  0.1 ni, 73.2 id,  0.0 wa,  0.0 hi,  0.4 si,  0.0 st 
MiB Mem :    988.5 total,    147.9 free,    488.5 used,    436.5 buff/cache     
MiB Swap:    988.0 total,    961.0 free,     27.0 used.    500.0 avail Mem 

    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND
  13248 glitchb+  20   0 2540240 339056  98608 R  86.0  33.5   2:40.61 python
  13259 glitchb+  20   0 2540240 339056  98608 S   6.0  33.5   1:27.28 python
  11103 root       0 -20       0      0      0 I   2.8   0.0   0:40.61 kworker/u17:0-brcmf_wq/mmc1:0001:1
  13260 glitchb+  20   0 2540240 339056  98608 S   2.4  33.5   0:04.94 python
  12890 root       0 -20       0      0      0 I   1.6   0.0   0:06.87 kworker/u17:3-uvcvideo
  12894 root       0 -20       0      0      0 I   1.2   0.0   0:06.51 kworker/u17:5-uvcvideo
  13274 glitchb+  20   0 2540240 339056  98608 S   1.2  33.5   0:02.58 python
  13279 glitchb+  20   0 2540240 339056  98608 S   0.6  33.5   0:01.51 SDLAudioP2
   1174 glitchb+  20   0   22272   5200   4032 S   0.4   0.5   0:01.04 sshd-session
  13198 root      20   0       0      0      0 I   0.4   0.0   0:00.19 kworker/0:2-events
      1 root      20   0   26000  13584   9696 S   0.2   1.3   0:05.06 systemd
     22 root      20   0       0      0      0 S   0.2   0.0   0:00.22 ksoftirqd/1
    647 message+  20   0    8720   4240   3296 S   0.2   0.4   0:00.66 dbus-daemon
  10199 root      20   0       0      0      0 I   0.2   0.0   0:05.80 kworker/u16:0-v3d_render
  12919 root      20   0       0      0      0 I   0.2   0.0   0:00.80 kworker/u16:2-v3d_render
  13263 glitchb+  20   0 2540240 339056  98608 S   0.2  33.5   0:00.09 python
  13278 glitchb+  39  19 2540240 339056  98608 S   0.2  33.5   0:00.78 SDLHotplugALSA
  13376 glitchb+  20   0   10496   5552   3216 R   0.2   0.5   0:00.01 top
whole-system top, second snapshot (header and first 15 processes):
top - 15:02:02 up  2:56,  2 users,  load average: 1.40, 1.31, 0.80
Tasks: 150 total,   2 running, 148 sleeping,   0 stopped,   0 zombie
%Cpu(s): 23.0 us,  2.0 sy,  0.1 ni, 74.3 id,  0.0 wa,  0.0 hi,  0.7 si,  0.0 st 
MiB Mem :    988.5 total,    148.8 free,    487.5 used,    437.3 buff/cache     
MiB Swap:    988.0 total,    961.0 free,     27.0 used.    501.0 avail Mem 

    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND
  13248 glitchb+  20   0 2541280 339056  98608 R  94.2  33.5   4:23.99 python
  12894 root       0 -20       0      0      0 I   2.4   0.0   0:06.64 kworker/u17:5-uvcvideo
  11103 root       0 -20       0      0      0 I   1.2   0.0   0:40.67 kworker/u17:0-uvcvideo
  12890 root       0 -20       0      0      0 I   0.8   0.0   0:06.91 kworker/u17:3-uvcvideo
  13122 root       0 -20       0      0      0 I   0.6   0.0   0:03.68 kworker/u17:1-uvcvideo
      1 root      20   0   26000  13584   9696 S   0.2   1.3   0:05.06 systemd
     15 root      20   0       0      0      0 I   0.2   0.0   0:09.10 rcu_preempt
  10199 root      20   0       0      0      0 I   0.2   0.0   0:05.81 kworker/u16:0-v3d_render
  12919 root      20   0       0      0      0 I   0.2   0.0   0:00.81 kworker/u16:2-v3d_render
  13142 root      20   0       0      0      0 I   0.2   0.0   0:00.05 kworker/2:1-mm_percpu_wq
  13198 root      20   0       0      0      0 I   0.2   0.0   0:00.20 kworker/0:2-events
  13379 glitchb+  20   0   10480   5536   3200 R   0.2   0.5   0:00.01 top
      2 root      20   0       0      0      0 S   0.0   0.0   0:00.01 kthreadd
      3 root      20   0       0      0      0 S   0.0   0.0   0:00.00 pool_workqueue_release
      4 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-rcu_gp
vcgencmd samples (three each):
sample 1 get_throttled: throttled=0x0
sample 1 measure_clock arm: frequency(0)=2400023808
sample 1 measure_temp: temp=62.6'C
sample 2 get_throttled: throttled=0x0
sample 2 measure_clock arm: frequency(0)=2400033792
sample 2 measure_temp: temp=61.5'C
sample 3 get_throttled: throttled=0x0
sample 3 measure_clock arm: frequency(0)=2400023808
sample 3 measure_temp: temp=61.5'C
kernel under-voltage/throttling check: no matching lines found
memory_rss_mb after captures: {3: 331.2, 6: 331.2, 10: 331.2}
max fps: PASS; median=5.55, reference=5.50
max rss: PASS; median=322.34, reference=331.14
max temp: FAIL; temperature above reference + 3 C; median=65.30, reference=62.00
idle fps: PASS; median=14.90, reference=14.90
idle rss: PASS; median=338.69, reference=331.55
idle temp: PASS; median=61.50, reference=59.80
median readings: {'max': {'fps': 5.5455614043858965, 'rss': 322.34, 'temp': 65.3}, 'idle': {'fps': 14.90457244162076, 'rss': 338.69, 'temp': 61.5}}
```

## Pi results

- **Timestamp:** 2026-12-06 15:38:23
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
