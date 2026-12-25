// What moves in the Forgotten Wing. The scripts are in wing_behaviors.c, parameters in wing_objects.h.
#include <libultraship.h>
#include "sm64.h"
#include "types.h"
#include "behavior_data.h"
#include "dialog_ids.h"
#include "model_ids.h"
#include "object_constants.h"
#include "object_fields.h"
#include "audio/external.h"
#include "engine/behavior_script.h"
#include "engine/math_util.h"
#include "engine/surface_collision.h"
#include "game/area.h"
#include "game/interaction.h"
#include "game/level_update.h"
#include "game/mario.h"
#include "game/obj_behaviors.h"
#include "game/object_helpers.h"
#include "game/object_list_processor.h"
#include "game/spawn_sound.h"
#include "sounds.h"

#include "wing.h"
#include "wing_objects.h"

#define o gCurrentObject

#define PARAM_AA ((u8) (o->oBehParams >> 24))
#define PARAM_BB ((u8) (o->oBehParams >> 16))

// -- turning things ------------------------------------------------------------------------------------------------------

void bhv_wing_spin_loop(void) {
    o->oFaceAngleYaw += (s8) PARAM_BB * 4;
    o->oPosY = o->oHomeY + PARAM_AA * sins((s16) (o->oTimer * 0x100));
}

// -- toy train -----------------------------------------------------------------------------------------------------------

// The loop of the track, see TRACK in expansion/levels/castle/nursery.py
#define TRAIN_X0 898.0f
#define TRAIN_Z0 96.0f
#define TRAIN_X1 3640.0f
#define TRAIN_Z1 1604.0f
#define TRAIN_Y 446.0f
#define TRAIN_CURVE 76.0f
#define TRAIN_SPEED 8.0f

#define oWingTrainWay OBJECT_FIELD_F32(0x1B)

static f32 train_loop_length(void) {
    return 2.0f * (TRAIN_X1 - TRAIN_X0 + TRAIN_Z1 - TRAIN_Z0 - 4.0f * TRAIN_CURVE) + 2.0f * M_PI * TRAIN_CURVE;
}

/** Place and heading after `way` units along a rectangle with round corners. */
static void train_place(f32 way) {
    f32 centres[4][2] = { { TRAIN_X0 + TRAIN_CURVE, TRAIN_Z0 + TRAIN_CURVE }, { TRAIN_X0 + TRAIN_CURVE, TRAIN_Z1 - TRAIN_CURVE },
                          { TRAIN_X1 - TRAIN_CURVE, TRAIN_Z1 - TRAIN_CURVE }, { TRAIN_X1 - TRAIN_CURVE, TRAIN_Z0 + TRAIN_CURVE } };
    f32 total = train_loop_length();
    f32 arc = M_PI * TRAIN_CURVE / 2.0f;
    s32 i;

    while (way < 0.0f) {
        way += total;
    }
    while (way >= total) {
        way -= total;
    }

    for (i = 0; i < 4; i++) {
        // side i heads for corner i, with yaw -90, 0, 90, 180
        s16 yaw = (i - 1) * 0x4000;
        f32 side = ((i & 1) ? TRAIN_Z1 - TRAIN_Z0 : TRAIN_X1 - TRAIN_X0) - 2.0f * TRAIN_CURVE;

        if (way < side) {
            f32 left = side - way;
            o->oPosX = centres[i][0] - TRAIN_CURVE * coss(yaw) - left * sins(yaw);
            o->oPosZ = centres[i][1] + TRAIN_CURVE * sins(yaw) - left * coss(yaw);
            o->oFaceAngleYaw = yaw;
            return;
        }
        way -= side;
        if (way < arc) {
            yaw += (s16) (way / arc * 0x4000);
            o->oPosX = centres[i][0] - TRAIN_CURVE * coss(yaw);
            o->oPosZ = centres[i][1] + TRAIN_CURVE * sins(yaw);
            o->oFaceAngleYaw = yaw;
            return;
        }
        way -= arc;
    }
}

void bhv_wing_train_init(void) {
    o->oWingTrainWay = -148.0f * PARAM_BB;
    o->oPosY = TRAIN_Y;
    if (PARAM_BB != 0) {
        o->collisionData = segmented_to_virtual(wing_train_wagon_collision);
    }
    train_place(o->oWingTrainWay);
}

