"""Effect pipeline: which effects act on which knob, the plan, and the per-frame run.

Moved from server.py unchanged (function and class bodies identical, names unchanged).
No thread, file access or log line when this module is imported; it only creates its
buffers and tables. (Importing it imports every effect module.)
"""

import importlib
import logging
import math
import sys
import traceback

from core.scale import n
from tuning import (
    _CRASH_LIMITS,
    _CRASH_LIMITS_MAX,
    DISABLED_EFFECTS,
    EFFECT_ORDER,
    EFFECT_SETTINGS,
    EFFECT_STATS_MIN_KNOB,
    KNOB_ATTACHMENTS,
    KNOB_EMPTY_LABEL,
)

logger = logging.getLogger("glitchbooth.core.pipeline")


def _effect_module_names():
    names = set()
    order = EFFECT_ORDER if isinstance(EFFECT_ORDER, (list, tuple)) else ()
    settings = EFFECT_SETTINGS if isinstance(EFFECT_SETTINGS, (list, tuple)) else ()
    for effect in order:
        if _valid_effect_name(effect):
            names.add(effect)
    for row in settings:
        if isinstance(row, (list, tuple)) and row and _valid_effect_name(row[0]):
            names.add(row[0])
    names.update(("crt", "moire_overlay"))
    return tuple(sorted(names))


def _valid_effect_name(effect):
    return (
        isinstance(effect, str)
        and effect.isascii()
        and effect.isidentifier()
        and effect.islower()
        and not effect.startswith("_")
    )


_EFFECT_MODULE_NAMES = _effect_module_names()
_MISSING_EFFECT_MODULES = set()
_EFFECT_IMPORT_FAILURES = {}
for _effect_name in _EFFECT_MODULE_NAMES:
    _module_name = f"core.effects.{_effect_name}"
    try:
        importlib.import_module(_module_name)
    except Exception as exc:
        _MISSING_EFFECT_MODULES.add(_effect_name)
        if isinstance(exc, SyntaxError):
            _filename = exc.filename or "<unknown>"
            _line = exc.lineno or 0
        elif isinstance(exc, ModuleNotFoundError) and exc.name == _module_name:
            _filename = f"core/effects/{_effect_name}.py (missing)"
            _line = 0
        else:
            _frames = traceback.extract_tb(exc.__traceback__)
            if _frames:
                _filename = _frames[-1].filename
                _line = _frames[-1].lineno
            else:
                _filename = "<unknown>"
                _line = 0
        _EFFECT_IMPORT_FAILURES[_effect_name] = (
            "import",
            type(exc).__name__,
            " ".join(str(exc).split()),
            f"{_filename}:{_line}",
        )


def _format_effect_import_failure(effect):
    stage, error, message, location = _EFFECT_IMPORT_FAILURES[effect]
    return f"{stage} failed at {location} ({error}): {message}; effect disabled"


if "crt" in _MISSING_EFFECT_MODULES:

    def apply_crt_overlay():
        return None

else:
    apply_crt_overlay = sys.modules["core.effects.crt"].apply_crt_overlay

if "moire_overlay" in _MISSING_EFFECT_MODULES:

    def apply_moire_overlay(current_time):
        return None

else:
    apply_moire_overlay = sys.modules[
        "core.effects.moire_overlay"
    ].apply_moire_overlay

# WARM-UP REGISTER AND PACKET CORRUPTION STATE
# =========================================================================
WARMUP_FRAMES = 10
WARMUP_COUNTER = 0


# =========================================================================
# EFFECT ACTIVITY: acting(effect, raw_knob)
# =========================================================================
def acting(effect, raw_knob):
    module = sys.modules.get(f"core.effects.{effect}")
    check = getattr(module, f"_acts_{effect}", None) if module else None
    return check(raw_knob) if check is not None else raw_knob > 0


# =========================================================================
# EFFECT HANDLERS, ATTACHMENTS, ORDER AND PER-EFFECT KNOB WINDOWS
# =========================================================================
_EFFECT_PLAN = []
_KNOB_LABELS = [KNOB_EMPTY_LABEL] * 6
_KNOB_FAILED = [False] * 6  # True: an effect on this knob was switched off at startup
_ASCII_ATTACHMENT = None  # (knob, window) of the ASCII effect while it is in the plan
_EFFECT_SETTINGS_BY_NAME = {}
_LABELS_BY_EFFECT = {}
_REPORTED_CONFIG_KEYS = set()


def _is_finite_number(value):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return False
    try:
        return math.isfinite(value)
    except OverflowError:
        return False


def _setting_problem_key(effect, index):
    return effect if isinstance(effect, str) else f"EFFECT_SETTINGS row {index}"


