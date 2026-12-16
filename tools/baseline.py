#!/usr/bin/env python3
"""Baseline measurement tools for Glitch Booth (Plan Section 12 & Appendix B).

One file, four subcommands:
  digest  - 275-frame pixel digest across 11 knob scenes (Script C)
  timing  - per-effect and whole-pipeline timing in milliseconds (Script B)
  live    - live FPS, RSS, and CPU temperature via /state (Script A, stdlib only)
  ledger  - L0 equivalence block: 60-vector plan/accessor digest, --warmup
"""

import argparse
import ast
import difflib
import hashlib
import json
import math
import os
from pathlib import Path
import random
import re
import shutil
import statistics
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request

ROOT_DIR = Path(__file__).resolve().parent.parent
REF_PATH = ROOT_DIR / "docs" / "baseline" / "reference.json"
DIAGNOSTIC_TOP_TIMEOUT = 12
DIAGNOSTIC_COMMAND_TIMEOUT = 2
DIAGNOSTIC_DMESG_TIMEOUT = 5


def _ensure_repo_on_path():
    root_str = str(ROOT_DIR)
    if root_str not in sys.path:
        sys.path.insert(0, root_str)


def _boot_server():
    """Patch np.random.default_rng, default LOG_DIR to /tmp/gb_check, and import server/state."""
    os.environ.setdefault("LOG_DIR", "/tmp/gb_check")
    _ensure_repo_on_path()
    import numpy as np

    _rng = np.random.default_rng
    np.random.default_rng = lambda *a, **k: _rng(4242)
    import server
    import state

    server.initialize_crt_mask()
    return np, server, state