void bhv_wing_train_loop(void) {
    f32 x = o->oPosX;
    f32 z = o->oPosZ;
    s16 yaw = o->oFaceAngleYaw;

    o->oWingTrainWay += TRAIN_SPEED;
    if (o->oWingTrainWay > 100000.0f) {
        o->oWingTrainWay -= 10.0f * train_loop_length();
    }
    train_place(o->oWingTrainWay);
    o->oVelX = o->oPosX - x;
    o->oVelZ = o->oPosZ - z;
    o->oAngleVelYaw = (s16) (o->oFaceAngleYaw - yaw);

    if (PARAM_BB == 0 && gMarioObject != NULL && gMarioObject->platform == o && o->oSubAction == 0) {
        cur_obj_play_sound_2(SOUND_GENERAL_SWITCH_DOOR_OPEN);
        o->oSubAction = 1;
    }
}

// -- rocking horse ---------------------------------------------------------------------------------------------------------

#define oWingHorsePhase OBJECT_FIELD_S32(0x1B)
#define oWingHorseSwing OBJECT_FIELD_F32(0x1C)
#define oWingHorseRocks OBJECT_FIELD_S32(0x1D)

#define HORSE_RUNNERS 330.0f // radius of the runners

void bhv_wing_rocking_horse_loop(void) {
    s32 ridden = cur_obj_is_mario_on_platform();
    f32 swing = ridden ? 0xA00 : (o->oDistanceToMario < 160.0f ? 0x380 : 0x90);
    s16 before = o->oFaceAnglePitch;
    s32 phase = o->oWingHorsePhase;
    f32 lean;

    o->oWingHorseSwing += (swing - o->oWingHorseSwing) * (swing > o->oWingHorseSwing ? 0.02f : 0.012f);
    o->oWingHorsePhase += 0x480;
    o->oFaceAnglePitch = o->oWingHorseSwing * sins(o->oWingHorsePhase);
    o->oAngleVelPitch = (s16) (o->oFaceAnglePitch - before);

    // rolls on its runners without sliding
    lean = o->oFaceAnglePitch * (M_PI / 0x8000);
    o->oPosY = o->oHomeY + HORSE_RUNNERS * (1.0f - coss(o->oFaceAnglePitch));
    lean = HORSE_RUNNERS * (lean - sins(o->oFaceAnglePitch));
    o->oVelX = o->oHomeX + lean * sins(o->oFaceAngleYaw) - o->oPosX;
    o->oVelZ = o->oHomeZ + lean * coss(o->oFaceAngleYaw) - o->oPosZ;
    o->oPosX += o->oVelX;
    o->oPosZ += o->oVelZ;

    if ((phase & 0x7FFF) > (o->oWingHorsePhase & 0x7FFF) && o->oWingHorseSwing > 0x300) {
        cur_obj_play_sound_2(SOUND_GENERAL_POUND_WOOD_POST);
        if (ridden) {
            o->oWingHorseRocks++;
            if (o->oWingHorseRocks == 12) {
                struct Object *mushroom = spawn_object(o, MODEL_1UP, bhv1upRunningAway);
                mushroom->oPosX = gMarioObject->oPosX;
                mushroom->oPosY = o->oPosY + 330.0f;
                mushroom->oPosZ = gMarioObject->oPosZ;
                play_sound(SOUND_GENERAL2_1UP_APPEAR, gGlobalSoundSource);
            }
        } else {
            o->oWingHorseRocks = o->oWingHorseRocks < 12 ? 0 : 12;
        }
    }
}

// -- the sheet that moves ----------------------------------------------------------------------------------------------------

#define oWingSheetWaits OBJECT_FIELD_S32(0x1B)

#define SHEET_DOOR_DISTANCE 600.0f // it stays away from Mario when he is this close to a door
#define SHEET_ASIDE 210.0f         // and this far beside the line from the camera to him

enum { SHEET_STILL, SHEET_CREEPS, SHEET_GONE };

static struct ObjectHitbox sSheetHitbox = {
    /* interactType:      */ INTERACT_BREAKABLE,
    /* downOffset:        */ 0,
    /* damageOrCoinValue: */ 0,
    /* health:            */ 1,
    /* numLootCoins:      */ 5,
    /* radius:            */ 110,
    /* height:            */ 330,
    /* hurtboxRadius:     */ 100,
    /* hurtboxHeight:     */ 320,
};

