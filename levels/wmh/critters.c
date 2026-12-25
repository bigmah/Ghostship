// What lives and rolls in Windmill Hollow: the pumpkin with its lodger, crows, hay, wind and leaves. Scripts: behaviors.c.
#include "sm64.h"
#include "model_ids.h"
#include "dialog_ids.h"
#include "seq_ids.h"
#include "behavior_data.h"
#include "object_constants.h"
#include "object_fields.h"
#include "audio/external.h"
#include "engine/behavior_script.h"
#include "engine/math_util.h"
#include "engine/surface_collision.h"
#include "engine/surface_load.h"
#include "game/area.h"
#include "game/behavior_actions.h"
#include "game/camera.h"
#include "game/game_init.h"
#include "game/interaction.h"
#include "game/level_update.h"
#include "game/mario.h"
#include "game/mario_actions_cutscene.h"
#include "game/obj_behaviors.h"
#include "game/object_helpers.h"
#include "game/object_list_processor.h"
#include "game/spawn_sound.h"
#include "cc_objects.h"
#include "wmh_assets.h"
#include "wmh_models.h"
#include "wmh_objects.h"

#define o gCurrentObject

extern void obj_spawn_yellow_coins(struct Object *obj, s8 nCoins);

/* ---- small things that fly -------------------------------------------------------------------------------------------------------- */
void bhv_wmh_debris_loop(void) {
    f32 floor;

    o->oVelY -= 3.2f;
    o->oPosX += o->oForwardVel * sins(o->oMoveAngleYaw);
    o->oPosY += o->oVelY;
    o->oPosZ += o->oForwardVel * coss(o->oMoveAngleYaw);
    o->oFaceAnglePitch += o->oAngleVelPitch;
    o->oFaceAngleRoll += o->oAngleVelRoll;
    if (o->oTimer == 0) {
        o->oFloorHeight = find_floor_height(o->oPosX, o->oPosY + 200.0f, o->oPosZ);
    }
    floor = o->oFloorHeight;
    if (o->oVelY < 0.0f && o->oPosY < floor + 8.0f) {
        o->oPosY = floor + 8.0f;
        o->oVelY = -0.35f * o->oVelY;
        o->oForwardVel *= 0.6f;
        o->oAngleVelPitch *= 0.5f;
        o->oAngleVelRoll *= 0.5f;
    }
    if (o->oTimer > 50) {
        obj_scale(o, o->header.gfx.scale[0] * 0.85f);
    }
    if (o->oTimer > 66 || (o->oPosY < -5.0f && floor < -20.0f)) {
        obj_mark_for_deletion(o);
    }
}

#define oPhase OBJECT_FIELD_S32(0x1B)
#define oLife  OBJECT_FIELD_S32(0x1C)

/* A leaf that the wind carries: flutters along its way. */
void wmh_leaf_at(f32 x, f32 y, f32 z, s16 yaw, f32 speed, s32 life) {
    struct Object *leaf;

    if (gObjectCounter > 480) { // nothing important may be pushed out by leaves
        return;
    }
    leaf = spawn_object_abs_with_rot(o, 0, MODEL_WMH_LEAF, bhvWmhLeaf, x, y, z, random_u16(), random_u16(), 0);
    leaf->oMoveAngleYaw = yaw + (s16) (random_u16() % 0x1800) - 0xC00;
    leaf->oForwardVel = speed * (0.7f + 0.6f * random_float());
    leaf->oPhase = random_u16();
    leaf->oLife = life;
    obj_scale(leaf, 0.55f + 0.4f * random_float());
}

void bhv_wmh_leaf_loop(void) {
    s16 a = o->oPhase + o->oTimer * 0x500;

    o->oPosX += o->oForwardVel * sins(o->oMoveAngleYaw) + 5.0f * coss(a);
    o->oPosZ += o->oForwardVel * coss(o->oMoveAngleYaw) - 5.0f * sins(a);
    o->oPosY += -3.2f + 4.0f * sins(a);
    o->oFaceAnglePitch = 0x2400 * sins(a);
    o->oFaceAngleRoll = 0x2400 * coss(a);
    o->oFaceAngleYaw += 0x280;
    if (o->oTimer > o->oLife) {
        obj_scale(o, o->header.gfx.scale[0] * 0.8f);
        if (o->oTimer > o->oLife + 10) {
            obj_mark_for_deletion(o);
        }
    }
}

