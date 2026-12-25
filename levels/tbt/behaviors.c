#define OBJECT_FIELDS_INDEX_DIRECTLY // must come first: turns oFoo into a field index

#include "sm64.h"

#include "object_constants.h"
#include "game/object_list_processor.h"
#include "game/object_helpers.h"
#include "engine/surface_load.h"
#include "behavior_macros.h"
#include "assets/actors/chair/anims.h"
#include "actors/group13.h"
#include "game/behavior_actions.h"
#include "objects.h"

#define FLAGS (OBJ_FLAG_COMPUTE_DIST_TO_MARIO | OBJ_FLAG_COMPUTE_ANGLE_TO_MARIO | OBJ_FLAG_UPDATE_GFX_POS_AND_ANGLE)

// A machine: its function moves it and loads the collision itself
#define MACHINE(name, list, function, distance)    \
    const BehaviorScript name[] = {                \
        BEGIN(list),                               \
        OR_INT(oFlags, FLAGS),                     \
        SET_FLOAT(oCollisionDistance, distance),   \
        SET_FLOAT(oDrawingDistance, 20000),        \
        SET_HOME(),                                \
        BEGIN_LOOP(),                              \
            CALL_NATIVE(function),                 \
        END_LOOP(),                                \
    }

MACHINE(bhvTbtTrain, OBJ_LIST_SURFACE, bhv_tbt_train_loop, 1500);
MACHINE(bhvTbtDomino, OBJ_LIST_SURFACE, bhv_tbt_domino_loop, 2500);
MACHINE(bhvTbtChestLid, OBJ_LIST_SURFACE, bhv_tbt_chest_lid_loop, 4000);
MACHINE(bhvTbtJackBox, OBJ_LIST_SURFACE, bhv_tbt_jack_box_loop, 1500);
MACHINE(bhvTbtJackLid, OBJ_LIST_SURFACE, bhv_tbt_jack_lid_loop, 1500);
MACHINE(bhvTbtJackCrank, OBJ_LIST_DEFAULT, bhv_tbt_jack_crank_loop, 1500);
MACHINE(bhvTbtJackClown, OBJ_LIST_DEFAULT, bhv_tbt_jack_clown_loop, 1500);
MACHINE(bhvTbtMobile, OBJ_LIST_SURFACE, bhv_tbt_mobile_loop, 2500);
MACHINE(bhvTbtTop, OBJ_LIST_SURFACE, bhv_tbt_top_loop, 1500);
MACHINE(bhvTbtCannonRest, OBJ_LIST_DEFAULT, bhv_tbt_cannon_rest_loop, 0);
MACHINE(bhvTbtPianoKey, OBJ_LIST_SURFACE, bhv_tbt_piano_key_loop, 1200);
MACHINE(bhvTbtMarble, OBJ_LIST_GENACTOR, bhv_tbt_marble_loop, 1000);
MACHINE(bhvTbtYoyo, OBJ_LIST_GENACTOR, bhv_tbt_yoyo_loop, 1000);
MACHINE(bhvTbtDoll, OBJ_LIST_SURFACE, bhv_tbt_doll_loop, 800);
MACHINE(bhvTbtDollHead, OBJ_LIST_DEFAULT, bhv_tbt_doll_head_loop, 800);
MACHINE(bhvTbtFire, OBJ_LIST_GENACTOR, bhv_tbt_fire_loop, 0);
MACHINE(bhvTbtFirePanel, OBJ_LIST_SURFACE, bhv_tbt_fire_panel_loop, 1500);

MACHINE(bhvTbtGlass, OBJ_LIST_DEFAULT, bhv_tbt_glass_loop, 0);
MACHINE(bhvTbtChimney, OBJ_LIST_DEFAULT, bhv_tbt_chimney_loop, 0);
MACHINE(bhvTbtRocker, OBJ_LIST_SURFACE, bhv_tbt_rocker_loop, 800);
MACHINE(bhvTbtPortraitEyes, OBJ_LIST_DEFAULT, bhv_tbt_portrait_eyes_loop, 0);
MACHINE(bhvTbtArrival, OBJ_LIST_DEFAULT, bhv_tbt_arrival_loop, 0);
MACHINE(bhvTbtTeddyHead, OBJ_LIST_DEFAULT, bhv_tbt_teddy_head_loop, 0);
MACHINE(bhvTbtAirStone, OBJ_LIST_DEFAULT, bhv_tbt_air_stone_loop, 0);
MACHINE(bhvTbtPlane, OBJ_LIST_SURFACE, bhv_tbt_plane_loop, 1500);