void bhv_wing_sheet_init(void) {
    obj_set_hitbox(o, &sSheetHitbox);
}

/** Does Mario face it, give or take `angle`? */
static s32 sheet_is_faced(s16 angle) {
    return abs_angle_diff(gMarioObject->oFaceAngleYaw, (s16) (o->oAngleToMario + 0x8000)) < angle;
}

/** Boos' rule: it only dares to move behind Mario's back. */
static s32 sheet_is_seen(void) {
    return sheet_is_faced(0x4800);
}

/** At a door, in a conversation or with a star in his hand Mario has the stage to himself. */
static s32 sheet_has_to_go(void) {
    const BehaviorScript *doors[] = { bhvDoor, bhvDoorWarp };
    s32 i;

    if ((gMarioState->action & ACT_GROUP_MASK) == ACT_GROUP_CUTSCENE) {
        return TRUE;
    }
    for (i = 0; i < 2; i++) {
        uintptr_t *script = segmented_to_virtual(doors[i]);
        struct Object *list = (struct Object *) &gObjectLists[get_object_list_from_behavior(script)];
        struct Object *door = (struct Object *) list->header.next;

        for (; door != list; door = (struct Object *) door->header.next) {
            if (door->behavior == script && door->activeFlags != ACTIVE_FLAG_DEACTIVATED
                && lateral_dist_between_objects(door, gMarioObject) < SHEET_DOOR_DISTANCE) {
                return TRUE;
            }
        }
    }
    return FALSE;
}

/** The way from the camera to Mario stays free: the sheet slips past at the edge of the picture. */
static void sheet_out_of_the_picture(void) {
    f32 dx = gMarioObject->oPosX - gLakituState.pos[0];
    f32 dz = gMarioObject->oPosZ - gLakituState.pos[2];
    f32 length = sqrtf(dx * dx + dz * dz);
    f32 along, aside, push;

    if (length < 1.0f) {
        return;
    }
    dx /= length;
    dz /= length;
    along = (o->oPosX - gLakituState.pos[0]) * dx + (o->oPosZ - gLakituState.pos[2]) * dz;
    aside = (o->oPosX - gLakituState.pos[0]) * dz - (o->oPosZ - gLakituState.pos[2]) * dx;
    if (along < -300.0f || along > length || absf(aside) > SHEET_ASIDE) {
        return;
    }
    push = min(SHEET_ASIDE - absf(aside), 14.0f) * (aside < 0.0f ? -1.0f : 1.0f);
    o->oPosX += push * dz;
    o->oPosZ -= push * dx;
}

