# Task0: Task 0 to 0g: baseline tools, pi-check, ref, static checks, diagnostics

> One consolidated record per stage (plan v5, section 13). Merged on 9 Dec 2026 from the MacBook and Pi copies; nothing was removed, sections were renamed (`Pi results (sandbox)` became `Sandbox results (MacBook)`).

## 0. Record

| | |
|---|---|
| **Status** | DONE (all sub-tasks accepted/committed, 28 Nov - 6 Dec 2026) |

- Task 0: tools/baseline.py and tools/proof.py, sandbox references, L0 block
- 0b: pi-check and ref
- 0c: --before sidecar fix, scratch copy skips protected files
- 0d: imports-exist, cycles, loggers, side-effects
- 0e: safe `ref --update <ID>` (null protection)
- 0f: sys.modules load order, capture-count normalisation, --runs medians, --allow-failed, `ledger --tables` removed
- 0g: `pi-check --live --diag`, NO PREVIEW TAB message, `ref --update` leaves timing/live unchanged unless asked

---

## A. Stage brief, proposal, report and sandbox record (MacBook)

## 1. Base and Result

- **Base commit:** `8f593a74845a5297d022eac18093816ea0bd8f7e` (`dev`)
- **`tuning.py` hash (first 16 hex of SHA-256):** `115a11711d039cdb` (1,337 lines)
- **Verified starting files (unchanged):**
  - `server.py`: 4,393 lines, `4b24b9df360ad71a`
  - `tuning.py`: 1,337 lines, `115a11711d039cdb`
  - `state.py`: 158 lines, `e27b5e0586207e8b`
  - `pygame_display.py`: 1,009 lines, `d0eede399ea8c3f1`
  - `core/pipeline.py`: 327 lines, `efd59a520a6ec37d`
- **New files created:**
  - `tools/baseline.py`
  - `tools/proof.py`
  - `docs/BASELINE.md`
  - `docs/baseline/ledger_tables_before.json`
  - `docs/stages/Task0.md`
- **No existing project file was modified.**

## 2. What Changed (Plain Language)

- **`tools/baseline.py`**: Single measurement script with four subcommands:
  - `digest`: Runs 275 fixed synthetic frames through the full pipeline and prints a 24-character fingerprint (pixel digest), disabled effects, and knob labels.
  - `timing`: Measures how many milliseconds each effect and the whole pipeline take per frame.
  - `live`: Uses only Python's standard library to poll `/state` on a running booth and compute live FPS, memory RSS, and CPU temperature (with `--raw` to inspect field names).
  - `ledger`: Computes a 60-vector equivalence digest over the pipeline accessors and plan tuples (`--tables` dumps the 7 effect tables + 3 guard tables from `tuning.py`; `--warmup` runs 12 frames at all knobs 1023 to verify warm-up skip behaviour).
- **`tools/proof.py`**: Single static-verification script with nine subcommands (`ast-identity`, `undefined`, `free-names`, `rebinding`, `layering`, `dynamic`, `startup`, `facade`, `diffstat`). Each prints `PASS` or `FAIL` and exits non-zero on `FAIL`.
- **`docs/BASELINE.md`**: Records the sandbox reference digests, environment versions, `tuning.py` hash, Pi reference values (Plan 12.2), and the first record-table row (Plan 12.9).
- **`docs/baseline/ledger_tables_before.json`**: JSON snapshot of the 7 effect tables and 3 guard tables from `tuning.py` before E1.
- **`docs/stages/Task0.md`**: This report.

### Sandbox Dependencies & Import Check

`import server` worked in `./venv/bin/python` (Python `3.14.6`) without needing any hardware stubs. Key packages present in `venv`:

- `numpy` `2.4.4`, `opencv-python` (`cv2`) `4.13.0`, `pillow` (`PIL`) `12.2.0`, `Flask` `3.1.3`, `waitress` `3.0.2`, `requests` `2.34.0`, `python-dotenv` `1.2.2`, `python-escpos` `3.1`, `pyserial` `3.5`, `qrcode` `8.2`, `pygame-ce` `2.5.8`.
- `pyflakes` is not installed in `venv`, so `tools/proof.py undefined` uses a built-in standard-library AST scope analyzer (and automatically uses `pyflakes` if installed).

## 3. Move Manifest / AST Identity

N/A — no booth code was moved or modified in Task 0.

## 4. Tests and Real Outputs

### T1: `py_compile` of all Python files

```
$ ./venv/bin/python -m py_compile server.py state.py tuning.py pygame_display.py telemetry.py tools/baseline.py tools/proof.py core/*.py core/effects/*.py config/*.py ops/*.py
(exit code 0, no output)
```

### T2: Import `server` in scratch copy (`/tmp/gb_scratch`)

```
$ LOG_DIR=/tmp/gb_check ./venv/bin/python -c "import server; print('imported; disabled effects:', sorted(server.DISABLED_EFFECTS))"
... [CONFIG] IK_PRIVATE_KEY is not set in the .env file: uploads are OFF, captures stay in the pending list
... [CONFIG] Glitch Booth beta 04
... [TELEMETRY] Restored 0 historical captures.
... ASCII font loaded.
imported; disabled effects: []
```

### T4: Sandbox Pixel Digest (`tools/baseline.py digest`, two separate processes)

