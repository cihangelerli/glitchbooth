# Diag0: zero-code Pi diagnostics for the unexplained ~95 ms per loop

> One consolidated record per stage (plan v5, section 13). Merged on 9 Dec 2026 from the MacBook and Pi copies; nothing was removed, sections were renamed (`Pi results (sandbox)` became `Sandbox results (MacBook)`).

## 0. Record

| | |
|---|---|
| **Status** | DONE (6 Dec 2026); interpretation in the planning chat and the local reports |

- Display thread about one full core (99 % at max, 83-86 % idle); effect loop 72-73 %; no throttling (`get_throttled` 0x0, ARM clock ~2.4 GHz)
- py-spy `--gil`: Python lock held 30 % idle / 43 % max, mostly by the display thread

---

## C. Manual runs and diagnostics

### Diag0 manual output (Pi)

```
=== MAX: top -H Sun Dec  6 01:52:46 PM +03 2026
top - 13:52:52 up  1:46,  2 users,  load average: 2.08, 1.91, 1.51
Threads: 185 total,   3 running, 182 sleeping,   0 stopped,   0 zombie
%Cpu(s): 45.2 us,  2.1 sy,  0.1 ni, 51.8 id,  0.0 wa,  0.0 hi,  0.8 si,  0.0 st 
MiB Mem :    988.5 total,    186.6 free,    450.1 used,    435.8 buff/cache     
MiB Swap:    988.0 total,    960.9 free,     27.1 used.    538.4 avail Mem 

    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND
  12300 glitchb+  20   0 2540816 318336  98608 R  99.6  31.4   0:44.73 python
  12311 glitchb+  20   0 2540816 318336  98608 R  72.7  31.4   0:28.80 python
  12312 glitchb+  20   0 2540816 318336  98608 S   3.0  31.4   0:01.36 python
  11109 root       0 -20       0      0      0 I   2.6   0.0   0:27.12 kworker/u17:3-uvcvideo
  11563 root       0 -20       0      0      0 I   2.2   0.0   0:13.17 kworker/u17:2-uvcvideo
  11103 root       0 -20       0      0      0 I   1.8   0.0   0:24.64 kworker/u17:0-uvcvideo
  12322 glitchb+  20   0 2540816 318336  98608 S   1.6  31.4   0:00.52 python
   9968 root       0 -20       0      0      0 I   1.0   0.0   0:28.06 kworker/u17:1-uvcvideo
  12331 glitchb+  20   0 2540816 318336  98608 S   1.0  31.4   0:00.40 SDLAudioP2
  12207 root      20   0       0      0      0 I   0.6   0.0   0:00.31 kworker/0:2-events_power_efficient
   1174 glitchb+  20   0   22272   5200   4032 S   0.4   0.5   0:00.82 sshd-session
  10199 root      20   0       0      0      0 I   0.4   0.0   0:03.96 kworker/u16:0-v3d_render
  12330 glitchb+  39  19 2540816 318336  98608 S   0.4  31.4   0:00.19 SDLHotplugALSA
  12358 glitchb+  20   0   10496   5584   3216 R   0.4   0.6   0:00.03 top
     15 root      20   0       0      0      0 I   0.2   0.0   0:06.39 rcu_preempt
  11867 root      20   0       0      0      0 I   0.2   0.0   0:00.08 kworker/2:1-events
  12043 root      20   0       0      0      0 I   0.2   0.0   0:00.68 kworker/u16:3-v3d_render
  12315 glitchb+  20   0 2540816 318336  98608 S   0.2  31.4   0:00.03 python
  12323 glitchb+  20   0 2540816 318336  98608 S   0.2  31.4   0:00.01 python
      1 root      20   0   26000  13568   9696 S   0.0   1.3   0:04.40 systemd
      2 root      20   0       0      0      0 S   0.0   0.0   0:00.01 kthreadd
      3 root      20   0       0      0      0 S   0.0   0.0   0:00.00 pool_workqueue_release
      4 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-rcu_gp
=== MAX: whole-system top Sun Dec  6 01:52:52 PM +03 2026
top - 13:52:57 up  1:47,  2 users,  load average: 2.07, 1.91, 1.51
Tasks: 153 total,   2 running, 151 sleeping,   0 stopped,   0 zombie
%Cpu(s): 44.5 us,  2.4 sy,  0.1 ni, 52.0 id,  0.0 wa,  0.0 hi,  1.1 si,  0.0 st 
MiB Mem :    988.5 total,    184.9 free,    451.5 used,    436.1 buff/cache     
MiB Swap:    988.0 total,    960.9 free,     27.1 used.    537.0 avail Mem 

    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND
  12300 glitchb+  20   0 2540816 319072  98608 R 179.0  31.5   1:26.06 python
  11109 root       0 -20       0      0      0 I   2.4   0.0   0:27.24 kworker/u17:3-uvcvideo
  11103 root       0 -20       0      0      0 I   1.6   0.0   0:24.72 kworker/u17:0-uvcvideo
  11563 root       0 -20       0      0      0 I   1.0   0.0   0:13.23 kworker/u17:2-uvcvideo
   9968 root       0 -20       0      0      0 I   0.8   0.0   0:28.11 kworker/u17:1-uvcvideo
  11146 root       0 -20       0      0      0 I   0.8   0.0   0:20.64 kworker/u17:4-uvcvideo
     15 root      20   0       0      0      0 I   0.2   0.0   0:06.40 rcu_preempt
     22 root      20   0       0      0      0 S   0.2   0.0   0:00.16 ksoftirqd/1
  10199 root      20   0       0      0      0 I   0.2   0.0   0:03.97 kworker/u16:0-v3d_bin
  12043 root      20   0       0      0      0 I   0.2   0.0   0:00.70 kworker/u16:3-v3d_render
  12207 root      20   0       0      0      0 I   0.2   0.0   0:00.32 kworker/0:2-events
      1 root      20   0   26000  13568   9696 S   0.0   1.3   0:04.41 systemd
      2 root      20   0       0      0      0 S   0.0   0.0   0:00.00 kthreadd
=== MAX: throttling and clock (3 samples) Sun Dec  6 01:52:57 PM +03 2026
throttled=0x0
frequency(0)=2400017408
temp=65.3'C
throttled=0x0
frequency(0)=2400020480
temp=65.9'C
throttled=0x0
frequency(0)=2400027136
temp=65.3'C
=== MAX: frames served at /video_feed over 60 s Sun Dec  6 01:53:51 PM +03 2026
333
frame_id A/B: 858 1200 | last_frame_time A/B: 1796554491.355775 1796554551.3370864
FPS: 5.70   (over 60.0 s of booth time, 60.0 s on the clock)
memory_rss_mb: 329.25 | cpu_temp: 64.8'C
=== IDLE: top -H Sun Dec  6 01:55:51 PM +03 2026
top - 13:55:56 up  1:50,  2 users,  load average: 1.75, 1.90, 1.58
Threads: 182 total,   3 running, 179 sleeping,   0 stopped,   0 zombie
%Cpu(s): 44.6 us,  2.2 sy,  0.1 ni, 52.4 id,  0.0 wa,  0.0 hi,  0.7 si,  0.0 st 
MiB Mem :    988.5 total,    168.0 free,    468.2 used,    436.3 buff/cache     
MiB Swap:    988.0 total,    960.9 free,     27.1 used.    520.2 avail Mem 

    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND
  12300 glitchb+  20   0 2540816 337984  98608 R  99.4  33.4   3:48.39 python
  12311 glitchb+  20   0 2540816 337984  98608 R  72.5  33.4   2:42.56 python
  12312 glitchb+  20   0 2540816 337984  98608 S   3.4  33.4   0:07.49 python
  11146 root       0 -20       0      0      0 I   2.6   0.0   0:23.15 kworker/u17:4-uvcvideo
  11563 root       0 -20       0      0      0 I   2.4   0.0   0:14.97 kworker/u17:2-uvcvideo
  12234 root       0 -20       0      0      0 I   1.6   0.0   0:02.52 kworker/u17:6-uvcvideo
  12322 glitchb+  20   0 2540816 337984  98608 S   1.6  33.4   0:03.19 python
  12331 glitchb+  20   0 2540816 337984  98608 S   1.0  33.4   0:02.21 SDLAudioP2
     15 root      20   0       0      0      0 I   0.4   0.0   0:06.84 rcu_preempt
  12330 glitchb+  39  19 2540816 337984  98608 S   0.4  33.4   0:01.14 SDLHotplugALSA
  12043 root      20   0       0      0      0 I   0.2   0.0   0:01.04 kworker/u16:3-v3d_render
  12246 root      20   0       0      0      0 I   0.2   0.0   0:00.34 kworker/u16:1-v3d_render
  12314 glitchb+  20   0 2540816 337984  98608 S   0.2  33.4   0:00.18 python
  12315 glitchb+  20   0 2540816 337984  98608 S   0.2  33.4   0:00.13 python
  12317 glitchb+  20   0 2540816 337984  98608 S   0.2  33.4   0:00.05 python
  12332 glitchb+  20   0 2540816 337984  98608 S   0.2  33.4   0:00.13 python
  12485 root      20   0       0      0      0 I   0.2   0.0   0:00.05 kworker/0:1-events_power_efficient
  12514 glitchb+  20   0   10496   5600   3216 R   0.2   0.6   0:00.02 top
      1 root      20   0   26000  13568   9696 S   0.0   1.3   0:04.50 systemd
      2 root      20   0       0      0      0 S   0.0   0.0   0:00.01 kthreadd
      3 root      20   0       0      0      0 S   0.0   0.0   0:00.00 pool_workqueue_release
      4 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-rcu_gp
      5 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-sync_wq
=== MAX: top -H Sun Dec  6 03:04:41 PM +03 2026
top - 15:04:46 up  2:58,  2 users,  load average: 1.45, 1.31, 0.89
Threads: 182 total,   5 running, 177 sleeping,   0 stopped,   0 zombie
%Cpu(s): 45.2 us,  2.6 sy,  0.1 ni, 51.2 id,  0.1 wa,  0.0 hi,  0.9 si,  0.0 st 
MiB Mem :    988.5 total,    182.2 free,    451.5 used,    439.3 buff/cache     
MiB Swap:    988.0 total,    961.0 free,     27.0 used.    537.0 avail Mem 

    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND
  13500 glitchb+  20   0 2540368 312512  98608 R  99.6  30.9   0:14.57 python
  13511 glitchb+  20   0 2540368 312512  98608 R  73.1  30.9   0:09.36 python
  13512 glitchb+  20   0 2540368 312512  98608 S   3.4  30.9   0:00.37 python
  12890 root       0 -20       0      0      0 R   2.4   0.0   0:09.53 kworker/u17:3-uvcvideo
  13122 root       0 -20       0      0      0 I   2.4   0.0   0:05.55 kworker/u17:1-uvcvideo
  12894 root       0 -20       0      0      0 I   2.2   0.0   0:08.39 kworker/u17:5-uvcvideo
  13517 glitchb+  20   0 2540368 312512  98608 S   1.8  30.9   0:00.16 python
  13531 glitchb+  20   0 2540368 312512  98608 S   1.2  30.9   0:00.13 SDLAudioP2
  13530 glitchb+  39  19 2540368 312512  98608 S   0.6  30.9   0:00.04 SDLHotplugALSA
  11103 root       0 -20       0      0      0 I   0.4   0.0   0:42.38 kworker/u17:0-uvcvideo
  13435 root      20   0       0      0      0 I   0.4   0.0   0:00.06 kworker/0:0-events
      1 root      20   0   26000  13584   9696 S   0.2   1.3   0:05.14 systemd
     15 root      20   0       0      0      0 I   0.2   0.0   0:09.35 rcu_preempt
     93 root     -51   0       0      0      0 S   0.2   0.0   0:01.07 irq/161-mmc1
    500 root      20   0       0      0      0 S   0.2   0.0   0:02.26 brcmf_wdog/mmc1:0001:1
    705 root      20   0  343040  13216  11312 S   0.2   1.3   0:00.84 NetworkManager
   1174 glitchb+  20   0   22272   5200   4032 S   0.2   0.5   0:01.10 sshd-session
  12919 root      20   0       0      0      0 I   0.2   0.0   0:00.96 kworker/u16:2-v3d_bin
  13373 root      20   0       0      0      0 I   0.2   0.0   0:00.15 kworker/u16:3-v3d_bin
  13540 glitchb+  20   0   10496   5584   3216 R   0.2   0.6   0:00.02 top
      2 root      20   0       0      0      0 S   0.0   0.0   0:00.01 kthreadd
      3 root      20   0       0      0      0 S   0.0   0.0   0:00.00 pool_workqueue_release
      4 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-rcu_gp
=== MAX: whole-system top Sun Dec  6 03:04:47 PM +03 2026
top - 15:04:52 up  2:58,  2 users,  load average: 1.66, 1.36, 0.90
Tasks: 150 total,   2 running, 148 sleeping,   0 stopped,   0 zombie
%Cpu(s): 45.1 us,  2.7 sy,  0.2 ni, 51.1 id,  0.0 wa,  0.0 hi,  0.9 si,  0.0 st 
MiB Mem :    988.5 total,    182.7 free,    450.9 used,    439.3 buff/cache     
MiB Swap:    988.0 total,    961.0 free,     27.0 used.    537.6 avail Mem 

    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND
  13500 glitchb+  20   0 2540368 313280  98608 R 179.8  30.9   0:34.58 python
  11103 root       0 -20       0      0      0 I   2.8   0.0   0:42.53 kworker/u17:0-uvcvideo
  12882 root       0 -20       0      0      0 I   1.2   0.0   0:07.82 kworker/u17:2-uvcvideo
  12890 root       0 -20       0      0      0 I   1.2   0.0   0:09.60 kworker/u17:3-uvcvideo
  12894 root       0 -20       0      0      0 I   1.0   0.0   0:08.44 kworker/u17:5-uvcvideo
  13122 root       0 -20       0      0      0 I   1.0   0.0   0:05.60 kworker/u17:1-uvcvideo
     15 root      20   0       0      0      0 I   0.2   0.0   0:09.36 rcu_preempt
  12919 root      20   0       0      0      0 I   0.2   0.0   0:00.97 kworker/u16:2-v3d_render
  13373 root      20   0       0      0      0 I   0.2   0.0   0:00.16 kworker/u16:3-events_unbound
  13435 root      20   0       0      0      0 I   0.2   0.0   0:00.07 kworker/0:0-events
      1 root      20   0   26000  13584   9696 S   0.0   1.3   0:05.14 systemd
      2 root      20   0       0      0      0 S   0.0   0.0   0:00.01 kthreadd
      3 root      20   0       0      0      0 S   0.0   0.0   0:00.00 pool_workqueue_release
=== MAX: throttling and clock (3 samples) Sun Dec  6 03:04:52 PM +03 2026
throttled=0x0
frequency(0)=2400027136
temp=64.2'C
throttled=0x0
frequency(0)=2400020480
temp=64.8'C
throttled=0x0
frequency(0)=2400033792
temp=64.2'C
=== MAX: frames served at /video_feed over 60 s Sun Dec  6 03:05:31 PM +03 2026
324
frame_id A/B: 625 956 | last_frame_time A/B: 1796558792.1638918 1796558852.146232
FPS: 5.52   (over 60.0 s of booth time, 60.0 s on the clock)
memory_rss_mb: 318.59 | cpu_temp: 66.4'C
=== IDLE: top -H Sun Dec  6 03:07:32 PM +03 2026
top - 15:07:37 up  3:01,  2 users,  load average: 1.94, 1.63, 1.09
Threads: 184 total,   3 running, 181 sleeping,   0 stopped,   0 zombie
%Cpu(s): 44.7 us,  2.8 sy,  0.2 ni, 51.5 id,  0.0 wa,  0.0 hi,  0.9 si,  0.0 st 
MiB Mem :    988.5 total,    177.1 free,    460.0 used,    436.9 buff/cache     
MiB Swap:    988.0 total,    961.0 free,     27.0 used.    528.5 avail Mem 

    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND
  13500 glitchb+  20   0 2541408 327184  98352 R  99.4  32.3   3:04.09 python
  13511 glitchb+  20   0 2541408 327184  98352 R  72.5  32.3   2:13.40 python
  13512 glitchb+  20   0 2541408 327184  98352 S   3.0  32.3   0:05.84 python
  12894 root       0 -20       0      0      0 I   2.4   0.0   0:11.03 kworker/u17:5-uvcvideo
  13122 root       0 -20       0      0      0 I   2.2   0.0   0:08.29 kworker/u17:1-uvcvideo
  13517 glitchb+  20   0 2541408 327184  98352 S   1.8  32.3   0:02.63 python
  11146 root       0 -20       0      0      0 I   1.2   0.0   0:35.10 kworker/u17:4-uvcvideo
  13531 glitchb+  20   0 2541408 327184  98352 S   1.0  32.3   0:01.82 SDLAudioP2
  11103 root       0 -20       0      0      0 D   0.8   0.0   0:44.19 kworker/u17:0+brcmf_wq/mmc1:0001:1
  13530 glitchb+  39  19 2541408 327184  98352 S   0.4  32.3   0:00.96 SDLHotplugALSA
     15 root      20   0       0      0      0 I   0.2   0.0   0:09.78 rcu_preempt
    500 root      20   0       0      0      0 S   0.2   0.0   0:02.39 brcmf_wdog/mmc1:0001:1
    643 avahi     20   0    6064   3360   2864 S   0.2   0.3   0:01.70 avahi-daemon
  10199 root      20   0       0      0      0 I   0.2   0.0   0:06.27 kworker/u16:0-v3d_render
  13373 root      20   0       0      0      0 I   0.2   0.0   0:00.42 kworker/u16:3-v3d_render
  13435 root      20   0       0      0      0 I   0.2   0.0   0:00.38 kworker/0:0-events
  13507 glitchb+  20   0 2541408 327184  98352 S   0.2  32.3   0:00.13 python
  13515 glitchb+  20   0 2541408 327184  98352 S   0.2  32.3   0:00.11 python
  13519 glitchb+  20   0 2541408 327184  98352 S   0.2  32.3   0:00.07 python
      1 root      20   0   26000  13584   9696 S   0.0   1.3   0:05.22 systemd
      2 root      20   0       0      0      0 S   0.0   0.0   0:00.01 kthreadd
      3 root      20   0       0      0      0 S   0.0   0.0   0:00.00 pool_workqueue_release
      4 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-rcu_gp
=== IDLE: top -H Sun Dec  6 03:09:00 PM +03 2026
top - 15:09:05 up  3:03,  2 users,  load average: 1.24, 1.51, 1.09
Threads: 184 total,   1 running, 183 sleeping,   0 stopped,   0 zombie
%Cpu(s): 23.2 us,  1.8 sy,  0.1 ni, 74.2 id,  0.1 wa,  0.0 hi,  0.7 si,  0.0 st 
MiB Mem :    988.5 total,    160.2 free,    479.9 used,    432.9 buff/cache     
MiB Swap:    988.0 total,    961.0 free,     27.0 used.    508.6 avail Mem 

    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND
  13500 glitchb+  20   0 2540368 347936  98352 S  82.8  34.4   4:21.26 python
  13511 glitchb+  20   0 2540368 347936  98352 S   6.0  34.4   2:28.22 python
  13512 glitchb+  20   0 2540368 347936  98352 S   2.2  34.4   0:07.99 python
  12894 root       0 -20       0      0      0 I   1.8   0.0   0:12.25 kworker/u17:5-uvcvideo
  13517 glitchb+  20   0 2540368 347936  98352 S   1.6  34.4   0:03.91 python
  11146 root       0 -20       0      0      0 I   1.4   0.0   0:35.81 kworker/u17:4-uvcvideo
  12882 root       0 -20       0      0      0 I   1.2   0.0   0:11.03 kworker/u17:2-brcmf_wq/mmc1:0001:1
  11103 root       0 -20       0      0      0 I   0.8   0.0   0:45.14 kworker/u17:0-uvcvideo
  13531 glitchb+  20   0 2540368 347936  98352 S   0.6  34.4   0:02.47 SDLAudioP2
  13198 root      20   0       0      0      0 I   0.4   0.0   0:00.59 kworker/0:2-events
     15 root      20   0       0      0      0 I   0.2   0.0   0:09.92 rcu_preempt
   1174 glitchb+  20   0   22272   5200   4032 S   0.2   0.5   0:01.21 sshd-session
  10199 root      20   0       0      0      0 I   0.2   0.0   0:06.43 kworker/u16:0-v3d_render
  13373 root      20   0       0      0      0 I   0.2   0.0   0:00.58 kworker/u16:3-v3d_bin
  13514 glitchb+  20   0 2540368 347936  98352 S   0.2  34.4   0:00.34 python
  13530 glitchb+  39  19 2540368 347936  98352 S   0.2  34.4   0:01.30 SDLHotplugALSA
  13732 glitchb+  20   0   10496   5568   3216 R   0.2   0.6   0:00.01 top
      1 root      20   0   26000  13584   9696 S   0.0   1.3   0:05.25 systemd
      2 root      20   0       0      0      0 S   0.0   0.0   0:00.01 kthreadd
      3 root      20   0       0      0      0 S   0.0   0.0   0:00.00 pool_workqueue_release
      4 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-rcu_gp
      5 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-sync_wq
      6 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-kvfree_rcu_reclaim
```

---

## E. Acceptance

- Status line in section 0 is the acceptance record. Waivers, reference updates and the merge commit are noted there. (New stages: fill in the template of plan 13.7.)
