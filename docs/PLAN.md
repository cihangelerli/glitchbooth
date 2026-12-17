# Glitch Booth: server.py split and effects line — plan v6

Status: **APPROVED** (`APPROVED SPLIT-PLAN`, 8 Nov 2026); the v5 workflow (one tracked record per stage) was agreed in chat on 9 Dec 2026. The v6 correction to BEFORE result recording was approved on 13 Dec 2026. This document changes no project file by itself.
Last updated: 16 Dec 2026. Replaces v2.4 (26 Nov to 8 Dec) and everything before it. The version number moves with future changes (v7, ...); the file name carries no date.
Basis: the code and the records of 9 Dec 2026 (`dev` after OPT1 and ENV1), the consolidated stage files in `docs/stages/`, and the reports of other agents kept as local inputs (section 16).

---

## Read this first

### What this document is for

It is the single source of truth for the project's work plan: the effects line (E1 and later), the split of `server.py` (S6 to S13), and the performance and display work (section 16). A new chat window or a coding agent in VS Code that has this file, `docs/baseline/reference.json`, and the stage file of the stage at hand can continue the work. Nothing important lives only in a conversation.

### What is new in v5 (the workflow)

1. **One tracked record per stage:** `docs/stages/<ID>.md`. It holds the stage brief, the proposal (with copy-paste **OWNER COMMANDS**), the review, the report, the **sandbox record**, the **Pi record**, manual runs and the acceptance. It travels with the code: the owner commits it, the Pi pulls it. There are no second copies and no "same name on two machines".
2. **The baton:** only one machine writes the file at a time; the baton passes by the owner's push and pull (13.1). Sections have owners (13.7).
3. **`pi-check` writes its readable results directly into that file** as timestamped, mode-specific blocks (`Pi results (sandbox)` or `Pi results`). BEFORE results are appended there at the time of the run; only machine-readable JSON comparison/result snapshots are temporary and ignored. No human-readable result sidecar is created.
4. **After `accepted <ID>`, both machines are brought to the same `dev` commit** (13.8).
5. `docs/PLAN.md` (this file) stays local; `docs/BASELINE.md` and `docs/stages/` are tracked (D76, D79). The history of Task 0 to ENV1 is in the consolidated files of `docs/stages/`.

### What changed in v6 (13 Dec 2026)

The BEFORE recording rule is corrected: `pi-check --before` appends its
timestamped readable output directly to the single stage record. Ignored JSON
comparison/result snapshots remain temporarily for tool comparisons; there is
no Markdown sidecar and AFTER does not fold or duplicate BEFORE text. Before
changing branches, the owner preserves that stage-file change and ensures it
is present on `stage/<ID>`.

### Where things stand (16 Dec 2026)

| Done and accepted                                                                               | Date                     | Notes                                                                                  |
| ----------------------------------------------------------------------------------------------- | ------------------------ | -------------------------------------------------------------------------------------- |
| S1 to S5, FIX1, F1, effects merge, F2 + F3                                                      | 8 to 22 Nov              | foundation, config, state, leaf helpers, core; print/upload switches; restart fix      |
| **Task 0 to 0g** (tools: `baseline.py`, `proof.py`, `pi-check`, `ref`, static checks, `--diag`) | 28 Nov to 6 Dec          | `docs/stages/Task0.md`                                                                 |
| **E1** effects ledger (`EFFECT_SETTINGS`)                                                       | 1 Dec                    | `docs/stages/E1.md`                                                                    |
| **CostRecal** (cost weights from measured ms, method A)                                         | 6 Dec                    | `docs/stages/CostRecal.md`                                                             |
| **Diag0** (zero-code Pi diagnostics)                                                            | 6 Dec                    | `docs/stages/Diag0.md`                                                                 |
| **E2** failure isolation                                                                        | accepted (applied 7 Dec) | `docs/stages/E2.md`                                                                    |
| **OPT1** (A1 ASCII, A3 Chroma Bleed, A4 Bitwise Databend; pixel-identical)                      | 8 Dec                    | merged `ba5ab14`; `docs/stages/OPT1.md`                                                |
| **ENV1** (one OpenCV, one pygame on the Pi)                                                     | 8 Dec                    | owner waiver for the T5 miss of `packet_corruption`; `docs/stages/ENV1.md`             |
| **PERF-E6 & DISP0** (display tick experiment and profile)                                       | 9 Dec                    | measurement only (nothing committed); `docs/stages/PERF-E6.md`, `docs/stages/DISP0.md` |
| **DISP1** (tick 30, time-based ticker, cached text)                                             | 10 Dec                   | `docs/stages/DISP1.md`; live reference updated (`8.36 / 14.95` fps)                    |
| **DISP2** (dirty-region redraw on retained canvas, P1R)                                         | Dec                      | `docs/stages/DISP2.md`; `8.85 / 14.97` fps                                             |
| **S6** hardware + sysinfo (`hardware/camera.py`, `hardware/knobs.py`, `ops/sysinfo.py`)         | 14 Dec                   | `docs/stages/S6.md`; `server.py` 4,399 → 4,000 lines                                   |
| **S7** ops (`ops/shutdown.py`, `ops/health.py`, `ops/power.py`, `current_notice` in `ops/notice.py`) | 15 Dec                   | `docs/stages/S7.md`; `server.py` 4,000 → 3,385 lines                                   |
| **OPT0** (realistic scenes `--scene face\|real`, `tools/record_scene.py`, B17)                      | 16 Dec                   | `docs/stages/OPT0.md`; Pi `real` digest `59ec3628338bb6a400cbebd5`; live ref `8.99 / 14.97` fps |
| **S8** booth lower (`booth/event.py`, `booth/session.py`, `booth/uploads/`)                      | 17 Dec                   | `docs/stages/S8.md`; `server.py` 3,385 → 2,499 lines                                   |

**Waiting (section 11):** Tier B and weakening, S9 to S13, B-items, the cost re-run with realistic scenes (OPT3 if wanted). (**Dropped:** OPT2. **Cancelled:** Task 0h.)

**Facts to verify at the start of a session** (read-only commands): `git log --oneline -5` and `git status -sb` on both machines; `sha256sum tuning.py` (hash `275a7e187eeade13` since CostRecal); references in `docs/baseline/reference.json` (Pi pixel digest `26e04a98e011eb3979c89bfd`, `scene_digests.real` `59ec3628338bb6a400cbebd5`, ledger `0c768d564d82eac4623d2586`, warm-up `ba3557c4f70739fcfbb01e30`, live `8.99 / 14.97` fps; sandbox digest `d84ed20a07e6e5b9f6b05560`). Python: Mac `venv/bin/python` (3.14.6, NumPy 2.4.4; never `.venv`); Pi `.venv/bin/python` (3.13.5, `opencv-python-headless` 5.0.0.93, `pygame-ce` 2.5.8, NumPy 2.2.4).

### Who does what

| Who                                  | Does                                                                                                                                                                           | Does not                                                                                                                          |
| ------------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ | --------------------------------------------------------------------------------------------------------------------------------- |
| **You**                              | decisions, `APPROVED <ID>` for every proposal, **all git work** (you review every change, then add, commit, tag, merge and push yourself), every test on the Pi, Measurement A |                                                                                                                                   |
| **VS Code agents (MacBook sandbox)** | write the proposal, then (after `APPROVED`) change files in your working copy, run the sandbox tests, write the report, **suggest** changes to `AGENTS.md` and to this plan    | **never run any git command that writes (add, commit, push, merge, branch, tag ...), never edit `AGENTS.md`, never touch the Pi** |
| **This chat (any new chat)**         | **only when you want**: ideas, hard decisions, a failed gate nobody can explain, the riskiest stages (E1 proposal, Checkpoint B, S9 go/no-go); you can come back at any time   | is not part of the normal routine; does not need to write the code                                                                |

**The rule, always, no exceptions: agents NEVER add, commit or push to git, and NEVER change `AGENTS.md`. You review and do all of it yourself.**

### Two lanes that run in parallel (decision D51)

| Lane                      | Files                                                                                                                                                     | Work                                                                           |
| ------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------ |
| **E: effects and tuning** | `core/effects/*`, `core/noise.py`, `core/palettes.py`, `core/scale.py`, `core/pipeline.py`, `tuning.py`                                                   | E1 ledger, cost re-calibration, E2, your tuning of the effects, the deep audit |
| **S: the split**          | everything else: `server.py`, `state.py`, `pygame_display.py`, templates, `config/`, `ops/`, `booth/`, `hardware/`, `web/`, `telemetry.py`, the unit file | S6 to S13                                                                      |

1. A split stage does not touch `core/` or `tuning.py`; an effects change does not touch lane S files. The shared surfaces: the by-name import list in `server.py` (it imports about 200 names from `tuning`; only E1 edits it, D43) and the 38 names the display reads from `server`. Lane E must never delete or rename a name that `server.py` or `pygame_display.py` imports (the static check prints them).
2. **You merge one change at a time.** After each merge into `dev`, the other lane re-takes its BEFORE on the new `dev` (12.0).
3. **`tuning.py` is frozen while a split stage is being tested** (from its BEFORE run until you write `accepted`). Tune between stages, then re-take the baseline (digest, timing, live reading) and record the `tuning.py` hash (12.9).
4. E1, the cost re-calibration and E2 are accepted **before S6 starts** (D50), so E1's edit of the `server.py` import block never overlaps the split. After that the lanes truly run in parallel: your tuning and the audit (lane E) alongside S6 to S13 (lane S), with the freeze rule of point 3.
5. **Merge windows (D67).** A lane E change (effect optimization, tuning, weakening) is merged into `dev` only **right after a split stage is accepted**, never between a split stage's BEFORE run and its acceptance; S9 and its soak test T12 are fully blocked. A **pixel-identical** change (effects optimization Tier A) keeps the digest; a change that **moves the digest on purpose** (Tier B, weakening, tuning) gets a new reference (`ref --update <ID> --allow-failed`) before the next split stage starts. Effect optimization is grouped into few stages (OPT1 for A1, A3, A4; A5 Signal Drift dropped because it measured slower; a `melt` stage; later Tier B; weakening separately). New realistic test scenes are added to `tools/baseline.py` as a **new option** (for example `digest --scene real`): the default scenes and their references stay unchanged, and only one lane edits that file at a time. Any recorded clip of you stays **outside the repo**, git-ignored, never committed.

### Pending decisions

| ID  | Decision                                                                                                             | Status                           |
| --- | -------------------------------------------------------------------------------------------------------------------- | -------------------------------- |
| P6  | Final look of the PRINTS/UPLOADS marks (D31) and the on-screen manual text about the QR (D36)                        | yours, open                      |
| P8  | **CI job** (S13): an automatic checker that GitHub runs on every push; optional                                      | decide in S13                    |
| P9  | Open-source licence                                                                                                  | decide in S13                    |
| P10 | The Pi needs **push rights** for the stage file (13.1 step 7): a deploy key with write access, or the `scp` fallback | yours, before the first v5 stage |
| P11 | Display work priority after PERF-E6 (DISP1, DISP2: yes or no)                                                        | decide with the PERF-E6 evidence |

Decided and in force: agents never run git writes and never edit `AGENTS.md` (D47); proposal first (D53); two tool files only (D54)(exception D88 - third tool file `tools/record_scene.py` by owner); merge windows (D67); display and environment rules (D71 to D73); temperature advisory in T6 (D70); one tracked record per stage and the baton (D76 to D81).

### How to start a new chat (the hand-off)

1. Attach: **this plan**, `docs/baseline/reference.json`, the **stage file of the stage at hand** (`docs/stages/<ID>.md`), and the output of `git log --oneline -8` from the machine in question.
2. First message, for example: `Plan v5 attached. Today: PERF-E6 / Task 0h / DISP1 ... Stage file attached. Let's discuss and decide.`
3. The chat checks the plan against the files (hashes, line counts), settles the decisions that matter for that stage, and helps with the stage brief or the review. Everything else (the stage itself, the proposal, the commands) is done in VS Code by the agents (13.1); the chat is only for decisions, hard problems and second opinions, whenever you want it.

---

## 1. Principles

1. After every stage the booth is fully working and releasable.
2. Move, do not rewrite. Function bodies stay byte-identical. Look, timing, behaviour unchanged. The only approved behaviour changes are the ones you decided: per-module logger names (D5), anchored directories (D6, identical on the Pi) and the feed switch (S11).
3. Hot path untouched: same threads, same order, same buffers, no new queue hops, no new frame-sized allocations.
4. One source of truth: code is moved, never copied. No `_v2` files.
5. **Strict leaf-first.** A module moves only after everything it calls already lives in its final place. No module ever imports from `server.py`, not even temporarily. This replaces "transitional compatibility imports".
6. Prepare in place, then move: shared state is converted inside the still-single `server.py` first (S3).
7. An invalid configuration or a bad import must never leave the booth dead. Every stage passes four validation levels before the service is restarted: py_compile, import, initialization (backend start on the PC without hardware), runtime on the booth.
8. Renames are forbidden: every moved function and constant keeps its name. Stop rule: anything found during a stage that needs a change outside its approved scope is stopped and presented separately; touching other files is allowed when it is discussed and justified (D45).
9. No rewriting of function bodies just because they are inconvenient to move. Moving `background_loop` does not authorize redistributing its logic: the serial connect/reconnect code and the CameraThread creation stay inside it, unchanged.
10. No new module may import from `server.py`. `server.py` only exports to `pygame_display.py`.
11. **Agents and the chat never run git** (no add, commit, push, merge, branch, tag) **and never change `AGENTS.md`; they only suggest (D47).** You do all git work and tag `pre-S<n>`; you write "accepted" before the next stage.
12. **Success criteria** (not line count): clearly owned code, predictable dependencies, explicit shared state, no duplicates, no behaviour regression, no performance regression, and editing/context cost actually reduced. If a checkpoint shows the cost exceeds the benefit, we stop there.

## 2. Verified facts

- Entry point: `pygame_display.py`. It used **34** server attributes when the plan was made; F1 added `NETWORK_ONLINE` and `NETWORK_CHECKED`, F2 added `PRINT_SWITCH_ON` and `UPLOAD_SWITCH_ON`. An AST count of the current `pygame_display.py` (26 Nov) gives **36 direct `server.NAME` plus 2 `getattr` lookups (`COUNTDOWN_CORNER`, `ARCHIVE_DIR`) = 38**; always re-derive it by AST. Those two have silent defaults: if the facade lacks them the display does not fail, it quietly uses `"bottom-center"` and `"captures_archive"`. The facade check must therefore cover them explicitly.
- `server.UI_FRAME_SEQ` is rebound by the frame loop and read every frame by the display; `server.DISPLAY_HEARTBEAT` is written by the display and read by the HealthMonitor. A plain re-export would lose both silently, and a lost heartbeat means the watchdog stops watching the screen.
- Measured on the real call graph, with the planned module boundaries:
  - `core` (effects, pipeline, CRT, palettes) references nothing outside config and state. It is the cleanest seam.
  - `uploads` needs only event helpers, `session_update` and the file helper.
  - Real upward edges that v1 did not show: `frame_loop` -> camera, knobs, ops (`FaultCounter`, `request_shutdown`); `ops` -> camera (`camera_is_fresh`), notices, file helper (`atomic_write_bytes`); `web` -> camera, ops, session, uploads, core; `capture`/`receipt` -> `atomic_write_bytes` (lives in the ledger section today).
- Fixes for those edges (names unchanged): `atomic_write_bytes`, `_fsync_dir`, `_fsync_file` go to `ops/fsutil.py` (done in S4); `set_notice`, `_set_notice_locked`, `_notice_locked` go to `ops/notice.py` (done in S4); `current_notice` was planned for `ops/notice.py` but is not a leaf, so it stays in `server.py` until S7 (D18); `camera_is_fresh` goes to `hardware/camera.py` (it only reads the camera timestamp).
- `frame_id` (in `/state`) counts ENCODED preview frames. The loop encodes when a browser preview is open, or when `FRAME_ID % IDLE_PREVIEW_ENCODE_EVERY == 0`; because the counter only advances on an encode, with nobody watching it stays at 1 and no idle encode happens. This is how the unchanged code behaves today (observed in your S4 readings); it is kept as observation B8, not changed.
- Until E1: `_check_effect_tables` reads four tables by NAME through `globals()` (`EFFECT_COST_WEIGHT`, `EFFECT_LABELS`, `EFFECT_STATS_NAME`, `_ACTING`); static checks cannot see string lookups. E1 replaces this by validation of the registry (section 6); update this bullet then.
- `PRINT_ALPHA` and `PRINT_BETA` are assigned once, at import. The `global` line in `background_loop` is dead. They are constants (from `.env`), not state. Five other `global` declarations are dead as well (`ASCII_TILES`, `CORRUPTION_MODE`, `CRT_MASK`, `LATEST_CAMERA_FRAME`, and these two): those names are filled in place, never rebound. Dead declarations are left untouched in moved code (byte-identical rule) and listed for a later cleanup.
- `send_from_directory(SAVED_DIR, ...)` and `send_from_directory(CAPTURE_DIR, ...)` resolve a relative directory against the Flask app's `root_path`, which is the folder of the module that creates the app. Today that is the project folder; after S10 it would be `web/`. Anchoring the directories (D6) in S1 is therefore a prerequisite for S10, not only a convenience.
- `ledger_startup_check` scans `"."` (the working directory) for stale `pending_uploads*.tmp` files, and `atomic_write_bytes` writes its temp file next to the target. With an anchored ledger path the scan must look in the project folder instead of the working directory; on the Pi both are the same folder. This is handled in S1.
- `_log_state` (the logging state dict) is used outside the logging block by `_hard_exit` (`faulthandler.dump_traceback`). It is a dict that is never rebound, so it can be imported by name.
- Paths: `Path(__file__).parent` (3 places); directories `captures`, `saved`, `captures_archive`, `captures_naked`, `naked_archive`; files `pending_uploads.txt`, `unresolved_uploads.txt`, `last_fault.json`, `logs/`, `telemetry/` (`telemetry.py` itself stays at the root, so its anchor stays valid); `os.makedirs(...)` runs at import for four directories. `Flask(__name__)` needs explicit template folder, static folder and `/static` URL path (index, latest and sounds load `/static/audio.js`). `pygame_display.py` keeps its own `static/sounds` (relative, untouched).
- No folder or file may shadow stdlib/installed packages: no `io/`, `serial.py`, `queue.py`, `logging.py`, `signal.py`, `qrcode.py`, `escpos.py`.
- Only `generate_frames()` consumes the encoded preview. The pygame screen reads `UI_DISPLAY_BUFFER`.
- Waitress has 8 threads; every open MJPEG viewer holds one (4 allowed).
- `.env.example` says to update the receipt header in `server.py -> print_booth_receipt()`; that function moves to `booth/printing.py`.

## 3. Target architecture

### 3.1 Layout

```
glitchbooth/
  pygame_display.py        entry point (systemd), untouched
  server.py                overseer: ordered imports, start_backend_engine + worker list,
                           standalone __main__, compatibility facade for pygame_display
  telemetry.py             unchanged
  tuning.py                ALL tunables (root)

  config/   paths.py  env.py  settings.py
  state.py                 cross-module shared state (3.3)
  AGENTS.md                NOT in git (.gitignore); text kept in Appendix C and docs/

  core/                    effects, pipeline, palettes, CRT. No booth/web/hardware/ops imports
    pipeline.py  palettes.py  scale.py (the knob helper n, D22)  noise.py
    effects/  17 effect modules + 2 overlays (26 Nov): ascii_matrix bitwise_databend block_shuffle
              chroma_bleed chroma_shift contour_ripple data_mosh fisheye jpeg_crush melt
              packet_corruption pixellation posterize scanline_ridge signal_drift slice_glitch
              vertical_roll;  crt, moire_overlay   (each also holds its own _acts_<effect>, D23)

  tools/     baseline.py  proof.py  record_scene.py  (two test files, one subcommand per job; Task 0, extended by E1; D54, except D88)
  docs/      PLAN.md (local only); stages/ (tracked, one file per stage, v5), BASELINE.md and baseline/reference.json (tracked); ARCHITECTURE.md and OPERATIONS.md (S12);  README.md and CONTRIBUTING.md at the root (S12)

  hardware/  camera.py (incl. camera_is_fresh)   knobs.py (existing functions only)

  ops/       logging_setup.py  fsutil.py  notice.py  sysinfo.py
             shutdown.py  health.py  power.py
             (all done; current_notice and MSG_CAMERA are now in ops/notice.py)

  booth/     event.py  session.py
             uploads/ ledger.py imagekit.py upload_worker.py idle_sync.py
             capture.py  receipt.py  printing.py  frame_loop.py

  web/       app.py  pages.py  capture_actions.py  stream.py  api.py  power.py
  templates/ static/       unchanged (index.html and control.html edited only in S11)
```

```mermaid
flowchart TD
  subgraph glitchbooth["glitchbooth/"]
    PGD["pygame_display.py<br/>entry point"]
    T["telemetry.py"]
    S["server.py<br/>overseer"]
    CFG["config/<br/>paths.py, env.py, settings.py"]
    TUN["tuning.py<br/>root"]
  end

  PGD --> S
  S --> T
  S --> W["web/<br/>app.py, pages.py, stream.py, api.py"]
  S --> B["booth/<br/>session, capture, printing,<br/>frame_loop, uploads/"]
  S --> H["hardware/<br/>camera.py, knobs.py"]
  S --> O["ops/<br/>logging, fsutil, notice,<br/>shutdown, health, power"]

  CFG --> TUN
  TUN --> TL["tools/<br/>baseline.py, proof.py, record_scene.py"]
  TUN --> DC["docs/<br/>PLAN.md, ARCHITECTURE.md, etc."]

  W --> TP["templates/static/"]
  W --> B
  W --> C
  W --> H
  W --> O

  B --> C
  B --> H
  B --> O

  H --> O
  O --> H

  subgraph core_group[" "]
    C["core/<br/>pipeline.py, palettes.py, scale.py,<br/>noise.py, effects/"]
    EF["effects/<br/>17 effects, crt, moire"]
    C --> EF
  end

  C --> ST["state.py<br/>cross-module shared state"]
  B --> ST
  H --> ST
  O --> ST
  W --> ST

  ST --> CF["config + tuning<br/>tuning.py, config/"]
  C --> CF
```

### 3.2 Measured dependency graph

```mermaid
graph TD
  S[server.py] --> W[web]
  S --> B[booth]
  S --> O[ops]
  S --> H[hardware]
  W --> B
  W --> C[core]
  W --> H
  W --> O
  B --> C
  B --> H
  B --> O
  H --> O
  O --> H
  C --> ST[state]
  B --> ST
  H --> ST
  O --> ST
  W --> ST
  ST --> CF[config + tuning]
  C --> CF
```

Notes: `ops <-> hardware` is only apparent. `hardware` uses `ops.logging_setup` (log_throttled); `ops.notice` uses `hardware.camera.camera_is_fresh`. If that proves circular at import, `log_throttled` moves into `ops/logging_setup.py` (it is already there) and `hardware` imports only that file, so the arrow is file-level, not package-level. The enforced rule is on **files**: `ops/logging_setup.py` and `ops/fsutil.py` import nothing from hardware/booth/web; `ops/notice.py` imports only the standard library and `state` until S7, when `current_notice` joins it (then it also imports `hardware.camera` and `ops.power`; neither imports `ops.notice`, so there is no cycle).
The one boundary that matters for goals 2 and 3: `core` imports nothing from `booth`, `web`, `hardware`, `ops`.

