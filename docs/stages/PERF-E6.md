# PERF-E6: does the display's tick rate limit the effect loop? (throwaway experiment)

> One consolidated record per stage (plan v5, section 13). Rebuilt on 11 Dec 2026 from: the raw Pi file `PERF-E6.md` (now section B, **unchanged** apart from the `## Pi results` headings becoming `### Pi results` and the added source line, as was done for ENV1), the approved proposal text (`ENV1_PERF-E6_DISP0.md`, section 3 and Appendix A) and `PERF-E6_results_analysis.md` (merged into the Report in section A). Nothing was removed. The layout follows `ENV1.md` (parts 0, A, B, D, E); I have not seen the template of plan 13.7, so a part C is not invented.

## 0. Record

| | |
|---|---|
| **Status** | DONE 9 Dec 2026. Measurement only: nothing committed, nothing merged. Outcome: **hypothesis confirmed** |

- **Question:** does the display's redraw rate limit the effect loop? Four variants on the Pi, with the throwaway tick patch of section D.1, all knobs at max, one preview tab, two runs of 60 s per variant.
- **Result (max knobs, median of 2 runs):** tick 60: **5.56 fps**; tick 30: **7.95 fps (+43 %)**; tick 15: **9.25 fps (+66 %)**; tick 60 with the Python switch interval at 1 ms: **5.67 fps (+2 %)**. Idle fps unchanged (14.92 to 14.98).
- **Why:** the effect loop's CPU share at max rose from 72.6 % to 86.8 % to 93.5 % as the display thread fell from 99.5 % to 58.3 % to 28.6 % of a core. The switch interval changes nothing.
- **Decision (rule of section A, Proposal 3.4):** the display limits the effects; go to DISP1. **DISP1 was merged on 10 Dec 2026** (tick 30, ticker by time at 54 px/s, cached text): 8.36 fps at max, 14.95 idle.
- **References:** Pi blocks in section B are cited by their time stamp (for example `[B 13:45:13]`). No `reference.json` value was changed by this stage.
- **Follow-up:** DISP0 py-spy recordings (done separately, see `DISP0_profile_analysis.md`); DISP2 (draw only what changed); governor ceiling review after DISP2. The throwaway patch must not remain in `pygame_display.py` (confirmation in section E).

---

## A. Stage brief, proposal, report and sandbox record (MacBook)

Status: **Pi measurements recorded (section B); analysis below.**
Proposal source: `ENV1_PERF-E6_DISP0.md`, section 3 (approved 8 Dec 2026, "ALL APPROVED").
Base: `dev` after E2, OPT1 and ENV1; the clean environment of ENV1 (one OpenCV headless 5.0.0.93, one pygame-ce 2.5.8).

### Stage brief

```
STAGE BRIEF PERF-E6   plan v2.4 + section 16   base: dev (after ENV1)
Goal: find out whether the display's tick rate limits the effect loop (throwaway experiment).
Committed change:   none. Throwaway edit of pygame_display.py on the Pi, reverted with: git checkout -- pygame_display.py
Tests and pass rule: none to pass; the result is the measurement (decision rule in the Proposal, 3.4).
Stop rule: the patch script refuses to run unless each anchor line is found exactly once; never leave the patched file in place when the booth is used by visitors.
```

### Proposal (as approved; DISP0 recordings are in their own record)

#### 3.1 What is changed (throwaway, never committed)
`pygame_display.py` on the Pi, by the script in section D.1, which makes three edits and refuses to run unless each anchor line is found exactly once:
1. `TARGET_FPS = 60` becomes the tested value (60, 30 or 15).
2. A statistics block before the display loop and a time stamp at the start of each tick.
3. Just before the tick wait, a block that every 5 seconds writes one `[DIAG]` log line: ticks per second, mean and maximum busy time of a tick (the wall time of the drawing, which may include a wait for the screen refresh inside `flip`), the share of time the display is busy, and the number of **new video frames per second**.

An optional second argument (0.001) also sets Python's thread switch interval to 1 ms for the variant E3. Nothing else in the file changes; the ticker moves a fixed 0.9 pixels per tick (`TICKER_SPEED`), so at a lower tick rate it moves proportionally slower. Every other animation is time-based.

#### 3.2 One-time preparation (Pi)
Create `/tmp/e6_patch.py` from section D.1, then `cd ~/glitchbooth && git status -sb` (only untracked or modified files under `docs/stages/` allowed).

#### 3.3 Variants (each about 5 minutes: two 60-second max and idle readings and the restarts the tool asks for)

| Variant | Tick target | Extra | Label |
|---|---|---|---|
| E0 | 60 | diagnostics only (the baseline of the session) | `tick60` |
| E1 | 30 | | `tick30` |
| E2 | 15 | | `tick15` |
| E3 (optional) | 60 | switch interval 0.001 | `tick60-sw1ms` |

Always revert before the next patch.

```bash
cd ~/glitchbooth
sudo systemctl stop glitchbooth.service
git checkout -- pygame_display.py
python3 /tmp/e6_patch.py 30            # use 60, 30 or 15; for E3 write:  python3 /tmp/e6_patch.py 60 0.001
sudo systemctl start glitchbooth.service
# open ONE preview tab in the browser, then:
.venv/bin/python tools/baseline.py pi-check PERF-E6 --live --runs 2 --diag --label tick30
grep -h "\[DIAG\]" "$(ls -t ~/glitchbooth/logs/glitchbooth-*.log | head -1)" | tail -n 60
```

#### 3.4 Decision rule (compare every variant with E0 of the same session)

| Result at max knobs | Meaning |
|---|---|
| fps rises by **10 % or more** at tick 30, or **15 % or more** at tick 15, and the effect loop's CPU share rises with it | **The display limits the effects.** Go to DISP1 |
| fps rises by 3 to 10 % | Partly the display; the other half needs the next experiments |
| fps rises by **less than 3 %** while the display thread's CPU clearly falls | The tick rate is **not** the limit; do not start DISP1 on this evidence |
| `[DIAG]` busy mean above 16.7 ms at tick 60 | The display cannot reach 60 ticks per second at all (saturated) |
| E3 changes fps by 5 % or more | Python lock hand-off latency matters (thread discussion T-2) |

Prediction before the run (a prediction, not a result): about 6.5 to 7.5 fps at tick 30 and 7 to 9 fps at tick 15; upper bound about 10.5.

#### 3.6 Revert and confirm
```bash
cd ~/glitchbooth
sudo systemctl stop glitchbooth.service
git checkout -- pygame_display.py
git status -sb
git diff --stat
sudo systemctl start glitchbooth.service
```
`git status -sb` must show no change to any `.py` file and `git diff --stat` must print nothing.

### Report (plan 13.3)

#### 1. Summary
All four variants were measured on 9 Dec 2026 between 13:45 and 14:20 (blocks in section B). The decision rule is met by a wide margin: tick 30 gives +43 % (rule: 10 %) and tick 15 gives +66 % (rule: 15 %), and the effect loop's CPU share rises with the fps. No project file was changed.

#### 2. Live results per variant (references to section B)

| Variant | Block `[B]` | Max fps, run 1 / run 2 | **Median** | vs tick 60 | Idle fps, run 1 / run 2 | Median | RSS max / idle (median) | Temperature max / idle (median) | T6 |
|---|---|---|---|---|---|---|---|---|---|
| tick 60 | `[B 13:45:13]` | 5.50 / 5.62 | **5.56** | n/a | 14.90 / 14.94 | 14.92 | 332.46 / 328.80 MB | 65.05 / 61.45 C | FAIL (temperature only, advisory: 65.05 against 62.0 + 3) |
| tick 30 | `[B 13:58:26]` | 7.89 / 8.00 | **7.95** | **+43.0 %** | 14.95 / 14.96 | 14.95 | 328.67 / 335.61 MB | 62.85 / 57.35 C | PASS |
| tick 15 | `[B 14:07:33]` | 9.23 / 9.28 | **9.25** | **+66.4 %** | 14.97 / 14.99 | 14.98 | 325.89 / 331.53 MB | 62.60 / 56.55 C | PASS |
| tick 60 + 1 ms switch interval | `[B 14:19:10]` | 5.65 / 5.69 | **5.67** | **+2.0 %** | 14.92 / 14.94 | 14.93 | 327.14 / 333.74 MB | 64.80 / 62.55 C | PASS |

- **The first tick-30 attempt (`[B 13:48:39]`) is not a measurement:** the tool could not reach `localhost:5000/state` (connection refused, the service was not running). The repeat at 13:58:26 is the valid one.
- The two runs of each variant agree within 1.5 %.
- Throttle flags were `0x0` and the kernel log had no under-voltage or throttling line in every `--diag` sample; the ARM clock was about 2.4 GHz.

#### 3. Per-thread CPU (from the `top -H` snapshots inside each live run, section B)
Threads are attributed by thread id: the lowest id is the display (the main thread), the next one the effect loop, the third the camera thread. (Ordering the rows by CPU share would swap the labels at the lower tick rates.)

| Variant | Display, max (runs 1 / 2) | Display, idle | Effect loop, max (runs 1 / 2) | Camera, max |
|---|---|---|---|---|
| tick 60 | 99.4 / 99.6 % | 87.2 / 87.8 % | 72.5 / 72.7 % | 3.6 to 3.8 % |
| tick 30 | 58.9 / 57.7 % | 42.5 / 42.1 % | 86.6 / 87.0 % | 3.2 to 3.4 % |
| tick 15 | 28.9 / 28.3 % | 25.1 / 25.9 % | 93.8 / 93.2 % | 2.8 to 3.0 % |
| tick 60 + 1 ms | 98.4 / 98.6 % | 87.6 / 85.2 % | 75.1 / 74.9 % | 3.4 to 3.6 % |

#### 4. What the display reports itself (`[DIAG]`, owner-supplied lines of 9 Dec; see D.2)
At tick 60 the display cannot reach its target under load (about 52 ticks per second at max, busy 19 ms per tick, 99 % busy); at idle it reaches about 62 ticks per second with 13.7 ms per tick (85 % busy). At the lower targets it reaches them exactly (30.2 and 15.1 ticks per second). The number of new video frames per second at max (5.6, 8.0, 9.2) equals the live fps of the same variant, which confirms the live reading. A tick costs about 14 to 20 ms in every variant: the cost per tick does not fall with the rate.

#### 5. Interpretation (derived from sections 2 and 3; order of magnitude)
The isolated cost of one pass is about 86.6 ms (whole pipeline 83.29 ms from ENV1 plus about 3.3 ms of loop work).

| Variant | Pass time (1000 / fps) | CPU time per pass (loop CPU x pass time) | Waiting off the CPU | Slower than isolated |
|---|---|---|---|---|
| tick 60 | 179.9 ms | 130.6 ms | 49.3 ms | 44.0 ms |
| tick 30 | 125.8 ms | 109.2 ms | 16.6 ms | 22.6 ms |
| tick 15 | 108.1 ms | 101.1 ms | 7.0 ms | 14.5 ms |

