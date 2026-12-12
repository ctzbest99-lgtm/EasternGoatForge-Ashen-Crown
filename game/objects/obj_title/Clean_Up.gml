/// obj_title : Clean Up
// The menu runs in a 640x360 GUI. Put the 320x180 game UI space back before the next room
// draws: obj_game_controller is persistent, so its Create (and its scr_ui_init) does not run
// again on the room change and nothing else would reset the GUI size.
display_set_gui_size(320, 180);