```
Run 1: frames 275 pixel digest d84ed20a07e6e5b9f6b05560
       disabled effects: []
       labels: ['ASCII Matrix', 'Signal Drift', 'Posterize', 'Scanline Ridge', 'Pixel Damage', 'Chroma Shift']
Run 2: frames 275 pixel digest d84ed20a07e6e5b9f6b05560
       disabled effects: []
       labels: ['ASCII Matrix', 'Signal Drift', 'Posterize', 'Scanline Ridge', 'Pixel Damage', 'Chroma Shift']
```

Both runs are identical (`d84ed20a07e6e5b9f6b05560`). As expected (Plan P3), this differs from the Pi digest (`26e04a98e011eb3979c89bfd`) due to different platform/NumPy/OpenCV versions.

### T11: Ledger Equivalence (`tools/baseline.py ledger`, two separate processes)

```
Run 1: ledger vectors 60 digest 3e516be3cf6de7e3f31cae00
Run 2: ledger vectors 60 digest 3e516be3cf6de7e3f31cae00
Warmup Run 1: warmup frames 12 pixel digest 52085fa024a839a02323b545
Warmup Run 2: warmup frames 12 pixel digest 52085fa024a839a02323b545
Tables: wrote /Users/gelerli/Desktop/glitch-booth-git/docs/baseline/ledger_tables_before.json (10 tables)
```

### T7 & T3: `tools/proof.py` (all 9 subcommands)

- `ast-identity`: `PASS ast-identity` (5 files parsed cleanly, 157 top-level defs)
- `undefined`: `PASS undefined` (45 files checked using `ast-scope`)
- `free-names`: `PASS free-names (core/pipeline.py, 11 definitions)`
- `rebinding`: `PASS rebinding` (43 files checked, 36 `global` declarations)
- `layering`: `PASS layering` (43 files checked against Plan 3.4)
- `dynamic`: `PASS dynamic` (24 `globals()`/`getattr()` lookups listed across 43 files)
- `startup`: `PASS startup`
- `facade`: `PASS facade (38/38 resolved)` (36 direct + 2 `getattr`: `ARCHIVE_DIR`, `COUNTDOWN_CORNER`)
- `diffstat`: `PASS diffstat`

## 5. Start-up Order Record & Thread Manifest (`tools/proof.py startup`)

Key import-time operations in `server.py`:

- `L19`: `from config.paths import ...` -> `L33`: `load_dotenv(ENV_FILE, override=False)`
- `L37`: `import cv2` -> `L39`: `cv2.setNumThreads(1)`
- `L77`: `from ops.logging_setup import ...` -> `L84`: `setup_logging()`
- `L87`: `app = Flask(__name__)`
- `L454`: `from state import ...`
- `L1072`: `init_ascii_tiles()`
- `L1498`: `rebuild_effect_plan()` -> `L1501`: `_check_effect_tables()`

Thread starts / worker configs:

- `worker_configs` (`L3667`): `UploadWorker` (`upload_queue_worker`), `PrintWorker` (`print_worker`), `TelemetryWorker` (`telemetry_worker`) (plus `TelemetryQueueConsumer`, `TelemetryCloudSyncWorker`, `IdleSyncWorker`, `BackgroundLoop` appended dynamically)
- `CameraThread` (`L2620`), `WaitressWebServer` (`L3704`), `UnitCheck` (`L3714`), `NetworkStatusWorker` (`L3716`), `PowerAction` (`L4148`, `L4222`), `CleanUpload` (`L2506`, `L2594`), `CaptureStorage-<id>` (`L2885`).

## 6. Out of Scope / Notes

- `.gitignore` already had a pre-existing unstaged modification (`M .gitignore`) before Task 0 started; left untouched.
- `pyflakes` is not installed in `./venv`; `proof.py undefined` falls back to its built-in AST scope analyzer.
- No suggested changes to `AGENTS.md` or `docs/PLAN.md`.

## 7. What Could Not Be Tested

- Anything on the Raspberry Pi hardware (camera, thermal printer, serial knobs, ImageKit upload, `systemd` service).
- Pi start-up record (`12.3a`), Pi `digest`, Pi `timing`, and Measurement A (`tools/baseline.py live`).

## 8. Pi Commands for the Owner

After pulling the new files onto the Pi:

1. **Start-up record BEFORE (12.3a)** (service stopped):
   ```bash
   sudo systemctl stop glitchbooth.service
   LOG_DIR=/tmp/gb_check .venv/bin/python -X importtime -c "import server" 2> /tmp/importtime_before.txt
   ```
2. **Verify `tools/baseline.py` on the Pi** (service stopped):
   ```bash
   LOG_DIR=/tmp/gb_check .venv/bin/python tools/baseline.py digest
   # Expected: frames 275 pixel digest 26e04a98e011eb3979c89bfd
   LOG_DIR=/tmp/gb_check .venv/bin/python tools/baseline.py ledger
   LOG_DIR=/tmp/gb_check .venv/bin/python tools/baseline.py ledger --warmup
   ```
3. **Measurement A (12.8)** (service running, one preview tab open):
   ```bash
   sudo systemctl start glitchbooth.service
   python3 tools/baseline.py live --raw
   # Set all 6 knobs to 1023, wait 10s:
   python3 tools/baseline.py live http://localhost:5000
   # Set all 6 knobs to 0, wait 10s:
   python3 tools/baseline.py live http://localhost:5000
   ```

---

# Task 0b Report: `pi-check` and `ref` Subcommands

## 1. Base and Result

