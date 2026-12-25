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
#include "actors/group14.h"

#include "cc_objects.h"

#include "make_const_nonconst.h"

#include "objects.h"
#include "tbt_assets.inc.c"

const LevelScript level_tbt_entry[] = {
    INIT_LEVEL(),
    ALLOC_LEVEL_POOL(),
    MARIO(/*model*/ MODEL_MARIO, /*behParam*/ 0x00000001, /*beh*/ bhvMario),
    JUMP_LINK(script_func_global_1),  // trees, poles, coins, signs, doors, pipes
    JUMP_LINK(script_func_global_10), // boos, haunted chairs, flying books
    JUMP_LINK(script_func_global_14), // fish
    LOAD_MODEL_FROM_GEO(MODEL_KOOPA_WITH_SHELL, koopa_with_shell_geo),
    LOAD_MODEL_FROM_GEO(MODEL_KOOPA_WITHOUT_SHELL, koopa_without_shell_geo),
    LOAD_MODEL_FROM_GEO(MODEL_CASTLE_WOODEN_DOOR, wooden_door_geo),
    TBT_LOAD_MODELS(),

    AREA(/*index*/ 1, tbt_area_1_geo),
        JUMP_LINK(tbt_area_1_objects),
        OBJECT(/*model*/ MODEL_NONE, /*pos*/ -2600, 2200, 5650, /*angle*/ 0, 157, 0, /*behParam*/ 0x000A0000, /*beh*/ bhvSpinAirborneWarp),
        WARP_NODE(/*id*/ 0x0A, /*destLevel*/ LEVEL_TBT, /*destArea*/ 0x01, /*destNode*/ 0x0A, /*flags*/ WARP_NO_CHECKPOINT),
        // the doll's house
        OBJECT(/*model*/ MODEL_CASTLE_WOODEN_DOOR, /*pos*/ -4660, 60, 5400, /*angle*/ 0, 90, 0, /*behParam*/ 0x000B0000, /*beh*/ bhvDoorWarp),
        WARP_NODE(/*id*/ 0x0B, /*destLevel*/ LEVEL_TBT, /*destArea*/ 0x02, /*destNode*/ 0x0B, /*flags*/ WARP_NO_CHECKPOINT),
        // under the bed <-> behind the clock on the dresser
        OBJECT(/*model*/ MODEL_NONE, /*pos*/ -6200, 0, -2450, /*angle*/ 0, 90, 0, /*behParam*/ 0x000C0000, /*beh*/ bhvFadingWarp),
        OBJECT(/*model*/ MODEL_NONE, /*pos*/ 4800, 2200, -5900, /*angle*/ 0, 0, 0, /*behParam*/ 0x000D0000, /*beh*/ bhvFadingWarp),
        WARP_NODE(/*id*/ 0x0C, /*destLevel*/ LEVEL_TBT, /*destArea*/ 0x01, /*destNode*/ 0x0D, /*flags*/ WARP_NO_CHECKPOINT),
        WARP_NODE(/*id*/ 0x0D, /*destLevel*/ LEVEL_TBT, /*destArea*/ 0x01, /*destNode*/ 0x0C, /*flags*/ WARP_NO_CHECKPOINT),
        WARP_NODE(/*id*/ 0xF0, /*destLevel*/ LEVEL_CASTLE, /*destArea*/ 0x04, /*destNode*/ 0x32, /*flags*/ WARP_NO_CHECKPOINT),
        WARP_NODE(/*id*/ 0xF1, /*destLevel*/ LEVEL_CASTLE, /*destArea*/ 0x04, /*destNode*/ 0x64, /*flags*/ WARP_NO_CHECKPOINT),
        TERRAIN(/*terrainData*/ tbt_area_1_collision),
        SHOW_DIALOG(/*index*/ 0x00, DIALOG_180),
        SET_BACKGROUND_MUSIC(/*settingsPreset*/ 0x0000, /*seq*/ SEQ_LEVEL_TBT),
        TERRAIN_TYPE(/*terrainType*/ TERRAIN_STONE),
    END_AREA(),

    AREA(/*index*/ 2, tbt_area_2_geo),
        JUMP_LINK(tbt_area_2_objects),
        // Nothing leads to 0x0E: it's for the tests. The harness can't arrive at a door from the right side.
        OBJECT(/*model*/ MODEL_NONE, /*pos*/ 0, 300, 900, /*angle*/ 0, 180, 0, /*behParam*/ 0x000E0000, /*beh*/ bhvSpinAirborneWarp),
        WARP_NODE(/*id*/ 0x0E, /*destLevel*/ LEVEL_TBT, /*destArea*/ 0x02, /*destNode*/ 0x0E, /*flags*/ WARP_NO_CHECKPOINT),
        WARP_NODE(/*id*/ 0x0B, /*destLevel*/ LEVEL_TBT, /*destArea*/ 0x01, /*destNode*/ 0x0B, /*flags*/ WARP_NO_CHECKPOINT),
        WARP_NODE(/*id*/ 0xF0, /*destLevel*/ LEVEL_CASTLE, /*destArea*/ 0x04, /*destNode*/ 0x32, /*flags*/ WARP_NO_CHECKPOINT),
        WARP_NODE(/*id*/ 0xF1, /*destLevel*/ LEVEL_CASTLE, /*destArea*/ 0x04, /*destNode*/ 0x64, /*flags*/ WARP_NO_CHECKPOINT),
        TERRAIN(/*terrainData*/ tbt_area_2_collision),
        SET_BACKGROUND_MUSIC(/*settingsPreset*/ 0x0001, /*seq*/ SEQ_LEVEL_SPOOKY),
        TERRAIN_TYPE(/*terrainType*/ TERRAIN_SPOOKY),
    END_AREA(),

    FREE_LEVEL_POOL(),
    MARIO_POS(/*area*/ 1, /*yaw*/ 157, /*pos*/ -2600, 0, 5650),
    CALL(/*arg*/ 0, /*func*/ lvl_init_or_update),
    CALL_LOOP(/*arg*/ 1, /*func*/ lvl_init_or_update),
    CLEAR_LEVEL(),
    SLEEP_BEFORE_EXIT(/*frames*/ 1),
    EXIT(),
};
