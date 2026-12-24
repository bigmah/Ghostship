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

#include "wmh_models.h"
#include "wmh_assets.inc.c"

const LevelScript level_wmh_entry[] = {
    INIT_LEVEL(),
    ALLOC_LEVEL_POOL(),
    MARIO(/*model*/ MODEL_MARIO, /*behParam*/ 0x00000001, /*beh*/ bhvMario),
    JUMP_LINK(script_func_global_1),
    LOAD_MODEL_FROM_GEO(MODEL_WMH_TREE_ORANGE, wmh_tree_orange_geo),
    LOAD_MODEL_FROM_GEO(MODEL_WMH_TREE_CRIMSON, wmh_tree_crimson_geo),
    LOAD_MODEL_FROM_GEO(MODEL_WMH_TREE_GOLD, wmh_tree_gold_geo),
    LOAD_MODEL_FROM_GEO(MODEL_WMH_POPLAR, wmh_poplar_geo),
    LOAD_MODEL_FROM_GEO(MODEL_WMH_SAILS, wmh_sails_geo),
    LOAD_MODEL_FROM_GEO(MODEL_WMH_SAIL_PLANK, wmh_sail_plank_geo),
    LOAD_MODEL_FROM_GEO(MODEL_WMH_WHEEL, wmh_wheel_geo),
    LOAD_MODEL_FROM_GEO(MODEL_WMH_BALLOON, wmh_balloon_geo),

    AREA(/*index*/ 1, wmh_area_1_geo),
        JUMP_LINK(wmh_area_1_objects),
        OBJECT(/*model*/ MODEL_NONE, /*pos*/ 480, 1470, 6000, /*angle*/ 0, 180, 0, /*behParam*/ 0x000A0000, /*beh*/ bhvSpinAirborneWarp),
        WARP_NODE(/*id*/ 0x0A, /*destLevel*/ LEVEL_WMH, /*destArea*/ 0x01, /*destNode*/ 0x0A, /*flags*/ WARP_NO_CHECKPOINT),
        WARP_NODE(/*id*/ 0xF0, /*destLevel*/ LEVEL_CASTLE, /*destArea*/ 0x04, /*destNode*/ 0x33, /*flags*/ WARP_NO_CHECKPOINT),
        WARP_NODE(/*id*/ 0xF1, /*destLevel*/ LEVEL_CASTLE, /*destArea*/ 0x04, /*destNode*/ 0x65, /*flags*/ WARP_NO_CHECKPOINT),
        TERRAIN(/*terrainData*/ wmh_area_1_collision),
        SET_BACKGROUND_MUSIC(/*settingsPreset*/ 0x0000, /*seq*/ SEQ_LEVEL_WMH),
        TERRAIN_TYPE(/*terrainType*/ TERRAIN_GRASS),
    END_AREA(),

    FREE_LEVEL_POOL(),
    MARIO_POS(/*area*/ 1, /*yaw*/ 180, /*pos*/ 480, 470, 6000),
    CALL(/*arg*/ 0, /*func*/ lvl_init_or_update),
    CALL_LOOP(/*arg*/ 1, /*func*/ lvl_init_or_update),
    CLEAR_LEVEL(),
    SLEEP_BEFORE_EXIT(/*frames*/ 1),
    EXIT(),
};