- **Base commit:** `8f593a74845a5297d022eac18093816ea0bd8f7e` (`dev`)
- **`tuning.py` hash (unchanged):** `115a11711d039cdb` (1,337 lines)
- **Changed/created files:**
  - `tools/baseline.py` (extended with `pi-check` and `ref`)
  - `docs/baseline/reference.json` (created with Pi 12.2 + Sandbox Task 0 references)
  - `docs/BASELINE.md` (added "How to Use `pi-check`")
  - `docs/stages/Task0.md` (appended this Task 0b section)
- **No booth code was modified.**

## 2. What Changed (Plain Language)

- **`tools/baseline.py`**:
  - Added `pi-check <ID> [--before] [--timing] [--live] [--soak MINUTES] [--sandbox]`: refuses to run offline checks if `glitchbooth.service` is active (unless `--sandbox`); runs T1 (`py_compile`), T2 (import + 12.3a start-up record & bootlog diff), T4 (`digest`), T11 (`ledger` & `ledger --warmup`), optional T5 (`--timing`), interactive T6 (`--live`), and T12 (`--soak`); appends a `## Pi results` section to `docs/stages/<ID>.md`.
  - Added `ref [--update] [--sandbox]`: prints `docs/baseline/reference.json`; `--update` measures current values and writes only after explicit `'yes'` confirmation.
- **`docs/baseline/reference.json`**: Stores accepted `pi` references (from Plan 12.2, with `live` and Pi `ledger_digest`/`warmup_digest` as `null` until measured on Pi), `sandbox` references (from Task 0), and `before` snapshots.
- **`docs/BASELINE.md`**: Added the "How to Use `pi-check`" section with Plan 13.6 step 5 commands.

## 3. Tests and Real Outputs

- **T1 (`py_compile tools/baseline.py`):** exit 0.
- **T7 (`tools/proof.py facade`):** `PASS facade (38/38 resolved)`.
- **`tools/baseline.py ref`:** printed `docs/baseline/reference.json` cleanly.
- **`ref --update` declined (`no`):**
  ```
  Type 'yes' to write docs/baseline/reference.json: Aborted: reference.json unchanged.
  ```
- **`pi-check Task0b --sandbox --before` (in scratch copy):**
  ```
  PASS T1 py_compile
  PASS T2 import + startup
  PASS T4 digest
  PASS T11 ledger + warmup
  Appended results to /private/tmp/gb_task0b_test/docs/stages/Task0b.md (PASS)
  ```
- **`pi-check Task0b --sandbox` (in scratch copy):**
  ```
  PASS T1 py_compile
  PASS T2 import + startup
  PASS T4 digest
  PASS T11 ledger + warmup
  Appended results to /private/tmp/gb_task0b_test/docs/stages/Task0b.md (PASS)
  ```
- **`pi-check Task0b --sandbox` with deliberately wrong `digest` (`000000000000000000000000`):**
  ```
  PASS T1 py_compile
  PASS T2 import + startup
  FAIL T4 digest
  PASS T11 ledger + warmup
  Appended results to /private/tmp/gb_task0b_test/docs/stages/Task0b.md (FAIL)
  EXPECTED EXIT 1
  ```

## 4. What Could Not Be Tested

- `systemctl is-active glitchbooth.service` on the real Pi.
- Live Pi `/state` and `/api/health` endpoints (`--live`, `--soak`), and Pi T5 (`--timing`).

## 5. Pi Commands for the Owner

1. Record the initial Pi L0 references (`ledger_digest`, `warmup_digest`) into `docs/baseline/reference.json`:
   ```bash
   sudo systemctl stop glitchbooth.service
   LOG_DIR=/tmp/gb_check .venv/bin/python tools/baseline.py ref --update
   ```
2. Run a stage check with `pi-check`:
   ```bash
   LOG_DIR=/tmp/gb_check .venv/bin/python tools/baseline.py pi-check <ID>
   ```

---

# Task 0c Report: `--before` Fix, Secret Exclusion Fix, pyflakes Re-run

## 1. Base and Result

- **Base commit:** `8f593a74845a5297d022eac18093816ea0bd8f7e` (`dev`)
- **`tuning.py` hash (unchanged):** `115a11711d039cdb` (1,337 lines)
- **Changed files:**
  - `tools/baseline.py` — Problem 1 fix + Problem 2 fix
  - `docs/baseline/reference.json` — removed `"before"` key
  - `docs/BASELINE.md` — updated "How to use pi-check" section
  - `docs/stages/Task0.md` — appended this Task 0c section
- **No booth code was modified.**

## 2. What Changed (Plain Language)

**Problem 1 fix (`--before` wrote to `reference.json`):**

- `pi-check --before` now writes the BEFORE snapshot to `docs/stages/.before_<mode>.json` (which is in `.gitignore`). It never calls `_save_refs` and never modifies `reference.json`.
- A subsequent `pi-check <ID>` (without `--before`) reads `.before_<mode>.json`. If the `stage` field matches the given ID, it uses the snapshot for the module-order and boot-log diffs. If the stage does not match (or the file is missing), it prints a note — `no BEFORE for <ID>: run with --before first` — and continues normally.
- `_load_refs()` no longer creates a `"before"` key (and silently drops any legacy one it finds).
- `docs/baseline/reference.json` had its `"before": {"pi": {}, "sandbox": {}}` key removed.

**Problem 2 fix (`_make_scratch_copy` could copy secrets):**

