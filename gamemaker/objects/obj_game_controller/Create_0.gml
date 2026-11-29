/// obj_game_controller : Create
/// One persistent controller: owns global.game, the frame counter, and the post-battle return.
/// Placed in rm_overworld (and rm_title); duplicates remove themselves.
///
/// The surviving instance is tracked by id, not by instance_number(): a room's copy can be
/// created before the persistent one is carried in, and two controllers would advance
/// global.game.frame twice per step, which dialogue opening guards and input blocks rely on.
if (variable_global_exists("ctrl_id") && instance_exists(global.ctrl_id) && global.ctrl_id != id) {
    instance_destroy();
    exit;
}
global.ctrl_id = id;
persistent = true;
randomize();
scr_game_state_init();
scr_ui_init();
scr_audio_init();
