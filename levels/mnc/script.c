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
#include "cc_objects.h"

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

#include "make_const_nonconst.h"

#include "objects.h"
#include "mnc_assets.inc.c"

const LevelScript level_mnc_entry[] = {
    INIT_LEVEL(),
    ALLOC_LEVEL_POOL(),
    MARIO(/*model*/ MODEL_MARIO, /*behParam*/ 0x00000001, /*beh*/ bhvMario),
    JUMP_LINK(script_func_global_1),  // coins, signs, boxes, goombas, switches, cannon
    JUMP_LINK(script_func_global_10), // boos
    LOAD_MODEL_FROM_GEO(/*model*/ MODEL_LEVEL_GEOMETRY_03, mnc_wheel_geo),
    LOAD_MODEL_FROM_GEO(/*model*/ MODEL_LEVEL_GEOMETRY_04, mnc_gondola_geo),
    LOAD_MODEL_FROM_GEO(/*model*/ MODEL_LEVEL_GEOMETRY_05, mnc_gondola_blue_geo),
    LOAD_MODEL_FROM_GEO(/*model*/ MODEL_LEVEL_GEOMETRY_06, mnc_carousel_geo),
    LOAD_MODEL_FROM_GEO(/*model*/ MODEL_LEVEL_GEOMETRY_07, mnc_horse_geo),
    LOAD_MODEL_FROM_GEO(/*model*/ MODEL_LEVEL_GEOMETRY_08, mnc_puck_geo),
    LOAD_MODEL_FROM_GEO(/*model*/ MODEL_LEVEL_GEOMETRY_09, mnc_bell_geo),
    LOAD_MODEL_FROM_GEO(/*model*/ MODEL_LEVEL_GEOMETRY_0A, mnc_pad_geo),
    LOAD_MODEL_FROM_GEO(/*model*/ MODEL_LEVEL_GEOMETRY_0B, mnc_cart_geo),
    LOAD_MODEL_FROM_GEO(/*model*/ MODEL_LEVEL_GEOMETRY_0C, mnc_balloon_geo),
    LOAD_MODEL_FROM_GEO(/*model*/ MODEL_LEVEL_GEOMETRY_0D, mnc_trapeze_geo),
    LOAD_MODEL_FROM_GEO(/*model*/ MODEL_LEVEL_GEOMETRY_0E, mnc_spotlight_geo),
    LOAD_MODEL_FROM_GEO(/*model*/ MODEL_LEVEL_GEOMETRY_0F, mnc_horse_dark_geo),

    AREA(/*index*/ 1, mnc_area_1_geo),
        JUMP_LINK(mnc_area_1_objects),
        OBJECT(/*model*/ MODEL_NONE, /*pos*/ 0, 1640, 6500, /*angle*/ 0, 180, 0, /*behParam*/ 0x000A0000, /*beh*/ bhvSpinAirborneWarp),
        WARP_NODE(/*id*/ 0x0A, /*destLevel*/ LEVEL_MNC, /*destArea*/ 0x01, /*destNode*/ 0x0A, /*flags*/ WARP_NO_CHECKPOINT),
        WARP_NODE(/*id*/ 0x0B, /*destLevel*/ LEVEL_MNC, /*destArea*/ 0x02, /*destNode*/ 0x0A, /*flags*/ WARP_NO_CHECKPOINT),
        OBJECT(/*model*/ MODEL_NONE, /*pos*/ -2420, 700, -1250, /*angle*/ 0, 90, 0, /*behParam*/ 0x000C0000, /*beh*/ bhvInstantActiveWarp),
        WARP_NODE(/*id*/ 0x0C, /*destLevel*/ LEVEL_MNC, /*destArea*/ 0x01, /*destNode*/ 0x0C, /*flags*/ WARP_NO_CHECKPOINT),
        // fairy rings: gate meadow <-> behind the boathouse
        WARP_NODE(/*id*/ 0x10, /*destLevel*/ LEVEL_MNC, /*destArea*/ 0x01, /*destNode*/ 0x11, /*flags*/ WARP_NO_CHECKPOINT),
        WARP_NODE(/*id*/ 0x11, /*destLevel*/ LEVEL_MNC, /*destArea*/ 0x01, /*destNode*/ 0x10, /*flags*/ WARP_NO_CHECKPOINT),
        WARP_NODE(/*id*/ 0xF0, /*destLevel*/ LEVEL_CASTLE, /*destArea*/ 0x06, /*destNode*/ 0x32, /*flags*/ WARP_NO_CHECKPOINT),
        WARP_NODE(/*id*/ 0xF1, /*destLevel*/ LEVEL_CASTLE, /*destArea*/ 0x06, /*destNode*/ 0x64, /*flags*/ WARP_NO_CHECKPOINT),
        TERRAIN(/*terrainData*/ mnc_area_1_collision),
        SET_BACKGROUND_MUSIC(/*settingsPreset*/ 0x0000, /*seq*/ SEQ_LEVEL_MNC),
        TERRAIN_TYPE(/*terrainType*/ TERRAIN_GRASS),
    END_AREA(),

    // inside the big top
    AREA(/*index*/ 2, mnc_area_2_geo),
        JUMP_LINK(mnc_area_2_objects),
        OBJECT(/*model*/ MODEL_NONE, /*pos*/ 0, 0, 1960, /*angle*/ 0, 180, 0, /*behParam*/ 0x000A0000, /*beh*/ bhvInstantActiveWarp),
        WARP_NODE(/*id*/ 0x0A, /*destLevel*/ LEVEL_MNC, /*destArea*/ 0x02, /*destNode*/ 0x0A, /*flags*/ WARP_NO_CHECKPOINT),
        WARP_NODE(/*id*/ 0x0B, /*destLevel*/ LEVEL_MNC, /*destArea*/ 0x01, /*destNode*/ 0x0C, /*flags*/ WARP_NO_CHECKPOINT),
        WARP_NODE(/*id*/ 0xF0, /*destLevel*/ LEVEL_CASTLE, /*destArea*/ 0x06, /*destNode*/ 0x32, /*flags*/ WARP_NO_CHECKPOINT),
        WARP_NODE(/*id*/ 0xF1, /*destLevel*/ LEVEL_CASTLE, /*destArea*/ 0x06, /*destNode*/ 0x64, /*flags*/ WARP_NO_CHECKPOINT),
        TERRAIN(/*terrainData*/ mnc_area_2_collision),
        SET_BACKGROUND_MUSIC(/*settingsPreset*/ 0x0000, /*seq*/ SEQ_EVENT_MERRY_GO_ROUND),
        TERRAIN_TYPE(/*terrainType*/ TERRAIN_SPOOKY),
    END_AREA(),

    FREE_LEVEL_POOL(),
    MARIO_POS(/*area*/ 1, /*yaw*/ 180, /*pos*/ 0, 640, 6500),
    CALL(/*arg*/ 0, /*func*/ lvl_init_or_update),
    CALL_LOOP(/*arg*/ 1, /*func*/ lvl_init_or_update),
    CLEAR_LEVEL(),
    SLEEP_BEFORE_EXIT(/*frames*/ 1),
    EXIT(),
};