### 3.3 Shared state, verified by AST (every `global`-declared name)

Rebound AND used by another module (these live in `state.py`, accessed as `state.NAME`):
`ACTIVE_STREAM_VIEWERS` (stream/loop), `CAMERA_THREAD` (loop/ops/web), `FRAME_ID` (loop/stream/web), `GLOBAL_BUTTON`, `GLOBAL_KNOBS` (knobs/loop/web), `SHARED_JPEG_STREAM_BUFFER` (loop/stream), `SYSTEM_TELEMETRY` (sysinfo/web), `UI_FRAME_SEQ` (loop/display), `DISPLAY_HEARTBEAT` (display/ops), `LOOP_HEARTBEAT` (loop/ops), `CAMERA_HEARTBEAT` (camera/ops), `PRINT_JOB_STARTED` (print/ops), `camera_fail_count`, `last_frame_time` (camera/web), `capture_lock_until` (written by loop and `reset_to_live`), `PREVIOUS_FAULT` (decided: shared state, written once at startup by `_load_previous_fault`, read by ops and web as `state.PREVIOUS_FAULT`; no accessor function), `SHUTDOWN_REASON`, `SHUTDOWN_DETAIL`, `EXIT_CODE` (moved to `state.py` in S7; used by `ops/shutdown.py`, `ops/health.py`, and `server.py`/web), and the new `FEED_ENABLED`. That is 19 existing names (16 converted in S3, plus 3 in S7), and 20 in total with `FEED_ENABLED` added in S11.

Never rebound (buffers, dicts, locks, queues, events: importable by name): all frame buffers, `ACTIVE_SESSION`, `mode_lock`, `frame_lock`, `cam_raw_lock`, `hw_state_lock`, `printer_hardware_lock`, `cache_file_lock`, `SHUTDOWN_EVENT`, `upload_queue`, `print_queue`, `NETWORK_OFFLINE`, `NETWORK_ONLINE`, `NETWORK_CHECKED` (the last two added by F1), `CRITICAL_WORKERS`.

Private to one module (stay module globals; NOT in state.py; v1 listed several of these wrongly): `SHARED_JPEG_ARRAY`, `last_button_state` (loop only), `camera_started_at`, `last_good_camera` (camera), `PENDING_POWER_ACTION` (in `ops/shutdown.py`), `_signal_received`, `_sequence_done` (`ops/shutdown.py`), `_EFFECT_PLAN`, `_KNOB_LABELS`, `_KNOB_FAILED`, `_ASCII_ATTACHMENT`, `WARMUP_COUNTER` (pipeline), `ASCII_TILES`, `SPARK_COUNTER`, `SPARK_INTERVAL` (ascii*matrix), `CORRUPTION_ENERGY`, `CORRUPTION_MODE` (packet_corruption), `STATIC_V_BUFFER` (signal_drift), `CRT_MASK` (crt), and the corruption/ASCII/spark/drift buffers (core; each rebound global is used in exactly one core file, proven in S5), `_serial_*` (knobs), `_auth_blocked_until` (uploads), `_naked_sweep_done` (capture), `_engine_started` (server).

Built in S3: `server.py` reads and writes the 16 rebound names as `shared_state.NAME` and imports the 21 never-rebound names by name. Four of those 21 have a single future user (D16, see section 0).

Rules: (a) a name rebound anywhere is never imported by value; (b) each lock moves with or below its owner and locks stay un-nested; (c) the full table (writer, readers, reassigned vs mutated in place, owner) is regenerated in the S3 proposal and re-checked at the end of S3.

### 3.4 Ownership contracts

| Module                         | Owns                                                             | Must not import                                                             |
| ------------------------------ | ---------------------------------------------------------------- | --------------------------------------------------------------------------- |
| config, tuning                 | values, paths, the startup check                                 | anything of the app (standard library and numpy only, so there is no cycle) |
| state                          | shared state, buffers, locks, queues                             | core, booth, web, hardware, ops                                             |
| core                           | effect engines, pipeline, private scratch state                  | booth, web, hardware, ops, Flask, printer, camera                           |
| hardware                       | camera connection/worker, knob packets                           | booth, web, core                                                            |
| ops                            | logging, files helper, notices, health, shutdown, power, sysinfo | core, web (booth only via state)                                            |
| booth/uploads                  | ledger, ImageKit client, upload and idle-sync workers            | frame processing, web                                                       |
| booth capture/receipt/printing | persistence, receipt, printer, print worker                      | camera acquisition, web                                                     |
| booth/frame_loop               | the orchestrator, moved whole                                    | web                                                                         |
| web                            | routes, request/response                                         | direct ownership of processing buffers; imports state, not `server`         |
| server.py                      | ordering, worker list, facade                                    | logic                                                                       |

Checked by one-line greps per stage (the agent runs them in the sandbox; you run the short ones on the Pi), for example: `core/` has no `from booth|web|hardware|ops` import, and no file except `pygame_display.py` contains `import server` or `from server`.

### 3.5 Import-time sequence (real source order, to be preserved)

| Order    | Source line | Operation                                                                                              | New home                                                                                               |
| -------- | ----------- | ------------------------------------------------------------------------------------------------------ | ------------------------------------------------------------------------------------------------------ |
| 1        | 19          | `load_dotenv(.env)`                                                                                    | `config/paths.ENV_FILE`, call stays first in server.py                                                 |
| 2        | 21          | `os.environ["OMP_NUM_THREADS"] = "1"`                                                                  | stays in server.py, before cv2/numpy are imported by any new module                                    |
| 3        | 23-25       | `import cv2`, `cv2.setNumThreads(1)`                                                                   | stays in server.py, before any new module that imports cv2 or numpy                                    |
| 4        | 27-51       | stdlib and third-party imports                                                                         | stay                                                                                                   |
| 5        | 53          | `import telemetry` (creates `telemetry/` and reads env at import)                                      | stays, same position                                                                                   |
| 6        | 55          | module logger                                                                                          | per-module (D5)                                                                                        |
| 7        | 59-294      | logging block, then `setup_logging()`                                                                  | `ops/logging_setup`; the import and the call sit where the block was                                   |
| 8        | 327         | `app = Flask(__name__)`                                                                                | `web/app` (S10)                                                                                        |
| 9        | 334-361     | `os.makedirs` of 5 directories                                                                         | stay in place (S1 only anchors the paths)                                                              |
| 10       | 559         | `[CONFIG]` log lines                                                                                   | with settings                                                                                          |
| 11       | 1379-1380   | `_apply_crash_limits()`, `_apply_new_limits()`                                                         | inside `tuning.py`, last, so they run when it is imported (S2)                                         |
| 12       | 1383+       | derived grid sizes and all frame buffers                                                               | state / core (after the guard, since sizes derive from validated values)                               |
| 13       | 1553-1554   | `telemetry.init_telemetry(SHUTDOWN_EVENT)`                                                             | stays in `server.py`, text unchanged (D15; it reads a file and logs, so `state.py` stays free of both) |
| 14       | 2168        | `init_ascii_tiles()`                                                                                   | the call stays in `server.py` (D24); the function lives in core/effects/ascii_matrix (S5)              |
| 15       | 4217        | `rebuild_effect_plan()`                                                                                | the call stays in `server.py` (D24); the function lives in core/pipeline (S5)                          |
| 16       | 4239        | `_check_effect_tables()`                                                                               | the call stays in `server.py` (D24); the function lives in core/pipeline (S5)                          |
| at start | 6340+       | CRT mask, telemetry summary, ledger check, previous fault, workers, Waitress, HealthMonitor, UnitCheck | server.start_backend_engine, unchanged order                                                           |

The source lines in this table are those of v1 and are kept for orientation. Every stage proposal contains its own before/after table with the real lines (3.5.1). Pure allocations may be created at a later position than before (S5 does this for the effect buffers) as long as the order of everything that logs, touches a file or starts a thread is unchanged; the proposal says which is which.

#### 3.5.1 Startup-order record (required in every stage proposal)

"Order is preserved" is never accepted as a statement. Each stage proposal contains:

1. **Before/after table** of every import-time and startup operation the stage touches or could reorder: operation, old position (server.py line), new position (module:line), and the import statement that triggers it. Positions are derived statically from the import graph in import-statement order (depth first), not from memory.
2. **Import-triggered operations are flagged** (an `import` that runs `setup_logging()`, the guard, `init_ascii_tiles()`, `rebuild_effect_plan()`, `init_telemetry`, `makedirs`, env reads). Each such import is placed at the exact position of the code it replaces, and the proposal says why that position is safe.
3. **Observed order on your side, before and after**: `python -X importtime -c "import server" 2> importtime_<stage>.txt` (import completion order of our modules) and the first lines of the boot log (`[LOG]`, `[CONFIG]`, `[LEDGER]`, worker starts). I compare the two orders and report differences; an unexpected difference blocks the stage.
4. The startup manifest of 3.6 (threads: name, target, daemon, arguments, start order).

The startup check lives at the bottom of `tuning.py` (it reads and writes the tunables through `globals()`, so it must share that namespace) and uses only the standard `logging` module, so it imports nothing of the app and no cycle is possible.

### 3.6 Startup manifest

Per stage the agent diffs a before/after table of every thread: name, target function, daemon flag, arguments, start order (worker list in `start_backend_engine`, plus the threads created elsewhere: per-capture storage thread, clean-upload and upload helper threads, `PowerAction`, the service-disable thread). A list of names alone is not accepted. Since F1 the list includes `NetworkStatusWorker` (target `network_status_worker`, daemon, no arguments, started last, after `UnitCheck`, deliberately not in `CRITICAL_WORKERS` so it can never restart the booth).

### 3.7 tuning.py vs settings.py

Rule (as built in S2): `tuning.py` = plain values you edit in the file: how the booth looks, feels, performs (effects, order, attachments, windows, thresholds, palettes, CRT, frame format, FPS governor, preview and JPEG quality, kiosk colours, receipt geometry); `config/settings.py` = whatever `.env` can set, plus deployment facts (incl. `PRINT_ALPHA/BETA`, receipt QR, countdown corner, flash duration, ImageKit, event, upload retry policy, serial ports, camera timeouts, feature switches, version); `config/env.py` = the `_cfg_number` helper. The guard only protects against crashes and logs every correction; no silent re-tuning.

## 4. server.py and the pygame_display facade (D4)

`server.py` holds the ordered imports with a comment per order dependency, `start_backend_engine` and its worker list, the standalone `__main__` (PC runs without the screen stay supported), and the facade. The facade is a module class that forwards reads **and writes** of `UI_FRAME_SEQ` and `DISPLAY_HEARTBEAT` to `state`. It exports an exact manifest of 38 names (36 direct and 2 `getattr`, counted by AST on 26 Nov; always re-derived) grouped as: constants, in-place buffers, locks/dicts/events, rebound values, display-written values, functions, startup functions, `getattr` names. The agent tests the mechanism in isolation in the sandbox (assign through the facade, read from `state`), and you run a short check on the booth after each stage: every manifest name resolves, and a write through the facade is visible in `state`. The facade is not removed in this project. Since S5 the two display functions `get_knob_labels` and `get_knob_failures` are re-exported from `core.pipeline` by import (identity-checked); the manifest is derived by AST from `pygame_display.py` itself (direct `server.NAME` accesses and `getattr(server, "...")` lookups), never typed.

## 5. Live-feed switch (S11, the only new behaviour)

- `state.FEED_ENABLED`, default ON at every boot, not persisted. Button on control.html; state read from `/state` (new field `feed_enabled`); confirmation dialog when switching OFF.
- **Disable:** the generator loop in `generate_frames` gets an explicit exit when the flag is off. The existing `finally` blocks then run: the viewer count is decremented and `STREAM_SEMAPHORE` is released, so the Waitress thread is actually freed (a 503 only for new requests would not do that). Existing viewers end within one frame interval.
- **No stale frame:** on disable the shared JPEG buffer is replaced by an empty one (the generator already waits on an empty buffer), so after re-enabling the first frame a browser receives is freshly encoded.
- **Encode:** while OFF the loop skips the preview scale and JPEG encode including the idle encode. The pygame path (`UI_DISPLAY_BUFFER`) is not touched.
- **index.html:** when `feed_enabled` is false it shows "LIVE PREVIEW OFF" and stops reconnecting; it reconnects when the flag turns true.
- Concurrency: the flag is a single assignment; last request wins. Checked on the booth by toggling quickly and by switching with 0, 1, 2 viewers connected, one of them mid-stream.
- Log line per switch with the caller's IP.

## 6. The effects ledger (E1): one settings table in `tuning.py` (decision S1b, 26 Nov 2026)

**STATUS: E1 ACCEPTED 1 Dec 2026.** Built as described below: `EFFECT_SETTINGS` replaced five tables, effect code is loaded by name in alphabetical module order, `core/effects/_template.py` and `tools/proof.py effects` exist, `effect_plan()` exists. `ledger --tables` and `docs/baseline/ledger_tables_before.json` were removed in Task 0f (6 Dec 2026). The Pi's `-X importtime` record (T2) cannot see `importlib` loads, so for E1 the load order was proved with `sys.modules` (Task 0f fixes the tool).

### 6.1 The problem, measured on the code of 26 Nov 2026

Adding or changing an effect today means about **12 edits in 3 files**: the effect file; in `core/pipeline.py` one import, one entry in `_ACTING`, one in `EFFECT_HANDLERS` (plus two hard-coded names: `posterize` takes a third argument, `_ascii_is_active` looks for `ascii_matrix`); in `tuning.py` seven tables (`EFFECT_ORDER`, `KNOB_ATTACHMENTS`, `EFFECT_KNOB_WINDOW`, `EFFECT_COST_WEIGHT`, `EFFECT_SKIP_DURING_WARMUP`, `EFFECT_LABELS`, `EFFECT_STATS_NAME`), the effect's own constants, its `*_ACTIVE_ABOVE` and its guard rows. The danger is **silent failure**: forget `KNOB_ATTACHMENTS` and the effect is never used and nothing complains.
Facts: only `core/pipeline.py` really uses the seven tables (`server.py` imports the names, lines about 298 to 311, but never uses them; `telemetry.py` and `pygame_display.py` do not). `tuning.py` must not import `core/` (the effects import `tuning.py`: a loop), so `tuning.py` can hold only names and numbers, never functions.

### 6.2 Decision (D42, S1b: chosen 26 Nov after S1 was compared)