/* Autumn: now and then a leaf sails through the picture. */
void bhv_wmh_leaf_fall_loop(void) {
    if (o->oTimer % 11 == 0) {
        s16 a = gCamera->yaw + 0x8000 + (s16) (random_u16() % 0x6000) - 0x3000; // in front of the camera
        f32 r = 300.0f + 1500.0f * random_float();
        wmh_leaf_at(gMarioState->pos[0] + r * sins(a), gMarioState->pos[1] + 300.0f + 500.0f * random_float(), gMarioState->pos[2] + r * coss(a), 0x4000, 9.0f, 110);
    }
}

/* ---- wind -------------------------------------------------------------------------------------------------------------------------- *
 * Gusts along the object's yaw, in a cylinder. Leaves and the sound come a moment before the push.                                      */
#define GUST_CALM 95
#define GUST_WARN 28
#define GUST_BLOW 80

void bhv_wmh_wind_loop(void) {
    f32 radius = 50.0f * o->oBehParams2ndByte;
    s32 t = o->oTimer;
    struct MarioState *m = gMarioState;
    s32 inside = lateral_dist_between_objects(o, gMarioObject) < radius && absf(m->pos[1] - o->oPosY) < 700.0f;

    if (o->oDistanceToMario > radius + 2500.0f) {
        o->oTimer = 0;
        return;
    }
    if (t < GUST_CALM) {
        return;
    }
    if (t % 3 == 0) { // from the side it comes from
        f32 side = 2.0f * radius * (random_float() - 0.5f);
        wmh_leaf_at(o->oPosX - radius * sins(o->oFaceAngleYaw) + side * coss(o->oFaceAngleYaw), o->oPosY + 60.0f + 280.0f * random_float(),
                    o->oPosZ - radius * coss(o->oFaceAngleYaw) - side * sins(o->oFaceAngleYaw), o->oFaceAngleYaw, 38.0f, (s32) (2.0f * radius / 38.0f));
    }
    cur_obj_play_sound_1(SOUND_AIR_HOWLING_WIND);
    if (t > GUST_CALM + GUST_WARN && inside && !(m->action & (ACT_FLAG_INTANGIBLE | ACT_FLAG_ON_POLE)) && !(gTimeStopState & TIME_STOP_ACTIVE)) {
        f32 p = sins((t - GUST_CALM - GUST_WARN) * 0x8000 / GUST_BLOW);
        f32 push = p * ((m->action & ACT_FLAG_AIR) ? 7.0f : 4.2f);
        m->pos[0] += push * sins(o->oFaceAngleYaw);
        m->pos[2] += push * coss(o->oFaceAngleYaw);
    }
    if (t > GUST_CALM + GUST_WARN + GUST_BLOW) {
        o->oTimer = 0;
    }
}

/* ---- crows -------------------------------------------------------------------------------------------------------------------------- */
enum { CROW_SIT, CROW_FLY, CROW_AWAY };

