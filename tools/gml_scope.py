#!/usr/bin/env python3
"""Static check for one GML scope trap: anonymous functions cannot read `var` locals.

A GML `function() { ... }` expression is a method bound to `self`. It does **not** capture the
`var` locals of the function it is written in, so a free reference to one of those names is
resolved against `self` at call time. Inside a script called from an object event that means the
caller's instance, and GameMaker stops the game with:

    Variable obj_game_controller._seen not set before reading it.

scr_item_finalize() shipped exactly that: its `_add_effect` closure read the enclosing `_seen` /
`_effects`, which killed the game during scr_game_state_init. The fix is to pass the state in (an
argument, or a struct the closure is bound to), never to read a `var` local from a closure.

Run: python3 tools/gml_scope.py        (scans game/ and gamemaker/, exit 1 on any finding)
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TREES = (ROOT / "game", ROOT / "gamemaker")

VAR_DECL = re.compile(r"\bvar\s+([A-Za-z_]\w*)")
BARE_NAME = re.compile(r"(?<![.\w])([A-Za-z_]\w*)\b")
FUNCTION_START = re.compile(r"\bfunction\b")
ANONYMOUS_START = re.compile(r"\bfunction\s*\(")


def code_only(text: str) -> str:
    """Blank out comments and double-quoted strings, preserving offsets and line structure."""
    out = list(text)
    i, n = 0, len(text)
    while i < n:
        if text.startswith("//", i):
            while i < n and text[i] != "\n":
                out[i] = " "
                i += 1
        elif text.startswith("/*", i):
            out[i] = out[i + 1] = " "
            i += 2
            while i < n and not text.startswith("*/", i):
                if text[i] != "\n":
                    out[i] = " "
                i += 1
            for j in (i, i + 1):
                if j < n:
                    out[j] = " "
            i += 2
        elif text[i] == '"':
            out[i] = " "
            i += 1
            while i < n:
                if text[i] == "\\":
                    out[i] = " "
                    if i + 1 < n:
                        out[i + 1] = " "
                    i += 2
                    continue
                if text[i] == '"':
                    out[i] = " "
                    i += 1
                    break
                if text[i] != "\n":
                    out[i] = " "
                i += 1
        else:
            i += 1
    return "".join(out)


def _closing_brace(text: str, open_at: int) -> int:
    depth = 0
    for j in range(open_at, len(text)):
        if text[j] == "{":
            depth += 1
        elif text[j] == "}":
            depth -= 1
            if depth == 0:
                return j
    return len(text) - 1


def closure_local_reads(text: str) -> list[tuple[int, str]]:
    """Return `(line, name)` for every outer `var` local an anonymous function reads."""
    code = code_only(text)
    spans = []
    for match in FUNCTION_START.finditer(code):
        open_at = code.find("{", match.start())
        if open_at < 0:
            continue
        spans.append((match.start(), open_at, _closing_brace(code, open_at)))

    findings = []
    for start, open_at, close_at in spans:
        if not ANONYMOUS_START.match(code, start):
            continue
        # The enclosing scope is the nearest function body that strictly contains this closure.
        enclosing = [s for s in spans if s[0] < start and close_at <= s[2]]
        scope_start = max(s[0] for s in enclosing) if enclosing else 0
        outer_locals = set(VAR_DECL.findall(code[scope_start:start]))
        if not outer_locals:
            continue
        params = set(re.findall(r"\b([A-Za-z_]\w*)\b", code[code.index("(", start) + 1:open_at]))
        body = code[open_at + 1:close_at]
        shadowed = params | set(VAR_DECL.findall(body))
        reads = set(BARE_NAME.findall(body))
        line = code.count("\n", 0, start) + 1
        for name in sorted((outer_locals & reads) - shadowed):
            findings.append((line, name))
    return findings


def check_file(path: Path) -> list[str]:
    rel = path.relative_to(ROOT)
    return [
        f"{rel}:{line}: anonymous function reads `{name}`, a `var` local of the enclosing "
        f"function; GML closures do not capture locals (it resolves on self and crashes)"
        for line, name in closure_local_reads(path.read_text(encoding="utf-8"))
    ]


def check_paths(paths) -> list[str]:
    problems = []
    for path in paths:
        problems += check_file(Path(path))
    return problems


def main() -> int:
    files = sorted(p for tree in TREES if tree.is_dir() for p in tree.rglob("*.gml"))
    problems = check_paths(files)
    print(f"gml scope: {len(files)} files checked, {len(problems)} closure-local read(s)")
    for problem in problems:
        print(" -", problem)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
