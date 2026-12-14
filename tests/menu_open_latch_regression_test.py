#!/usr/bin/env python3
"""Regression check for menu-open input suppression.

Menu Create events initialize a one-Step latch. Their first Step clears the latch and exits,
so the key/button that opened the menu cannot also activate a menu row. This intentionally
does not depend on global.game.frame, which can be reset during new-game initialization or
affected by controller lifecycle.

Run: python3 tests/menu_open_latch_regression_test.py
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

PAIRS = (
    (
        "game/objects/obj_inventory_menu/Create.gml",
        "gamemaker/objects/obj_inventory_menu/Create_0.gml",
    ),
    (
        "game/objects/obj_inventory_menu/Step.gml",
        "gamemaker/objects/obj_inventory_menu/Step_0.gml",
    ),
    (
        "game/objects/obj_adventure_menu/Create.gml",
        "gamemaker/objects/obj_adventure_menu/Create_0.gml",
    ),
    (
        "game/objects/obj_adventure_menu/Step.gml",
        "gamemaker/objects/obj_adventure_menu/Step_0.gml",
    ),
)


def fail(message: str) -> None:
    raise AssertionError(message)


def main() -> int:
    for source_rel, mirror_rel in PAIRS:
        source = ROOT / source_rel
        mirror = ROOT / mirror_rel
        if not source.is_file() or not mirror.is_file():
            fail(f"missing event pair: {source_rel} / {mirror_rel}")
        source_text = source.read_text(encoding="utf-8")
        mirror_text = mirror.read_text(encoding="utf-8")
        if source_text != mirror_text:
            fail(f"source/mirror mismatch: {source_rel} != {mirror_rel}")

        if source_rel.endswith("Create.gml"):
            if "just_opened = true;" not in source_text:
                fail(f"{source_rel}: Create does not initialize just_opened")
            if "opened_frame" in source_text:
                fail(f"{source_rel}: obsolete opened_frame remains")
        else:
            expected = (
                "if (just_opened) {\n"
                "    just_opened = false;\n"
                "    exit;\n"
                "}"
            )
            if expected not in source_text:
                fail(f"{source_rel}: first-Step latch is missing or incomplete")
            if "opened_frame" in source_text or "global.game.frame ==" in source_text:
                fail(f"{source_rel}: menu still relies on the frame-counter equality guard")

        print(f"ok   {source_rel} mirrors {mirror_rel}")

    print(f"\nAll {len(PAIRS)} menu-open latch/source-mirror checks passed.")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except AssertionError as exc:
        print(f"FAIL: {exc}")
        sys.exit(1)