void bhv_wmh_crow_loop(void) {
    s32 flap;

    switch (o->oAction) {
        case CROW_SIT:
            obj_copy_pos(o, o); // stays
            cur_obj_set_model(MODEL_WMH_CROW_DOWN);
            // looks at Mario, in jerks, and bobs
            if (o->oTimer % 22 == 0) {
                o->oFaceAngleYaw = o->oAngleToMario + (s16) (random_u16() % 0x3000) - 0x1800;
            }
            o->oFaceAnglePitch = (o->oTimer % 60) < 12 ? 0x1200 * sins((o->oTimer % 60) * 0xAAA) : 0;
            if (o->oDistanceToMario < 700.0f) {
                o->oAction = CROW_FLY;
                o->oVelY = 16.0f;
                o->oForwardVel = 10.0f;
                o->oMoveAngleYaw = o->oAngleToMario + 0x8000;
                cur_obj_play_sound_2(SOUND_GENERAL_BIRDS_FLY_AWAY);
                if (!(o->oBehParams & 0xFF00) && o->oBehParams2ndByte) { // it had collected something shiny
                    obj_spawn_yellow_coins(o, o->oBehParams2ndByte);
                    set_object_respawn_info_bits(o, 1);
                    o->oBehParams |= 0x100;
                }
            }
            break;

        case CROW_FLY:
            flap = (o->oTimer / 3) & 1;
            cur_obj_set_model(flap ? MODEL_WMH_CROW_UP : MODEL_WMH_CROW_DOWN);
            o->oVelY = (flap ? 6.0f : 15.0f) + (o->oTimer < 20 ? 6.0f : 0.0f);
            o->oForwardVel = MIN(o->oForwardVel + 1.0f, 34.0f);
            o->oMoveAngleYaw += 0x120;
            o->oFaceAngleYaw = o->oMoveAngleYaw;
            o->oFaceAnglePitch = -0x800;
            o->oFaceAngleRoll = 0xA00;
            o->oPosX += o->oForwardVel * sins(o->oMoveAngleYaw);
            o->oPosY += o->oVelY;
            o->oPosZ += o->oForwardVel * coss(o->oMoveAngleYaw);
            if (o->oTimer % 25 == 5) {
                cur_obj_play_sound_2(SOUND_OBJ_KLEPTO1);
            }
            if (o->oTimer > 130) {
                o->oAction = CROW_AWAY;
                cur_obj_hide();
            }
            break;

        case CROW_AWAY: // comes back when nobody is looking
            o->oPosX = o->oHomeX;
            o->oPosY = o->oHomeY;
            o->oPosZ = o->oHomeZ;
            o->oFaceAnglePitch = o->oFaceAngleRoll = 0;
            if (o->oTimer > 300 && dist_between_objects(o, gMarioObject) > 2600.0f) {
                cur_obj_unhide();
                o->oAction = CROW_SIT;
            }
            break;
    }
}

/* ---- hay --------------------------------------------------------------------------------------------------------------------------- */
static void straw_bursts(s32 n, f32 up) {
    while (n-- > 0) {
        wmh_throw(MODEL_WMH_STRAW, o->oPosX + 160.0f * (random_float() - 0.5f), o->oPosY + up * random_float(), o->oPosZ + 160.0f * (random_float() - 0.5f), 9.0f, 22.0f, 1.0f);
    }
}

/* Bales come loose from the cart at the top of the yard road, one after the other. The road does the rest. */
static const s16 sRoad[][2] = { { 1600, 5520 }, { 2150, 5260 }, { 2700, 5000 }, { 3100, 4740 }, { 3450, 4400 }, { 3640, 3700 }, { 3560, 2950 }, { 3560, 2450 } };
#define ROLL_RADIUS 105.0f

void bhv_wmh_bale_cart_loop(void) {
    s32 near = gMarioState->pos[0] > 900.0f && gMarioState->pos[0] < 4500.0f && gMarioState->pos[2] > 1900.0f && gMarioState->pos[2] < 6400.0f;

    if (!near) {
        o->oTimer = 60;
    } else if (o->oTimer >= 110) {
        struct Object *bale = spawn_object(o, MODEL_WMH_HAY_BALE, bhvWmhRollingBale);
        obj_scale(bale, ROLL_RADIUS / 190.0f);
        bale->oPosX = sRoad[0][0];
        bale->oPosZ = sRoad[0][1];
        bale->oPosY = find_floor_height(bale->oPosX, 1200.0f, bale->oPosZ) + ROLL_RADIUS;
        o->oTimer = 0;
    }
}

#define oWay  OBJECT_FIELD_S32(0x1B)
#define oSpin OBJECT_FIELD_F32(0x1C)

static struct ObjectHitbox sBaleHitbox = {
    /* interactType:      */ INTERACT_DAMAGE,
    /* downOffset:        */ 100,
    /* damageOrCoinValue: */ 2,
    /* health:            */ 1,
    /* numLootCoins:      */ 0,
    /* radius:            */ 95,
    /* height:            */ 160,
    /* hurtboxRadius:     */ 0,
    /* hurtboxHeight:     */ 0,
};

