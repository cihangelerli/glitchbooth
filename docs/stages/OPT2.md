# OPT2: Melt, skip drip rows that later rows fully overwrite (pixel-identical)

> Plan v6. One file per stage; tracked in git. Writers: agents (sections 1 to 4, draft of 8), tools (5 and 6), you (7 and 8). Sections 1 and 2 were written in the planning chat (v1, 15 Dec 2026).

## 0. Record  <!-- updated at acceptance -->

| | |
|---|---|
| Status | DROPPED 16 Dec 2026 (failed go/no-go rule (b) in the sandbox; nothing merged) |
| Base | dev @ <fill: git rev-parse --short dev>, tag pre-OPT2 (if you created it) |
| tuning.py hash before / after | 275a7e187eeade13 / unchanged |
| Merge commit | none (dropped) |

## 1. Stage brief
**Goal:** make Melt cheaper per frame by skipping drip rows that a later drip row fully overwrites, with output byte-for-byte identical.
**May change:** `core/effects/melt.py`, `docs/stages/OPT2.md`.
**Must not change:** `tuning.py`, `core/pipeline.py`, every other `core/effects/*`, `tools/*`, `server.py`, every lane S file, templates, the unit file.
**Names that must stay importable:** `apply_melt`, `_acts_melt`, `apply_melt_pass`, `_collect_melt_drips`, `_melt_window_view`, `_render_melt_drips`, `STATIC_MELT_SNAPSHOT` and every module-level constant that exists today.

**Decisions (owner approved, 15 Dec 2026):**
1. OPT0 (realistic test scenes) and OPT2 are two separate stages; OPT2 starts after `accepted OPT0`.
2. Only A2 (the cull) is in this stage. A2b (pure-neon tail) is dropped: the tail is only 4 to 10 % of the rows (measured). A6 (work buffers) and A9 (the collect step) are left for OPT3.
3. A2 is kept only if it passes its go/no-go rule (2.3).
4. The agent may run the tool on the owner's clip; it never opens the clip. The clip stays out of git, iCloud and Time Machine.
5. Weakening Melt's top (W1) is not waited for.

## 2. Proposal
### 2.1 Plain-language summary
- Melt paints about 120 overlapping drips, 8 pixels wide, row by row, in a fixed order; the last row painted on a pixel wins.
- On a face-like picture about half of those rows are completely painted over again later (measured in the sandbox: 47 to 52 %). On the tool's gradient picture it is 0 %.
- The change gives every row a draw-order id, writes the ids into a small owner map (480 by 640 `uint16`, +0.6 MB), and keeps only the rows that still own at least one pixel. Dropped rows could never show, so not a single byte changes.
- The cull runs before the float geometry and the blend, so the dropped rows cost nothing further.
- A gate turns the cull off when it did not pay (the last probe found less than 15 % dead rows) and probes again every 16th call, so pictures with little overlap pay almost nothing.
- Sandbox result, whole Melt pass: face-like -1.5 ms of 7.3 ms at knob max (-21 %), -0.3 ms at 70 % and 40 %; gradient +0.1 to +0.8 ms (probe cost, noisy). On the Pi roughly double [estimate]: about -3 ms at max with a face in front of the camera.
- Live max FPS: about 8.85 to 9.1 [estimate]. It will not reach the governor's 10 fps ceiling alone.
- One file changes, `core/effects/melt.py`. No tuning, no tool, no name changes.
- Rollback is one `git revert`.

### 2.2 Scope and exact changes
Base file (first 16 of SHA-256), **if yours differs, stop and tell me**: `core/effects/melt.py` `71a433a23ed98219` (279 lines, as uploaded 15 Dec 2026). The agent re-derives the hash on the then-current `dev` (OPT0 and S7 do not touch it).

| Where | Change |
|---|---|
| module level | add `MELT_OWNER` (`uint16`, `FRAME_H` by `FRAME_W`, one buffer like `STATIC_MELT_SNAPSHOT`), `MELT_CULL_MIN_SHARE = 0.15`, `MELT_CULL_PROBE_EVERY = 16`, `_MELT_CULL_STATE` (a dict changed in place, never rebound, so no `global`) |
| `_render_melt_drips` | `y_dest` and `x_start` move up to right after `y_rel_i` (they need only `did` and `y_rel_i`), then the cull block, then the rest unchanged and now working on the kept rows only |