- `_make_scratch_copy(tmp_dir, source=None)` now skips every protected name from the AGENTS.md list: `.env`, `.env.example`, `pending_uploads.txt`, `unresolved_uploads.txt`, `job_switches.json`, `last_fault.json`, plus prefix checks (`.env*` and `captures*`), in addition to the directories already excluded (`saved`, `naked_archive`, `telemetry`, `logs`).
- `source` parameter added (defaults to `ROOT_DIR`) for testability.

**pyflakes re-run (item 3):**

- No code change needed; `proof.py undefined` already auto-detects pyflakes.
- With pyflakes now installed, it reported: `checked 45 file(s) using pyflakes` — PASS.

## 3. Tests and Real Outputs

### T1: `py_compile`

```
$ ./venv/bin/python -m py_compile tools/baseline.py tools/proof.py
(exit code 0, no output) → T1 PASS
```

### Secret exclusion test (throwaway folder)

```
files in scratch: ['a.py', 'subdir', 'subdir/b.py']
SECRET EXCLUSION PASS
```

Files `.env`, `.env.local`, `.env.example`, `job_switches.json`, `pending_uploads.txt`,
`unresolved_uploads.txt`, `last_fault.json`, `.git/`, `captures/x.jpg` were all excluded; `a.py` and `subdir/b.py` were present.

### `pi-check --sandbox --before` (reference.json sha unchanged)

```
sha before:  916d7b692a65ab32b8f07c04d6a60ec8393ef4404a44c9f1f2f9ca6e13989626
BEFORE snapshot written to .../docs/stages/.before_sandbox.json
PASS T1 py_compile
PASS T2 import + startup
PASS T4 digest
PASS T11 ledger + warmup
Appended results to .../docs/stages/Task0c.md (PASS)
sha after:   916d7b692a65ab32b8f07c04d6a60ec8393ef4404a44c9f1f2f9ca6e13989626
reference.json UNCHANGED: PASS
```

`.before_sandbox.json` exists (2,187 bytes).

### `pi-check Task0c --sandbox` (non-before, same stage ID)

```
PASS T1 py_compile
PASS T2 import + startup
PASS T4 digest
PASS T11 ledger + warmup
Appended results to .../docs/stages/Task0c.md (PASS)
sha after:   916d7b692a65ab32b8f07c04d6a60ec8393ef4404a44c9f1f2f9ca6e13989626
reference.json UNCHANGED: PASS
```

### Wrong stage ID prints a clear note (no crash)

```
$ pi-check OtherID --sandbox
no BEFORE for OtherID: run with --before first (found stage='Task0c' in .before_sandbox.json)
PASS T1 py_compile
PASS T2 import + startup
PASS T4 digest
PASS T11 ledger + warmup
```

### Corrupted digest → FAIL (exit 1), reference.json restored

```
PASS T1 py_compile
PASS T2 import + startup
FAIL T4 digest
PASS T11 ledger + warmup
Appended results to .../docs/stages/Task0c.md (FAIL)
sha: 916d7b692a65ab32b8f07c04d6a60ec8393ef4404a44c9f1f2f9ca6e13989626   ← restored, identical
Corrupted test exit code: 1 (expected 1) → PASS
```

### Task 0 references still reproduce

```
frames 275 pixel digest d84ed20a07e6e5b9f6b05560        ✓
ledger vectors 60 digest 3e516be3cf6de7e3f31cae00        ✓
warmup frames 12 pixel digest 52085fa024a839a02323b545   ✓
```

### `tools/proof.py undefined` (now using pyflakes)

```
  checked 45 file(s) using pyflakes
PASS undefined
```

(Previously reported `ast-scope (pyflakes not installed)`; now confirms `pyflakes` backend.)

### `tools/proof.py facade`

```
  direct (36): [...]
  getattr (2): ['ARCHIVE_DIR', 'COUNTDOWN_CORNER']
  total manifest names: 38
PASS facade (38/38 resolved)
```

### `git status -s`

```
 M .gitignore   ← pre-existing, untouched
?? docs/
?? tools/
```

No booth file appears in the diff.

## 4. Out of Scope / Notes

- `docs/stages/Task0c.md` was created automatically by `pi-check --sandbox --before` during testing; it contains the auto-appended Pi results sections and may be deleted or ignored by the owner.
- The `.before_sandbox.json` file created during testing lives in `docs/stages/` (git-ignored); it is not committed.

## 5. What Could Not Be Tested

- Pi-side `--before` / non-before run (actual `git pull` scenario, confirming `git status` stays clean on the Pi).
- `pi-check` without `--sandbox` (requires `systemctl` on the Pi).

## 6. Pi Commands for the Owner

After pulling:

```bash
sudo systemctl stop glitchbooth.service
LOG_DIR=/tmp/gb_check .venv/bin/python tools/baseline.py pi-check <ID> --before
# → writes docs/stages/.before_<mode>.json (git-ignored; git status stays clean)

LOG_DIR=/tmp/gb_check .venv/bin/python tools/baseline.py pi-check <ID>
# → reads .before_<mode>.json and runs T1/T2/T4/T11
```

---

# Task 0d Report: Static Import, Cycle, Logger, and Side-effect Checks

## 1. Scope and Result

Added four static-only subcommands to `tools/proof.py`: `imports-exist`,
`cycles`, `loggers`, and `side-effects`. The existing nine subcommands remain
unchanged. No booth file, new tool file, `.gitignore`, or reference file was
changed.

Changed files: `tools/proof.py`, `docs/BASELINE.md`, and this appended report.
The base remains `8f593a74845a5297d022eac18093816ea0bd8f7e` (`dev`); the
`tuning.py` hash remains `115a11711d039cdb`.