void bhv_wmh_rolling_bale_loop(void) {
    f32 floor, tx, tz;
    s32 n = sizeof(sRoad) / sizeof(sRoad[0]);

    if (o->oTimer == 0) {
        o->oWay = 1;
        o->oForwardVel = 0.0f;
        cur_obj_play_sound_2(SOUND_GENERAL_BOX_LANDING);
        straw_bursts(4, 100.0f);
    }
    tx = sRoad[o->oWay][0];
    tz = sRoad[o->oWay][1];
    o->oMoveAngleYaw = approach_s16_symmetric(o->oMoveAngleYaw, atan2s(tz - o->oPosZ, tx - o->oPosX), o->oTimer == 0 ? 0x7FFF : 0x300);
    if (sqr(tx - o->oPosX) + sqr(tz - o->oPosZ) < sqr(170.0f)) {
        o->oWay++;
    }
    o->oForwardVel = MIN(o->oForwardVel + 0.35f, 23.0f);
    o->oPosX += o->oForwardVel * sins(o->oMoveAngleYaw);
    o->oPosZ += o->oForwardVel * coss(o->oMoveAngleYaw);
    floor = find_floor_height(o->oPosX, o->oPosY + 100.0f, o->oPosZ) + ROLL_RADIUS;
    o->oVelY -= 3.0f;
    o->oPosY += o->oVelY;
    if (o->oPosY < floor) {
        if (o->oVelY < -14.0f) {
            cur_obj_play_sound_2(SOUND_GENERAL_BOX_LANDING_2);
        }
        o->oPosY = floor;
        o->oVelY = o->oTimer % 40 == 20 ? 13.0f : 0.0f; // a stone in the road
    }
    o->oSpin += o->oForwardVel / ROLL_RADIUS * (0x8000 / 3.14159f);
    o->oFaceAngleYaw = o->oMoveAngleYaw;
    o->oFaceAnglePitch = (s16) (s32) o->oSpin;
    cur_obj_play_sound_1(SOUND_AIR_ROUGH_SLIDE);
    if (o->oTimer % 9 == 0) {
        wmh_throw(MODEL_WMH_STRAW, o->oPosX, o->oPosY - 60.0f, o->oPosZ, 5.0f, 14.0f, 0.8f);
    }

    obj_set_hitbox(o, &sBaleHitbox);
    if ((o->oInteractStatus & INT_STATUS_INTERACTED) || o->oWay >= n || o->oTimer > 500) {
        cur_obj_play_sound_2(SOUND_GENERAL_BREAK_BOX);
        straw_bursts(14, 150.0f);
        spawn_mist_particles();
        if (o->oWay >= n) {
            obj_spawn_yellow_coins(o, 1);
        }
        obj_mark_for_deletion(o);
    }
    o->oInteractStatus = 0;
}

/* A bale to play with. Mario pushes it from the side; on top he drives it by standing off its middle. Its axis is its local x, it rolls
 * along its local z, never further than the second parameter byte (times 50) from where it was. */
#define oRollVel OBJECT_FIELD_F32(0x1B)
#define oRolled  OBJECT_FIELD_F32(0x1C)

void bhv_wmh_hay_bale_loop(void) {
    struct MarioState *m = gMarioState;
    f32 s = sins(o->oMoveAngleYaw), c = coss(o->oMoveAngleYaw);
    f32 dx = m->pos[0] - o->oPosX, dz = m->pos[2] - o->oPosZ;
    f32 along = dx * s + dz * c, across = dx * c - dz * s;
    f32 reach = 50.0f * o->oBehParams2ndByte;
    f32 next;

    if (o->oTimer == 0) {
        o->oPosY = o->oHomeY = find_floor_height(o->oPosX, o->oPosY + 200.0f, o->oPosZ) + 180.0f;
        o->oMoveAngleYaw = o->oFaceAngleYaw;
    }
    if (gMarioObject->platform == o) { // on top: it rolls to where he stands
        o->oRollVel += CLAMP(along / 90.0f, -1.0f, 1.0f) * 0.9f;
    } else if ((m->action & ACT_FLAG_MOVING) && m->forwardVel > 4.0f && absf(across) < 190.0f && absf(along) < 285.0f && absf(m->pos[1] - (o->oPosY - 180.0f)) < 120.0f
               && coss(m->faceAngle[1] - o->oMoveAngleYaw) * along < 0.0f && absf(coss(m->faceAngle[1] - o->oMoveAngleYaw)) > 0.6f) {
        o->oRollVel += along < 0.0f ? 1.3f : -1.3f;
    }
    o->oRollVel = CLAMP(o->oRollVel * 0.94f, -13.0f, 13.0f);
    if (absf(o->oRollVel) < 0.25f) {
        o->oRollVel = 0.0f;
    }
    next = o->oRolled + o->oRollVel;
    if (absf(next) > reach) { // bumps against something in the stubble
        if (absf(o->oRollVel) > 4.0f) {
            cur_obj_play_sound_2(SOUND_GENERAL_BOX_LANDING_2);
            straw_bursts(5, 100.0f);
        }
        o->oRollVel *= -0.5f;
        next = CLAMP(next, -reach, reach);
    }
    o->oRolled = next;
    {
        f32 x = o->oHomeX + next * s, z = o->oHomeZ + next * c;
        wmh_place(x, find_floor_height(x, o->oPosY + 100.0f, z) + 180.0f, z);
    }
    if (o->oRollVel != 0.0f) {
        cur_obj_play_sound_1(SOUND_ENV_SLIDING);
        if (absf(o->oRollVel) > 5.0f && o->oTimer % 10 == 0) {
            wmh_throw(MODEL_WMH_STRAW, o->oPosX, o->oPosY - 150.0f, o->oPosZ, 4.0f, 12.0f, 0.8f);
        }
    }

    // the collision stays as it is, only the picture turns: so nobody is thrown about by the corners
    o->oFaceAnglePitch = 0;
    o->oCollisionDistance = 1200.0f;
    o->collisionData = (void *) wmh_hay_bale_collision;
    load_object_collision_model();
    o->oFaceAnglePitch = (s16) (s32) (o->oRolled / 190.0f * (0x8000 / 3.14159f));
    if (o->header.gfx.throwMatrix != NULL) {
        obj_build_transform_from_pos_and_angle(o, O_POS_INDEX, O_FACE_ANGLE_INDEX);
    }
}