- **`EFFECT_ORDER` and `KNOB_ATTACHMENTS` stay exactly as they are** (the processing order, and the grouped "what is on knob N" view; the first effect in a knob's list is its primary, shown name).
- **One new table, `EFFECT_SETTINGS`, replaces five tables**: `EFFECT_KNOB_WINDOW`, `EFFECT_COST_WEIGHT`, `EFFECT_SKIP_DURING_WARMUP`, `EFFECT_LABELS`, `EFFECT_STATS_NAME`. One row per effect with everything else about it. Row order does not matter.
- **The booth finds each effect's code by name.** For `fisheye` it loads `core/effects/fisheye.py` and takes `apply_fisheye` and `_acts_fisheye`. All 17 current effects follow this naming (checked from the imports of `pipeline.py` on 26 Nov). So `pipeline.py` has no import lines and no `_ACTING` / `EFFECT_HANDLERS` tables.
- Adding an effect = **2 files**: the new `core/effects/<name>.py`, and in `tuning.py` its constants, its name in `EFFECT_ORDER`, its name on a knob, and its settings row.
- **Known limit, kept on purpose:** the two hard-coded names in `pipeline.py` (`posterize` gets the ASCII state; `_ascii_is_active` looks for `ascii_matrix`) stay as they are. A new effect that needs the ASCII state would need a pipeline edit (rare). It can become a settings column later.
- Rejected: S1 (one table in processing order with knob and rank columns: scatters the knob view and needs a rank to keep right); a descriptor in every effect file plus a registry file; everything inside the effect file. The last can still be done later, effect by effect.

### 6.3 The settings table (generated by script from `tuning.py` of 26 Nov; round-trip checked)

Columns: **name** (key and module name), **window** (part of the knob travel where the effect works; `(0.0, 1.0)` = all; inside it the effect sees 0 to 1023), **cost** (6.5a), **skip warm-up** (6.5), **label** (name on the knob panel), **stats name** (stored in statistics and with every capture; **never rename**; pixellation keeps `pixel_damage`).

```
# name                window        cost  skip   label               stats name
("scanline_ridge", (0.0, 1.0), 0.21, True, "Scanline Ridge", "scanline_ridge"),
("pixellation", (0.0, 1.0), 0.07, False, "Pixel Damage", "pixel_damage"),
("vertical_roll", (0.9, 1.0), 0.02, False, "Vertical Roll", "vertical_roll"),
("signal_drift", (0.0, 0.8), 0.07, False, "Signal Drift", "signal_drift"),
("fisheye", (0.7, 1.0), 0.08, False, "Fisheye", "fisheye"),
("contour_ripple", (0.8, 1.0), 0.10, True, "Contour Ripple", "contour_ripple"),
("melt", (0.35, 1.0), 0.20, True, "Data Melt", "melt"),
("data_mosh", (0.2, 1.0), 0.15, True, "Data Corruption", "data_mosh"),
("packet_corruption", (0.1, 1.0), 0.00, False, "Packet Corruption", "packet_corruption"),
("block_shuffle", (0.7, 1.0), 0.06, False, "Block Shuffle", "block_shuffle"),
("jpeg_crush", (0.0, 1.0), 0.10, True, "JPEG Crush", "jpeg_crush"),
("ascii_matrix", (0.0, 1.0), 0.10, True, "ASCII Matrix", "ascii_matrix"),
("bitwise_databend", (0.9, 1.0), 0.05, True, "Bitwise Databend", "bitwise_databend"),
("posterize", (0.0, 1.0), 0.15, True, "Posterize", "posterize"),
("chroma_bleed", (0.5, 1.0), 0.06, True, "Chroma Bleed", "chroma_bleed"),
("chroma_shift", (0.2, 1.0), 0.05, False, "Chroma Shift", "chroma_shift"),
("slice_glitch", (0.0, 1.0), 0.02, False, "Slice Glitch", "slice_glitch"),
```

The window of the four effects that had no entry (`scanline_ridge`, `jpeg_crush`, `ascii_matrix`, `posterize`) is written explicitly as `(0.0, 1.0)`, which behaves exactly like "no entry". The table has a header comment and `# fmt: off` / `# fmt: on` around it so a formatter does not reflow it. A row with the wrong length is reported and ignored, never a crash. `EFFECT_ORDER` and `KNOB_ATTACHMENTS` are not touched at all (byte-identical in the diff).

### 6.4 How you do each job after E1 (all in `tuning.py`)

| You want to                            | Do this                                                                                                                                                                                                                                                                                          |
| -------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| **Change the processing order**        | move the name in `EFFECT_ORDER` (later = on top; the CRT overlay always runs last)                                                                                                                                                                                                               |
| **Change the knob window**             | edit the window in the effect's settings row                                                                                                                                                                                                                                                     |
| **Attach several effects to one knob** | put their names in that knob's list in `KNOB_ATTACHMENTS`; each keeps its own window and cost                                                                                                                                                                                                    |
| **Choose which name the knob shows**   | put that effect first in the knob's list                                                                                                                                                                                                                                                         |
| **Move an effect to another knob**     | move its name between the lists                                                                                                                                                                                                                                                                  |
| **Take an effect off the knobs**       | remove its name from the lists; it stays in `EFFECT_ORDER` and costs nothing (like `jpeg_crush` today)                                                                                                                                                                                           |
| **Change cost, warm-up, label**        | edit the settings row                                                                                                                                                                                                                                                                            |
| **Add a new effect**                   | (1) create `core/effects/<name>.py` with `_acts_<name>(raw_knob)` and `apply_<name>(raw_knob, current_time)`; (2) in `tuning.py`: its constants block (with `*_ACTIVE_ABOVE` and guard rows), its name in `EFFECT_ORDER`, its name on a knob, its settings row; (3) run `tools/proof.py effects` |
| **Remove an effect**                   | delete its name from the lists and its settings row (and the file when sure); the checker lists leftover constants and guard rows                                                                                                                                                                |

Mistakes are loud (a `[CONFIG]` line naming the effect): a name in `EFFECT_ORDER` without a settings row; a settings row not in `EFFECT_ORDER`; a duplicate name or stats name; a window that is not `0 <= low < high <= 1`; a knob outside 0 to 5; a name with no matching file or function; a file in `core/effects/` that is in no list. As today, an effect with a problem is left out and the booth keeps running.

### 6.5 What "skip warm-up" really means

- `core/pipeline.py` keeps one counter for the whole booth, `WARMUP_COUNTER`, starting at 0 at boot. Every processed frame adds 1 until it reaches `WARMUP_FRAMES = 10`. It is never reset (not at a capture, not when a knob moves).
- While it is below 10, every effect whose row says `True` is **not run at all**, even if its knob is up; all other effects run normally. From frame 10 on the mark does nothing.
- In practice it matters only if a knob is already raised in about the first second after boot (10 frames at 10 to 15 frames per second).
- Marked today: `data_mosh`, `scanline_ridge`, `contour_ripple`, `melt`, `jpeg_crush`, `ascii_matrix`, `bitwise_databend`, `posterize`, `chroma_bleed`.
- **Why** is not written in the code. My reading: keep the first frames of a fresh boot light. The 22 Nov test found the first call of each effect costs about the same as later calls on synthetic frames, so the benefit is unproven. It is kept exactly as it is. For a new effect: default `False`; `True` only if it is heavy or its first frames are clearly slower.
- **A trap for E1:** the pixel digest does not see it (its first 10 frames have all knobs at 0), so E1 has its own warm-up test (gate 6).

### 6.5a What "cost" means (and what the numbers are today)

- Every frame, `compute_effect_intensity(knobs)` adds up, over the effects that are on a knob, `cost x n(knob value after its window)` and clamps the result to 0 to 1. (`n` is the knob helper in `core/scale.py`, which turns the 0 to 1023 travel into a 0 to 1 share; it was not among the files used for this plan, so any dead zone it has is not described here.) An effect on no knob (jpeg_crush) adds nothing.
- That one number, "effect cost", decides: the **frame rate of the loop** (`GOVERNOR_STEPS = ((0.75, 10), (0.55, 12))`: at 0.55 or more the loop runs at 12 frames per second, at 0.75 or more at 10, otherwise up to `CAMERA_FPS = 15`), the **preview JPEG quality** (65 falling to 35), and from 0.55 the **preview is scaled down**. It never changes the saved photo.
- Total of today's costs: **1.49** for all 17 rows; **1.39** for the 16 that are on a knob (without `jpeg_crush` 0.10). Per knob: 0: 0.10; 1: 0.27; 2: 0.15; 3: 0.21; 4: 0.42; 5: 0.24. With all six knobs at the maximum the sum is 1.39, clamped to **1.00**, which is above 0.75, so the loop is held at 10 frames per second. The sum reaches 0.55 and 0.75 long before all knobs are at the maximum.
- The comment in `tuning.py` says the weights are "mostly guess work". Against the 22 Nov timings (ms at max): `melt` 0.20 and `scanline_ridge` 0.21 are the biggest in both; but `data_mosh` has 0.15 for 0.22 ms, `chroma_bleed` 0.06 for 7.05 ms, `fisheye` 0.08 for 8.01 ms, `packet_corruption` 0.00 for 1.36 ms. **Decision D62 (30 Nov 2026): method A**, cost proportional to the measured milliseconds at maximum, summing to 1.0 over the 16 effects on knobs (details in 7a, CostRecal). The pixel digest stays equal; the **ledger digest changes on purpose** because `compute_effect_intensity` is part of the L0 block, and the new value is recorded with `ref --update CostRecal --allow-failed` (Task 0f). E1 copied the old numbers unchanged.

### 6.6 Coverage: every effect-related item of today, and where it goes

| Today                                                                                                                                 | After E1                                                                                                                                                                                                                                               |
| ------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| `EFFECT_ORDER`, `KNOB_ATTACHMENTS` (knob, primary, secondary order, the `NOT HOOKED` note)                                            | **unchanged**                                                                                                                                                                                                                                          |
| `EFFECT_KNOB_WINDOW` (13 entries; 4 effects implicitly "all")                                                                         | settings table, window (all 17 explicit)                                                                                                                                                                                                               |
| `EFFECT_COST_WEIGHT`, `EFFECT_SKIP_DURING_WARMUP`, `EFFECT_LABELS`, `EFFECT_STATS_NAME`                                               | settings table: cost, skip warm-up, label, stats name                                                                                                                                                                                                  |
| `_ACTING` and `EFFECT_HANDLERS` in `pipeline.py`, the 17 import lines                                                                 | found by name (`apply_<name>`, `_acts_<name>`); effect modules imported in today's order so boot logs stay identical                                                                                                                                   |
| posterize's third argument and `_ascii_is_active` hard-coded names                                                                    | **unchanged** (known limit, 6.2)                                                                                                                                                                                                                       |
| `*_ACTIVE_ABOVE`, `SLICE_ACTIVE_FROM_KNOB`, every effect constant                                                                     | **unchanged** in `tuning.py`                                                                                                                                                                                                                           |
| Startup guard (`_CRASH_LIMITS` 58 rows, `_CRASH_LIMITS_MAX` 8 rows, `_FEATURE_LIMITS` 14 rows, `_disable_effect`, `DISABLED_EFFECTS`) | **unchanged**; the checker verifies its effect names exist in `EFFECT_ORDER` **or are the overlay names `crt` / `moire_overlay`** (the guard has rows for `moire_overlay`, found on 26 Nov)                                                            |
| `KNOB_EMPTY_LABEL`, `EFFECT_STATS_MIN_KNOB` (11)                                                                                      | unchanged                                                                                                                                                                                                                                              |
| CRT overlay (always last) and moire overlay (inactive)                                                                                | unchanged, called from `pipeline.py` as today                                                                                                                                                                                                          |
| `_check_effect_tables`, `rebuild_effect_plan` and the public functions                                                                | same names, same place in the startup order; now validate the lists and the settings table                                                                                                                                                             |
| `server.py` import block: it imports 7 table names and uses none                                                                      | the 5 names that no longer exist (`EFFECT_COST_WEIGHT`, `EFFECT_KNOB_WINDOW`, `EFFECT_LABELS`, `EFFECT_SKIP_DURING_WARMUP`, `EFFECT_STATS_NAME`) are removed (D43); `EFFECT_ORDER` and `KNOB_ATTACHMENTS` stay, so nothing else in `server.py` changes |
| the 17 effect files                                                                                                                   | **not touched**                                                                                                                                                                                                                                        |

### 6.7 E1 scope and gates (the stage brief is made from this)

**Files changed:** `tuning.py` (five tables replaced by `EFFECT_SETTINGS`), `core/pipeline.py` (built from the lists and the settings table; no import lines, no `_ACTING`/`EFFECT_HANDLERS`), `server.py` (5 names removed from the import block), new `tools/proof.py effects`, new `core/effects/_template.py` (a working minimal effect with comments: the starting point for every new effect; the checker ignores files whose name starts with `_`), a new public accessor `effect_plan()` in `core/pipeline.py` (same 5-tuples as `_EFFECT_PLAN`, which stays), the timing script switched to `effect_plan()`; the plan and `AGENTS.md` suggestions go into the report (6.9). **Not changed:** any effect file, `EFFECT_ORDER`, `KNOB_ATTACHMENTS`, the guard, the overlays, the baseline scripts. **`docs/baseline/ledger_tables_before.json` is kept in E1** (decided 29 Nov: the agent found that `tools/baseline.py ledger --tables` still reads the five legacy tables, so it becomes **pre-E1-only** and `baseline.py` stays unchanged in E1). Both the `--tables` subcommand and the snapshot file are removed later in **Task 0f** (below). E1 uses the snapshot for gate 7.

**Public names that keep working:** `rebuild_effect_plan`, `_check_effect_tables`, `get_knob_labels`, `get_knob_failures`, `get_active_effects`, `get_wiring_label`, `compute_effect_intensity`, `apply_glitch_pipeline`, `acting`, `_ascii_is_active`, `_windowed_raw`, `_EFFECT_PLAN` (same 5-tuple shape, so the baseline scripts run unchanged), `WARMUP_FRAMES`, `WARMUP_COUNTER`.

**Gates (all required; "everything works as intended" is proved, not claimed):**

1. Pixel digest: Pi `26e04a98e011eb3979c89bfd`; sandbox before = after (P3).
2. `get_knob_labels()` = `['ASCII Matrix', 'Signal Drift', 'Posterize', 'Scanline Ridge', 'Pixel Damage', 'Chroma Shift']`; `get_knob_failures()` unchanged.
3. `get_wiring_label()` identical string.
4. Every stats name identical; `get_active_effects()` identical for the 11 digest scenes.
5. `compute_effect_intensity()` identical for the 11 scenes.
6. **Warm-up test:** fresh process, all knobs 1023 for the first 12 frames: the digest of those 12 frames identical before and after.
7. `EFFECT_ORDER` and `KNOB_ATTACHMENTS` byte-identical in the diff; the five old tables rebuilt from `EFFECT_SETTINGS` are identical to the originals (script output shown).
8. Import order and boot-log lines identical (startup-order record, 3.5.1); no `[CONFIG]` warning; `disabled effects: []`.
9. Timing within 12.5; live reading within D27.
10. Negative tests (sandbox): each mistake listed in 6.4 gives a `[CONFIG]` line naming it and the booth still starts. Kept from today: a broken effect file still stops the boot loudly; an out-of-range tuning value switches the effect off through the guard.
11. Static proof (section 7): effect files byte-identical (AST); the lookup by name is a dynamic lookup, so the agent lists every `importlib`/`getattr` and shows each of the 17 resolving.
12. **L0 equivalence block** (7b, taken in Task 0 on the current `dev`): identical output after E1, in the sandbox and on the Pi.
13. **Dummy-effect test** (sandbox, then Pi): following only 6.4 and `_template.py`, add a throw-away effect (file, constants, name in `EFFECT_ORDER`, a knob, a settings row): it appears on the knob and in the plan; remove its entries: it is gone and the L0 block is identical to the reference again.
14. **Broken-effect test** (sandbox): a syntax error in an effect file stops the boot with one clear error naming the file (today's behaviour, kept; it changes only if E2 is approved); a missing function, a bad table row and a bad tunable value each give a `[CONFIG]` line naming the effect and the booth starts.
15. **Fresh-agent dry run:** an agent that has never seen the project gets only `AGENTS.md` Part B, plan 6.4 and `_template.py` and is asked to add a dummy effect; the owner reads where it got stuck and the text is fixed before E1 is accepted.

**`tools/proof.py effects`** (sandbox, no Pi): the checks of 6.4, the guard-name check over all three guard tables, a file in `core/effects/` whose name starts with `_` is ignored, a smoke call of every `apply` at knob 0, 512 and 1023 on a synthetic frame, `acts` false at 0, the forbidden-import check of Part B.3.

### 6.8 After E1: the instructions that replace today's

6.4 is the master text (the E1 agent suggests the final wording in its report; you apply it to the plan and to `AGENTS.md`).

### 6.9 Guide: updating this plan after E1 (the agent lists these changes in its report; you apply them)

| Place in this plan                                             | Update                                                                             | Take the facts from              |
| -------------------------------------------------------------- | ---------------------------------------------------------------------------------- | -------------------------------- |
| Section 6                                                      | replace 6.1 to 6.7 by the built result (final table format, real wording of 6.4)   | accepted E1 code                 |
| Section 2, bullet about `_check_effect_tables` and `globals()` | now validates the lists and the settings table; say what it still reads by name    | `core/pipeline.py`               |
| Section 3.1 layout                                             | `tools/proof.py effects` is real                                                   | file tree                        |
| Section 3.7                                                    | five effect tables are now `EFFECT_SETTINGS`, say so                               |                                  |
| Section 7 stage table, 8 decisions, 8a progress                | E1 accepted; D42 to D45 final; hashes and line counts                              |                                  |
| Section 12.2 and 12.6                                          | reference values unchanged; scripts' dependencies unchanged                        |                                  |
| Section 13 and `AGENTS.md` Part B                              | interim checklist B.2 deleted; B.1 replaced by 6.4                                 | the agent only suggests the text |
| Section 14                                                     | the effects chapter of the architecture document                                   |                                  |
| Remove                                                         | "three registration places" (old 6.1), "new effects after S5: see 6.1" (section 9) |                                  |

### 6.10 E2: failure isolation (D50, scope D63)

**Scope (D63, option 2, 30 Nov 2026):** the table effects **and also `ascii_matrix`, `crt` and `moire_overlay`**, which are loaded outside the table: `server.py` imports `ascii_matrix` (about line 479, plus the `init_ascii_tiles()` call at about line 1072) and `crt` (about line 1480), and `core/pipeline.py` calls the CRT and moire overlays. Edits are in `core/pipeline.py` **and** `server.py`; the start-up order record must stay unchanged, and the proposal must say what the screen and the knob show if ASCII or CRT is missing.
What it changes: An exception while importing a table effect, `ascii_matrix`, `crt` or `moire_overlay` no longer stops booth startup. The affected table effect is disabled and left out of the effect plan; the ASCII, CRT or moire visual is absent if its module fails. One `[CONFIG]` line per failed effect names the exception and the actual failing file and line. The existing knob failure mark remains for table effects; CRT and moire have no knob row. Import-time `Exception`s are caught only around effect-module imports; E2 adds no run-time guard around frame processing, and a module that imports but lacks required functions stays covered by the existing validation. The implementation changes `core/pipeline.py` and `server.py`; the E1 broken-effect gate now expects isolation. Risk to watch: a skipped effect must be visible in the log and, for knob-attached effects, on its knob failure mark. **Timing (D50, 27 Nov): right after the cost re-calibration, accepted before S6 starts.** It follows the normal two phases (proposal, `APPROVED`, implementation). **STATUS 7 Dec 2026: E2 implemented and on `dev`; Pi offline checks PASS (T1, T2, T4, T11); acceptance waits for your T8.**

---

## 7. Stage plan (strict leaf-first; updated 9 Dec)

| Stage                                                                                  | Content                                                                                                                                                                                                                                                                                                                      | Why this position                                                                     | Extra gate                                                                                                                                                             |
| -------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| S1 Foundation                                                                          | skeleton (`config/`, `ops/`), `config/paths.py` (ROOT, `.env`, every directory and file path, absolute, no symlink resolving), `ops/logging_setup.py` (whole logging block, names unchanged), logger naming rule, ledger startup scan anchored                                                                               | leaf                                                                                  | log files, pruning, terminal echo, startup-order record, captures symlink still works                                                                                  |
| S2 Config                                                                              | `config/env.py`, `config/settings.py`, `tuning.py` (startup check inside)                                                                                                                                                                                                                                                    | pure data                                                                             | value-by-value comparison; an out-of-range value on the PC: effect disabled, booth alive                                                                               |
| S3 State (accepted 13 Nov)                                                             | `state.py`; convert the 16 shared names in place; facade; identity assertions                                                                                                                                                                                                                                                | prerequisite of every move                                                            | rebinding table re-checked; facade wiring check (the live heartbeat signal did not exist yet and came with S4b); 15 min run                                            |
| S4 Leaf helpers (accepted 14 Nov)                                                      | `ops/fsutil.py` (3 functions), `ops/notice.py` (3 session-notice functions, names unchanged; `current_notice` stays until S7); S4b: heartbeat ages in `/api/health`                                                                                                                                                          | removes the upward edges                                                              | notices still show on screen and web; heartbeats visible in `/api/health`                                                                                              |
| S5 Core (accepted 15 Nov)                                                              | effects, pipeline, palettes, CRT, `core/scale.py`, `_acts_*` with their effects, `initialize_crt_mask`                                                                                                                                                                                                                       | no upward deps (measured: none)                                                       | Pi pixel digest before/after identical; FPS (via `frame_id`, one preview page), RSS, CPU temperature before/after within the D27 thresholds; knobs at max for a minute |
| **Checkpoint A**                                                                       | config, state, ops (three files) and core are out; `server.py` is 4,204 lines after S5. Full functional checklist. Before S6 we discuss, as you asked, whether any optimization, improvement or change of this plan is wanted (agenda in section 10). Decide together: continue, or stop here and keep the rest in server.py |                                                                                       |                                                                                                                                                                        |
| **F2 Job switches (done, accepted 26 Nov)** (own batch, after Checkpoint A, before S6) | print and upload on/off switches with screen relay, `control.html` card, remembered state (B12; proposal `F2_proposal.md`)                                                                                                                                                                                                   | separates the two jobs for later device branches; gates move unchanged with S8 and S9 | full print/upload matrix with each switch OFF and ON                                                                                                                   |
| **F3 Restart fix (done, accepted 26 Nov)** (B3)                                        | `systemctl restart` must bring the booth back: `_restart_pending()` skips the login-prompt start while systemd restarts the booth                                                                                                                                                                                            | needed by every later test procedure                                                  | restart three times, stop still gives the login prompt                                                                                                                 |
| **Task 0**                                                                             | tools, `docs/`, baseline scripts as files, sandbox digest (7a, section 12)                                                                                                                                                                                                                                                   | every stage needs them                                                                | `server.py` hash matches; sandbox imports `server`                                                                                                                     |
| **E1 Effects ledger**                                                                  | section 6 (S1b): one settings table `EFFECT_SETTINGS` in `tuning.py` replaces five tables; `EFFECT_ORDER` and `KNOB_ATTACHMENTS` unchanged; code found by name; checker; effect files untouched                                                                                                                              | before any more effect work and before S6                                             | digest unchanged, labels, wiring label and stats names identical (6.7)                                                                                                 |
| **Task 0f**                                                                            | tool fixes: T2 load order from `sys.modules`, ignore the capture count, T6 medians and "no reference" instead of PASS, `ref --update <ID> --allow-failed`, remove `ledger --tables` and its JSON                                                                                                                             | needed before any change that moves the ledger digest on purpose                      | the two tool files still work, references reproduce                                                                                                                    |
| **CostRecal**                                                                          | new `cost` values from measured milliseconds (method A, D62)                                                                                                                                                                                                                                                                 | the governor weights were guesses; E1 timings give real numbers                       | pixel digest equal; ledger digest changes on purpose; FPS at idle, half, max                                                                                           |
| **E2**                                                                                 | failure isolation incl. `ascii_matrix`, `crt`, `moire_overlay` (D50, D63)                                                                                                                                                                                                                                                    | a broken effect file must not stop an event                                           | sandbox negative tests; start-up record unchanged                                                                                                                      |
| **OPT1**                                                                               | effects optimization phase 1 (A1, A3, A4), pixel-identical                                                                                                                                                                                                                                                                   | first safe step of the optimization series                                            | **done 8 Dec** (digest equal, timing -3.3 ms effects sum)                                                                                                              |
| **ENV1**                                                                               | one OpenCV and one pygame on the Pi                                                                                                                                                                                                                                                                                          | duplicated packages share folders; references assume the ones in use                  | **done 8 Dec** (digest identical; owner waiver T5)                                                                                                                     |
| **Task 0h**                                                                            | tools for the v5 workflow (7a)                                                                                                                                                                                                                                                                                               | the stage file becomes the single record                                              | sandbox tests, then one Pi dry run                                                                                                                                     |
| **PERF-E6 / DISP0**                                                                    | display tick experiment on the Pi, display inventory                                                                                                                                                                                                                                                                         | the display thread uses about one core (section 16)                                   | owner, no commits                                                                                                                                                      |
| S6 Hardware + sysinfo                                                                  | `camera.py` (with `camera_is_fresh`), `knobs.py` (existing functions only), `sysinfo.py` (also takes `network_status_worker` and `_probe_upload_host` from F1; the thread start stays in `server.py`)                                                                                                                        | frame_loop and ops need them                                                          | camera and serial unplug/replug                                                                                                                                        |
| S7 Ops (accepted 15 Dec)                                                               | shutdown, health, power (plus `current_notice` + `MSG_CAMERA` in `ops/notice.py`, 3 shutdown names in `state.py`)                                                                                                                                                                                                          | needs camera, notice, fsutil                                                          | **done 15 Dec** (clean restart, one real reboot, shutdown during idle, 7/7 manual checks PASS; T2 load-order waiver)                                                     |
| S8 Booth lower (accepted 17 Dec)                                                       | event, session, uploads (ledger, imagekit, workers, idle sync)                                                                                                                                                                                                                                                               | needs ops, state                                                                      | **done 17 Dec** (Mac sandbox & Pi offline T1/T2/T4/T11 PASS; static proofs & T7/T9 PASS; Pi manual checks 1–9 OK)                                                     |
| **Checkpoint B**                                                                       | everything but capture/print/loop/web is out. Decide again                                                                                                                                                                                                                                                                   |                                                                                       |                                                                                                                                                                        |
| S9 Booth upper                                                                         | capture, receipt, printing, frame_loop (moved whole, serial connect and CameraThread creation untouched)                                                                                                                                                                                                                     | everything it calls is already below                                                  | capture-to-print time ("printed in X s") before/after; print retry; shutdown during capture, print and upload                                                          |
| S10 Web                                                                                | Flask app with explicit template/static folders and `/static` URL, 5 blueprints, identical URLs (`send_from_directory` keeps working because S1 made the directories absolute)                                                                                                                                               | highest fan-in                                                                        | every page and every route clicked through, `/saved/` and `/captures/` files in particular                                                                             |
| S11 Live-feed switch                                                                   | section 5                                                                                                                                                                                                                                                                                                                    | after the move, so it is written once                                                 | section 5 tests                                                                                                                                                        |

Each stage: you tag `pre-S<n>`; the **agent** changes the files in your working copy (it never runs git) and delivers the report with the move manifest (name, old line, new file) and the static proof (13.3); the chat reviews it; you test on the Pi; you write "accepted". Stage notes per stage: 7a.

### Static proof per stage (done by the agent in the sandbox with the subcommands of `tools/proof.py`, built once in Task 0)

1. AST identity of every moved definition.
2. Undefined-name check of every new module (pyflakes-style): proves that every global a moved function uses is imported where it now lives.
3. Free-name report: for each moved function, each global it references and the import it now resolves through. This closes the gap that AST identity alone cannot see.
4. No rebound name imported by value (against the rebinding table).
5. Layering greps from 3.4; startup manifest diff from 3.6.
6. Dynamic lookups: every `globals()`, `getattr`, `eval` and string-keyed lookup in the moved code is listed and shown to resolve in its new module (S5 found one).
7. Every rebound private global is used in exactly one new file, or lives in `state.py`.
8. Diff statistics and counts are produced by script over the exact files and cross-checked; manifests are derived by AST.

### On the booth (existing signals only, no hooks added to the code)

- Four levels: `py_compile`, import with the booth's venv, initialization (the backend started on the PC without hardware), runtime.
- Common checklist: sweep every knob, one full capture/print/upload, all knobs at max for a minute, 10 to 15 minute run, clean restart, same `[CONFIG]` boot lines.
- Baseline tests of section 12 (T1 to T10; which when: 12.4). Numbers recorded at S5 and S9 (the hot path) from signals that already exist: FPS from `frame_id` and `last_frame_time` in `/state` with exactly one preview page open (the governor has no signal of its own), `/api/health` including the heartbeat ages, RSS and CPU temperature from `/state`, and the "printed in X s" log value. Timers inside the frame loop would be hooks, so they are not added; a permanent `loop_fps` is backlog item B7.
- Full functional matrix at Checkpoint A, Checkpoint B and the end: every effect alone and combined, knobs min/max, invalid tuning value, camera and serial unplug, network off/on, upload retry and unresolved recovery, print failure/retry, delete, gallery reprint, QR, shutdown during capture/print/upload, multiple browser viewers, PC standalone run.

### Rollback (every stage)

`git checkout pre-S<n>` or revert the stage commit, then `sudo systemctl restart glitchbooth`. The unit file is not part of the split stages; it changes only with the owner's approval.

### 7a. Stage notes for the agents (what each stage must watch; the stage brief of 13.2 is made from this)

Common to every stage: `server.py` imports about 200 names from `tuning` and the display reads 38 names from `server` (silent couplings, checked by T1 and T7); **proposal first (13.1), implementation only after `APPROVED <ID>`**; you tag `pre-S<n>`; the agent works in your working copy and never runs git; T1 to T4 and T7 to T9 in the sandbox; T3 outputs in the report; the Pi tests of 12.3 and the stage's own checklist are yours. The effects are not touched, so **T4 must be equal**.

| Stage                                                           | Contents and the traps to watch                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                               | Pi tests (yours)                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                             |
| --------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------- |
| **Task 0** (before E1)                                          | (1) Verify the real state: the hashes of 26 Nov (section 0); `git status` clean (read-only). (2) `tools/baseline.py` with subcommands `digest`, `timing`, `live` (the three scripts of the old Appendix B, logic unchanged) and `ledger` / `ledger --tables` / `ledger --warmup` (the L0 block, 7b). (3) `tools/proof.py` with the proof subcommands (AST identity, undefined names, free names, rebinding, layering, dynamic lookups, start-up manifest, facade manifest, diff statistics). (4) Confirm `import server` works in the sandbox and take the **sandbox references** (digest and L0 values). (5) `docs/PLAN.md` and `docs/BASELINE.md`. No change to booth code. **Two tool files only: a stage extends them, it never adds a test file of its own (D54).** _(Task 0b added `pi-check` and `ref`; Task 0c fixed `--before` and the scratch copy; Task 0d adds four static checks to `tools/proof.py`.)_                                                                                                                                                                                                                                                                                                          | start-up record BEFORE (12.3a), L0 on the Pi, Measurement A (12.8)                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                           |
| **E1**                                                          | Section 6.7 (table 6.3, jobs 6.4, cost 6.5a, coverage 6.6).                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                   | knob sweep, one capture/print/upload, T5, T6                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                 |
| **Task 0f** (phase 1 of the combined session, go-ahead)         | Files: `tools/baseline.py`, `tools/proof.py` only if needed, `docs/BASELINE.md`, `docs/stages/Task0.md` (append), delete `docs/baseline/ledger_tables_before.json`. (1) T2 order from `sys.modules` (modules with `__file__` under the repo root, not `.venv`), also in the `--before` snapshot; an old snapshot without it is skipped with a note, not FAIL. (2) Normalise "Restored N historical captures" to `<COUNT>` in the boot-log compare. (3) `pi-check --live`: optional `--runs N`, compare the **median** against the reference for max and idle (FPS >= 90 %, RSS <= +10 MB, temperature <= +3 C); **a null reference is reported as "no reference", never PASS**. (4) `pi-check` also saves its result file when a test fails (`passed: false`); `ref --update <ID> --allow-failed` uses it, still with the full diff, the null protection and `yes`; also with `--sandbox`. (5) Remove `ledger --tables`. Tests on throwaway copies only.                                                                                                                                                                                                                                                                      | none (sandbox), then the owner commits it                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                    |
| **CostRecal** (phases 2 and 3 of the combined session)          | **Method A (D62):** new `cost` = the effect's median milliseconds at maximum / the sum of the medians of the 16 effects on knobs; inputs = the Pi timing runs listed in the proposal (reference of 22 Nov plus the E1 sessions); `jpeg_crush` (not on a knob, no timing) keeps 0.10; decimals decided in the proposal (3 recommended so the sum is 1.000). Only the `cost` column of `EFFECT_SETTINGS` changes. Preview of the result (agent recomputes): melt 0.21, scanline_ridge 0.17, posterize 0.11, fisheye 0.11, ascii_matrix 0.10, chroma_bleed 0.09, contour_ripple 0.07, bitwise_databend 0.04, chroma_shift 0.03, packet_corruption 0.02, signal_drift 0.02, pixellation 0.01, the rest near 0. **The proposal must show:** old and new weights; who reads `compute_effect_intensity` (grep); old against new intensity and the resulting speed step (`GOVERNOR_STEPS`) for about 8 knob scenes; what the owner will notice (the old weights summed to 1.39 and were capped at 1.0, the new ones sum to 1.00, so the 12 and 10 fps steps are reached later). Not in scope: changing `GOVERNOR_STEPS` (separate decision); profiling why real FPS at maximum is about 5.5 (after the split).                        | BEFORE and AFTER `pi-check CostRecal`: T4 PASS, T11 FAIL by design (ledger digest) then `ref --update CostRecal --allow-failed`; live FPS at idle, half, max (median of 3); knob sweep, one capture                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                          |
| **E2**                                                          | Section 6.10 (scope incl. `ascii_matrix`, `crt`, `moire_overlay`).                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                            | sandbox negative tests, start-up record unchanged, normal Pi checks                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                          |
| **Diag0** (owner, Pi, no code, D66)                             | Service running, one preview tab, all six knobs at maximum, wait 10 s: (E-1) `top -H` second snapshot at max and at idle; (E-2) `vcgencmd get_throttled`, `measure_clock arm`, `measure_temp` three times while at max, and the kernel log for under-voltage; (E-3) whole-system `top`; (E-7) frames served at `/video_feed` over 60 s against `frame_id` of `/state`. Output into section 7 of the stage file (never into separate `.txt` files). **Not possible yet:** the "preview closed" variant (E-4a), because `frame_id` only counts while a preview is open (B8); it needs the loop counter of B7 or an external sampler (`py-spy`, needs your approval).                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                            | all on the Pi                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                |
| **Task 0g** (D68, small go-ahead)                               | `tools/baseline.py` only (+ `docs/BASELINE.md`, `docs/stages/Task0.md` append): `pi-check --live --diag [--label TEXT]` additionally records, during each measured minute, `top -H` (second snapshot, first 25 lines), the whole-system `top` header and top processes, `vcgencmd get_throttled / measure_clock arm / measure_temp`, and a kernel-log under-voltage check; appended to the stage file. Every command has a timeout and degrades to "skipped" if missing (always on the Mac and with `--sandbox`). No booth code. **Two more fixes found on 6 Dec 2026 (D69):** (a) `pi-check --live`: if `frame_id` did not advance (FPS 0.0, usually because no preview tab is open, see B8) print "NO PREVIEW TAB? frame_id did not move" and report the reading as inconclusive, not as an FPS regression; (b) `ref --update <ID>` updates by default only `digest`, `disabled_effects`, `labels`, `ledger_digest`, `warmup_digest` and `tuning_hash`; `timing` and `live` change only with `--include-timing` / `--include-live`, so a stage cannot ratchet the P7 timing reference.                                                                                                                                      | none (sandbox), then Pi                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                      |
| **OPT1** (= Opt-A, D67; A5 dropped)                             | Grouped effects optimization, Tier A only (pixel-identical): each change keeps function names, signatures, tunables and the order of random draws; gate: digest identical on the existing scenes (and on the realistic scene once added), Pi timing of the touched effects, RSS within D27. One proposal per group, merge window rule (Read first, lanes point 5).                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                            | T4, T5, T6, knob sweep                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                       |
| **Task 0h** (D78, small go-ahead; behavior updated 13 Dec 2026) | Files: `tools/baseline.py`, `docs/BASELINE.md` (How to use), `docs/stages/Task0.md` (append "Task 0h"). (1) `pi-check` appends each timestamped sandbox or Pi run as a mode-specific block to `docs/stages/<ID>.md` (create the file if missing). (2) `--before` appends each readable result block directly to the stage file when run, including `--live` and `--timing`; it creates no `.before_<mode>.md`. Only `.before_<mode>.json` is kept temporarily for comparisons. AFTER appends its own block; it does not fold or duplicate BEFORE Markdown. (3) `ref --update <ID>` reads the latest matching `.pi_result_<mode>_<ID>.json`, falling back to `.before_<mode>.json`; these machine-readable files are temporary and not substitutes for the human-readable stage record. (4) At the end print the exact `git add / commit / push` commands for the stage file and warn if other tracked files are modified (read-only `git status --porcelain`). (5) `--sandbox` blocks are headed "Pi results (sandbox)". (6) Everything else, the references and the two-file rule stay as they are; tests only on throwaway copies and a throwaway ID, delete what they create. Not in it: timing seeding (B17), new scenes. | none (sandbox), then one Pi dry run                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                          |
| **PERF-E6** (owner, Pi, D74)                                    | Plan: the appendix of `docs/stages/ENV1.md` (Appendix A has the throwaway patch script, never committed): tick 60, 30, 15 (optionally 60 with a 1 ms switch interval), each with `pi-check PERF-E6 --live --runs 3 --diag --label <variant>`, four py-spy recordings, then the revert block (`git checkout -- pygame_display.py`, `git status -sb` empty). Results into section 7 of `docs/stages/DISP0.md`                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                   | owner only                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                   |
| **S6 Hardware + sysinfo**                                       | `hardware/camera.py` (with `camera_is_fresh`), `hardware/knobs.py` (existing functions only), `ops/sysinfo.py` (also `network_status_worker`, `_probe_upload_host`; the thread start stays in `server.py`). **Private to their module (starting point from the old plan, the agent verifies):** `last_good_camera`, `camera_started_at` (camera); `_serial_synced`, `_serial_bad_packets` (knobs). **Traps:** `camera_fail_count` and `last_frame_time` are rebound under `hw_state_lock`: they stay in `state.py` and are used as `state.NAME`; the serial connect/reconnect code and the `CameraThread` creation stay inside `background_loop` (principle 9); decide where `ControlPacket` (class in `server.py`, about line 1079) lives (`knobs.py` is natural) and keep `server.ControlPacket` importable (12.6); `getattr`/string lookups.                                                                                                                                                                                                                                                                                                                                                                               | unplug and replug camera and serial, 15 min run                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                              |
| **S7 Ops**                                                      | `ops/shutdown.py`, `ops/health.py`, `ops/power.py`: the shutdown sequence, `request_shutdown`, `_hard_exit` (uses `_log_state`), `HealthMonitor`, `FaultCounter`, `current_notice` (leaves `server.py`, D18, and goes to `ops/notice.py`: it imports `hardware.camera` and `ops.power`, and nothing there imports `ops.notice`, so there is no cycle), and the F3 functions `_restart_pending` and `_terminal_rescue` (moved as they are, `RESCUE_REASONS`). **Decision inside:** B10 (one heartbeat table) is its own step after S7 (D86); B11 waits (8b). **Verified in S7:** `SHUTDOWN_REASON`, `SHUTDOWN_DETAIL`, `EXIT_CODE` moved to `state.py` (rebound); `PENDING_POWER_ACTION`, `_signal_received`, `_sequence_done` are private in `ops/shutdown.py` (`proof.py rebinding` PASS); `PREVIOUS_FAULT` is in `state.py`. **Traps:** the watchdog `WATCHDOG=1` ping must keep every second; the display writes `DISPLAY_HEARTBEAT` through the facade.                                                                                                                                                                                                                                                                                                                               | `sudo systemctl restart` three times (F3 still works), stop gives login prompt, one real reboot, shutdown while idle, `kill -9` restart, control-page power actions                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                          |
| **S8 Booth lower** | `booth/event.py`, `booth/session.py`, `booth/uploads/` (`ledger.py`, `imagekit.py`, `upload_worker.py`, `idle_sync.py`) (ledger `id|slug` lines, ImageKit, `upload_queue_worker`, `idle_sync_worker`, unresolved list). **F2 gates move unchanged:** the upload switch is checked at the upload workers and in `_store_capture`; the link between the upload switch and the ONLINE mark is a topic of this stage (decide in the brief). **Switch/printing dependency (found in the other plan, 26 Nov):** `set_job_switch("print", False)` calls `discard_queued_prints`, which belongs to printing (S9); a switch module that imports printing would point upward. **Decided 16 Dec (S8):** the switches, `set_job_switch` included, stay in `server.py` until S9 and move to `booth/printing.py` there; no callback list is added. **Traps:** the ledger file formats are read by old data (1,329 captures); `LEGACY_LEDGER_SLUG`; `UPLOAD_*` policy constants come from `settings.py`. | upload with network off and on, ledger across a restart, unresolved list, upload switch OFF then ON |
| **Checkpoint B**                                                | After S8: full functional matrix of 7, then decide whether to continue.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                       | full matrix                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                  |
| **Go/no-go before S9**                                          | S9 is the riskiest. The agent proposes in its report whether S9 should be **one stage or two** (S9a capture, receipt, printing; S9b `frame_loop`); you decide.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                |                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                              |
| **S9 Booth upper**                                              | `booth/capture.py`, `booth/receipt.py`, `booth/printing.py`, `booth/frame_loop.py` (frame loop moved **whole**; serial connect and `CameraThread` creation untouched). **F2 gate:** `enqueue_print` is the single entry of every print. **Trap:** the receipt text of an event (title, subtitle, social handles) lives in `print_booth_receipt()`, which moves: update the comment in `config/settings.py` and `.env.example` that point to it. Same hot-path rules as S5.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                    | T5, T6 required; capture-to-print time ("printed in X s"); print retry; shutdown during capture, print, upload                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                               |
| **S10 Web**                                                     | Flask app with explicit template and static folders and `/static` URL, 5 blueprints, identical URLs. **More traps (from the other plan):** the route function named `state` collides with the module `state` (the alias rule `shared_state`, D14, applies in the new module too); decide who owns `STREAM_SEMAPHORE` and `_print_ids`. **Trap that the old plan did not list:** with blueprints the _endpoint names_ change (`url_for('index')` becomes `url_for('web.index')`, `request.endpoint` checks change). The agent greps every template, JS file and Python file for `url_for`, `request.endpoint` and hard-coded paths and lists them in the report. `send_from_directory` relies on the absolute directories from S1.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                             | every page and every route clicked through, `/saved/` and `/captures/` files, 4 browser viewers                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                              |
| **S11 Live-feed switch**                                        | Section 5 (the only new behaviour). **Section 5 is outdated where it describes a rebound name: in the S11 proposal use the F2 pattern instead**: an Event in `state.py` (`FEED_SWITCH_ON`, never rebound), a remembered flag like `job_switches.json` (decide in the proposal: one file for all switches or one per switch), shown on the screens like the print/upload marks.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                | the section 5 tests                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                          |
| **Small items**                                                 | B5, B6 (templates), B7 (`loop_fps`, only after S9), B9 (cleanup: unused imports, dead `global`s, `DRIFT_ROLL_*`). Each its own small batch.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                   | each batch's checklist                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                       |
| **S12**                                                         | Section 14.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                   | commands in the docs                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                         |

---

---

### 7b. The ledger equivalence block (L0), built in Task 0

`tools/baseline.py ledger` (sandbox and Pi, no booth change). For **60 fixed knob vectors** (the 11 digest scenes plus 49 vectors from `random.Random(2026)`) it prints one SHA-256 over: `get_knob_labels()`, `get_knob_failures()`, `get_active_effects(knobs)`, `get_wiring_label()`, `compute_effect_intensity(knobs)` and the plan tuples `(name, knob, window, skip)` from `_EFFECT_PLAN`. Mode `--tables` writes the values of the seven tables that E1 removes (and the three guard tables) to `docs/baseline/ledger_tables_before.json`, so E1 can prove it rebuilds them. Mode `--warmup` runs a fresh process with all knobs at 1023 for 12 frames and prints the digest of those frames (the pixel digest cannot see warm-up). Rules: it reads only public accessors, so it still runs after E1 (before E1, where `effect_plan()` does not exist yet, it uses `_EFFECT_PLAN`); two runs in separate processes give the same output; it is taken on the unmodified `dev` first and that value is the reference for E1.

## 8. Decisions

Accepted: D1, D2, D3, D4, D5, D6, D7, D8 (skipped), D9, D11, D12, D13. D10: plan approved 8 Nov 2026.

Since v2.1 (all accepted with the proposed defaults): D14 `state.py` is imported as `shared_state` in `server.py` (route function `state()` collision); D15 `init_telemetry` stays in `server.py`; D16 the four single-owner names stay in `state.py` for now; D17 `black` formatting check is optional (I wrote new lines by hand in black style; you do not need to run it); D18 `current_notice` stays in `server.py` until S7; D19 shape of the heartbeat answer in `/api/health`; D20 no monitor warning for a missing display heartbeat; D21 the unused `uuid` import stays; D22 `core/scale.py`; D23 `_acts_*` live with their effects; D24 the three startup calls stay in `server.py`; D25 S5 is one commit; D26 FPS via `frame_id` now, `loop_fps` later and low priority; D27 S5 thresholds (FPS >= 90%, RSS <= +10 MB, temperature <= +3 C); D28 Pi pixel-digest check.

Since v2.2 (F2 and F3, from their proposals): D29 F2 is its own batch before S6; D30 header rows at y=12 and y=34; D31 ON green, OFF alert red (final look is yours, three constants); D32 QR hidden on the screens while upload is OFF; D33 review pages say `UPLOAD_OFF`; D34 switches remembered in `job_switches.json` (in `.gitignore`); D35 names `PRINT_SWITCH_ON`, `UPLOAD_SWITCH_ON`, route `POST /api/switch/<print|upload>/<on|off>`; D36 the on-screen manual text about the QR is left for you; D37 switches are read once at engine start; D38 F3 skips only the getty start while a restart is pending; D39 any error while asking systemd means the old behaviour; D40 the unit file is not changed.

Decided on 9 Dec 2026 (plan v5, workflow; D78 result recording updated 13 Dec 2026): **D76** one tracked record per stage, `docs/stages/<ID>.md`, holds the brief, proposal with OWNER COMMANDS, review, report, sandbox record, Pi record, manual runs and acceptance; no second copies. **D77** the baton: one machine writes the file at a time, sections have owners (13.1, 13.7, AGENTS rule 14). **D78** `pi-check` appends timestamped, mode-specific blocks directly to the stage file; BEFORE and AFTER readable results stay there, with only temporary JSON comparison/result snapshots; `ref --update` uses those machine-readable snapshots and runs on the Mac only. **D79** `docs/BASELINE.md` and `docs/stages/` are tracked, `docs/PLAN.md` stays local, JSON snapshots and `*.txt` are ignored (13.9). **D80** the Pi commits and pushes only the stage file (needs write access, P10; fallback `scp`). **D81** after `accepted <ID>` both machines are brought to the same `dev` commit and the stage branch is deleted (13.8).

Decided on 26 Nov 2026 (plan v2.4): **D41** (revised 9 Dec for v5) this plan lives in `docs/PLAN.md` and is **local only** (git-ignored, not in the repo) **owner's note: this decision changed later and this plan is tracked now**; `docs/stages/` and `docs/BASELINE.md` are tracked since v5 (D76, D79), and `docs/baseline/reference.json` is tracked (the Pi's `pi-check` reads it); `AGENTS.md` stays local (it is in `.gitignore`) and its text is Appendix C. **D42** effects ledger = option **S1b** (revised 26 Nov): `EFFECT_ORDER` and `KNOB_ATTACHMENTS` stay; one `EFFECT_SETTINGS` table replaces five tables; code found by name; checker; no registry file, no change to effect files; S1, the descriptor design and the everything-in-the-effect-file design are rejected. **D43** E1 deletes the five effect-table names that no longer exist from the `server.py` import block (choice a; two of the seven stay because those tables stay). **D44** E1 pass bar = section 6.7 gates (digest `26e04a98e011eb3979c89bfd` unchanged, labels, wiring label, stats names). **D45** scope rule: touching other files is allowed when it is discussed and there is a good reason; agents stop and report instead of deciding. **D46** roles: agents do the work on the MacBook, the Pi tests are yours, the chat decides and reviews (section 0). **D47** agents never add, commit or push to git and never change `AGENTS.md`; they only suggest. **D50** failure isolation (E2, 6.10) is wanted; **timing: right after the cost re-calibration, accepted before S6 starts**. **D51** effects and split work run in parallel as two lanes (Read this first). **D52** open-sourcing is a goal, **after the split and the effects tuning are finished** (S13, 14.5). **D53** every stage is proposal first: `APPROVED <ID>` before any project file changes (13.1). **D54** the tests live in the repo as **two files** (`tools/baseline.py`, `tools/proof.py`, one subcommand per job); a stage extends them and never adds a test file of its own. **D74** (7 Dec 2026) display priority B and PERF-E6 approved; **D75** order on the Pi: OPT1 pair, then ENV1, then PERF-E6. **D71** to **D73** (6 Dec 2026): display and environment stages follow the merge-window rule and keep the facade stable; the package clean-up ENV1 is done by the owner on the Pi with a backup and an identical pixel digest; `py-spy` is an external diagnostic, never a dependency (section 16.3). **D70** (6 Dec 2026) the temperature in T6 is **advisory** (reported, never the reason for a FAIL): the real risk is throttling, which `--diag` records through `get_throttled` and the ARM clock; temperatures of 64 to 66 C were seen in several sessions with `get_throttled` 0x0 and 2.4 GHz. The tool change comes with the next tool touch, no separate session. **D69** (6 Dec 2026) `ref --update` must not overwrite the timing or live references unless asked (`--include-timing`, `--include-live`), and `pi-check --live` must say "no preview tab" instead of failing FPS 0; both go into Task 0g. **D66** the zero-code Pi diagnostics (Diag0) come before any effect optimization (the effects explain under half of a max-knob loop). **D67** merge windows and the grouping rules for lane E work (Read first, lanes point 5). **D68** Task 0g: `pi-check --live --diag`. **D62** cost re-calibration uses method A (7a, 6.5a). **D63** E2 covers `ascii_matrix`, `crt` and `moire_overlay` too (edits in `server.py`). **D64** Task 0f comes before the cost job (needed to record the changed ledger digest). **D65** Task 0f and CostRecal are given to the agent in ONE session with a mandatory stop after the CostRecal proposal (`APPROVED CostRecal`); you commit Task 0f before the cost change. **D61** live readings are compared as same-day paired runs (restart the service, same preview tab, same wait); RSS varied by up to 25 MB between days on the same code, so D27's +10 MB is applied to paired readings, later to medians of three runs (Task 0f). **D60** `ref --update` needs a stage ID, shows a full diff and never overwrites a value with null (after the incident of 29 Nov 2026 when it wrote nulls). **D59** file count is kept small: leftover test stage files are deleted (12.10), no per-task prompt files, `ledger_tables_before.json` and the pre-E1-only `ledger --tables` are removed in Task 0f, and S12 produces only four documents (14.1). **D58** the four extra static checks (Task 0d), the extra `AGENTS.md` rules (module loggers, separate print and upload modules, paths from `config/paths.py`, effects merge gate B.5, no test hooks in `server.py`) and the extra stage notes (S6, S7, S10, S11) are adopted from the old v2.3 plan. **D56** the stage routine runs inside VS Code (agent builds the brief and proposal, a second agent reviews, you approve, you do git and the Pi tests, the agent compares the Pi results); the chat is used only when you want, at any time (13.6). **D57** `pi-check` and `ref` subcommands in `tools/baseline.py` (12.10). **D55** the paired-comparison rules, the `-X importtime` start-up record, memory over captures, the soak test T12, the record table and the coding conventions of the old plan are adopted (12.0, 12.3a, 12.9; AGENTS Part 0). **D49** cost re-calibration is a tuning job right after E1 (section 11, item 3). **D48** Task 0 accepted; B8 is decided after B7 and S9; B11 waits. Still open: P3, P6, P7, P8 (CI), P9 (licence) (Read this first).

Decided on 15 Dec 2026 (S7): **D82** `PENDING_POWER_ACTION` lives in `ops/shutdown.py` (shares `_shutdown_lock`; avoids a circular import with `ops/power.py`). **D83** `SHUTDOWN_REASON`, `SHUTDOWN_DETAIL`, and `EXIT_CODE` move to `state.py` (shared across `ops/shutdown.py`, `ops/health.py`, and `server.py`/web). **D84** Timing limits stay beside the code that uses them. **D85** `MSG_CAMERA` moves to `ops/notice.py` alongside `current_notice`. **D86** B10 (one heartbeat table) is a separate step after S7. **D87** Watchdog test added as `tools/baseline.py watchdog`. **D88** `tools/record_scene.py` is a third tool file by owner exception. It records the real test clip and is kept for later. D54 otherwise stands.

## 8a. Progress

S1: **accepted and merged into `dev`** on both machines (8 Nov 2026).
S2: **accepted** 9 Nov 2026 (`S2_proposal.md`, files in `S2/`).
FIX1 (B1 and B4): **accepted** 10 Nov 2026. F1 (B2, ONLINE/OFFLINE mark): **accepted** 10 Nov 2026.
S3 (shared state): **accepted** 13 Nov 2026 (`S3_proposal.md`, files in `S3/`).
S4 (leaf helpers and heartbeat ages): **accepted** 14 Nov 2026 (`S4_proposal.md`, files in `S4/`).
S5 (core): proposal delivered 14 Nov, approved and **accepted 15 Nov 2026** (`S5_proposal.md`, files in `S5/`). Pi results: the pixel digest is identical before and after (`16d6737a49db2f34a94a0f4b`, 275 frames), the boot log shows exactly the predicted logger-name changes (`core.effects.ascii_matrix`, `core.effects.crt`), no `[HEALTH]` line. **Open gap in gate E2:** the S5 readings were taken with all knobs at 0 (14.9 frames per second, RSS 267.9 to 276.1 MB, 58.7 to 60.4 C), while the S4 readings at maximum knobs were 8.95 frames per second, RSS 297.05 MB, 63.7 C; the two are not comparable. One S5 pair with all knobs at maximum (protocol of the S5 guide) is taken at the start of Checkpoint A.

Facts S5 starts from (dev after S4): `server.py` 6,152 lines, SHA-256 starting `b0b32d5fec196128` (S4b); `state.py` 150 lines `8b2015640f3507ed...`; `ops/fsutil.py` 45 lines, `ops/notice.py` 31 lines; the S4 baseline on the Pi: fresh restart 255.6 MB RSS, knobs max 292.4 MB, one capture 308.7 MB, CPU temperature 60.9 / 66.4 / 64.2 C, about 10.2 frames per second (mixed window) and 8.6 (window with one capture).

Facts after S5 (dev): `server.py` 4,204 lines (SHA-256 starting `8607890b08d71cde`), `core/` 15 files and 2,370 lines. Rough distribution of what is left in `server.py` (by function name, approximate): booth uploads/ledger 564 lines, web routes 437, booth capture/session/event 384, ops shutdown/health/power about 410, booth frame loop 367 (one function), booth receipt/printing 299, hardware camera/knobs 240, ops sysinfo/network 186, unclassified helpers 361; about 955 lines at module level (of which 204 are the now mostly unused `tuning` import block).

Pi per-effect timing on S5 (15 Nov, effect code only, synthetic frames, 80 frames each, milliseconds per call at knob maximum): melt 16.0 (6.6 at half knob), posterize 8.4, ascii_matrix 7.6, packet_corruption 2.0, signal_drift 1.3, chroma_shift 1.2, CRT overlay 0.7, pixellation 0.6, data_mosh 0.2 (its heavy path was probably not triggered by the test; tuning rates its cost weight at 0.27), slice_glitch 0.03. Sum 38.0 ms; whole pipeline at all knobs maximum 48.8 ms, half 36.7 ms, all zero 0.7 ms. Melt, posterize and ascii_matrix are 32 of the 38 ms; the costs of posterize and ascii_matrix do not depend on the knob value.
Finding: the frame rate at maximum knobs is limited by the adaptive governor on purpose (`GOVERNOR_STEPS = ((0.75, 10), (0.55, 12))`: 10 frames per second from effect cost 0.75, 12 from 0.55, otherwise the camera rate of 15). The S4 reading of 8.95 frames per second at maximum knobs means a loop pass of about 112 ms against the 100 ms budget of the 10 fps cap; the effects are about 49 ms of it, the remaining 60 or so ms (camera copy, preview scaling and JPEG encode, screen drawing, thread competition) are not measured yet.

Effects merge (21/22 Nov): `signal-drift-update` fast-forwarded into `dev` (tag `pre-effects-merge`); 17 effects attached; new Pi baseline of 22 Nov (digest `26e04a98e011eb3979c89bfd`, section 12). The S5 digest `16d6737a49db2f34a94a0f4b` and the S5 timing are obsolete.
R1 (F2 + F3): applied and tested on the booth, **accepted 26 Nov 2026** (your message). F2: B12 done (print and upload switches, `job_switches.json`). F3: B3 done (`systemctl restart` brings the booth back). `server.py` after R1: expected F3 version, 4,393 lines, SHA-256 starting `4b24b9df360ad71a` (Task 0 verifies).
v2.4 (26 Nov): plan rewritten for the agent workflow; E1 decided (D42 to D45); baseline tests and the S12 content added.
Task 0 to 0e (tools, `pi-check`, `ref`, static checks): done and committed 29 to 30 Nov.
**E1 accepted 1 Dec 2026** (owner's T8 manual check fine): digest unchanged, ledger and warm-up digests unchanged, labels, wiring text and stats names unchanged, timing within P7, same-day live readings equal to pre-E1, load order identical on the Pi (`SAME_ORDER`). T2 shows FAIL in the stage file by tool limitation, not by behaviour. CostRecal accepted 6 Dec 2026 (the 16 `cost` cells, sum 1.000; ledger digest `0c768d564d82eac4623d2586`). Task 0f and 0g done (6 to 7 Dec). Diag0 done (6 Dec). **E2 accepted** (applied 7 Dec; owner T8 clear). **OPT1 accepted 8 Dec 2026** (merged `ba5ab14`): effects sum / whole pipeline at max 75.64 / 87.06 ms before, 71.93 / 83.80 ms after; live FPS 5.80 / 14.90. **ENV1 accepted 8 Dec 2026**: one `opencv-python-headless` 5.0.0.93 and one `pygame-ce` 2.5.8 on the Pi, pixel digest unchanged, owner waiver for the `packet_corruption` T5 miss; backup `~/venv_backup_env1` stays until the next window. **v5 workflow agreed 9 Dec 2026.** Next: migration to v5, Task 0h, PERF-E6.
**S7 accepted 15 Dec 2026** (`docs/stages/S7.md`): ops split (`ops/shutdown.py`, `ops/health.py`, `ops/power.py`, `current_notice` + `MSG_CAMERA` in `ops/notice.py`), `SHUTDOWN_REASON`/`SHUTDOWN_DETAIL`/`EXIT_CODE` to `state.py`, `tools/baseline.py watchdog` added. Pi offline T1/T4 (`26e04a98e011eb3979c89bfd`)/T11 (`0c768d564d82eac4623d2586` / warmup `ba3557c4f70739fcfbb01e30`) PASS with T2 load-order waiver; Pi T7 `[]`; manual checks 7/7 OK.

Facts after S7: `server.py` 3,385 lines (SHA-256 starting `87321e72366be7a0`), `state.py` 164 lines (`3a1aa59b06928dc3`), `ops/shutdown.py` 285 lines (`24e7d5894820df3f`), `ops/health.py` 293 lines (`77a1c5c27afa692a`), `ops/power.py` 123 lines (`26e254c501c6e31a`), `ops/notice.py` 52 lines (`a1c7f6074f87ad3f`).

**OPT0 accepted 16 Dec 2026** (`docs/stages/OPT0.md`): added `--scene face|real` to `tools/baseline.py` (`digest`, `timing`, `pi-check`, `ref`), B17 timing seeding (`np.random.seed(11)` in `timed()`), and `tools/record_scene.py` (D88). Pi offline T1/T2/T4 (`26e04a98e011eb3979c89bfd`)/T11/T5 (`71.85 / 83.48` ms) PASS; `digest --scene real` = `59ec3628338bb6a400cbebd5` (stored in `reference.json`); `timing --scene real` `82.13 / 84.23` ms (info only); live reference updated (`8.99 / 14.97` fps, RSS `313.12 / 324.44` MB, temp `64.2 / 58.2` C).

**OPT2 dropped 16 Dec 2026** (`docs/stages/OPT2.md`): Melt dead-row cull (A2) passed all pixel-identity and static checks (`5,400` differential checks, `1,000` tunable edge checks, `pi-check --sandbox --scene face|real` PASS), but failed the go/no-go speed gate at knob max (`face @ 100%` `-0.161 ms`, `real @ 100%` `+0.197 ms`, threshold `<= -1.000 ms`). `core/effects/melt.py` was not changed; `docs/stages/OPT2.md` merged as the dropped record.

**S8 accepted 17 Dec 2026** (`docs/stages/S8.md`): booth lower split (`booth/event.py`, `booth/session.py`, `booth/uploads/ledger.py`, `booth/uploads/imagekit.py`, `booth/uploads/upload_worker.py`, `booth/uploads/idle_sync.py`); `server.py` 3,385 → 2,499 lines. Mac sandbox and Pi offline T1/T2 (`--new-modules`)/T4 (`26e04a98e011eb3979c89bfd`)/T11 (`0c768d564d82eac4623d2586` / warmup `ba3557c4f70739fcfbb01e30`) PASS; 44 moved definitions and 8 constants identical; `proof.py` suite, T7 (`[]`), and T9 (`EVENT_SLUG='bad slug'`) PASS; Pi manual checks 1–9 OK.

Facts after S8: `server.py` 2,499 lines (SHA-256 starting `c6d082cb93698025`), `booth/event.py` 64 lines (`affd7fb6ef03840e`), `booth/session.py` 58 lines (`61419c821a03dfe7`), `booth/uploads/ledger.py` 332 lines (`e3b6cbfa3411ddec`), `booth/uploads/imagekit.py` 102 lines (`b1816b0517ab44d2`), `booth/uploads/upload_worker.py` 261 lines (`afa44ffbbae139ef`), `booth/uploads/idle_sync.py` 230 lines (`a6b44819624f7861`).

## 8b. Backlog (outside the split, found while working; each needs its own proposal and approval)

| ID  | Item                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                        | Status                                                                                                 |
| --- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------ |
| B1  | Doubled terminal log lines (a plain `INFO:name:message` line plus the timestamped one). Pre-existing: the root logger already has a `StreamHandler` before `setup_logging()` runs (the handler list is identical in the pre-S1 and the S1 code, and even the first `[LOG] Session` line is doubled). The log files are not affected. **Cause identified** (measured on the Pi, 8 Nov 2026): importing `escpos.printer` (python-escpos; `server.py` line 49, before `setup_logging()` runs) attaches a `StreamHandler` to the root logger (root handlers 0 -> 1); numpy, cv2, flask, requests, serial, qrcode, PIL, dotenv and waitress do not. `setup_logging()` only adds its own queue handler and never removes foreign ones. Fix: `setup_logging()` removes the root handlers that exist before it adds its own (terminal output only, log files unchanged); a tiny separate batch in `ops/logging_setup.py`, after S2. | fixed in FIX1 (accepted 10 Nov 2026)                                                                   |
| B2  | ONLINE/OFFLINE indicator on the kiosk screen (pygame_display.py), top corner opposite the title, aligned with the other edge of the live feed. Decided meaning (8 Nov 2026): ONLINE = the booth has a network address AND the last upload did not fail AND a probe every couple of minutes succeeds. See the F1 notes below.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                | done as F1 (accepted 10 Nov 2026): the probe decides, a failed upload only triggers an immediate probe |
| B4  | `ASCII_GRID_W = 0` or `ASCII_GRID_H = 0` crashes the import with `ZeroDivisionError` (found in S2, same in the old and the new code): `_FEATURE_LIMITS` is evaluated from `FRAME_W // ASCII_GRID_W` before the startup check can replace the 0, so the check cannot switch ASCII off as its table promises. Fix: compute that one limit inside the check (a small separate batch).                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                          | fixed in FIX1 (accepted 10 Nov 2026; the audit of all 64 limit-table cases found no other crash)       |
| B3  | `systemctl restart glitchbooth.service` ended at the login prompt with `Job for glitchbooth.service canceled.` (cause: the shutdown rescue started `getty@tty1` while systemd was restarting the booth; the unit has `Conflicts=getty@tty1.service`). Fixed by F3 (`_restart_pending()`). The older note (login prompt active on tty1 can make the first start fail once, SIGHUP, 8 Nov) was harmless and is covered by `Restart=on-failure`.                                                                                                                                                                                                                                                                                                                                                                                                                                                                               | **fixed in F3** (accepted 26 Nov 2026)                                                                 |

| B5 | `control.html`: the LIVE VIEW and GALLERY buttons in the top nav open a new window (`target="_blank"`). Template-only change. | backlog (S11 or earlier if you want) |
| B6 | `control.html`: card order PAGE CONTROLS (the card with the refresh button) first, then SYSTEM STATUS, BOOTH HEALTH, HARDWARE & POWER MANAGEMENT, BOOTH OPERATIONS & RECOVERY. Template-only change. | backlog (S11 or earlier if you want) |
| B7 | Permanent `loop_fps` in `/api/health` (needs a counter in the frame loop, so after S9). You consider it not important at this stage. | backlog, low priority |
| B8 | With no preview page open, `frame_id` stays at 1 and the intended idle preview encode never fires. Plain explanation and options below. | **decided 26 Nov: decide after B7 and S9** |
| B9 | Cleanup batch at the end: unused imports in `server.py` (about 178 after S5: the tuning names, `np`, `as_strided`, `ImageDraw`, `ImageFont`; plus `uuid`, `Path`, `atexit`, `base64`), dead `global` declarations, documentation (S12), `DRIFT_ROLL_*` dead constants. | backlog, last |
| B10 | Unify the two heartbeat tables (`HealthMonitor._heartbeats` and `heartbeat_report`) when the monitor moves in S7. | own step after S7 |
| B11 | Optional alarm when the screen program's heartbeat is missing in a service run. Plain explanation and options below. | **decided 26 Nov: waits for later** |
| B12 | **Print and upload job switches** (your request, 15 Nov). Done as F2: two independent switches, remembered in `job_switches.json`, shown on the kiosk screen and `index.html`, operated from `control.html`; the receipt has no QR while upload is OFF. Gates stay at `enqueue_print` and at the upload workers plus `_store_capture` and move unchanged with S8 and S9. | **done as F2** (accepted 26 Nov 2026) |

B12 notes (your answers of 15 Nov; they can change before the work starts):

1. The switches are remembered across restarts in a small file (written atomically with `ops.fsutil.atomic_write_bytes`; ON if the file is missing or unreadable).
2. Print OFF: queued prints are discarded. To confirm: the job that is already printing finishes, and the gallery reprint is refused with a message. Upload OFF discards nothing: pending captures stay in the ledger and upload when the switch is turned on.
3. While upload is OFF the receipt is printed without the QR code.
4. New names, different from the health key `uploads_enabled` (which means "the ImageKit key is set"); effective upload = key present AND switch on.
5. Screen: a new line under the "GLITCH BOOTH beta N" / ONLINE line, `PRINTS:ON` on the left and `UPLOADS:ON` on the right, aligned to the sides of the live-view rectangle like the line above; the same two marks on `index.html`. You will describe the final layout later.
6. `control.html`: a confirmation question before switching (to confirm: in both directions or only for OFF).
7. Answers of 16 Nov: an already printing job finishes; a gallery print is NOT refused while the printer is present; confirmation in both directions; the control page shows the on/off state of both jobs; the marks sit on a new second status row (PRINTS left, UPLOADS right, at the sides of the live view). The proposal is `F2_proposal.md`.
8. Placement: before Checkpoint B (after S8) is viable. The gates are `enqueue_print` (every print passes it) and the upload workers plus `_store_capture`; the receipt QR is decided where the receipt image is built. Candidates: its own batch right after Checkpoint A (before S6), or just before S8.

F1 notes (B2): `get_actual_ip()` only reads the local interface address through a UDP connect that sends nothing, and the system monitor already refreshes it every 2 seconds, so reading it costs nothing. It proves a network address, not internet access. `NETWORK_OFFLINE` (an event that already exists) is set when an upload or print fails for network reasons and cleared when one succeeds; it reflects real cloud reachability but only changes when something is attempted. An active probe every couple of minutes (one short connection to the upload host) is the only way to get a fresh answer without waiting for a capture. F1 is its own small batch (own branch) that touches pygame_display.py and adds one probe thread. Design rule: no new rebound names. The probe result is kept in an `Event` (like `NETWORK_OFFLINE`) or an in-place dict, so the display can read it through the facade without forwarding. Its probe constants went into `settings.py` as planned; the label text, colours and position are in `pygame_display.py` next to its other screen constants (that file keeps its own settings block until it is merged or removed). Refinement found while building it: the existing `NETWORK_OFFLINE` flag is set by any unconfirmed upload (even a rejected key) and cleared only by a later success, so the probe decides the mark and a failed upload only triggers an immediate probe.

**B17 (8 Dec 2026, from ENV1; done in OPT0, 16 Dec 2026):** `tools/baseline.py timing` did not seed numpy's global random generator, so stochastic effects (`packet_corruption`) varied between runs on identical code. Fixed in OPT0 (`np.random.seed(11)` in `timed()`); the timing reference was intentionally left unchanged (D69).

### B8 and B11 in plain words (decide when the plan says; the agent never decides them)

**B8, the preview counter.** The booth makes small JPEG pictures for the live preview web page, but only while someone has that page open. A counter called `frame_id` counts those pictures. The code also has a setting (`IDLE_PREVIEW_ENCODE_EVERY`) that is meant to make one picture every N loops even when nobody is watching, but because the counter only counts pictures that were made, with nobody watching it never moves and that setting never fires. Consequences: (1) nothing is wasted when nobody watches, which is cheap for the Pi; (2) FPS can only be measured with one preview page open (that is why the baseline asks for it). Options: **(a) leave it and keep the "one preview tab" rule** (zero risk; recommended for now); (b) change the counter so the setting really works (the hot loop changes, costs a little CPU all the time, and you must first say what the idle picture is for); (c) wait for B7, a proper `loop_fps` counter after S9, and decide then.

**B11, the screen heartbeat alarm.** The pygame screen program writes a "heartbeat" every frame and the health monitor reads it. If the screen freezes the monitor notices, but if the screen program **never starts** writing it, the monitor says nothing (D20), because a standalone run on a PC has no screen and must not complain. Consequence: in a real service run a screen that failed to start would not raise a warning by itself. Options: **(a) leave it** (default); (b) add a warning only when the booth runs as the systemd service (needs a reliable way to tell service from PC run, to be checked, for example an environment variable that systemd sets; it is a small change in the monitor, which moves in S7, so decide there). The decision is yours; the reason to do it is an unattended event.

## 9. Out of scope

`pygame_display.py` changes (apart from what a stage brief says, and the DISP stages of section 16), effect _looks_ inside the split stages, mixer/desktop features, SQLite, new dependencies, any look change, removing the facade. New effects and tuning are **in scope, but only through Part B and `tuning.py` (section 6)**, never inside a split stage.

## 10. Checkpoint A: status (replaces the old agenda)

Checkpoint A was run in pieces. Settled: the effects line is merged (22 Nov); the order after S5 stays (S6 to S11); an **effect settings table is wanted and decided (E1, S1b, D42)**; F2 and F3 are applied and working. Still open: Measurement A (the S5 maximum-knob pair is replaced by the new baseline, 12.8); B8 (after B7 and S9) and B11 (later) (8b); B5, B6, B7 timing; the full functional matrix (done again at Checkpoint B and at the end, 14.3).

## 11. Roadmap (9 Dec 2026): what is done and what comes next

**Done and accepted:** Task 0 to 0g, E1, CostRecal, Diag0, E2, OPT1, ENV1, PERF-E6, DISP0, DISP1, DISP2, S6, S7, OPT0, S8 (table in "Read this first"; Task 0h cancelled).

**Two lanes in parallel (merge windows, Read first and 16.3; merge window open after S6)**
| Lane E (effects, tuning, tools) | Lane S (the split) |
|---|---|
| OPT2 (Melt A2) **dropped 16 Dec**; OPT3 (A6, A9, A7, A8) if wanted | S8 booth lower **accepted 17 Dec** (B11 later); B10 is its own step after S7, timing not yet decided |
| Tier B and weakening (W1 to W4, owner's choice), then **one cost re-run** with realistic scenes | **Checkpoint B**, go/no-go for S9, **S9** booth upper (T12 soak before it is accepted), S10 web, S11 live-feed switch (B8 after B7 and S9) |
| small tool follow-ups (OPT0 and B17 done) | small items B5, B6, B7 (after S9), B9 cleanup |

**Then:** **S12** documentation (section 14) and **S13** open-sourcing preparation (14.5), after the split and the effects tuning are finished (D52).

Rules for the whole line: one stage at a time per lane, each with a proposal, `APPROVED`, an implementation, a report, your Pi tests and `accepted`; you do all git work; a rollback point before every stage (`pre-<ID>`); if a checkpoint shows that the cost outweighs the benefit, we stop there (principle 12).

## 12. Baseline tests: what is measured, when, and how it is compared

### 12.0 Rules that make the comparisons valid

1. **Paired comparison, same inputs.** Run every test BEFORE (the last accepted `dev`) and AFTER (your working copy) with the **same `tuning.py`, `.env`, Python and library versions**. A digest or a timing is valid only for one exact combination of code and tuning. Record `sha256sum tuning.py` and the hashes of the changed files next to every result.
2. **Freeze `tuning.py` during a split stage** (from its BEFORE run until `accepted`). After a tuning session take a new baseline (digest, timing, live reading) and put it in the record table (12.9).
3. **The AFTER of an accepted stage is the BEFORE of the next.** At `accepted` the record table and section 8a are updated.
4. **A digest that differs is a regression until explained.** Split stages, E1, E2, fixes: identical. It changes only for an effects change on purpose (lane E); then a new reference is taken after that merge.
5. **Tests live in the repo as two files** (`tools/baseline.py`, `tools/proof.py`); a stage extends them and never adds a test file of its own (D54, except D88). No test hooks in `server.py`.
6. **When a stage moves something a test uses, it updates the test in the same proposal** (12.6, 12.7).

### 12.1 Why this matters

The **pixel digest** is a fingerprint of what the whole effect pipeline produces for 275 fixed test frames. If a stage that only _moves_ code changes even one pixel, the digest changes: that is the regression alarm. The **timing** and the **live reading** are the performance alarm. Rule: _a split stage or a fix round must reproduce the digest exactly; only a deliberate change of the effects (new effect, tuning, effect code) may change it, and then a new reference is taken after you approve it._

### 12.2 Reference values (Pi, 22 Nov 2026, `dev` after the effects merge and R1; replace the S5 numbers)

| Item                          | Reference                                                                                                                                                                                                                                                                          |
| ----------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Pixel digest** (script C)   | `frames 275 pixel digest 26e04a98e011eb3979c89bfd`, `disabled effects: []`                                                                                                                                                                                                         |
| **Knob labels**               | `['ASCII Matrix', 'Signal Drift', 'Posterize', 'Scanline Ridge', 'Pixel Damage', 'Chroma Shift']`                                                                                                                                                                                  |
| **Boot lines**                | `[CONFIG] Glitch Booth beta 04`, the `mode=EVENT MODE (testfest) ...` line, `Restored 1329 historical captures`, `ASCII font loaded`, the two CRT lines; no `WARNING`, `ERROR`, `CRITICAL`                                                                                         |
| **Whole pipeline (script B)** | all knobs 1023: mean 86.57 ms (p95 87.70, max 94.37), at most 11.6 fps; all 512: mean 56.27 ms; all 0: mean 0.73 ms. Sum of single effects at max + CRT + moire: 75.27 ms                                                                                                          |
| **Live reading (script A)**   | taken 1 Dec 2026 on E1 (same-day pre-E1 values within 1 MB and 0.5 %): FPS max 5.50 / idle 14.90, RSS max 331.14 MB / idle 331.55 MB, temperature max 62.0 C / idle 59.8 C. Note: RSS can differ by 25 MB between days on the same code, so compare same-day paired readings (D61) |

**References updated 6 Dec 2026 (CostRecal) and 16 Dec 2026 (OPT0):** Pi `tuning.py` hash `275a7e187eeade13`; ledger digest `0c768d564d82eac4623d2586` (warm-up `ba3557c4f70739fcfbb01e30` and pixel digest unchanged); the timing reference stays the 22 Nov table (D69: `ref --update` must not ratchet it); OPT0 added `scene_digests.real` `59ec3628338bb6a400cbebd5` and updated the live reference to FPS 8.99 / 14.97, RSS 313.12 / 324.44 MB, temp 64.2 / 58.2 C (E1 was 5.50 / 14.90, DISP1 was 8.36 / 14.95).

Per-effect timing (milliseconds per call, 80 frames, effect code only; `knob` is the knob the effect is on):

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

Reading notes: a `0.00` at 512 is normal for an effect whose window starts above half the knob (it does nothing there). Several effects sit on the same knob, so the whole-pipeline number is not the sum of one knob. At all knobs maximum the effect code alone takes about 87 ms of the 100 ms that the governor's 10 fps cap allows (`GOVERNOR_STEPS`), so the real frame rate at maximum is expected near or below 10 fps: this is exactly what Measurement A will show.

### 12.3 The tests (IDs used by every stage brief)

| ID  | Test                                                                                                                                                                                                                                                                                                                                                                                                       | Runs where                                                                        | What passes                                                                                                            |
| --- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------- |
| T1  | `py_compile` of `server.py` and every `.py` under `core/`, `config/`, `ops/` and any new folder                                                                                                                                                                                                                                                                                                            | sandbox and Pi                                                                    | no error                                                                                                               |
| T2  | (on the Pi also the start-up record, 12.3a) Import: `LOG_DIR=/tmp/gb_check <python> -c "import server; print('imported; disabled effects:', sorted(server.DISABLED_EFFECTS))"`                                                                                                                                                                                                                             | sandbox and Pi                                                                    | prints `disabled effects: []`, no `[CONFIG]` warning (a `CRITICAL ... IK_PRIVATE_KEY` line only if the key is missing) |
| T3  | Static proof set (section 7: AST identity, undefined names, free names, rebinding, layering, dynamic lookups, startup and thread manifests, facade manifest, and from Task 0d: `imports-exist` (every imported name exists in its module; E1 removes five names that `server.py` imports), `cycles`, `loggers` (logger name = `glitchbooth.<module path>`), `side-effects` (no work at import in `core/`)) | sandbox                                                                           | every item clean, outputs in the report                                                                                |
| T4  | Pixel digest (script C)                                                                                                                                                                                                                                                                                                                                                                                    | **sandbox: before and after on the same machine (P3). Pi: against the reference** | identical, unless the change is an approved effects change (12.4)                                                      |
| T5  | Per-effect timing (script B)                                                                                                                                                                                                                                                                                                                                                                               | Pi (sandbox numbers are not comparable)                                           | within 12.5                                                                                                            |
| T6  | Live reading (script A) at max and at idle, plus memory over captures: `memory_rss_mb` after a fresh restart and after 3, 6 and 10 captures (it must flatten after the first captures; one-time steps of 30 to 40 MB for the first use of effects and about 16 MB for the first capture were normal in the old plan's measurements)                                                                        | Pi                                                                                | within D27: FPS >= 90 % of the reference, RSS <= +10 MB, temperature <= +3 C                                           |
| T7  | Facade check: every name of the manifest resolves, a write through the facade is visible in `state`; per stage the `moved` list (the functions the stage moved) must be the same objects that `server` re-exports                                                                                                                                                                                          | sandbox (mechanism) and Pi (short check)                                          | all resolve                                                                                                            |
| T8  | Stage functional checklist (the "Extra gate" of the stage, section 7, and the booth checklist)                                                                                                                                                                                                                                                                                                             | Pi                                                                                | all pass                                                                                                               |
| T9  | Negative tests of the stage (a bad config value or a bad table row gives a warning and the booth still starts)                                                                                                                                                                                                                                                                                             | sandbox                                                                           | as written in the brief                                                                                                |
| T10 | `tools/proof.py effects` (exists after E1)                                                                                                                                                                                                                                                                                                                                                                 | sandbox                                                                           | no error                                                                                                               |
| T12 | **Soak test** (Pi, service running): 30 minutes, knobs moving, a capture every minute (print and upload on); then `memory_rss_mb` flat, no `[HEALTH]` line, no growth of `logs/` beyond the rotation limits, `/api/health` heartbeat ages below their `max_s` on every call                                                                                                                                | Pi                                                                                | all true; **required before S9 is accepted and before S13**                                                            |
| T11 | Ledger equivalence block `tools/baseline.py ledger` (7b)                                                                                                                                                                                                                                                                                                                                                   | sandbox before/after; Pi before/after                                             | identical; required for E1 and for any change of `core/pipeline.py` or of the effect tables                            |

### 12.3a The start-up record (Pi, service stopped; part of T2)

Take it for BEFORE and AFTER:

```
LOG_DIR=/tmp/gb_check .venv/bin/python -X importtime -c "import server" 2> /tmp/importtime_before.txt     # then _after.txt
grep -nE "\| +(config|config\.[a-z_]+|ops|ops\.[a-z_]+|telemetry|tuning|state|server|core|core\.[a-z_]+|core\.effects\.[a-z_]+|booth\.[a-z_]+|hardware\.[a-z_]+|web\.[a-z_]+)$" /tmp/importtime_before.txt
for f in before after; do grep -E '^20[0-9]{2}-' /tmp/importtime_${f}.txt | sed -E 's/^[0-9-]+ [0-9:.]+ //' > /tmp/bootlog_${f}.txt; done
diff /tmp/bootlog_before.txt /tmp/bootlog_after.txt
```

The order of the effectful operations must be unchanged. The log diff may show only the session name, the timestamp in the sample URL, logger names of moved code (rule D5) and lines the stage adds on purpose; no `[CONFIG]` warning. The thread list of `start_backend_engine` (names, arguments, daemon flags, order) is unchanged unless the stage says so.

### 12.4 Which tests after which kind of change

| Kind of change                                                        | T1  | T2  | T3            | T4 digest                                    | T5 timing                               | T6 live                                             | T8                                     | T10 |
| --------------------------------------------------------------------- | --- | --- | ------------- | -------------------------------------------- | --------------------------------------- | --------------------------------------------------- | -------------------------------------- | --- |
| Split stage S6 to S11 (no effect touched)                             | yes | yes | yes           | **must be equal**                            | S9 only, optional elsewhere             | S9 and S11 required, others once at each checkpoint | yes                                    | yes |
| E1 (ledger)                                                           | yes | yes | yes           | **must be equal**                            | yes                                     | yes                                                 | knob sweep + one capture               | yes |
| Fix round (F-batch outside the effects)                               | yes | yes | if code moved | must be equal                                | no                                      | no                                                  | the batch's own checklist              | yes |
| **New effect, tuning change, effect code change**                     | yes | yes | no            | **changes on purpose: take a new reference** | yes (the effect and the whole pipeline) | yes                                                 | knob sweep, one capture, print, upload | yes |
| **Cost change** (CostRecal; the T11 ledger digest changes on purpose) | yes | yes | no            | must be equal                                | yes                                     | yes (median of 3)                                   | knob sweep, one capture                | no  |
| Docs only (S12 text)                                                  | no  | no  | no            | no                                           | no                                      | no                                                  | commands in the docs are run once      | no  |

T12 (soak) is required before S9 is accepted and before S13. When the digest changes on purpose: the agent states which effect or value caused it, the sandbox digest is re-taken, you take the Pi digest, and the new value is written into 12.2 and the progress list (8a) **before the next stage starts**. A stage never starts on a stale reference.

### 12.5 Thresholds

- Live reading: D27 (FPS >= 90 % of the reference, RSS <= +10 MB, temperature <= +3 C).
- Per-effect timing (**P7, approved 30 Nov 2026**): mean within 10 % or 0.5 ms of the reference, whichever is larger; whole pipeline at all knobs 1023 mean within +5 % (86.57 ms -> at most 90.9 ms).
- A single run outside a threshold is repeated once before it counts.

### 12.6 What the baseline scripts depend on (they must keep working, or be updated in the same stage)

The scripts do `import server, state` and use: `server.initialize_crt_mask`, `server.apply_glitch_pipeline`, `server.ControlPacket`, `server.DISABLED_EFFECTS`, `server.get_knob_labels`, `state.MUTABLE_PROCESSING_BUFFER`, `core.pipeline._EFFECT_PLAN`, `core.pipeline._windowed_raw`, `core.effects.crt.apply_crt_overlay`, `core.effects.moire_overlay.apply_moire_overlay`. The `watchdog` subcommand additionally imports `ops.health`, `ops.shutdown`, and `state`.
**Rule:** a stage that moves one of these names (S6 may move `ControlPacket`, S9 `apply_glitch_pipeline` callers) must keep it importable from `server` (re-export, proven by T7) **or** update the script in that same stage and show that the digest did not change. Each stage brief lists which of these names it touches. Also: the scripts patch `np.random.default_rng` before importing `server` and seed `np.random` per scene, so **any effect must take its randomness from those and its time from the `current_time` argument**; a time-based seed or the `random` module breaks the determinism of the digest.
From E1 the timing script reads the plan through the public `effect_plan()` instead of `_EFFECT_PLAN`; `_windowed_raw` stays private for now.
Importing `server` also replays the capture ledger and creates the capture folders next to `server.py`; in the sandbox run the scripts in a scratch copy of the repo.

### 12.7 When the scripts themselves need an update

- A **7th knob or a different scene count** is not possible (6 knobs); new effects on existing knobs are covered by the per-knob scenes automatically.
- A change to `ControlPacket`, to the pipeline call signature, to `_EFFECT_PLAN`, or to how effects are enumerated: update both scripts in that stage.
- After E1: confirm the scripts still run unchanged (`_EFFECT_PLAN` and `_windowed_raw` keep their shape) and say so in the report.
- Whenever the scripts change, re-take the digest on the base commit with the **new** script first, to prove the script change alone does not move the value.

### 12.8 Measurement A: the code you asked for (take it when you have time)

Command `python3 tools/baseline.py live` (the script is the `live` subcommand of `tools/baseline.py`, Appendix B). Needs only `python3` on the Pi, installs nothing, changes nothing. Steps: restart the service (stop, wait 3 s, start); open exactly one preview tab; **run `python3 tools/baseline.py live --raw` once and paste the output into the chat** (it shows the real field names of `/state`; the script was written without seeing them, so it searches for the names anywhere in the answer); then all six knobs at the maximum, wait 10 s, run `python3 tools/baseline.py live http://localhost:5000`; then all knobs at 0, wait 10 s, run it again. Paste both outputs into the chat. They become the live reference in 12.2.

### 12.9 Record table (one row per accepted stage or round; copy the newest row into the progress list)

| Item                        | Date        | Tag / commit      | `tuning.py` hash   | Pixel digest                                                        | Effects sum / whole pipeline at max (ms)                         | FPS at max / idle          | RSS / temperature at max | Notes                                                                                                                                                                                                          |
| --------------------------- | ----------- | ----------------- | ------------------ | ------------------------------------------------------------------- | ---------------------------------------------------------------- | -------------------------- | ------------------------ | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **S8 accepted**             | 17 Dec 2026 | `stage/S8`        | `275a7e187eeade13` | `26e04a98e011eb3979c89bfd`                                          | not measured in this stage (effect code unchanged)               | not measured in this stage | not measured in this stage | Booth lower split (`booth/event.py`, `booth/session.py`, `booth/uploads/{ledger,imagekit,upload_worker,idle_sync}.py`), `server.py` 3,385 to 2,499 lines; Mac sandbox and Pi offline T1/T2/T4/T11 PASS (`--new-modules`); Pi manual checks 1–9 OK. |
| **OPT0 accepted**           | 16 Dec 2026 | `stage/OPT0`      | `275a7e187eeade13` | `26e04a98e011eb3979c89bfd`                                          | 71.85 / 83.48 (default); 82.13 / 84.23 (`--scene real`, info only) | 8.99 / 14.97               | 313.12 MB / 64.2 C       | Realistic scenes (`--scene face\|real`) and B17 timing seeding in `tools/baseline.py`, `tools/record_scene.py` (D88); Pi `scene_digests.real` `59ec3628338bb6a400cbebd5` and live reference updated.              |
| **S7 accepted**             | 15 Dec 2026 | `stage/S7`        | `275a7e187eeade13` | `26e04a98e011eb3979c89bfd`                                          | not measured in this stage (effect code unchanged)               | not measured in this stage | not measured in this stage | Ops split (`ops/shutdown.py`, `ops/health.py`, `ops/power.py`, `current_notice` + `MSG_CAMERA` in `ops/notice.py`, `SHUTDOWN_REASON`/`SHUTDOWN_DETAIL`/`EXIT_CODE` to `state.py`), `server.py` 4,000 to 3,385 lines, Pi offline T1/T4/T11 PASS with the T2 waiver (load order only), `watchdog` subcommand added, Pi manual checks 7/7 PASS. |
| **ENV1 accepted**           | 8 Dec 2026  | `dev`             | `275a7e187eeade13` | `26e04a98e011eb3979c89bfd`                                          | 72.80 / 84.23 and 72.19 / 83.29 (two runs; before 71.40 / 82.92) | 5.83 / see stage file      | see stage file           | one OpenCV headless 5.0.0.93, one pygame-ce 2.5.8; owner waiver for `packet_corruption` (2.11 and 1.97 ms against a 1.86 ms limit)                                                                             |
| **OPT1 accepted**           | 8 Dec 2026  | `dev` (`ba5ab14`) | `275a7e187eeade13` | `26e04a98e011eb3979c89bfd`                                          | 71.93 / 83.80 (same-day before 75.64 / 87.06)                    | 5.80 / 14.90               | 323.69 MB / 63.7 C       | A1, A3, A4 (A5 dropped)                                                                                                                                                                                        |
| **CostRecal accepted**      | 6 Dec 2026  | `dev`             | `275a7e187eeade13` | `26e04a98e011eb3979c89bfd`                                          | 75.49 / 87.11 (midpoint of two runs)                             | 5.55 / 14.90 (median of 3) | 325.66 MB / 63.1 C       | ledger `0c768d564d82eac4623d2586`; Pi warm-up `ba3557c4f70739fcfbb01e30`; manual mid-knob readings 8.67, 7.66, 6.09 fps                                                                                        |
| **E1 accepted**             | 1 Dec 2026  | `dev`             | `e5beba032cba099a` | `26e04a98e011eb3979c89bfd` (Pi); sandbox `d84ed20a07e6e5b9f6b05560` | 76.01 / 87.39                                                    | 5.50 / 14.90               | 331.14 MB / 62.0 C       | ledger `3e516be3cf6de7e3f31cae00`, Pi warm-up `ba3557c4f70739fcfbb01e30`; load order identical pre-E1 vs E1 on the Pi                                                                                          |
| after effects merge, F3, F2 | 22 Nov 2026 | `dev`             | `115a11711d039cdb` | `26e04a98e011eb3979c89bfd`                                          | 75.27 / 86.57                                                    | to be taken                | to be taken              | baseline of this plan; hashes of 26 Nov verified from your files: `server.py` `4b24b9df360ad71a`, `state.py` `e27b5e0586207e8b`, `pygame_display.py` `d0eede399ea8c3f1`, `core/pipeline.py` `efd59a520a6ec37d` |

### 12.10 `pi-check` and `ref`: the checks in one command (D57; updated in v6 on 13 Dec 2026)

- `pi-check <ID> [--before] [--timing] [--live] [--runs N] [--diag] [--label TEXT] [--soak MINUTES] [--sandbox]` runs T1, T2 (with the start-up record), T4 and T11, plus T5 (`--timing`), T6 (`--live`) and T12 (`--soak`), compares with `docs/baseline/reference.json` and prints PASS or FAIL.
- **Where the results go (v6):** into the **tracked stage file** as timestamped, mode-specific blocks (`Pi results (sandbox)` or `Pi results`). Machine-readable comparison values are held in temporary ignored JSON snapshots; the readable stage record remains complete and self-contained.
- **BEFORE:** `--before` appends its timestamped readable result block directly to `docs/stages/<ID>.md` when it runs, including `--live` and `--timing`. It keeps only the ignored `.before_<mode>.json` snapshot temporarily for comparisons; it creates no `.before_<mode>.md`. The AFTER run appends its own block and does not fold or duplicate BEFORE output. If the stage file is absent on the current branch, `pi-check` creates it; the owner must preserve and carry that record onto `stage/<ID>` before changing branches.
- **At the end** `pi-check` prints the exact `git add / commit / push` commands for the stage file, and warns if the working tree has other uncommitted tracked changes (read-only `git status --porcelain`).
- `ref [--update <ID>]`: shows or updates the references. `--update <ID>` takes the latest matching `.pi_result_<mode>_<ID>.json`, falling back to `.before_<mode>.json`, prints a diff old to new for every field, refuses to replace a non-null value by null or empty, and writes only after you type `yes`. By default it changes only digest, disabled effects, labels, ledger digest, warm-up digest and tuning hash; timing and live change only with `--include-timing` / `--include-live` (D69). `--allow-failed` uses a failed result (an on-purpose change); `--sandbox` updates the sandbox section. **Run it on the Mac, never on the Pi** (13.11).
- **Housekeeping (D59):** tests of the tools themselves use a throwaway stage ID and the agent deletes what they create.

---

## 13. Working with agents: the stage record, the baton, templates and `AGENTS.md`

### 13.0 The rule (no exceptions)

**Agents NEVER run `git add`, `commit`, `push`, merge, branch, tag, stash, reset or checkout, and NEVER edit `AGENTS.md`. They change files in your working copy and suggest. You review every change and do all the git work yourself.** Read-only git (`status`, `diff`, `log`, `show`) is allowed.

### 13.1 One stage from start to accepted (D76 to D81)

The stage file `docs/stages/<ID>.md` is **tracked**: it is created on the MacBook, committed by you, pulled by the Pi, completed there, pushed back. **Only one machine writes it at a time (the baton).**

| #   | Who                        | Where | What                                                                                                                                                                                                                                                                                                                                                                                                                                                                                              |
| --- | -------------------------- | ----- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 0   | You                        | Mac   | Start clean: `git switch dev && git pull --ff-only && git status -sb` (must be clean); `git tag pre-<ID> && git push origin pre-<ID>`; `git switch -c stage/<ID> && git push -u origin stage/<ID>`                                                                                                                                                                                                                                                                                                |
| 1   | Agent (prompt A)           | Mac   | Creates `docs/stages/<ID>.md` from the template (13.7): section 1 (brief) and section 2 (proposal, with the OWNER COMMANDS as drop-in blocks). Changes no other file                                                                                                                                                                                                                                                                                                                              |
| 2   | Second agent (prompt B)    | Mac   | Appends section 3 (review)                                                                                                                                                                                                                                                                                                                                                                                                                                                                        |
| 3   | You                        | Mac   | Read; write `APPROVED <ID>`; commit the stage file: `git add docs/stages/<ID>.md && git commit -m "<ID>: proposal approved" && git push`                                                                                                                                                                                                                                                                                                                                                          |
| 4   | Agent (prompt C)           | Mac   | **Before touching code:** `venv/bin/python tools/baseline.py pi-check <ID> --before --sandbox`. The tool appends the BEFORE block directly to the stage file. Implements exactly the proposal. Then `venv/bin/python tools/baseline.py pi-check <ID> --sandbox` (the tool appends the AFTER block to the same file). Writes section 4 (report). No git                                                                                                                                            |
| 5   | You                        | Mac   | Review the diff. `git add <the reviewed files> docs/stages/<ID>.md && git commit -m "<ID>: <short text>" && git push`                                                                                                                                                                                                                                                                                                                                                                             |
| 6   | You                        | Pi    | Run the OWNER COMMANDS block of the proposal **verbatim**, in order: BEFORE on `dev` (the tool appends to `docs/stages/<ID>.md` and keeps only the JSON comparison snapshot). Preserve that stage-file change and ensure its BEFORE block is present on `stage/<ID>` before switching; do not discard it or create a Markdown sidecar. Then `git fetch && git switch stage/<ID> && git pull --ff-only`, run AFTER and the manual checks. `pi-check` appends each block directly to the stage file |
| 7   | You                        | Pi    | Commit and push the stage file only: `git add docs/stages/<ID>.md && git commit -m "<ID>: Pi results" && git push origin stage/<ID>` (fallback if the Pi has no push rights: `scp` the file to the Mac and commit it there; P10)                                                                                                                                                                                                                                                                  |
| 8   | You, then agent (prompt E) | Mac   | `git pull --ff-only` on `stage/<ID>`. The agent reads the timestamped Pi result blocks in the stage file and writes the verdict (PASS/FAIL per test, what is outside a threshold, what you still check by hand) at the end of section 4. No code change                                                                                                                                                                                                                                           |
| 9   | You                        | —     | Write `accepted <ID>` (or amend, with a waiver written in section 8)                                                                                                                                                                                                                                                                                                                                                                                                                              |
| 10  | Agent (prompt F)           | Mac   | Fills the draft of section 8, updates the relevant parts of `docs/BASELINE.md` (including the record table) and `docs/PLAN.md` (relevant parts only, without touching unrelated parts), and lists any suggested `AGENTS.md` changes in section 8. No git                                                                                                                                                                                                                                          |
| 11  | You                        | Mac   | If references change: run `venv/bin/python tools/baseline.py ref --update <ID> [--allow-failed] [--include-timing] [--include-live]` (full diff, `yes`; it reads a matching local JSON result/snapshot, not the Markdown record; 12.10). Do not update references unless that machine-readable input is present and the owner approves. Commit "accept <ID>", then `git switch dev && git merge --ff-only stage/<ID> && git push origin dev`                                                      |
| 12  | You                        | Pi    | **Sync:** `git switch dev && git pull --ff-only && git status -sb` (clean). Now both machines are on the same `dev` commit, with the accepted references, records and code (13.8)                                                                                                                                                                                                                                                                                                                 |

Rollback at any step: on either machine `git switch dev`; after a merge `git revert --no-edit pre-<ID>..dev`, push, pull on the Pi.

### 13.2 Stage brief (the agent writes it at the top of the stage file; the chat is not needed for it)

```
STAGE BRIEF <ID>   plan v6   base: dev @ <hash>   tuning.py hash: <hash>   (agent: no git, no AGENTS.md)
Goal (one sentence):
Files the agent may change:            Files it must not touch:
Decisions already made (with the reason):   Open decisions: none (the agent stops and asks if it finds one)
Names that must stay importable (12.6, facade):
Tests the agent runs (IDs) and the pass rule:        Negative tests (T9):
Phase 1 first: write the Proposal below and wait for APPROVED <ID>.
Stop rule: anything outside the files above is stopped and reported, not done.
```

### 13.3 Report (section 4 of the stage file)

1. Base and result: base commit hash, `tuning.py` hash, SHA-256 and line counts of every changed file, `git status` and `git diff --stat` output (read-only git only).
2. What changed, in plain language, per file.
3. For moves: the move manifest (name, old file and line, new file) and the AST-identity result.
4. The tests: the commands run; the numbers are in section 5 (tool-written), not retyped.
5. Start-up order record and thread manifest before and after (3.5.1, 3.6).
6. Everything found outside the scope, listed and **not done**; suggested changes to `AGENTS.md` and to this plan, as text.
7. What could not be tested and why (always: everything on the Pi).
8. The OWNER COMMANDS (copy of section 2.4, corrected if the implementation changed them).

### 13.4 Review checklist (the reviewer agent or the chat; five minutes for the proposal, again for the report)

- Scope: only the allowed files; no rename; no new dependency; no look change; no new test file (D54, except D88).
- Bodies of moved functions byte-identical (AST result shown, not claimed).
- Digest and L0 values before = after in the sandbox section; `tuning.py` hash identical before and after (unless the stage is a tuning stage).
- No module imports `server`; no rebound name imported by value; no new frame-sized allocation in a hot path.
- The report says what was not tested; no Pi result is claimed that was not measured.
- **The OWNER COMMANDS are drop-in** (exact commands in order, expected output, what to do on failure; Pi and Mac interpreters spelled out).
- Plan sections that this stage makes stale are listed (12.2 reference, 3.1 layout, 8a progress, 12.9 row).

### 13.5 `AGENTS.md` (git-ignored, lives only on your MacBook; its text is Appendix C)

Part 0 applies to every agent, Part A to agents working on the split, Part B to agents adding or tuning effects. **Agents never edit it, they only suggest changes in their report; you update it from the plan.**

### 13.6 Prompts (copy, replace `<ID>`)

**Prompt A (start, session 1):**

```
Read AGENTS.md and docs/PLAN.md (13.1, 13.7, the section for <ID>, 12.0 to 12.10). Stage: <ID>.
Record `git rev-parse --short HEAD` and the sha256 of tuning.py (read-only commands).
Create docs/stages/<ID>.md from the template of plan 13.7: fill section 1 (stage brief) and section 2
(proposal): a 10-line plain-language summary first, open decisions with your recommended default and why,
and section 2.4 OWNER COMMANDS as copy-paste blocks (BEFORE on dev, AFTER on stage/<ID>, manual checks,
commit and push of the stage file) with the exact commands and expected output.
Change NO other file. Never run git commands that write. Never edit AGENTS.md.
Stop and wait for "APPROVED <ID>".
```

**Prompt B (review of the proposal, fresh session 2):**

```
You are a reviewer, not the author. Read AGENTS.md, docs/PLAN.md (13.4 and the section for <ID>) and docs/stages/<ID>.md.
Check the proposal against the checklist and the plan. Append ONLY section 3 (Review) to docs/stages/<ID>.md:
blocking problems, minor problems, anything missed or contradicting the plan, each with a reference. Check that the
OWNER COMMANDS are drop-in. Do not change any other file. Never run git commands that write.
```

**Prompt C (approve and implement, session 1):**

```
APPROVED <ID>. Before changing any code run: venv/bin/python tools/baseline.py pi-check <ID> --before --sandbox
(the tool appends its output directly to docs/stages/<ID>.md; no Markdown sidecar).
Then implement exactly the proposal (if more is needed, stop and amend the proposal first). Afterwards run:
venv/bin/python tools/baseline.py pi-check <ID> --sandbox   (the tool appends its output to the same stage file; do not retype numbers)
Write section 4 (Report, 13.3) and correct section 2.4 if the commands changed. No git commands that write;
do not edit AGENTS.md or docs/PLAN.md.
```

**Prompt D (optional, review of the implementation, fresh session):**

```
You are a reviewer. Compare the working-copy changes (read-only git diff) with the approved proposal in docs/stages/<ID>.md
and the Report. Append ONLY a "4b. Implementation review" block: differences from the proposal, anything outside the scope,
checklist 13.4 results.
```

**Prompt E (Pi results arrived, after your `git pull`):**

```
The Pi results for <ID> are in section 6 of docs/stages/<ID>.md. Compare each with the expected values
(docs/baseline/reference.json, docs/BASELINE.md, plan 12.2, 12.5, D70). Append a "Pi verdict" block at the end of
section 4: PASS or FAIL per test, anything outside a threshold, what I still have to check by hand.
Never invent a Pi result. Do not change code.
```

**Prompt F (after `accepted <ID>`):**

```
accepted <ID>. Fill the draft of section 8 (Acceptance) of docs/stages/<ID>.md: date, base and merge commit (leave the merge
hash empty), accepted references, waivers, follow-ups. At the end of each stage or round, also edit the relevant parts of
docs/BASELINE.md (record table and references) and docs/PLAN.md (relevant parts only, without touching unrelated parts).
List any suggested AGENTS.md changes as text in section 8. No git commands that write.
```

### 13.7 The stage file template (`docs/stages/_TEMPLATE.md` is a copy of this)

````markdown
# <ID>: <title>

> Plan v6. One file per stage; tracked in git. Writers: agents (sections 1 to 4, draft of 8), tools (5 and 6), you (7 and 8).

## 0. Record <!-- updated at acceptance -->

|                               |                                                                  |
| ----------------------------- | ---------------------------------------------------------------- |
| Status                        | proposed / approved / implemented / Pi-checked / ACCEPTED <date> |
| Base                          | dev @ <hash>, tag pre-<ID>                                       |
| tuning.py hash before / after |                                                                  |
| Merge commit                  |                                                                  |

- key results in three to six bullets (digest, ledger, timing, live, waivers)

## 1. Stage brief

(13.2)

## 2. Proposal

### 2.1 Plain-language summary (10 lines)

### 2.2 Scope and exact changes (files, what changes, what does not)

### 2.3 Verification plan (tests T1.., what is not run and why)

### 2.4 OWNER COMMANDS (drop-in)

```bash
# Mac: start (13.1 step 0)
# Pi, BEFORE on dev  (service stopped, clean tree)   expected: ...
# Pi, switch and AFTER (service stopped)              expected: ...
# Pi, live and manual checks (service started, one preview tab)   expected: ...
# Pi, commit and push the stage file                  expected: ...
```

### 2.5 Rollback

### 2.6 Risks and open decisions (with recommended defaults)

## 3. Review (second agent)

## 4. Report (agent) and Pi verdict (agent, after the Pi record)

## 5. Sandbox record (MacBook) <!-- written by pi-check --sandbox; do not edit -->

## 6. Pi record <!-- written by pi-check on the Pi; do not edit -->

## 7. Manual runs and diagnostics <!-- owner: paste or append outputs here, never in separate .txt files -->

## 8. Acceptance (owner; agent drafts)

Date, accepted references, waivers (with wording), follow-ups, plan sections made stale.
````

### 13.8 What "brought up to date with the accepted stage" means (checklist after step 12)

On **both** machines: `git status -sb` is clean and `git log --oneline -1` shows the same commit on `dev`; `docs/baseline/reference.json` and `docs/BASELINE.md` carry the accepted values; `docs/stages/<ID>.md` shows ACCEPTED in section 0; the stage branch can be deleted (`git branch -d stage/<ID>` on both, `git push origin --delete stage/<ID>`); local caches (`.before_*`, `.pi_result_*`) may stay. If the Pi's environment changed (ENV1 type), the stage file says so in section 8 and `docs/OPERATIONS.md` (S12) is updated later.

### 13.9 Which files are tracked

| Path                                           | In git?                                               | Written by                                                           |
| ---------------------------------------------- | ----------------------------------------------------- | -------------------------------------------------------------------- |
| `docs/stages/<ID>.md`                          | **yes**                                               | agents (1 to 4), tools (5, 6), you (7, 8)                            |
| `docs/stages/_TEMPLATE.md`                     | yes                                                   | the template of 13.7                                                 |
| `docs/baseline/reference.json`                 | yes                                                   | `ref --update` only (you)                                            |
| `docs/BASELINE.md`                             | **yes** (v5)                                          | the agent at acceptance (prompt F)                                   |
| `docs/stages/.before_*`, `.pi_result_*`        | no (ignored caches)                                   | the tools                                                            |
| `docs/stages/*.txt`, `docs/stages/temp-files/` | no (ignored); append the content to section 7 instead | you                                                                  |
| `docs/PLAN.md`                                 | **yes**                                               | the planning chat, and the agent at acceptance (relevant parts only) |
| `AGENTS.md`, `CLAUDE.md`, ...                  | no                                                    | you                                                                  |

`.gitignore` lines for v5 (replace the old `docs/stages/` and `docs/BASELINE.md` lines):

```
docs/stages/.before_*
docs/stages/.pi_result_*
docs/stages/*.txt
docs/stages/temp-files/
```

### 13.10 One-time migration to v5 (you, in this order)

**MacBook**

1. Copy the consolidated files into `docs/stages/` (delete the old duplicates `ENV1_PERF-E6_DISP0.md`, `E2-PLAN.md`, `*_manual.txt`, `temp-files/`; their content is inside the consolidated files). Add `_TEMPLATE.md`.
2. Edit `.gitignore` as in 13.9. Put the v5 `AGENTS.md` text into your local `AGENTS.md` and this plan into `docs/PLAN.md`.
3. `git status -sb -uall` must show only `.gitignore`, `docs/stages/*.md` and `docs/BASELINE.md`. Then:
   `git add .gitignore docs/stages docs/BASELINE.md && git commit -m "docs: one tracked record per stage (plan v5)" && git push origin dev`
   **Pi** (service stopped)
4. `cd ~/glitchbooth && git status -sb` and look at what is modified or untracked.
5. Move the local copies away so they cannot block the pull: `mv docs/stages ~/stages_pi_backup_9dec` (and, if `docs/BASELINE.md` exists as an untracked file, `mv docs/BASELINE.md ~/BASELINE_pi_backup.md`).
6. `git pull --ff-only && git status -sb` (clean) and `ls docs/stages`.
7. Check push rights: `git remote -v` and `git push --dry-run origin HEAD`. If it fails, create a deploy key with write access (or use the `scp` fallback of step 7 in 13.1).

### 13.11 Rules for conflicts and recovery

1. The stage file is append-mostly: a section is rewritten only by its owner. If you see conflict markers (`<<<<<<<`), do not let an agent resolve them silently: keep both sides, remove the markers by hand, commit.
2. A Pi result that was written to the wrong file or branch is moved by hand into section 6 of the right file; sidecars (`.before_*`, `.pi_result_*`) are only caches and may be deleted.
3. Never run `ref --update` on the Pi (it would modify a tracked file there); do it on the Mac after the Pi record is pulled.
4. If both machines edited the stage file by mistake, the later one is rebased by hand: take the Pi's section 6 and the Mac's other sections.

---

## 14. S12 and S13 in detail: documentation, final cleanup, open-sourcing

Timing: S12 and S13 start **after the split (S6 to S11) and your effects tuning are finished** (D52). Purpose of S12: after S11 the code is finished; S12 makes it **understandable and safe to hand over** (to you in six months, to a new agent, to another person). It changes **no behaviour**. Work is done by an agent from this section; you test the commands on the Pi.

### 14.1 Deliverables: four files (D59), tracked in git; `docs/PLAN.md` stays local; `docs/stages/` and `docs/BASELINE.md` are tracked since v5 (see S13 item 4b)

| File                   | Content                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                          | Rule                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                 |
| ---------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------- |
| `README.md`            | What the booth is and the hardware it needs. Fresh install on a new Pi (OS, packages, `.venv`, dependency list, the `.env` keys with one line each, systemd unit install, groups and permissions the unit needs). Daily use: start, stop, **restart (works since F3)**, logs, where captures go, how to update (`git pull --ff-only`, stop, start), how to roll back. Troubleshooting table (login prompt after a crash, upload pending, printer absent, camera stale).                                                                                                                                                                                                                                                                                                          | every command is run once by the agent (sandbox part) and by you (Pi part)                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                           |
| `docs/OPERATIONS.md`   | The event-day checklist (moved here from the README, the README keeps a short pointer); configuration (the `.env` variables as a table, `tuning.py` sections); the service (unit file, **sudoers rules and tty behaviour: the booth uses `sudo -n` for `systemctl`, `chvt` and `kbd_mode`; the F3 restart fix and the shutdown rescue rely on it**); **restart and stop rules (F3)**; logs and where they are; the control page, `/api/health` and `/state`; recovery (unresolved uploads, the pending list, faults); the print and upload switches; **how to back up the runtime data before an event** (`job_switches.json`, `pending_uploads.txt`, `unresolved_uploads.txt`, `last_fault.json`, the telemetry log, `captures/` and `saved/`); what to do when something fails | verified by running the commands                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                     |
| `docs/ARCHITECTURE.md` | The final layout tree; the dependency rules and the measured graph (regenerated from the code by the proof tools, not typed); ownership contracts; the shared-state table (rebound names, who writes, who reads); the startup order and the thread manifest; the facade manifest; the effects ledger chapter (the settings table, checker, how to add an effect); the upload ledger formats (`id                                                                                                                                                                                                                                                                                                                                                                                 | slug`, `LEGACY_LEDGER_SLUG`); the health and watchdog design; the job switches (F2) **Also holds (as sections, no separate files):** the effect catalogue **generated from `EFFECT_SETTINGS`** (name, label, knob, cost, window, warm-up, description, tunables) with its regeneration command; how the pipeline and the governor work; the testing notes (the tools of section 12, the comparison rules 12.0, the test list and thresholds, the final reference values from your local `docs/BASELINE.md`); the decisions log (D1 to the last, with reasons) and the backlog with its final status. | each generated table carries the line `generated by `tools/proof.py <subcommand>` on <date>; regenerate, do not edit` |
| `CONTRIBUTING.md`      | Branches, stages and proposals, the lane rules, the agent rules text (from your local `AGENTS.md`, which stays git-ignored), coding conventions (Python 3.13, black 88, no caches), and **the changelog** (one short entry per stage and fix round with dates and tags, from 8a)                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                 | you update it from the plan                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                          |

### 14.1a How the agent writes the documents (rules for S12)

- **Read the code, do not guess.** Every statement is traceable to a file and line (kept in a working note); where the code differs from the plan, the code is the truth and the text follows it.
- **Generate what can go stale:** the module map, the shared-state table, the effect catalogue and the `.env` table come from subcommands of `tools/proof.py` (AST, the settings table) with a one-line regeneration command; hand-written text only for explanations. No new tool file: extend `proof.py`.
- **Run every command** written in a document once (sandbox or Pi) and keep the output in the working note; a command that was not run is not documented.
- Short sections, tables for facts, Mermaid for flows (a capture from button to print and upload; the ledger and idle sync; the frame loop; shutdown and restart); plain language first, details after; say what a thing is for before how it works; name the exceptions (`telemetry.py` stays at the top level; the moire overlay is not a knob effect).
- The booth's screens and messages are Turkish and the documents are English: quote the Turkish strings only where needed.
- **Review loop:** you read one document at a time; a fresh agent that has never seen the project follows `README.md` and `docs/OPERATIONS.md` literally on a spare SD card or a fresh clone and reports where it got stuck.

### 14.2 Final code cleanup (B9 and friends; each is a separate small change that you commit, T4 must stay equal)

- Unused imports in `server.py` and the moved modules (about 178 counted after S5; re-count by script).
- Dead `global` declarations; dead constants (`DRIFT_ROLL_*` in `tuning.py`, the five old tables after E1).
- Stale comments: pointers to `print_booth_receipt()` in `server.py`, the header table of `state.py` (it names functions by their old places), `settings.py`, `.env.example`, docstrings that say "moved from server.py unchanged".
- No `TODO` without an owner and a plan entry.
- The facade stays (the project never removes it, section 4).

### 14.3 Final verification (the end gate)

1. **Fresh-clone test** (sandbox): clone the repo into an empty folder, create a venv from the documented dependencies, run T1 and T2, run the three baseline scripts: the sandbox digest equals the sandbox digest taken at Task 0 plus any approved effects change.
2. **Fresh-clone test on the Pi** (a scratch folder, not the live one): T1, T2, T4 against the reference.
3. **Full functional matrix** (section 7): every effect alone and combined, knobs min and max, invalid tuning value, camera and serial unplug, network off and on, upload retry and unresolved recovery, print failure and retry, delete, gallery reprint, QR, both switches ON and OFF, shutdown during capture, print and upload, `systemctl restart`/stop/start/kill -9/reboot, several browser viewers, PC standalone run (without the screen).
4. **Final live baseline** (T5, T6): compared with the Task 0 / E1 reference; any difference is explained in `docs/BASELINE.md`.
5. **Docs check:** every file path, command, constant and function name written in the docs exists (`tools/proof.py docs` greps them); the README's install steps are followed once on a clean SD card or clean user account if you have time (optional, recommended before the first public event).

### 14.4 Closing steps of S12

Tag `split-complete` on `dev`; merge `dev` into `main`; keep `pre-*` tags; remove only the stage branches you are sure about; update 8a. Afterwards the project is in "maintenance" mode: new effects follow Part B, any code move follows Part A, any new feature gets its own proposal.

### 14.5 S13: open-sourcing preparation (a goal, D52; each point is checked by an agent and decided by you)

S13 follows the normal two phases (proposal, `APPROVED`, implementation). Checklist:

1. **Secrets.** Search the whole git history (not only the current files) for keys, tokens and passwords (for example `IK_PRIVATE_KEY`); anything found is rotated (a new key is issued) because it is already exposed; only `.env.example` stays in the repo. An agent may search with read-only commands; you do any history rewriting yourself, if it were ever needed.
2. **Personal and branding data.** Hard-coded names, social handles, the website domain, event names (receipt text, `EVENT_SLUG` examples such as `testfest`): move them to settings or document them as examples.
3. **Assets and licences.** The sound files in `static/sounds` (the root `sounds/` duplicate with 36 wav files was removed in the effects merge): who owns them, is there a licence, or replace them; fonts, images, the receipt design; licences of the libraries the booth uses, with a notice file.
4. **Privacy.** Photos of people (`captures/`, `saved/`, `captures_naked`, the telemetry log) are git-ignored: confirm none is in the history; document what the booth keeps and for how long.
   4b. **Tracked stage files and `docs/BASELINE.md`** contain local paths, host names, session notes and chat transcripts: decide whether they stay in the public repo, move to a private branch, or are cleaned before publishing.
5. **Licence (P9).** You choose; then `LICENSE` and headers if needed.
6. **Repository hygiene.** `.gitignore` checked, no caches, a reproducible install (`requirements.txt` with pinned versions and the Python version), and a clean clone must run on a PC without hardware (the standalone mode) and the README must say so.
7. **CI (P8), optional.** (`.github/` is currently in `.gitignore`, added by the code-review-graph tool: it must be un-ignored before a CI file can be committed.) A small automatic checker that GitHub runs on its own computers on every push: it runs `py_compile` and the static checks of `tools/proof.py` and shows a green or red mark. It needs no hardware, cannot touch your booth, and only reads the code. You decide.
8. **Support statement.** What is supported (Raspberry Pi 5, Python 3.13), what is experimental, how to report a problem.
9. **Final gate.** T12 soak test on the final code and the fresh-clone tests of 14.3.

---

## 15. Things you may have overlooked (so you do not have to remember them)

1. **A digest from the sandbox and one from the Pi are two different numbers.** Never compare them with each other (P3). The Pi value is the booth reference; the sandbox value is only for before/after on the same machine.
2. **Every change of effects needs new references** (digest, timing, live): 12.4. A stage must never start on a stale reference.
3. **`AGENTS.md` is not in git.** Its text is kept in Appendix C and mirrored to `docs/`; if the MacBook is lost, nothing is lost.
4. **Real event checklist** (14.1): `EVENT_SLUG` equal to the website's slug, ImageKit folders, receipt text, print contrast. The receipt text moves in S9; the pointer comments must be fixed then.
5. **Cost weights and the governor.** `compute_effect_intensity` clamps the sum of cost weights at 1.0 and the governor reduces the frame rate by that value. With 17 effects the sum can saturate; weights should follow measured milliseconds (T5). The expected frame rate at all knobs maximum is near or below 10 fps (12.2); Measurement A will show.
6. **Stats names are history.** Renaming one splits the statistics of 1,329 and growing captures; the wiring text stored with each capture also changes whenever the wiring changes.
7. **Endpoint names change in S10** (blueprints), not only URLs (7a).
8. **Leftovers decided by you** (P6): the final look of the PRINTS/UPLOADS marks (D31), the on-screen manual text about the QR (D36).
9. **Backups:** `PreF2` and `pre-effects-merge` are your rollback points; keep them until S12 is done.
10. **Sudoers and the tty** (`sudo -n` for `systemctl`, `chvt`, `kbd_mode`) are what the F3 restart fix and the shutdown rescue rely on: they must be written down in `docs/OPERATIONS.md` (S12), and any change to the unit file or the sudoers rules needs your approval.
11. **Back up the runtime data before an event** (`job_switches.json`, the pending and unresolved lists, `last_fault.json`, the telemetry log, `captures/`, `saved/`): they are git-ignored, so git does not protect them. S12 documents how.
12. **Open-sourcing (S13)** needs a secret scan of the whole git history and a check of who owns the sound files before anything is made public.
13. **Usage economy:** the chat is only for decisions and review; paste reports, not code; ask the agent to fit its report in the 13.3 format so you do not have to explain anything twice.

---

## 16. Performance, display and environment work (inputs of 2 and 6 Dec 2026; D71 to D73)

Local inputs, not in the repo (other agents' reports, read by me on 6 Dec): `glitchbooth-effects-optimization-report.md`, `glitchbooth-performance-and-display-plan.md`, `glitchbooth-pi-evidence-addendum.md`, the three py-spy profiles. Referenced there but not seen by me: `OPT1.md`, `glitchbooth-95ms-investigation.md`.

### 16.1 What the Pi evidence says (measured on the booth unless marked)

- **Threads at all knobs max:** the display thread (main thread) runs at 99 % of a core, the effect loop at only 72 to 73 %; at idle the display still uses 83 to 86 % of a core. The booth process is at about 180 % of 400 %; two cores are idle. **No throttling:** `get_throttled` 0x0, ARM clock about 2.4 GHz, no under-voltage lines.
- **Python lock (py-spy `--gil`, 30 s):** held 30 % of the time at idle and 43 % at max; the display thread holds it 28 to 30 % of the time (71 to 93 % of all lock time), the effect loop only about 11 %.
- **Derived (inference):** the loop takes about 180 ms at max against about 90 ms of isolated work. Of the missing ~90 ms about 41 ms is the same work running slower (cache and memory pressure) and about 49 ms is waiting (probably the lock). **Hypothesis, not proven:** removing the display's load could take max-knob FPS from 5.5 toward the governor's 10 fps ceiling; effect work (Tier A and B) is worth only 3 to 4 ms of 87.
- **Packages:** both `opencv-python` 4.13.0.92 and `opencv-python-headless` 5.0.0.93, and both `pygame` 2.6.1 and `pygame-ce` 2.5.8 are installed (each pair shares one folder). What runs: **OpenCV 5.0.0 (headless) and pygame-ce 2.5.8**; every reference you took (digest, timing, live) was taken with exactly these.
- **Screen:** the hardware surface is landscape 1368 x 768; the program draws a portrait 768 x 1365 canvas, fills, rotates and blits it every tick (up to 60 per second). The system cannot rotate for the booth.

### 16.2 Candidate stages (each its own proposal with `APPROVED`; the order is your decision, 16.4)

| Stage   | Content                                                                                                                                                                                                                                                                                                 | Digest / look                                                           | Window                      |
| ------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------- | --------------------------- |
| ENV1    | Package clean-up on the Pi: back up `.venv`, uninstall all four packages, reinstall only `opencv-python-headless==5.0.0.93` and `pygame-ce==2.5.8`, `pip check`, `requirements.txt` lists each once (the `requirements.txt` edit is a project file: stage routine). Rollback: restore the saved `.venv` | pixel digest must be identical, timing and live within the usual limits | window                      |
| PERF-E6 | Throwaway Pi experiment: lower the display tick target for one run and watch loop-thread CPU and FPS (reverted, nothing committed)                                                                                                                                                                      | none                                                                    | any quiet moment            |
| DISP0   | Measure the display tick (time per tick, how many ticks redraw an unchanged picture)                                                                                                                                                                                                                    | none                                                                    | any time                    |
| DISP1   | Cache rendered text, lower the tick rate (D1 + D3 of the display plan)                                                                                                                                                                                                                                  | screen identical                                                        | window                      |
| DISP2   | Redraw only on change, then draw directly in the landscape orientation (D2, D4)                                                                                                                                                                                                                         | screen identical                                                        | window                      |
| DISP3   | GPU drawing or a separate display process (D6, D7)                                                                                                                                                                                                                                                      | screen identical                                                        | only if a large gap remains |

**Status 14 Dec 2026:** ENV1, PERF-E6, DISP0, DISP1, and DISP2 are all done and merged.

### 16.3 Rules for display and environment stages (D71 to D73)

1. **D71, lanes.** `pygame_display.py` is a lane S file but these stages are not split stages: they follow the merge-window rule (Read first, lanes point 5): never between a split stage's BEFORE and its acceptance; S9 and its soak test fully blocked. After a display merge FPS changes, so the live reference is re-taken (same-day pair, D61) before the next split stage starts.
2. **Facade.** The display reads names from `server` (38 today). A display stage must not add reads from `server`; new needs come from `state` or from names already in the facade. `proof.py facade` before and after; S7 keeps `server.current_notice` re-exported.
3. **The screen is part of the product (R2, aesthetics first).** DISP1 and DISP2 keep the screen identical; any visible change needs your written approval; the proposal shows a before/after check of the screen on the Pi.
4. **One at a time.** Effect work and display work change the same measurement (live FPS at max), so each has its own BEFORE and AFTER; the display is measured by thread CPU at idle and at max, and by FPS at max (T6, `--diag`).
5. **D72, environment.** ENV1 changes the Pi's installed packages, not the repository; it is done by you with the backup and the checks above and is documented in `docs/OPERATIONS.md` (S12). All later references assume the one OpenCV and one pygame left after it.
6. **D73, py-spy.** `py-spy` is an external diagnostic tool on the Pi, not a project dependency: never in `requirements.txt`, never imported by the booth.

### 16.4 Decisions (7 Dec 2026)

1. **Priority: B (D74).** ENV1, PERF-E6 and DISP0 now; DISP1 and DISP2 in merge windows alongside S6 and later; DISP3 only if a large gap remains.
2. **PERF-E6 approved** as a throwaway Pi experiment (`TARGET_FPS = 60` at line 79 of `pygame_display.py`, used by `clock.tick(TARGET_FPS)` at line 965; changed on the Pi for one run, then reverted with `git checkout -- pygame_display.py`; nothing committed).
3. **Order on the Pi (D75):** (1) OPT1 verification, BEFORE on `dev` (E2 state) and AFTER on `stage/OPT1`, back to back; (2) ENV1; (3) PERF-E6. Never mix an environment or display change into a BEFORE/AFTER pair. DISP0 (agent, sandbox) can run in parallel at any time.
4. **Stacking limiter and weakening** stay with the effects work (later).

---

## Appendix A. History: what changed since v1 (kept from v2.2)

**v2.2 (15 Nov 2026, after S3, S4 and S5 were accepted).** What building and testing taught us, now written into the plan:

- S3 (accepted 13 Nov): `state.py` holds 16 rebound names and 21 never-rebound shared objects; `server.py` imports it as `shared_state` because it has a route function `state()` (D14); `telemetry.init_telemetry` stays in `server.py` (D15); the four single-owner names `NAKED_FRAME_BUFFER`, `FROZEN_PRINT_BUFFER`, `printer_hardware_lock`, `cache_file_lock` are in `state.py` as listed and may move to their owners in S8 and S9 (D16); `last_button_state` is private to the frame loop; the facade sits at the end of `server.py`.
- S4 (accepted 14 Nov): `ops/fsutil.py` (3 functions) and `ops/notice.py` (3 session-notice functions). **Plan correction:** `current_notice` is not a leaf (it needs `pending_power_action`, `POWER_ACTION_MESSAGES`, `camera_is_fresh`, `MSG_CAMERA`), so it stays in `server.py` until S7 (D18). S4 also added heartbeat ages to `/api/health` (`heartbeats`, D19); the monitor itself is unchanged and a missing display heartbeat is still not warned about (D20).
- S5 (accepted 15 Nov): new `core/scale.py` for the knob helper `n` (D22); the nine `_acts_*` predicates live with their effects because the effects call them (D23); the startup calls `init_ascii_tiles()`, `rebuild_effect_plan()`, `_check_effect_tables()` stay in `server.py` at their exact positions (D24); one commit (D25); `initialize_crt_mask` moves to `core/effects/crt.py`.
- Gates: the plan's "governor FPS state" does not exist as a signal. FPS is read from `frame_id` with exactly one preview page open (it counts encoded preview frames; a permanent `loop_fps` is backlog item B7, low priority, D26). Pass thresholds for S5: FPS at least 90% of S4, RSS at most 10 MB above, CPU temperature at most 3 C above (D27). Pixel-identity of the effects is checked on the Pi itself, before and after (D28).
- Proposal rules from the audits (apply to every later proposal): diff statistics and counts come from one script over the exact files and are cross-checked (added minus removed equals the line-count change); every count names its unit; manifests are derived by AST from the real file, never typed; a gate is never replaced silently (the gap and what closes it are stated); every claim is checked against the current plan version.
- Static proof gets two more items (section 7): dynamic name lookups (`globals()` and string lookups) are searched and covered, and every rebound private global is shown to be used in exactly one file.

**v2.1 (after your answers):** D4, D9, D11, D12, D13 accepted; `ACTIVE_SESSION` duplicate removed from 3.3; `PREVIOUS_FAULT` decided (shared state, no accessor); startup-order record made a required part of every stage proposal (3.5); import-time rows for `OMP_NUM_THREADS`, `cv2.setNumThreads`, `import telemetry` and `app = Flask(...)` added to 3.5; Flask `root_path` effect and the ledger startup scan of `"."` added to the facts. v2 changes:

Checked against the source with a call-graph and a rebinding inventory made on my computer (AST, nothing run on the booth):

- Dependency graph corrected (booth->ops, ops->hardware, a shared file helper and the notice mechanism in the wrong layer).
- State inventory corrected: v1 listed names that are never rebound or are private to one module (section 3.3).
- Stage order corrected: v1 moved `background_loop` before the camera, knob and ops code it depends on. That would have forced a circular import through `server.py` (section 7).
- Facade manifest corrected: 34 server attributes, not 35 (v1 counted the text "server.py" in comments and missed two `getattr` lookups).
- Path inventory completed (`last_fault.json`, ledger files, directories created at import).
- Feed switch specified in detail (section 5).
- Success is no longer measured in lines. A decision checkpoint after Tier A was added (section 7). A 7,000-line `server.py` stays an acceptable outcome if the split does not pay for itself.
- Testing right-sized to your rule: static proof on my side, existing signals only on the booth, no new hooks.

Decisions recorded: D1 `tuning.py` at the root; D2 boundary accepted and refined in S2 (what `.env` controls lives in `settings.py`, plain values you edit live in `tuning.py`); D3 the startup check runs at the end of `tuning.py` and its code stays inside that file (no `tuning_guard.py`); tunables are applied by restart only (no live switching), so effects may import tuning values by name; D5 per-module logger names; D6 relative directories anchored to the project folder; D7 feed default ON, confirmation when switching OFF, feature last; D8 frame-loop tidy skipped.

Superseded in v2.4: the old section 6.1 (adding an effect, three places), the old Checkpoint A agenda (section 10) and the roadmap v2.3 (section 11), including its B3 diagnosis (now fixed by F3). Nothing else was dropped.

## Appendix B. Baseline scripts: now in `tools/baseline.py` (one copy only)

The three scripts that this appendix used to hold as text (script B timing, script C pixel digest, script A live reading) are the subcommands `timing`, `digest` and `live` of `tools/baseline.py`, together with `ledger`, `pi-check` and `ref` (Task 0 to 0d). The file in the repo is the only copy, so the text cannot drift. Commands (on the Pi, service stopped unless stated):

```
LOG_DIR=/tmp/gb_check .venv/bin/python tools/baseline.py digest      # script C: expected 26e04a98e011eb3979c89bfd
LOG_DIR=/tmp/gb_check .venv/bin/python tools/baseline.py timing      # script B
python3 tools/baseline.py live --raw                                 # script A, service running, one preview tab
LOG_DIR=/tmp/gb_check .venv/bin/python tools/baseline.py pi-check <ID> [--before] [--timing]   # 12.10
```

The original shell versions are in `MERGE_effects_and_baseline.md` (section 4) and in the git history of `tools/`.

## Appendix C. `AGENTS.md` (the current text: copy it into your local, git-ignored `AGENTS.md`)

```
The project is a photo-booth kiosk on a Raspberry Pi (camera, glitch effects, thermal printer, ImageKit upload, Flask pages, pygame screen). The owner is a designer, not a programmer: explain in plain language, define jargon, keep it short.

The plan is `docs/PLAN.md`; "plan 13.3" means section 13.3 of it. If this file and the plan disagree, say so and ask the owner.

<!-- code-review-graph MCP tools -->

## MCP Tools: code-review-graph

**This project has a knowledge graph. Start with the code-review-graph
MCP tools to narrow scope, then read the source.** The graph is cheaper than scanning files and gives you structural context (callers, dependents, test coverage) that file search cannot.

### When to use graph tools FIRST

- **Exploring code**: `semantic_search_nodes_tool(include_source=True, expand_neighbors=True)`
- **Understanding impact**: `get_impact_radius_tool` instead of manually tracing imports
- **Code review**: `detect_changes_tool` + `get_review_context_tool` instead of reading entire files
- **Finding relationships**: `query_graph_tool` with callers_of/callees_of/imports_of/tests_for
- **Architecture questions**: `get_architecture_overview_tool` + `list_communities_tool`

### Verify in the source

- Answer from `include_source=True, expand_neighbors=True`; read a file only if truncated.
- Do not change code from graph output alone: for any non-trivial change,
  read the implementation and the relevant tests before concluding.
- Verify the exact source when touching behavior, database logic, migrations, retries, fallbacks,
  recovery, or compatibility code.
- When the graph and the source disagree, the source wins. The graph may be stale.
- An empty graph result can mean "not indexed" or "not statically visible", not "does not exist".

### Key Tools

| Tool                             | Use when                                               |
| -------------------------------- | ------------------------------------------------------ |
| `detect_changes_tool`            | Reviewing code changes — gives risk-scored analysis    |
| `get_review_context_tool`        | Need source snippets for review — token-efficient      |
| `get_impact_radius_tool`         | Understanding blast radius of a change                 |
| `get_affected_flows_tool`        | Finding which execution paths are impacted             |
| `query_graph_tool`               | Tracing callers, callees, imports, tests, dependencies |
| `semantic_search_nodes_tool`     | Finding functions/classes by name or keyword           |
| `get_architecture_overview_tool` | Understanding high-level codebase structure            |
| `refactor_tool`                  | Planning renames, finding dead code                    |

### Workflow

1. The graph auto-updates on file changes (via hooks).
2. Use `detect_changes_tool` for code review.
3. Use `get_affected_flows_tool` to understand impact.
4. Use `query_graph_tool` pattern="tests_for" to check coverage.
<!-- /code-review-graph MCP tools -->

OTHER GENERAL RULES FOR AGENTS AND TASK-SPECIFIC RULES ARE LISTED BELOW.

## Part 0: rules for every agent

1. **GIT AND AGENTS.md: the owner's rule, no exceptions. You NEVER run git add, commit, push, merge, branch, tag, stash, reset, checkout or any other git command that writes, and you NEVER edit AGENTS.md.** You change only the files related to the task you were given, and do not touch any other file without the owner's permission. The owner reviews every change and does ALL git work. Read-only git (status, diff, log, show) is allowed. If you think AGENTS.md should change, write the suggested text in your report. AGENTS.md also means GEMINI.md, CLAUDE.md etc. for the purposes of this repo.
2. **Proposal first, in the tracked stage file.** Unless the brief gives you the go-ahead without a proposal, create `docs/stages/<ID>.md` from the template of plan 13.7 and write the Stage brief and the Proposal in it (scope, exact changes, move manifest, start-up record, verification plan and what is not run, rollback, risks, questions with defaults, and the **OWNER COMMANDS**: every owner or Pi step as a copy-paste block with the exact commands, the expected output lines and what to do on failure; never just "run T2 and paste the numbers"). Change no project file until the owner writes `APPROVED <ID>`. Then implement exactly the proposal; if more is needed, stop and amend it. Append your Report (plan 13.3) to the same file. **The stage file is tracked in git and travels with the code** (the owner commits it, the Pi pulls it): it is the single record of the stage. Do not create other files for the same stage.
3. **Scope.** Work only on the task in the brief. Anything outside it (a bug, a cleanup, a better idea) is listed in your report and not done. The owner decides every change of scope.
4. **Environment.** On the Mac always use `/Users/gelerli/Desktop/glitch-booth-git/venv/bin/python` (Python 3.14.6, NumPy 2.4.4); `.venv/` is a different environment: never use it, nor the system Python, on the Mac. On the Pi the booth Python is `.venv/bin/python` (3.13.5). You run on the MacBook in a sandbox. You cannot reach the Raspberry Pi, the camera, the printer, the serial port or ImageKit. Never claim a Pi result; list what you could not test.
5. **Protected, never read, print, edit or commit:** `.env*` (secrets, IK_PRIVATE_KEY), `captures*/`, `saved/`, `naked_archive/`, `pending_uploads.txt`, `unresolved_uploads.txt`, `job_switches.json`, `last_fault.json`, `telemetry/`, `logs/`, and any recorded test clip or realistic scene of the owner (kept outside the repo).
6. **No new dependencies, no look changes, no renames** of functions, constants or files unless the brief says so. **Conventions:** the Pi runs Python 3.13 (the Mac may be newer: no newer-only syntax); black formatting at 88 columns, imports sorted isort-style, new code lines within 88 columns; comments in plain English; no checked-in caches (`__pycache__`, `.DS_Store`).
7. **Hot path.** The frame loop, the effects and the display run about 10 to 15 times per second on a Pi 5. No new frame-sized allocation per frame, no new thread, no new queue hop, no logging per frame, no import-time side effects (no thread, file access or log line when a module is imported).
8. **Tests.** The tests are two files: `tools/baseline.py` and `tools/proof.py` (one subcommand per job)(exception D88 - third tool file `tools/record_scene.py` by owner). Extend them when a stage needs it; never add a test file per stage or per fix (at most one extra file, and only if the Proposal asks for it and the owner approves). Run what the brief lists (plan section 12: T1, T2, T3, T4, T7, T9, T11) with the same `tuning.py` before and after and paste real output in the report. Never edit a reference value (digest, timings) yourself. Sandbox test results are appended by `tools/baseline.py pi-check <ID> --sandbox` as timestamped `Pi results (sandbox)` blocks in the stage file (tool-written; do not paste or retype numbers by hand). Tests of the tools themselves use a throwaway stage ID (for example `tmp-test`); delete the stage file and any `.before_*.json` they create afterwards, so only real stages leave a file in `docs/stages/`.
9. **A bad configuration value must never kill the booth** (it switches the feature off and logs a [CONFIG] line). Test this when you add or change a value.
10. **Stop rule.** If something does not match the plan (a line count, a hash, a name), stop and report instead of guessing.
11. **Roles.** The *author* session writes the stage file and implements; a *reviewer* session only appends a Review section and changes nothing else. A Pi result is never invented: use only what `pi-check`, the owner or the stage file contain, and write PASS or FAIL against the reference (`docs/BASELINE.md`, plan 12.2 and 12.5).
12. **Paths and generated files.** Paths come only from `config/paths.py` (anchored, no relative paths). Never create or leave generated or local files in the working copy: `__pycache__`, `.DS_Store`, logs, captures, `.env*`, `job_switches.json`, binary assets. The owner's approval is needed before touching the unit file, the sudoers rules, `.env` handling or any website-facing name (statistics names, URLs).
13. **When blocked,** stop, write the question with the evidence (output, file and line) in the stage file, and ask the owner; the owner may take it to a planning chat.
14. **One writer at a time (the baton).** The stage file has owners per section: agents write sections 1 to 4 and the draft of section 8; tools write sections 5 (MacBook, sandbox) and 6 (Pi); the owner writes the acceptance. Never edit a section that belongs to the other machine or to the owner. The baton passes by the owner's push and pull; if the stage file arrives with conflict markers, stop, keep both sides, and tell the owner.
15. **Owner commands must be drop-in.** In every proposal and report, give the Pi and owner steps in fenced bash blocks in execution order (BEFORE on `dev`, AFTER on `stage/<ID>`, manual checks, commit and push of the stage file), with the expected result of each step. Use the Pi's `.venv/bin/python` and the Mac's `venv/bin/python` explicitly.

## Part A: agents working on the server split (stages S6 to S12)

Goal: split `server.py` into modules with identical behaviour. Rules:
1. **Move, do not rewrite.** Function bodies stay byte-identical; move them with a script (cut and paste by tool), never retype. Same names, same order of module-level statements where order matters.
2. **Strict leaf-first.** A module moves only after everything it calls already lives in its final place. No module imports from `server.py`, not even temporarily. `server.py` only exports to `pygame_display.py` through the facade.
3. **Shared state.** Names rebound while the booth runs live in `state.py` and are always used as `state.NAME` (never `from state import NAME` for a rebound name). Table in plan 3.3.
4. **Do not redistribute logic** to make a move easier (the serial connect code and `CameraThread` creation stay inside `background_loop`).
5. **Facade.** The 36 direct plus 2 `getattr` names that `pygame_display.py` reads from `server` must stay resolvable; derive the list by AST from `pygame_display.py`, never type it. `UI_FRAME_SEQ` and `DISPLAY_HEARTBEAT` are forwarded to `state` (reads and writes).
6. **Startup order** and the thread manifest (name, target, daemon, arguments, start order) are recorded before and after and must match (plan 3.5.1, 3.6). Import order dependencies keep their comments.
7. **Static proof** (plan section 7, the subcommands of `tools/proof.py`): AST identity of every moved definition; undefined names in every new module; free-name report; rebinding check; layering greps; dynamic lookups (`globals()`, `getattr`, string-keyed lookups) shown to resolve in the new module; every rebound private global used in exactly one new file or in `state.py`; diff statistics by script.
8. **No effect code or tuning is changed** in a split stage: the pixel digest must be equal before and after.
9. Moved code keeps its dead `global` lines (byte-identical rule); list them for the cleanup (B9).
10. The baseline scripts import `server` and use names listed in plan 12.6: keep them importable from `server`, or update the scripts in the same stage and prove the digest is unchanged.
- **Module loggers.** Moved code gets the logger `glitchbooth.<package>.<module>` (for example `glitchbooth.ops.health`); log texts stay identical.
- **Print and upload are separate jobs with independent switches (F2).** Keep the gates and keep the modules separate (hardware, ops, uploads, printing): this is a requirement for future devices.
- **Do not** add test or harness hooks to `server.py`; reformat or tidy moved code; fix "while you are there" things (write them in your report).

## Part B: agents adding effects or tuning them

Files: `core/effects/<name>.py` (the effect), `tuning.py` (all numbers you may tune), `core/pipeline.py` (the engine; do not edit unless the brief says so).

**B.1 Adding or arranging effects (valid after E1 is accepted; plan 6.4 is the master text, the owner updates this copy from it)**
Everything about how effects are arranged is in `tuning.py`: `EFFECT_ORDER` (processing order, later = on top), `KNOB_ATTACHMENTS` (knob 0 to 5 -> effect names; the first name of a knob is its shown primary) and `EFFECT_SETTINGS` (one row per effect: window, cost, skip warm-up, label, stats name). The booth finds each effect's code by name: `core/effects/<name>.py` with `apply_<name>` and `_acts_<name>`.
- **New effect:** (1) new file `core/effects/<name>.py` with `_acts_<name>(raw_knob)` (true only where the effect changes the picture; false at 0) and `apply_<name>(raw_knob, current_time)` (raw_knob is 0 to 1023 after the window), its own preallocated buffers, no import of the forbidden list (B.3); (2) in `tuning.py`: its constants block (including its `*_ACTIVE_ABOVE`), guard rows in `_FEATURE_LIMITS` / `_CRASH_LIMITS` for any value that could crash the booth (zero divisors, array sizes, counts), its name in `EFFECT_ORDER`, its name on a knob in `KNOB_ATTACHMENTS`, and one `EFFECT_SETTINGS` row with a **new, never-renamed stats name**; (3) start from `core/effects/_template.py` (copy it; it is never loaded as an effect); (4) run `tools/proof.py effects`, T1, T2, T4, T11. Nothing else is edited. Scripts read the plan through the public `effect_plan()`, never `_EFFECT_PLAN`.
- **Reorder / change a window / several effects on one knob / move an effect to another knob / take one off the knobs:** edit only the list or the settings row named in plan 6.4.
- The digest **changes** on purpose for any of these: report the new sandbox digest and which edit caused it; the owner approves the new reference.
- Cost (plan 6.5a): report the expected cost (T5 on the Pi is the owner's) and suggest a `cost` from the measured milliseconds so the governor reacts correctly. Skip warm-up (plan 6.5): default `False`; `True` only for a heavy effect.

**B.2 Interim checklist until E1 is accepted** (today's twelve places): the effect file; in `core/pipeline.py` one import, an entry in `_ACTING` and one in `EFFECT_HANDLERS`; in `tuning.py` the effect's constants and its entry in `EFFECT_ORDER`, `KNOB_ATTACHMENTS`, `EFFECT_COST_WEIGHT`, `EFFECT_LABELS`, `EFFECT_STATS_NAME`, optionally `EFFECT_KNOB_WINDOW` and `EFFECT_SKIP_DURING_WARMUP`, and guard rows. Missing entries are reported only for four tables at startup, so check all of them yourself. Owner will delete this block after E1 is accepted; if E1 is already accepted and this block is still here, ignore it.

**B.3 Rules for every effect**
- Imports only: standard library, `numpy`, `cv2`, `PIL`, `core.scale`, `core.noise`, `core.palettes`, `state` (for `MUTABLE_PROCESSING_BUFFER`), `tuning`. If adding or rewriting an effect needs another import, ask the owner. **Forbidden:** `server`, `ops`, `config`, `booth`, `web`, `hardware`, `telemetry`, `pygame`, `flask`, `serial`, `requests`, `core.pipeline`, another effect.
- Write the result in place into `MUTABLE_PROCESSING_BUFFER`; keep scratch buffers at module level; no per-frame allocation of frame-sized arrays; no logging per frame.
- **Deterministic:** randomness only through `np.random` / `np.random.default_rng` (the digest script seeds them); time only from the `current_time` argument; never `time.time()` as a seed or the `random` module. Otherwise the pixel digest is unstable and useless.
- The knob contract: 0 to 1023; `acts` and the handler's early return must agree; `EFFECT_STATS_MIN_KNOB` decides when an effect counts in the statistics.
- Never rename a `stats_name`; changing a `label` is allowed (test phase) and changes the knob panel and the wiring text stored with each capture.
- Budget: at all knobs maximum the effect code of the whole pipeline took 86.6 ms on the Pi (22 Nov) against 100 ms of the 10 fps cap. A new effect that adds cost must say how much; the cost weights should follow the measured milliseconds (the governor clamps the sum at 1.0).
- Tuning only changes numbers in `tuning.py` (the settings table is in `tuning.py`, plan 6.4). After any tuning change: T1, T2, T4 (new reference needs the owner's approval), T5 on the Pi.

**B.4 Report** (plan 13.3) plus: the effect's cost estimate, the new digest, the labels list, the wiring label, and a 5-line "how to test it on the booth" for the owner.

**B.5 Effects merge gate** (before an effects change is merged into `dev`; you list the evidence in your report, the owner decides and merges)
1. `py_compile` of every file (T1); the import is clean, no `[CONFIG]` warning (T2); `tools/proof.py` layering, imports-exist, cycles, loggers and side-effects all PASS (T3).
2. **Old effects stay pixel-identical when a new option is OFF**: name the option and show the unchanged digest of the affected scenes. Any intended look change is written down.
3. On the Pi (the owner runs them): digest (T4), time per effect (T5), live reading (T6), and a 10 to 15 minute run with no `[HEALTH]` line. List the exact commands.
4. A global that is rebound (declared `global`) is used in exactly one file. A module logger is allowed (`glitchbooth.core.effects.<name>`); no logging call, file access or thread at import.
```