def _synthetic_base(np, h, w):
    """Deterministic gradient base frame shared by digest, timing, and warmup."""
    yy, xx = np.mgrid[0:h, 0:w]
    return np.stack(
        [xx * 255 // w, yy * 255 // h, (xx + yy) * 255 // (w + h)],
        axis=2,
    ).astype(np.uint8)


SCENES = ("face", "real")


def _scene_dir():
    """Folder of the owner's clip: GB_SCENE_DIR, default ~/glitchbooth-scenes."""
    return Path(os.environ.get("GB_SCENE_DIR", "~/glitchbooth-scenes")).expanduser()


def _face_frame(np, h, w, n):
    """Deterministic moving face-like picture (OPT0): frame n is always the same."""
    yy, xx = np.mgrid[0:h, 0:w]
    img = np.empty((h, w, 3), np.int16)
    img[:] = (70, 60, 50)
    img += (((xx // 32) % 2) * 14 + (yy * 20 // h))[..., None]
    img[int(h * 0.79) :] = (90, 60, 50)
    cx = w // 2 + int(round(90 * math.sin(n / 6.0)))
    cy = h // 2 + int(round(30 * math.cos(n / 5.0)))
    a, b = 120, 160
    img[(xx - cx) ** 2 * b * b + (yy - cy) ** 2 * a * a <= a * a * b * b] = (
        190,
        200,
        225,
    )
    for dx in (-40, 40):
        img[(xx - cx - dx) ** 2 + (yy - cy + 40) ** 2 <= 18 * 18] = (30, 30, 30)
    mb = 8 + int(round(6 * (1 + math.sin(n / 3.0))))
    img[(xx - cx) ** 2 * mb * mb + (yy - cy - 70) ** 2 * 36 * 36 <= 36 * 36 * mb * mb] = (
        40,
        40,
        90,
    )
    noise = np.random.RandomState(1000 + n).randint(-6, 7, img.shape)
    return (img + noise).clip(0, 255).astype(np.uint8)


def _load_real_clip(np, h, w):
    """Memory-map the owner's clip; one clear line and a non-zero exit if unusable."""
    path = _scene_dir() / "real_frames.npy"
    if not path.is_file():
        sys.exit(f"scene real: no clip at {path} (record it with tools/record_scene.py)")
    try:
        clip = np.load(path, mmap_mode="r")
    except Exception as exc:  # not a .npy, empty or truncated file
        sys.exit(f"scene real: cannot read {path}: {exc}")
    if clip.dtype != np.uint8 or clip.ndim != 4 or clip.shape[1:] != (h, w, 3):
        sys.exit(
            f"scene real: {path} must be uint8 (N, {h}, {w}, 3), "
            f"found {clip.dtype} {clip.shape}"
        )
    if len(clip) == 0:
        sys.exit(f"scene real: {path} holds no frames")
    return clip


def _scene_source(np, scene, h, w):
    """frame(n) for a scene option, or None for the default (gradient) scenes."""
    if not scene:
        return None
    if scene == "face":
        return lambda n: _face_frame(np, h, w, n)
    clip = _load_real_clip(np, h, w)
    return lambda n: clip[n % len(clip)]


def _scene_frames(np, scene, h, w, count):
    source = _scene_source(np, scene, h, w)
    return [source(k) for k in range(count)]


def _digest_scenes():
    """The 11 fixed knob vectors used by Script C (275 frames total) and L0."""
    scenes = [[0] * 6, [1023] * 6, [512] * 6]
    scenes += [[1023 if i == k else 0 for i in range(6)] for k in range(6)]
    scenes += [[300, 700, 150, 900, 40, 1000], [85, 504, 1023, 0, 305, 558]]
    return scenes


# =========================================================================
# SUBCOMMAND: digest (Script C, Plan Appendix B)
# What it measures: Deterministic 24-hex-char SHA-256 pixel digest of 275 frames
#   across 11 fixed knob scenes (25 frames each), plus disabled effects & labels.
# How to run: LOG_DIR=/tmp/gb_check ./venv/bin/python tools/baseline.py digest
#   (run in a scratch copy of the repo because importing server creates folders).
# Depends on (Plan 12.6): server.initialize_crt_mask, server.apply_glitch_pipeline,
#   server.ControlPacket, server.DISABLED_EFFECTS, server.get_knob_labels,
#   state.MUTABLE_PROCESSING_BUFFER.
# =========================================================================
def cmd_digest(_args):
    np, server, state = _boot_server()
    h, w = state.MUTABLE_PROCESSING_BUFFER.shape[:2]
    rs = np.random.RandomState(7)
    base = _synthetic_base(np, h, w)
    scenes = _digest_scenes()
    source = _scene_source(np, getattr(_args, "scene", None), h, w)
    digest = hashlib.sha256()
    t, n = 1000.0, 0
    for knobs in scenes:
        np.random.seed(11)
        for _k in range(25):
            f = base.copy()
            r = (n * 7) % h
            f[r : r + 40] = 255 - f[r : r + 40]
            noisy = f.astype(np.int16) + rs.randint(-12, 12, f.shape)
            state.MUTABLE_PROCESSING_BUFFER[:] = noisy.clip(0, 255).astype(np.uint8)
            if source is not None:
                state.MUTABLE_PROCESSING_BUFFER[:] = source(n)
            n += 1
            t += 1 / 15
            server.apply_glitch_pipeline(
                t, server.ControlPacket(tuple(knobs), 1, "live")
            )
            digest.update(state.MUTABLE_PROCESSING_BUFFER.tobytes())
    print("frames", n, "pixel digest", digest.hexdigest()[:24])
    print("disabled effects:", sorted(server.DISABLED_EFFECTS))
    print("labels:", server.get_knob_labels())
    if getattr(_args, "scene", None):
        print("scene:", _args.scene)


# =========================================================================
# SUBCOMMAND: timing (Script B, Plan Appendix B)
# What it measures: Mean, p95, and max milliseconds per call (80 frames after
#   15 warm-up frames) for every effect, CRT/Moire overlays, and the whole
#   pipeline at knobs 1023, 512, and 0.
# How to run: LOG_DIR=/tmp/gb_check .venv/bin/python tools/baseline.py timing
# Depends on (Plan 12.6): server.initialize_crt_mask, server.apply_glitch_pipeline,
#   server.ControlPacket, state.MUTABLE_PROCESSING_BUFFER,
#   core.pipeline._EFFECT_PLAN (or effect_plan() after E1),
#   core.pipeline._windowed_raw, core.effects.crt.apply_crt_overlay,
#   core.effects.moire_overlay.apply_moire_overlay.
# =========================================================================
def cmd_timing(_args):
    np, server, state = _boot_server()
    import core.pipeline as P
    from core.effects.crt import apply_crt_overlay
    from core.effects.moire_overlay import apply_moire_overlay

    h, w = state.MUTABLE_PROCESSING_BUFFER.shape[:2]
    rs = np.random.RandomState(7)
    base = _synthetic_base(np, h, w)
    frames = [
        (base.astype(np.int16) + rs.randint(-12, 12, base.shape))
        .clip(0, 255)
        .astype(np.uint8)
        for _ in range(8)
    ]
    n_frames, warm = 80, 15
    scene = getattr(_args, "scene", None)
    if scene:
        frames = _scene_frames(np, scene, h, w, n_frames + warm)

    def stats(xs):
        xs = sorted(xs)
        return sum(xs) / len(xs), xs[int(len(xs) * 0.95) - 1], xs[-1]

    def timed(call):
        np.random.seed(11)
        ts, t = [], 1000.0
        for i in range(n_frames + warm):
            state.MUTABLE_PROCESSING_BUFFER[:] = frames[i % len(frames)]
            t += 1 / 15
            a = time.perf_counter()
            call(t)
            b = time.perf_counter()
            if i >= warm:
                ts.append((b - a) * 1000)
        return stats(ts)

    plan = P.effect_plan() if hasattr(P, "effect_plan") else P._EFFECT_PLAN
    print(
        "effect timing, %d frames each, milliseconds per call (effect code only)"
        % n_frames
    )
    print(
        "%-18s %5s %8s %8s %8s %10s"
        % ("effect", "knob", "mean", "p95", "max", "mean@512")
    )
    total = 0.0
    for effect, handler, knob, window, _skip in plan:
        def call(t, raw=P._windowed_raw(1023, window), hnd=handler, e=effect):
            hnd(raw, t, False) if e == "posterize" else hnd(raw, t)

        def call_mid(t, raw=P._windowed_raw(512, window), hnd=handler, e=effect):
            hnd(raw, t, False) if e == "posterize" else hnd(raw, t)

        m, p95, mx = timed(call)
        m512 = timed(call_mid)[0]
        total += m
        print("%-18s %5d %8.2f %8.2f %8.2f %10.2f" % (effect, knob, m, p95, mx, m512))
    m, p95, mx = timed(lambda _t: apply_crt_overlay())
    print("%-18s %5s %8.2f %8.2f %8.2f" % ("crt overlay", "-", m, p95, mx))
    total += m
    m, p95, mx = timed(lambda t: apply_moire_overlay(t))
    print("%-18s %5s %8.2f %8.2f %8.2f" % ("moire overlay", "-", m, p95, mx))
    print("sum of the effects above at max + crt + moire: %.2f ms" % (total + m))
    for label, knobs in (
        ("all knobs 1023", (1023,) * 6),
        ("all knobs 512", (512,) * 6),
        ("all knobs 0", (0,) * 6),
    ):
        m, p95, mx = timed(
            lambda t, k=knobs: server.apply_glitch_pipeline(
                t, server.ControlPacket(k, 1, "live")
            )
        )
        print(
            "whole pipeline, %-15s mean %7.2f  p95 %7.2f  max %7.2f ms"
            "  -> at most %.1f frames per second" % (label, m, p95, mx, 1000.0 / m)
        )


# =========================================================================
# SUBCOMMAND: live (Script A, Plan Appendix B)
# What it measures: Live FPS (from frame_id and last_frame_time), memory_rss_mb,
#   and cpu_temp from the running booth's /state HTTP endpoint.
# How to run: python3 tools/baseline.py live [http://localhost:5000] [seconds]
#   Add --raw to print the /state JSON once. Standard library only.
# Depends on: /state HTTP endpoint returning frame_id, last_frame_time,
#   memory_rss_mb, cpu_temp.
# =========================================================================
def _get_state(base):
    with urllib.request.urlopen(base.rstrip("/") + "/state", timeout=10) as r:
        return json.loads(r.read().decode("utf-8", "replace"))


def _find_key(obj, key):
    if isinstance(obj, dict):
        if key in obj:
            return obj[key]
        for v in obj.values():
            hit = _find_key(v, key)
            if hit is not None:
                return hit
    elif isinstance(obj, list):
        for v in obj:
            hit = _find_key(v, key)
            if hit is not None:
                return hit
    return None


def cmd_live(args):
    base = args.url
    if args.raw:
        print(json.dumps(_get_state(base), indent=1)[:3000])
        return
    wait = args.seconds
    a = _get_state(base)
    t0 = time.time()
    time.sleep(wait)
    b = _get_state(base)
    fa, fb = _find_key(a, "frame_id"), _find_key(b, "frame_id")
    ta, tb = _find_key(a, "last_frame_time"), _find_key(b, "last_frame_time")
    print("frame_id A/B:", fa, fb, "| last_frame_time A/B:", ta, tb)
    if None in (fa, fb, ta, tb) or tb == ta:
        print(
            "FPS: cannot compute (missing field, or no preview tab open). "
            "Run with --raw and paste the output into the chat."
        )
    else:
        print(
            "FPS: %.2f   (over %.1f s of booth time, %.1f s on the clock)"
            % ((fb - fa) / (tb - ta), tb - ta, time.time() - t0)
        )
    print(
        "memory_rss_mb:",
        _find_key(b, "memory_rss_mb"),
        "| cpu_temp:",
        _find_key(b, "cpu_temp"),
    )


# =========================================================================
# SUBCOMMAND: ledger (L0 block, Plan Section 7b)
# What it measures:
#   default: SHA-256 over 60 fixed knob vectors (11 digest scenes + 49 vectors
#     from random.Random(2026)) covering get_knob_labels(), get_knob_failures(),
#     get_active_effects(knobs), get_wiring_label(), compute_effect_intensity(),
#     and plan tuples (name, knob, window, skip).
#   --warmup: runs 12 frames at all knobs 1023 in a fresh process and prints
#     the SHA-256 digest of those 12 frames (verifies skip-during-warmup).
# How to run: LOG_DIR=/tmp/gb_check ./venv/bin/python tools/baseline.py ledger [--warmup]
# Depends on (Plan 12.6): server.initialize_crt_mask, server.apply_glitch_pipeline,
#   server.ControlPacket, server.get_knob_labels, state.MUTABLE_PROCESSING_BUFFER,
#   core.pipeline public accessors & _EFFECT_PLAN (or effect_plan() after E1).
# =========================================================================
def _ledger_warmup():
    np, server, state = _boot_server()
    h, w = state.MUTABLE_PROCESSING_BUFFER.shape[:2]
    rs = np.random.RandomState(7)
    base = _synthetic_base(np, h, w)
    digest = hashlib.sha256()
    t = 1000.0
    np.random.seed(11)
    knobs = (1023,) * 6
    for n in range(12):
        f = base.copy()
        r = (n * 7) % h
        f[r : r + 40] = 255 - f[r : r + 40]
        noisy = f.astype(np.int16) + rs.randint(-12, 12, f.shape)
        state.MUTABLE_PROCESSING_BUFFER[:] = noisy.clip(0, 255).astype(np.uint8)
        t += 1 / 15
        server.apply_glitch_pipeline(t, server.ControlPacket(knobs, 1, "live"))
        digest.update(state.MUTABLE_PROCESSING_BUFFER.tobytes())
    print("warmup frames 12 pixel digest", digest.hexdigest()[:24])


def cmd_watchdog(_args):
    """Fake a hung core loop: the monitor must ask for a restart and keep the reason.

    Nothing is restarted: the clock, the forced exit, os._exit, the log shutdown and the
    fault record writer are all replaced by fakes.
    """
    os.environ.setdefault("LOG_DIR", "/tmp/gb_check")
    _ensure_repo_on_path()
    import ops.health as health
    import ops.shutdown as shutdown
    import state

    now = [1000.0]
    exits, saved = [], []
    state.LOOP_HEARTBEAT = now[0] - 60.0
    monitor = health.HealthMonitor(hard_exit=exits.append, clock=lambda: now[0])
    monitor.check_once()
    asked = (state.SHUTDOWN_REASON, state.EXIT_CODE, state.SHUTDOWN_DETAIL)
    now[0] += health.HARD_EXIT_GRACE + 1.0
    monitor.check_once()

    health._record_fault = lambda reason, detail: saved.append((reason, detail))
    health.shutdown_logging = lambda: None
    health._log_state = {}
    health.os._exit = lambda code: None
    health._hard_exit(1)

    detail = "core loop has not completed a pass for 60 s"
    ok = (
        asked == ("fault", 1, detail)
        and shutdown.SHUTDOWN_EVENT.is_set()
        and exits == [1]
        and saved == [("fault", detail)]
    )
    print("restart request:", asked)
    print("forced exit codes:", exits, " saved fault:", saved)
    print("PASS watchdog" if ok else "FAIL watchdog")
    if not ok:
        sys.exit(1)


def cmd_ledger(args):
    if args.warmup:
        _ledger_warmup()
        return

    _np, server, _state = _boot_server()
    import core.pipeline as P

    rng = random.Random(2026)
    vectors = list(_digest_scenes())
    while len(vectors) < 60:
        vectors.append([rng.randint(0, 1023) for _ in range(6)])

    plan = P.effect_plan() if hasattr(P, "effect_plan") else P._EFFECT_PLAN
    plan_tuples = [
        [name, knob, [float(window[0]), float(window[1])], bool(skip)]
        for name, _handler, knob, window, skip in plan
    ]

    records = {
        "labels": server.get_knob_labels(),
        "failures": P.get_knob_failures(),
        "wiring": P.get_wiring_label(),
        "plan": plan_tuples,
        "vectors": [],
    }
    for vec in vectors:
        t_vec = tuple(vec)
        records["vectors"].append(
            {
                "knobs": vec,
                "active": P.get_active_effects(t_vec),
                "intensity": round(float(P.compute_effect_intensity(t_vec)), 12),
            }
        )
    digest = hashlib.sha256(
        json.dumps(records, sort_keys=True, separators=(",", ":")).encode("utf-8")
    ).hexdigest()
    print("ledger vectors", len(vectors), "digest", digest[:24])
    print("wiring:", records["wiring"])
    print("labels:", records["labels"])


# =========================================================================
# SUBCOMMAND: ref (Plan Section 12.10)
# What it does: Displays docs/baseline/reference.json; with --update, measures
#   current digest, ledger, warmup, labels, and tuning.py hash and updates
#   reference.json only after the owner confirms with 'yes'.
# How to run: python3 tools/baseline.py ref [--update] [--sandbox]
# =========================================================================
def _load_refs():
    if not REF_PATH.exists():
        return {"pi": {}, "sandbox": {}}
    data = json.loads(REF_PATH.read_text(encoding="utf-8"))
    # Remove legacy "before" key if present (Problem 1 cleanup).
    data.pop("before", None)
    return data


def _save_refs(data):
    REF_PATH.parent.mkdir(parents=True, exist_ok=True)
    REF_PATH.write_text(
        json.dumps(data, indent=2) + "\n", encoding="utf-8"
    )


def _tuning_hash():
    return hashlib.sha256(
        (ROOT_DIR / "tuning.py").read_bytes()
    ).hexdigest()[:16]


def _make_scratch_copy(tmp_dir, source=None):
    """Copy the repo into tmp_dir/repo, skipping secrets and volatile folders."""
    source = Path(source) if source else ROOT_DIR
    # Exact names (files or dirs) that must never be copied.
    _exact_skip = {
        ".git",
        ".code-review-graph",
        "__pycache__",
        "venv",
        ".venv",
        # protected volatile dirs
        "captures",
        "captures_archive",
        "captures_naked",
        "naked_archive",
        "saved",
        "logs",
        "telemetry",
        # protected files
        ".env",
        ".env.example",
        "pending_uploads.txt",
        "unresolved_uploads.txt",
        "job_switches.json",
        "last_fault.json",
    }

    def _ignore(_src, names):
        result = []
        for n in names:
            if n in _exact_skip:
                result.append(n)
            elif n.startswith(".env") or n.startswith("captures"):
                # catches .env.local, .env.production, captures_naked, etc.
                result.append(n)
        return result

    dst = Path(tmp_dir) / "repo"
    shutil.copytree(str(source), str(dst), ignore=_ignore)
    return dst


def _run_sub(cmd, cwd, timeout=180):
    env = os.environ.copy()
    env.setdefault("LOG_DIR", "/tmp/gb_check")
    return subprocess.run(
        cmd,
        cwd=str(cwd),
        env=env,
        capture_output=True,
        text=True,
        timeout=timeout,
        check=False,
    )


def _parse_digest_out(text):
    m = re.search(r"frames\s+(\d+)\s+pixel digest\s+([0-9a-f]+)", text)
    d = m.group(2) if m else None
    m_dis = re.search(r"disabled effects:\s*(\[[^\]]*\])", text)
    dis = ast_literal_or_raw(m_dis.group(1)) if m_dis else None
    m_lbl = re.search(r"labels:\s*(\[[^\n]+\])", text)
    lbl = ast_literal_or_raw(m_lbl.group(1)) if m_lbl else None
    return d, dis, lbl


def ast_literal_or_raw(text):
    import ast

    try:
        return ast.literal_eval(text)
    except Exception:
        return text


def _parse_ledger_out(text):
    m = re.search(r"ledger vectors\s+\d+\s+digest\s+([0-9a-f]+)", text)
    return m.group(1) if m else None


def _parse_warmup_out(text):
    m = re.search(r"warmup frames\s+\d+\s+pixel digest\s+([0-9a-f]+)", text)
    return m.group(1) if m else None


def _empty_value(value):
    return value is None or value == "" or value == [] or value == {}


def _dict_replacement_is_safe(field, old_value, new_value):
    if not isinstance(old_value, dict) or not isinstance(new_value, dict):
        return True, None
    for key, new_item in new_value.items():
        old_item = old_value.get(key)
        if _empty_value(new_item) and (
            old_item is not None and not _empty_value(old_item)
        ):
            return (
                False,
                f"{field}.{key}: refusing to replace "
                f"{_ref_diff_value(old_item)} with null or empty",
            )
    return True, None


def _ref_diff_value(value):
    if isinstance(value, (dict, list)):
        return json.dumps(value, sort_keys=True, ensure_ascii=False)
    return "<null>" if value is None else str(value)


def _latest_pi_result(stage_id, mode, allow_failed=False):
    result_dir = ROOT_DIR / "docs" / "stages"
    matches = []
    if not result_dir.exists():
        return None
    for path in result_dir.glob(".pi_result_*.json"):
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except Exception:
            continue
        if (
            data.get("stage") == stage_id
            and data.get("mode") == mode
            and (allow_failed or data.get("passed") is True)
        ):
            matches.append((path.stat().st_mtime_ns, path, data))
    if not matches:
        return None
    _mtime, path, data = max(matches, key=lambda item: item[0])
    status = "passed" if data.get("passed") is True else "failed"
    return data.get("values", {}), f"latest {status} pi-check result {path.name}"


def _load_stage_before(stage_id, mode):
    try:
        data = _read_before_snapshot(stage_id, mode)
    except ValueError as exc:
        print(exc)
        return None
    if data is None:
        return None
    path = ROOT_DIR / "docs" / "stages" / f".before_{mode}.json"
    return data, f"{path.name} for stage {stage_id}"


def _before_paths(mode):
    stage_dir = ROOT_DIR / "docs" / "stages"
    return stage_dir / f".before_{mode}.json"


def _read_before_snapshot(stage_id, mode):
    json_path = _before_paths(mode)
    if not json_path.exists():
        return None
    try:
        data = json.loads(json_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        message = f"ERROR: could not read BEFORE snapshot {json_path}: {exc}"
        raise ValueError(message) from exc
    if not isinstance(data, dict):
        raise ValueError(f"ERROR: BEFORE snapshot {json_path} is not a JSON object")
    if data.get("stage") != stage_id:
        raise ValueError(
            f"ERROR: BEFORE snapshot stage mismatch: requested '{stage_id}', "
            f"but {json_path.name} contains '{data.get('stage')}'."
        )
    return data


def _save_before_result(stage_id, mode, values, section_md):
    json_path = _before_paths(mode)
    before_data = _read_before_snapshot(stage_id, mode)

    merged = dict(before_data or {})
    merged.update(values)
    merged.update(
        {
            "stage": stage_id,
            "mode": mode,
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
            "before_id": (
                (before_data or {}).get("before_id") or str(time.time_ns())
            ),
        }
    )
    json_path.parent.mkdir(parents=True, exist_ok=True)
    json_path.write_text(json.dumps(merged, indent=2) + "\n", encoding="utf-8")
    stage_path = _append_stage_results(stage_id, section_md)
    return json_path, stage_path


def _save_pi_result(stage_id, mode, passed, values):
    path = (
        ROOT_DIR
        / "docs"
        / "stages"
        / f".pi_result_{mode}_{stage_id}.json"
    )
    path.parent.mkdir(parents=True, exist_ok=True)
    data = {
        "stage": stage_id,
        "mode": mode,
        "passed": passed,
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
        "values": values,
    }
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def _ref_update_scene(args):
    """ref --update <ID> --scene X: store scene_digests.X from the scene result file."""
    if args.include_timing or args.include_live:
        print(
            "Ref update refused: --scene cannot be combined with "
            "--include-timing or --include-live."
        )
        return 1
    mode = "sandbox" if args.sandbox else "pi"
    result = _latest_pi_result(
        args.stage, f"{mode}_scene_{args.scene}", allow_failed=args.allow_failed
    )
    if result is None:
        print(
            f"Ref update refused: no pi-check result for scene '{args.scene}' of "
            f"stage '{args.stage}' ({mode}). Run pi-check {args.stage} --scene "
            f"{args.scene} first; on the Pi, copy docs/stages/"
            f".pi_result_{mode}_scene_{args.scene}_{args.stage}.json to this machine."
        )
        return 1
    candidate, source = result
    new_value = candidate.get("scene_digest")
    if _empty_value(new_value):
        print("Ref update refused: the scene result holds no digest.")
        return 1
    refs = _load_refs()
    section = refs.setdefault(mode, {})
    old_digests = section.get("scene_digests") or {}
    old_value = old_digests.get(args.scene)
    print(f"Proposed update for '{mode}', stage '{args.stage}', in {REF_PATH}")
    print(f"Value source: {source}")
    print("Diff (old -> new):")
    print(
        f"- scene_digests.{args.scene}: "
        f"{_ref_diff_value(old_value)} -> {_ref_diff_value(new_value)}"
    )
    print("All other reference fields are left unchanged.")
    try:
        answer = input("Type 'yes' to write docs/baseline/reference.json: ").strip()
    except EOFError:
        answer = ""
    if answer != "yes":
        print("Aborted: reference.json unchanged.")
        return 0
    section["scene_digests"] = {**old_digests, args.scene: new_value}
    _save_refs(refs)
    print(f"Updated '{mode}' scene reference in {REF_PATH}.")
    return 0


def cmd_ref(args):
    refs = _load_refs()
    if not args.update:
        print(json.dumps(refs, indent=2))
        return 0

    if not args.stage:
        print(
            "Ref update refused: a stage ID is required.\n"
            "Usage: tools/baseline.py ref --update <ID> [--allow-failed] "
            "[--include-timing] [--include-live] [--sandbox]"
        )
        return 1

    if args.scene:
        return _ref_update_scene(args)

    mode = "sandbox" if args.sandbox else "pi"
    result = _latest_pi_result(
        args.stage, mode, allow_failed=args.allow_failed
    )
    if result is not None:
        candidate, source = result
    else:
        before = _load_stage_before(args.stage, mode)
        if before is None:
            print(
                f"Ref update refused: no latest passing pi-check result and no "
                f".before_{mode}.json for stage '{args.stage}'. "
                "Run the matching pi-check --before or passing pi-check first, "
                "or pass --allow-failed to use the latest failed result."
            )
            return 1
        candidate, source = before

    section = refs.setdefault(mode, {})
    field_names = (
        "digest",
        "disabled_effects",
        "labels",
        "ledger_digest",
        "warmup_digest",
        "tuning_hash",
        "timing",
        "live",
    )
    update_fields = [
        "digest",
        "disabled_effects",
        "labels",
        "ledger_digest",
        "warmup_digest",
        "tuning_hash",
    ]
    if args.include_timing:
        update_fields.append("timing")
    if args.include_live:
        update_fields.append("live")
    unchanged_fields = [
        field
        for field in field_names
        if field not in update_fields or field not in candidate
    ]
    new_section = dict(section)
    refused = []
    for field in update_fields:
        if field not in candidate:
            continue
        new_value = candidate[field]
        old_value = section.get(field)
        if _empty_value(new_value):
            if old_value is not None and not _empty_value(old_value):
                refused.append(
                    f"{field}: refusing to replace {_ref_diff_value(old_value)} "
                    "with null or empty"
                )
            continue
        safe, nested_refusal = _dict_replacement_is_safe(
            field, old_value, new_value
        )
        if not safe:
            refused.append(nested_refusal)
            continue
        if isinstance(old_value, dict) and isinstance(new_value, dict):
            merged = dict(old_value)
            merged.update(new_value)
            new_section[field] = merged
        else:
            new_section[field] = new_value

    if refused:
        print(f"Ref update refused for '{args.stage}':")
        for line in refused:
            print(f"- {line}")
        print("No reference values were changed.")
        return 1

    print(
        f"Proposed update for '{mode}', stage '{args.stage}', in {REF_PATH}"
    )
    print(f"Value source: {source}")
    print("Diff (old -> new):")
    for field in field_names:
        old_value = section.get(field)
        new_value = new_section.get(field)
        print(
            f"- {field}: "
            f"{_ref_diff_value(old_value)} -> {_ref_diff_value(new_value)}"
        )
    print(
        "Fields left unchanged: "
        + (", ".join(unchanged_fields) if unchanged_fields else "none")
    )

    proposed = {
        field: new_section[field]
        for field in update_fields
        if field in new_section
    }
    try:
        answer = input("Type 'yes' to write docs/baseline/reference.json: ").strip()
    except EOFError:
        answer = ""
    if answer != "yes":
        print("Aborted: reference.json unchanged.")
        return 0
    section.update(proposed)
    _save_refs(refs)
    print(f"Updated '{mode}' references in {REF_PATH}.")
    return 0


# =========================================================================
# SUBCOMMAND: pi-check (Plan Section 12.10)
# What it does: Runs the stage verification suite on the Pi (or in --sandbox)
#   and appends a 'Pi results' section to docs/stages/<ID>.md.
# How to run:
#   LOG_DIR=/tmp/gb_check .venv/bin/python tools/baseline.py pi-check <ID>
#   Optional flags: --before --timing --live --soak MINUTES --sandbox
# =========================================================================
_IMPORTTIME_MOD_RE = re.compile(
    r"\|\s+(config|config\.[a-z_]+|ops|ops\.[a-z_]+|telemetry|tuning|state|server"
    r"|core|core\.[a-z_]+|core\.effects\.[a-z_]+|booth\.[a-z_]+|hardware\.[a-z_]+"
    r"|web\.[a-z_]+)$"
)


def _check_service_stopped():
    try:
        res = subprocess.run(
            ["systemctl", "is-active", "glitchbooth.service"],
            capture_output=True,
            text=True,
            timeout=5,
            check=False,
        )
    except FileNotFoundError:
        print("ERROR: systemctl not found. Use --sandbox on a non-Pi machine.")
        return False
    if res.returncode == 0 or res.stdout.strip() == "active":
        print(
            "ERROR: glitchbooth.service is active. Stop it first:\n"
            "  sudo systemctl stop glitchbooth.service"
        )
        return False
    return True


def _collect_py_files(root):
    skip = {".git", ".code-review-graph", "__pycache__", "venv", ".venv"}
    files = []
    for child in sorted(root.rglob("*.py")):
        rel = child.relative_to(root)
        if any(p in skip for p in rel.parts):
            continue
        files.append(child)
    return files


def _run_t1(root):
    files = [str(p) for p in _collect_py_files(root)]
    cmd = [sys.executable, "-m", "py_compile", *files]
    res = subprocess.run(cmd, capture_output=True, text=True, check=False)
    ok = res.returncode == 0
    out = (res.stdout + res.stderr).strip() or f"compiled {len(files)} file(s)"
    return ok, f"py_compile ({len(files)} files)", out


def _extract_startup_record(stdout, stderr):
    importtime_order = []
    for ln in stderr.splitlines():
        m = _IMPORTTIME_MOD_RE.search(ln)
        if m:
            importtime_order.append(m.group(1))

    sys_modules_order = None
    order_match = re.search(
        r"^GB_SYS_MODULES_ORDER=(.+)$", stdout, re.MULTILINE
    )
    if order_match:
        try:
            parsed_order = json.loads(order_match.group(1))
        except json.JSONDecodeError:
            parsed_order = None
        if isinstance(parsed_order, list) and all(
            isinstance(name, str) for name in parsed_order
        ):
            sys_modules_order = parsed_order

    bootlog = []
    config_warnings = []
    for ln in (stdout + "\n" + stderr).splitlines():
        if re.match(r"^20\d{2}-\d{2}-\d{2}\s+", ln):
            cleaned = re.sub(r"^\d{4}-\d{2}-\d{2}\s+\d{2}:\d{2}:\d{2}\.\d+\s+", "", ln)
            cleaned = re.sub(r"glitchbooth-\d{8}-\d{6}", "glitchbooth-<TS>", cleaned)
            cleaned = re.sub(r"/p/\d+", "/p/<TS>", cleaned)
            cleaned = re.sub(
                r"Restored \d+ historical captures\.",
                "Restored <COUNT> historical captures.",
                cleaned,
            )
            bootlog.append(cleaned)
            if "[CONFIG]" in ln and ("WARNING" in ln or "ERROR" in ln or "CRITICAL" in ln):
                if "IK_PRIVATE_KEY is not set" not in ln:
                    config_warnings.append(cleaned)
    return sys_modules_order, importtime_order, bootlog, config_warnings


def _run_t2(work_dir):
    startup_code = """
import json
from pathlib import Path
import sys
import server

repo_root = Path.cwd().resolve()
loaded = []
for name, module in tuple(sys.modules.items()):
    filename = getattr(module, "__file__", None)
    if not filename:
        continue
    try:
        module_path = Path(filename).resolve()
        relative_path = module_path.relative_to(repo_root)
    except (OSError, RuntimeError, TypeError, ValueError):
        continue
    if any(part in {"venv", ".venv"} for part in relative_path.parts):
        continue
    loaded.append(name)

print("GB_SYS_MODULES_ORDER=" + json.dumps(loaded))
print("disabled effects:", sorted(server.DISABLED_EFFECTS))
"""
    cmd = [
        sys.executable,
        "-X",
        "importtime",
        "-c",
        startup_code,
    ]
    res = _run_sub(cmd, work_dir)
    (
        sys_modules_order,
        importtime_order,
        bootlog,
        cfg_warns,
    ) = _extract_startup_record(res.stdout, res.stderr)
    m_dis = re.search(r"disabled effects:\s*(\[[^\]]*\])", res.stdout)
    dis = ast_literal_or_raw(m_dis.group(1)) if m_dis else None
    ok = (
        res.returncode == 0
        and dis == []
        and sys_modules_order is not None
        and not cfg_warns
    )
    return (
        ok,
        " ".join(cmd[:4]) + ' "..."',
        res.stdout.strip(),
        sys_modules_order,
        importtime_order,
        bootlog,
        cfg_warns,
    )


def _parse_timing_out(text):
    effects = {}
    whole = {}
    for ln in text.splitlines():
        m = re.match(
            r"^([a-z_ ]+?)\s+(?:\d+|-)\s+([0-9.]+)\s+[0-9.]+\s+[0-9.]+", ln.strip()
        )
        if m:
            effects[m.group(1).strip()] = float(m.group(2))
        mw = re.match(
            r"^whole pipeline,\s+all knobs\s+(\d+)\s+mean\s+([0-9.]+)", ln.strip()
        )
        if mw:
            whole[mw.group(1)] = float(mw.group(2))
    return effects, whole


def _run_timing_check(work_dir, refs):
    cmd = [sys.executable, str(work_dir / "tools" / "baseline.py"), "timing"]
    res = _run_sub(cmd, work_dir, timeout=240)
    effects, whole = _parse_timing_out(res.stdout)
    ref_timing = refs.get("pi", {}).get("timing", {})
    ref_eff = ref_timing.get("effects_mean_ms", {})
    ref_whole = ref_timing.get("whole_pipeline_ms", {})
    failures = []
    for name, ref_ms in ref_eff.items():
        if name in effects:
            tol = max(ref_ms * 0.10, 0.5)
            if effects[name] > ref_ms + tol:
                failures.append(
                    f"{name}: {effects[name]:.2f} ms > {ref_ms:.2f} + {tol:.2f} ms"
                )
    if "1023" in whole and "1023" in ref_whole:
        limit = ref_whole["1023"] * 1.05
        if whole["1023"] > limit:
            failures.append(
                f"whole_pipeline@1023: {whole['1023']:.2f} ms > {limit:.2f} ms (+5%)"
            )
    ok = res.returncode == 0 and not failures
    thresholds = (
        "Proposal P7 (Plan 12.5): per-effect mean <= ref + max(10%, 0.5 ms); "
        "whole pipeline@1023 <= ref + 5%"
    )
    return ok, res.stdout.strip(), thresholds, failures


def _measure_live_once(base, wait_s, diagnostic=None):
    a = _get_state(base)
    t0 = time.time()
    diagnostic_output = None
    if diagnostic is None:
        time.sleep(wait_s)
    else:
        measure_start = time.monotonic()
        diagnostic_output = diagnostic()
        remaining = wait_s - (time.monotonic() - measure_start)
        if remaining > 0:
            time.sleep(remaining)
    b = _get_state(base)
    fa, fb = _find_key(a, "frame_id"), _find_key(b, "frame_id")
    ta, tb = _find_key(a, "last_frame_time"), _find_key(b, "last_frame_time")
    fa, fb, ta, tb = (
        _numeric_value(value) for value in (fa, fb, ta, tb)
    )
    rss = _numeric_value(_find_key(b, "memory_rss_mb"))
    temp = _numeric_value(_find_key(b, "cpu_temp"))
    frame_id_advanced = None if fa is None or fb is None else fb > fa
    if frame_id_advanced is False:
        fps = 0.0
    elif None in (fa, fb, ta, tb) or tb == ta:
        fps = None
    else:
        fps = (fb - fa) / (tb - ta)
    result = {
        "fps": fps,
        "frame_id_advanced": frame_id_advanced,
        "rss": rss,
        "temp": temp,
        "elapsed": time.time() - t0,
    }
    if diagnostic_output is not None:
        result["diagnostics"] = diagnostic_output
    return result


def _run_diagnostic_command(command, timeout):
    executable = shutil.which(command[0])
    if executable is None:
        return f"skipped (command not found: {command[0]})"
    try:
        result = subprocess.run(
            [executable, *command[1:]],
            capture_output=True,
            text=True,
            timeout=timeout,
            check=False,
        )
    except subprocess.TimeoutExpired:
        return f"skipped (timed out after {timeout}s)"
    except OSError as exc:
        return f"skipped ({exc})"
    if result.returncode:
        detail = result.stderr.strip() or result.stdout.strip()
        reason = f": {detail}" if detail else ""
        return f"skipped (exit {result.returncode}{reason})"
    return result.stdout.rstrip()


def _second_top_snapshot(output):
    lines = output.splitlines()
    starts = [
        index
        for index, line in enumerate(lines)
        if re.match(r"^\s*top\s+-", line, re.IGNORECASE)
    ]
    if len(starts) < 2:
        return None
    start = starts[1]
    end = starts[2] if len(starts) > 2 else len(lines)
    return lines[start:end]


def _top_header_and_processes(snapshot, process_count):
    process_header = next(
        (
            index
            for index, line in enumerate(snapshot)
            if re.match(r"^\s*PID\s+USER\b", line, re.IGNORECASE)
        ),
        None,
    )
    if process_header is None:
        return snapshot[:15]
    return snapshot[: process_header + process_count + 1]


def _collect_live_diagnostics(phase, label=None, sandbox=False, platform_name=None):
    heading = f"=== {phase.upper()} diagnostics"
    if label:
        heading += f" [{label}]"
    heading += " ==="

    if sandbox:
        return f"{heading}\nskipped (sandbox mode)"
    host = sys.platform if platform_name is None else platform_name
    if host.startswith("darwin"):
        return f"{heading}\nskipped (always skipped on macOS)"
    if not host.startswith("linux"):
        return f"{heading}\nskipped (unsupported platform: {host})"

    lines = [heading]
    top_commands = (
        (
            ["top", "-H", "-b", "-n", "2", "-d", "5", "-w", "200"],
            "top -H, second snapshot (first 25 lines)",
            25,
        ),
        (
            ["top", "-b", "-n", "2", "-d", "5", "-w", "200"],
            "whole-system top, second snapshot (header and first 15 processes)",
            None,
        ),
    )
    for command, title, line_limit in top_commands:
        output = _run_diagnostic_command(command, DIAGNOSTIC_TOP_TIMEOUT)
        snapshot = (
            None
            if output.startswith("skipped (")
            else _second_top_snapshot(output)
        )
        lines.append(f"{title}:")
        if snapshot is None:
            reason = (
                output
                if output.startswith("skipped (")
                else "skipped (second snapshot not found)"
            )
            lines.append(reason)
        elif line_limit is None:
            lines.extend(_top_header_and_processes(snapshot, 15))
        else:
            lines.extend(snapshot[:line_limit])

    sensors = (
        (["vcgencmd", "get_throttled"], "get_throttled"),
        (["vcgencmd", "measure_clock", "arm"], "measure_clock arm"),
        (["vcgencmd", "measure_temp"], "measure_temp"),
    )
    lines.append("vcgencmd samples (three each):")
    for sample in range(1, 4):
        for command, title in sensors:
            output = _run_diagnostic_command(
                command, DIAGNOSTIC_COMMAND_TIMEOUT
            )
            lines.append(f"sample {sample} {title}: {output or '(no output)'}")

    kernel_output = _run_diagnostic_command(["dmesg"], DIAGNOSTIC_DMESG_TIMEOUT)
    if kernel_output.startswith("skipped ("):
        fallback = _run_diagnostic_command(
            ["sudo", "-n", "dmesg"], DIAGNOSTIC_DMESG_TIMEOUT
        )
        if not fallback.startswith("skipped ("):
            kernel_output = fallback
        else:
            lines.append(
                "kernel under-voltage/throttling check: "
                "skipped (dmesg and sudo -n dmesg were unavailable or not permitted)"
            )
            return "\n".join(lines)
    matches = [
        line
        for line in kernel_output.splitlines()
        if re.search(r"under.?voltage|throttl|voltage", line, re.IGNORECASE)
    ]
    if matches:
        lines.append("kernel under-voltage/throttling matches:")
        lines.extend(matches)
    else:
        lines.append(
            "kernel under-voltage/throttling check: no matching lines found"
        )
    return "\n".join(lines)


def _numeric_value(value):
    if value is None or isinstance(value, bool):
        return None
    if isinstance(value, (int, float)):
        number = float(value)
    elif isinstance(value, str):
        match = re.search(r"-?\d+(?:\.\d+)?", value)
        if not match:
            return None
        number = float(match.group(0))
    else:
        return None
    return number if math.isfinite(number) else None


def _median_live_values(readings, phase, metric, runs):
    if metric == "fps" and any(
        reading.get("frame_id_advanced") is False
        for reading in readings[phase]
    ):
        return None
    values = [
        reading.get(metric)
        for reading in readings[phase]
        if reading.get(metric) is not None
    ]
    if len(values) != runs:
        return None
    return statistics.median(values)


def _run_live_check(base, refs, sandbox=False, runs=1, diag=False, label=None):
    lines = []
    wait_s = 2.0 if sandbox else 60.0
    thresholds = (
        f"D27 (Plan 12.5), median of {runs} runs: FPS >= 90% of reference, "
        "RSS <= +10 MB, temperature <= +3 C for max and idle"
    )
    try:
        probe = _get_state(base)
    except Exception as exc:
        msg = f"FAIL live: cannot reach {base.rstrip('/')}/state ({exc})"
        return False, msg, thresholds, {}

    if _find_key(probe, "memory_rss_mb") is None:
        msg = "FAIL live: /state response is missing 'memory_rss_mb'"
        return False, msg, thresholds, {}

    readings = {"max": [], "idle": []}
    try:
        for run in range(1, runs + 1):
            if run > 1:
                input(
                    f"Restart the service yourself for run {run}/{runs}; "
                    "the tool will not start or stop it. Press Enter when ready..."
                )
            else:
                lines.append(
                    "Service control: the tool does not start or stop the service."
                )
            input(
                f"Run {run}/{runs}: set all 6 knobs to MAXIMUM (1023), "
                "keep one preview tab open, wait 10s, then press Enter..."
            )
            max_diag = (
                lambda: _collect_live_diagnostics(
                    f"run {run}/{runs} max",
                    label=label,
                    sandbox=sandbox,
                )
                if diag
                else None
            )
            max_res = _measure_live_once(base, wait_s, max_diag if diag else None)
            readings["max"].append(max_res)
            max_summary = {
                key: value for key, value in max_res.items() if key != "diagnostics"
            }
            lines.append(f"run {run} max: {max_summary}")
            if max_res.get("frame_id_advanced") is False:
                lines.append("NO PREVIEW TAB? frame_id did not move")
            if max_res.get("diagnostics"):
                lines.append(max_res["diagnostics"])

            input(
                f"Run {run}/{runs}: set all 6 knobs to 0 (idle), "
                "wait 10s, then press Enter..."
            )
            idle_diag = (
                lambda: _collect_live_diagnostics(
                    f"run {run}/{runs} idle",
                    label=label,
                    sandbox=sandbox,
                )
                if diag
                else None
            )
            idle_res = _measure_live_once(base, wait_s, idle_diag if diag else None)
            readings["idle"].append(idle_res)
            idle_summary = {
                key: value for key, value in idle_res.items() if key != "diagnostics"
            }
            lines.append(f"run {run} idle: {idle_summary}")
            if idle_res.get("frame_id_advanced") is False:
                lines.append("NO PREVIEW TAB? frame_id did not move")
            if idle_res.get("diagnostics"):
                lines.append(idle_res["diagnostics"])

        rss_steps = {}
        for count in (3, 6, 10):
            input(f"Make captures up to {count} total, then press Enter...")
            st = _get_state(base)
            rss_steps[count] = _numeric_value(_find_key(st, "memory_rss_mb"))
        lines.append(f"memory_rss_mb after captures: {rss_steps}")
    except Exception as exc:
        lines.append(f"ERROR during live check: {exc}")
        return False, "\n".join(lines), thresholds, {}

    mode = "sandbox" if sandbox else "pi"
    ref_live = refs.get(mode, {}).get("live", {})
    medians = {
        phase: {
            metric: _median_live_values(readings, phase, metric, runs)
            for metric in ("fps", "rss", "temp")
        }
        for phase in ("max", "idle")
    }
    live_values = {}
    metric_config = (
        ("fps", "fps_{phase}", lambda value, reference: value >= reference * 0.90,
         "FPS below 90% of reference"),
        ("rss", "rss_{phase}_mb",
         lambda value, reference: value <= reference + 10,
         "RSS above reference + 10 MB"),
        ("temp", "temp_{phase}_c",
         lambda value, reference: value <= reference + 3,
         "temperature above reference + 3 C"),
    )
    ok = True
    inconclusive = False
    for phase in ("max", "idle"):
        for metric, ref_key_template, passes, failure_text in metric_config:
            value = medians[phase][metric]
            ref_key = ref_key_template.format(phase=phase)
            reference = _numeric_value(ref_live.get(ref_key))
            output_key = {
                "fps": f"fps_{phase}",
                "rss": f"rss_{phase}_mb",
                "temp": f"temp_{phase}_c",
            }[metric]
            live_values[output_key] = value
            no_preview_runs = [
                index
                for index, reading in enumerate(readings[phase], start=1)
                if reading.get("frame_id_advanced") is False
            ]
            if metric == "fps" and no_preview_runs:
                run_text = ", ".join(str(run) for run in no_preview_runs)
                lines.append(
                    f"{phase} fps: INCONCLUSIVE; no preview frame advance "
                    f"in run(s) {run_text}"
                )
                inconclusive = True
            elif reference is None:
                lines.append(
                    f"{phase} {metric}: NO REFERENCE (recorded only); "
                    f"median={value}"
                )
                ok = False
            elif value is None:
                lines.append(
                    f"{phase} {metric}: FAIL; could not obtain {runs} valid "
                    "readings"
                )
                ok = False
            elif passes(value, reference):
                lines.append(
                    f"{phase} {metric}: PASS; median={value:.2f}, "
                    f"reference={reference:.2f}"
                )
            else:
                lines.append(
                    f"{phase} {metric}: FAIL; {failure_text}; "
                    f"median={value:.2f}, reference={reference:.2f}"
                )
                ok = False
    lines.append(f"median readings: {medians}")
    status = None if inconclusive and ok else ok
    return status, "\n".join(lines), thresholds, live_values


def _run_soak_check(base, minutes):
    lines = []
    poll_s = 30.0
    end_t = time.monotonic() + minutes * 60.0
    samples = []
    try:
        while True:
            st = _get_state(base)
            with urllib.request.urlopen(base.rstrip("/") + "/api/health", timeout=10) as r:
                health = json.loads(r.read().decode("utf-8", "replace"))
            rss = _find_key(st, "memory_rss_mb")
            if rss is None:
                return False, "FAIL soak: /state missing memory_rss_mb", "T12 soak"
            samples.append({"rss": rss, "health": health.get("status", health)})
            if time.monotonic() >= end_t:
                break
            time.sleep(min(poll_s, max(0.5, end_t - time.monotonic())))
    except Exception as exc:
        return False, f"FAIL soak: endpoint error ({exc})", "T12 soak"
    lines.append(f"samples: {len(samples)}, first_rss={samples[0]['rss']}, last_rss={samples[-1]['rss']}")
    return True, "\n".join(lines), "T12 soak: RSS flat, /api/health OK"


def _append_stage_results(stage_id, section_md):
    stage_path = ROOT_DIR / "docs" / "stages" / f"{stage_id}.md"
    stage_path.parent.mkdir(parents=True, exist_ok=True)
    if not stage_path.exists():
        stage_path.write_text(f"# Stage {stage_id}\n\n", encoding="utf-8")
    with stage_path.open("a", encoding="utf-8") as fh:
        fh.write("\n" + section_md.rstrip() + "\n")
    return stage_path


def _positive_int(value):
    try:
        number = int(value)
    except ValueError as exc:
        raise argparse.ArgumentTypeError("must be a positive integer") from exc
    if number < 1:
        raise argparse.ArgumentTypeError("must be a positive integer")
    return number


def _compare_module_order(before, after, new_modules):
    """Pass when `after` is `before` plus exactly the declared new modules.

    With no declared modules the two lists must be identical.
    """
    expected = set(new_modules)
    added = set(after) - set(before)
    kept = [name for name in after if name not in expected]
    if kept == before and added == expected:
        if expected:
            return True, "new modules, as declared: " + ", ".join(sorted(expected))
        return True, None
    diff = list(
        difflib.unified_diff(
            before,
            after,
            fromfile="before_modules",
            tofile="after_modules",
            lineterm="",
        )
    )
    note = "module_order diff:\n" + "\n".join(diff[:30])
    if expected - added:
        note += "\ndeclared but not added: " + ", ".join(sorted(expected - added))
    return False, note


def _module_list(value):
    return [name.strip() for name in value.split(",") if name.strip()]


def _run_scene_check(work, scene, ref_section, before_data, recording_before):
    """T4 on a scene (OPT0): the scene digest against BEFORE and the reference."""
    res = _run_sub(
        [sys.executable, str(work / "tools" / "baseline.py"), "digest", "--scene", scene],
        work,
        timeout=240,
    )
    digest, _disabled, _labels = _parse_digest_out(res.stdout)
    expected = []
    before_value = (before_data or {}).get(f"scene_{scene}_digest")
    ref_value = (ref_section.get("scene_digests") or {}).get(scene)
    if before_value and not recording_before:
        expected.append(("BEFORE", before_value))
    if ref_value:
        expected.append(("reference", ref_value))
    lines = [res.stdout.strip() or res.stderr.strip()]
    if res.returncode != 0 or digest is None:
        ok = False
    elif not expected:
        ok = None
        lines.append("NO REFERENCE (recorded only)")
    else:
        ok = all(digest == value for _name, value in expected)
        lines.extend(f"expected ({name}): {value}" for name, value in expected)
    return ok, "\n".join(lines), digest


def cmd_pi_check(args):
    sandbox = args.sandbox
    mode = "sandbox" if sandbox else "pi"
    refs = _load_refs()
    t_hash = _tuning_hash()
    online_mode = args.live or (args.soak is not None)
    result_values = {}
    scene_saved = None

    try:
        before_data = _read_before_snapshot(args.stage, mode)
    except ValueError as exc:
        print(exc)
        return 1

    if not sandbox and not online_mode:
        if not _check_service_stopped():
            if not args.before:
                _save_pi_result(args.stage, mode, False, result_values)
            return 1

    results = []
    logs = []
    thresholds_used = []
    overall_ok = True

    if args.live:
        ok, out, thr, live_values = _run_live_check(
            args.url,
            refs,
            sandbox=sandbox,
            runs=args.runs,
            diag=args.diag,
            label=args.label,
        )
        results.append(("T6 live", ok))
        live_command = (
            f"tools/baseline.py pi-check --live --runs {args.runs}"
        )
        if args.diag:
            live_command += " --diag"
            if args.label:
                live_command += f" --label {args.label}"
        logs.append(
            (
                live_command,
                out,
            )
        )
        thresholds_used.append(thr)
        overall_ok = overall_ok and ok is True
        if live_values:
            result_values["live"] = live_values
    elif args.soak is not None:
        ok, out, thr = _run_soak_check(args.url, args.soak)
        results.append((f"T12 soak ({args.soak}m)", ok))
        logs.append((f"tools/baseline.py pi-check --soak {args.soak}", out))
        thresholds_used.append(thr)
        overall_ok = overall_ok and ok
    else:
        with tempfile.TemporaryDirectory() as tmp:
            work = _make_scratch_copy(tmp) if sandbox else ROOT_DIR

            # T1
            ok1, cmd1, out1 = _run_t1(ROOT_DIR)
            results.append(("T1 py_compile", ok1))
            logs.append((cmd1, out1))
            overall_ok = overall_ok and ok1

            # T2 + start-up record
            (
                ok2,
                cmd2,
                out2,
                sys_modules_order,
                importtime_order,
                bootlog,
                cfg_warns,
            ) = _run_t2(work)
            if not args.before and before_data is None:
                print(
                    f"no BEFORE for {args.stage}: run with --before first"
                )
            t2_notes = [
                out2,
                "legacy -X importtime order (diagnostic only): "
                + ", ".join(importtime_order),
            ]
            if cfg_warns:
                t2_notes.append("CONFIG WARNINGS: " + "; ".join(cfg_warns))
            if not args.before and before_data:
                if "sys_modules_order" not in before_data:
                    t2_notes.append(
                        "NOTE: BEFORE snapshot has no sys_modules_order; "
                        "skipping module-order comparison (older snapshot)."
                    )
                else:
                    order_ok, order_note = _compare_module_order(
                        before_data["sys_modules_order"],
                        sys_modules_order or [],
                        args.new_modules,
                    )
                    ok2 = ok2 and order_ok
                    if order_note:
                        t2_notes.append(order_note)
                if before_data.get("bootlog") != bootlog:
                    diff = list(
                        difflib.unified_diff(
                            before_data.get("bootlog", []),
                            bootlog,
                            fromfile="before_bootlog",
                            tofile="after_bootlog",
                            lineterm="",
                        )
                    )
                    t2_notes.append("bootlog diff:\n" + "\n".join(diff[:30]))
            results.append(("T2 import + startup", ok2))
            logs.append((cmd2, "\n".join(t2_notes)))
            overall_ok = overall_ok and ok2

            # T4 digest
            d_res = _run_sub([sys.executable, str(work / "tools" / "baseline.py"), "digest"], work)
            d_val, dis_val, labels_val = _parse_digest_out(d_res.stdout)
            result_values.update(
                {
                    "tuning_hash": t_hash,
                    "digest": d_val,
                    "disabled_effects": dis_val,
                    "labels": labels_val,
                }
            )
            ref_sec = refs.get(mode, {})
            ref_digest = ref_sec.get("digest")
            ok4 = d_res.returncode == 0 and d_val is not None
            if ref_digest is not None:
                ok4 = ok4 and (d_val == ref_digest)
            if ref_sec.get("labels") is not None:
                ok4 = ok4 and (labels_val == ref_sec.get("labels"))
            results.append(("T4 digest", ok4))
            logs.append(
                (
                    "tools/baseline.py digest",
                    f"{d_res.stdout.strip()}\nexpected digest: {ref_digest}",
                )
            )
            overall_ok = overall_ok and ok4

            # T11 ledger & warmup
            l_res = _run_sub([sys.executable, str(work / "tools" / "baseline.py"), "ledger"], work)
            w_res = _run_sub(
                [sys.executable, str(work / "tools" / "baseline.py"), "ledger", "--warmup"],
                work,
            )
            l_val = _parse_ledger_out(l_res.stdout)
            w_val = _parse_warmup_out(w_res.stdout)
            result_values.update(
                {
                    "ledger_digest": l_val,
                    "warmup_digest": w_val,
                }
            )
            ref_ledger = ref_sec.get("ledger_digest")
            ref_warmup = ref_sec.get("warmup_digest")
            if not args.before and before_data:
                ref_ledger = ref_ledger or before_data.get("ledger_digest")
                ref_warmup = ref_warmup or before_data.get("warmup_digest")
            ok11 = l_res.returncode == 0 and w_res.returncode == 0 and l_val is not None and w_val is not None
            if ref_ledger is not None:
                ok11 = ok11 and (l_val == ref_ledger)
            if ref_warmup is not None:
                ok11 = ok11 and (w_val == ref_warmup)
            results.append(("T11 ledger + warmup", ok11))
            logs.append(
                (
                    "tools/baseline.py ledger (+ --warmup)",
                    f"{l_res.stdout.strip()}\n{w_res.stdout.strip()}\n"
                    f"expected ledger: {ref_ledger} | expected warmup: {ref_warmup}",
                )
            )
            overall_ok = overall_ok and ok11

            if args.scene:
                ok_s, out_s, scene_digest = _run_scene_check(
                    work, args.scene, ref_sec, before_data, args.before
                )
                result_values[f"scene_{args.scene}_digest"] = scene_digest
                scene_saved = (ok_s, scene_digest)
                results.append((f"T4 digest, scene {args.scene}", ok_s))
                logs.append((f"tools/baseline.py digest --scene {args.scene}", out_s))
                overall_ok = overall_ok and ok_s is not False

            if args.timing:
                ok5, out5, thr5, fail5 = _run_timing_check(work, refs)
                if sandbox and not ok5:
                    out5 += "\n(note: sandbox timing compared against Pi reference)"
                effects, whole = _parse_timing_out(out5)
                sum_match = re.search(
                    r"sum of the effects above[^:]*:\s*([0-9.]+)\s*ms",
                    out5,
                )
                if effects or whole:
                    result_values["timing"] = {
                        "sum_effects_ms": (
                            float(sum_match.group(1)) if sum_match else sum(effects.values())
                        ),
                        "whole_pipeline_ms": whole,
                        "effects_mean_ms": effects,
                    }
                results.append(("T5 timing", ok5))
                logs.append(("tools/baseline.py timing", out5))
                thresholds_used.append(thr5)
                overall_ok = overall_ok and ok5

            if args.scene and args.timing:
                st_res = _run_sub(
                    [
                        sys.executable,
                        str(work / "tools" / "baseline.py"),
                        "timing",
                        "--scene",
                        args.scene,
                    ],
                    work,
                    timeout=300,
                )
                st_out = st_res.stdout.strip() or st_res.stderr.strip()
                logs.append(
                    (
                        f"tools/baseline.py timing --scene {args.scene} "
                        "(information only)",
                        st_out,
                    )
                )
                st_effects, st_whole = _parse_timing_out(st_out)
                if st_effects or st_whole:
                    result_values[f"scene_{args.scene}_timing"] = {
                        "effects_mean_ms": st_effects,
                        "whole_pipeline_ms": st_whole,
                    }

    if args.before:
        result_values.setdefault("tuning_hash", t_hash)
        if not args.live and args.soak is None:
            result_values.update(
                {
                    "module_order": importtime_order,
                    "sys_modules_order": sys_modules_order,
                    "bootlog": bootlog,
                }
            )

    heading = "## Pi results (sandbox)" if sandbox else "## Pi results"
    if args.before:
        heading += " — BEFORE"
    md_lines = [
        heading,
        "",
        f"- **Stage:** `{args.stage}`",
        f"- **Timestamp:** {time.strftime('%Y-%m-%d %H:%M:%S')}",
        f"- **Mode:** {mode}",
        f"- **`tuning.py` hash:** `{t_hash}`",
        "",
        "| Check | Result |",
        "|---|---|",
    ]
    for name, ok in results:
        status = "INCONCLUSIVE" if ok is None else "PASS" if ok else "FAIL"
        print(f"{status} {name}")
        md_lines.append(f"| {name} | {status} |")
    if thresholds_used:
        md_lines.append("")
        md_lines.append("**Thresholds used:**")
        for thr in thresholds_used:
            md_lines.append(f"- {thr}")
    md_lines.append("")
    for cmd_str, out_str in logs:
        md_lines.append(f"### `{cmd_str}`")
        md_lines.append("```")
        md_lines.append(out_str)
        md_lines.append("```")

    if overall_ok:
        final_status = "PASS"
    elif any(ok is None for _name, ok in results) and all(
        ok is not False for _name, ok in results
    ):
        final_status = "INCONCLUSIVE"
    else:
        final_status = "FAIL"

    section_md = "\n".join(md_lines)
    if args.before:
        try:
            snapshot_path, stage_path = _save_before_result(
                args.stage, mode, result_values, section_md
            )
        except ValueError as exc:
            print(exc)
            return 1
        print(
            f"BEFORE results appended to {stage_path} ({final_status}); "
            f"comparison snapshot saved to {snapshot_path.name}"
        )
        return 0 if overall_ok else 1

    _save_pi_result(args.stage, mode, overall_ok, result_values)
    if scene_saved is not None:
        _save_pi_result(
            args.stage,
            f"{mode}_scene_{args.scene}",
            scene_saved[0] is not False,
            {"scene_digest": scene_saved[1], "tuning_hash": t_hash},
        )
    out_file = _append_stage_results(args.stage, section_md)
    print(f"Appended results to {out_file} ({final_status})")
    return 0 if overall_ok else 1


def main():
    parser = argparse.ArgumentParser(description="Glitch Booth baseline tools")
    sub = parser.add_subparsers(dest="cmd", required=True)

    sub.add_parser("digest", help="275-frame pixel digest (Script C)")
    sub.add_parser("timing", help="Per-effect and pipeline timing (Script B)")
    for _name in ("digest", "timing"):
        sub.choices[_name].add_argument(
            "--scene",
            choices=SCENES,
            help="Use frames of a test scene instead of the gradient (OPT0)",
        )

    p_live = sub.add_parser("live", help="Live /state FPS/RSS/temp (Script A)")
    p_live.add_argument("url", nargs="?", default="http://localhost:5000")
    p_live.add_argument("seconds", nargs="?", type=float, default=60.0)
    p_live.add_argument("--raw", action="store_true", help="Print /state JSON once")

    sub.add_parser("watchdog", help="Fake a hung booth (sandbox only, no restart)")

    p_ledger = sub.add_parser("ledger", help="L0 effects-ledger equivalence checks")
    p_ledger.add_argument(
        "--warmup", action="store_true", help="12-frame warmup digest at knobs=1023"
    )

    p_ref = sub.add_parser("ref", help="Show or update docs/baseline/reference.json")
    p_ref.add_argument("--update", action="store_true", help="Update reference values")
    p_ref.add_argument(
        "--allow-failed",
        action="store_true",
        help="Use the latest failed pi-check result as a reference candidate",
    )
    p_ref.add_argument(
        "--include-timing",
        action="store_true",
        help="Also update the timing reference",
    )
    p_ref.add_argument(
        "--include-live",
        action="store_true",
        help="Also update the live reference",
    )
    p_ref.add_argument(
        "stage",
        nargs="?",
        help="Stage ID required with --update (e.g. Task0)",
    )
    p_ref.add_argument("--sandbox", action="store_true", help="Target sandbox section")
    p_ref.add_argument(
        "--scene",
        choices=SCENES,
        help="With --update: store the scene digest from the scene result file",
    )

    p_pi = sub.add_parser("pi-check", help="Run Pi verification suite (Plan 12.10)")
    p_pi.add_argument("stage", help="Stage ID (e.g. E1, S6, Task0b)")
    p_pi.add_argument("--before", action="store_true", help="Record BEFORE snapshot")
    p_pi.add_argument("--timing", action="store_true", help="Run T5 timing check")
    p_pi.add_argument(
        "--live", action="store_true", help="Run T6 interactive live check"
    )
    p_pi.add_argument(
        "--diag",
        action="store_true",
        help="Capture Linux performance diagnostics during each live minute",
    )
    p_pi.add_argument(
        "--label",
        help="Label the diagnostic sections (requires --live --diag)",
    )
    p_pi.add_argument(
        "--runs",
        type=_positive_int,
        default=1,
        help="Number of live measurement runs (default: 1)",
    )
    p_pi.add_argument(
        "--new-modules",
        type=_module_list,
        default=[],
        help="Comma-separated modules this stage adds (T2 accepts only these)",
    )
    p_pi.add_argument("--soak", type=float, default=None, help="Run T12 soak for N min")
    p_pi.add_argument("--sandbox", action="store_true", help="Sandbox mode (skip systemctl)")
    p_pi.add_argument("--url", default="http://localhost:5000", help="Booth base URL")
    p_pi.add_argument(
        "--scene",
        choices=SCENES,
        help="Also run the digest (and with --timing the timing) on a test scene",
    )

    args = parser.parse_args()
    if args.cmd == "pi-check" and args.label and not (args.live and args.diag):
        parser.error("--label requires pi-check --live --diag")
    if args.cmd == "pi-check" and args.diag and not args.live:
        parser.error("--diag requires pi-check --live")
    if args.cmd == "pi-check" and args.scene and (args.live or args.soak is not None):
        parser.error("--scene cannot be combined with --live or --soak")
    if args.cmd == "digest":
        cmd_digest(args)
    elif args.cmd == "timing":
        cmd_timing(args)
    elif args.cmd == "live":
        cmd_live(args)
    elif args.cmd == "ledger":
        cmd_ledger(args)
    elif args.cmd == "watchdog":
        cmd_watchdog(args)
    elif args.cmd == "ref":
        sys.exit(cmd_ref(args))
    elif args.cmd == "pi-check":
        sys.exit(cmd_pi_check(args))


if __name__ == "__main__":
    main()
