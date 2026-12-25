#define OBJECT_FIELDS_INDEX_DIRECTLY // has to come first: turns oFoo into a field index

#include "sm64.h"

#include "object_constants.h"
#include "game/object_list_processor.h"
#include "game/object_helpers.h"
#include "engine/surface_load.h"
#include "behavior_macros.h"
#include "assets/actors/bully/anims.h"
#include "levels/sss/objects.h"
#include "levels/sss/sss_assets.h"

const BehaviorScript bhvSssRaft[] = {
    BEGIN(OBJ_LIST_SURFACE),
    OR_INT(oFlags, (OBJ_FLAG_COMPUTE_DIST_TO_MARIO | OBJ_FLAG_UPDATE_GFX_POS_AND_ANGLE)),
    LOAD_COLLISION_DATA(sss_raft_collision),
    SET_FLOAT(oCollisionDistance, 1200),
    SET_FLOAT(oDrawingDistance, 16000),
    CALL_NATIVE(bhv_sss_raft_init),
    BEGIN_LOOP(),
        CALL_NATIVE(bhv_sss_raft_loop), // loads the collision itself
    END_LOOP(),
};

const BehaviorScript bhvSssMint[] = {
    BEGIN(OBJ_LIST_SURFACE),
    OR_INT(oFlags, (OBJ_FLAG_COMPUTE_DIST_TO_MARIO | OBJ_FLAG_UPDATE_GFX_POS_AND_ANGLE)),
    LOAD_COLLISION_DATA(sss_mint_collision),
    SET_FLOAT(oCollisionDistance, 1500),
    SET_FLOAT(oDrawingDistance, 16000),
    SET_HOME(),
    BEGIN_LOOP(),
        CALL_NATIVE(bhv_sss_mint_loop),
        CALL_NATIVE(load_object_collision_model),
    END_LOOP(),
};

const BehaviorScript bhvSssCandle[] = {
    BEGIN(OBJ_LIST_SURFACE),
    OR_INT(oFlags, (OBJ_FLAG_COMPUTE_DIST_TO_MARIO | OBJ_FLAG_UPDATE_GFX_POS_AND_ANGLE)),
    LOAD_COLLISION_DATA(sss_candle_collision),
    SET_FLOAT(oCollisionDistance, 1500),
    SET_FLOAT(oDrawingDistance, 16000),
    CALL_NATIVE(bhv_sss_candle_init),
    BEGIN_LOOP(),
        CALL_NATIVE(bhv_sss_candle_loop),
        CALL_NATIVE(load_object_collision_model),
    END_LOOP(),
};

const BehaviorScript bhvSssFlame[] = {
    BEGIN(OBJ_LIST_DEFAULT),
    OR_INT(oFlags, OBJ_FLAG_UPDATE_GFX_POS_AND_ANGLE),
    SET_FLOAT(oDrawingDistance, 16000),
    BEGIN_LOOP(),
        CALL_NATIVE(bhv_sss_flame_loop),
    END_LOOP(),
};

const BehaviorScript bhvSssJelly[] = {
    BEGIN(OBJ_LIST_SURFACE),
    OR_INT(oFlags, (OBJ_FLAG_COMPUTE_DIST_TO_MARIO | OBJ_FLAG_UPDATE_GFX_POS_AND_ANGLE)),
    LOAD_COLLISION_DATA(sss_jelly_collision),
    SET_FLOAT(oCollisionDistance, 1200),
    SET_FLOAT(oDrawingDistance, 16000),
    CALL_NATIVE(bhv_sss_jelly_init),
    BEGIN_LOOP(),
        CALL_NATIVE(bhv_sss_jelly_loop), // loads the collision itself
    END_LOOP(),
};

const BehaviorScript bhvSssBell[] = {
    BEGIN(OBJ_LIST_DEFAULT),
    OR_INT(oFlags, (OBJ_FLAG_COMPUTE_DIST_TO_MARIO | OBJ_FLAG_UPDATE_GFX_POS_AND_ANGLE)),
    SET_FLOAT(oDrawingDistance, 16000),
    CALL_NATIVE(bhv_sss_bell_init),
    BEGIN_LOOP(),
        CALL_NATIVE(bhv_sss_bell_loop),
    END_LOOP(),
};

const BehaviorScript bhvSssDome[] = {
    BEGIN(OBJ_LIST_SURFACE),
    OR_INT(oFlags, (OBJ_FLAG_COMPUTE_DIST_TO_MARIO | OBJ_FLAG_UPDATE_GFX_POS_AND_ANGLE)),
    LOAD_COLLISION_DATA(sss_dome_collision),
    SET_FLOAT(oCollisionDistance, 1200),
    SET_FLOAT(oDrawingDistance, 20000),
    SET_HOME(),
    BEGIN_LOOP(),
        CALL_NATIVE(bhv_sss_dome_loop), // loads the collision itself
    END_LOOP(),
};