void bhv_wing_sheet_loop(void) {
    f32 x = o->oPosX;
    f32 z = o->oPosZ;

    if (o->oAction != SHEET_GONE && (o->oInteractStatus & INT_STATUS_WAS_ATTACKED)) {
        cur_obj_play_sound_2(SOUND_OBJ_BOO_LAUGH_LONG);
        spawn_mist_particles();
        obj_spawn_loot_yellow_coins(o, 5, 20.0f);
        spawn_object(o, MODEL_1UP, bhv1upRunningAway)->oPosY += 120.0f;
        obj_mark_for_deletion(o);
        return;
    }
    o->oInteractStatus = 0;

    switch (o->oAction) {
        case SHEET_STILL:
            if (gMarioCurrentRoom != o->oRoom || sheet_is_seen() || o->oDistanceToMario > 1700.0f || o->oDistanceToMario < 420.0f || sheet_has_to_go()) {
                o->oTimer = 0;
            } else if (o->oTimer > 25) {
                o->oAction = SHEET_CREEPS;
            }
            break;

        case SHEET_CREEPS:
            if (gMarioCurrentRoom != o->oRoom) {
                o->oAction = SHEET_GONE;
                break;
            }
            if (sheet_has_to_go()) {
                spawn_mist_particles();
                o->oAction = SHEET_GONE;
                break;
            }
            if (o->oDistanceToMario > SHEET_ASIDE + 60.0f || sheet_is_faced(0x3000)) {
                o->oWingSheetWaits = 0;
            } else if (++o->oWingSheetWaits > 45) { // it has stood beside him for a while, and he hasn't noticed
                cur_obj_play_sound_2(SOUND_OBJ_BOO_LAUGH_SHORT);
                spawn_mist_particles();
                o->oAction = SHEET_GONE;
                break;
            }
            if (sheet_is_seen()) {
                o->oForwardVel = 0.0f; // frozen, as if nothing had happened
                break;
            }
            if (o->oForwardVel == 0.0f) {
                cur_obj_play_sound_2(SOUND_GENERAL_SWISH_AIR);
            }
            o->oForwardVel = approach_f32(o->oForwardVel, 9.0f, 0.8f, 0.8f);
            o->oMoveAngleYaw = approach_s16_symmetric(o->oMoveAngleYaw, o->oAngleToMario, 0x300);
            o->oFaceAngleYaw = o->oMoveAngleYaw;
            o->oPosX += o->oForwardVel * sins(o->oMoveAngleYaw);
            o->oPosZ += o->oForwardVel * coss(o->oMoveAngleYaw);
            sheet_out_of_the_picture();
            o->oFaceAngleRoll = 0x280 * sins((s16) (o->oTimer * 0x600));
            if (o->oDistanceToMario < 180.0f) { // close enough: no further into him
                o->oPosX = x;
                o->oPosZ = z;
            }
            // down from the plinth, then a hand's breadth above the floor; not through the walls of the gallery
            o->oPosY = approach_f32(o->oPosY, find_floor_height(o->oPosX, o->oHomeY + 60.0f, o->oPosZ) + 12.0f + 8.0f * sins((s16) (o->oTimer * 0x500)), 8.0f, 8.0f);
            if (o->oPosX < -560.0f || o->oPosX > 560.0f || o->oPosZ < -2350.0f || o->oPosZ > 2250.0f) {
                o->oPosX = x;
                o->oPosZ = z;
            }
            break;

        case SHEET_GONE: // back on its plinth when nobody is looking
            cur_obj_hide();
            cur_obj_become_intangible();
            if (o->oTimer > 150 && (gMarioCurrentRoom != o->oRoom || sheet_is_seen() == FALSE)) {
                o->oPosX = o->oHomeX;
                o->oPosY = o->oHomeY;
                o->oPosZ = o->oHomeZ;
                o->oFaceAngleYaw = o->oMoveAngleYaw = 0x4000;
                o->oFaceAngleRoll = 0;
                o->oForwardVel = 0.0f;
                cur_obj_unhide();
                cur_obj_become_tangible();
                o->oAction = SHEET_STILL;
            }
            break;
    }
}

// -- leaves out of a painting ----------------------------------------------------------------------------------------------------

#define oWingLeafSway OBJECT_FIELD_S32(0x1B)
#define oWingLeafRate OBJECT_FIELD_S32(0x1C)

void bhv_wing_leaves_loop(void) {
    if (gMarioCurrentRoom == o->oRoom && o->oTimer % 14 == 0 && count_objects_with_behavior(bhvWingLeaf) < 18) {
        struct Object *leaf = spawn_object(o, MODEL_WING_LEAF, bhvWingLeaf);
        f32 side = (random_float() - 0.5f) * 480.0f;

        leaf->oPosX += side * coss(o->oFaceAngleYaw);
        leaf->oPosY += (random_float() - 0.4f) * 420.0f;
        leaf->oPosZ -= side * sins(o->oFaceAngleYaw);
        leaf->oMoveAngleYaw = o->oFaceAngleYaw + (s16) ((random_float() - 0.5f) * 0x3000);
        leaf->oForwardVel = 7.0f + random_float() * 9.0f;
    }
}

void bhv_wing_leaf_init(void) {
    o->oWingLeafSway = random_u16();
    o->oWingLeafRate = 0x300 + (random_u16() & 0x3FF);
    o->oFaceAngleYaw = random_u16();
    cur_obj_scale(0.8f + 0.5f * random_float());
}