def _validate_effect_settings():
    problems = {}
    labels = {}
    candidate_rows = {}
    stats_names = {}

    def add_problem(key, message):
        problems.setdefault(key, []).append(message)

    order = EFFECT_ORDER if isinstance(EFFECT_ORDER, (tuple, list)) else ()
    order_names = set()
    for index, effect in enumerate(order):
        if not _valid_effect_name(effect):
            add_problem(
                f"EFFECT_ORDER row {index}",
                f"EFFECT_ORDER row {index} has invalid effect name {effect!r}",
            )
        elif effect in order_names:
            add_problem(effect, f"{effect!r} appears more than once in EFFECT_ORDER")
        else:
            order_names.add(effect)

    settings = EFFECT_SETTINGS if isinstance(EFFECT_SETTINGS, (tuple, list)) else ()
    seen_settings = set()
    for index, row in enumerate(settings):
        effect = row[0] if isinstance(row, (tuple, list)) and row else None
        key = _setting_problem_key(effect, index)
        if not isinstance(row, (tuple, list)) or len(row) != 6:
            add_problem(key, f"{key} must contain six values")
            continue
        name, window, cost, skip, label, stats_name = row
        if not _valid_effect_name(name):
            add_problem(key, f"{key} has invalid effect name {name!r}")
            continue
        if name in seen_settings:
            add_problem(name, f"{name!r} appears more than once in EFFECT_SETTINGS")
        seen_settings.add(name)
        if name not in order_names:
            add_problem(name, f"{name!r} is not present in EFFECT_ORDER")
        if isinstance(label, str) and label.strip():
            labels.setdefault(name, label)
        else:
            add_problem(name, "label must be a non-empty string")
        if isinstance(stats_name, str) and stats_name.strip():
            previous = stats_names.get(stats_name)
            if previous is not None:
                add_problem(previous, f"statistics name {stats_name!r} is duplicated")
                add_problem(name, f"statistics name {stats_name!r} is duplicated")
            else:
                stats_names[stats_name] = name
        else:
            add_problem(name, "statistics name must be a non-empty string")
        if (
            not isinstance(window, (tuple, list))
            or len(window) != 2
            or not all(_is_finite_number(part) for part in window)
            or not 0 <= float(window[0]) < float(window[1]) <= 1
        ):
            add_problem(name, f"window {window!r} must satisfy 0 <= low < high <= 1")
        if not _is_finite_number(cost) or cost < 0:
            add_problem(name, f"cost {cost!r} must be a finite non-negative number")
        if not isinstance(skip, bool):
            add_problem(name, f"skip warm-up value {skip!r} must be True or False")
        module = sys.modules.get(f"core.effects.{name}")
        if name in _MISSING_EFFECT_MODULES or module is None:
            failure = _EFFECT_IMPORT_FAILURES.get(name)
            if failure is None:
                add_problem(name, "matching core/effects module is missing")
            else:
                add_problem(name, _format_effect_import_failure(name))
        else:
            missing_functions = [
                function
                for function in (f"_acts_{name}", f"apply_{name}")
                if not callable(getattr(module, function, None))
            ]
            if missing_functions:
                add_problem(
                    name,
                    "missing callable " + " and ".join(missing_functions),
                )
        if name not in problems:
            candidate_rows[name] = (
                name,
                (float(window[0]), float(window[1])),
                float(cost),
                skip,
                label,
                stats_name,
            )

    for effect in order_names - seen_settings:
        add_problem(effect, f"{effect!r} has no EFFECT_SETTINGS row")
        if effect in _MISSING_EFFECT_MODULES:
            failure = _EFFECT_IMPORT_FAILURES.get(effect)
            if failure is not None:
                add_problem(effect, _format_effect_import_failure(effect))

    for table_name, table in (
        ("_CRASH_LIMITS", _CRASH_LIMITS),
        ("_CRASH_LIMITS_MAX", _CRASH_LIMITS_MAX),
    ):
        if not isinstance(table, dict):
            _report_config_once(
                f"guard:{table_name}",
                f"{table_name} must be a mapping",
            )
            continue
        for name, row in table.items():
            effect = row[1] if isinstance(row, (tuple, list)) and len(row) > 1 else None
            if not _valid_effect_name(effect) or effect not in order_names | {
                "crt",
                "moire_overlay",
            }:
                _report_config_once(
                    f"guard:{table_name}:{name}",
                    f"{table_name}[{name!r}] refers to unknown effect {effect!r}",
                    effect if isinstance(effect, str) else None,
                )

    for effect, messages in problems.items():
        if _valid_effect_name(effect):
            DISABLED_EFFECTS.add(effect)
        _report_config_once(
            f"effect:{effect}",
            f"{effect}: " + "; ".join(dict.fromkeys(messages)),
            effect if _valid_effect_name(effect) else None,
        )

    for effect in ("crt", "moire_overlay"):
        if effect in _EFFECT_IMPORT_FAILURES:
            _report_config_once(
                f"effect:{effect}",
                f"{effect}: {_format_effect_import_failure(effect)}",
                effect,
            )

    valid_rows = {
        effect: row
        for effect, row in candidate_rows.items()
        if effect not in problems and effect not in DISABLED_EFFECTS
    }
    return valid_rows, labels


