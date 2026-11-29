#!/usr/bin/env python3
"""Regression checks for the pixel-perfect display pipeline and the dialogue input path.

These are static checks: GameMaker itself is not available in CI, so they pin the wiring that
the three stabilisation fixes depend on (generated event registration, mirror parity, and the
specific expressions that used to make the picture uneven and the intro unadvanceable).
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


# --- 1. The display pipeline exists and disables smoothing / automatic surface drawing ----
ui = read("game/scripts/scr_ui.gml")
for fn in ("scr_display_init", "scr_display_refresh", "scr_display_tick", "scr_display_draw_surface"):
    check(f"function {fn}(" in ui, f"scr_ui.gml defines {fn}()")
check("gpu_set_texfilter(false)" in ui, "display init turns texture filtering off")
check("application_surface_draw_enable(false)" in ui, "display init takes over application-surface drawing")
check("display_set_gui_maximise(" in ui, "display layout scales the GUI with the world")
check("floor(min(_ww / _src.w, _wh / _src.h))" in ui, "display layout uses a whole-number scale")
check("display_set_gui_size(320, 180)" in ui, "GUI stays authored at 320x180")

# --- 2. Post-Draw presents the surface; the event is registered in source and mirror ------
check((ROOT / "game/objects/obj_game_controller/Post_Draw.gml").is_file(),
      "obj_game_controller has a Post_Draw source event")
check((ROOT / "gamemaker/objects/obj_game_controller/Draw_77.gml").is_file(),
      "obj_game_controller mirror has Draw_77.gml")
ctrl_yy = json_like("gamemaker/objects/obj_game_controller/obj_game_controller.yy")
events = {(e.get("eventType"), e.get("eventNum")) for e in ctrl_yy.get("eventList", [])}
check((8, 77) in events, "obj_game_controller.yy registers the Post-Draw event (8, 77)")
generator = read("gen_gamemaker.py")
check("'Draw_77':   (8, 77, 'Post_Draw.gml')" in generator,
      "gen_gamemaker.py maps Draw_77 to Post_Draw.gml")

# --- 3. One controller, so global.game.frame advances exactly once per step ---------------
check("global.ctrl_id" in read("game/objects/obj_game_controller/Create.gml"),
      "controller identity is tracked by id (single frame counter)")
begin = read("game/objects/obj_game_controller/Begin_Step.gml")
check("scr_display_tick();" in begin, "Begin Step re-checks the display layout")

# --- 4. Whole-pixel world: camera and title parallax are floored --------------------------
map_src = read("game/scripts/scr_map_tilemaps.gml")
check("camera_set_view_pos(_cam, floor(_cx), floor(_cy));" in map_src,
      "camera position is rounded to whole pixels")
title_draw = read("game/objects/obj_title/Draw_GUI.gml")
check("var _x = floor(-(((_scroll mod _w) + _w) mod _w));" in title_draw,
      "title parallax layers are drawn on whole pixels")
check("draw_text_transformed(_lx, _y, menu_labels[_i], 2 * _s, 2 * _s, 0);" in title_draw,
      "menu labels use a whole-number glyph scale")

# --- 5. The logo is centred by its rectangle, not by its origin ---------------------------
check("floor(_lx - _lw * 0.5)" in title_draw, "logo is centred from sprite_get_width")
check("sprite_get_xoffset(t_logo)" not in title_draw, "logo placement no longer depends on the sprite origin")
check("draw_text_transformed(_lx, floor(logo_y), \"ASHEN CROWN\", 2 * _s, 2 * _s, 0);" in title_draw,
      "fallback logo text is not clipped at the top")

# --- 6. Dialogue opening guard does not depend on the global frame counter ---------------
box_create = read("game/objects/obj_dialogue_box/Create.gml")
box_step = read("game/objects/obj_dialogue_box/Step.gml")
check("just_opened = true;" in box_create, "dialogue box marks itself as just opened")
check("opened_frame" not in box_step, "dialogue Step no longer reads an opening frame number")
check("if (just_opened) {" in box_step, "dialogue Step skips exactly one Step after opening")
check("global.game.frame == opened_frame" not in box_step, "dialogue input no longer depends on the frame counter")
dialogue_data = read("game/scripts/scr_dialogue_data.gml")
check("_g.dialogue_open && !instance_exists(obj_dialogue_box)" in dialogue_data,
      "queue recovers from a stale dialogue_open flag")

# --- 7. Source and GameMaker mirror stay byte-identical for the touched GML --------------
MIRRORS = {
    "game/scripts/scr_ui.gml": "gamemaker/scripts/scr_ui/scr_ui.gml",
    "game/scripts/scr_dialogue_data.gml": "gamemaker/scripts/scr_dialogue_data/scr_dialogue_data.gml",
    "game/scripts/scr_map_tilemaps.gml": "gamemaker/scripts/scr_map_tilemaps/scr_map_tilemaps.gml",
    "game/objects/obj_game_controller/Create.gml": "gamemaker/objects/obj_game_controller/Create_0.gml",
    "game/objects/obj_game_controller/Begin_Step.gml": "gamemaker/objects/obj_game_controller/Step_1.gml",
    "game/objects/obj_game_controller/Post_Draw.gml": "gamemaker/objects/obj_game_controller/Draw_77.gml",
    "game/objects/obj_title/Draw_GUI.gml": "gamemaker/objects/obj_title/Draw_64.gml",
    "game/objects/obj_dialogue_box/Create.gml": "gamemaker/objects/obj_dialogue_box/Create_0.gml",
    "game/objects/obj_dialogue_box/Step.gml": "gamemaker/objects/obj_dialogue_box/Step_0.gml",
}
for source, mirror in MIRRORS.items():
    check((ROOT / source).read_bytes() == (ROOT / mirror).read_bytes(), f"mirror matches {source}")

if FAILURES:
    print(f"\n{len(FAILURES)} check(s) failed")
    sys.exit(1)
print("\nAll display/dialogue regression checks passed")