void bhv_wing_leaf_loop(void) {
    f32 floorY = find_floor_height(o->oPosX, o->oPosY + 50.0f, o->oPosZ);

    if (o->oPosY > floorY + 6.0f) {
        o->oWingLeafSway += o->oWingLeafRate;
        o->oForwardVel *= 0.992f;
        o->oPosX += o->oForwardVel * sins(o->oMoveAngleYaw) + 4.0f * sins(o->oWingLeafSway) * coss(o->oMoveAngleYaw);
        o->oPosZ += o->oForwardVel * coss(o->oMoveAngleYaw) - 4.0f * sins(o->oWingLeafSway) * sins(o->oMoveAngleYaw);
        o->oPosY += -2.6f + 1.8f * sins((s16) (o->oWingLeafSway * 2));
        o->oFaceAnglePitch = 0x2400 * sins(o->oWingLeafSway);
        o->oFaceAngleRoll = 0x3000 * coss(o->oWingLeafSway);
        o->oFaceAngleYaw += 0x120;
        o->oTimer = 0;
    } else {
        o->oPosY = floorY + 5.0f;
        o->oFaceAnglePitch = approach_s16_symmetric(o->oFaceAnglePitch, 0, 0x400);
        o->oFaceAngleRoll = approach_s16_symmetric(o->oFaceAngleRoll, 0, 0x400);
        if (o->oTimer > 120) {
            cur_obj_scale(o->header.gfx.scale[0] * 0.92f);
        }
        if (o->oTimer > 160) {
            obj_mark_for_deletion(o);
        }
    }
}

// -- things on hooks ---------------------------------------------------------------------------------------------------------------

#define oWingDangleSwing OBJECT_FIELD_F32(0x1B)
#define oWingDanglePhase OBJECT_FIELD_S32(0x1C)
static struct Object *sLampPool;

#define LAMP_ROPE 470.0f // from the hook to the bulb

void bhv_wing_dangle_init(void) {
    o->oWingDanglePhase = o->oPosX * 77.0f + o->oPosZ * 31.0f;
    o->oWingDangleSwing = PARAM_BB == 1 ? 0.0f : PARAM_AA * 0x40;
    if (PARAM_BB == 2) {
        sLampPool = spawn_object(o, MODEL_WING_LAMP_POOL, bhvWingLampPool);
        sLampPool->oRoom = o->oRoom;
    }
}

void bhv_wing_dangle_loop(void) {
    f32 rest = PARAM_BB == 1 ? 0x60 : PARAM_AA * 0x40;

    o->oWingDanglePhase += PARAM_BB == 1 ? 0x900 : 0x260;
    if (PARAM_BB == 1) {
        // pans: Mario's head sets them ringing
        f32 dx = gMarioObject->oPosX - o->oPosX;
        f32 dz = gMarioObject->oPosZ - o->oPosZ;
        f32 dy = o->oPosY - gMarioObject->oPosY;

        if (dx * dx + dz * dz < 90.0f * 90.0f && dy > 40.0f && dy < 450.0f && o->oTimer > 20) {
            o->oWingDangleSwing = PARAM_AA * 0x40;
            o->oWingDanglePhase = 0;
            o->oTimer = 0;
            cur_obj_play_sound_2(SOUND_ACTION_METAL_BONK);
        }
        o->oWingDangleSwing += (rest - o->oWingDangleSwing) * 0.018f;
    }
    o->oFaceAngleRoll = o->oWingDangleSwing * sins(o->oWingDanglePhase);
    if (PARAM_BB == 2 && sLampPool != NULL) {
        // the pool of light on the floor runs ahead of the lamp
        f32 out = 1.45f * LAMP_ROPE * sins(o->oFaceAngleRoll);

        o->oFaceAnglePitch = o->oWingDangleSwing * 0.4f * sins((s16) (o->oWingDanglePhase * 2));
        sLampPool->oPosX = o->oPosX + out;
        sLampPool->oPosZ = o->oPosZ - 1.45f * LAMP_ROPE * sins(o->oFaceAnglePitch);
        sLampPool->oPosY = find_floor_height(sLampPool->oPosX, o->oPosY - 300.0f, sLampPool->oPosZ) + 4.0f;
        if (o->oTimer % 108 == 0 && o->oDistanceToMario < 900.0f) {
            cur_obj_play_sound_2(SOUND_GENERAL_CLOSE_WOOD_DOOR);
        }
    }
}

// -- fire ------------------------------------------------------------------------------------------------------------------------------

