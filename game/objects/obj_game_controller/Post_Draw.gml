/// obj_game_controller : Post-Draw
/// The runner's automatic application-surface draw is off (scr_display_init), so this is the
/// only place the game view reaches the screen: whole-number scale, centred, nearest-neighbour.
/// Draw GUI runs after this at the same scale, so the HUD stays aligned with the world.
scr_display_draw_surface();