## 2. What Changed

- `imports-exist` uses AST to verify `from X import NAME` imports from project
  modules, including names exposed by imports and package submodules. It also
  reports missing names imported from `tuning` by `server.py`.
- `cycles` builds the module-level project import graph and prints imports
  inside functions separately as lazy imports.
- `loggers` checks literal `logging.getLogger("...")` calls against
  `glitchbooth.<module path>`. Known pre-existing exceptions are printed but do
  not fail: `glitchbooth` in `ops/logging_setup.py` and
  `glitchbooth.display` in `pygame_display.py`.
- `side-effects` checks only statements that execute during import. On `core/`
  it passed with no findings and no exceptions. `ASCII font loaded.` is inside
  `init_ascii_tiles()` in `core/effects/ascii_matrix.py`; it is emitted by the
  `server.py:1072` call, not by importing that effect module.
- The `core/` rule in `layering` now forbids all requested roots:
  `server`, `booth`, `web`, `hardware`, `ops`, `config`, `telemetry`, `pygame`,
  `flask`, `serial`, `escpos`, `qrcode`, and `requests`.

## 3. Sandbox Tests and Real Output

### T1

```text
$ ./venv/bin/python -m py_compile tools/proof.py
(exit code 0, no output)
```

### New checks on current code

```text
$ ./venv/bin/python tools/proof.py imports-exist
  checked 43 file(s) against 43 project module(s)
  names server.py imports from tuning that no longer exist: none
PASS imports-exist

$ ./venv/bin/python tools/proof.py cycles
  checked 43 project module(s)
  lazy imports: none
PASS cycles

$ ./venv/bin/python tools/proof.py loggers
  KNOWN: ops/logging_setup.py:202: logger 'glitchbooth', expected 'glitchbooth.ops.logging_setup'
  KNOWN: ops/logging_setup.py:123: logger 'glitchbooth', expected 'glitchbooth.ops.logging_setup'
  KNOWN: ops/logging_setup.py:132: logger 'glitchbooth', expected 'glitchbooth.ops.logging_setup'
  KNOWN: pygame_display.py:31: logger 'glitchbooth.display', expected 'glitchbooth.pygame_display'
PASS loggers (4 known exception(s))

$ ./venv/bin/python tools/proof.py side-effects core
PASS side-effects (core, 25 file(s), 0 known exception(s))
```

### Negative tests in `/private/tmp/gb-proof-negative.Tz3PaH` only

```text
$ .../imports/tools/proof.py imports-exist
  MISSING: core/bad_import.py:1: from tuning import DOES_NOT_EXIST: name does not exist
FAIL imports-exist (1 issue(s))

$ .../cycles/tools/proof.py cycles
  CYCLE: config.a -> config.b -> config.a
FAIL cycles (1 cycle(s))

$ .../loggers/tools/proof.py loggers
  MISMATCH: core/wrong_logger.py:3: logger 'glitchbooth.wrong', expected 'glitchbooth.core.wrong_logger'
FAIL loggers (1 mismatch(es))

$ .../side-effects/tools/proof.py side-effects
  SIDE EFFECT: core/side.py:1: module-level side effect: print('x')
FAIL side-effects (1 finding(s))
```

Each negative command exited 1 as required. The throwaway files never entered
the repository.

### Existing checks

```text
ast-identity: PASS ast-identity
undefined: PASS undefined (45 files, pyflakes)
free-names: PASS free-names (core/pipeline.py, 11 definitions)
rebinding: PASS rebinding (43 files, 36 global declarations)
layering: PASS layering (43 files)
dynamic: PASS dynamic (24 lookups across 43 files)
startup: PASS startup
facade: PASS facade (38/38 resolved)
diffstat: PASS diffstat
```

### Task 0 sandbox references

```text
frames 275 pixel digest d84ed20a07e6e5b9f6b05560
ledger vectors 60 digest 3e516be3cf6de7e3f31cae00
warmup frames 12 pixel digest 52085fa024a839a02323b545
```

All three match the Task 0 sandbox references.

## 4. Start-up and Thread Manifest

Not affected: this task changes only static analysis and documentation. The
existing `startup` command passed and printed the unchanged manifest.

## 5. Outside Scope, Not Done

- No booth code was changed.
- No missing import, cycle, non-exception logger mismatch, or core import-time
  side effect was found on the current code.
- The pre-existing `.gitignore` modification remains untouched.
- No Pi test was run; these checks are static and sandbox-only.

## 6. Pi Checklist

No Pi test is required. If desired after the owner deploys this tool-only
change, run the four new `tools/proof.py` subcommands from the project folder;
they do not import booth modules or access hardware.

---

# Task 0e Report: Safe `ref --update`

## 1. Base and Result

- Changed file: `tools/baseline.py`
- Appended report: `docs/stages/Task0.md`
- No booth code or reference file was changed.
- `.before_pi.json` is not present in this sandbox snapshot.

## 2. Why the Pi Proposal Was Null

`cmd_ref()` previously ran `digest`, `ledger`, and `ledger --warmup` directly
for a Pi update. On the Mac that path measured from the wrong environment
and/or could not run the real Pi commands. `_parse_*_out()` therefore returned
`None`, but `cmd_ref()` still printed and offered to write those null values.
The old syntax also did not require or validate a stage ID.

## 3. Fix