```diff
--- a/core/effects/melt.py
+++ b/core/effects/melt.py
@@ -48,6 +48,13 @@
 # --- MELT BUFFERS ---
 
 STATIC_MELT_SNAPSHOT = np.empty((FRAME_H, FRAME_W, 3), dtype=np.uint8, order="C")
+# Draw-order id of the last row that wrote each pixel (used to skip dead writes).
+MELT_OWNER = np.zeros((FRAME_H, FRAME_W), dtype=np.uint16, order="C")
+# Culling only runs when it paid off recently (a probe every MELT_CULL_PROBE_EVERY
+# calls keeps the estimate fresh). The output is identical either way.
+MELT_CULL_MIN_SHARE = 0.15
+MELT_CULL_PROBE_EVERY = 16
+_MELT_CULL_STATE = {"share": 1.0, "calls": 0}
 
 
 # =========================================================================
@@ -198,6 +205,32 @@
     starts = np.cumsum(nr) - nr
     did = np.repeat(np.arange(n, dtype=np.int32), nr)  # drip id per row
     y_rel_i = np.arange(total, dtype=np.int32) - starts[did]  # row within drip
+    y_dest = y0[did] + y_rel_i
+    x_start = (x0 - left)[did]
+
+    # ---- cull: drop rows whose pixels are all overwritten by later rows ----
+    # Rows are written in draw order and the last writer wins, so a row that owns
+    # none of its pixels never shows. Dropping it cannot change a single byte.
+    _MELT_CULL_STATE["calls"] += 1
+    if total < 65535 and (
+        _MELT_CULL_STATE["share"] >= MELT_CULL_MIN_SHARE
+        or _MELT_CULL_STATE["calls"] % MELT_CULL_PROBE_EVERY == 0
+    ):
+        own = as_strided(
+            MELT_OWNER,
+            shape=(h, w - MELT_DRIP_WIDTH + 1, MELT_DRIP_WIDTH),
+            strides=(MELT_OWNER.strides[0], 2, 2),
+            writeable=True,
+        )
+        ids = np.arange(total, dtype=np.uint16)[:, None]
+        own[y_dest, x_start] = ids
+        keep = np.flatnonzero((own[y_dest, x_start] == ids).any(axis=1))
+        _MELT_CULL_STATE["share"] = 1.0 - keep.size / total
+        if keep.size < total:
+            did, y_rel_i = did[keep], y_rel_i[keep]
+            y_dest, x_start = y_dest[keep], x_start[keep]
+            total = keep.size
+
     y_rel = y_rel_i.astype(np.float32)
 
     norm = np.divide(y_rel, L.astype(np.float32)[did])
@@ -216,8 +249,6 @@
     w_ceil = y_float - y_fl
     y_floor = y_fl.astype(np.int32)
     y_ceil = np.minimum(y_floor + 1, h - 1)
-    y_dest = y0[did] + y_rel_i
-    x_start = (x0 - left)[did]
 
     # ---- per-row blend weights --------------------------------------------
     # out = (1-nw)*((1-wc)*floor_px + wc*ceil_px) + nw*neon
```

**Why the bytes are the same.**
- The render is a pure overwrite scatter (`dst_win[y_dest, xs_c] = ...`); it never reads the destination, and its source is the snapshot `STATIC_MELT_SNAPSHOT`, not the buffer being written. Rows are written in one fixed order (`lexsort` by reach, then x0), later rows overwrite earlier ones.
- A row whose 8 pixels all carry a later row's id is invisible; dropping it changes nothing. Every kept row is computed and written exactly as before (its values depend only on its own drip and row), in the same order.
- The owner map needs no clearing: every pixel that is read back was written by some row of the same frame, so stale ids from earlier frames are never compared.
- `total < 65535` keeps the ids inside `uint16`; above that the cull is skipped and the original path runs (matters only if `MAX_MELT_DRIPS` is raised far above 120).
- The width of the window is `MELT_DRIP_WIDTH` and the view is built at call time (as the existing views are), so a bad value cannot fail at import.
- **What it relies on, stated plainly:** NumPy writes repeated indices of an advanced assignment in index order (last wins). NumPy documents this order as unspecified, but the original scatter already depends on it, and the owner map uses the same property. If the Pi's NumPy (2.2.4) differed from the sandbox, the Pi pixel digest would show it.

**Deliberately unchanged:** every tunable and name, the random draws and their order (none are used here), the order of operations that affects values, `_collect_melt_drips`, `apply_melt_pass`, the in-place write into `MUTABLE_PROCESSING_BUFFER`.