void bhv_wing_flicker_loop(void) {
    f32 much = PARAM_AA * 0.01f;
    f32 t = o->oTimer + o->oPosX * 0.37f + o->oPosZ * 0.11f;
    f32 beat = 0.55f * sins((s16) (t * 0x0B40)) + 0.30f * sins((s16) (t * 0x1D70)) + 0.15f * (random_float() * 2.0f - 1.0f);

    o->header.gfx.scale[0] = o->header.gfx.scale[2] = 1.0f - 0.5f * much * beat;
    o->header.gfx.scale[1] = 1.0f + much * beat;
}

/** The light of the stove on the floor. Now and then a spark flies out between the bars. */
void bhv_wing_stove_loop(void) {
    bhv_wing_flicker_loop();
    if (gMarioCurrentRoom == o->oRoom && random_float() < 0.014f) {
        s32 i;

        for (i = 0; i < 3; i++) {
            struct Object *spark = spawn_object(o, MODEL_WING_SPARK, bhvWingSpark);

            spark->oPosX += (random_float() - 0.5f) * 150.0f;
            spark->oPosY += 70.0f + random_float() * 40.0f;
            spark->oVelX = (random_float() - 0.5f) * 5.0f;
            spark->oVelY = 6.0f + random_float() * 7.0f;
            spark->oVelZ = 4.0f + random_float() * 6.0f;
        }
        if (o->oDistanceToMario < 900.0f) {
            cur_obj_play_sound_2(SOUND_GENERAL_FLAME_OUT);
        }
    }
}

void bhv_wing_spark_loop(void) {
    f32 size = 1.0f - o->oTimer / 34.0f;

    o->oVelY -= 0.9f;
    o->oPosX += o->oVelX;
    o->oPosY += o->oVelY;
    o->oPosZ += o->oVelZ;
    if (o->oPosY < o->oHomeY + 4.0f) { // on the floor
        o->oPosY = o->oHomeY + 4.0f;
        o->oVelX = o->oVelY = o->oVelZ = 0.0f;
    }
    if (size <= 0.0f) {
        obj_mark_for_deletion(o);
    } else {
        cur_obj_scale(size * (0.8f + 0.4f * random_float()));
    }
}

// -- light under the doors ------------------------------------------------------------------------------------------------------------

#define oWingStepsWay OBJECT_FIELD_F32(0x1B)
#define oWingStepsYaw OBJECT_FIELD_S32(0x1C)

void bhv_wing_door_light_loop(void) {
    f32 breath = sins((s16) (o->oTimer * 0x140));

    o->header.gfx.scale[0] = 1.0f + 0.03f * breath;
    o->header.gfx.scale[2] = 0.96f + 0.09f * breath;
    if (gMarioCurrentRoom == o->oRoom && o->oDistanceToMario < 2600.0f && o->oTimer % 420 == 150) {
        struct Object *steps = spawn_object(o, MODEL_WING_FOOTSTEPS, bhvWingFootsteps);

        steps->oWingStepsWay = (o->oTimer / 420 & 1) ? 1.0f : -1.0f;
    }
}

/** Somebody small walks past on the other side, stops in the middle, and goes on. */
void bhv_wing_footsteps_loop(void) {
    f32 way, side;

    if (o->oTimer < 40) {
        way = -1.0f + o->oTimer / 40.0f;
    } else if (o->oTimer < 95) {
        way = 0.0f;
    } else {
        way = (o->oTimer - 95) / 40.0f;
    }
    if (way >= 1.0f) {
        obj_mark_for_deletion(o);
        return;
    }
    side = way * o->oWingStepsWay * 62.0f;
    o->oPosX = o->oHomeX + side * coss(o->oFaceAngleYaw);
    o->oPosZ = o->oHomeZ - side * sins(o->oFaceAngleYaw);
    // narrow at the edges, where the door frame hides it, and with a little spring in the step
    o->header.gfx.scale[0] = (1.0f - way * way) * (way == 0.0f ? 1.0f : 0.85f + 0.15f * sins((s16) (o->oTimer * 0x1800)));
    o->header.gfx.scale[2] = 1.0f - 0.25f * way * way;
}

// -- telescope --------------------------------------------------------------------------------------------------------------------------