- `ref --update <ID>` now requires the stage ID.
- `--sandbox` remains available as `ref --update <ID> --sandbox`.
- Updates use the latest passing `pi-check` sidecar for the exact stage and
  mode, or `.before_<mode>.json` only when it contains the same stage ID.
- The command prints old -> new for digest, disabled effects, labels,
  ledger digest, warmup digest, timing, tuning hash, and live values.
- It refuses null or empty replacement values, wrong-stage snapshots, and
  missing stage IDs.
- It asks for `yes` only after the source and diff have been printed.
- `ref` without `--update` still prints `reference.json` unchanged.

Passing `pi-check` runs now write a git-ignored stage sidecar in
`docs/stages/.pi_result_<mode>_<stage>.json`. Its values are only used after
the overall result passed.

## 4. Sandbox Throwaway Tests

```text
$ python3 tools/baseline.py ref
reference JSON displayed; exit 0

$ python3 tools/baseline.py ref --update
Ref update refused: a stage ID is required.
exit 1

$ ref --update WrongStage
Ref update refused: stage ID mismatch.
No reference values were changed.
exit 1

$ ref --update Task0
Value source: .before_pi.json for stage Task0
Diff printed for all 8 fields.
No: aborted, reference.json unchanged.
Yes: Pi values were written in the throwaway copy.
exit 0

$ ref --update Task0 --sandbox
Value source: .before_sandbox.json for stage Task0
Diff printed for all 8 fields.
No: aborted, reference.json unchanged.
exit 0

$ ref --update Task0 with null digest or empty labels
Ref update refused.
No reference values were changed.
exit 1
```

The throwaway tests used temporary copies of `reference.json` and
`.before_<mode>.json`; they were deleted after testing.

## 5. What Could Not Be Tested

- A real Pi `pi-check` pass and `.before_pi.json`.
- Real Pi timing and live measurements.
- Camera, printer, serial knobs, ImageKit, and `systemd`.

---

# Task 0f — Plan Reference Clarification

## Owner Clarification

Section 7a at `docs/PLAN.md` lines 444–461 has no Task 0f or CostRecal rows.
Task 0f is mentioned in the progress table at line 553; CostRecal is described
under section 6.5a and decision D49. The owner directed me to follow the
detailed task brief for both jobs; the plan was not edited.

**owner's note: later (after this note above was appended to this file) the missing rows were provided and checked against the earlier work done and necessary changes were made to the CostRecal.md but not to Task0.md**

## Task 0f Report

### Base and result

- **Base revision:** `74231e02687d28901b28bdd59f756a313e35713a`.
- **`tuning.py` SHA-256 prefix:** `e5beba032cba099a` (1,276 lines; unchanged).
- **Files changed:** `tools/baseline.py`, `docs/BASELINE.md`, this report;
  deleted `docs/baseline/ledger_tables_before.json`.
- **No change:** `tuning.py`, `tools/proof.py`, `docs/PLAN.md`,
  `docs/baseline/reference.json`, and `AGENTS.md`.
- **Tool SHA-256 / lines:** `tools/baseline.py`,
  `851e9df46d31fc388b2a1f2901017af933c29561901dfb20f9fd60487e72538f`,
  1,373 lines.
- **Baseline-doc SHA-256 / lines:** `docs/BASELINE.md`,
  `f7dd7e5edb1d493743206d05fea9cc113cf628f964c8c9c3ade9d031319bdb86`,
  133 lines. This document and stage notes are local/ignored.
- **Scoped `git status --short`:**
  ```
   D docs/baseline/ledger_tables_before.json
   M tools/baseline.py
  ```
- **Scoped `git diff --stat`:**
  ```
   docs/baseline/ledger_tables_before.json | 585 --------------------------------
   tools/baseline.py                       | 374 ++++++++++++++------
   2 files changed, 266 insertions(+), 693 deletions(-)
  ```
- `git diff --check` passed. No Git write commands were run.

### Changes

- `tools/baseline.py` now records the in-repository module load order from
  `sys.modules` in the `sys_modules_order` BEFORE field; it excludes
  `venv/` and `.venv/`. The prior `-X importtime` list remains as a
  diagnostic. If an older BEFORE snapshot lacks the new key, the module-order
  comparison is noted and skipped, not failed.
- Startup log comparison replaces the historical-capture number with
  `Restored <COUNT> historical captures.`.
- `pi-check --live --runs N` (default 1) takes max/idle measurements for each
  run and compares per-metric medians with D27. The owner is prompted to
  restart the service between repeated runs; the tool never starts or stops
  it. A missing reference is explicitly recorded as
  `NO REFERENCE (recorded only)` and cannot pass.
- Failed `pi-check` results are saved with `passed: false`; `ref --update ID
--allow-failed` can select the latest result for the matching stage/mode.
  The existing complete diff, null/empty protection, and explicit `yes`
  confirmation remain in place. Without that option, failed results are
  refused as before; `--sandbox` is supported.
- Removed the obsolete `ledger --tables` option and its table-dump helper,
  removed its mention from `docs/BASELINE.md`, and deleted the pre-E1-only
  snapshot.

### Tests and real outputs

All Python checks used
`/Users/gelerli/Desktop/glitch-booth-git/venv/bin/python`:
Python `3.14.6`, NumPy `2.4.4`. Tool tests used temporary source copies;
their stage files, sidecars, logs, and caches were removed with the temporary
directories.