/* ---- the pumpkin with the lodger -------------------------------------------------------------------------------------------------- *
 * In the first acts it only grumbles. In the fifth it bursts when Mario comes into the patch and lets the Wiggler out. This object speaks
 * for him, because his own words are about a flooded cave, and because his own camera ends up in the wall. Afterwards the shell stays.   */
enum { PUMPKIN_STILL, PUMPKIN_SHAKE, PUMPKIN_BURST, PUMPKIN_TALK, PUMPKIN_FIGHT, PUMPKIN_SHELL };
#define oLodger  OBJECT_FIELD_OBJ(0x1B)
#define oWait    OBJECT_FIELD_S32(0x1C)
#define PATCH_X -5150.0f
#define PATCH_Z 330.0f

static void pumpkin_wobble(f32 k) {
    f32 a = k * sins(o->oTimer * 0x2800);
    obj_scale_xyz(o, 1.0f + 0.05f * a, 1.0f - 0.07f * a, 1.0f + 0.05f * a);
    o->oFaceAngleRoll = 0x380 * k * sins(o->oTimer * 0x1C00);
}

static void pumpkin_chunks(s32 n) {
    while (n-- > 0) {
        wmh_throw(MODEL_WMH_CHUNK, o->oPosX + 300.0f * (random_float() - 0.5f), o->oPosY + 120.0f + 200.0f * random_float(), o->oPosZ + 300.0f * (random_float() - 0.5f), 24.0f, 46.0f, 1.0f);
    }
}

static void pumpkin_solid(const Collision *shape) {
    o->oCollisionDistance = 1600.0f;
    o->collisionData = (void *) shape;
    load_object_collision_model();
}

/* Behind Mario and above him, with the Wiggler's head in the middle. */
static void talk_camera(struct Object *w) {
    f32 *p = gMarioState->pos;
    f32 dx = p[0] - w->oPosX, dz = p[2] - w->oPosZ, l = sqrtf(dx * dx + dz * dz) + 1.0f;

    cc_camera_hold(p[0] + 450.0f * dx / l + 130.0f * dz / l, p[1] + 260.0f, p[2] + 450.0f * dz / l - 130.0f * dx / l, w->oPosX, w->oPosY + 130.0f, w->oPosZ, 30);
}

/* The whole patch, from its south-western corner. It follows Mario only a little and slowly, so that one sees both of them. */
static void arena_camera(void) {
    f32 fx = PATCH_X + 0.6f * (gMarioState->pos[0] - PATCH_X), fz = PATCH_Z + 0.6f * (gMarioState->pos[2] - PATCH_Z);

    cc_camera_hold(fx - 960.0f, o->oPosY + 850.0f, fz + 1150.0f, fx, o->oPosY + 110.0f, fz, 30);
}