// The game's haunted chair, as big as the dolls' own
const BehaviorScript bhvTbtChair[] = {
    BEGIN(OBJ_LIST_GENACTOR),
    OR_INT(oFlags, FLAGS),
    DROP_TO_FLOOR(),
    LOAD_ANIMATIONS(oAnimations, chair_seg5_anims_05005784),
    ANIMATE(0),
    SET_OBJ_PHYSICS(/*Wall hitbox radius*/ 60, /*Gravity*/ 0, /*Bounciness*/ -50, /*Drag strength*/ 1000, /*Friction*/ 1000, /*Buoyancy*/ 200, /*Unused*/ 0, 0),
    SCALE(/*Unused*/ 0, /*Field*/ 165),
    SET_HOME(),
    CALL_NATIVE(bhv_init_room),
    CALL_NATIVE(bhv_haunted_chair_init),
    BEGIN_LOOP(),
        CALL_NATIVE(bhv_haunted_chair_loop),
    END_LOOP(),
};

const BehaviorScript bhvTbtPuff[] = {
    BEGIN(OBJ_LIST_UNIMPORTANT),
    OR_INT(oFlags, OBJ_FLAG_UPDATE_GFX_POS_AND_ANGLE),
    BILLBOARD(),
    BEGIN_LOOP(),
        CALL_NATIVE(bhv_tbt_puff_loop),
    END_LOOP(),
};

const BehaviorScript bhvTbtBubble[] = {
    BEGIN(OBJ_LIST_UNIMPORTANT),
    OR_INT(oFlags, OBJ_FLAG_UPDATE_GFX_POS_AND_ANGLE),
    BILLBOARD(),
    BEGIN_LOOP(),
        CALL_NATIVE(bhv_tbt_bubble_loop),
    END_LOOP(),
};

const BehaviorScript bhvTbtCotton[] = {
    BEGIN(OBJ_LIST_UNIMPORTANT),
    OR_INT(oFlags, OBJ_FLAG_UPDATE_GFX_POS_AND_ANGLE),
    BEGIN_LOOP(),
        CALL_NATIVE(bhv_tbt_puff_loop),
    END_LOOP(),
};

const BehaviorScript bhvTbtDustBunny[] = {
    BEGIN(OBJ_LIST_PUSHABLE),
    OR_INT(oFlags, (FLAGS | OBJ_FLAG_SET_FACE_YAW_TO_MOVE_YAW)),
    DROP_TO_FLOOR(),
    SET_HOME(),
    SET_OBJ_PHYSICS(/*Wall hitbox radius*/ 60, /*Gravity*/ -300, /*Bounciness*/ 0, /*Drag strength*/ 1000, /*Friction*/ 1000, /*Buoyancy*/ 0, /*Unused*/ 0, 0),
    BEGIN_LOOP(),
        CALL_NATIVE(bhv_tbt_dust_bunny_loop),
    END_LOOP(),
};

const BehaviorScript bhvTbtSoldier[] = {
    BEGIN(OBJ_LIST_PUSHABLE),
    OR_INT(oFlags, (FLAGS | OBJ_FLAG_SET_FACE_YAW_TO_MOVE_YAW)),
    DROP_TO_FLOOR(),
    SET_HOME(),
    SET_FLOAT(oDrawingDistance, 9000),
    SET_OBJ_PHYSICS(/*Wall hitbox radius*/ 60, /*Gravity*/ -400, /*Bounciness*/ -50, /*Drag strength*/ 1000, /*Friction*/ 1000, /*Buoyancy*/ 0, /*Unused*/ 0, 0),
    BEGIN_LOOP(),
        CALL_NATIVE(bhv_tbt_soldier_loop),
    END_LOOP(),
};

const BehaviorScript bhvTbtWindupKey[] = {
    BEGIN(OBJ_LIST_DEFAULT),
    OR_INT(oFlags, OBJ_FLAG_UPDATE_GFX_POS_AND_ANGLE),
    BEGIN_LOOP(),
        CALL_NATIVE(bhv_tbt_windup_key_loop),
    END_LOOP(),
};

const BehaviorScript bhvTbtFish[] = {
    BEGIN(OBJ_LIST_DEFAULT),
    OR_INT(oFlags, FLAGS),
    SET_FLOAT(oDrawingDistance, 6000),
    LOAD_ANIMATIONS(oAnimations, cyan_fish_seg6_anims_0600E264),
    ANIMATE(0),
    SET_HOME(),
    BEGIN_LOOP(),
        CALL_NATIVE(bhv_tbt_fish_loop),
    END_LOOP(),
};