```
$ venv/bin/python tools/baseline.py pi-check tmp-test --before --sandbox
PASS T1 py_compile
PASS T2 import + startup
PASS T4 digest
PASS T11 ledger + warmup
Appended results ... (PASS)

$ venv/bin/python tools/baseline.py pi-check tmp-test --sandbox
PASS T1 py_compile
PASS T2 import + startup
PASS T4 digest
PASS T11 ledger + warmup
Appended results ... (PASS)
```

The direct sandbox reference commands in the same disposable copy printed:

```
frames 275 pixel digest d84ed20a07e6e5b9f6b05560
disabled effects: []
labels: ['ASCII Matrix', 'Signal Drift', 'Posterize', 'Scanline Ridge', 'Pixel Damage', 'Chroma Shift']
ledger vectors 60 digest 3e516be3cf6de7e3f31cae00
warmup frames 12 pixel digest 52085fa024a839a02323b545
```

Additional throwaway checks:

```
PASS boot-log capture-count normalization
PASS sys.modules order snapshot includes dynamic effect import
PASS old snapshot note and module-order comparison skipped
PASS ledger --tables removed
PASS --runs 3 medians and restart prompt
PASS null live reference is recorded-only, never PASS
PASS --runs CLI option and positive-value validation
PASS failed pi-check writes passed:false sidecar
PASS failed result refused without --allow-failed
PASS --allow-failed preserves null protection
PASS sandbox --allow-failed full diff and explicit yes
PASS existing passing-result selection, diff confirmation, and no-write-on-decline
```

The live measurements above were synthetic inputs to a throwaway test harness,
not readings from the booth. No Pi result is claimed.

### Startup, scope, and remaining checks

- No application modules changed, so startup order and thread behavior are
  unchanged. T2 imported `server` successfully in the scratch copy; no new
  thread manifest was needed.
- The plan-reference mismatch was resolved by the owner's direction to use
  the detailed task brief. Suggested text-only Plan update: add Task 0f and
  CostRecal entries to section 7a. No `AGENTS.md` update is needed for this
  tool-only change.
- A pre-existing `docs/stages/.before_sandbox.json` and `.DS_Store` were left
  untouched. No other out-of-scope issue was changed.
- **Not run:** any Pi check, real live read, service operation, camera,
  printer, serial knob, or ImageKit test.

### Pi checklist and rollback

After deploying the new tool, with the booth service stopped:

```bash
LOG_DIR=/tmp/gb_check .venv/bin/python tools/baseline.py pi-check Task0f --before
LOG_DIR=/tmp/gb_check .venv/bin/python tools/baseline.py pi-check Task0f
```

Then start the service for the interactive live check:

```bash
.venv/bin/python tools/baseline.py pi-check Task0f --live --runs 3
```

Expect the module-order comparison to include dynamic imports and the boot
log to ignore only the changing capture count. For live comparison, each
median must meet the available D27 references; missing references must say
`NO REFERENCE (recorded only)`. Rollback is to restore the prior approved
`tools/baseline.py`, `docs/BASELINE.md`, and ledger snapshot from the owner's
versioned copy; no rollback command was run.

## Task 0g Report

### Base and result

- Implemented the small go-ahead using the owner's Mac interpreter:
  Python 3.14.6, NumPy 2.4.4.
- Changes are limited to `tools/baseline.py`, `docs/BASELINE.md`, and this
  Task 0 report. No new file or dependency was added.
- `pi-check --live --diag [--label TEXT]` collects Linux diagnostics during
  each max/idle measurement interval and appends the output in the Pi results
  section. A label appears in each diagnostic heading. Commands have
  individual timeouts; missing, denied, or timed-out commands are recorded as
  skipped. Diagnostics are skipped on macOS and under `--sandbox`.
- If `frame_id` does not advance, the tool prints
  `NO PREVIEW TAB? frame_id did not move`; that FPS result is INCONCLUSIVE,
  not an FPS failure. The overall T6 result is also marked INCONCLUSIVE if no
  other test has failed, and the saved result is not marked passed.
- `ref --update` now updates only digest, disabled effects, labels, ledger
  digest, warm-up digest, and tuning hash by default. Timing and live values
  require their corresponding `--include-timing` or `--include-live` option.
  The full diff remains visible and the tool lists fields left unchanged.

### Tests and real outputs

All Python tests used
`/Users/gelerli/Desktop/glitch-booth-git/venv/bin/python`. The version header
printed at the start of test output was:

```text
Python 3.14.6
NumPy 2.4.4
Executable /Users/gelerli/Desktop/glitch-booth-git/venv/bin/python
```

Syntax compilation used `compile()` to avoid generating a bytecode cache:

```text
PASS syntax compile (no pycache)
```

The CLI help confirmed `--diag`, `--label`, `--include-timing`, and
`--include-live` are available. Disposable inline tests and source copies
reported:

```text
PASS Mac diagnostics skipped and label printed
PASS fake top/sensor/kernel output parsed, limited, and labeled
PASS diagnostic command timeout degrades to skipped
PASS diagnostic command output is parsed and appended once in Pi results
PASS sandbox diagnostics skip and leave live PASS unchanged
PASS --live --runs 3 medians and NO REFERENCE wording preserved
PASS zero frame advance reported INCONCLUSIVE, not FPS FAIL
INCONCLUSIVE T6 live
Appended results to <temporary copy>/docs/stages/tmp-no-preview.md (INCONCLUSIVE)
PASS pi-check saves no-preview result as INCONCLUSIVE, not passed
PASS ref update default
  Fields left unchanged: timing, live
PASS ref update --include-timing+--include-live
  Fields left unchanged: none
PASS null protection refuses failed reference candidate without writing
PASS kernel-log fallback uses sudo -n dmesg after denied dmesg
PASS missing diagnostic commands and unavailable kernel logs degrade to skipped
PASS old-costs: T1/T2/T4/T11; 3e516be3cf6de7e3f31cae00
PASS CostRecal: T1/T2/T4/T11; 0c768d564d82eac4623d2586
```