/* Both of them from the side on which the patch is wide, so that no wall and no pumpkin gets in between. */
static void hurt_camera(struct Object *w) {
    f32 *p = gMarioState->pos;
    f32 mx = (p[0] + w->oPosX) * 0.5f, mz = (p[2] + w->oPosZ) * 0.5f;
    f32 cx = PATCH_X - 100.0f - mx, cz = PATCH_Z + 150.0f - mz, l = sqrtf(cx * cx + cz * cz) + 1.0f;
    f32 sx = -(w->oPosZ - p[2]), sz = w->oPosX - p[0], k = sqrtf(sx * sx + sz * sz) + 1.0f;

    if (sx * cx + sz * cz < 0.0f) {
        k = -k;
    }
    cx = 0.45f * cx / l + 0.55f * sx / k;
    cz = 0.45f * cz / l + 0.55f * sz / k;
    l = sqrtf(cx * cx + cz * cz) + 0.01f;
    cc_camera_hold(mx + 690.0f * cx / l, o->oPosY + 400.0f, mz + 690.0f * cz / l, mx, o->oPosY + 135.0f, mz, 24);
}

/* After each of the three hits he says something. What he does then is as in wiggler_act_jumped_on(). */
static void lodger_hurt(struct Object *w) {
    static const s16 words[3] = { DIALOG_152, DIALOG_168, DIALOG_199 };

    w->oTimer = 0; // keeps him from speaking himself
    if (w->header.gfx.scale[1] < 4.0f || w->oHealth < 2 || w->oHealth > 4) {
        o->oWait = 0;
        return;
    }
    if (++o->oWait < 22) {
        return;
    }
    hurt_camera(w);
    if (o->oWait == 22) {
        cur_obj_play_sound_2(SOUND_OBJ_WIGGLER_TALK);
    }
    if (cur_obj_update_dialog(MARIO_DIALOG_LOOK_UP, DIALOG_FLAG_TEXT_DEFAULT, words[w->oHealth - 2], 0)) {
        o->oWait = 0;
        if (--w->oHealth == 1) {
            w->oAction = WIGGLER_ACT_SHRINK;
            w->oIntangibleTimer = -1;
        } else {
            w->oAction = WIGGLER_ACT_WALK;
            w->oMoveAngleYaw = w->oFaceAngleYaw;
            if (w->oHealth == 2) {
                play_sound(SOUND_OBJ_WIGGLER_JUMP, w->header.gfx.cameraToObject);
                w->oForwardVel = 10.0f;
                w->oVelY = 70.0f;
            }
        }
    }
}

static void lodger_leaves(void) {
    struct Object *body;

    while ((body = cur_obj_nearest_object_with_behavior(bhvWigglerBody)) != NULL) {
        obj_mark_for_deletion(body);
    }
    obj_mark_for_deletion(o->oLodger);
    o->oLodger = NULL;
}

