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
#include "cc_objects.h"

#include "levels/scripts.h"

#include "actors/common1.h"
#include "actors/group2.h"  // bully
#include "actors/group5.h"  // pokey
#include "actors/group7.h"  // spindrift
#include "actors/group14.h" // piranha plant
#include "actors/group17.h" // scuttlebug, Mr. I, snufit

#include "make_const_nonconst.h"

#include "slo_objects.h"
#include "slo_assets.inc.c"

const LevelScript level_slo_entry[] = {
    INIT_LEVEL(),
    ALLOC_LEVEL_POOL(),
    MARIO(/*model*/ MODEL_MARIO, /*behParam*/ 0x00000001, /*beh*/ bhvMario),
    JUMP_LINK(script_func_global_1),  // poles, coins, signs, boxes
    LOAD_MODEL_FROM_GEO(/*model*/ MODEL_BOB_BUBBLY_TREE, bubbly_tree_geo),
    LOAD_MODEL_FROM_GEO(/*model*/ MODEL_CCM_SNOW_TREE, snow_tree_geo),

    // enemies: one by one, because their groups share model ids
    LOAD_MODEL_FROM_GEO(/*model*/ MODEL_POKEY_HEAD,         pokey_head_geo),
    LOAD_MODEL_FROM_GEO(/*model*/ MODEL_POKEY_BODY_PART,    pokey_body_part_geo),
    LOAD_MODEL_FROM_GEO(/*model*/ MODEL_PIRANHA_PLANT,      piranha_plant_geo),
    LOAD_MODEL_FROM_GEO(/*model*/ MODEL_SCUTTLEBUG,         scuttlebug_geo),
    LOAD_MODEL_FROM_GEO(/*model*/ MODEL_MR_I_IRIS,          mr_i_iris_geo),
    LOAD_MODEL_FROM_GEO(/*model*/ MODEL_MR_I,               mr_i_geo),
    LOAD_MODEL_FROM_GEO(/*model*/ MODEL_SNUFIT,             snufit_geo),
    LOAD_MODEL_FROM_GEO(/*model*/ MODEL_SLO_SPINDRIFT,      spindrift_geo),
    LOAD_MODEL_FROM_GEO(/*model*/ MODEL_SLO_BULLY,          bully_geo),

    LOAD_MODEL_FROM_GEO(/*model*/ MODEL_SLO_GEAR_RING,      slo_gear_ring_geo),
    LOAD_MODEL_FROM_GEO(/*model*/ MODEL_SLO_GEAR_STEPS,     slo_gear_steps_geo),
    LOAD_MODEL_FROM_GEO(/*model*/ MODEL_SLO_MOBILE,         slo_mobile_geo),
    LOAD_MODEL_FROM_GEO(/*model*/ MODEL_SLO_COMET,          slo_comet_geo),
    LOAD_MODEL_FROM_GEO(/*model*/ MODEL_SLO_STAR_SWITCH,    slo_star_switch_geo),
    LOAD_MODEL_FROM_GEO(/*model*/ MODEL_SLO_STAR_SWITCH_ON, slo_star_switch_on_geo),
    LOAD_MODEL_FROM_GEO(/*model*/ MODEL_SLO_LIGHT_LINE,     slo_light_line_geo),
    LOAD_MODEL_FROM_GEO(/*model*/ MODEL_SLO_METEOR,         slo_meteor_geo),
    LOAD_MODEL_FROM_GEO(/*model*/ MODEL_SLO_CORE_GEAR,      slo_core_gear_geo),
    LOAD_MODEL_FROM_GEO(/*model*/ MODEL_SLO_CORE_PISTON,    slo_core_piston_geo),
    LOAD_MODEL_FROM_GEO(/*model*/ MODEL_SLO_CORE_PENDULUM,  slo_core_pendulum_geo),
    LOAD_MODEL_FROM_GEO(/*model*/ MODEL_SLO_CORE_WHEEL,     slo_core_wheel_geo),
    LOAD_MODEL_FROM_GEO(/*model*/ MODEL_SLO_WORLD_0,        slo_world_0_geo),
    LOAD_MODEL_FROM_GEO(/*model*/ MODEL_SLO_WORLD_1,        slo_world_1_geo),
    LOAD_MODEL_FROM_GEO(/*model*/ MODEL_SLO_WORLD_2,        slo_world_2_geo),
    LOAD_MODEL_FROM_GEO(/*model*/ MODEL_SLO_CLOCK_HAND,     slo_clock_hand_geo),
    LOAD_MODEL_FROM_GEO(/*model*/ MODEL_SLO_MOONLET,        slo_moonlet_geo),
    LOAD_MODEL_FROM_GEO(/*model*/ MODEL_SLO_HELMET,         slo_helmet_geo),
    LOAD_MODEL_FROM_GEO(/*model*/ MODEL_SLO_HELMET_SHARD,   slo_helmet_shard_geo),
    LOAD_MODEL_FROM_GEO(/*model*/ MODEL_SLO_GLOW,           slo_glow_geo),
    LOAD_MODEL_FROM_GEO(/*model*/ MODEL_SLO_METEOR_MARK,    slo_meteor_mark_geo),
    LOAD_MODEL_FROM_GEO(/*model*/ MODEL_SLO_PENDULUM_ROD,   slo_pendulum_rod_geo),
    LOAD_MODEL_FROM_GEO(/*model*/ MODEL_SLO_CORE_COG,       slo_core_cog_geo),
    LOAD_MODEL_FROM_GEO(/*model*/ MODEL_SLO_CORE_COG_1,     slo_core_cog_1_geo),
    LOAD_MODEL_FROM_GEO(/*model*/ MODEL_SLO_SUN,             slo_sun_awake_geo),
    LOAD_MODEL_FROM_GEO(/*model*/ MODEL_SLO_SUN_BLINK,       slo_sun_blink_geo),
    LOAD_MODEL_FROM_GEO(/*model*/ MODEL_SLO_SUN_LAUGH,       slo_sun_laugh_geo),
    LOAD_MODEL_FROM_GEO(/*model*/ MODEL_SLO_SUN_GASP,        slo_sun_gasp_geo),
    LOAD_MODEL_FROM_GEO(/*model*/ MODEL_SLO_HOOP_0,          slo_hoop_0_geo),
    LOAD_MODEL_FROM_GEO(/*model*/ MODEL_SLO_HOOP_1,          slo_hoop_1_geo),
    LOAD_MODEL_FROM_GEO(/*model*/ MODEL_SLO_WALL_GEAR,       slo_wall_gear_geo),
    LOAD_MODEL_FROM_GEO(/*model*/ MODEL_SLO_LAUNCH_STAR,     slo_launch_star_geo),
    LOAD_MODEL_FROM_GEO(/*model*/ MODEL_SLO_LAUNCH_TOP,      slo_launch_top_geo),
    LOAD_MODEL_FROM_GEO(/*model*/ MODEL_SLO_DROP,            slo_drop_geo),
    LOAD_MODEL_FROM_GEO(/*model*/ MODEL_SLO_HALO,            slo_halo_geo),

    AREA(/*index*/ 1, slo_area_1_geo),
        JUMP_LINK(slo_area_1_objects),
        OBJECT(/*model*/ MODEL_NONE, /*pos*/ 0, 1800, 6560, /*angle*/ 0, 180, 0, /*behParam*/ 0x000A0000, /*beh*/ bhvSpinAirborneWarp),
        OBJECT(/*model*/ MODEL_NONE, /*pos*/ 217, 1500, 1231, /*angle*/ 0, 266, 0, /*behParam*/ 0x000B0000, /*beh*/ bhvAirborneWarp),
        OBJECT(/*model*/ MODEL_NONE, /*pos*/ 2310, 1750, -4000, /*angle*/ 0, 150, 0, /*behParam*/ 0x00230000, /*beh*/ bhvAirborneWarp),
        WARP_NODE(/*id*/ 0x0A, /*destLevel*/ LEVEL_SLO, /*destArea*/ 0x01, /*destNode*/ 0x0A, /*flags*/ WARP_NO_CHECKPOINT),
        WARP_NODE(/*id*/ 0x0B, /*destLevel*/ LEVEL_SLO, /*destArea*/ 0x01, /*destNode*/ 0x0B, /*flags*/ WARP_NO_CHECKPOINT),
        // the crown's hole -> into the sun
        WARP_NODE(/*id*/ 0x0C, /*destLevel*/ LEVEL_SLO, /*destArea*/ 0x02, /*destNode*/ 0x0A, /*flags*/ WARP_NO_CHECKPOINT),
        // the telescope's eyepiece <-> the big crater of the moon
        WARP_NODE(/*id*/ 0x20, /*destLevel*/ LEVEL_SLO, /*destArea*/ 0x01, /*destNode*/ 0x21, /*flags*/ WARP_NO_CHECKPOINT),
        WARP_NODE(/*id*/ 0x21, /*destLevel*/ LEVEL_SLO, /*destArea*/ 0x01, /*destNode*/ 0x20, /*flags*/ WARP_NO_CHECKPOINT),
        // the net under the violet world -> the comet's dock
        WARP_NODE(/*id*/ 0x22, /*destLevel*/ LEVEL_SLO, /*destArea*/ 0x01, /*destNode*/ 0x23, /*flags*/ WARP_NO_CHECKPOINT),
        WARP_NODE(/*id*/ 0x23, /*destLevel*/ LEVEL_SLO, /*destArea*/ 0x01, /*destNode*/ 0x23, /*flags*/ WARP_NO_CHECKPOINT),
        WARP_NODE(/*id*/ 0xF0, /*destLevel*/ LEVEL_CASTLE, /*destArea*/ 0x05, /*destNode*/ 0x32, /*flags*/ WARP_NO_CHECKPOINT),
        WARP_NODE(/*id*/ 0xF1, /*destLevel*/ LEVEL_CASTLE, /*destArea*/ 0x05, /*destNode*/ 0x64, /*flags*/ WARP_NO_CHECKPOINT),
        TERRAIN(/*terrainData*/ slo_area_1_collision),
        SET_BACKGROUND_MUSIC(/*settingsPreset*/ 0x0000, /*seq*/ SEQ_LEVEL_SLO),
        TERRAIN_TYPE(/*terrainType*/ TERRAIN_STONE),
    END_AREA(),

    AREA(/*index*/ 2, slo_area_2_geo),
        JUMP_LINK(slo_area_2_objects),
        OBJECT(/*model*/ MODEL_NONE, /*pos*/ 0, 1300, -1220, /*angle*/ 0, 0, 0, /*behParam*/ 0x000A0000, /*beh*/ bhvAirborneWarp),
        WARP_NODE(/*id*/ 0x0A, /*destLevel*/ LEVEL_SLO, /*destArea*/ 0x02, /*destNode*/ 0x0A, /*flags*/ WARP_NO_CHECKPOINT),
        // the brass funnel -> back to the hub
        WARP_NODE(/*id*/ 0x0D, /*destLevel*/ LEVEL_SLO, /*destArea*/ 0x01, /*destNode*/ 0x0B, /*flags*/ WARP_NO_CHECKPOINT),
        WARP_NODE(/*id*/ 0xF0, /*destLevel*/ LEVEL_CASTLE, /*destArea*/ 0x05, /*destNode*/ 0x32, /*flags*/ WARP_NO_CHECKPOINT),
        WARP_NODE(/*id*/ 0xF1, /*destLevel*/ LEVEL_CASTLE, /*destArea*/ 0x05, /*destNode*/ 0x64, /*flags*/ WARP_NO_CHECKPOINT),
        TERRAIN(/*terrainData*/ slo_area_2_collision),
        SET_BACKGROUND_MUSIC(/*settingsPreset*/ 0x0000, /*seq*/ SEQ_LEVEL_SLO),
        TERRAIN_TYPE(/*terrainType*/ TERRAIN_STONE),
    END_AREA(),

    FREE_LEVEL_POOL(),
    MARIO_POS(/*area*/ 1, /*yaw*/ 180, /*pos*/ 0, 800, 6560),
    CALL(/*arg*/ 0, /*func*/ lvl_init_or_update),
    CALL_LOOP(/*arg*/ 1, /*func*/ lvl_init_or_update),
    CLEAR_LEVEL(),
    SLEEP_BEFORE_EXIT(/*frames*/ 1),
    EXIT(),
};