The last two tests used disposable source and reference copies: the original
cost table reproduced the Task 0 pixel, ledger, and warm-up references; the
accepted CostRecal table reproduced the same pixel and warm-up references and
its intentional new ledger digest. Those tests did not read or change the
project reference file. The later owner-authorized, read-only reference check
is recorded below. Temporary test directories were removed automatically.

### Startup, scope, and remaining checks

- No imports, startup statements, threads, effect code, tuning values, or
  booth behavior were changed. The diagnostics run only when the owner asks
  for `--diag`; they do not start or stop the service and do not affect the
  live check's PASS/FAIL comparisons.
- The supplied Pi reports include one max live sample with FPS 0.0, now
  classified as inconclusive pending a repeat with a confirmed preview tab.
  Task 0g itself was not run on the Pi; this Mac cannot access the Pi or its
  hardware.
- No AGENTS.md change is suggested for Task 0g; none was edited.

### Pi checklist

After deploying the updated tool, run with the booth service running and a
preview tab open:

```sh
.venv/bin/python tools/baseline.py pi-check Task0g --live --runs 3 --diag \
  --label preview-open
```

The tool leaves service control to the owner. Review the appended max/idle
diagnostic blocks, and repeat if any run says
`NO PREVIEW TAB? frame_id did not move`. No Pi result is claimed here.

### Task 0g verification addendum

The owner confirmed the modified `docs/baseline/reference.json` was an
intentional owner update and directed that its current values be used. It was
read only; it was not edited.

Current reference values:

```text
sandbox: digest d84ed20a07e6e5b9f6b05560
sandbox: ledger 0c768d564d82eac4623d2586
sandbox: warm-up 52085fa024a839a02323b545
Pi: digest 26e04a98e011eb3979c89bfd
Pi: ledger 0c768d564d82eac4623d2586
Pi: warm-up ba3557c4f70739fcfbb01e30
Pi: tuning hash 275a7e187eeade13
Pi: timing sum 75.27 ms; whole pipeline 86.57 ms (max), 56.27 ms (512),
    0.73 ms (idle)
Pi live: FPS 5.5 max / 14.9 idle; RSS 331.14 / 331.55 MB;
    temperature 62.0 / 59.8 C
```

The current sandbox T11 ledger reference is `0c768d564d82eac4623d2586`, not
the earlier `3e516be3cf6de7e3f31cae00`; it matches the owner's current reference.
The current reference timing values (75.27 / 86.57 ms) differ from the
CostRecal row's descriptive two-run midpoint (75.49 / 87.11 ms). Neither record
was rewritten here; the different measurement provenance needs owner review.

Final sandbox run, using the owner Python and a throwaway stage ID:

```text
Python 3.14.6
NumPy 2.4.4
Executable /Users/gelerli/Desktop/glitch-booth-git/venv/bin/python
PASS T1 py_compile
PASS T2 import + startup
PASS T4 digest
PASS T11 ledger + warmup
Appended results to <throwaway stage> (PASS)
```

Additional checks after review:

```text
PASS whole-system top keeps its header and first 15 process rows
PASS no-preview FPS is INCONCLUSIVE, not an FPS threshold failure
PASS an inconclusive FPS reading does not mask an RSS failure
PASS missing live references are recorded, not passed
PASS --runs 3 compares max and idle medians
```

The throwaway stage reports, sidecars, and redirected bytecode caches were
removed. No Pi diagnostics or hardware checks were run.

---

## B. Pi record (results appended by `pi-check` on the Pi)

### Source: Pi, Task 0 (offline check, 28 Nov)

### Pi results — BEFORE

- **Timestamp:** 2026-11-30 10:38:09
- **Mode:** pi
- **`tuning.py` hash:** `115a11711d039cdb`

| Check | Result |
|---|---|
| T1 py_compile | PASS |
| T2 import + startup | PASS |
| T4 digest | PASS |
| T11 ledger + warmup | PASS |

### `py_compile (45 files)`
```
compiled 45 file(s)
```
### `/home/glitchbooth/glitchbooth/.venv/bin/python -X importtime -c "..."`
```
disabled effects: []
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
expected ledger: None | expected warmup: None
```

### Pi results

- **Timestamp:** 2026-11-30 11:10:11
- **Mode:** pi
- **`tuning.py` hash:** `115a11711d039cdb`

| Check | Result |
|---|---|
| T1 py_compile | PASS |
| T2 import + startup | PASS |
| T4 digest | PASS |
| T11 ledger + warmup | PASS |

### `py_compile (45 files)`
```
compiled 45 file(s)
```
### `/home/glitchbooth/glitchbooth/.venv/bin/python -X importtime -c "..."`
```
disabled effects: []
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

### Source: Pi, Task 0f (6 Dec)

### Pi results — BEFORE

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

### Pi results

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

### Pi results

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

### Pi results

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

### Source: Pi, Task 0g (6-7 Dec)

### Pi results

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

### Pi results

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

---

## E. Acceptance

- Status line in section 0 is the acceptance record. Waivers, reference updates and the merge commit are noted there. (New stages: fill in the template of plan 13.7.)