**Not in this stage (listed, not done):** A2b (dropped), A6 work buffers, A9 collect step, Tier B, weakening, `tuning.py` and the cost weights (Melt's weight .211 becomes slightly stale; one cost pass later).

### 2.3 Verification plan
- Mac: T1, T2, T4, T11 (`pi-check --sandbox`), `digest --scene face` and `--scene real` before = after (OPT0 options), static proofs `side-effects`, `cycles`, `undefined`, `layering`, `effects` (T10), the differential check below.
- Pi: T1, T2, T4 (against `26e04a98e011eb3979c89bfd`), the real-scene digest (against the OPT0 reference), T11, T5 (default scene and `--scene real`), T6, manual checks.

**Differential check (throwaway in `/tmp`, never in the repo; the harness of the OPT1 proposal, Appendix A, extended):** `git show <base>:core/effects/melt.py` against the working copy; scenes: moving face-like, the same with noise, pure random noise, all black, all white, a static picture; knob values across the window and the zone steps (0.05, 0.2, 0.35, 0.5, 0.65, 0.66, 0.7, 0.75, 0.9, 1.0); 90 frames each; plus each Melt tunable alone at its allowed low and high edge (the agent derives the list from the Melt block of `tuning.py`). Negative control: a copy with the cull broken must be flagged DIFFERENT.

**Go/no-go for A2 (decided):** keep the change only if (a) every scene is identical, and (b) in the sandbox the whole Melt pass gains **at least 1.0 ms at knob max on both `--scene face` and `--scene real`**, and (c) loses no more than **0.3 ms** on the default gradient scene at max, 70 % and 40 % (median of 5 interleaved runs of at least 200 frames). Otherwise the stage is reported as dropped, like A5 in OPT1.

**Already checked in the planning chat** (scratch folder, stub `state.py` and `core/scale.py`, synthetic scenes, sandbox NumPy 2.5.4 and OpenCV 5.0.0; ranking and identity only): 1,800 identity checks (6 scenes including black, white and noise; 10 knob values; 30 frames each), **0 different**; negative control (`any` replaced by `all`) flagged DIFFERENT on 20 of 20 frames; timings as in 2.1.
**Not checked:** the real `server.py` import chain, `proof.py`, the digest, the ledger, your clip, anything on the Pi, the Pi's NumPy 2.2.4.

### 2.4 OWNER COMMANDS
Run only after `APPROVED OPT2` and `accepted OPT0` (the clip, `scene_digests.real` and the live reference exist, section 2.4 of OPT0). Steps are numbered; each says who acts. Stop at the first unexpected result. The command blocks contain commands only; what to expect is written below each block.

> **GATE (stage rule): the agent changes no file until you have recorded step 2 and told it "BEFORE recorded".** BEFORE must run on the untouched files. If a file already changed, park it first with `git stash push -u -- core/effects/melt.py`, record BEFORE, then run `git stash pop`.

**1. You, Mac: start**
```bash
cd /Users/gelerli/Desktop/glitch-booth-git
git switch dev && git pull --ff-only && git status -sb && git push origin dev
rm -f docs/stages/.before_sandbox.json
git tag pre-OPT2 && git push origin pre-OPT2
git switch -c stage/OPT2
git add docs/stages/OPT2.md && git commit -m "OPT2: proposal approved" && git push -u origin stage/OPT2
shasum -a 256 core/effects/melt.py tuning.py
```
Expected: `git status -sb` is clean (`docs/stages/OPT2.md` may show as modified) and `dev` contains the OPT0 merge; `git push origin dev` says "Everything up-to-date" or publishes local docs-only commits. The `rm` removes the ignored BEFORE cache of the previous stage; a leftover one stops `pi-check` with "stage mismatch". The `shasum` lines start with `71a433a23ed98219` and `275a7e187eeade13`.

**2. You, Mac: BEFORE on the untouched files** (two runs; the second adds its scene to the same snapshot)
```bash
venv/bin/python tools/baseline.py pi-check OPT2 --before --sandbox --scene face
venv/bin/python tools/baseline.py pi-check OPT2 --before --sandbox --scene real
git status -sb
```
Expected for each run: PASS for T1, T2, T4 and T11, then "INCONCLUSIVE T4 digest, scene face" (or "scene real") with "NO REFERENCE (recorded only)", which is normal for the sandbox, then "BEFORE results appended to docs/stages/OPT2.md". `git status -sb` shows only `docs/stages/OPT2.md` modified.

**3. You: tell the agent "BEFORE recorded".** Nothing before this point is done by the agent.

**4. Agent (no git):** implements exactly the diff of 2.2 in `core/effects/melt.py`, runs the differential check and the go/no-go measurements of 2.3, then runs
```bash
venv/bin/python tools/baseline.py pi-check OPT2 --sandbox --scene face
venv/bin/python tools/baseline.py pi-check OPT2 --sandbox --scene real
venv/bin/python tools/proof.py effects
for c in side-effects cycles undefined layering; do venv/bin/python tools/proof.py $c | tail -1; done
```
Expected: T1, T2, T4 and T11 PASS; the scene row PASS, equal to BEFORE (on your clip the agent sees only the digest line); all proofs PASS. The agent writes section 4 (report) including the sandbox timings of the go/no-go rule. If a rule fails, the report says "dropped" and nothing is committed.

**5. You, Mac: review and commit**
```bash
git diff --stat
git add core/effects/melt.py docs/stages/OPT2.md
git commit -m "OPT2: Melt cull of covered drip rows (pixel-identical)" && git push -u origin stage/OPT2
```
Expected: `git diff --stat` lists only `core/effects/melt.py` and `docs/stages/OPT2.md`.

**6. You, Pi: BEFORE on dev** (merge window only; never between a split stage's BEFORE and its acceptance)
```bash
cd ~/glitchbooth
git switch dev && git pull --ff-only && git status -sb
rm -f docs/stages/.before_pi.json
sudo systemctl stop glitchbooth.service
LOG_DIR=/tmp/gb_check .venv/bin/python tools/baseline.py pi-check OPT2 --before --timing --scene real
mv docs/stages/OPT2.md /tmp/OPT2_before.md
git fetch && git switch stage/OPT2 && git pull --ff-only
cat /tmp/OPT2_before.md >> docs/stages/OPT2.md
```
Expected: `git status -sb` is clean and `dev` contains the OPT0 merge; T1, T2, T11 PASS and T4 digest `26e04a98e011eb3979c89bfd`; "PASS T4 digest, scene real" (equal to the OPT0 reference); the default T5 timing; and a scene timing block marked "(information only)", which is the Melt BEFORE on real frames.

**7. You, Pi: AFTER**
```bash
LOG_DIR=/tmp/gb_check .venv/bin/python tools/baseline.py pi-check OPT2 --timing --scene real
sudo systemctl start glitchbooth.service
.venv/bin/python tools/baseline.py pi-check OPT2 --live --runs 3 --diag --label preview-open
```
Expected from the first command: T4 digest `26e04a98e011eb3979c89bfd`, "PASS T4 digest, scene real" (equal to BEFORE and to the reference), T11 PASS; in the scene timing block Melt is lower than in BEFORE (roughly -2 to -3 ms, an estimate); in the default T5 Melt is about equal (gate off, at most +0.5 ms) and the other effects are unchanged within P7. Open one preview tab before the live run; expected from it: FPS at least 90 % of the live reference, RSS within +10 MB (about +0.6 MB expected), temperature judged against the same-day BEFORE (D70).

**8. You, Pi: manual checks** (a sanity check; the digest is the proof)
1. Knob 4 (Melt on it) from 0 to max: drips look as before at every step, neon ends, no stripes, no black or wrong-colour bands, no seam at the picture edges.
2. Knob 4 at 70 % and at 40 % with a moving hand: same as before.
3. All six knobs at max for one minute: no flicker, no crash, no `[HEALTH]` line.
4. Knob sweep on all six knobs, one capture, print, upload.
5. 10 to 15 minutes running, `/api/health` heartbeats normal.

**9. You, Pi: push the record**
```bash
git add docs/stages/OPT2.md && git commit -m "OPT2: Pi results" && git push origin stage/OPT2
```
After `accepted OPT2`: the usual 13.1 steps 9 to 12 (prompt F, `ref --update` only if you want it, merge, sync).

### 2.5 Rollback
Before merge: `git switch dev` on either machine, then `sudo systemctl restart glitchbooth.service` on the Pi. After merge: `git revert --no-edit pre-OPT2..dev`, push, `git pull --ff-only` on the Pi, restart. Emergency: `git checkout pre-OPT2`, restart. One commit, one file.

### 2.6 Risks and open decisions
| ID | Risk | Likelihood | Mitigation |
|---|---|---|---|
| R-1 | The Mac (NumPy 2.5.4 in my sandbox, 2.4.4 on your Mac) and the Pi (NumPy 2.2.4, OpenCV 5.0.0) differ in repeated-index assignment order | Low | **Pi digest and the real-scene digest are the proof**; a difference stops the merge |
| R-2 | The cull costs more than it saves on pictures with little overlap | Observed on the gradient scene (+0.1 to +0.8 ms) | the gate and probe; go/no-go (c); Pi T5 on the default scene is the check |
| R-3 | The gain depends on the picture (crowds, backgrounds, groups) | Medium | judged on `face` and your clip; the claim is "faces", not "every picture" |
| R-4 | A later weakening of Melt's top (W1) reduces the gain at 100 % | Medium | accepted: the gain also exists at 70 % and 40 % |
| R-5 | `melt.py` changed on `dev` between 15 Dec and the start | Low | base hash check; the agent stops and amends if it differs |

**Decided (15 Dec 2026):** thresholds and probe interval 16 as above; A6 and A9 go to OPT3; the clip stays out of git, iCloud and Time Machine.
**Expected values on the Pi [estimate]:** Melt on faces about -3 ms (judged against the same-day BEFORE, not the 22 Nov reference of 16.06 ms); whole pipeline -0 to -3 ms depending on the picture; live max FPS about 9.0 to 9.1 with a face in front of the camera.

## 3. Review (second agent)

## 4. Report (agent)  and  Pi verdict (agent, after the Pi record)

**Result: DROPPED** — failed go/no-go rule (b) in the MacBook sandbox (`>= 1.0 ms` gain at knob max on both `--scene face` and `--scene real`). Per Section 2.3 and 2.4, nothing is committed from `core/effects/melt.py`.

1. **Base and tested file:**
   - Base `core/effects/melt.py`: `71a433a23ed98219595685264c1402579339f49c640afd00bae122c80393f5aa` (279 lines).
   - Tested `core/effects/melt.py` (exact Section 2.2 diff applied): `e3a229163bf315639bf4b219e5f81385037bcde0d8c751c4590cd82862ae334e` (310 lines, `+33/-2` lines).
   - `tuning.py`: `275a7e187eeade13ea2131bf623a833ede66f30b8649f61fdecac0a420f3db73` (unchanged).
   - `git status` / `git diff --stat`: `git` is blocked in the Mac sandbox (`xcode-select`), so the diff is verified by exact SHA-256 against Section 2.2.

2. **What was tested and why it was dropped:**
   - **Correctness / identity (go/no-go rule (a) — PASS):**
     - Differential check in `/tmp`: `5,400` checks (`6` scenes: `face`, `face_noise`, `noise`, `black`, `white`, `static` × `10` knob fractions `0.05..1.0` × `90` frames) = `0` different.
     - Tunable edge check: `1,000` checks (`25` Melt tunables × low/high edges × `20` frames) = `0` different.
     - Negative control (`any` → `all`): `20/20` frames flagged `DIFFERENT`.
     - `venv/bin/python tools/baseline.py pi-check OPT2 --sandbox --scene face`: `PASS` (T1, T2, T4 `d84ed20a07e6e5b9f6b05560`, T11 `0c768d564d82eac4623d2586` / warmup `52085fa024a839a02323b545`, `T4 digest, scene face` `64ecd6d781c51c1e187db1bf` equal to BEFORE).
     - `venv/bin/python tools/baseline.py pi-check OPT2 --sandbox --scene real` (outside sandbox to read `~/glitchbooth-scenes/real_frames.npy`): `PASS` (T1, T2, T4, T11, `T4 digest, scene real` `3c431fbb126d611cce9a8abf` equal to BEFORE).
     - `venv/bin/python tools/proof.py effects` and `side-effects`, `cycles`, `undefined`, `layering`: all `PASS`.
   - **Go/no-go timings (median of 5 interleaved runs of 200 frames + 15 warmup, `apply_melt`):**
     - `face @ 100%`: `6.195 ms` → `6.034 ms` (**`-0.161 ms`**) — **FAIL** (needs `<= -1.000 ms`).
     - `face @ 70%`: `5.711 ms` → `4.461 ms` (`-1.250 ms`).
     - `face @ 40%`: `3.693 ms` → `2.960 ms` (`-0.732 ms`).
     - `real @ 100%`: `8.838 ms` → `9.034 ms` (**`+0.197 ms` slower**) — **FAIL** (needs `<= -1.000 ms`).
     - `real @ 70%`: `6.183 ms` → `6.148 ms` (`-0.035 ms`).
     - `real @ 40%`: `3.619 ms` → `3.235 ms` (`-0.384 ms`).
     - `gradient @ 100%`: `8.446 ms` → `8.535 ms` (`+0.090 ms`, within `+0.3 ms` rule (c) — PASS).
     - `gradient @ 70%`: `5.658 ms` → `5.736 ms` (`+0.078 ms`, PASS).
     - `gradient @ 40%`: `2.978 ms` → `3.027 ms` (`+0.049 ms`, PASS).
   - **Why:** On `face @ 100%`, `MELT_THRESHOLD_FALL` lowers the brightness threshold so drips start across the background too; the overwritten-row share drops from `48.1%` (at 70% and 40%) to `25.0%` at 100%. On both `face @ 100%` and `real @ 100%`, the overhead of writing and checking `MELT_OWNER` cancels or exceeds the row-blend savings.

3. **Start-up order and thread manifest:** unchanged (`server.py` and `tuning.py` untouched).

4. **Out-of-scope / suggested plan or `AGENTS.md` changes:** none.

5. **What could not be tested and why:** Pi checks (T1–T6, T8) — not run because the stage was dropped on the MacBook go/no-go gate.

6. **OWNER COMMANDS (drop `core/effects/melt.py` change):**
```bash
cd /Users/gelerli/Desktop/glitch-booth-git
git checkout -- core/effects/melt.py
git status -sb
```
Expected: `core/effects/melt.py` is back to `71a433a23ed98219` (clean). Commit `docs/stages/OPT2.md` as the dropped record (or `git switch dev` if you prefer not to keep a branch).

## 5. Sandbox record (MacBook)  <!-- written by pi-check --sandbox; do not edit -->

## 6. Pi record  <!-- written by pi-check on the Pi; do not edit -->

## 7. Manual runs and diagnostics

## 8. Acceptance (owner; agent drafts)
- **Outcome:** dropped on 16 Dec 2026. A2 (skip drip rows that later rows fully overwrite) was pixel-identical (5,400 differential checks and 1,000 tunable-edge checks, 0 different; `pi-check --sandbox` with `--scene face` and `--scene real` equal to BEFORE) but failed rule (b): at knob max it must gain at least 1.0 ms on both `face` and `real`. Sandbox, whole Melt pass, median of 5 interleaved runs:
  - `face`: 100 % -0.161 ms, 70 % -1.250 ms, 40 % -0.732 ms
  - `real` (the owner's clip): 100 % +0.197 ms (slower), 70 % -0.035 ms, 40 % -0.384 ms
  - `gradient` (rule c): 100 % +0.090 ms, 70 % +0.078 ms, 40 % +0.049 ms
- **Why:** the share of fully overwritten rows is 48.1 % at 70 % and 40 % but only 25.0 % at 100 % on `face`, because the lower brightness threshold at the top of the knob starts drips across the background as well. At that share, writing and checking the owner map costs as much as it saves, and on the real clip more. The planning-chat estimate (about -3 ms on the Pi for faces) came from a different synthetic scene with about 50 % overwritten rows at max; the stage's own `face` scene and the real clip did not confirm it (risk R-3, picture dependence, as flagged).
- **Not repeated:** a variant with a higher gate threshold would gain only at middle knob positions, not at max, which is where the live FPS is limited. Recommendation: no further A2 variants. Owner decides.
- **Files:** `core/effects/melt.py` reverted to `71a433a23ed98219`; no other project file changed.
- **Accepted references:** none updated. **Waivers:** none.
- **Evidence gained for the next round (from the OPT0 record, Pi, 16 Dec 2026):**
  - Per-effect timing on real frames (`timing --scene real`, ms): Melt 17.51, Scanline Ridge 13.65, **Data Mosh 8.73 (0.22 on the default scene)**, Posterize 8.30, Fisheye 8.07, ASCII Matrix 6.91, Contour Ripple 5.31, Chroma Bleed 4.64; whole pipeline at max 84.23 ms.
  - Live max-knob pass: 8.99 fps, about 111 ms, so about 27 ms per pass lies outside the effect timings.
  - GIL profile at max (30 s, 738 GIL-held samples): effect loop 54 %, listed `pygame_display.py` lines 265 samples (36 %), of which line 1095 alone 130 samples (17.6 %).
- **Follow-ups for the plan (backlog 8b and roadmap 11):** OPT2 dropped. The next effect target is Data Mosh (never optimized; its default-scene timing hid its real cost, and its cost weight was set from the default scene). The display's GIL share (`pygame_display.py` line 1095 and the lines around 774 to 830) is a separate display proposal, not an effect item. Packet Corruption and Scanline Ridge call-count items (T-3) wait for the display result. CostRecal2 stays after OPT5 and takes the real-scene timings as input. Stop rule unchanged: stop Tier A and B when the same-day max-knob live FPS reaches the governor ceiling (about 10 fps).
- **Plan sections made stale:** 8b backlog (OPT2 row: dropped), 11 roadmap (OPT2 dropped, next effect target), 8a progress. No 12.9 row (nothing accepted).


## Pi results (sandbox) — BEFORE

- **Stage:** `OPT2`
- **Timestamp:** 2026-12-16 14:08:54
- **Mode:** sandbox
- **`tuning.py` hash:** `275a7e187eeade13`

| Check | Result |
|---|---|
| T1 py_compile | PASS |
| T2 import + startup | PASS |
| T4 digest | PASS |
| T11 ledger + warmup | PASS |
| T4 digest, scene face | INCONCLUSIVE |

### `py_compile (54 files)`
```
compiled 54 file(s)
```
### `/Users/gelerli/Desktop/glitch-booth-git/venv/bin/python -X importtime -c "..."`
```
GB_SYS_MODULES_ORDER=["config", "config.paths", "telemetry", "ops", "ops.logging_setup", "config.env", "config.settings", "tuning", "state", "core", "core.effects", "core.scale", "core.effects.ascii_matrix", "hardware", "hardware.camera", "ops.fsutil", "ops.shutdown", "ops.power", "ops.notice", "hardware.knobs", "ops.sysinfo", "core.effects.crt", "core.noise", "core.effects.bitwise_databend", "core.effects.block_shuffle", "core.effects.chroma_bleed", "core.effects.chroma_shift", "core.effects.contour_ripple", "core.effects.data_mosh", "core.effects.fisheye", "core.effects.jpeg_crush", "core.effects.melt", "core.effects.moire_overlay", "core.effects.packet_corruption", "core.effects.pixellation", "core.palettes", "core.effects.posterize", "core.effects.scanline_ridge", "core.effects.signal_drift", "core.effects.slice_glitch", "core.effects.vertical_roll", "core.pipeline", "ops.health", "server"]
disabled effects: []
legacy -X importtime order (diagnostic only): config, config.paths, telemetry, ops, ops.logging_setup, config.env, config.settings, tuning, state, core, core.effects, core.scale, core.effects.ascii_matrix, hardware.camera, ops.fsutil, ops.shutdown, ops.power, ops.notice, hardware.knobs, ops.sysinfo, core.effects.crt, core.noise, core.palettes, core.pipeline, ops.health, server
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
### `tools/baseline.py digest --scene face`
```
frames 275 pixel digest 64ecd6d781c51c1e187db1bf
disabled effects: []
labels: ['ASCII Matrix', 'Signal Drift', 'Posterize', 'Scanline Ridge', 'Pixel Damage', 'Chroma Shift']
scene: face
NO REFERENCE (recorded only)
```

## Pi results (sandbox) — BEFORE

- **Stage:** `OPT2`
- **Timestamp:** 2026-12-16 14:09:07
- **Mode:** sandbox
- **`tuning.py` hash:** `275a7e187eeade13`

| Check | Result |
|---|---|
| T1 py_compile | PASS |
| T2 import + startup | PASS |
| T4 digest | PASS |
| T11 ledger + warmup | PASS |
| T4 digest, scene real | INCONCLUSIVE |

### `py_compile (54 files)`
```
compiled 54 file(s)
```
### `/Users/gelerli/Desktop/glitch-booth-git/venv/bin/python -X importtime -c "..."`
```
GB_SYS_MODULES_ORDER=["config", "config.paths", "telemetry", "ops", "ops.logging_setup", "config.env", "config.settings", "tuning", "state", "core", "core.effects", "core.scale", "core.effects.ascii_matrix", "hardware", "hardware.camera", "ops.fsutil", "ops.shutdown", "ops.power", "ops.notice", "hardware.knobs", "ops.sysinfo", "core.effects.crt", "core.noise", "core.effects.bitwise_databend", "core.effects.block_shuffle", "core.effects.chroma_bleed", "core.effects.chroma_shift", "core.effects.contour_ripple", "core.effects.data_mosh", "core.effects.fisheye", "core.effects.jpeg_crush", "core.effects.melt", "core.effects.moire_overlay", "core.effects.packet_corruption", "core.effects.pixellation", "core.palettes", "core.effects.posterize", "core.effects.scanline_ridge", "core.effects.signal_drift", "core.effects.slice_glitch", "core.effects.vertical_roll", "core.pipeline", "ops.health", "server"]
disabled effects: []
legacy -X importtime order (diagnostic only): config, config.paths, telemetry, ops, ops.logging_setup, config.env, config.settings, tuning, state, core, core.effects, core.scale, core.effects.ascii_matrix, hardware.camera, ops.fsutil, ops.shutdown, ops.power, ops.notice, hardware.knobs, ops.sysinfo, core.effects.crt, core.noise, core.palettes, core.pipeline, ops.health, server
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
### `tools/baseline.py digest --scene real`
```
frames 275 pixel digest 3c431fbb126d611cce9a8abf
disabled effects: []
labels: ['ASCII Matrix', 'Signal Drift', 'Posterize', 'Scanline Ridge', 'Pixel Damage', 'Chroma Shift']
scene: real
NO REFERENCE (recorded only)
```

## Pi results (sandbox)

- **Stage:** `OPT2`
- **Timestamp:** 2026-12-16 14:10:51
- **Mode:** sandbox
- **`tuning.py` hash:** `275a7e187eeade13`

| Check | Result |
|---|---|
| T1 py_compile | PASS |
| T2 import + startup | PASS |
| T4 digest | PASS |
| T11 ledger + warmup | PASS |
| T4 digest, scene face | PASS |

### `py_compile (54 files)`
```
compiled 54 file(s)
```
### `/Users/gelerli/Desktop/glitch-booth-git/venv/bin/python -X importtime -c "..."`
```
GB_SYS_MODULES_ORDER=["config", "config.paths", "telemetry", "ops", "ops.logging_setup", "config.env", "config.settings", "tuning", "state", "core", "core.effects", "core.scale", "core.effects.ascii_matrix", "hardware", "hardware.camera", "ops.fsutil", "ops.shutdown", "ops.power", "ops.notice", "hardware.knobs", "ops.sysinfo", "core.effects.crt", "core.noise", "core.effects.bitwise_databend", "core.effects.block_shuffle", "core.effects.chroma_bleed", "core.effects.chroma_shift", "core.effects.contour_ripple", "core.effects.data_mosh", "core.effects.fisheye", "core.effects.jpeg_crush", "core.effects.melt", "core.effects.moire_overlay", "core.effects.packet_corruption", "core.effects.pixellation", "core.palettes", "core.effects.posterize", "core.effects.scanline_ridge", "core.effects.signal_drift", "core.effects.slice_glitch", "core.effects.vertical_roll", "core.pipeline", "ops.health", "server"]
disabled effects: []
legacy -X importtime order (diagnostic only): config, config.paths, telemetry, ops, ops.logging_setup, config.env, config.settings, tuning, state, core, core.effects, core.scale, core.effects.ascii_matrix, hardware.camera, ops.fsutil, ops.shutdown, ops.power, ops.notice, hardware.knobs, ops.sysinfo, core.effects.crt, core.noise, core.palettes, core.pipeline, ops.health, server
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
### `tools/baseline.py digest --scene face`
```
frames 275 pixel digest 64ecd6d781c51c1e187db1bf
disabled effects: []
labels: ['ASCII Matrix', 'Signal Drift', 'Posterize', 'Scanline Ridge', 'Pixel Damage', 'Chroma Shift']
scene: face
expected (BEFORE): 64ecd6d781c51c1e187db1bf
```

## Pi results (sandbox)

- **Stage:** `OPT2`
- **Timestamp:** 2026-12-16 14:10:51
- **Mode:** sandbox
- **`tuning.py` hash:** `275a7e187eeade13`

| Check | Result |
|---|---|
| T1 py_compile | PASS |
| T2 import + startup | PASS |
| T4 digest | PASS |
| T11 ledger + warmup | PASS |
| T4 digest, scene real | FAIL |

### `py_compile (54 files)`
```
compiled 54 file(s)
```
### `/Users/gelerli/Desktop/glitch-booth-git/venv/bin/python -X importtime -c "..."`
```
GB_SYS_MODULES_ORDER=["config", "config.paths", "telemetry", "ops", "ops.logging_setup", "config.env", "config.settings", "tuning", "state", "core", "core.effects", "core.scale", "core.effects.ascii_matrix", "hardware", "hardware.camera", "ops.fsutil", "ops.shutdown", "ops.power", "ops.notice", "hardware.knobs", "ops.sysinfo", "core.effects.crt", "core.noise", "core.effects.bitwise_databend", "core.effects.block_shuffle", "core.effects.chroma_bleed", "core.effects.chroma_shift", "core.effects.contour_ripple", "core.effects.data_mosh", "core.effects.fisheye", "core.effects.jpeg_crush", "core.effects.melt", "core.effects.moire_overlay", "core.effects.packet_corruption", "core.effects.pixellation", "core.palettes", "core.effects.posterize", "core.effects.scanline_ridge", "core.effects.signal_drift", "core.effects.slice_glitch", "core.effects.vertical_roll", "core.pipeline", "ops.health", "server"]
disabled effects: []
legacy -X importtime order (diagnostic only): config, config.paths, telemetry, ops, ops.logging_setup, config.env, config.settings, tuning, state, core, core.effects, core.scale, core.effects.ascii_matrix, hardware.camera, ops.fsutil, ops.shutdown, ops.power, ops.notice, hardware.knobs, ops.sysinfo, core.effects.crt, core.noise, core.palettes, core.pipeline, ops.health, server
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
### `tools/baseline.py digest --scene real`
```
2026-12-16 14:10:51.574 INFO     [MainThread] glitchbooth: [LOG] Session glitchbooth-20261216-141051 started. Terminal >= INFO, file >= INFO, keeping 3 sessions in /tmp/gb_check
2026-12-16 14:10:51.575 CRITICAL [MainThread] glitchbooth.config.settings: [CONFIG] IK_PRIVATE_KEY is not set in the .env file: uploads are OFF, captures stay in the pending list
2026-12-16 14:10:51.575 INFO     [MainThread] glitchbooth.server: [CONFIG] Glitch Booth beta 04
2026-12-16 14:10:51.575 INFO     [MainThread] glitchbooth.server: [CONFIG] mode=NAKED MODE | imagekit path=/booth_captures | print contrast alpha=1.5 beta=11 | sample url=https://glitchbooth.online/p/1797419451575
2026-12-16 14:10:51.578 INFO     [MainThread] glitchbooth.telemetry: [TELEMETRY] Replaying the capture ledger to rebuild live statistics...
2026-12-16 14:10:51.579 INFO     [MainThread] glitchbooth.telemetry: [TELEMETRY] Restored 0 historical captures.
2026-12-16 14:10:51.582 INFO     [MainThread] glitchbooth.core.effects.ascii_matrix: ASCII font loaded.
2026-12-16 14:10:51.612 INFO     [MainThread] glitchbooth.core.effects.crt: [SYSTEM SETUP] Materializing resolution-agnostic CRT mask (640x480)...
2026-12-16 14:10:51.615 INFO     [MainThread] glitchbooth.core.effects.crt: [SYSTEM SETUP] CRT Mask locked into contiguous C-memory.
scene real: no clip at /Users/gelerli/glitchbooth-scenes/real_frames.npy (record it with tools/record_scene.py)
```

## Pi results (sandbox)

- **Stage:** `OPT2`
- **Timestamp:** 2026-12-16 14:15:53
- **Mode:** sandbox
- **`tuning.py` hash:** `275a7e187eeade13`

| Check | Result |
|---|---|
| T1 py_compile | PASS |
| T2 import + startup | PASS |
| T4 digest | PASS |
| T11 ledger + warmup | PASS |
| T4 digest, scene real | PASS |

### `py_compile (54 files)`
```
compiled 54 file(s)
```
### `/Users/gelerli/Desktop/glitch-booth-git/venv/bin/python -X importtime -c "..."`
```
GB_SYS_MODULES_ORDER=["config", "config.paths", "telemetry", "ops", "ops.logging_setup", "config.env", "config.settings", "tuning", "state", "core", "core.effects", "core.scale", "core.effects.ascii_matrix", "hardware", "hardware.camera", "ops.fsutil", "ops.shutdown", "ops.power", "ops.notice", "hardware.knobs", "ops.sysinfo", "core.effects.crt", "core.noise", "core.effects.bitwise_databend", "core.effects.block_shuffle", "core.effects.chroma_bleed", "core.effects.chroma_shift", "core.effects.contour_ripple", "core.effects.data_mosh", "core.effects.fisheye", "core.effects.jpeg_crush", "core.effects.melt", "core.effects.moire_overlay", "core.effects.packet_corruption", "core.effects.pixellation", "core.palettes", "core.effects.posterize", "core.effects.scanline_ridge", "core.effects.signal_drift", "core.effects.slice_glitch", "core.effects.vertical_roll", "core.pipeline", "ops.health", "server"]
disabled effects: []
legacy -X importtime order (diagnostic only): config, config.paths, telemetry, ops, ops.logging_setup, config.env, config.settings, tuning, state, core, core.effects, core.scale, core.effects.ascii_matrix, hardware.camera, ops.fsutil, ops.shutdown, ops.power, ops.notice, hardware.knobs, ops.sysinfo, core.effects.crt, core.noise, core.palettes, core.pipeline, ops.health, server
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
### `tools/baseline.py digest --scene real`
```
frames 275 pixel digest 3c431fbb126d611cce9a8abf
disabled effects: []
labels: ['ASCII Matrix', 'Signal Drift', 'Posterize', 'Scanline Ridge', 'Pixel Damage', 'Chroma Shift']
scene: real
expected (BEFORE): 3c431fbb126d611cce9a8abf
```