void bhv_wmh_pumpkin_loop(void) {
    s32 kind = o->oBehParams2ndByte;
    s32 mario_near = absf(gMarioState->pos[0] - PATCH_X) < 1350.0f && absf(gMarioState->pos[2] - PATCH_Z) < 1250.0f && gMarioState->pos[1] < 700.0f;
    f32 dx = PATCH_X - o->oPosX, dz = PATCH_Z - o->oPosZ;
    struct Object *w = o->oLodger;

    switch (o->oAction) {
        case PUMPKIN_STILL:
            if (o->oTimer == 0 && o->oSubAction == 0) {
                o->oSubAction = 1;
                o->oWait = 60;
                if (kind == 2) {
                    o->oAction = PUMPKIN_SHELL;
                    cur_obj_set_model(MODEL_WMH_SHELL);
                    return;
                }
            }
            // it munches now and then; a ground pound upsets it
            if (o->oWait > 0) {
                o->oWait--;
            } else if (o->oWait == 0 && o->oDistanceToMario < 3000.0f) {
                o->oWait = -40;
                o->oTimer = 1;
            }
            if (gMarioObject->platform == o && gMarioState->action == ACT_GROUND_POUND_LAND && o->oWait > -30) {
                o->oWait = -60;
                pumpkin_chunks(3);
            }
            if (o->oWait < 0) {
                o->oWait++;
                pumpkin_wobble(-o->oWait / 40.0f);
                if (o->oWait % 13 == 0) {
                    cur_obj_play_sound_2(SOUND_OBJ_MAD_PIANO_CHOMPING);
                }
                if (o->oWait == 0) {
                    o->oWait = 70 + random_u16() % 90;
                    obj_scale(o, 1.0f);
                    o->oFaceAngleRoll = 0;
                }
            }
            if (kind == 1 && mario_near && !(gMarioState->action & (ACT_FLAG_AIR | ACT_FLAG_INTANGIBLE))) {
                o->oAction = PUMPKIN_SHAKE;
                enable_time_stop_including_mario();
            }
            pumpkin_solid(wmh_big_pumpkin_collision);
            break;

        case PUMPKIN_SHAKE:
            cc_camera_hold(o->oPosX - 520.0f, o->oPosY + 470.0f, o->oPosZ + 1400.0f, o->oPosX, o->oPosY + 220.0f, o->oPosZ, 0);
            pumpkin_wobble(0.4f + o->oTimer / 45.0f);
            if (o->oTimer % 12 == 4) {
                play_sound(SOUND_OBJ_MAD_PIANO_CHOMPING, gGlobalSoundSource);
            }
            if (o->oTimer > 62) {
                o->oAction = PUMPKIN_BURST;
                disable_time_stop_including_mario();
                obj_scale(o, 1.0f);
                o->oFaceAngleRoll = 0;
                cur_obj_set_model(MODEL_WMH_SHELL);
                pumpkin_chunks(18);
                spawn_mist_particles_variable(0, 100, 46.0f);
                play_sound(SOUND_GENERAL_WALL_EXPLOSION, gGlobalSoundSource);
                set_environmental_camera_shake(SHAKE_ENV_EXPLOSION);
                w = o->oLodger = spawn_object(o, MODEL_WIGGLER_HEAD, bhvWigglerHead);
                w->oBehParams = o->oBehParams & 0xFF000000;
                w->oFaceAngleYaw = w->oMoveAngleYaw = atan2s(dz, dx);
                w->oFaceAnglePitch = w->oFaceAngleRoll = 0;
            }
            break;

        case PUMPKIN_BURST: // it climbs out
            w->oWigglerTextStatus = WIGGLER_TEXT_STATUS_COMPLETED_DIALOG;
            w->oWigglerTargetYaw = atan2s(dz, dx);
            w->oWigglerTimeUntilRandomTurn = 2;
            if (o->oTimer < 55) {
                cc_camera_hold(o->oPosX - 520.0f, o->oPosY + 470.0f, o->oPosZ + 1400.0f, o->oPosX - 120.0f, o->oPosY + 180.0f, o->oPosZ + 100.0f, 0);
            } else if (o->oTimer > 58 && !(gMarioState->action & ACT_FLAG_AIR)) {
                o->oAction = PUMPKIN_TALK;
            }
            break;

        case PUMPKIN_TALK:
            w->oWigglerTextStatus = WIGGLER_TEXT_STATUS_COMPLETED_DIALOG;
            if (o->oTimer == 0) {
                cur_obj_play_sound_2(SOUND_OBJ_WIGGLER_TALK);
            }
            talk_camera(w);
            if (cur_obj_update_dialog(MARIO_DIALOG_LOOK_UP, DIALOG_FLAG_TEXT_DEFAULT, DIALOG_202, 0)) {
                o->oAction = PUMPKIN_FIGHT;
            }
            break;

        case PUMPKIN_FIGHT:
            // its home is the middle of the patch
            w->oHomeX = PATCH_X;
            w->oHomeZ = PATCH_Z;
            if (absf(gMarioState->pos[0] - PATCH_X) < 1500.0f && absf(gMarioState->pos[2] - PATCH_Z) < 1420.0f) {
                arena_camera();
            }
            if (w->oAction == WIGGLER_ACT_JUMPED_ON) {
                lodger_hurt(w);
            }
            if (w->oAction == WIGGLER_ACT_FALL_THROUGH_FLOOR) {
                // at home it would fall back into its cave; here it is gone in a puff
                if (w->oTimer > 30) {
                    spawn_object(w, MODEL_MIST, bhvWhitePuff1);
                }
                if (w->oTimer > 36) {
                    stop_background_music(SEQUENCE_ARGS(4, SEQ_EVENT_BOSS));
                    lodger_leaves();
                    o->oAction = PUMPKIN_SHELL;
                }
            }
            if (dist_between_objects(o, w) > 700.0f) {
                pumpkin_solid(wmh_shell_collision);
            }
            break;

        case PUMPKIN_SHELL:
            pumpkin_solid(wmh_shell_collision);
            break;
    }
}