def _report_config_once(key, message, disabled_effect=None):
    if disabled_effect is not None:
        DISABLED_EFFECTS.add(disabled_effect)
    if key not in _REPORTED_CONFIG_KEYS:
        logger.warning("[CONFIG] Effect configuration: %s", message)
        _REPORTED_CONFIG_KEYS.add(key)


def rebuild_effect_plan():
    global _EFFECT_PLAN, _EFFECT_SETTINGS_BY_NAME, _LABELS_BY_EFFECT
    global _KNOB_LABELS, _KNOB_FAILED, _ASCII_ATTACHMENT
    _EFFECT_SETTINGS_BY_NAME, _LABELS_BY_EFFECT = _validate_effect_settings()
    order_rows = EFFECT_ORDER if isinstance(EFFECT_ORDER, (tuple, list)) else ()
    order = [
        effect
        for effect in order_rows
        if _valid_effect_name(effect)
        and effect in _EFFECT_SETTINGS_BY_NAME
        and effect not in DISABLED_EFFECTS
    ]
    attachments_table = KNOB_ATTACHMENTS
    if not isinstance(attachments_table, dict):
        attachments_table = {}
        _report_config_once(
            "attachments",
            "KNOB_ATTACHMENTS must be a mapping",
        )
    by_knob = {k: [] for k in range(6)}
    valid_knobs = sorted(
        knob
        for knob in attachments_table
        if isinstance(knob, int) and not isinstance(knob, bool) and 0 <= knob <= 5
    )
    for knob in attachments_table:
        if knob not in valid_knobs:
            _report_config_once(
                f"knob:{knob!r}",
                f"KNOB_ATTACHMENTS knob {knob!r} is not 0-5 and was ignored",
            )
    knob_of = {}
    for knob in valid_knobs:
        attachments = attachments_table[knob]
        if not isinstance(attachments, (tuple, list)):
            _report_config_once(
                f"attachments:{knob}",
                f"KNOB_ATTACHMENTS knob {knob} must contain a list of effects",
            )
            continue
        for effect in attachments:
            if not isinstance(effect, str):
                _report_config_once(
                    f"attachment:{knob}:{effect!r}",
                    f"KNOB_ATTACHMENTS knob {knob} contains invalid effect {effect!r}",
                )
                continue
            if effect in DISABLED_EFFECTS:
                continue
            if effect not in order:
                _report_config_once(
                    f"attachment:{knob}:{effect!r}",
                    f"KNOB_ATTACHMENTS knob {knob} refers to unknown or disabled "
                    f"effect {effect!r}",
                )
            elif effect in knob_of:
                _report_config_once(
                    f"duplicate-attachment:{effect}",
                    f"{effect!r} is attached to knobs {knob_of[effect]} and {knob}",
                    effect,
                )
            else:
                knob_of[effect] = knob
                by_knob[knob].append(effect)
    _EFFECT_PLAN = [
        (
            effect,
            sys.modules[f"core.effects.{effect}"].__dict__[f"apply_{effect}"],
            knob_of[effect],
            _EFFECT_SETTINGS_BY_NAME[effect][1],
            _EFFECT_SETTINGS_BY_NAME[effect][3],
        )
        for effect in order
        if effect in knob_of
        and effect not in DISABLED_EFFECTS
    ]
    _ASCII_ATTACHMENT = next(
        (
            (knob, window)
            for effect, _h, knob, window, _s in _EFFECT_PLAN
            if effect == "ascii_matrix"
        ),
        None,
    )
    # The label names the first effect attached to the knob, including one that the startup
    # check switched off, so the panel can show its name with a warning.
    knob_chain = {}
    for knob in range(6):
        chain = attachments_table.get(knob, []) if knob in valid_knobs else []
        if not isinstance(chain, (tuple, list)):
            chain = []
        knob_chain[knob] = [
            effect
            for effect in chain
            if isinstance(effect, str)
            and (effect in DISABLED_EFFECTS or effect in by_knob[knob])
        ]
    _KNOB_LABELS = [
        _LABELS_BY_EFFECT.get(knob_chain[k][0], knob_chain[k][0])
        if knob_chain[k]
        else KNOB_EMPTY_LABEL
        for k in range(6)
    ]
    _KNOB_FAILED = [any(e in DISABLED_EFFECTS for e in knob_chain[k]) for k in range(6)]


