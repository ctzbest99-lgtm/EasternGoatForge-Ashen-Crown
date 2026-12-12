#!/usr/bin/env python3
"""Regression checks for the pixel-perfect display pipeline and the dialogue input path.

These are static checks: GameMaker itself is not available in CI, so they pin the wiring that
the stabilisation fixes depend on (whole-number scaling, mirror parity, and the specific
expressions that used to make the picture uneven and the intro unadvanceable).
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FAILURES: list[str] = []


def check(condition: bool, message: str) -> None:
    if condition:
        print(f"PASS  {message}")
    else:
        FAILURES.append(message)
        print(f"FAIL  {message}")


def read(path: str) -> str:
    return (ROOT / path).read_text(encoding="utf-8")


def json_like(path: str) -> dict:
    text = read(path)
    return json.loads(re.sub(r",(\s*[}\]])", r"\1", text))


# --- 1. The engine keeps presenting the surface (no manual draw, so no black screen) -----
ui = read("game/scripts/scr_ui.gml")
for fn in ("scr_display_init", "scr_display_source_size", "scr_display_fit_window"):
    check(f"function {fn}(" in ui, f"scr_ui.gml defines {fn}()")
check("gpu_set_texfilter(false)" in ui, "display init turns texture filtering off")
check("display_set_gui_size(320, 180)" in ui, "GUI stays authored at 320x180")
ui_code = "\n".join(line for line in ui.splitlines() if not line.strip().startswith("//"))
check("application_surface_draw_enable" not in ui_code,
      "display code does not take over application-surface drawing")
check("display_set_gui_maximise" not in ui_code,
      "display code does not re-map the GUI layer (HUD keeps display_get_gui_width)")
for path in ("game/scripts/scr_ui.gml", "game/objects/obj_game_controller/Begin_Step.gml"):
    check("draw_surface_stretched(application_surface" not in read(path),
          f"no manual application-surface draw in {path}")

# --- 2. Windowed sessions run on a whole-number scale of the 640x360 view -----------------
check("#macro DISPLAY_VIEW_W 640" in ui and "#macro DISPLAY_VIEW_H 360" in ui,
      "display view size is pinned to 640x360")
check("if (window_get_fullscreen()) return;" in ui,
      "window fitting leaves fullscreen to the runner")
check("var _k = max(1, floor(min(_ww / _src.w, _wh / _src.h)));" in ui,
      "window fitting uses a whole-number scale, never below 1")
check("var _nw = _src.w * _k;" in ui and "var _nh = _src.h * _k;" in ui,
      "window size is rounded to a whole multiple of the view")
check("window_set_size(_nw, _nh);" in ui and "window_center();" in ui,
      "a rounded window is centred")

# --- 3. One controller, so global.game.frame advances exactly once per step ---------------
check("global.ctrl_id" in read("game/objects/obj_game_controller/Create.gml"),
      "controller identity is tracked by id (single frame counter)")

# --- 4. Whole-pixel world: camera and title parallax are floored --------------------------
map_src = read("game/scripts/scr_map_tilemaps.gml")
check("camera_set_view_pos(_cam, floor(_cx), floor(_cy));" in map_src,
      "camera position is rounded to whole pixels")
title_draw = read("game/objects/obj_title/Draw_GUI.gml")
check("var _x = floor(-(((_scroll mod _w) + _w) mod _w));" in title_draw,
      "title parallax layers are drawn on whole pixels")

# --- 5. Menu labels use a whole-number glyph scale, and it is documented to fit -----------
check("draw_text_transformed(_lx, _y, menu_labels[_i], 2 * _s, 2 * _s, 0);" in title_draw,
      "menu labels use a whole-number glyph scale")
check("112 px" in title_draw and "1.75" in title_draw,
      "the label-scale change records the measured widths (2x fits, 1.75x resamples)")

# --- 6. The logo is centred by its rectangle, not by its origin ---------------------------
check("floor(_lx - _lw * 0.5)" in title_draw, "logo is centred from sprite_get_width")
check("sprite_get_xoffset(t_logo)" not in title_draw, "logo placement no longer depends on the sprite origin")
check("draw_text_transformed(_lx, floor(logo_y * _s), \"ASHEN CROWN\", 2 * _s, 2 * _s, 0);" in title_draw,
      "fallback logo text is not clipped at the top")

# --- 6b. The menu uses the 640 title art 1:1, so the logo is not a magnified 320 sprite ---
title_create = read("game/objects/obj_title/Create.gml")
check('hi_logo = scr_sprite_index("spr_logo_ashen_crown_640"' in title_create,
      "the menu binds the 640 logo")
check('layout_scale = _hi ? 2 : 1;' in title_create and 'display_set_gui_size(_w, _h);' in title_create,
      "the menu doubles the layout into a 640x360 GUI")
title_cleanup = read("game/objects/obj_title/Clean_Up.gml")
check("display_set_gui_size(320, 180);" in title_cleanup,
      "leaving the title restores the 320x180 game GUI")

# --- 7. Dialogue opening guard does not depend on the global frame counter ---------------
box_create = read("game/objects/obj_dialogue_box/Create.gml")
box_step = read("game/objects/obj_dialogue_box/Step.gml")
check("just_opened = true;" in box_create, "dialogue box marks itself as just opened")
check("opened_frame" not in box_step, "dialogue Step no longer reads an opening frame number")
check("if (just_opened) {" in box_step, "dialogue Step skips exactly one Step after opening")
check("global.game.frame == opened_frame" not in box_step, "dialogue input no longer depends on the frame counter")
dialogue_data = read("game/scripts/scr_dialogue_data.gml")
check("_g.dialogue_open && !instance_exists(obj_dialogue_box)" in dialogue_data,
      "queue recovers from a stale dialogue_open flag")

# --- 8. Source and GameMaker mirror stay byte-identical for the touched GML --------------
MIRRORS = {
    "game/scripts/scr_ui.gml": "gamemaker/scripts/scr_ui/scr_ui.gml",
    "game/scripts/scr_dialogue_data.gml": "gamemaker/scripts/scr_dialogue_data/scr_dialogue_data.gml",
    "game/scripts/scr_map_tilemaps.gml": "gamemaker/scripts/scr_map_tilemaps/scr_map_tilemaps.gml",
    "game/objects/obj_game_controller/Create.gml": "gamemaker/objects/obj_game_controller/Create_0.gml",
    "game/objects/obj_game_controller/Begin_Step.gml": "gamemaker/objects/obj_game_controller/Step_1.gml",
    "game/objects/obj_title/Create.gml": "gamemaker/objects/obj_title/Create_0.gml",
    "game/objects/obj_title/Step.gml": "gamemaker/objects/obj_title/Step_0.gml",
    "game/objects/obj_title/Draw_GUI.gml": "gamemaker/objects/obj_title/Draw_64.gml",
    "game/objects/obj_title/Clean_Up.gml": "gamemaker/objects/obj_title/CleanUp_0.gml",
    "game/objects/obj_dialogue_box/Create.gml": "gamemaker/objects/obj_dialogue_box/Create_0.gml",
    "game/objects/obj_dialogue_box/Step.gml": "gamemaker/objects/obj_dialogue_box/Step_0.gml",
}
for source, mirror in MIRRORS.items():
    check((ROOT / source).read_bytes() == (ROOT / mirror).read_bytes(), f"mirror matches {source}")

if FAILURES:
    print(f"\n{len(FAILURES)} check(s) failed")
    sys.exit(1)
print("\nAll display/dialogue regression checks passed")
