#include <libultraship.h>
#include "sm64.h"
#include "behavior_data.h"
#include "cc_objects.h"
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
#include "levels/sss/objects.h"

#include "actors/common1.h"
#include "assets/actors/spindrift/geo.h"

#include "make_const_nonconst.h"

#include "sss_assets.inc.c"

const LevelScript level_sss_entry[] = {
    INIT_LEVEL(),
    ALLOC_LEVEL_POOL(),
    MARIO(/*model*/ MODEL_MARIO, /*behParam*/ 0x00000001, /*beh*/ bhvMario),
    JUMP_LINK(script_func_global_1),  // coins, signs, goombas, boxes, cannon
    JUMP_LINK(script_func_global_3),  // bullies
    JUMP_LINK(script_func_global_15), // piranha plants, whomps, koopas
    LOAD_MODEL_FROM_GEO(/*model*/ MODEL_SSS_RAFT, sss_raft_geo),
    LOAD_MODEL_FROM_GEO(/*model*/ MODEL_SSS_MINT, sss_mint_geo),
    LOAD_MODEL_FROM_GEO(/*model*/ MODEL_SSS_CANDLE, sss_candle_geo),
    LOAD_MODEL_FROM_GEO(/*model*/ MODEL_SSS_FLAME, sss_flame_geo),
    LOAD_MODEL_FROM_GEO(/*model*/ MODEL_SSS_JELLY, sss_jelly_geo),
    LOAD_MODEL_FROM_GEO(/*model*/ MODEL_SSS_JAWBREAKER, sss_jawbreaker_geo),
    LOAD_MODEL_FROM_GEO(/*model*/ MODEL_SSS_BUMPER, sss_bumper_geo),
    LOAD_MODEL_FROM_GEO(/*model*/ MODEL_SSS_RAFT_CRACKED, sss_raft_cracked_geo),
    LOAD_MODEL_FROM_GEO(/*model*/ MODEL_SSS_RAFT_BIT, sss_raft_bit_geo),
    LOAD_MODEL_FROM_GEO(/*model*/ MODEL_SSS_SHARD, sss_shard_geo),
    LOAD_MODEL_FROM_GEO(/*model*/ MODEL_SSS_BUBBLE, sss_bubble_geo),
    LOAD_MODEL_FROM_GEO(/*model*/ MODEL_SSS_BELL, sss_bell_geo),
    LOAD_MODEL_FROM_GEO(/*model*/ MODEL_SSS_BELL_GOLD, sss_bell_gold_geo),
    LOAD_MODEL_FROM_GEO(/*model*/ MODEL_SSS_DOME, sss_dome_geo),
    LOAD_MODEL_FROM_GEO(/*model*/ MODEL_SSS_BOSS0, sss_boss0_geo),
    LOAD_MODEL_FROM_GEO(/*model*/ MODEL_SSS_BOSS1, sss_boss1_geo),
    LOAD_MODEL_FROM_GEO(/*model*/ MODEL_SSS_BOSS2, sss_boss2_geo),
    LOAD_MODEL_FROM_GEO(/*model*/ MODEL_SSS_BOSS_FOOT, sss_boss_foot_geo),
    LOAD_MODEL_FROM_GEO(/*model*/ MODEL_SPINDRIFT, spindrift_geo), // its group would replace the bullies

    AREA(/*index*/ 1, sss_area_1_geo),
        JUMP_LINK(sss_area_1_objects),
        WARP_NODE(/*id*/ 0x0A, /*destLevel*/ LEVEL_SSS, /*destArea*/ 0x01, /*destNode*/ 0x0A, /*flags*/ WARP_NO_CHECKPOINT), // start
        WARP_NODE(/*id*/ 0x0B, /*destLevel*/ LEVEL_SSS, /*destArea*/ 0x02, /*destNode*/ 0x0A, /*flags*/ WARP_NO_CHECKPOINT), // hole in the top tier: slide
        WARP_NODE(/*id*/ 0x0C, /*destLevel*/ LEVEL_SSS, /*destArea*/ 0x01, /*destNode*/ 0x0C, /*flags*/ WARP_NO_CHECKPOINT), // back from the slide
        WARP_NODE(/*id*/ 0x14, /*destLevel*/ LEVEL_SSS, /*destArea*/ 0x01, /*destNode*/ 0x15, /*flags*/ WARP_NO_CHECKPOINT), // meadow <-> third tier
        WARP_NODE(/*id*/ 0x15, /*destLevel*/ LEVEL_SSS, /*destArea*/ 0x01, /*destNode*/ 0x14, /*flags*/ WARP_NO_CHECKPOINT),
        WARP_NODE(/*id*/ 0xF0, /*destLevel*/ LEVEL_CASTLE, /*destArea*/ 0x04, /*destNode*/ 0x34, /*flags*/ WARP_NO_CHECKPOINT),
        WARP_NODE(/*id*/ 0xF1, /*destLevel*/ LEVEL_CASTLE, /*destArea*/ 0x04, /*destNode*/ 0x66, /*flags*/ WARP_NO_CHECKPOINT),
        TERRAIN(/*terrainData*/ sss_area_1_collision),
        ROOMS(/*surfaceRooms*/ sss_area_1_rooms),
        SHOW_DIALOG(/*index*/ 0x00, DIALOG_204),
        SET_BACKGROUND_MUSIC(/*settingsPreset*/ 0x0000, /*seq*/ SEQ_LEVEL_SSS),
        TERRAIN_TYPE(/*terrainType*/ TERRAIN_GRASS),
    END_AREA(),

    AREA(/*index*/ 2, sss_area_2_geo),
        JUMP_LINK(sss_area_2_objects),
        WARP_NODE(/*id*/ 0x0A, /*destLevel*/ LEVEL_SSS, /*destArea*/ 0x02, /*destNode*/ 0x0A, /*flags*/ WARP_NO_CHECKPOINT), // top of the slide
        WARP_NODE(/*id*/ 0x0B, /*destLevel*/ LEVEL_SSS, /*destArea*/ 0x01, /*destNode*/ 0x0C, /*flags*/ WARP_NO_CHECKPOINT), // way out at the bottom
        WARP_NODE(/*id*/ 0xF0, /*destLevel*/ LEVEL_CASTLE, /*destArea*/ 0x04, /*destNode*/ 0x34, /*flags*/ WARP_NO_CHECKPOINT),
        WARP_NODE(/*id*/ 0xF1, /*destLevel*/ LEVEL_CASTLE, /*destArea*/ 0x04, /*destNode*/ 0x66, /*flags*/ WARP_NO_CHECKPOINT),
        WARP_NODE(/*id*/ 0xF3, /*destLevel*/ LEVEL_SSS, /*destArea*/ 0x01, /*destNode*/ 0x0C, /*flags*/ WARP_NO_CHECKPOINT), // fell off: out at the foot of the cake
        TERRAIN(/*terrainData*/ sss_area_2_collision),
        SET_BACKGROUND_MUSIC(/*settingsPreset*/ 0x0001, /*seq*/ SEQ_LEVEL_SLIDE),
        TERRAIN_TYPE(/*terrainType*/ TERRAIN_SLIDE),
    END_AREA(),

    FREE_LEVEL_POOL(),
    MARIO_POS(/*area*/ 1, /*yaw*/ 180, /*pos*/ 0, 500, 6550),
    CALL(/*arg*/ 0, /*func*/ lvl_init_or_update),
    CALL_LOOP(/*arg*/ 1, /*func*/ lvl_init_or_update),
    CLEAR_LEVEL(),
    SLEEP_BEFORE_EXIT(/*frames*/ 1),
    EXIT(),
};
