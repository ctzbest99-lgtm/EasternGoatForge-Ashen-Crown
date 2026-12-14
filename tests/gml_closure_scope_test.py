#!/usr/bin/env python3
"""Regression test for the GML anonymous-function scope trap that broke game startup.

`obj_game_controller` Create -> scr_game_state_init -> scr_party_refresh_equipment ->
scr_item_database -> scr_item_make -> scr_item_finalize stopped with:

    Variable obj_game_controller._seen not set before reading it.

scr_item_finalize() built its effect list through an anonymous function that read the enclosing
`var _seen` / `var _effects`. A GML closure does not capture `var` locals: the free name is resolved
on `self`, which there is the calling instance. scr_item_validate() had the same defect with
`_errors`, and scr_ch4_exit_script() with `_rm` / `_spawn`.

This is the CI-safe half of the check. The executable half (the item database actually building
inside a running game) needs the GameMaker runtime and is the owner's compile/run test.

Run: python3 tests/gml_closure_scope_test.py
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from gml_scope import closure_local_reads  # noqa: E402  (needs the sys.path line above)

ITEM_FILE = ROOT / "game" / "scripts" / "scr_item_data.gml"
ITEM_MIRROR = ROOT / "gamemaker" / "scripts" / "scr_item_data" / "scr_item_data.gml"
CH4_FILE = ROOT / "game" / "scripts" / "scr_ch4_story.gml"

# The shape that crashed: a closure reading the enclosing function's `var` locals.
REGRESSION_SNIPPET = '''
function scr_item_finalize(_record) {
    var _effects = [];
    var _seen = {};
    var _add_effect = function(_effect_type, _props) {
        var _ek = scr_item_effect_key(_props);
        if (variable_struct_exists(_seen, _ek)) return;
        _seen[$ _ek] = true;
        array_push(_effects, _effect_type);
    };
    _add_effect("healing", {});
}
'''


def fail(message: str) -> None:
    raise AssertionError(message)


def test_detector_catches_the_regression() -> None:
    found = {name for _, name in closure_local_reads(REGRESSION_SNIPPET)}
    if found != {"_seen", "_effects"}:
        fail(f"detector should flag _seen and _effects, flagged {sorted(found)}")


def test_detector_ignores_safe_closures() -> None:
    safe = '''
function scr_shop_talk(_shop_id) {
    var _cb = method({ shop_id: _shop_id }, function(_idx) {
        if (_idx == 0) scr_shop_open(shop_id);
    });
    var _add = function(_db_ref, _it) { _db_ref[$ _it.item_id] = _it; };
    var _state = { seen: {}, effects: [] };
    var _add_effect = method(_state, function(_effect_type) {
        if (variable_struct_exists(self.seen, _effect_type)) return;
        array_push(self.effects, _effect_type);
    });
    return [_cb, _add, _add_effect];
}
'''
    problems = closure_local_reads(safe)
    if problems:
        fail(f"bound/parameter-only closures are safe but were flagged: {problems}")


def test_item_data_has_no_closure_local_reads() -> None:
    for path in (ITEM_FILE, ITEM_MIRROR):
        if not path.is_file():
            fail(f"missing {path.relative_to(ROOT)}")
        problems = closure_local_reads(path.read_text(encoding="utf-8"))
        if problems:
            fail(f"{path.relative_to(ROOT)}: {problems}")


def test_item_state_helpers_exist_in_source_and_mirror() -> None:
    for path in (ITEM_FILE, ITEM_MIRROR):
        text = path.read_text(encoding="utf-8")
        for helper in ("function scr_item_effect_add(", "function scr_item_error_add("):
            if helper not in text:
                fail(f"{path.relative_to(ROOT)}: {helper[:-1]} is missing")
        # The dedupe key and the append order are the contract that keeps duplicate item effects
        # out of scr_item_finalize()'s output; both must still be driven by these helpers.
        if text.count("scr_item_error_add(_report, ") < 40:
            fail(f"{path.relative_to(ROOT)}: validation no longer routes through scr_item_error_add")
        if "if (variable_struct_exists(_state.seen, _ek)) return;" not in text:
            fail(f"{path.relative_to(ROOT)}: duplicate-effect guard is missing from scr_item_effect_add")


def test_chapter4_handoff_is_bound() -> None:
    text = CH4_FILE.read_text(encoding="utf-8")
    if closure_local_reads(text):
        fail("scr_ch4_story.gml still reads outer locals from a closure")
    if "method(_handoff, function() {" not in text:
        fail("scr_ch4_exit_script no longer binds its handoff callback to a struct")


def main() -> int:
    tests = [
        test_detector_catches_the_regression,
        test_detector_ignores_safe_closures,
        test_item_data_has_no_closure_local_reads,
        test_item_state_helpers_exist_in_source_and_mirror,
        test_chapter4_handoff_is_bound,
    ]
    for test in tests:
        try:
            test()
        except AssertionError as exc:
            print(f"FAIL {test.__name__}: {exc}")
            return 1
        print(f"ok   {test.__name__}")
    print(f"\nAll {len(tests)} GML closure-scope checks passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