const BehaviorScript bhvSssJawMaker[] = {
    BEGIN(OBJ_LIST_SPAWNER),
    OR_INT(oFlags, (OBJ_FLAG_COMPUTE_DIST_TO_MARIO | OBJ_FLAG_UPDATE_GFX_POS_AND_ANGLE)),
    BEGIN_LOOP(),
        CALL_NATIVE(bhv_sss_jaw_maker_loop),
    END_LOOP(),
};

const BehaviorScript bhvSssJawbreaker[] = {
    BEGIN(OBJ_LIST_GENACTOR),
    OR_INT(oFlags, (OBJ_FLAG_COMPUTE_DIST_TO_MARIO | OBJ_FLAG_UPDATE_GFX_POS_AND_ANGLE)),
    SET_FLOAT(oDrawingDistance, 16000),
    BEGIN_LOOP(),
        CALL_NATIVE(bhv_sss_jawbreaker_loop),
    END_LOOP(),
};

const BehaviorScript bhvSssBumper[] = {
    BEGIN(OBJ_LIST_DEFAULT), // no collision of its own: it throws Mario back before he could stand in it
    OR_INT(oFlags, (OBJ_FLAG_COMPUTE_DIST_TO_MARIO | OBJ_FLAG_UPDATE_GFX_POS_AND_ANGLE)),
    SET_FLOAT(oDrawingDistance, 16000),
    BEGIN_LOOP(),
        CALL_NATIVE(bhv_sss_bumper_loop),
    END_LOOP(),
};

const BehaviorScript bhvSssDoughnut[] = {
    BEGIN(OBJ_LIST_DEFAULT),
    OR_INT(oFlags, OBJ_FLAG_UPDATE_GFX_POS_AND_ANGLE),
    BEGIN_LOOP(),
        CALL_NATIVE(bhv_sss_doughnut_loop),
    END_LOOP(),
};

const BehaviorScript bhvSssBully[] = {
    BEGIN(OBJ_LIST_GENACTOR),
    OR_INT(oFlags, (OBJ_FLAG_COMPUTE_DIST_TO_MARIO | OBJ_FLAG_SET_FACE_YAW_TO_MOVE_YAW)),
    LOAD_ANIMATIONS(oAnimations, bully_seg5_anims_0500470C), // nothing of his moves by them, but the sound of his steps does
    SET_FLOAT(oDrawingDistance, 16000),
    DROP_TO_FLOOR(),
    SET_HOME(),
    CALL_NATIVE(bhv_sss_bully_init),
    BEGIN_LOOP(),
        CALL_NATIVE(bhv_sss_bully_loop),
    END_LOOP(),
};

const BehaviorScript bhvSssBossFoot[] = {
    BEGIN(OBJ_LIST_DEFAULT), // after the bully himself
    OR_INT(oFlags, OBJ_FLAG_UPDATE_GFX_POS_AND_ANGLE),
    SET_FLOAT(oDrawingDistance, 16000),
    BEGIN_LOOP(),
        CALL_NATIVE(bhv_sss_boss_foot_loop),
    END_LOOP(),
};

const BehaviorScript bhvSssFudge[] = {
    BEGIN(OBJ_LIST_DEFAULT),
    OR_INT(oFlags, OBJ_FLAG_UPDATE_GFX_POS_AND_ANGLE),
    BEGIN_LOOP(),
        CALL_NATIVE(bhv_sss_fudge_loop),
    END_LOOP(),
};

const BehaviorScript bhvSssBubble[] = {
    BEGIN(OBJ_LIST_UNIMPORTANT),
    OR_INT(oFlags, OBJ_FLAG_UPDATE_GFX_POS_AND_ANGLE),
    BEGIN_LOOP(),
        CALL_NATIVE(bhv_sss_bubble_loop),
    END_LOOP(),
};

const BehaviorScript bhvSssDebris[] = {
    BEGIN(OBJ_LIST_UNIMPORTANT),
    OR_INT(oFlags, OBJ_FLAG_UPDATE_GFX_POS_AND_ANGLE),
    SET_FLOAT(oDrawingDistance, 8000),
    BEGIN_LOOP(),
        CALL_NATIVE(bhv_sss_debris_loop),
    END_LOOP(),
};

const BehaviorScript bhvSssLakitu[] = {
    BEGIN(OBJ_LIST_DEFAULT),
    BEGIN_LOOP(),
        CALL_NATIVE(bhv_sss_lakitu_loop),
    END_LOOP(),
};