#define SCOPE_AIM 0x0F38      // 21.4 degrees, see AIM in expansion/levels/castle/observatory.py
#define SCOPE_TOOTH 0x60      // what a tooth of the wheel turns the telescope by
#define SCOPE_TEETH 6         // to either side
#define WHEEL_TOOTH 0x0CCD    // a twentieth of a turn
#define SCOPE_PAUSE 48        // frames between two teeth
#define SCOPE_MOVE 10         // frames that one takes

#define oWingScopeTurned OBJECT_FIELD_S32(0x1B)
#define oWingScopeTooth OBJECT_FIELD_S32(0x1C)
#define oWingScopeWay OBJECT_FIELD_S32(0x1D)

void bhv_wing_telescope_init(void) {
    o->oFaceAngleYaw = SCOPE_AIM;
    o->oWingScopeWay = 1;
    spawn_object(o, MODEL_WING_SCOPE_WHEEL, bhvWingScopeWheel);
}

void bhv_wing_telescope_loop(void) {
    s32 step = o->oTimer % SCOPE_PAUSE;
    s32 before = o->oWingScopeTurned;

    if (step == 0 && o->oTimer != 0) {
        if (o->oWingScopeTooth * o->oWingScopeWay >= SCOPE_TEETH) {
            o->oWingScopeWay = -o->oWingScopeWay;
        }
        o->oWingScopeTooth += o->oWingScopeWay;
        if (gMarioCurrentRoom == o->oRoom) {
            cur_obj_play_sound_2(SOUND_GENERAL_BIG_CLOCK);
        }
    }
    o->oWingScopeTurned = o->oWingScopeTooth * SCOPE_MOVE;
    if (step < SCOPE_MOVE && o->oTimer >= SCOPE_PAUSE) {
        o->oWingScopeTurned -= o->oWingScopeWay * (SCOPE_MOVE - 1 - step);
    }
    o->oFaceAngleYaw = SCOPE_AIM + o->oWingScopeTurned * SCOPE_TOOTH / SCOPE_MOVE;
    o->oAngleVelYaw = (s16) (o->oFaceAngleYaw - (SCOPE_AIM + before * SCOPE_TOOTH / SCOPE_MOVE));
}

void bhv_wing_scope_wheel_loop(void) {
    struct Object *scope = o->parentObj;
    f32 s = sins(scope->oFaceAngleYaw);
    f32 c = coss(scope->oFaceAngleYaw);

    // beside the mount, 90 along the tube and 136 across
    o->oPosX = scope->oPosX + 90.0f * c + 136.0f * s;
    o->oPosY = scope->oPosY + 300.0f;
    o->oPosZ = scope->oPosZ - 90.0f * s + 136.0f * c;
    o->oFaceAngleYaw = scope->oFaceAngleYaw;
    o->oFaceAngleRoll = scope->oWingScopeTurned * WHEEL_TOOTH / SCOPE_MOVE;
}

// -- fountain -----------------------------------------------------------------------------------------------------------------------------

void bhv_wing_fountain_loop(void) {
    if (gMarioCurrentRoom != o->oRoom) {
        return;
    }
    cur_obj_play_sound_1(SOUND_ENV_WATERFALL1);
    if (o->oTimer % 5 == 0) { // ten streams come down 202 from the middle
        s16 where = random_u16() % 10 * 0x10000 / 10;
        struct Object *ring = spawn_object(o, MODEL_WING_WATER_RING, bhvWingRing);

        ring->oPosX += 202.0f * sins(where);
        ring->oPosY += random_float();
        ring->oPosZ += 202.0f * coss(where);
        obj_scale(ring, 0.2f);
    }
}

void bhv_wing_ring_loop(void) {
    f32 t = o->oTimer / 26.0f;

    cur_obj_scale(0.2f + 1.0f * t * (2.0f - t));
    if (o->oTimer >= 26) {
        obj_mark_for_deletion(o);
    }
}

// -- the picture at the end -------------------------------------------------------------------------------------------------------------------

void bhv_wing_hero_init(void) {
    struct Object *plaque = cur_obj_nearest_object_with_behavior(bhvMessagePanel);

    if (!castle_wing_all_stars()) {
        cur_obj_hide();
    } else if (plaque != NULL) {
        plaque->oBehParams2ndByte = DIALOG_244;
    }
}