- Both parts of the earlier gap (the 49 ms of waiting and the 44 ms of slower execution) shrink together as the display does less. This supports the explanation of the earlier rounds (the display's Python-lock use and its cache and memory traffic slow the effect loop); the experiment cannot separate the two mechanisms and does not need to.
- **The switch interval is not the cause** (+2 %): the amount of display work matters, not how fast the lock changes hands.
- **A display tick is expensive on its own** (about 14 to 20 ms), so two things must be reduced: how many ticks run, and what each costs. The first is DISP1 (done); the second is DISP2.

#### 6. What could not be tested / caveats
- Two runs per variant (the tool's setting).
- Thread attribution rests on thread creation order; it is consistent with the `[DIAG]` busy shares (29 %, 56 %, 99 %) and with the loop's CPU rising as the display falls.
- The decomposition in section 5 is derived from CPU shares and the isolated timing, not measured directly.
- The ticker moved proportionally slower at the lower tick rates (per-tick speed in the patched file); the look of the ticker, countdown and review screens was not judged at those rates. DISP1 converted the ticker to pixels per second.
- The raw `[DIAG]` lines are not in this file (the Pi's session logs rotate); D.2 holds their summary.

#### 7. Consequences for the plan
The display work is the main lever (DISP1 merged: 8.36 fps; DISP2 proposed); the governor's 10 fps ceiling needs a second look after DISP2; thread discussion item T-2 (switch interval) is closed.

### How this was done (for `docs/OPERATIONS.md`, D72)
To test whether the display's tick rate limits the effects: save the patch script (D.1) as `/tmp/e6_patch.py`; for each tick target stop the service, `git checkout -- pygame_display.py`, run `python3 /tmp/e6_patch.py <60|30|15>`, start the service, open one preview tab, run `.venv/bin/python tools/baseline.py pi-check <ID> --live --runs 2 --diag --label tick<N>`, and read the `[DIAG]` lines from the newest log. Finish with the revert block of the Proposal, 3.6.

---

## B. Pi record (results appended by `pi-check` on the Pi)

### Source: Pi, PERF-E6

### Pi results

- **Timestamp:** 2026-12-09 13:45:13
- **Mode:** pi
- **`tuning.py` hash:** `275a7e187eeade13`

| Check | Result |
|---|---|
| T6 live | FAIL |

**Thresholds used:**
- D27 (Plan 12.5), median of 2 runs: FPS >= 90% of reference, RSS <= +10 MB, temperature <= +3 C for max and idle

### `tools/baseline.py pi-check --live --runs 2 --diag --label tick60`
```
Service control: the tool does not start or stop the service.
run 1 max: {'fps': 5.501677513999469, 'frame_id_advanced': True, 'rss': 335.36, 'temp': 63.7, 'elapsed': 60.006019830703735}
=== RUN 1/2 MAX diagnostics [tick60] ===
top -H, second snapshot (first 25 lines):
top - 13:38:23 up 18 min,  1 user,  load average: 1.30, 0.97, 0.87
Threads: 181 total,   3 running, 178 sleeping,   0 stopped,   0 zombie
%Cpu(s): 45.1 us,  3.2 sy,  0.2 ni, 50.2 id,  0.1 wa,  0.0 hi,  1.3 si,  0.0 st 
MiB Mem :    988.5 total,    164.2 free,    506.7 used,    428.6 buff/cache     
MiB Swap:    988.0 total,    965.7 free,     22.3 used.    481.8 avail Mem 

    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND
   9459 glitchb+  20   0 2540848 343232 102512 R  99.4  33.9   3:14.88 python
   9471 glitchb+  20   0 2540848 343232 102512 R  72.5  33.9   0:21.15 python
   9472 glitchb+  20   0 2540848 343232 102512 S   3.8  33.9   0:05.56 python
   1311 root       0 -20       0      0      0 I   2.6   0.0   0:06.48 kworker/u17:5-uvcvideo
   9513 root       0 -20       0      0      0 I   2.4   0.0   0:02.72 kworker/u17:2-uvcvideo
    590 root       0 -20       0      0      0 I   2.0   0.0   0:11.16 kworker/u17:1-uvcvideo
   9484 glitchb+  20   0 2540848 343232 102512 S   2.0  33.9   0:01.34 python
    603 root       0 -20       0      0      0 I   1.2   0.0   0:10.56 kworker/u17:3-uvcvideo
   9490 glitchb+  20   0 2540848 343232 102512 S   1.2  33.9   0:01.60 SDLAudioP2
   1256 glitchb+  20   0   22272   6672   4832 S   0.8   0.7   0:00.76 sshd-session
     52 root      20   0       0      0      0 S   0.6   0.0   0:00.25 kcompactd3
   9489 glitchb+  39  19 2540848 343232 102512 S   0.6  33.9   0:00.79 SDLHotplugALSA
   9587 root      20   0       0      0      0 I   0.4   0.0   0:00.08 kworker/0:1-events
     16 root      20   0       0      0      0 I   0.2   0.0   0:01.28 rcu_preempt
     47 root      20   0       0      0      0 I   0.2   0.0   0:01.35 kworker/u16:1-v3d_render
    529 root      20   0       0      0      0 S   0.2   0.0   0:00.14 brcmf_wdog/mmc1:0001:1
   9445 root      20   0       0      0      0 I   0.2   0.0   0:00.02 kworker/2:0-events_power_efficient
   9463 glitchb+  20   0 2540848 343232 102512 S   0.2  33.9   0:00.17 python
whole-system top, second snapshot (header and first 15 processes):
top - 13:38:28 up 19 min,  1 user,  load average: 1.43, 1.01, 0.88
Tasks: 149 total,   2 running, 147 sleeping,   0 stopped,   0 zombie
%Cpu(s): 45.4 us,  2.5 sy,  0.1 ni, 51.2 id,  0.0 wa,  0.0 hi,  0.8 si,  0.0 st 
MiB Mem :    988.5 total,    162.2 free,    511.0 used,    426.4 buff/cache     
MiB Swap:    988.0 total,    965.7 free,     22.3 used.    477.5 avail Mem 

    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND
   9459 glitchb+  20   0 2540848 343248 102512 R 180.2  33.9   3:55.95 python
    590 root       0 -20       0      0      0 I   2.4   0.0   0:11.29 kworker/u17:1-uvcvideo
    603 root       0 -20       0      0      0 I   2.0   0.0   0:10.66 kworker/u17:3-uvcvideo
   9349 root       0 -20       0      0      0 I   2.0   0.0   0:04.01 kworker/u17:0-uvcvideo
   9513 root       0 -20       0      0      0 I   1.2   0.0   0:02.79 kworker/u17:2-uvcvideo
     16 root      20   0       0      0      0 I   0.4   0.0   0:01.30 rcu_preempt
     47 root      20   0       0      0      0 I   0.4   0.0   0:01.37 kworker/u16:1-v3d_render
     95 root     -51   0       0      0      0 S   0.2   0.0   0:00.09 irq/161-mmc1
   9350 root      20   0       0      0      0 I   0.2   0.0   0:00.32 kworker/u16:0-v3d_bin
   9587 root      20   0       0      0      0 I   0.2   0.0   0:00.09 kworker/0:1-events
   9612 glitchb+  20   0   10480   5568   3232 R   0.2   0.6   0:00.01 top
      1 root      20   0   26000  13824   9696 S   0.0   1.4   0:03.36 systemd
      2 root      20   0       0      0      0 S   0.0   0.0   0:00.00 kthreadd
      3 root      20   0       0      0      0 S   0.0   0.0   0:00.00 pool_workqueue_release
      4 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-rcu_gp
vcgencmd samples (three each):
sample 1 get_throttled: throttled=0x0
sample 1 measure_clock arm: frequency(0)=2400033792
sample 1 measure_temp: temp=63.7'C
sample 2 get_throttled: throttled=0x0
sample 2 measure_clock arm: frequency(0)=2400023808
sample 2 measure_temp: temp=62.6'C
sample 3 get_throttled: throttled=0x0
sample 3 measure_clock arm: frequency(0)=2400033792
sample 3 measure_temp: temp=63.1'C
kernel under-voltage/throttling check: no matching lines found
run 1 idle: {'fps': 14.904795793432305, 'frame_id_advanced': True, 'rss': 327.44, 'temp': 62.0, 'elapsed': 60.00443410873413}
=== RUN 1/2 IDLE diagnostics [tick60] ===
top -H, second snapshot (first 25 lines):
top - 13:39:57 up 20 min,  1 user,  load average: 1.46, 1.18, 0.96
Threads: 182 total,   4 running, 178 sleeping,   0 stopped,   0 zombie
%Cpu(s): 24.5 us,  2.1 sy,  0.1 ni, 72.6 id,  0.1 wa,  0.0 hi,  0.6 si,  0.0 st 
MiB Mem :    988.5 total,    176.8 free,    496.0 used,    426.8 buff/cache     
MiB Swap:    988.0 total,    965.7 free,     22.3 used.    492.5 avail Mem 

    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND
   9459 glitchb+  20   0 2540848 332000 102512 R  87.2  32.8   4:46.05 python
   9471 glitchb+  20   0 2540848 332000 102512 S   7.2  32.8   1:13.70 python
   9472 glitchb+  20   0 2540848 332000 102512 S   2.4  32.8   0:08.71 python
   9629 root       0 -20       0      0      0 I   2.4   0.0   0:00.51 kworker/u17:6-uvcvideo
   1297 root       0 -20       0      0      0 I   1.6   0.0   0:08.84 kworker/u17:4-uvcvideo
   9484 glitchb+  20   0 2540848 332000 102512 S   1.6  32.8   0:02.90 python
   9349 root       0 -20       0      0      0 I   1.2   0.0   0:05.32 kworker/u17:0-uvcvideo
    590 root       0 -20       0      0      0 I   1.0   0.0   0:12.56 kworker/u17:1-uvcvideo
   9490 glitchb+  20   0 2540848 332000 102512 S   0.6  32.8   0:02.51 SDLAudioP2
    101 root      20   0       0      0      0 I   0.4   0.0   0:00.24 kworker/0:3-events
   9475 glitchb+  20   0 2540848 332000 102512 S   0.4  32.8   0:00.06 python
   9489 glitchb+  39  19 2540848 332000 102512 S   0.4  32.8   0:01.27 SDLHotplugALSA
      1 root      20   0   26000  13824   9696 S   0.2   1.4   0:03.40 systemd
     16 root      20   0       0      0      0 I   0.2   0.0   0:01.49 rcu_preempt
     47 root      20   0       0      0      0 R   0.2   0.0   0:01.52 kworker/u16:1-v3d_bin
    529 root      20   0       0      0      0 S   0.2   0.0   0:00.20 brcmf_wdog/mmc1:0001:1
   1256 glitchb+  20   0   22272   6672   4832 S   0.2   0.7   0:00.77 sshd-session
   9463 glitchb+  20   0 2540848 332000 102512 S   0.2  32.8   0:00.26 python
whole-system top, second snapshot (header and first 15 processes):
top - 13:40:03 up 20 min,  1 user,  load average: 1.50, 1.19, 0.97
Tasks: 150 total,   2 running, 148 sleeping,   0 stopped,   0 zombie
%Cpu(s): 24.6 us,  1.8 sy,  0.1 ni, 73.0 id,  0.1 wa,  0.0 hi,  0.5 si,  0.0 st 
MiB Mem :    988.5 total,    175.4 free,    497.3 used,    426.8 buff/cache     
MiB Swap:    988.0 total,    965.7 free,     22.3 used.    491.2 avail Mem 

    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND
   9459 glitchb+  20   0 2540848 335264 102512 R  98.2  33.1   6:22.13 python
   9629 root       0 -20       0      0      0 I   2.0   0.0   0:00.61 kworker/u17:6-brcmf_wq/mmc1:0001:1
    590 root       0 -20       0      0      0 I   1.6   0.0   0:12.64 kworker/u17:1-uvcvideo
   1297 root       0 -20       0      0      0 I   1.2   0.0   0:08.91 kworker/u17:4-uvcvideo
   9349 root       0 -20       0      0      0 I   0.8   0.0   0:05.36 kworker/u17:0-uvcvideo
     16 root      20   0       0      0      0 I   0.2   0.0   0:01.50 rcu_preempt
     47 root      20   0       0      0      0 I   0.2   0.0   0:01.53 kworker/u16:1-v3d_render
     52 root      20   0       0      0      0 S   0.2   0.0   0:00.26 kcompactd3
    101 root      20   0       0      0      0 I   0.2   0.0   0:00.25 kworker/0:3-events_power_efficient
   9538 root      20   0       0      0      0 I   0.2   0.0   0:00.25 kworker/u16:3-v3d_render
      1 root      20   0   26000  13824   9696 S   0.0   1.4   0:03.40 systemd
      2 root      20   0       0      0      0 S   0.0   0.0   0:00.00 kthreadd
      3 root      20   0       0      0      0 S   0.0   0.0   0:00.00 pool_workqueue_release
      4 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-rcu_gp
      5 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-sync_wq
vcgencmd samples (three each):
sample 1 get_throttled: throttled=0x0
sample 1 measure_clock arm: frequency(0)=2400027136
sample 1 measure_temp: temp=60.9'C
sample 2 get_throttled: throttled=0x0
sample 2 measure_clock arm: frequency(0)=2400027136
sample 2 measure_temp: temp=63.1'C
sample 3 get_throttled: throttled=0x0
sample 3 measure_clock arm: frequency(0)=2400020480
sample 3 measure_temp: temp=61.5'C
kernel under-voltage/throttling check: no matching lines found
run 2 max: {'fps': 5.618383091802851, 'frame_id_advanced': True, 'rss': 329.56, 'temp': 66.4, 'elapsed': 60.00490760803223}
=== RUN 2/2 MAX diagnostics [tick60] ===
top -H, second snapshot (first 25 lines):
top - 13:42:30 up 23 min,  2 users,  load average: 1.90, 1.43, 1.09
Threads: 184 total,   3 running, 181 sleeping,   0 stopped,   0 zombie
%Cpu(s): 45.0 us,  2.6 sy,  0.1 ni, 51.6 id,  0.0 wa,  0.0 hi,  0.6 si,  0.0 st 
MiB Mem :    988.5 total,    131.6 free,    509.5 used,    458.5 buff/cache     
MiB Swap:    988.0 total,    966.2 free,     21.7 used.    479.0 avail Mem 

    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND
   9755 glitchb+  20   0 2539920 337456 103600 R  99.6  33.3   1:27.60 python
   9767 glitchb+  20   0 2539920 337456 103600 R  72.7  33.3   0:46.76 python
   9768 glitchb+  20   0 2539920 337456 103600 S   3.6  33.3   0:02.76 python
   9349 root       0 -20       0      0      0 I   2.8   0.0   0:07.88 kworker/u17:0-uvcvideo
   1311 root       0 -20       0      0      0 I   1.6   0.0   0:07.77 kworker/u17:5-uvcvideo
   9781 glitchb+  20   0 2539920 337456 103600 S   1.6  33.3   0:01.67 python
    590 root       0 -20       0      0      0 I   1.2   0.0   0:14.55 kworker/u17:1-uvcvideo
   9629 root       0 -20       0      0      0 I   1.2   0.0   0:02.90 kworker/u17:6-uvcvideo
   9786 glitchb+  20   0 2539920 337456 103600 S   1.0  33.3   0:00.81 SDLAudioP2
    603 root       0 -20       0      0      0 I   0.8   0.0   0:11.10 kworker/u17:3-uvcvideo
   1256 glitchb+  20   0   22272   6672   4832 S   0.6   0.7   0:00.81 sshd-session
    101 root      20   0       0      0      0 I   0.4   0.0   0:00.56 kworker/0:3-events_freezable
   9785 glitchb+  39  19 2539920 337456 103600 S   0.4  33.3   0:00.39 SDLHotplugALSA
     16 root      20   0       0      0      0 I   0.2   0.0   0:01.77 rcu_preempt
     47 root      20   0       0      0      0 I   0.2   0.0   0:01.79 kworker/u16:1-v3d_render
   9538 root      20   0       0      0      0 I   0.2   0.0   0:00.40 kworker/u16:3-v3d_render
   9759 glitchb+  20   0 2539920 337456 103600 S   0.2  33.3   0:00.18 python
   9787 glitchb+  20   0 2539920 337456 103600 S   0.2  33.3   0:00.07 python
whole-system top, second snapshot (header and first 15 processes):
top - 13:42:35 up 23 min,  2 users,  load average: 1.99, 1.45, 1.10
Tasks: 152 total,   2 running, 150 sleeping,   0 stopped,   0 zombie
%Cpu(s): 45.4 us,  2.4 sy,  0.1 ni, 51.2 id,  0.0 wa,  0.0 hi,  1.0 si,  0.0 st 
MiB Mem :    988.5 total,    131.9 free,    509.2 used,    458.5 buff/cache     
MiB Swap:    988.0 total,    966.2 free,     21.7 used.    479.3 avail Mem 

    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND
   9755 glitchb+  20   0 2539920 337456 103600 R 180.2  33.3   2:30.43 python
    590 root       0 -20       0      0      0 I   3.6   0.0   0:14.74 kworker/u17:1-uvcvideo
   1311 root       0 -20       0      0      0 I   2.0   0.0   0:07.88 kworker/u17:5-uvcvideo
   9349 root       0 -20       0      0      0 I   1.4   0.0   0:07.95 kworker/u17:0-uvcvideo
     15 root      20   0       0      0      0 S   0.2   0.0   0:00.29 ksoftirqd/0
     16 root      20   0       0      0      0 I   0.2   0.0   0:01.78 rcu_preempt
     47 root      20   0       0      0      0 I   0.2   0.0   0:01.80 kworker/u16:1-v3d_bin
    101 root      20   0       0      0      0 I   0.2   0.0   0:00.57 kworker/0:3-events
    529 root      20   0       0      0      0 S   0.2   0.0   0:00.30 brcmf_wdog/mmc1:0001:1
   9538 root      20   0       0      0      0 I   0.2   0.0   0:00.41 kworker/u16:3-v3d_render
   9629 root       0 -20       0      0      0 I   0.2   0.0   0:02.91 kworker/u17:6-uvcvideo
   9834 glitchb+  20   0   10480   5648   3312 R   0.2   0.6   0:00.01 top
      1 root      20   0   26000  13840   9696 S   0.0   1.4   0:03.48 systemd
      2 root      20   0       0      0      0 S   0.0   0.0   0:00.00 kthreadd
      3 root      20   0       0      0      0 S   0.0   0.0   0:00.00 pool_workqueue_release
vcgencmd samples (three each):
sample 1 get_throttled: throttled=0x0
sample 1 measure_clock arm: frequency(0)=2400027136
sample 1 measure_temp: temp=65.9'C
sample 2 get_throttled: throttled=0x0
sample 2 measure_clock arm: frequency(0)=2400030464
sample 2 measure_temp: temp=64.2'C
sample 3 get_throttled: throttled=0x0
sample 3 measure_clock arm: frequency(0)=2400037120
sample 3 measure_temp: temp=65.3'C
kernel under-voltage/throttling check: no matching lines found
run 2 idle: {'fps': 14.938279870105328, 'frame_id_advanced': True, 'rss': 330.16, 'temp': 60.9, 'elapsed': 60.00202798843384}
=== RUN 2/2 IDLE diagnostics [tick60] ===
top -H, second snapshot (first 25 lines):
top - 13:43:56 up 24 min,  2 users,  load average: 1.62, 1.49, 1.15
Threads: 183 total,   3 running, 180 sleeping,   0 stopped,   0 zombie
%Cpu(s): 24.6 us,  2.0 sy,  0.1 ni, 72.5 id,  0.0 wa,  0.0 hi,  0.6 si,  0.0 st 
MiB Mem :    988.5 total,    167.2 free,    511.2 used,    421.1 buff/cache     
MiB Swap:    988.0 total,    966.2 free,     21.7 used.    477.3 avail Mem 

    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND
   9755 glitchb+  20   0 2539920 338080 102528 R  87.8  33.4   2:50.84 python
   9767 glitchb+  20   0 2539920 338080 102528 S   5.8  33.4   1:36.91 python
   9629 root       0 -20       0      0      0 I   2.4   0.0   0:04.07 kworker/u17:6-uvcvideo
   9768 glitchb+  20   0 2539920 338080 102528 S   2.2  33.4   0:05.59 python
    590 root       0 -20       0      0      0 R   1.6   0.0   0:16.21 kworker/u17:1+uvcvideo
   9781 glitchb+  20   0 2539920 338080 102528 S   1.4  33.4   0:02.99 python
   9349 root       0 -20       0      0      0 I   1.0   0.0   0:08.63 kworker/u17:0-uvcvideo
    603 root       0 -20       0      0      0 I   0.8   0.0   0:12.07 kworker/u17:3-uvcvideo
   9786 glitchb+  20   0 2539920 338080 102528 S   0.6  33.4   0:01.61 SDLAudioP2
   9785 glitchb+  39  19 2539920 338080 102528 S   0.4  33.4   0:00.82 SDLHotplugALSA
     15 root      20   0       0      0      0 S   0.2   0.0   0:00.32 ksoftirqd/0
    101 root      20   0       0      0      0 I   0.2   0.0   0:00.66 kworker/0:3-events
   1256 glitchb+  20   0   22272   6672   4832 S   0.2   0.7   0:00.82 sshd-session
   9350 root      20   0       0      0      0 I   0.2   0.0   0:00.71 kworker/u16:0-v3d_render
   9759 glitchb+  20   0 2539920 338080 102528 S   0.2  33.4   0:00.26 python
   9770 glitchb+  20   0 2539920 338080 102528 S   0.2  33.4   0:00.09 python
   9886 glitchb+  20   0   10496   5712   3312 R   0.2   0.6   0:00.01 top
      1 root      20   0   26000  13776   9632 S   0.0   1.4   0:03.51 systemd
whole-system top, second snapshot (header and first 15 processes):
top - 13:44:01 up 24 min,  2 users,  load average: 1.57, 1.49, 1.15
Tasks: 151 total,   2 running, 149 sleeping,   0 stopped,   0 zombie
%Cpu(s): 26.0 us,  1.6 sy,  0.0 ni, 72.1 id,  0.0 wa,  0.0 hi,  0.3 si,  0.0 st 
MiB Mem :    988.5 total,    168.5 free,    509.9 used,    421.1 buff/cache     
MiB Swap:    988.0 total,    966.2 free,     21.7 used.    478.6 avail Mem 

    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND
   9755 glitchb+  20   0 2539920 338080 102528 R 106.8  33.4   4:45.89 python
   9349 root       0 -20       0      0      0 I   2.8   0.0   0:08.77 kworker/u17:0-uvcvideo
   9629 root       0 -20       0      0      0 I   1.4   0.0   0:04.15 kworker/u17:6-uvcvideo
    603 root       0 -20       0      0      0 I   1.0   0.0   0:12.12 kworker/u17:3-brcmf_wq/mmc1:0001:1
     15 root      20   0       0      0      0 S   0.2   0.0   0:00.32 ksoftirqd/0
    101 root      20   0       0      0      0 I   0.2   0.0   0:00.67 kworker/0:3-events
   9350 root      20   0       0      0      0 I   0.2   0.0   0:00.72 kworker/u16:0-v3d_bin
   9538 root      20   0       0      0      0 I   0.2   0.0   0:00.58 kworker/u16:3-v3d_render
   9890 glitchb+  20   0   10480   5648   3312 R   0.2   0.6   0:00.01 top
      1 root      20   0   26000  13776   9632 S   0.0   1.4   0:03.52 systemd
      2 root      20   0       0      0      0 S   0.0   0.0   0:00.00 kthreadd
      3 root      20   0       0      0      0 S   0.0   0.0   0:00.00 pool_workqueue_release
      4 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-rcu_gp
      5 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-sync_wq
      6 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-kvfree_rcu_reclaim
vcgencmd samples (three each):
sample 1 get_throttled: throttled=0x0
sample 1 measure_clock arm: frequency(0)=2400030464
sample 1 measure_temp: temp=63.7'C
sample 2 get_throttled: throttled=0x0
sample 2 measure_clock arm: frequency(0)=2400030464
sample 2 measure_temp: temp=62.0'C
sample 3 get_throttled: throttled=0x0
sample 3 measure_clock arm: frequency(0)=2400027136
sample 3 measure_temp: temp=62.6'C
kernel under-voltage/throttling check: no matching lines found
memory_rss_mb after captures: {3: 330.16, 6: 330.16, 10: 330.16}
max fps: PASS; median=5.56, reference=5.50
max rss: PASS; median=332.46, reference=331.14
max temp: FAIL; temperature above reference + 3 C; median=65.05, reference=62.00
idle fps: PASS; median=14.92, reference=14.90
idle rss: PASS; median=328.80, reference=331.55
idle temp: PASS; median=61.45, reference=59.80
median readings: {'max': {'fps': 5.5600303029011595, 'rss': 332.46000000000004, 'temp': 65.05000000000001}, 'idle': {'fps': 14.921537831768816, 'rss': 328.8, 'temp': 61.45}}
```

### Pi results

- **Timestamp:** 2026-12-09 13:48:39
- **Mode:** pi
- **`tuning.py` hash:** `275a7e187eeade13`

| Check | Result |
|---|---|
| T6 live | FAIL |

**Thresholds used:**
- D27 (Plan 12.5), median of 2 runs: FPS >= 90% of reference, RSS <= +10 MB, temperature <= +3 C for max and idle

### `tools/baseline.py pi-check --live --runs 2 --diag --label tick30`
```
FAIL live: cannot reach http://localhost:5000/state (<urlopen error [Errno 111] Connection refused>)
```

### Pi results

- **Timestamp:** 2026-12-09 13:58:26
- **Mode:** pi
- **`tuning.py` hash:** `275a7e187eeade13`

| Check | Result |
|---|---|
| T6 live | PASS |

**Thresholds used:**
- D27 (Plan 12.5), median of 2 runs: FPS >= 90% of reference, RSS <= +10 MB, temperature <= +3 C for max and idle

### `tools/baseline.py pi-check --live --runs 2 --diag --label tick30`
```
Service control: the tool does not start or stop the service.
run 1 max: {'fps': 7.89328523446665, 'frame_id_advanced': True, 'rss': 329.06, 'temp': 62.6, 'elapsed': 60.00397253036499}
=== RUN 1/2 MAX diagnostics [tick30] ===
top -H, second snapshot (first 25 lines):
top - 13:51:06 up 31 min,  2 users,  load average: 0.98, 1.10, 1.09
Threads: 184 total,   3 running, 181 sleeping,   0 stopped,   0 zombie
%Cpu(s): 37.9 us,  1.8 sy,  0.0 ni, 59.5 id,  0.0 wa,  0.0 hi,  0.7 si,  0.0 st 
MiB Mem :    988.5 total,    148.2 free,    503.8 used,    447.7 buff/cache     
MiB Swap:    988.0 total,    966.3 free,     21.7 used.    484.7 avail Mem 

    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND
  10191 glitchb+  20   0 2541552 331280 102640 R  86.6  32.7   0:26.60 python
  10180 glitchb+  20   0 2541552 331280 102640 R  58.9  32.7   0:42.78 python
  10192 glitchb+  20   0 2541552 331280 102640 S   3.2  32.7   0:01.99 python
   9349 root       0 -20       0      0      0 I   2.4   0.0   0:13.05 kworker/u17:0-uvcvideo
  10040 root       0 -20       0      0      0 I   2.0   0.0   0:01.31 kworker/u17:2-brcmf_wq/mmc1:0001:1
  10199 glitchb+  20   0 2541552 331280 102640 S   1.6  32.7   0:00.96 python
   9629 root       0 -20       0      0      0 I   1.4   0.0   0:06.96 kworker/u17:6-uvcvideo
  10211 glitchb+  20   0 2541552 331280 102640 S   0.8  32.7   0:00.58 SDLAudioP2
  10044 root      20   0       0      0      0 I   0.4   0.0   0:00.13 kworker/0:1-events
  10210 glitchb+  39  19 2541552 331280 102640 S   0.4  32.7   0:00.30 SDLHotplugALSA
     16 root      20   0       0      0      0 I   0.2   0.0   0:02.46 rcu_preempt
    599 root      20   0       0      0      0 S   0.2   0.0   0:00.03 jbd2/mmcblk0p3-8
   1256 glitchb+  20   0   22272   6704   4848 S   0.2   0.7   0:00.92 sshd-session
   1311 root       0 -20       0      0      0 I   0.2   0.0   0:12.20 kworker/u17:5-uvcvideo
   9538 root      20   0       0      0      0 I   0.2   0.0   0:00.90 kworker/u16:3-events_unbound
   9643 root      20   0       0      0      0 I   0.2   0.0   0:00.06 kworker/2:1-events
  10184 glitchb+  20   0 2541552 331280 102640 S   0.2  32.7   0:00.05 python
  10187 glitchb+  20   0 2541552 331280 102640 S   0.2  32.7   0:00.04 python
whole-system top, second snapshot (header and first 15 processes):
top - 13:51:11 up 31 min,  2 users,  load average: 1.06, 1.12, 1.10
Tasks: 152 total,   3 running, 149 sleeping,   0 stopped,   0 zombie
%Cpu(s): 37.8 us,  1.5 sy,  0.0 ni, 60.1 id,  0.0 wa,  0.0 hi,  0.6 si,  0.0 st 
MiB Mem :    988.5 total,    147.0 free,    505.1 used,    447.7 buff/cache     
MiB Swap:    988.0 total,    966.3 free,     21.7 used.    483.4 avail Mem 

    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND
  10180 glitchb+  20   0 2541552 332352 102640 R 151.9  32.8   1:21.91 python
   9629 root       0 -20       0      0      0 I   2.2   0.0   0:07.07 kworker/u17:6-uvcvideo
   1311 root       0 -20       0      0      0 R   1.6   0.0   0:12.28 kworker/u17:5-uvcvideo
   9349 root       0 -20       0      0      0 I   1.0   0.0   0:13.10 kworker/u17:0-uvcvideo
  10040 root       0 -20       0      0      0 I   0.8   0.0   0:01.36 kworker/u17:2-uvcvideo
     16 root      20   0       0      0      0 I   0.2   0.0   0:02.47 rcu_preempt
     47 root      20   0       0      0      0 I   0.2   0.0   0:02.22 kworker/u16:1-v3d_render
  10258 glitchb+  20   0   10480   5616   3296 R   0.2   0.6   0:00.02 top
      1 root      20   0   26000  13776   9632 S   0.0   1.4   0:03.72 systemd
      2 root      20   0       0      0      0 S   0.0   0.0   0:00.00 kthreadd
      3 root      20   0       0      0      0 S   0.0   0.0   0:00.00 pool_workqueue_release
      4 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-rcu_gp
      5 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-sync_wq
      6 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-kvfree_rcu_reclaim
      7 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-slub_flushwq
vcgencmd samples (three each):
sample 1 get_throttled: throttled=0x0
sample 1 measure_clock arm: frequency(0)=2400023808
sample 1 measure_temp: temp=60.9'C
sample 2 get_throttled: throttled=0x0
sample 2 measure_clock arm: frequency(0)=2400017408
sample 2 measure_temp: temp=62.0'C
sample 3 get_throttled: throttled=0x0
sample 3 measure_clock arm: frequency(0)=2400033792
sample 3 measure_temp: temp=62.6'C
kernel under-voltage/throttling check: no matching lines found
run 1 idle: {'fps': 14.954975663712624, 'frame_id_advanced': True, 'rss': 337.73, 'temp': 57.6, 'elapsed': 60.00155591964722}
=== RUN 1/2 IDLE diagnostics [tick30] ===
top -H, second snapshot (first 25 lines):
top - 13:52:24 up 32 min,  2 users,  load average: 1.38, 1.23, 1.14
Threads: 183 total,   2 running, 181 sleeping,   0 stopped,   0 zombie
%Cpu(s): 13.1 us,  1.3 sy,  0.0 ni, 84.8 id,  0.0 wa,  0.0 hi,  0.6 si,  0.0 st 
MiB Mem :    988.5 total,    143.5 free,    516.0 used,    440.3 buff/cache     
MiB Swap:    988.0 total,    966.3 free,     21.7 used.    472.5 avail Mem 

    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND
  10180 glitchb+  20   0 2541552 345840 102352 R  42.5  34.2   1:26.57 python
  10191 glitchb+  20   0 2541552 345840 102352 S   5.6  34.2   1:23.41 python
  10192 glitchb+  20   0 2541552 345840 102352 S   1.8  34.2   0:04.23 python
    603 root       0 -20       0      0      0 I   1.2   0.0   0:17.85 kworker/u17:3-uvcvideo
   9349 root       0 -20       0      0      0 I   1.2   0.0   0:13.82 kworker/u17:0-uvcvideo
   9629 root       0 -20       0      0      0 I   1.0   0.0   0:07.70 kworker/u17:6-brcmf_wq/mmc1:0001:1
  10199 glitchb+  20   0 2541552 345840 102352 S   1.0  34.2   0:02.06 python
   1311 root       0 -20       0      0      0 I   0.6   0.0   0:13.41 kworker/u17:5-uvcvideo
  10040 root       0 -20       0      0      0 I   0.6   0.0   0:02.14 kworker/u17:2-uvcvideo
   1256 glitchb+  20   0   22272   6704   4848 S   0.4   0.7   0:00.94 sshd-session
  10187 glitchb+  20   0 2541552 345840 102352 S   0.4  34.2   0:00.09 python
  10211 glitchb+  20   0 2541552 345840 102352 S   0.4  34.2   0:01.20 SDLAudioP2
      1 root      20   0   26000  13776   9632 S   0.2   1.4   0:03.75 systemd
     15 root      20   0       0      0      0 S   0.2   0.0   0:00.42 ksoftirqd/0
     16 root      20   0       0      0      0 I   0.2   0.0   0:02.58 rcu_preempt
     33 root      20   0       0      0      0 S   0.2   0.0   0:00.07 ksoftirqd/3
   9538 root      20   0       0      0      0 I   0.2   0.0   0:00.95 kworker/u16:3-v3d_bin
  10044 root      20   0       0      0      0 I   0.2   0.0   0:00.24 kworker/0:1-events
whole-system top, second snapshot (header and first 15 processes):
top - 13:52:29 up 33 min,  2 users,  load average: 1.27, 1.21, 1.13
Tasks: 151 total,   2 running, 149 sleeping,   0 stopped,   0 zombie
%Cpu(s): 12.9 us,  1.0 sy,  0.1 ni, 85.7 id,  0.0 wa,  0.0 hi,  0.4 si,  0.0 st 
MiB Mem :    988.5 total,    143.4 free,    516.1 used,    440.3 buff/cache     
MiB Swap:    988.0 total,    966.3 free,     21.7 used.    472.4 avail Mem 

    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND
  10180 glitchb+  20   0 2541552 345840 102352 R  51.9  34.2   3:01.94 python
   9629 root       0 -20       0      0      0 I   1.4   0.0   0:07.77 kworker/u17:6-uvcvideo
   1311 root       0 -20       0      0      0 I   1.2   0.0   0:13.47 kworker/u17:5-uvcvideo
   9349 root       0 -20       0      0      0 I   1.2   0.0   0:13.89 kworker/u17:0-uvcvideo
    643 avahi     20   0    6064   3392   2912 S   0.2   0.3   0:00.49 avahi-daemon
  10044 root      20   0       0      0      0 I   0.2   0.0   0:00.25 kworker/0:1-events
      1 root      20   0   26000  13776   9632 S   0.0   1.4   0:03.75 systemd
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
sample 1 measure_clock arm: frequency(0)=2400027136
sample 1 measure_temp: temp=60.4'C
sample 2 get_throttled: throttled=0x0
sample 2 measure_clock arm: frequency(0)=2400023808
sample 2 measure_temp: temp=58.7'C
sample 3 get_throttled: throttled=0x0
sample 3 measure_clock arm: frequency(0)=2400027136
sample 3 measure_temp: temp=59.3'C
kernel under-voltage/throttling check: no matching lines found
run 2 max: {'fps': 8.00240881630839, 'frame_id_advanced': True, 'rss': 328.28, 'temp': 63.1, 'elapsed': 60.00585198402405}
=== RUN 2/2 MAX diagnostics [tick30] ===
top -H, second snapshot (first 25 lines):
top - 13:55:49 up 36 min,  2 users,  load average: 1.55, 1.23, 1.14
Threads: 183 total,   4 running, 179 sleeping,   0 stopped,   0 zombie
%Cpu(s): 38.0 us,  2.0 sy,  0.1 ni, 59.4 id,  0.1 wa,  0.0 hi,  0.5 si,  0.0 st 
MiB Mem :    988.5 total,    151.7 free,    497.8 used,    450.5 buff/cache     
MiB Swap:    988.0 total,    966.3 free,     21.7 used.    490.8 avail Mem 

    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND
  10379 glitchb+  20   0 2541696 324992 102368 R  87.0  32.1   1:33.67 python
  10368 glitchb+  20   0 2541696 324992 102368 R  57.7  32.1   1:13.69 python
  10381 glitchb+  20   0 2541696 324992 102368 S   3.4  32.1   0:03.72 python
   1311 root       0 -20       0      0      0 I   2.2   0.0   0:15.66 kworker/u17:5-uvcvideo
   9349 root       0 -20       0      0      0 R   1.8   0.0   0:15.66 kworker/u17:0-uvcvideo
  10393 glitchb+  20   0 2541696 324992 102368 S   1.4  32.1   0:02.13 python
  10423 root       0 -20       0      0      0 D   1.4   0.0   0:01.14 kworker/u17:1+brcmf_wq/mmc1:0001:1
   9629 root       0 -20       0      0      0 I   0.8   0.0   0:10.54 kworker/u17:6-uvcvideo
  10399 glitchb+  20   0 2541696 324992 102368 S   0.8  32.1   0:01.06 SDLAudioP2
   1256 glitchb+  20   0   22272   6704   4848 S   0.4   0.7   0:00.97 sshd-session
  10398 glitchb+  39  19 2541696 324992 102368 S   0.4  32.1   0:00.57 SDLHotplugALSA
     16 root      20   0       0      0      0 I   0.2   0.0   0:02.80 rcu_preempt
     47 root      20   0       0      0      0 I   0.2   0.0   0:02.39 kworker/u16:1-v3d_render
   9350 root      20   0       0      0      0 I   0.2   0.0   0:01.46 kworker/u16:0-v3d_render
  10383 glitchb+  20   0 2541696 324992 102368 S   0.2  32.1   0:00.06 python
  10410 root      20   0       0      0      0 I   0.2   0.0   0:00.14 kworker/0:0-events
      1 root      20   0   26000  13776   9632 S   0.0   1.4   0:03.82 systemd
      2 root      20   0       0      0      0 S   0.0   0.0   0:00.00 kthreadd
whole-system top, second snapshot (header and first 15 processes):
top - 13:55:54 up 36 min,  2 users,  load average: 1.75, 1.27, 1.15
Tasks: 151 total,   2 running, 149 sleeping,   0 stopped,   0 zombie
%Cpu(s): 38.2 us,  1.6 sy,  0.1 ni, 59.6 id,  0.0 wa,  0.0 hi,  0.5 si,  0.0 st 
MiB Mem :    988.5 total,    151.0 free,    498.4 used,    450.5 buff/cache     
MiB Swap:    988.0 total,    966.3 free,     21.7 used.    490.2 avail Mem 

    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND
  10368 glitchb+  20   0 2541696 326064 102368 R 152.7  32.2   3:03.97 python
  10423 root       0 -20       0      0      0 I   2.4   0.0   0:01.27 kworker/u17:1-uvcvideo
   1311 root       0 -20       0      0      0 I   1.6   0.0   0:15.75 kworker/u17:5-uvcvideo
   9629 root       0 -20       0      0      0 I   1.0   0.0   0:10.59 kworker/u17:6-uvcvideo
  10040 root       0 -20       0      0      0 I   0.4   0.0   0:03.21 kworker/u17:2-uvcvideo
     16 root      20   0       0      0      0 I   0.2   0.0   0:02.81 rcu_preempt
    643 avahi     20   0    6064   3392   2912 S   0.2   0.3   0:00.53 avahi-daemon
   9999 root      20   0       0      0      0 I   0.2   0.0   0:00.02 kworker/1:0-events_power_efficient
  10410 root      20   0       0      0      0 I   0.2   0.0   0:00.15 kworker/0:0-events_freezable
      1 root      20   0   26000  13776   9632 S   0.0   1.4   0:03.82 systemd
      2 root      20   0       0      0      0 S   0.0   0.0   0:00.00 kthreadd
      3 root      20   0       0      0      0 S   0.0   0.0   0:00.00 pool_workqueue_release
      4 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-rcu_gp
      5 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-sync_wq
      6 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-kvfree_rcu_reclaim
vcgencmd samples (three each):
sample 1 get_throttled: throttled=0x0
sample 1 measure_clock arm: frequency(0)=2400037120
sample 1 measure_temp: temp=63.1'C
sample 2 get_throttled: throttled=0x0
sample 2 measure_clock arm: frequency(0)=2400033792
sample 2 measure_temp: temp=63.1'C
sample 3 get_throttled: throttled=0x0
sample 3 measure_clock arm: frequency(0)=2400033792
sample 3 measure_temp: temp=63.1'C
kernel under-voltage/throttling check: no matching lines found
run 2 idle: {'fps': 14.955014616644432, 'frame_id_advanced': True, 'rss': 333.48, 'temp': 57.1, 'elapsed': 60.00357985496521}
=== RUN 2/2 IDLE diagnostics [tick30] ===
top -H, second snapshot (first 25 lines):
top - 13:57:23 up 37 min,  2 users,  load average: 1.30, 1.28, 1.17
Threads: 183 total,   1 running, 182 sleeping,   0 stopped,   0 zombie
%Cpu(s): 12.7 us,  1.4 sy,  0.1 ni, 85.2 id,  0.0 wa,  0.0 hi,  0.6 si,  0.0 st 
MiB Mem :    988.5 total,    137.2 free,    512.0 used,    450.7 buff/cache     
MiB Swap:    988.0 total,    966.3 free,     21.7 used.    476.5 avail Mem 

    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND
  10368 glitchb+  20   0 2541696 341456 102368 S  42.1  33.7   2:05.28 python
  10379 glitchb+  20   0 2541696 341456 102368 S   5.6  33.7   2:40.05 python
  10381 glitchb+  20   0 2541696 341456 102368 S   1.8  33.7   0:06.44 python
   1311 root       0 -20       0      0      0 I   1.6   0.0   0:16.57 kworker/u17:5-uvcvideo
  10423 root       0 -20       0      0      0 I   1.4   0.0   0:02.22 kworker/u17:1-uvcvideo
  10040 root       0 -20       0      0      0 I   1.2   0.0   0:04.28 kworker/u17:2-uvcvideo
  10393 glitchb+  20   0 2541696 341456 102368 S   1.0  33.7   0:03.48 python
  10399 glitchb+  20   0 2541696 341456 102368 S   0.6  33.7   0:01.82 SDLAudioP2
  10398 glitchb+  39  19 2541696 341456 102368 S   0.4  33.7   0:00.99 SDLHotplugALSA
     16 root      20   0       0      0      0 I   0.2   0.0   0:02.94 rcu_preempt
     47 root      20   0       0      0      0 I   0.2   0.0   0:02.50 kworker/u16:1-v3d_render
    101 root      20   0       0      0      0 I   0.2   0.0   0:01.31 kworker/0:3-events
    529 root      20   0       0      0      0 S   0.2   0.0   0:00.78 brcmf_wdog/mmc1:0001:1
    713 root      20   0   18928   8544   7680 S   0.2   0.8   0:00.06 wpa_supplicant
   9538 root      20   0       0      0      0 I   0.2   0.0   0:01.18 kworker/u16:3-v3d_render
   9643 root      20   0       0      0      0 I   0.2   0.0   0:00.10 kworker/2:1-mm_percpu_wq
  10392 glitchb+  20   0 2541696 341456 102368 S   0.2  33.7   0:00.07 python
      1 root      20   0   26000  13776   9632 S   0.0   1.4   0:03.86 systemd
whole-system top, second snapshot (header and first 15 processes):
top - 13:57:28 up 38 min,  2 users,  load average: 1.19, 1.26, 1.16
Tasks: 151 total,   1 running, 150 sleeping,   0 stopped,   0 zombie
%Cpu(s): 13.9 us,  1.4 sy,  0.1 ni, 84.1 id,  0.0 wa,  0.0 hi,  0.4 si,  0.0 st 
MiB Mem :    988.5 total,    137.4 free,    511.8 used,    450.7 buff/cache     
MiB Swap:    988.0 total,    966.3 free,     21.7 used.    476.7 avail Mem 

    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND
  10368 glitchb+  20   0 2541696 341456 102368 S  56.3  33.7   5:02.68 python
  10423 root       0 -20       0      0      0 I   1.8   0.0   0:02.31 kworker/u17:1-uvcvideo
  10040 root       0 -20       0      0      0 I   1.4   0.0   0:04.35 kworker/u17:2-uvcvideo
   9349 root       0 -20       0      0      0 I   1.0   0.0   0:16.97 kworker/u17:0-uvcvideo
   1311 root       0 -20       0      0      0 I   0.4   0.0   0:16.59 kworker/u17:5-uvcvideo
    101 root      20   0       0      0      0 I   0.2   0.0   0:01.32 kworker/0:3-events
  10533 glitchb+  20   0   10480   5664   3312 R   0.2   0.6   0:00.01 top
      1 root      20   0   26000  13776   9632 S   0.0   1.4   0:03.86 systemd
      2 root      20   0       0      0      0 S   0.0   0.0   0:00.00 kthreadd
      3 root      20   0       0      0      0 S   0.0   0.0   0:00.00 pool_workqueue_release
      4 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-rcu_gp
      5 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-sync_wq
      6 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-kvfree_rcu_reclaim
      7 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-slub_flushwq
      8 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-netns
vcgencmd samples (three each):
sample 1 get_throttled: throttled=0x0
sample 1 measure_clock arm: frequency(0)=1900019584
sample 1 measure_temp: temp=58.7'C
sample 2 get_throttled: throttled=0x0
sample 2 measure_clock arm: frequency(0)=1900016256
sample 2 measure_temp: temp=59.3'C
sample 3 get_throttled: throttled=0x0
sample 3 measure_clock arm: frequency(0)=1900016256
sample 3 measure_temp: temp=59.3'C
kernel under-voltage/throttling check: no matching lines found
memory_rss_mb after captures: {3: 333.48, 6: 333.48, 10: 333.48}
max fps: PASS; median=7.95, reference=5.50
max rss: PASS; median=328.67, reference=331.14
max temp: PASS; median=62.85, reference=62.00
idle fps: PASS; median=14.95, reference=14.90
idle rss: PASS; median=335.61, reference=331.55
idle temp: PASS; median=57.35, reference=59.80
median readings: {'max': {'fps': 7.947847025387521, 'rss': 328.66999999999996, 'temp': 62.85}, 'idle': {'fps': 14.954995140178529, 'rss': 335.605, 'temp': 57.35}}
```

### Pi results

- **Timestamp:** 2026-12-09 14:07:33
- **Mode:** pi
- **`tuning.py` hash:** `275a7e187eeade13`

| Check | Result |
|---|---|
| T6 live | PASS |

**Thresholds used:**
- D27 (Plan 12.5), median of 2 runs: FPS >= 90% of reference, RSS <= +10 MB, temperature <= +3 C for max and idle

### `tools/baseline.py pi-check --live --runs 2 --diag --label tick15`
```
Service control: the tool does not start or stop the service.
run 1 max: {'fps': 9.22570936729797, 'frame_id_advanced': True, 'rss': 324.73, 'temp': 61.5, 'elapsed': 60.005882263183594}
=== RUN 1/2 MAX diagnostics [tick15] ===
top -H, second snapshot (first 25 lines):
top - 14:01:27 up 42 min,  2 users,  load average: 0.59, 0.77, 0.98
Threads: 183 total,   2 running, 181 sleeping,   0 stopped,   0 zombie
%Cpu(s): 32.0 us,  1.6 sy,  0.1 ni, 65.6 id,  0.0 wa,  0.0 hi,  0.6 si,  0.0 st 
MiB Mem :    988.5 total,    158.3 free,    504.1 used,    437.5 buff/cache     
MiB Swap:    988.0 total,    966.3 free,     21.7 used.    484.4 avail Mem 

    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND
  10641 glitchb+  20   0 2541328 326496 101504 R  93.8  32.3   0:15.92 python
  10629 glitchb+  20   0 2541328 326496 101504 S  28.9  32.3   0:10.07 python
  10642 glitchb+  20   0 2541328 326496 101504 S   2.8  32.3   0:00.72 python
   1311 root       0 -20       0      0      0 I   2.0   0.0   0:18.01 kworker/u17:5-uvcvideo
   9629 root       0 -20       0      0      0 I   1.2   0.0   0:12.28 kworker/u17:6-uvcvideo
  10423 root       0 -20       0      0      0 I   1.2   0.0   0:03.19 kworker/u17:1-brcmf_wq/mmc1:0001:1
  10645 glitchb+  20   0 2541328 326496 101504 S   1.2  32.3   0:00.36 python
   9349 root       0 -20       0      0      0 I   1.0   0.0   0:18.06 kworker/u17:0-uvcvideo
  10660 glitchb+  20   0 2541328 326496 101504 S   0.6  32.3   0:00.20 SDLAudioP2
   1256 glitchb+  20   0   22272   6704   4848 S   0.2   0.7   0:01.10 sshd-session
   9538 root      20   0       0      0      0 I   0.2   0.0   0:01.27 kworker/u16:3-events_unbound
  10410 root      20   0       0      0      0 I   0.2   0.0   0:00.28 kworker/0:0-events
  10644 glitchb+  20   0 2541328 326496 101504 S   0.2  32.3   0:00.01 python
  10659 glitchb+  39  19 2541328 326496 101504 S   0.2  32.3   0:00.08 SDLHotplugALSA
      1 root      20   0   26000  13776   9632 S   0.0   1.4   0:03.93 systemd
      2 root      20   0       0      0      0 S   0.0   0.0   0:00.00 kthreadd
      3 root      20   0       0      0      0 S   0.0   0.0   0:00.00 pool_workqueue_release
      4 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-rcu_gp
whole-system top, second snapshot (header and first 15 processes):
top - 14:01:32 up 42 min,  2 users,  load average: 0.70, 0.79, 0.98
Tasks: 151 total,   1 running, 150 sleeping,   0 stopped,   0 zombie
%Cpu(s): 33.0 us,  1.4 sy,  0.1 ni, 65.2 id,  0.0 wa,  0.0 hi,  0.3 si,  0.0 st 
MiB Mem :    988.5 total,    160.8 free,    501.6 used,    437.5 buff/cache     
MiB Swap:    988.0 total,    966.3 free,     21.7 used.    486.9 avail Mem 

    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND
  10629 glitchb+  20   0 2541328 326496 101504 S 130.3  32.3   0:34.64 python
   1311 root       0 -20       0      0      0 I   2.0   0.0   0:18.12 kworker/u17:5-uvcvideo
   9629 root       0 -20       0      0      0 I   1.6   0.0   0:12.36 kworker/u17:6-uvcvideo
   9349 root       0 -20       0      0      0 I   1.0   0.0   0:18.11 kworker/u17:0-uvcvideo
     95 root     -51   0       0      0      0 S   0.2   0.0   0:00.50 irq/161-mmc1
  10410 root      20   0       0      0      0 I   0.2   0.0   0:00.29 kworker/0:0-mm_percpu_wq
  10547 root      20   0       0      0      0 I   0.2   0.0   0:00.02 kworker/3:2-mm_percpu_wq
  10615 root      20   0       0      0      0 I   0.2   0.0   0:00.08 kworker/0:1-events
      1 root      20   0   26000  13776   9632 S   0.0   1.4   0:03.93 systemd
      2 root      20   0       0      0      0 S   0.0   0.0   0:00.00 kthreadd
      3 root      20   0       0      0      0 S   0.0   0.0   0:00.00 pool_workqueue_release
      4 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-rcu_gp
      5 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-sync_wq
      6 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-kvfree_rcu_reclaim
      7 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-slub_flushwq
vcgencmd samples (three each):
sample 1 get_throttled: throttled=0x0
sample 1 measure_clock arm: frequency(0)=2400033792
sample 1 measure_temp: temp=60.9'C
sample 2 get_throttled: throttled=0x0
sample 2 measure_clock arm: frequency(0)=2400027136
sample 2 measure_temp: temp=62.6'C
sample 3 get_throttled: throttled=0x0
sample 3 measure_clock arm: frequency(0)=2400023808
sample 3 measure_temp: temp=62.6'C
kernel under-voltage/throttling check: no matching lines found
run 1 idle: {'fps': 14.971332762693997, 'frame_id_advanced': True, 'rss': 328.53, 'temp': 57.1, 'elapsed': 60.002443075180054}
=== RUN 1/2 IDLE diagnostics [tick15] ===
top -H, second snapshot (first 25 lines):
top - 14:03:00 up 43 min,  2 users,  load average: 1.06, 0.91, 1.01
Threads: 185 total,   1 running, 184 sleeping,   0 stopped,   0 zombie
%Cpu(s):  9.3 us,  1.3 sy,  0.0 ni, 88.8 id,  0.0 wa,  0.0 hi,  0.5 si,  0.0 st 
MiB Mem :    988.5 total,    152.7 free,    509.5 used,    437.7 buff/cache     
MiB Swap:    988.0 total,    966.3 free,     21.7 used.    479.0 avail Mem 

    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND
  10629 glitchb+  20   0 2541328 336384 101504 S  25.1  33.2   0:36.84 python
  10641 glitchb+  20   0 2541328 336384 101504 S   7.2  33.2   1:26.34 python
  10040 root       0 -20       0      0      0 I   2.0   0.0   0:06.67 kworker/u17:2-uvcvideo
  10642 glitchb+  20   0 2541328 336384 101504 S   2.0  33.2   0:03.20 python
  10699 root       0 -20       0      0      0 I   1.6   0.0   0:01.06 kworker/u17:3-uvcvideo
  10645 glitchb+  20   0 2541328 336384 101504 S   0.8  33.2   0:01.43 python
   1311 root       0 -20       0      0      0 I   0.6   0.0   0:18.47 kworker/u17:5-uvcvideo
  10660 glitchb+  20   0 2541328 336384 101504 S   0.6  33.2   0:00.86 SDLAudioP2
  10659 glitchb+  39  19 2541328 336384 101504 S   0.4  33.2   0:00.45 SDLHotplugALSA
    529 root      20   0       0      0      0 S   0.2   0.0   0:00.90 brcmf_wdog/mmc1:0001:1
    643 avahi     20   0    6064   3392   2912 S   0.2   0.3   0:00.61 avahi-daemon
   1256 glitchb+  20   0   22272   6704   4848 S   0.2   0.7   0:01.11 sshd-session
   9350 root      20   0       0      0      0 I   0.2   0.0   0:01.61 kworker/u16:0-v3d_render
  10367 root      20   0       0      0      0 I   0.2   0.0   0:00.06 kworker/1:1-pm
  10410 root      20   0       0      0      0 I   0.2   0.0   0:00.36 kworker/0:0-events
  10547 root      20   0       0      0      0 I   0.2   0.0   0:00.06 kworker/3:2-pm
  10737 glitchb+  20   0   10496   5680   3312 R   0.2   0.6   0:00.01 top
      1 root      20   0   26000  13776   9632 S   0.0   1.4   0:03.96 systemd
whole-system top, second snapshot (header and first 15 processes):
top - 14:03:05 up 43 min,  2 users,  load average: 0.97, 0.89, 1.00
Tasks: 154 total,   3 running, 151 sleeping,   0 stopped,   0 zombie
%Cpu(s):  8.8 us,  1.2 sy,  0.0 ni, 89.3 id,  0.0 wa,  0.0 hi,  0.6 si,  0.0 st 
MiB Mem :    988.5 total,    151.0 free,    511.2 used,    437.8 buff/cache     
MiB Swap:    988.0 total,    966.3 free,     21.7 used.    477.3 avail Mem 

    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND
  10629 glitchb+  20   0 2541328 336384 101504 R  35.5  33.2   2:11.93 python
   1311 root       0 -20       0      0      0 I   1.6   0.0   0:18.55 kworker/u17:5-brcmf_wq/mmc1:0001:1
  10040 root       0 -20       0      0      0 I   1.4   0.0   0:06.75 kworker/u17:2-uvcvideo
  10699 root       0 -20       0      0      0 I   1.2   0.0   0:01.12 kworker/u17:3-uvcvideo
     47 root      20   0       0      0      0 I   0.2   0.0   0:02.59 kworker/u16:1-v3d_render
     95 root     -51   0       0      0      0 S   0.2   0.0   0:00.52 irq/161-mmc1
  10410 root      20   0       0      0      0 R   0.2   0.0   0:00.37 kworker/0:0-events
  10741 glitchb+  20   0   10480   5616   3296 R   0.2   0.6   0:00.01 top
      1 root      20   0   26000  13776   9632 S   0.0   1.4   0:03.96 systemd
      2 root      20   0       0      0      0 S   0.0   0.0   0:00.00 kthreadd
      3 root      20   0       0      0      0 S   0.0   0.0   0:00.00 pool_workqueue_release
      4 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-rcu_gp
      5 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-sync_wq
      6 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-kvfree_rcu_reclaim
      7 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-slub_flushwq
vcgencmd samples (three each):
sample 1 get_throttled: throttled=0x0
sample 1 measure_clock arm: frequency(0)=1700021120
sample 1 measure_temp: temp=58.7'C
sample 2 get_throttled: throttled=0x0
sample 2 measure_clock arm: frequency(0)=1800022016
sample 2 measure_temp: temp=58.2'C
sample 3 get_throttled: throttled=0x0
sample 3 measure_clock arm: frequency(0)=1800015360
sample 3 measure_temp: temp=57.6'C
kernel under-voltage/throttling check: no matching lines found
run 2 max: {'fps': 9.27598687432638, 'frame_id_advanced': True, 'rss': 327.05, 'temp': 63.7, 'elapsed': 60.00162172317505}
=== RUN 2/2 MAX diagnostics [tick15] ===
top -H, second snapshot (first 25 lines):
top - 14:05:12 up 45 min,  2 users,  load average: 1.06, 0.91, 0.99
Threads: 185 total,   3 running, 182 sleeping,   0 stopped,   0 zombie
%Cpu(s): 31.9 us,  1.5 sy,  0.1 ni, 66.1 id,  0.0 wa,  0.0 hi,  0.4 si,  0.0 st 
MiB Mem :    988.5 total,    153.9 free,    499.8 used,    446.3 buff/cache     
MiB Swap:    988.0 total,    966.3 free,     21.7 used.    488.7 avail Mem 

    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND
  10814 glitchb+  20   0 2541392 327424 101488 R  93.2  32.3   0:34.42 python
  10803 glitchb+  20   0 2541392 327424 101488 S  28.3  32.3   0:17.28 python
  10815 glitchb+  20   0 2541392 327424 101488 S   3.0  32.3   0:01.35 python
  10699 root       0 -20       0      0      0 I   2.8   0.0   0:02.35 kworker/u17:3-uvcvideo
  10829 glitchb+  20   0 2541392 327424 101488 S   1.0  32.3   0:00.57 python
   1311 root       0 -20       0      0      0 I   0.8   0.0   0:20.04 kworker/u17:5-uvcvideo
   9349 root       0 -20       0      0      0 I   0.8   0.0   0:20.61 kworker/u17:0-uvcvideo
  10423 root       0 -20       0      0      0 I   0.8   0.0   0:03.57 kworker/u17:1-uvcvideo
  10834 glitchb+  20   0 2541392 327424 101488 S   0.8  32.3   0:00.38 SDLAudioP2
    643 avahi     20   0    6064   3392   2912 S   0.4   0.3   0:00.64 avahi-daemon
  10833 glitchb+  39  19 2541392 327424 101488 S   0.4  32.3   0:00.21 SDLHotplugALSA
    529 root      20   0       0      0      0 R   0.2   0.0   0:00.95 brcmf_wdog/mmc1:0001:1
   9538 root      20   0       0      0      0 I   0.2   0.0   0:01.33 kworker/u16:3-v3d_render
  10718 root      20   0       0      0      0 I   0.2   0.0   0:00.18 kworker/0:2-events
  10807 glitchb+  20   0 2541392 327424 101488 S   0.2  32.3   0:00.15 python
  10864 glitchb+  20   0   10496   5664   3312 R   0.2   0.6   0:00.01 top
      1 root      20   0   26000  13776   9632 S   0.0   1.4   0:04.01 systemd
      2 root      20   0       0      0      0 S   0.0   0.0   0:00.00 kthreadd
whole-system top, second snapshot (header and first 15 processes):
top - 14:05:17 up 45 min,  2 users,  load average: 1.14, 0.93, 1.00
Tasks: 153 total,   1 running, 152 sleeping,   0 stopped,   0 zombie
%Cpu(s): 32.5 us,  1.4 sy,  0.1 ni, 65.6 id,  0.1 wa,  0.0 hi,  0.4 si,  0.0 st 
MiB Mem :    988.5 total,    154.4 free,    499.3 used,    446.3 buff/cache     
MiB Swap:    988.0 total,    966.3 free,     21.7 used.    489.2 avail Mem 

    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND
  10803 glitchb+  20   0 2541392 328704 101488 S 129.5  32.5   1:01.68 python
   1311 root       0 -20       0      0      0 I   2.2   0.0   0:20.15 kworker/u17:5-uvcvideo
  10699 root       0 -20       0      0      0 I   1.8   0.0   0:02.44 kworker/u17:3-uvcvideo
   9349 root       0 -20       0      0      0 I   0.4   0.0   0:20.64 kworker/u17:0-uvcvideo
  10718 root      20   0       0      0      0 I   0.2   0.0   0:00.19 kworker/0:2-events
      1 root      20   0   26000  13776   9632 S   0.0   1.4   0:04.01 systemd
      2 root      20   0       0      0      0 S   0.0   0.0   0:00.00 kthreadd
      3 root      20   0       0      0      0 S   0.0   0.0   0:00.00 pool_workqueue_release
      4 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-rcu_gp
      5 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-sync_wq
      6 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-kvfree_rcu_reclaim
      7 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-slub_flushwq
      8 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-netns
      9 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-quota_events_unbound
     11 root       0 -20       0      0      0 I   0.0   0.0   0:00.25 kworker/0:0H-mmc_complete
vcgencmd samples (three each):
sample 1 get_throttled: throttled=0x0
sample 1 measure_clock arm: frequency(0)=2400037120
sample 1 measure_temp: temp=62.6'C
sample 2 get_throttled: throttled=0x0
sample 2 measure_clock arm: frequency(0)=2400023808
sample 2 measure_temp: temp=63.1'C
sample 3 get_throttled: throttled=0x0
sample 3 measure_clock arm: frequency(0)=2400037120
sample 3 measure_temp: temp=62.6'C
kernel under-voltage/throttling check: no matching lines found
run 2 idle: {'fps': 14.987987944324018, 'frame_id_advanced': True, 'rss': 334.53, 'temp': 56.0, 'elapsed': 60.001657247543335}
=== RUN 2/2 IDLE diagnostics [tick15] ===
top -H, second snapshot (first 25 lines):
top - 14:06:35 up 47 min,  2 users,  load average: 1.00, 0.95, 1.00
Threads: 184 total,   3 running, 181 sleeping,   0 stopped,   0 zombie
%Cpu(s):  8.8 us,  1.7 sy,  0.0 ni, 88.9 id,  0.0 wa,  0.0 hi,  0.5 si,  0.0 st 
MiB Mem :    988.5 total,    148.4 free,    512.1 used,    439.5 buff/cache     
MiB Swap:    988.0 total,    966.3 free,     21.7 used.    476.4 avail Mem 

    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND
  10803 glitchb+  20   0 2541392 342560 101376 S  25.9  33.8   0:41.32 python
  10814 glitchb+  20   0 2541392 342560 101376 R   7.4  33.8   1:37.19 python
  10699 root       0 -20       0      0      0 I   2.2   0.0   0:03.25 kworker/u17:3-brcmf_wq/mmc1:0001:1
  10815 glitchb+  20   0 2541392 342560 101376 S   2.2  33.8   0:03.51 python
  10423 root       0 -20       0      0      0 R   1.8   0.0   0:04.43 kworker/u17:1+uvcvideo
  10829 glitchb+  20   0 2541392 342560 101376 S   0.6  33.8   0:01.54 python
  10834 glitchb+  20   0 2541392 342560 101376 S   0.6  33.8   0:00.96 SDLAudioP2
  10833 glitchb+  39  19 2541392 342560 101376 S   0.4  33.8   0:00.53 SDLHotplugALSA
     33 root      20   0       0      0      0 S   0.2   0.0   0:00.10 ksoftirqd/3
  10615 root      20   0       0      0      0 I   0.2   0.0   0:00.22 kworker/0:1-events
  10807 glitchb+  20   0 2541392 342560 101376 S   0.2  33.8   0:00.22 python
  10817 glitchb+  20   0 2541392 342560 101376 S   0.2  33.8   0:00.11 python
  10819 glitchb+  20   0 2541392 342560 101376 S   0.2  33.8   0:00.03 python
  10828 glitchb+  20   0 2541392 342560 101376 S   0.2  33.8   0:00.03 python
      1 root      20   0   26000  13776   9632 S   0.0   1.4   0:04.04 systemd
      2 root      20   0       0      0      0 S   0.0   0.0   0:00.00 kthreadd
      3 root      20   0       0      0      0 S   0.0   0.0   0:00.00 pool_workqueue_release
      4 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-rcu_gp
whole-system top, second snapshot (header and first 15 processes):
top - 14:06:40 up 47 min,  2 users,  load average: 0.92, 0.94, 0.99
Tasks: 153 total,   2 running, 151 sleeping,   0 stopped,   0 zombie
%Cpu(s):  9.0 us,  1.1 sy,  0.1 ni, 89.3 id,  0.0 wa,  0.0 hi,  0.5 si,  0.0 st 
MiB Mem :    988.5 total,    146.0 free,    514.4 used,    439.6 buff/cache     
MiB Swap:    988.0 total,    966.3 free,     21.7 used.    474.1 avail Mem 

    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND
  10803 glitchb+  20   0 2541392 342560 101376 R  36.5  33.8   2:28.08 python
  10423 root       0 -20       0      0      0 I   2.2   0.0   0:04.55 kworker/u17:1-uvcvideo
   9349 root       0 -20       0      0      0 I   1.0   0.0   0:21.55 kworker/u17:0-uvcvideo
  10699 root       0 -20       0      0      0 I   1.0   0.0   0:03.31 kworker/u17:3-uvcvideo
     33 root      20   0       0      0      0 S   0.2   0.0   0:00.10 ksoftirqd/3
     52 root      20   0       0      0      0 S   0.2   0.0   0:00.50 kcompactd3
  10615 root      20   0       0      0      0 I   0.2   0.0   0:00.23 kworker/0:1-events
      1 root      20   0   26000  13776   9632 S   0.0   1.4   0:04.04 systemd
      2 root      20   0       0      0      0 S   0.0   0.0   0:00.00 kthreadd
      3 root      20   0       0      0      0 S   0.0   0.0   0:00.00 pool_workqueue_release
      4 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-rcu_gp
      5 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-sync_wq
      6 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-kvfree_rcu_reclaim
      7 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-slub_flushwq
      8 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-netns
vcgencmd samples (three each):
sample 1 get_throttled: throttled=0x0
sample 1 measure_clock arm: frequency(0)=1700014464
sample 1 measure_temp: temp=57.6'C
sample 2 get_throttled: throttled=0x0
sample 2 measure_clock arm: frequency(0)=1700017792
sample 2 measure_temp: temp=58.2'C
sample 3 get_throttled: throttled=0x0
sample 3 measure_clock arm: frequency(0)=1700021120
sample 3 measure_temp: temp=58.7'C
kernel under-voltage/throttling check: no matching lines found
memory_rss_mb after captures: {3: 334.53, 6: 334.53, 10: 334.53}
max fps: PASS; median=9.25, reference=5.50
max rss: PASS; median=325.89, reference=331.14
max temp: PASS; median=62.60, reference=62.00
idle fps: PASS; median=14.98, reference=14.90
idle rss: PASS; median=331.53, reference=331.55
idle temp: PASS; median=56.55, reference=59.80
median readings: {'max': {'fps': 9.250848120812176, 'rss': 325.89, 'temp': 62.6}, 'idle': {'fps': 14.979660353509008, 'rss': 331.53, 'temp': 56.55}}
```

### Pi results

- **Timestamp:** 2026-12-09 14:19:10
- **Mode:** pi
- **`tuning.py` hash:** `275a7e187eeade13`

| Check | Result |
|---|---|
| T6 live | PASS |

**Thresholds used:**
- D27 (Plan 12.5), median of 2 runs: FPS >= 90% of reference, RSS <= +10 MB, temperature <= +3 C for max and idle

### `tools/baseline.py pi-check --live --runs 2 --diag --label tick60-sw1ms`
```
Service control: the tool does not start or stop the service.
run 1 max: {'fps': 5.651623747157219, 'frame_id_advanced': True, 'rss': 332.12, 'temp': 64.8, 'elapsed': 60.002936363220215}
=== RUN 1/2 MAX diagnostics [tick60-sw1ms] ===
top -H, second snapshot (first 25 lines):
top - 14:11:36 up 52 min,  2 users,  load average: 1.08, 0.72, 0.86
Threads: 185 total,   4 running, 181 sleeping,   0 stopped,   0 zombie
%Cpu(s): 45.4 us,  3.1 sy,  0.1 ni, 50.8 id,  0.1 wa,  0.0 hi,  0.7 si,  0.0 st 
MiB Mem :    988.5 total,    140.8 free,    511.6 used,    447.8 buff/cache     
MiB Swap:    988.0 total,    966.3 free,     21.7 used.    476.9 avail Mem 

    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND
  11010 glitchb+  20   0 2541616 339088 101392 R  98.4  33.5   1:05.43 python
  11021 glitchb+  20   0 2541616 339088 101392 R  75.1  33.5   0:26.05 python
  11023 glitchb+  20   0 2541616 339088 101392 S   3.6  33.5   0:02.06 python
   1311 root       0 -20       0      0      0 I   3.0   0.0   0:22.78 kworker/u17:5-uvcvideo
   9349 root       0 -20       0      0      0 I   2.0   0.0   0:23.36 kworker/u17:0-uvcvideo
  10699 root       0 -20       0      0      0 I   1.6   0.0   0:04.81 kworker/u17:3-uvcvideo
  11035 glitchb+  20   0 2541616 339088 101392 S   1.6  33.5   0:01.05 python
  11041 glitchb+  20   0 2541616 339088 101392 S   1.0  33.5   0:00.58 SDLAudioP2
  11064 root       0 -20       0      0      0 I   0.8   0.0   0:00.64 kworker/u17:2-uvcvideo
   1256 glitchb+  20   0   22272   6704   4848 S   0.6   0.7   0:01.29 sshd-session
  10423 root       0 -20       0      0      0 I   0.4   0.0   0:05.55 kworker/u17:1-uvcvideo
  10999 root      20   0       0      0      0 I   0.4   0.0   0:00.11 kworker/0:0-events
  11024 glitchb+  20   0 2541616 339088 101392 S   0.4  33.5   0:00.08 python
  11040 glitchb+  39  19 2541616 339088 101392 S   0.4  33.5   0:00.25 SDLHotplugALSA
      1 root      20   0   26000  13776   9632 S   0.2   1.4   0:04.13 systemd
     16 root      20   0       0      0      0 I   0.2   0.0   0:03.37 rcu_preempt
   9538 root      20   0       0      0      0 I   0.2   0.0   0:01.46 kworker/u16:3-v3d_render
  11014 glitchb+  20   0 2541616 339088 101392 S   0.2  33.5   0:00.05 python
whole-system top, second snapshot (header and first 15 processes):
top - 14:11:41 up 52 min,  2 users,  load average: 1.15, 0.74, 0.87
Tasks: 152 total,   2 running, 150 sleeping,   0 stopped,   0 zombie
%Cpu(s): 45.0 us,  2.8 sy,  0.1 ni, 51.2 id,  0.0 wa,  0.0 hi,  0.9 si,  0.0 st 
MiB Mem :    988.5 total,    140.0 free,    512.4 used,    447.8 buff/cache     
MiB Swap:    988.0 total,    966.3 free,     21.7 used.    476.2 avail Mem 

    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND
  11010 glitchb+  20   0 2541616 339872 101392 R 181.0  33.6   1:45.64 python
  11064 root       0 -20       0      0      0 I   3.8   0.0   0:00.83 kworker/u17:2-uvcvideo
   9349 root       0 -20       0      0      0 I   1.4   0.0   0:23.43 kworker/u17:0-uvcvideo
  10699 root       0 -20       0      0      0 I   1.4   0.0   0:04.89 kworker/u17:3-uvcvideo
   1311 root       0 -20       0      0      0 I   0.6   0.0   0:22.81 kworker/u17:5-uvcvideo
     11 root       0 -20       0      0      0 I   0.2   0.0   0:00.26 kworker/0:0H-kblockd
     16 root      20   0       0      0      0 I   0.2   0.0   0:03.38 rcu_preempt
   9538 root      20   0       0      0      0 I   0.2   0.0   0:01.47 kworker/u16:3-v3d_render
  10999 root      20   0       0      0      0 I   0.2   0.0   0:00.12 kworker/0:0-events_power_efficient
  11046 root      20   0       0      0      0 I   0.2   0.0   0:00.10 kworker/u16:0-v3d_render
  11082 glitchb+  20   0   10480   5648   3312 R   0.2   0.6   0:00.02 top
      1 root      20   0   26000  13776   9632 S   0.0   1.4   0:04.13 systemd
      2 root      20   0       0      0      0 S   0.0   0.0   0:00.00 kthreadd
      3 root      20   0       0      0      0 S   0.0   0.0   0:00.00 pool_workqueue_release
      4 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-rcu_gp
vcgencmd samples (three each):
sample 1 get_throttled: throttled=0x0
sample 1 measure_clock arm: frequency(0)=2400027136
sample 1 measure_temp: temp=63.7'C
sample 2 get_throttled: throttled=0x0
sample 2 measure_clock arm: frequency(0)=2400027136
sample 2 measure_temp: temp=65.3'C
sample 3 get_throttled: throttled=0x0
sample 3 measure_clock arm: frequency(0)=2400027136
sample 3 measure_temp: temp=64.2'C
kernel under-voltage/throttling check: no matching lines found
run 1 idle: {'fps': 14.921293450248626, 'frame_id_advanced': True, 'rss': 337.59, 'temp': 62.0, 'elapsed': 60.00437664985657}
=== RUN 1/2 IDLE diagnostics [tick60-sw1ms] ===
top -H, second snapshot (first 25 lines):
top - 14:13:02 up 53 min,  2 users,  load average: 1.74, 1.04, 0.96
Threads: 184 total,   3 running, 181 sleeping,   0 stopped,   0 zombie
%Cpu(s): 25.1 us,  1.9 sy,  0.1 ni, 72.5 id,  0.0 wa,  0.0 hi,  0.6 si,  0.0 st 
MiB Mem :    988.5 total,    144.9 free,    516.4 used,    438.7 buff/cache     
MiB Swap:    988.0 total,    966.3 free,     21.7 used.    472.1 avail Mem 

    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND
  11010 glitchb+  20   0 2541616 345680 101392 R  87.6  34.2   2:28.78 python
  11021 glitchb+  20   0 2541616 345680 101392 S   7.2  34.2   1:20.43 python
  11023 glitchb+  20   0 2541616 345680 101392 S   2.6  34.2   0:04.96 python
  10423 root       0 -20       0      0      0 R   2.4   0.0   0:06.74 kworker/u17:1-uvcvideo
   9349 root       0 -20       0      0      0 I   1.8   0.0   0:24.23 kworker/u17:0-uvcvideo
  11035 glitchb+  20   0 2541616 345680 101392 S   1.4  34.2   0:02.38 python
   1311 root       0 -20       0      0      0 I   1.0   0.0   0:23.82 kworker/u17:5-uvcvideo
  11041 glitchb+  20   0 2541616 345680 101392 S   0.8  34.2   0:01.41 SDLAudioP2
  10718 root      20   0       0      0      0 I   0.4   0.0   0:00.52 kworker/0:2-events
  11040 glitchb+  39  19 2541616 345680 101392 S   0.4  34.2   0:00.71 SDLHotplugALSA
   1256 glitchb+  20   0   22272   6704   4848 S   0.2   0.7   0:01.31 sshd-session
  10699 root       0 -20       0      0      0 I   0.2   0.0   0:06.42 kworker/u17:3-uvcvideo
  11014 glitchb+  20   0 2541616 345680 101392 S   0.2  34.2   0:00.16 python
  11024 glitchb+  20   0 2541616 345680 101392 S   0.2  34.2   0:00.19 python
  11026 glitchb+  20   0 2541616 345680 101392 S   0.2  34.2   0:00.05 python
  11042 glitchb+  20   0 2541616 345680 101392 S   0.2  34.2   0:00.09 python
  11046 root      20   0       0      0      0 I   0.2   0.0   0:00.28 kworker/u16:0-v3d_render
  11064 root       0 -20       0      0      0 I   0.2   0.0   0:01.79 kworker/u17:2-uvcvideo
whole-system top, second snapshot (header and first 15 processes):
top - 14:13:07 up 53 min,  2 users,  load average: 1.68, 1.04, 0.97
Tasks: 152 total,   2 running, 150 sleeping,   0 stopped,   0 zombie
%Cpu(s): 24.4 us,  1.4 sy,  0.1 ni, 73.6 id,  0.1 wa,  0.0 hi,  0.5 si,  0.0 st 
MiB Mem :    988.5 total,    143.5 free,    517.8 used,    438.7 buff/cache     
MiB Swap:    988.0 total,    966.3 free,     21.7 used.    470.7 avail Mem 

    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND
  11010 glitchb+  20   0 2541616 345680 101392 R  97.6  34.2   4:05.14 python
  10699 root       0 -20       0      0      0 I   2.4   0.0   0:06.54 kworker/u17:3-uvcvideo
  11064 root       0 -20       0      0      0 I   1.4   0.0   0:01.86 kworker/u17:2-uvcvideo
   9349 root       0 -20       0      0      0 I   1.2   0.0   0:24.29 kworker/u17:0-uvcvideo
     16 root      20   0       0      0      0 I   0.2   0.0   0:03.57 rcu_preempt
     28 root      20   0       0      0      0 S   0.2   0.0   0:00.11 ksoftirqd/2
     47 root      20   0       0      0      0 I   0.2   0.0   0:02.88 kworker/u16:1-v3d_render
     50 root      20   0       0      0      0 S   0.2   0.0   0:00.37 kcompactd1
  10423 root       0 -20       0      0      0 I   0.2   0.0   0:06.76 kworker/u17:1-uvcvideo
  10718 root      20   0       0      0      0 I   0.2   0.0   0:00.53 kworker/0:2-events
  11046 root      20   0       0      0      0 I   0.2   0.0   0:00.29 kworker/u16:0-v3d_render
      1 root      20   0   26000  13776   9632 S   0.0   1.4   0:04.17 systemd
      2 root      20   0       0      0      0 S   0.0   0.0   0:00.00 kthreadd
      3 root      20   0       0      0      0 S   0.0   0.0   0:00.00 pool_workqueue_release
      4 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-rcu_gp
vcgencmd samples (three each):
sample 1 get_throttled: throttled=0x0
sample 1 measure_clock arm: frequency(0)=2400030464
sample 1 measure_temp: temp=62.0'C
sample 2 get_throttled: throttled=0x0
sample 2 measure_clock arm: frequency(0)=2400020480
sample 2 measure_temp: temp=63.1'C
sample 3 get_throttled: throttled=0x0
sample 3 measure_clock arm: frequency(0)=2400027136
sample 3 measure_temp: temp=64.2'C
kernel under-voltage/throttling check: no matching lines found
run 2 max: {'fps': 5.685245311465623, 'frame_id_advanced': True, 'rss': 322.17, 'temp': 64.8, 'elapsed': 60.00802683830261}
=== RUN 2/2 MAX diagnostics [tick60-sw1ms] ===
top -H, second snapshot (first 25 lines):
top - 14:15:37 up 56 min,  2 users,  load average: 1.98, 1.29, 1.07
Threads: 183 total,   2 running, 181 sleeping,   0 stopped,   0 zombie
%Cpu(s): 45.2 us,  2.6 sy,  0.2 ni, 51.2 id,  0.0 wa,  0.0 hi,  0.9 si,  0.0 st 
MiB Mem :    988.5 total,    170.7 free,    495.5 used,    433.9 buff/cache     
MiB Swap:    988.0 total,    966.3 free,     21.7 used.    493.0 avail Mem 

    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND
  11207 glitchb+  20   0 2541648 323504 101392 R  98.6  32.0   1:03.00 python
  11219 glitchb+  20   0 2541648 323504 101392 S  74.9  32.0   0:36.94 python
   9349 root       0 -20       0      0      0 I   3.4   0.0   0:26.49 kworker/u17:0-uvcvideo
  11220 glitchb+  20   0 2541648 323504 101392 S   3.4  32.0   0:02.07 python
  10423 root       0 -20       0      0      0 I   2.4   0.0   0:09.22 kworker/u17:1-uvcvideo
   1311 root       0 -20       0      0      0 I   1.8   0.0   0:25.65 kworker/u17:5-uvcvideo
  11233 glitchb+  20   0 2541648 323504 101392 S   1.8  32.0   0:01.01 python
  11238 glitchb+  20   0 2541648 323504 101392 S   1.0  32.0   0:00.61 SDLAudioP2
  11237 glitchb+  39  19 2541648 323504 101392 S   0.6  32.0   0:00.30 SDLHotplugALSA
   1256 glitchb+  20   0   22272   6704   4848 S   0.4   0.7   0:01.35 sshd-session
   9538 root      20   0       0      0      0 I   0.4   0.0   0:01.60 kworker/u16:3-v3d_bin
  10699 root       0 -20       0      0      0 I   0.4   0.0   0:07.32 kworker/u17:3-uvcvideo
     16 root      20   0       0      0      0 I   0.2   0.0   0:03.83 rcu_preempt
     95 root     -51   0       0      0      0 S   0.2   0.0   0:00.68 irq/161-mmc1
  10718 root      20   0       0      0      0 I   0.2   0.0   0:00.79 kworker/0:2-events
  11046 root      20   0       0      0      0 I   0.2   0.0   0:00.52 kworker/u16:0-v3d_bin
  11211 glitchb+  20   0 2541648 323504 101392 S   0.2  32.0   0:00.18 python
  11214 glitchb+  20   0 2541648 323504 101392 S   0.2  32.0   0:00.04 python
whole-system top, second snapshot (header and first 15 processes):
top - 14:15:42 up 56 min,  2 users,  load average: 1.98, 1.30, 1.08
Tasks: 151 total,   2 running, 149 sleeping,   0 stopped,   0 zombie
%Cpu(s): 45.0 us,  2.5 sy,  0.1 ni, 51.8 id,  0.0 wa,  0.0 hi,  0.7 si,  0.0 st 
MiB Mem :    988.5 total,    170.9 free,    495.3 used,    433.9 buff/cache     
MiB Swap:    988.0 total,    966.3 free,     21.7 used.    493.2 avail Mem 

    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND
  11207 glitchb+  20   0 2541648 323504 101392 R 181.0  32.0   1:54.27 python
   1311 root       0 -20       0      0      0 I   2.4   0.0   0:25.77 kworker/u17:5-uvcvideo
  10699 root       0 -20       0      0      0 I   2.4   0.0   0:07.44 kworker/u17:3-uvcvideo
  10423 root       0 -20       0      0      0 I   2.0   0.0   0:09.32 kworker/u17:1-uvcvideo
     16 root      20   0       0      0      0 I   0.2   0.0   0:03.84 rcu_preempt
    529 root      20   0       0      0      0 S   0.2   0.0   0:01.22 brcmf_wdog/mmc1:0001:1
   9349 root       0 -20       0      0      0 I   0.2   0.0   0:26.50 kworker/u17:0-uvcvideo
   9538 root      20   0       0      0      0 I   0.2   0.0   0:01.61 kworker/u16:3-v3d_render
  10718 root      20   0       0      0      0 I   0.2   0.0   0:00.80 kworker/0:2-events
  11046 root      20   0       0      0      0 I   0.2   0.0   0:00.53 kworker/u16:0-v3d_render
      1 root      20   0   26000  13776   9632 S   0.0   1.4   0:04.24 systemd
      2 root      20   0       0      0      0 S   0.0   0.0   0:00.00 kthreadd
      3 root      20   0       0      0      0 S   0.0   0.0   0:00.00 pool_workqueue_release
      4 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-rcu_gp
      5 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-sync_wq
vcgencmd samples (three each):
sample 1 get_throttled: throttled=0x0
sample 1 measure_clock arm: frequency(0)=2400020480
sample 1 measure_temp: temp=64.8'C
sample 2 get_throttled: throttled=0x0
sample 2 measure_clock arm: frequency(0)=2400027136
sample 2 measure_temp: temp=65.9'C
sample 3 get_throttled: throttled=0x0
sample 3 measure_clock arm: frequency(0)=2400023808
sample 3 measure_temp: temp=65.9'C
kernel under-voltage/throttling check: no matching lines found
run 2 idle: {'fps': 14.938084931217269, 'frame_id_advanced': True, 'rss': 329.88, 'temp': 63.1, 'elapsed': 60.0023033618927}
=== RUN 2/2 IDLE diagnostics [tick60-sw1ms] ===
top -H, second snapshot (first 25 lines):
top - 14:17:32 up 58 min,  2 users,  load average: 1.77, 1.45, 1.16
Threads: 183 total,   1 running, 182 sleeping,   0 stopped,   0 zombie
%Cpu(s): 24.9 us,  1.4 sy,  0.1 ni, 73.0 id,  0.0 wa,  0.0 hi,  0.7 si,  0.0 st 
MiB Mem :    988.5 total,    160.6 free,    505.3 used,    434.2 buff/cache     
MiB Swap:    988.0 total,    966.3 free,     21.7 used.    483.2 avail Mem 

    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND
  11207 glitchb+  20   0 2541648 335200 101392 S  85.2  33.1   2:55.40 python
  11219 glitchb+  20   0 2541648 335200 101392 S   7.6  33.1   1:57.81 python
  11220 glitchb+  20   0 2541648 335200 101392 S   2.8  33.1   0:06.12 python
  10699 root       0 -20       0      0      0 I   2.6   0.0   0:09.09 kworker/u17:3-uvcvideo
   9349 root       0 -20       0      0      0 I   1.6   0.0   0:28.00 kworker/u17:0-brcmf_wq/mmc1:0001:1
  11064 root       0 -20       0      0      0 I   1.2   0.0   0:04.80 kworker/u17:2-uvcvideo
  11233 glitchb+  20   0 2541648 335200 101392 S   1.2  33.1   0:02.82 python
  11238 glitchb+  20   0 2541648 335200 101392 S   0.6  33.1   0:01.77 SDLAudioP2
  11237 glitchb+  39  19 2541648 335200 101392 S   0.4  33.1   0:00.90 SDLHotplugALSA
     16 root      20   0       0      0      0 I   0.2   0.0   0:04.11 rcu_preempt
    529 root      20   0       0      0      0 S   0.2   0.0   0:01.29 brcmf_wdog/mmc1:0001:1
    712 root      20   0  343280  14416  11920 S   0.2   1.4   0:00.44 NetworkManager
   1256 glitchb+  20   0   22272   6704   4848 S   0.2   0.7   0:01.36 sshd-session
   9629 root       0 -20       0      0      0 I   0.2   0.0   0:15.43 kworker/u17:6-uvcvideo
  10718 root      20   0       0      0      0 I   0.2   0.0   0:00.98 kworker/0:2-events
  11046 root      20   0       0      0      0 I   0.2   0.0   0:00.80 kworker/u16:0-v3d_render
  11221 glitchb+  20   0 2541648 335200 101392 S   0.2  33.1   0:00.22 python
  11254 root      20   0       0      0      0 I   0.2   0.0   0:00.03 kworker/1:3-events_freezable
whole-system top, second snapshot (header and first 15 processes):
top - 14:17:37 up 58 min,  2 users,  load average: 1.80, 1.47, 1.17
Tasks: 151 total,   1 running, 150 sleeping,   0 stopped,   0 zombie
%Cpu(s): 24.0 us,  1.5 sy,  0.1 ni, 74.0 id,  0.0 wa,  0.0 hi,  0.4 si,  0.0 st 
MiB Mem :    988.5 total,    157.0 free,    509.0 used,    434.2 buff/cache     
MiB Swap:    988.0 total,    966.3 free,     21.7 used.    479.5 avail Mem 

    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND
  11207 glitchb+  20   0 2541648 336000 101392 S  95.4  33.2   5:11.50 python
   9629 root       0 -20       0      0      0 I   2.8   0.0   0:15.57 kworker/u17:6-brcmf_wq/mmc1:0001:1
   9349 root       0 -20       0      0      0 I   1.4   0.0   0:28.08 kworker/u17:0-uvcvideo
  10699 root       0 -20       0      0      0 I   0.8   0.0   0:09.13 kworker/u17:3-uvcvideo
     16 root      20   0       0      0      0 I   0.2   0.0   0:04.11 rcu_preempt
  10718 root      20   0       0      0      0 I   0.2   0.0   0:00.99 kworker/0:2-events
  11046 root      20   0       0      0      0 I   0.2   0.0   0:00.81 kworker/u16:0-v3d_render
  11306 root      20   0       0      0      0 I   0.2   0.0   0:00.07 kworker/u16:2-v3d_render
  11349 glitchb+  20   0   10480   5664   3312 R   0.2   0.6   0:00.01 top
      1 root      20   0   26000  13776   9632 S   0.0   1.4   0:04.29 systemd
      2 root      20   0       0      0      0 S   0.0   0.0   0:00.00 kthreadd
      3 root      20   0       0      0      0 S   0.0   0.0   0:00.00 pool_workqueue_release
      4 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-rcu_gp
      5 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-sync_wq
      6 root       0 -20       0      0      0 I   0.0   0.0   0:00.00 kworker/R-kvfree_rcu_reclaim
vcgencmd samples (three each):
sample 1 get_throttled: throttled=0x0
sample 1 measure_clock arm: frequency(0)=2400033792
sample 1 measure_temp: temp=62.6'C
sample 2 get_throttled: throttled=0x0
sample 2 measure_clock arm: frequency(0)=2400020480
sample 2 measure_temp: temp=62.0'C
sample 3 get_throttled: throttled=0x0
sample 3 measure_clock arm: frequency(0)=2400023808
sample 3 measure_temp: temp=62.6'C
kernel under-voltage/throttling check: no matching lines found
memory_rss_mb after captures: {3: 329.98, 6: 329.98, 10: 329.98}
max fps: PASS; median=5.67, reference=5.50
max rss: PASS; median=327.14, reference=331.14
max temp: PASS; median=64.80, reference=62.00
idle fps: PASS; median=14.93, reference=14.90
idle rss: PASS; median=333.74, reference=331.55
idle temp: PASS; median=62.55, reference=59.80
median readings: {'max': {'fps': 5.668434529311421, 'rss': 327.145, 'temp': 64.8}, 'idle': {'fps': 14.929689190732947, 'rss': 333.735, 'temp': 62.55}}
```

---

## D. Appendices

### D.1 The throwaway patch script (`/tmp/e6_patch.py`, never committed)
Tested against the 2 Dec and 9 Dec `pygame_display.py` for all four variants; anchors found exactly once; the result compiles; a second run is refused; undo with `git checkout -- pygame_display.py`.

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


# 1) the tick target
a1 = "TARGET_FPS = 60\n"
once(src, a1, "TARGET_FPS")
src = src.replace(a1, f"TARGET_FPS = {target}  # THROWAWAY experiment value, revert with git checkout\n")

# 2) measurement state before the loop, and the start-of-tick time stamp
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

# 3) the statistics, just before the tick wait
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

### D.2 `[DIAG]` values (read from the lines the owner pasted on 9 Dec; typical values per 5-second window, rounded)

| Variant | Phase | Ticks per second | Busy per tick, mean (range) | Share of time busy | New video frames per second |
|---|---|---|---|---|---|
| tick 60 | max (13:41 to 13:43) | about 52 (47 to 54) | about 19 ms (18.2 to 21.2) | 99 % | about 5.4 to 6.0 |
| tick 60 | idle | about 62 (60 to 62.3) | about 13.7 ms (13.6 to 15.9) | 85 to 96 % | 15.0 |
| tick 30 | max | 30.2 | about 18.5 ms (17.6 to 19.9) | 53 to 60 % | about 7.8 to 8.2 |
| tick 30 | idle | 30.2 | about 14.5 ms (13.7 to 15.4) | 41 to 47 % | 14.9 |
| tick 15 | max | 15.1 | about 19.3 ms (17.4 to 22.0) | 26 to 33 % | about 9.0 to 9.6 |
| tick 15 | idle | 15.1 | about 17.6 ms (17.2 to 18.9) | 26 to 29 % | 14.9 |
| tick 60 + 1 ms | max | about 50 (47.7 to 51.5) | about 19.7 ms (19.3 to 20.8) | 99 % | about 5.4 to 6.0 |
| tick 60 + 1 ms | idle | about 62 (60.4 to 62.3) | about 13.8 ms (13.5 to 15.2) | 84 to 93 % | 15.0 |

### D.3 Merged sources
`PERF-E6.md` (raw Pi output, now section B), `ENV1_PERF-E6_DISP0.md` section 3 and Appendix A, `PERF-E6_results_analysis.md` (merged into the Report). The separate analysis file is superseded by this record.

---

## E. Acceptance

- Status line in section 0 is the acceptance record. This stage changes no project file and no reference, so there is nothing to merge.
- **Owner to confirm (not recorded in the evidence I have):** that the throwaway patch is no longer in `pygame_display.py`. On the Pi:
```bash
cd ~/glitchbooth
git status -sb
git diff --stat
grep -c "\[DIAG\]\|THROWAWAY" pygame_display.py
```
Expected: no modified `.py` file, `git diff --stat` prints nothing, the `grep` prints `0`. Then add one line here: `Patch reverted: <date>`.
- No `reference.json` update is made by this stage (the live references were re-taken later by DISP1).
