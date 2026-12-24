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

#include "make_const_nonconst.h"

#include "tbt_assets.inc.c"

const LevelScript level_tbt_entry[] = {
    INIT_LEVEL(),
    ALLOC_LEVEL_POOL(),
    MARIO(/*model*/ MODEL_MARIO, /*behParam*/ 0x00000001, /*beh*/ bhvMario),
    JUMP_LINK(script_func_global_1),  // trees, poles, coins, signs, doors, pipes
    JUMP_LINK(script_func_global_4),  // group3 actors
    JUMP_LINK(script_func_global_15), // group14 actors
    LOAD_MODEL_FROM_GEO(/*model*/ MODEL_LEVEL_GEOMETRY_03, tbt_spinner_geo),

    AREA(/*index*/ 1, tbt_area_1_geo),
        JUMP_LINK(tbt_area_1_objects),
        OBJECT(/*model*/ MODEL_LEVEL_GEOMETRY_03, /*pos*/ 0, 700, 1200, /*angle*/ 0, 0, 0, /*behParam*/ 0, /*beh*/ bhvStaticObject),
        OBJECT(/*model*/ MODEL_NONE, /*pos*/ 0, 1000, 2000, /*angle*/ 0, 180, 0, /*behParam*/ 0x000A0000, /*beh*/ bhvSpinAirborneWarp),
        WARP_NODE(/*id*/ 0x0A, /*destLevel*/ LEVEL_TBT, /*destArea*/ 0x01, /*destNode*/ 0x0A, /*flags*/ WARP_NO_CHECKPOINT),
        WARP_NODE(/*id*/ 0xF0, /*destLevel*/ LEVEL_CASTLE, /*destArea*/ 0x01, /*destNode*/ 0x32, /*flags*/ WARP_NO_CHECKPOINT),
        WARP_NODE(/*id*/ 0xF1, /*destLevel*/ LEVEL_CASTLE, /*destArea*/ 0x01, /*destNode*/ 0x64, /*flags*/ WARP_NO_CHECKPOINT),
        TERRAIN(/*terrainData*/ tbt_area_1_collision),
        SET_BACKGROUND_MUSIC(/*settingsPreset*/ 0x0000, /*seq*/ SEQ_LEVEL_TBT),
        TERRAIN_TYPE(/*terrainType*/ TERRAIN_GRASS),
    END_AREA(),

    FREE_LEVEL_POOL(),
    MARIO_POS(/*area*/ 1, /*yaw*/ 180, /*pos*/ 0, 0, 2000),
    CALL(/*arg*/ 0, /*func*/ lvl_init_or_update),
    CALL_LOOP(/*arg*/ 1, /*func*/ lvl_init_or_update),
    CLEAR_LEVEL(),
    SLEEP_BEFORE_EXIT(/*frames*/ 1),
    EXIT(),
};
