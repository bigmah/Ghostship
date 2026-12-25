#include <libultraship.h>
#include "sm64.h"
#include "behavior_data.h"
#include "model_ids.h"
#include "seq_ids.h"
#include "dialog_ids.h"
#include "segment_symbols.h"
#include "level_commands.h"
#include "geo_commands.h"
#include "surface_terrains.h"
#include "level_headers.h"
#include "align_asset_macro.h"

#include "game/area.h"
#include "game/camera.h"
#include "game/envfx_snow.h"
#include "game/geo_misc.h"
#include "game/level_geo.h"
#include "game/level_update.h"
#include "game/object_helpers.h"
#include "game/screen_transition.h"
#include "game/scrolling_material.h"

#include "levels/scripts.h"

#include "actors/common1.h"
#include "actors/group1.h"
#include "actors/group6.h"
#include "actors/group11.h"
#include "actors/group14.h"
#include "actors/group17.h"

#include "make_const_nonconst.h"

#include "wmh_models.h"
#include "wmh_objects.h"
#include "cc_objects.h"
#include "wmh_assets.inc.c"

const LevelScript level_wmh_entry[] = {
    INIT_LEVEL(),
    ALLOC_LEVEL_POOL(),
    MARIO(/*model*/ MODEL_MARIO, /*behParam*/ 0x00000001, /*beh*/ bhvMario),
    JUMP_LINK(script_func_global_1),
    LOAD_MODEL_FROM_GEO(MODEL_CASTLE_WOODEN_DOOR, wooden_door_geo),
    JUMP_LINK(script_func_global_12), // the Wiggler
    LOAD_MODEL_FROM_DL( MODEL_DL_MONTY_MOLE_HOLE, monty_mole_hole_seg5_dl_05000840, LAYER_TRANSPARENT_DECAL),
    LOAD_MODEL_FROM_GEO(MODEL_MONTY_MOLE, monty_mole_geo),
    LOAD_MODEL_FROM_GEO(MODEL_HEAVE_HO, heave_ho_geo),
    LOAD_MODEL_FROM_GEO(MODEL_KOOPA_WITH_SHELL, koopa_with_shell_geo),
    LOAD_MODEL_FROM_GEO(MODEL_KOOPA_WITHOUT_SHELL, koopa_without_shell_geo),
    LOAD_MODEL_FROM_GEO(MODEL_SCUTTLEBUG, scuttlebug_geo),
    LOAD_MODEL_FROM_GEO(MODEL_SWOOP, swoop_geo),
    LOAD_MODEL_FROM_GEO(MODEL_WMH_TREE_ORANGE, wmh_tree_orange_geo),
    LOAD_MODEL_FROM_GEO(MODEL_WMH_TREE_CRIMSON, wmh_tree_crimson_geo),
    LOAD_MODEL_FROM_GEO(MODEL_WMH_TREE_GOLD, wmh_tree_gold_geo),
    LOAD_MODEL_FROM_GEO(MODEL_WMH_POPLAR, wmh_poplar_geo),
    LOAD_MODEL_FROM_GEO(MODEL_WMH_TREE_ORANGE_A, wmh_tree_orange_a_geo),
    LOAD_MODEL_FROM_GEO(MODEL_WMH_TREE_ORANGE_B, wmh_tree_orange_b_geo),
    LOAD_MODEL_FROM_GEO(MODEL_WMH_TREE_CRIMSON_A, wmh_tree_crimson_a_geo),
    LOAD_MODEL_FROM_GEO(MODEL_WMH_TREE_CRIMSON_B, wmh_tree_crimson_b_geo),
    LOAD_MODEL_FROM_GEO(MODEL_WMH_TREE_GOLD_A, wmh_tree_gold_a_geo),
    LOAD_MODEL_FROM_GEO(MODEL_WMH_TREE_GOLD_B, wmh_tree_gold_b_geo),
    LOAD_MODEL_FROM_GEO(MODEL_WMH_POPLAR_A, wmh_poplar_a_geo),
    LOAD_MODEL_FROM_GEO(MODEL_WMH_POPLAR_B, wmh_poplar_b_geo),
    LOAD_MODEL_FROM_GEO(MODEL_WMH_GLOW, wmh_glow_geo),
    LOAD_MODEL_FROM_GEO(MODEL_WMH_PUFF, wmh_puff_geo),
    LOAD_MODEL_FROM_GEO(MODEL_WMH_PUFF_THIN, wmh_puff_thin_geo),
    LOAD_MODEL_FROM_GEO(MODEL_WMH_FOAM_RING, wmh_foam_ring_geo),
    LOAD_MODEL_FROM_GEO(MODEL_WMH_EYES, wmh_eyes_geo),
    LOAD_MODEL_FROM_GEO(MODEL_WMH_APPLE_TREE, wmh_apple_tree_geo),
    LOAD_MODEL_FROM_GEO(MODEL_WMH_APPLE_TREE_A, wmh_apple_tree_a_geo),
    LOAD_MODEL_FROM_GEO(MODEL_WMH_APPLE_TREE_B, wmh_apple_tree_b_geo),
    LOAD_MODEL_FROM_GEO(MODEL_WMH_APPLE, wmh_apple_geo),
    LOAD_MODEL_FROM_GEO(MODEL_WMH_STAGE_GATE, wmh_stage_gate_geo),
    LOAD_MODEL_FROM_GEO(MODEL_WMH_SAILS, wmh_sails_geo),
    LOAD_MODEL_FROM_GEO(MODEL_WMH_SAIL_BOARD, wmh_sail_board_geo),
    LOAD_MODEL_FROM_GEO(MODEL_WMH_WHEEL, wmh_wheel_geo),
    LOAD_MODEL_FROM_GEO(MODEL_WMH_BALLOON, wmh_balloon_geo),
    LOAD_MODEL_FROM_GEO(MODEL_WMH_GEAR_MID, wmh_gear_mid_geo),
    LOAD_MODEL_FROM_GEO(MODEL_WMH_GEAR_GREAT, wmh_gear_great_geo),
    LOAD_MODEL_FROM_GEO(MODEL_WMH_GEAR_PINION, wmh_gear_pinion_geo),
    LOAD_MODEL_FROM_GEO(MODEL_WMH_BRAKE_WHEEL, wmh_brake_wheel_geo),
    LOAD_MODEL_FROM_GEO(MODEL_WMH_RUNNER_STONE, wmh_runner_stone_geo),
    LOAD_MODEL_FROM_GEO(MODEL_WMH_HOIST, wmh_hoist_geo),
    LOAD_MODEL_FROM_GEO(MODEL_WMH_MAZE_GATE, wmh_maze_gate_geo),
    LOAD_MODEL_FROM_GEO(MODEL_WMH_HAY_BALE, wmh_hay_bale_geo),
    LOAD_MODEL_FROM_GEO(MODEL_WMH_LEAF, wmh_leaf_geo),
    LOAD_MODEL_FROM_GEO(MODEL_WMH_LIFT, wmh_lift_geo),
    LOAD_MODEL_FROM_GEO(MODEL_WMH_BELL, wmh_bell_geo),
    LOAD_MODEL_FROM_GEO(MODEL_WMH_WHEEL_BOARD, wmh_wheel_board_geo),
    LOAD_MODEL_FROM_GEO(MODEL_WMH_BALLOON_DOOR, wmh_balloon_door_geo),
    LOAD_MODEL_FROM_GEO(MODEL_WMH_PILOT, wmh_pilot_geo),
    LOAD_MODEL_FROM_GEO(MODEL_WMH_BURNER_FLAME, wmh_burner_flame_geo),
    LOAD_MODEL_FROM_GEO(MODEL_WMH_BIG_PUMPKIN, wmh_big_pumpkin_geo),
    LOAD_MODEL_FROM_GEO(MODEL_WMH_SHELL, wmh_shell_geo),
    LOAD_MODEL_FROM_GEO(MODEL_WMH_CHUNK, wmh_chunk_geo),
    LOAD_MODEL_FROM_GEO(MODEL_WMH_CROW_UP, wmh_crow_up_geo),
    LOAD_MODEL_FROM_GEO(MODEL_WMH_CROW_DOWN, wmh_crow_down_geo),
    LOAD_MODEL_FROM_GEO(MODEL_WMH_STRAW, wmh_straw_geo),
    LOAD_MODEL_FROM_GEO(MODEL_WMH_ROPE, wmh_rope_geo),

    AREA(/*index*/ 1, wmh_area_1_geo),
        JUMP_LINK(wmh_area_1_objects),
        OBJECT(/*model*/ MODEL_NONE, /*pos*/ 480, 1920, 5560, /*angle*/ 0, 180, 0, /*behParam*/ 0x000A0000, /*beh*/ bhvSpinAirborneWarp),
        WARP_NODE(/*id*/ 0x0A, /*destLevel*/ LEVEL_WMH, /*destArea*/ 0x01, /*destNode*/ 0x0A, /*flags*/ WARP_NO_CHECKPOINT),
        // the windmill: 1 door on the plateau, 2 door on the gallery
        WARP_NODE(/*id*/ 0x01, /*destLevel*/ LEVEL_WMH, /*destArea*/ 0x02, /*destNode*/ 0x01, /*flags*/ WARP_NO_CHECKPOINT),
        WARP_NODE(/*id*/ 0x02, /*destLevel*/ LEVEL_WMH, /*destArea*/ 0x02, /*destNode*/ 0x02, /*flags*/ WARP_NO_CHECKPOINT),
        // the two mushroom rings
        WARP_NODE(/*id*/ 0x03, /*destLevel*/ LEVEL_WMH, /*destArea*/ 0x01, /*destNode*/ 0x04, /*flags*/ WARP_NO_CHECKPOINT),
        WARP_NODE(/*id*/ 0x04, /*destLevel*/ LEVEL_WMH, /*destArea*/ 0x01, /*destNode*/ 0x03, /*flags*/ WARP_NO_CHECKPOINT),
        WARP_NODE(/*id*/ 0xF0, /*destLevel*/ LEVEL_CASTLE, /*destArea*/ 0x04, /*destNode*/ 0x33, /*flags*/ WARP_NO_CHECKPOINT),
        WARP_NODE(/*id*/ 0xF1, /*destLevel*/ LEVEL_CASTLE, /*destArea*/ 0x04, /*destNode*/ 0x65, /*flags*/ WARP_NO_CHECKPOINT),
        TERRAIN(/*terrainData*/ wmh_area_1_collision),
        SET_BACKGROUND_MUSIC(/*settingsPreset*/ 0x0000, /*seq*/ SEQ_LEVEL_WMH),
        TERRAIN_TYPE(/*terrainType*/ TERRAIN_GRASS),
    END_AREA(),

    // inside the windmill
    AREA(/*index*/ 2, wmh_area_2_geo),
        JUMP_LINK(wmh_area_2_objects),
        WARP_NODE(/*id*/ 0x01, /*destLevel*/ LEVEL_WMH, /*destArea*/ 0x01, /*destNode*/ 0x01, /*flags*/ WARP_NO_CHECKPOINT),
        WARP_NODE(/*id*/ 0x02, /*destLevel*/ LEVEL_WMH, /*destArea*/ 0x01, /*destNode*/ 0x02, /*flags*/ WARP_NO_CHECKPOINT),
        WARP_NODE(/*id*/ 0xF0, /*destLevel*/ LEVEL_CASTLE, /*destArea*/ 0x04, /*destNode*/ 0x33, /*flags*/ WARP_NO_CHECKPOINT),
        WARP_NODE(/*id*/ 0xF1, /*destLevel*/ LEVEL_CASTLE, /*destArea*/ 0x04, /*destNode*/ 0x65, /*flags*/ WARP_NO_CHECKPOINT),
        TERRAIN(/*terrainData*/ wmh_area_2_collision),
        SET_BACKGROUND_MUSIC(/*settingsPreset*/ 0x0000, /*seq*/ SEQ_LEVEL_SLIDE),
        TERRAIN_TYPE(/*terrainType*/ TERRAIN_SPOOKY),
    END_AREA(),

    FREE_LEVEL_POOL(),
    MARIO_POS(/*area*/ 1, /*yaw*/ 180, /*pos*/ 480, 920, 5560),
    CALL(/*arg*/ 0, /*func*/ lvl_init_or_update),
    CALL_LOOP(/*arg*/ 1, /*func*/ lvl_init_or_update),
    CLEAR_LEVEL(),
    SLEEP_BEFORE_EXIT(/*frames*/ 1),
    EXIT(),
};
