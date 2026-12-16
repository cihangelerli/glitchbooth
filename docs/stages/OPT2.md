# OPT2: Melt, skip drip rows that later rows fully overwrite (pixel-identical)

> Plan v6. One file per stage; tracked in git. Writers: agents (sections 1 to 4, draft of 8), tools (5 and 6), you (7 and 8). Sections 1 and 2 were written in the planning chat (v1, 15 Dec 2026).

## 0. Record  <!-- updated at acceptance -->
| | |
|---|---|
| Status | proposed (waits for `accepted OPT0` and `APPROVED OPT2`) |
| Base | dev @ <fill: git rev-parse --short HEAD, after the OPT0 merge>, tag pre-OPT2 |
| tuning.py hash before / after | 275a7e187eeade13 / must be the same |
| Merge commit | |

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

## 5. Sandbox record (MacBook)  <!-- written by pi-check --sandbox; do not edit -->

## 6. Pi record  <!-- written by pi-check on the Pi; do not edit -->

## 7. Manual runs and diagnostics

## 8. Acceptance (owner; agent drafts)
Date, accepted references, waivers, follow-ups.
Plan sections made stale: 12.2 per-effect timing for `melt` and the whole pipeline (not automatically, D69), 12.9 row, 8a progress, 11 roadmap (OPT2 done).
**Follow-ups for the plan (backlog 8b and roadmap 11):** OPT3 (A6 work buffers, A9 collect step, A7 Ridge, A8 Posterize, and the call-count items only if the residual-gap snapshot of OPT0 points at the lock); OPT4 Tier B one item per stage (Melt fixed-point B3, Fisheye B1, ASCII B2); OPT5 weakening; CostRecal2 once after OPT5 with the governor steps; stop rule: stop Tier A and B when the same-day max-knob live FPS reaches the governor ceiling (about 10 fps).
When to refresh references: live reference at OPT0's Pi step and again at the end of the effects series; timing reference once when Tier A ends, then with each on-purpose stage (`ref --update <ID> --allow-failed --include-timing`).