def _check_effect_tables():
    disabled_before = set(DISABLED_EFFECTS)
    settings, labels = _validate_effect_settings()
    if (
        disabled_before != DISABLED_EFFECTS
        or settings != _EFFECT_SETTINGS_BY_NAME
        or labels != _LABELS_BY_EFFECT
    ):
        rebuild_effect_plan()


def get_knob_labels():
    return list(_KNOB_LABELS)


def effect_plan():
    return tuple(_EFFECT_PLAN)


def _ascii_is_active(knobs):
    # True while the ASCII effect is acting: it is in the plan (not switched off at startup) and
    # the knob it is attached to, after its window, is where ASCII acts (acting()). Posterize
    # uses this to switch its outlines to glow, whichever knob ASCII is on and in any order.
    if _ASCII_ATTACHMENT is None:
        return False
    knob, window = _ASCII_ATTACHMENT
    return acting("ascii_matrix", _windowed_raw(knobs[knob], window))


def get_knob_failures():
    # One flag per knob: True when an effect attached to it was switched off at startup.
    return list(_KNOB_FAILED)


def _windowed_raw(raw_knob, window):
    lo, hi = window
    if lo <= 0 and hi >= 1:
        return raw_knob
    x = (raw_knob / 1023.0 - lo) / (hi - lo)
    return 0.0 if x <= 0.0 else 1023.0 if x >= 1.0 else x * 1023.0


def compute_effect_intensity(knobs):
    return max(
        0.0,
        min(
            1.0,
            sum(
                _EFFECT_SETTINGS_BY_NAME[effect][2]
                * n(_windowed_raw(knobs[knob], window))
                for effect, _handler, knob, window, _skip in _EFFECT_PLAN
            ),
        ),
    )


def get_active_effects(knobs):
    # Statistics names of the attached effects that really act at these knob values
    # (after their knob windows), in processing order. Hidden (secondary) effects count too.
    names = []
    for effect, _handler, knob, window, _skip in _EFFECT_PLAN:
        raw = knobs[knob] if knob < len(knobs) else 0
        windowed = _windowed_raw(raw, window)
        if windowed >= EFFECT_STATS_MIN_KNOB and acting(effect, windowed):
            names.append(_EFFECT_SETTINGS_BY_NAME[effect][5])
    return names


def get_wiring_label():
    # Compact text of the current attachments (primary first) and windows, stored with every
    # capture, e.g. 0:ascii_matrix|1:signal_drift|...|5:chroma_shift+packet_corruption|w:packet_corruption=0.35-1
    knob_of = {effect: knob for effect, _h, knob, _w, _s in _EFFECT_PLAN}
    attachments_table = KNOB_ATTACHMENTS if isinstance(KNOB_ATTACHMENTS, dict) else {}
    parts = []
    for knob in range(6):
        attachments = attachments_table.get(knob, [])
        if not isinstance(attachments, (tuple, list)):
            attachments = []
        names = [
            _EFFECT_SETTINGS_BY_NAME[effect][5]
            for effect in attachments
            if isinstance(effect, str)
            if knob_of.get(effect) == knob
        ]
        parts.append(f"{knob}:" + ("+".join(names) if names else "-"))
    windows = [
        f"{_EFFECT_SETTINGS_BY_NAME[effect][5]}={lo:g}-{hi:g}"
        for effect, _h, _k, (lo, hi), _s in _EFFECT_PLAN
        if (lo, hi) != (0.0, 1.0)
    ]
    if windows:
        parts.append("w:" + ",".join(windows))
    return "|".join(parts)


def apply_glitch_pipeline(current_time, control_packet):
    global WARMUP_COUNTER
    is_warming_up = WARMUP_COUNTER < WARMUP_FRAMES
    if is_warming_up:
        WARMUP_COUNTER += 1
    for _effect, handler, knob, window, skip in _EFFECT_PLAN:
        if not (skip and is_warming_up):
            if _effect == "posterize":
                ascii_active = _ascii_is_active(control_packet.knobs)
                handler(
                    _windowed_raw(control_packet.knobs[knob], window),
                    current_time,
                    ascii_active,
                )
            else:
                handler(
                    _windowed_raw(control_packet.knobs[knob], window),
                    current_time,
                )
    apply_moire_overlay(current_time)  # grid overlay, just before the CRT overlay
    apply_crt_overlay()
