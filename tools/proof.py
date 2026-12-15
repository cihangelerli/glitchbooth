#!/usr/bin/env python3
"""Static proof tools for Glitch Booth (Plan Section 7).

One file, fourteen subcommands (standard library + optional pyflakes; each prints
PASS or FAIL and exits non-zero on FAIL):
  ast-identity  - verify moved definitions have identical ASTs
  undefined     - check for undefined names across project .py files
  free-names    - list global/free names referenced by top-level defs
  rebinding     - enforce Plan 3.3 shared-state & global rebinding rules
  layering      - enforce Plan 3.4 module ownership / import boundaries
  dynamic       - list globals(), getattr(), importlib, eval/exec lookups
  startup       - diffable module-level order & thread manifest (Plan 3.5.1/3.6)
  facade        - AST-derive pygame_display.py -> server manifest & verify
  diffstat      - added/removed/changed lines per file via read-only git
  imports-exist - verify imports from project modules resolve to defined names
  cycles        - find project-module import cycles and list lazy imports
  loggers       - verify literal logger names match their module paths
  side-effects  - find work performed at module import time (default: core)
  effects       - verify the E1 settings table and effect modules
"""

import argparse
import ast
import builtins
import json
import math
from pathlib import Path
import subprocess
import sys

ROOT_DIR = Path(__file__).resolve().parent.parent

SKIP_DIRS = {
    ".git",
    ".code-review-graph",
    "__pycache__",
    "venv",
    ".venv",
    "captures",
    "captures_archive",
    "captures_naked",
    "naked_archive",
    "saved",
    "logs",
    "telemetry",
}

# Plan 3.3: names rebound while the booth runs (must live in state.py and be
# accessed as state.NAME / shared_state.NAME, never imported by value).
REBOUND_SHARED_NAMES = {
    "ACTIVE_STREAM_VIEWERS",
    "CAMERA_THREAD",
    "FRAME_ID",
    "GLOBAL_BUTTON",
    "GLOBAL_KNOBS",
    "SHARED_JPEG_STREAM_BUFFER",
    "SYSTEM_TELEMETRY",
    "UI_FRAME_SEQ",
    "DISPLAY_HEARTBEAT",
    "LOOP_HEARTBEAT",
    "CAMERA_HEARTBEAT",
    "PRINT_JOB_STARTED",
    "camera_fail_count",
    "last_frame_time",
    "capture_lock_until",
    "PREVIOUS_FAULT",
    "SHUTDOWN_REASON",
    "SHUTDOWN_DETAIL",
    "EXIT_CODE",
    "FEED_ENABLED",
}

# Pre-existing logger names that intentionally do not follow the per-module
# naming rule. They are printed as known findings and do not fail `loggers`.
KNOWN_EXCEPTIONS = {
    "loggers": {
        ("ops/logging_setup.py", "glitchbooth"),
        ("pygame_display.py", "glitchbooth.display"),
    },
    "side-effects": set(),
}

PROJECT_MODULE_ROOTS = {
    "tuning",
    "state",
    "config",
    "core",
    "ops",
    "booth",
    "hardware",
    "web",
    "telemetry",
    "server",
}


def _iter_py_files(paths=None, include_tools=False):
    if paths:
        out = []
        for p in paths:
            path = Path(p)
            if not path.is_absolute():
                path = ROOT_DIR / path
            if path.is_dir():
                for child in sorted(path.rglob("*.py")):
                    if not any(part in SKIP_DIRS for part in child.parts):
                        out.append(child)
            elif path.is_file() and path.suffix == ".py":
                out.append(path)
        return out

    out = []
    for child in sorted(ROOT_DIR.rglob("*.py")):
        rel = child.relative_to(ROOT_DIR)
        if any(part in SKIP_DIRS for part in rel.parts):
            continue
        if not include_tools and rel.parts[0] == "tools":
            continue
        out.append(child)
    return out


def _rel(path):
    try:
        return str(Path(path).resolve().relative_to(ROOT_DIR))
    except ValueError:
        return str(path)


def _parse(path):
    src = Path(path).read_text(encoding="utf-8")
    return ast.parse(src, filename=str(path)), src


def _module_name(path):
    """Return the importable project module name for one Python source file."""
    rel = Path(path).resolve().relative_to(ROOT_DIR).with_suffix("")
    parts = list(rel.parts)
    if parts[-1] == "__init__":
        parts.pop()
    return ".".join(parts)


def _project_module_files():
    """Map project module names to source files, excluding the test tools."""
    files = _iter_py_files()
    return {_module_name(path): path for path in files if _module_name(path)}


def _bound_names(tree):
    """Return names visibly defined at one module's top level."""
    names = set()

    def bind(target):
        if isinstance(target, ast.Name):
            names.add(target.id)
        elif isinstance(target, (ast.Tuple, ast.List)):
            for item in target.elts:
                bind(item)

    for stmt in tree.body:
        if isinstance(stmt, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            names.add(stmt.name)
        elif isinstance(stmt, (ast.Assign, ast.AnnAssign, ast.AugAssign)):
            targets = stmt.targets if isinstance(stmt, ast.Assign) else [stmt.target]
            for target in targets:
                bind(target)
        elif isinstance(stmt, ast.Import):
            for alias in stmt.names:
                names.add(alias.asname or alias.name.split(".")[0])
        elif isinstance(stmt, ast.ImportFrom):
            for alias in stmt.names:
                if alias.name != "*":
                    names.add(alias.asname or alias.name)
    return names


def _is_project_module(module):
    return module and module.split(".")[0] in PROJECT_MODULE_ROOTS


def _module_import_targets(node, modules):
    """Return project modules reached by one import statement."""
    targets = []
    if isinstance(node, ast.Import):
        for alias in node.names:
            if alias.name in modules:
                targets.append(alias.name)
    elif isinstance(node, ast.ImportFrom) and _is_project_module(node.module):
        if node.module in modules:
            targets.append(node.module)
        for alias in node.names:
            child = f"{node.module}.{alias.name}"
            if child in modules:
                targets.append(child)
    return targets


# -------------------------------------------------------------------------
# 1. ast-identity
# -------------------------------------------------------------------------
def _top_defs(tree):
    defs = {}
    dups = []
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            if node.name in defs:
                dups.append(node.name)
            defs[node.name] = node
    return defs, dups


def cmd_ast_identity(args):
    if not args.old_file and not args.new_file:
        # Task 0 self-check: parse core/pipeline.py, state.py, tuning.py, server.py
        checked = [
            ROOT_DIR / "server.py",
            ROOT_DIR / "state.py",
            ROOT_DIR / "tuning.py",
            ROOT_DIR / "pygame_display.py",
            ROOT_DIR / "core" / "pipeline.py",
        ]
        issues = []
        for f in checked:
            tree, _ = _parse(f)
            defs, dups = _top_defs(tree)
            if dups:
                issues.append(f"{_rel(f)}: duplicate top-level defs: {dups}")
            print(f"  {_rel(f)}: {len(defs)} top-level defs parsed cleanly")
        if issues:
            for msg in issues:
                print("  ERROR:", msg)
            print("FAIL ast-identity")
            return 1
        print("PASS ast-identity")
        return 0

    if not args.new_file:
        print("FAIL ast-identity: provide both <old_file> and <new_file>")
        return 1

    old_tree, _ = _parse(args.old_file)
    new_tree, _ = _parse(args.new_file)
    old_defs, _ = _top_defs(old_tree)
    new_defs, _ = _top_defs(new_tree)

    targets = args.names or [n for n in new_defs if n in old_defs]
    if not targets:
        print("FAIL ast-identity: no overlapping or requested definitions found")
        return 1

    mismatches = []
    for name in targets:
        if name not in old_defs:
            mismatches.append(f"{name}: missing in {args.old_file}")
            continue
        if name not in new_defs:
            mismatches.append(f"{name}: missing in {args.new_file}")
            continue
        if ast.dump(old_defs[name]) != ast.dump(new_defs[name]):
            mismatches.append(f"{name}: AST differs")
        else:
            print(f"  MATCH {name}")

    if mismatches:
        for m in mismatches:
            print("  MISMATCH:", m)
        print("FAIL ast-identity")
        return 1
    print(f"PASS ast-identity ({len(targets)} definitions identical)")
    return 0


# -------------------------------------------------------------------------
# 2. undefined (pyflakes if installed, else stdlib AST scope analyzer)
# -------------------------------------------------------------------------
class _ScopeAnalyzer(ast.NodeVisitor):
    def __init__(self, tree):
        self.builtins = set(dir(builtins)) | {
            "__file__",
            "__name__",
            "__doc__",
            "__package__",
            "__spec__",
            "__loader__",
            "__cached__",
        }
        self.scopes = []  # stack of dicts: {"defined": set(), "global": set(), "nonlocal": set(), "uses": list}
        self.undefined = []
        self._push_scope()
        self._collect_defs(tree.body, self.scopes[-1]["defined"])
        for stmt in tree.body:
            self.visit(stmt)
        self._pop_scope(is_module=True)

    def _push_scope(self):
        self.scopes.append(
            {"defined": set(), "global": set(), "nonlocal": set(), "uses": []}
        )

    def _pop_scope(self, is_module=False):
        scope = self.scopes.pop()
        if is_module:
            visible = scope["defined"] | self.builtins
            for name, lineno in scope["uses"]:
                if name not in visible:
                    self.undefined.append((lineno, name))
        else:
            visible = set(self.builtins)
            for s in self.scopes:
                visible |= s["defined"]
            visible |= scope["defined"] | scope["global"] | scope["nonlocal"]
            # Check globals against module scope (scopes[0])
            mod_defs = self.scopes[0]["defined"] | self.builtins
            for name, lineno in scope["uses"]:
                if name in scope["global"]:
                    if name not in mod_defs:
                        self.undefined.append((lineno, name))
                elif name not in visible:
                    self.undefined.append((lineno, name))

    def _bind_target(self, target, defined):
        if isinstance(target, ast.Name):
            defined.add(target.id)
        elif isinstance(target, (ast.Tuple, ast.List)):
            for elt in target.elts:
                self._bind_target(elt, defined)
        elif isinstance(target, ast.Starred):
            self._bind_target(target.value, defined)

    def _collect_defs(self, stmts, defined):
        for stmt in stmts:
            if isinstance(stmt, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                defined.add(stmt.name)
            elif isinstance(stmt, ast.Import):
                for alias in stmt.names:
                    defined.add(alias.asname or alias.name.split(".")[0])
            elif isinstance(stmt, ast.ImportFrom):
                for alias in stmt.names:
                    if alias.name != "*":
                        defined.add(alias.asname or alias.name)
            elif isinstance(stmt, ast.Assign):
                for t in stmt.targets:
                    self._bind_target(t, defined)
            elif isinstance(stmt, ast.AnnAssign) and stmt.value is not None:
                self._bind_target(stmt.target, defined)
            elif isinstance(stmt, ast.AugAssign):
                self._bind_target(stmt.target, defined)
            elif isinstance(stmt, (ast.For, ast.AsyncFor)):
                self._bind_target(stmt.target, defined)
                self._collect_defs(stmt.body, defined)
                self._collect_defs(stmt.orelse, defined)
            elif isinstance(stmt, ast.While):
                self._collect_defs(stmt.body, defined)
                self._collect_defs(stmt.orelse, defined)
            elif isinstance(stmt, ast.If):
                self._collect_defs(stmt.body, defined)
                self._collect_defs(stmt.orelse, defined)
            elif isinstance(stmt, (ast.With, ast.AsyncWith)):
                for item in stmt.items:
                    if item.optional_vars is not None:
                        self._bind_target(item.optional_vars, defined)
                self._collect_defs(stmt.body, defined)
            elif isinstance(stmt, ast.Try):
                self._collect_defs(stmt.body, defined)
                for h in stmt.handlers:
                    if h.name:
                        defined.add(h.name)
                    self._collect_defs(h.body, defined)
                self._collect_defs(stmt.orelse, defined)
                self._collect_defs(stmt.finalbody, defined)
            elif isinstance(stmt, ast.Global):
                pass
            elif hasattr(ast, "TryStar") and isinstance(stmt, ast.TryStar):
                self._collect_defs(stmt.body, defined)
                for h in stmt.handlers:
                    if h.name:
                        defined.add(h.name)
                    self._collect_defs(h.body, defined)
                self._collect_defs(stmt.orelse, defined)
                self._collect_defs(stmt.finalbody, defined)

    def visit_Global(self, node):
        self.scopes[-1]["global"].update(node.names)

    def visit_Nonlocal(self, node):
        self.scopes[-1]["nonlocal"].update(node.names)

    def visit_Name(self, node):
        if isinstance(node.ctx, ast.Load):
            self.scopes[-1]["uses"].append((node.id, node.lineno))
        elif isinstance(node.ctx, (ast.Store, ast.Del)):
            self.scopes[-1]["defined"].add(node.id)

    def visit_NamedExpr(self, node):
        self.visit(node.value)
        self.scopes[-1]["defined"].add(node.target.id)

    def _visit_func(self, node):
        for d in node.decorator_list:
            self.visit(d)
        for d in node.args.defaults:
            self.visit(d)
        for d in node.args.kw_defaults:
            if d is not None:
                self.visit(d)
        if node.returns is not None:
            self.visit(node.returns)
        self.scopes[-1]["defined"].add(node.name)
        self._push_scope()
        for arg in (
            list(node.args.posonlyargs)
            + list(node.args.args)
            + list(node.args.kwonlyargs)
        ):
            self.scopes[-1]["defined"].add(arg.arg)
        if node.args.vararg:
            self.scopes[-1]["defined"].add(node.args.vararg.arg)
        if node.args.kwarg:
            self.scopes[-1]["defined"].add(node.args.kwarg.arg)
        self._collect_defs(node.body, self.scopes[-1]["defined"])
        for stmt in node.body:
            self.visit(stmt)
        self._pop_scope()

    def visit_FunctionDef(self, node):
        self._visit_func(node)

    def visit_AsyncFunctionDef(self, node):
        self._visit_func(node)

    def visit_ClassDef(self, node):
        for d in node.decorator_list:
            self.visit(d)
        for b in node.bases:
            self.visit(b)
        for kw in node.keywords:
            self.visit(kw.value)
        self.scopes[-1]["defined"].add(node.name)
        self._push_scope()
        self._collect_defs(node.body, self.scopes[-1]["defined"])
        for stmt in node.body:
            self.visit(stmt)
        self._pop_scope()

    def visit_Lambda(self, node):
        for d in node.args.defaults:
            self.visit(d)
        for d in node.args.kw_defaults:
            if d is not None:
                self.visit(d)
        self._push_scope()
        for arg in (
            list(node.args.posonlyargs)
            + list(node.args.args)
            + list(node.args.kwonlyargs)
        ):
            self.scopes[-1]["defined"].add(arg.arg)
        if node.args.vararg:
            self.scopes[-1]["defined"].add(node.args.vararg.arg)
        if node.args.kwarg:
            self.scopes[-1]["defined"].add(node.args.kwarg.arg)
        self.visit(node.body)
        self._pop_scope()

    def _visit_comp(self, node, elt_nodes):
        if node.generators:
            self.visit(node.generators[0].iter)
        self._push_scope()
        for gen in node.generators:
            self._bind_target(gen.target, self.scopes[-1]["defined"])
            if gen is not node.generators[0]:
                self.visit(gen.iter)
            for cond in gen.ifs:
                self.visit(cond)
        for e in elt_nodes:
            self.visit(e)
        self._pop_scope()

    def visit_ListComp(self, node):
        self._visit_comp(node, [node.elt])

    def visit_SetComp(self, node):
        self._visit_comp(node, [node.elt])

    def visit_GeneratorExp(self, node):
        self._visit_comp(node, [node.elt])

    def visit_DictComp(self, node):
        self._visit_comp(node, [node.key, node.value])


def cmd_undefined(args):
    files = _iter_py_files(args.paths, include_tools=True)
    use_pyflakes = False
    try:
        import pyflakes.api
        import pyflakes.messages
        import pyflakes.reporter

        use_pyflakes = True
    except ImportError:
        pass

    errors = []
    for path in files:
        if use_pyflakes:
            msgs = []

            class _Rep:
                def unexpectedError(self, filename, msg):
                    msgs.append((0, str(msg)))

                def syntaxError(self, filename, msg, lineno, offset, text):
                    msgs.append((lineno, f"SyntaxError: {msg}"))

                def flake(self, message):
                    if isinstance(message, pyflakes.messages.UndefinedName):
                        msgs.append((message.lineno, str(message)))

            pyflakes.api.check(path.read_text(encoding="utf-8"), _rel(path), _Rep())
            for lineno, msg in msgs:
                errors.append(f"{_rel(path)}:{lineno}: {msg}")
        else:
            tree, _ = _parse(path)
            analyzer = _ScopeAnalyzer(tree)
            for lineno, name in sorted(set(analyzer.undefined)):
                errors.append(f"{_rel(path)}:{lineno}: undefined name {name!r}")

    backend = "pyflakes" if use_pyflakes else "ast-scope (pyflakes not installed)"
    print(f"  checked {len(files)} file(s) using {backend}")
    if errors:
        for e in errors:
            print(" ", e)
        print(f"FAIL undefined ({len(errors)} issue(s))")
        return 1
    print("PASS undefined")
    return 0


# -------------------------------------------------------------------------
# 3. free-names
# -------------------------------------------------------------------------
def cmd_free_names(args):
    target = Path(args.file) if args.file else (ROOT_DIR / "core" / "pipeline.py")
    if not target.is_absolute():
        target = ROOT_DIR / target
    tree, _ = _parse(target)

    mod_bindings = {}
    for stmt in tree.body:
        if isinstance(stmt, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            mod_bindings[stmt.name] = f"def:{stmt.lineno}"
        elif isinstance(stmt, ast.Import):
            for a in stmt.names:
                name = a.asname or a.name.split(".")[0]
                mod_bindings[name] = f"import {a.name}"
        elif isinstance(stmt, ast.ImportFrom):
            mod = stmt.module or ""
            for a in stmt.names:
                if a.name != "*":
                    name = a.asname or a.name
                    mod_bindings[name] = f"from {mod} import {a.name}"
        elif isinstance(stmt, ast.Assign):
            for t in stmt.targets:
                if isinstance(t, ast.Name):
                    mod_bindings[t.id] = f"assign:{stmt.lineno}"

    builtin_names = set(dir(builtins))
    top_defs, _ = _top_defs(tree)
    names = args.names or sorted(top_defs)
    unresolved = []

    for name in names:
        node = top_defs.get(name)
        if node is None:
            unresolved.append(f"{name}: not found in {_rel(target)}")
            continue
        # Wrap single node in a module and run _ScopeAnalyzer against module bindings
        wrapper = ast.Module(body=[node], type_ignores=[])
        analyzer = _ScopeAnalyzer(wrapper)
        # Names used inside `node` that are not local to `node` show up in analyzer.undefined
        # when checked alone, so we check every Load name in `node` against locals vs module
        free = sorted({uname for _ln, uname in analyzer.undefined})
        resolved_str = []
        for fn in free:
            if fn in mod_bindings:
                resolved_str.append(f"{fn} ({mod_bindings[fn]})")
            elif fn in builtin_names:
                continue
            else:
                unresolved.append(f"{name}: unresolved free name {fn!r}")
                resolved_str.append(f"{fn} (UNRESOLVED)")
        print(f"  {name}: {', '.join(resolved_str) if resolved_str else '(none)'}")

    if unresolved:
        for u in unresolved:
            print("  ERROR:", u)
        print("FAIL free-names")
        return 1
    print(f"PASS free-names ({_rel(target)}, {len(names)} definitions)")
    return 0


# -------------------------------------------------------------------------
# 4. rebinding (Plan 3.3)
# -------------------------------------------------------------------------
def cmd_rebinding(args):
    files = _iter_py_files(args.paths)
    violations = []
    global_decls = []

    for path in files:
        rel = _rel(path)
        tree, _ = _parse(path)
        for node in ast.walk(tree):
            if isinstance(node, ast.ImportFrom) and node.module == "state":
                for alias in node.names:
                    if alias.name in REBOUND_SHARED_NAMES and rel != "state.py":
                        violations.append(
                            f"{rel}:{node.lineno}: imports rebound name {alias.name!r} by value from state"
                        )
            elif isinstance(node, ast.Global):
                for g in node.names:
                    global_decls.append((rel, node.lineno, g))

    print(f"  checked {len(files)} file(s); {len(global_decls)} global declaration(s) found")
    by_name = {}
    for rel, ln, g in global_decls:
        by_name.setdefault(g, set()).add(rel)
    for g, locs in sorted(by_name.items()):
        if len(locs) > 1:
            violations.append(
                f"global {g!r} rebound in multiple files: {sorted(locs)}"
            )
    if violations:
        for v in violations:
            print("  VIOLATION:", v)
        print("FAIL rebinding")
        return 1
    print("PASS rebinding")
    return 0


# -------------------------------------------------------------------------
# 5. layering (Plan 3.4)
# -------------------------------------------------------------------------
def _imported_roots(tree):
    mods = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for a in node.names:
                mods.append((node.lineno, a.name))
        elif isinstance(node, ast.ImportFrom) and node.module:
            mods.append((node.lineno, node.module))
    return mods


def cmd_layering(args):
    files = _iter_py_files(args.paths)
    violations = []

    rules = [
        ("config/", {"state", "core", "booth", "web", "hardware", "ops", "server"}),
        ("tuning.py", {"state", "core", "booth", "web", "hardware", "ops", "server"}),
        ("state.py", {"core", "booth", "web", "hardware", "ops", "server"}),
        (
            "core/",
            {
                "server",
                "booth",
                "web",
                "hardware",
                "ops",
                "config",
                "telemetry",
                "pygame",
                "flask",
                "serial",
                "escpos",
                "qrcode",
                "requests",
            },
        ),
        ("hardware/", {"booth", "web", "core", "server"}),
        ("ops/", {"core", "web", "server"}),
        ("booth/", {"web", "server"}),
        ("web/", {"server"}),
    ]

    for path in files:
        rel = _rel(path)
        tree, _ = _parse(path)
        imports = _imported_roots(tree)
        for ln, mod in imports:
            top = mod.split(".")[0]
            if top == "server" and rel != "pygame_display.py":
                violations.append(f"{rel}:{ln}: forbidden import of {mod!r}")
            for prefix, forbidden in rules:
                if rel == prefix or (prefix.endswith("/") and rel.startswith(prefix)):
                    if top in forbidden:
                        violations.append(
                            f"{rel}:{ln}: {prefix} must not import {mod!r}"
                        )
            if rel in ("ops/logging_setup.py", "ops/fsutil.py") and top in (
                "hardware",
                "booth",
            ):
                violations.append(
                    f"{rel}:{ln}: {rel} must not import {mod!r}"
                )

    print(f"  checked {len(files)} file(s) against Plan 3.4 ownership rules")
    if violations:
        for v in violations:
            print("  VIOLATION:", v)
        print("FAIL layering")
        return 1
    print("PASS layering")
    return 0


# -------------------------------------------------------------------------
# 6. dynamic
# -------------------------------------------------------------------------
def cmd_dynamic(args):
    files = _iter_py_files(args.paths)
    dyn_funcs = {"globals", "locals", "getattr", "setattr", "delattr", "eval", "exec"}
    hits = []
    fatal = []

    for path in files:
        rel = _rel(path)
        tree, _ = _parse(path)
        for node in ast.walk(tree):
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
                if node.func.id in dyn_funcs:
                    hits.append(f"{rel}:{node.lineno}: {node.func.id}()")
                    if node.func.id in ("eval", "exec"):
                        fatal.append(f"{rel}:{node.lineno}: {node.func.id}()")
            elif isinstance(node, ast.Import):
                for a in node.names:
                    if a.name == "importlib":
                        hits.append(f"{rel}:{node.lineno}: import importlib")
            elif isinstance(node, ast.ImportFrom) and node.module == "importlib":
                hits.append(f"{rel}:{node.lineno}: from importlib import ...")

    for h in hits:
        print(" ", h)
    print(f"  total dynamic lookups: {len(hits)} across {len(files)} file(s)")
    if fatal:
        print("FAIL dynamic (eval/exec found)")
        return 1
    print("PASS dynamic")
    return 0


# -------------------------------------------------------------------------
# 7. startup (Plan 3.5.1 and 3.6)
# -------------------------------------------------------------------------
def cmd_startup(args):
    target = Path(args.file) if args.file else (ROOT_DIR / "server.py")
    if not target.is_absolute():
        target = ROOT_DIR / target
    tree, _ = _parse(target)

    print("MODULE-LEVEL SEQUENCE:", _rel(target))
    for stmt in tree.body:
        if isinstance(stmt, ast.Import):
            names = ", ".join(a.name for a in stmt.names)
            print(f"  L{stmt.lineno:4d}: import {names}")
        elif isinstance(stmt, ast.ImportFrom):
            names = ", ".join(a.name for a in stmt.names)
            print(f"  L{stmt.lineno:4d}: from {stmt.module} import {names}")
        elif isinstance(stmt, ast.Try):
            for guarded in stmt.body:
                if isinstance(guarded, ast.Import):
                    names = ", ".join(a.name for a in guarded.names)
                    print(f"  L{guarded.lineno:4d}: import {names}")
                elif isinstance(guarded, ast.ImportFrom):
                    names = ", ".join(a.name for a in guarded.names)
                    print(
                        f"  L{guarded.lineno:4d}: "
                        f"from {guarded.module} import {names}"
                    )
        elif isinstance(stmt, ast.Expr) and isinstance(stmt.value, ast.Call):
            print(f"  L{stmt.lineno:4d}: call {ast.unparse(stmt.value)}")
        elif isinstance(stmt, ast.Assign):
            targets = ", ".join(ast.unparse(t) for t in stmt.targets)
            if isinstance(stmt.value, ast.Call) and isinstance(
                stmt.value.func, ast.Name
            ):
                if stmt.value.func.id in ("Flask", "getLogger"):
                    print(f"  L{stmt.lineno:4d}: {targets} = {ast.unparse(stmt.value)}")

    print("THREAD STARTS / WORKER CONFIGS:")
    for node in ast.walk(tree):
        if isinstance(node, ast.Assign):
            for t in node.targets:
                if isinstance(t, ast.Name) and t.id == "worker_configs":
                    print(f"  L{node.lineno:4d}: worker_configs = {ast.unparse(node.value)}")
        elif isinstance(node, ast.Call):
            fn = ast.unparse(node.func)
            if fn.endswith("Thread"):
                print(f"  L{node.lineno:4d}: {ast.unparse(node)}")
    print("PASS startup")
    return 0


# -------------------------------------------------------------------------
# 8. facade (Plan Section 4)
# -------------------------------------------------------------------------
def cmd_facade(_args):
    disp_tree, _ = _parse(ROOT_DIR / "pygame_display.py")
    direct, getattrs = set(), set()
    for node in ast.walk(disp_tree):
        if (
            isinstance(node, ast.Attribute)
            and isinstance(node.value, ast.Name)
            and node.value.id == "server"
        ):
            direct.add(node.attr)
        elif (
            isinstance(node, ast.Call)
            and isinstance(node.func, ast.Name)
            and node.func.id == "getattr"
            and len(node.args) >= 2
            and isinstance(node.args[0], ast.Name)
            and node.args[0].id == "server"
            and isinstance(node.args[1], ast.Constant)
            and isinstance(node.args[1].value, str)
        ):
            getattrs.add(node.args[1].value)

    srv_tree, _ = _parse(ROOT_DIR / "server.py")
    srv_names = set()
    for stmt in srv_tree.body:
        if isinstance(stmt, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            srv_names.add(stmt.name)
        elif isinstance(stmt, ast.Import):
            for a in stmt.names:
                srv_names.add(a.asname or a.name.split(".")[0])
        elif isinstance(stmt, ast.ImportFrom):
            for a in stmt.names:
                if a.name != "*":
                    srv_names.add(a.asname or a.name)
        elif isinstance(stmt, ast.Assign):
            for t in stmt.targets:
                if isinstance(t, ast.Name):
                    srv_names.add(t.id)

    # Also check shared_state forwarding if server.py defines a module facade
    state_tree, _ = _parse(ROOT_DIR / "state.py")
    state_names = set()
    for stmt in state_tree.body:
        if isinstance(stmt, ast.Assign):
            for t in stmt.targets:
                if isinstance(t, ast.Name):
                    state_names.add(t.id)

    all_names = sorted(direct | getattrs)
    missing = [
        n for n in all_names if n not in srv_names and n not in state_names
    ]
    print(f"  direct ({len(direct)}): {sorted(direct)}")
    print(f"  getattr ({len(getattrs)}): {sorted(getattrs)}")
    print(f"  total manifest names: {len(all_names)}")
    if missing:
        print("  MISSING on server:", missing)
        print("FAIL facade")
        return 1
    print(f"PASS facade ({len(all_names)}/{len(all_names)} resolved)")
    return 0


# -------------------------------------------------------------------------
# 9. diffstat (read-only git)
# -------------------------------------------------------------------------
def cmd_diffstat(_args):
    res = subprocess.run(
        ["git", "diff", "--numstat"],
        cwd=ROOT_DIR,
        capture_output=True,
        text=True,
        check=False,
    )
    if res.returncode != 0:
        print("FAIL diffstat:", res.stderr.strip())
        return 1
    total_add, total_del = 0, 0
    lines = [ln for ln in res.stdout.splitlines() if ln.strip()]
    for ln in lines:
        add_s, del_s, path = ln.split("\t", 2)
        a = int(add_s) if add_s.isdigit() else 0
        d = int(del_s) if del_s.isdigit() else 0
        total_add += a
        total_del += d
        print(f"  +{a:4d}  -{d:4d}  {path}")
    print(f"  files: {len(lines)}, total +{total_add} -{total_del}")
    print("PASS diffstat")
    return 0


# -------------------------------------------------------------------------
# 10. imports-exist
# -------------------------------------------------------------------------
def cmd_imports_exist(args):
    files = _iter_py_files(args.paths)
    modules = _project_module_files()
    definitions = {}
    for module, path in modules.items():
        tree, _ = _parse(path)
        definitions[module] = _bound_names(tree)

    missing = []
    for path in files:
        tree, _ = _parse(path)
        for node in ast.walk(tree):
            if not isinstance(node, ast.ImportFrom) or not _is_project_module(node.module):
                continue
            if node.module not in modules:
                missing.append(
                    f"{_rel(path)}:{node.lineno}: project module {node.module!r} does not exist"
                )
                continue
            for alias in node.names:
                if alias.name == "*":
                    continue
                submodule = f"{node.module}.{alias.name}"
                if alias.name not in definitions[node.module] and submodule not in modules:
                    missing.append(
                        f"{_rel(path)}:{node.lineno}: from {node.module} import {alias.name}: "
                        "name does not exist"
                    )

    gone = []
    server = ROOT_DIR / "server.py"
    if server.exists():
        tree, _ = _parse(server)
        tuning_names = definitions.get("tuning", set())
        for node in ast.walk(tree):
            if isinstance(node, ast.ImportFrom) and node.module == "tuning":
                for alias in node.names:
                    if alias.name != "*" and alias.name not in tuning_names:
                        gone.append(
                            f"server.py:{node.lineno}: server imports missing tuning name "
                            f"{alias.name!r}"
                        )

    print(f"  checked {len(files)} file(s) against {len(modules)} project module(s)")
    if gone:
        print("  names server.py imports from tuning that no longer exist:")
        for item in gone:
            print("   ", item)
    else:
        print("  names server.py imports from tuning that no longer exist: none")

    problems = missing + gone
    if problems:
        for item in missing:
            print("  MISSING:", item)
        print(f"FAIL imports-exist ({len(problems)} issue(s))")
        return 1
    print("PASS imports-exist")
    return 0


# -------------------------------------------------------------------------
# 11. cycles
# -------------------------------------------------------------------------
def _find_cycles(graph):
    states = {}
    stack = []
    cycles = []
    seen = set()

    def visit(module):
        states[module] = 1
        stack.append(module)
        for target in sorted(graph.get(module, ())):
            if states.get(target) == 1:
                start = stack.index(target)
                cycle = stack[start:] + [target]
                key = tuple(cycle)
                if key not in seen:
                    seen.add(key)
                    cycles.append(cycle)
            elif states.get(target) is None:
                visit(target)
        stack.pop()
        states[module] = 2

    for module in sorted(graph):
        if states.get(module) is None:
            visit(module)
    return cycles


def cmd_cycles(_args):
    modules = _project_module_files()
    graph = {module: set() for module in modules}
    lazy = []
    for module, path in modules.items():
        tree, _ = _parse(path)
        for stmt in tree.body:
            if isinstance(stmt, (ast.Import, ast.ImportFrom)):
                graph[module].update(_module_import_targets(stmt, modules))
        for node in ast.walk(tree):
            if isinstance(node, (ast.Import, ast.ImportFrom)) and node not in tree.body:
                targets = _module_import_targets(node, modules)
                if targets:
                    lazy.append(
                        f"{_rel(path)}:{node.lineno}: {ast.unparse(node)}"
                    )

    cycles = _find_cycles(graph)
    print(f"  checked {len(modules)} project module(s)")
    if lazy:
        print("  lazy imports (not edges in the module-level graph):")
        for item in sorted(lazy):
            print("   ", item)
    else:
        print("  lazy imports: none")
    if cycles:
        for cycle in cycles:
            print("  CYCLE:", " -> ".join(cycle))
        print(f"FAIL cycles ({len(cycles)} cycle(s))")
        return 1
    print("PASS cycles")
    return 0


# -------------------------------------------------------------------------
# 12. loggers
# -------------------------------------------------------------------------
def _literal_logger_name(node):
    if not isinstance(node, ast.Call) or not node.args:
        return None
    if not (
        isinstance(node.func, ast.Attribute)
        and node.func.attr == "getLogger"
        and isinstance(node.func.value, ast.Name)
        and node.func.value.id == "logging"
    ):
        return None
    first = node.args[0]
    return first.value if isinstance(first, ast.Constant) and isinstance(first.value, str) else None


def cmd_loggers(_args):
    findings = []
    known = []
    files = _iter_py_files()
    for path in files:
        rel = _rel(path)
        expected = f"glitchbooth.{_module_name(path)}"
        tree, _ = _parse(path)
        for node in ast.walk(tree):
            actual = _literal_logger_name(node)
            if actual is None or actual == expected:
                continue
            item = f"{rel}:{node.lineno}: logger {actual!r}, expected {expected!r}"
            if (rel, actual) in KNOWN_EXCEPTIONS["loggers"]:
                known.append(item)
            else:
                findings.append(item)

    for item in known:
        print("  KNOWN:", item)
    if findings:
        for item in findings:
            print("  MISMATCH:", item)
        print(f"FAIL loggers ({len(findings)} mismatch(es))")
        return 1
    print(f"PASS loggers ({len(known)} known exception(s))")
    return 0


# -------------------------------------------------------------------------
# 13. side-effects
# -------------------------------------------------------------------------
def _call_name(node):
    if isinstance(node, ast.Name):
        return node.id
    if isinstance(node, ast.Attribute):
        parent = _call_name(node.value)
        return f"{parent}.{node.attr}" if parent else node.attr
    return ""


def _calls_in(node):
    return [part for part in ast.walk(node) if isinstance(part, ast.Call)]


def _module_side_effect(stmt):
    """Describe unsafe module-level work, or return None for allowed setup."""
    if isinstance(stmt, ast.Expr) and not isinstance(stmt.value, ast.Constant):
        return ast.unparse(stmt.value)
    if not isinstance(stmt, (ast.Assign, ast.AnnAssign, ast.AugAssign)):
        return None
    risky = {
        "open",
        "makedirs",
        "mkdir",
        "write",
        "writelines",
        "write_text",
        "write_bytes",
        "touch",
        "unlink",
        "remove",
        "replace",
        "rename",
        "rmtree",
        "Thread",
        "Queue",
    }
    for call in _calls_in(stmt):
        name = _call_name(call.func)
        leaf = name.rsplit(".", 1)[-1]
        if leaf in risky or leaf.endswith("Thread") or leaf.endswith("Queue"):
            return ast.unparse(stmt)
    return None


def cmd_side_effects(args):
    target = Path(args.package_dir) if args.package_dir else ROOT_DIR / "core"
    if not target.is_absolute():
        target = ROOT_DIR / target
    files = _iter_py_files([target])
    findings = []
    known = []
    for path in files:
        rel = _rel(path)
        tree, _ = _parse(path)
        for stmt in tree.body:
            description = _module_side_effect(stmt)
            if description is None:
                continue
            item = f"{rel}:{stmt.lineno}: module-level side effect: {description}"
            if (rel, stmt.lineno) in KNOWN_EXCEPTIONS["side-effects"]:
                known.append(item)
            else:
                findings.append(item)

    for item in known:
        print("  KNOWN:", item)
    if findings:
        for item in findings:
            print("  SIDE EFFECT:", item)
        print(f"FAIL side-effects ({len(findings)} finding(s))")
        return 1
    print(
        f"PASS side-effects ({_rel(target)}, {len(files)} file(s), "
        f"{len(known)} known exception(s))"
    )
    return 0


def cmd_effects(_args):
    if str(ROOT_DIR) not in sys.path:
        sys.path.insert(0, str(ROOT_DIR))

    import importlib

    import numpy as np

    import state
    import tuning
    import core.pipeline as pipeline

    findings = []
    effects_dir = ROOT_DIR / "core" / "effects"
    order = tuning.EFFECT_ORDER
    settings = tuning.EFFECT_SETTINGS
    overlays = {"crt", "moire_overlay"}
    order_set = set(order)
    rows = {}
    stat_names = set()

    def finite_number(value):
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            return False
        try:
            return math.isfinite(value)
        except OverflowError:
            return False

    if len(order) != len(set(order)):
        findings.append("EFFECT_ORDER contains duplicate names")
    if not isinstance(settings, (tuple, list)):
        findings.append("EFFECT_SETTINGS must be a tuple or list")
        settings = ()
    for index, row in enumerate(settings):
        if not isinstance(row, (tuple, list)) or len(row) != 6:
            findings.append(f"EFFECT_SETTINGS row {index} must have six values")
            continue
        name, window, cost, skip, label, stats_name = row
        if not isinstance(name, str) or not name.isidentifier():
            findings.append(f"EFFECT_SETTINGS row {index} has invalid name {name!r}")
            continue
        if name in rows:
            findings.append(f"EFFECT_SETTINGS has duplicate row {name!r}")
        rows[name] = row
        if name not in order_set:
            findings.append(f"{name!r} is missing from EFFECT_ORDER")
        if (
            not isinstance(window, (tuple, list))
            or len(window) != 2
            or not all(finite_number(value) for value in window)
            or not 0 <= window[0] < window[1] <= 1
        ):
            findings.append(f"{name!r} has invalid window {window!r}")
        if (
            not finite_number(cost)
            or cost < 0
        ):
            findings.append(f"{name!r} has invalid cost {cost!r}")
        if not isinstance(skip, bool):
            findings.append(f"{name!r} has invalid skip-warm-up flag {skip!r}")
        if not isinstance(label, str) or not label.strip():
            findings.append(f"{name!r} has an empty or invalid label")
        if not isinstance(stats_name, str) or not stats_name.strip():
            findings.append(f"{name!r} has an empty or invalid statistics name")
        elif stats_name in stat_names:
            findings.append(f"statistics name {stats_name!r} is duplicated")
        else:
            stat_names.add(stats_name)
    if list(rows) != list(order):
        findings.append("EFFECT_SETTINGS rows are not in EFFECT_ORDER order")
    missing_rows = order_set - set(rows)
    if missing_rows:
        findings.append(f"missing EFFECT_SETTINGS rows: {sorted(missing_rows)}")

    module_files = {
        path.stem
        for path in effects_dir.glob("*.py")
        if not path.name.startswith("_") and path.stem not in overlays
    }
    if module_files != set(rows):
        findings.append(
            "effect source files and EFFECT_SETTINGS differ: "
            f"files-only={sorted(module_files - set(rows))}, "
            f"settings-only={sorted(set(rows) - module_files)}"
        )
    template = effects_dir / "_template.py"
    if not template.is_file() or "_template" in module_files or "_template" in rows:
        findings.append("_template.py must exist and be ignored as an effect")

    allowed_core = {
        "core.scale",
        "core.noise",
        "core.palettes",
    }
    allowed_state = {"MUTABLE_PROCESSING_BUFFER", "STATIC_MELT_GRAY_BUFFER"}
    standard_roots = getattr(sys, "stdlib_module_names", set())
    for effect in sorted(module_files):
        source = effects_dir / f"{effect}.py"
        tree, _ = _parse(source)
        definitions = {
            node.name
            for node in tree.body
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
        }
        for required in (f"_acts_{effect}", f"apply_{effect}"):
            if required not in definitions:
                findings.append(f"{source.name} is missing {required}()")
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                modules = [alias.name for alias in node.names]
            elif isinstance(node, ast.ImportFrom):
                if node.level:
                    findings.append(
                        f"{source.name}:{node.lineno} uses a relative import"
                    )
                    continue
                modules = [node.module or ""]
            else:
                continue
            for module in modules:
                root = module.split(".", 1)[0]
                core_noise_import = (
                    isinstance(node, ast.ImportFrom)
                    and module == "core"
                    and {alias.name for alias in node.names} <= {"noise"}
                )
                allowed = (
                    root in standard_roots
                    or root in {"numpy", "cv2", "PIL"}
                    or module in allowed_core
                    or module == "tuning"
                    or module == "state"
                    or core_noise_import
                )
                if not allowed or (
                    root == "core" and module not in allowed_core and module != "core"
                ):
                    findings.append(
                        f"{source.name}:{node.lineno} imports forbidden "
                        f"module {module!r}"
                    )
                if isinstance(node, ast.ImportFrom) and module == "state":
                    names = {alias.name for alias in node.names}
                    if not names or not names <= allowed_state:
                        findings.append(
                            f"{source.name}:{node.lineno} imports disallowed "
                            "state names "
                            f"{sorted(names - allowed_state)}"
                        )
                if isinstance(node, ast.ImportFrom) and module == "core":
                    names = {alias.name for alias in node.names}
                    if not names or not names <= {"noise"}:
                        findings.append(
                            f"{source.name}:{node.lineno} imports disallowed "
                            "core names "
                            f"{sorted(names - {'noise'})}"
                        )

    valid_names = {
        name
        for name in order_set | set(rows) | overlays
        if pipeline._valid_effect_name(name)
    }
    expected_imports = tuple(sorted(valid_names))
    if pipeline._EFFECT_MODULE_NAMES != expected_imports:
        findings.append(
            "pipeline effect import requests are not alphabetical or complete"
        )
    if pipeline.DISABLED_EFFECTS is not tuning.DISABLED_EFFECTS:
        findings.append("pipeline rebound DISABLED_EFFECTS instead of sharing the set")
    legacy_names = (
        "EFFECT_KNOB_WINDOW",
        "EFFECT_COST_WEIGHT",
        "EFFECT_SKIP_DURING_WARMUP",
        "EFFECT_LABELS",
        "EFFECT_STATS_NAME",
    )
    if any(hasattr(tuning, name) for name in legacy_names):
        findings.append("one or more replaced effect-setting tables still exist")

    allowed_guard_effects = order_set | overlays
    for table_name in ("_CRASH_LIMITS", "_CRASH_LIMITS_MAX"):
        table = getattr(tuning, table_name)
        for name, row in table.items():
            effect = row[1] if isinstance(row, (tuple, list)) and len(row) > 1 else None
            if name not in vars(tuning):
                findings.append(f"{table_name}[{name!r}] has no tuning value")
            if effect not in allowed_guard_effects:
                findings.append(
                    f"{table_name}[{name!r}] refers to unknown effect {effect!r}"
                )
    for name, row in tuning._FEATURE_LIMITS.items():
        if name not in vars(tuning):
            findings.append(f"_FEATURE_LIMITS[{name!r}] has no tuning value")
        if not isinstance(row, (tuple, list)) or len(row) != 4:
            findings.append(f"_FEATURE_LIMITS[{name!r}] must have four values")

    def json_safe(value):
        if isinstance(value, dict):
            return {str(key): json_safe(item) for key, item in value.items()}
        if isinstance(value, (tuple, list)):
            return [json_safe(item) for item in value]
        if isinstance(value, set):
            return sorted(json_safe(item) for item in value)
        return value

    snapshot_path = ROOT_DIR / "docs" / "baseline" / "ledger_tables_before.json"
    try:
        before = json.loads(snapshot_path.read_text(encoding="utf-8"))
        if not isinstance(before, dict) or not before:
            findings.append(
                "E1 comparison snapshot must be a non-empty JSON object"
            )
            before = {}
        elif (
            not isinstance(before.get("EFFECT_KNOB_WINDOW", {}), dict)
            or not isinstance(
                before.get("EFFECT_SKIP_DURING_WARMUP", []), (list, tuple, set)
            )
        ):
            findings.append("E1 comparison snapshot has invalid table shapes")
            before = {}
    except FileNotFoundError:
        print(
            "  NOTE: pre-E1 comparison snapshot is absent after Task 0f; "
            "skipping snapshot comparisons"
        )
        before = None
    except (OSError, json.JSONDecodeError) as exc:
        findings.append(f"cannot read E1 comparison snapshot: {exc}")
        before = {}
    if before:
        actual = {
            "EFFECT_ORDER": tuning.EFFECT_ORDER,
            "KNOB_ATTACHMENTS": tuning.KNOB_ATTACHMENTS,
            "_CRASH_LIMITS": tuning._CRASH_LIMITS,
            "_CRASH_LIMITS_MAX": tuning._CRASH_LIMITS_MAX,
            "_FEATURE_LIMITS": tuning._FEATURE_LIMITS,
        }
        for name, value in actual.items():
            if before.get(name) != json_safe(value):
                findings.append(f"{name} differs from its pre-E1 snapshot")
        old_windows = before.get("EFFECT_KNOB_WINDOW", {})
        current_windows = {
            name: row[1] for name, row in rows.items() if len(row) == 6
        }
        if any(
            old_windows.get(name, [0.0, 1.0]) != list(window)
            for name, window in current_windows.items()
        ) or set(old_windows) - set(current_windows):
            findings.append("effect windows differ from their pre-E1 snapshot")
        table_pairs = (
            ("EFFECT_COST_WEIGHT", {name: row[2] for name, row in rows.items()}),
            ("EFFECT_LABELS", {name: row[4] for name, row in rows.items()}),
            ("EFFECT_STATS_NAME", {name: row[5] for name, row in rows.items()}),
        )
        for name, value in table_pairs:
            if before.get(name) != value:
                findings.append(f"{name} differs from its pre-E1 snapshot")
        old_skip = set(before.get("EFFECT_SKIP_DURING_WARMUP", []))
        new_skip = {name for name, row in rows.items() if row[3] is True}
        if old_skip != new_skip:
            findings.append("warm-up settings differ from their pre-E1 snapshot")

    frame = state.MUTABLE_PROCESSING_BUFFER
    row_pattern = np.arange(frame.shape[1], dtype=np.uint8)[None, :, None]
    for effect in order:
        module = importlib.import_module(f"core.effects.{effect}")
        activity = getattr(module, f"_acts_{effect}", None)
        handler = getattr(module, f"apply_{effect}", None)
        if not callable(activity) or not callable(handler):
            continue
        if bool(activity(0)):
            findings.append(f"{effect} reports active at knob 0")
        for raw_knob in (0, 512, 1023):
            frame[:] = row_pattern
            np.random.seed(11)
            handler(raw_knob, 1000.0)
            if (
                frame.dtype != np.uint8
                or not frame.flags.c_contiguous
                or frame.shape != (480, 640, 3)
            ):
                findings.append(f"{effect} changed the shared frame buffer layout")
                break

    if findings:
        for finding in findings:
            print("  FAIL:", finding)
        print(f"FAIL effects ({len(findings)} issue(s))")
        return 1
    snapshot_note = "snapshot values" if before else "snapshot comparisons skipped"
    print(
        f"PASS effects ({len(rows)} settings, alphabetical imports, "
        f"guards, {snapshot_note}, and smoke calls)"
    )
    return 0


def main():
    parser = argparse.ArgumentParser(description="Glitch Booth static proof tools")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_ast = sub.add_parser("ast-identity", help="Compare ASTs of moved definitions")
    p_ast.add_argument("old_file", nargs="?")
    p_ast.add_argument("new_file", nargs="?")
    p_ast.add_argument("names", nargs="*")

    p_undef = sub.add_parser("undefined", help="Check for undefined names")
    p_undef.add_argument("paths", nargs="*")

    p_free = sub.add_parser("free-names", help="List free/global names of defs")
    p_free.add_argument("file", nargs="?")
    p_free.add_argument("names", nargs="*")

    p_reb = sub.add_parser("rebinding", help="Check Plan 3.3 rebinding rules")
    p_reb.add_argument("paths", nargs="*")

    p_lay = sub.add_parser("layering", help="Check Plan 3.4 ownership boundaries")
    p_lay.add_argument("paths", nargs="*")

    p_dyn = sub.add_parser("dynamic", help="Find globals/getattr/importlib lookups")
    p_dyn.add_argument("paths", nargs="*")

    p_start = sub.add_parser("startup", help="Print module-level & thread order")
    p_start.add_argument("file", nargs="?")

    sub.add_parser("facade", help="Verify pygame_display.py -> server manifest")
    sub.add_parser("diffstat", help="Read-only git diff --numstat summary")

    p_imports = sub.add_parser(
        "imports-exist", help="Check project-module imports resolve to defined names"
    )
    p_imports.add_argument("paths", nargs="*")

    sub.add_parser("cycles", help="Find project-module import cycles")
    sub.add_parser("loggers", help="Check literal logger names match module paths")

    p_side_effects = sub.add_parser(
        "side-effects", help="Find module-level work at import time (default: core)"
    )
    p_side_effects.add_argument("package_dir", nargs="?", default="core")
    sub.add_parser("effects", help="Verify E1 effect settings and module rules")

    args = parser.parse_args()
    handlers = {
        "ast-identity": cmd_ast_identity,
        "undefined": cmd_undefined,
        "free-names": cmd_free_names,
        "rebinding": cmd_rebinding,
        "layering": cmd_layering,
        "dynamic": cmd_dynamic,
        "startup": cmd_startup,
        "facade": cmd_facade,
        "diffstat": cmd_diffstat,
        "imports-exist": cmd_imports_exist,
        "cycles": cmd_cycles,
        "loggers": cmd_loggers,
        "side-effects": cmd_side_effects,
        "effects": cmd_effects,
    }
    sys.exit(handlers[args.cmd](args))


if __name__ == "__main__":
    main()
