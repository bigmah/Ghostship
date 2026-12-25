// The enemies that live only in course 16: dust bunnies under the bed and clockwork soldiers on the castle.
#include <libultraship.h>
#include "sm64.h"
#include "types.h"
#include "audio/external.h"
#include "behavior_data.h"
#include "engine/behavior_script.h"
#include "engine/math_util.h"
#include "engine/surface_collision.h"
#include "game/interaction.h"
#include "game/level_update.h"
#include "game/obj_behaviors_2.h"
#include "game/object_helpers.h"
#include "game/object_list_processor.h"
#include "game/spawn_sound.h"
#include "model_ids.h"
#include "object_constants.h"
#include "object_fields.h"
#include "cc_objects.h"
#include "objects.h"

#define o gCurrentObject
#define DEG(a) ((s16) ((a) * (65536.0f / 360.0f)))

#define oTbtA OBJECT_FIELD_F32(0x1D)
#define oTbtB OBJECT_FIELD_F32(0x1E)
#define oTbtReady OBJECT_FIELD_S32(0x1F)
#define oTbtN OBJECT_FIELD_S32(0x20)

extern s32 obj_handle_attacks(struct ObjectHitbox *hitbox, s32 attackedMarioAction, u8 *attackHandlers);
extern s32 obj_update_standard_actions(f32 scale);

static u8 sAttackHandlers[] = {
    /* ATTACK_PUNCH:                 */ ATTACK_HANDLER_KNOCKBACK,
    /* ATTACK_KICK_OR_TRIP:          */ ATTACK_HANDLER_KNOCKBACK,
    /* ATTACK_FROM_ABOVE:            */ ATTACK_HANDLER_SQUISHED,
    /* ATTACK_GROUND_POUND_OR_TWIRL: */ ATTACK_HANDLER_SQUISHED,
    /* ATTACK_FAST_ATTACK:           */ ATTACK_HANDLER_KNOCKBACK,
    /* ATTACK_FROM_BELOW:            */ ATTACK_HANDLER_KNOCKBACK,
};

static f32 home_distance(void) {
    f32 dx = o->oHomeX - o->oPosX, dz = o->oHomeZ - o->oPosZ;

    return sqrtf(dx * dx + dz * dz);
}

static s16 home_angle(void) {
    return atan2s(o->oHomeZ - o->oPosZ, o->oHomeX - o->oPosX);
}

// -- dust bunnies ------------------------------------------------------------------------------------------------
// Sit still in the dark, eyes wide open, until Mario comes near. Then they come hopping, all of them.
static struct ObjectHitbox sDustBunnyHitbox = {
    /* interactType:      */ INTERACT_BOUNCE_TOP,
    /* downOffset:        */ 0,
    /* damageOrCoinValue: */ 1,
    /* health:            */ 0,
    /* numLootCoins:      */ 1,
    /* radius:            */ 78,
    /* height:            */ 110,
    /* hurtboxRadius:     */ 56,
    /* hurtboxHeight:     */ 96,
};

enum { DUST_SITS, DUST_JUMPS_UP, DUST_HOPS, DUST_FLEES };

/** Sets width and height so that the volume stays about the same. */
static void squash(f32 size, f32 h) {
    f32 w = size * (1.5f - 0.5f * h);

    obj_scale_xyz(o, w, size * h, w);
}

void bhv_tbt_dust_bunny_loop(void) {
    f32 near = 950.0f, h;
    s16 target = o->oAngleToMario;
    s32 t;

    if (!o->oTbtReady) {
        o->oTbtReady = TRUE;
        o->oTbtA = 0.85f + 0.12f * (o->oBehParams2ndByte % 4);
        o->oHealth = 0;
        o->oTbtN = random_u16() % 60;
    }
    cur_obj_update_floor_and_walls();
    if (!obj_update_standard_actions(o->oTbtA)) {
        return;
    }
    switch (o->oAction) {
        case DUST_SITS:  // breathes, looks round now and then
            o->oForwardVel = 0.0f;
            squash(o->oTbtA, 1.0f + 0.05f * sins((o->oTimer + o->oTbtN) * 0x500));
            if ((o->oTimer + o->oTbtN) % 90 < 14) {
                cur_obj_rotate_yaw_toward(o->oAngleToMario, 0x300);
            }
            if (o->oDistanceToMario < near && absf(gMarioState->pos[1] - o->oPosY) < 300.0f && home_distance() < 1500.0f) {
                o->oAction = DUST_JUMPS_UP;
                o->oVelY = 26.0f;
                cur_obj_play_sound_2(SOUND_OBJ_GOOMBA_ALERT);
            }
            break;

        case DUST_JUMPS_UP:  // startled
            cur_obj_rotate_yaw_toward(o->oAngleToMario, 0x1000);
            squash(o->oTbtA, 1.0f + 0.012f * o->oVelY);
            if (o->oTimer > 5 && (o->oMoveFlags & OBJ_MOVE_MASK_ON_GROUND)) {
                o->oAction = DUST_HOPS;
            }
            break;

        case DUST_HOPS:
        case DUST_FLEES:
            t = o->oTimer % 26;
            if (o->oAction == DUST_FLEES) {
                target = o->oAngleToMario + 0x8000;
            }
            if (home_distance() > 1700.0f || o->oDistanceToMario > 1700.0f) {
                target = home_angle();
                if (home_distance() < 150.0f && t < 7) {
                    o->oAction = DUST_SITS;
                    break;
                }
            }
            if (t < 7) {  // crouches
                o->oForwardVel = 0.0f;
                cur_obj_rotate_yaw_toward(target, 0x900);
                h = 1.0f - 0.05f * t;
            } else if (t == 7) {
                o->oVelY = 21.0f;
                o->oForwardVel = 19.0f;
                h = 1.0f;
                cur_obj_play_sound_2(SOUND_OBJ_GOOMBA_WALK);
            } else if (o->oMoveFlags & OBJ_MOVE_MASK_ON_GROUND) {
                o->oForwardVel = 0.0f;
                h = t < 23 ? 0.75f : 0.95f;
            } else {
                h = 1.0f + 0.014f * absf(o->oVelY);
            }
            squash(o->oTbtA, h);
            if (o->oAction == DUST_FLEES && o->oTimer > 70) {
                o->oAction = DUST_HOPS;
            }
            break;
    }
    if (obj_handle_attacks(&sDustBunnyHitbox, DUST_FLEES, sAttackHandlers) != 0) {
        cur_obj_play_sound_2(SOUND_OBJ_ENEMY_DEATH_HIGH);
    }
    cur_obj_move_standard(-78);
}

// -- clockwork soldiers ------------------------------------------------------------------------------------------
// March to and fro. When one sees Mario he stands to attention, charges, and has to be wound up again. Byte 2: half of the beat in 100 units.
static struct ObjectHitbox sSoldierHitbox = {
    /* interactType:      */ INTERACT_BOUNCE_TOP,
    /* downOffset:        */ 0,
    /* damageOrCoinValue: */ 1,
    /* health:            */ 0,
    /* numLootCoins:      */ 3,
    /* radius:            */ 80,
    /* height:            */ 260,
    /* hurtboxRadius:     */ 62,
    /* hurtboxHeight:     */ 230,
};

#define SOLDIER_SCALE 0.8f

enum { SOLDIER_MARCHES, SOLDIER_TURNS, SOLDIER_SALUTES, SOLDIER_CHARGES, SOLDIER_RUNS_DOWN };

#define SOLDIER_LEASH 520.0f    // so far he leaves his beat to charge: the one before the gate must not come up to the station

/** How far a place is from the soldier's beat, a line through his home. */
static f32 off_beat(f32 x, f32 z, f32 beat) {
    f32 dx = x - o->oHomeX, dz = z - o->oHomeZ, sn = sins(o->oTbtN), cs = coss(o->oTbtN);
    f32 along = absf(dx * sn + dz * cs) - beat;

    return max(absf(dx * cs - dz * sn), along);
}

void bhv_tbt_soldier_loop(void) {
    f32 beat = 100.0f * o->oBehParams2ndByte, wind = 0.0f;

    if (!o->oTbtReady) {
        struct Object *key = spawn_object(o, MODEL_TBT_WINDUP_KEY, bhvTbtWindupKey);

        if (key != NULL) {
            key->parentObj = o;
        }
        o->oTbtReady = TRUE;
        o->oTbtN = o->oMoveAngleYaw;  // the way he marches
        o->oHealth = 0;
        cur_obj_scale(SOLDIER_SCALE);
    }
    cur_obj_update_floor_and_walls();
    o->oFlags |= OBJ_FLAG_SET_FACE_YAW_TO_MOVE_YAW;
    if (!obj_update_standard_actions(SOLDIER_SCALE)) {
        o->oFaceAngleRoll = 0;
        return;
    }
    switch (o->oAction) {
        case SOLDIER_MARCHES:
            wind = 1.0f;
            o->oForwardVel = 7.0f;
            {
                f32 along = (o->oPosX - o->oHomeX) * sins(o->oTbtN) + (o->oPosZ - o->oHomeZ) * coss(o->oTbtN);
                f32 dx = o->oHomeX + beat * sins(o->oTbtN) - o->oPosX, dz = o->oHomeZ + beat * coss(o->oTbtN) - o->oPosZ;

                // towards the end of the beat: so he finds back to it after a charge
                cur_obj_rotate_yaw_toward(sqr(dx) + sqr(dz) > sqr(90.0f) ? atan2s(dz, dx) : o->oTbtN, 0x400);
                if (along > beat || (o->oTimer > 20 && (o->oMoveFlags & (OBJ_MOVE_HIT_EDGE | OBJ_MOVE_HIT_WALL)))) {
                    o->oTbtN = (s16) (o->oTbtN + 0x8000);
                    o->oAction = SOLDIER_TURNS;
                }
            }
            break;

        case SOLDIER_TURNS:
            wind = 1.0f;
            o->oForwardVel = 0.0f;
            if (cur_obj_rotate_yaw_toward(o->oTbtN, 0x500)) {
                o->oAction = SOLDIER_MARCHES;
            }
            break;

        case SOLDIER_SALUTES:
            o->oForwardVel = 0.0f;
            cur_obj_rotate_yaw_toward(o->oAngleToMario, 0x700);
            wind = -3.0f;
            o->oFaceAngleRoll = DEG(3.0f) * sins(o->oTimer * 0x3000);
            if (o->oTimer % 7 == 0) {
                cur_obj_play_sound_2(SOUND_GENERAL_BIG_CLOCK);
            }
            if (o->oTimer > 26) {
                o->oAction = SOLDIER_CHARGES;
            }
            break;

        case SOLDIER_CHARGES:
            wind = 4.0f;
            o->oForwardVel = 23.0f;
            if (o->oTimer < 12) {
                cur_obj_rotate_yaw_toward(o->oAngleToMario, 0x180);
            }
            if (o->oTimer > 42 || (o->oMoveFlags & (OBJ_MOVE_HIT_EDGE | OBJ_MOVE_HIT_WALL))
                || (o->oTimer > 6 && off_beat(o->oPosX, o->oPosZ, beat) > SOLDIER_LEASH)) {
                o->oAction = SOLDIER_RUNS_DOWN;
            }
            break;

        case SOLDIER_RUNS_DOWN:  // the spring is slack
            wind = o->oTimer < 60 ? 0.0f : -2.0f;
            o->oForwardVel = 0.0f;
            o->oFaceAnglePitch = approach_s16_symmetric(o->oFaceAnglePitch, o->oTimer < 60 ? DEG(14.0f) : 0, 0x120);
            if (o->oTimer > 85) {
                o->oFaceAnglePitch = 0;
                o->oAction = SOLDIER_TURNS;
            }
            break;
    }
    if (o->oForwardVel > 0.0f) {  // waddles from foot to foot
        o->oTbtA += o->oForwardVel;
        o->oFaceAngleRoll = DEG(7.0f) * sins((s16) (s32) (o->oTbtA * 460.0f));
        o->oGraphYOffset = 9.0f * absf(sins((s16) (s32) (o->oTbtA * 460.0f)));
        if (o->oDistanceToMario < 1800.0f && (s32) (o->oTbtA / 71.0f) != (s32) o->oTbtB) {
            o->oTbtB = (s32) (o->oTbtA / 71.0f);
            cur_obj_play_sound_2(SOUND_OBJ_BOBOMB_WALK);
        }
    }
    if ((o->oAction == SOLDIER_MARCHES || o->oAction == SOLDIER_TURNS) && o->oDistanceToMario < 750.0f
        && absf(gMarioState->pos[1] - o->oPosY) < 200.0f && off_beat(gMarioState->pos[0], gMarioState->pos[2], beat) < SOLDIER_LEASH + 100.0f
        && abs_angle_diff(o->oAngleToMario, o->oMoveAngleYaw) < 0x3400) {
        o->oAction = SOLDIER_SALUTES;
        cur_obj_play_sound_2(SOUND_OBJ_GOOMBA_ALERT);
    }
    o->oAngleVelRoll = wind * 0x300;  // read by the key
    obj_handle_attacks(&sSoldierHitbox, SOLDIER_RUNS_DOWN, sAttackHandlers);
    cur_obj_move_standard(-78);
}

/** The key in his back. */
void bhv_tbt_windup_key_loop(void) {
    struct Object *s = o->parentObj;
    f32 sn, cs, y = 150.0f * s->header.gfx.scale[1];

    if (!(s->activeFlags & ACTIVE_FLAG_ACTIVE) || s->behavior != segmented_to_virtual(bhvTbtSoldier)) {
        obj_mark_for_deletion(o);
        return;
    }
    if (s->header.gfx.node.flags & GRAPH_RENDER_ACTIVE) {
        cur_obj_unhide();
    } else {
        cur_obj_hide();
    }
    sn = sins(s->oFaceAngleYaw);
    cs = coss(s->oFaceAngleYaw);
    o->oPosX = s->oPosX - 45.0f * sn;
    o->oPosY = s->oPosY + s->oGraphYOffset + y;
    o->oPosZ = s->oPosZ - 45.0f * cs;
    o->oFaceAngleYaw = s->oFaceAngleYaw;
    o->oFaceAnglePitch = s->oFaceAnglePitch;
    o->oFaceAngleRoll += (s16) s->oAngleVelRoll;
    cur_obj_scale(SOLDIER_SCALE);
}

// -- air stone ----------------------------------------------------------------------------------------------------
// In the gravel of the tank: a string of bubbles.
#define TANK_WATER 945.0f

void bhv_tbt_bubble_loop(void) {
    o->oPosY += 7.0f + 0.1f * o->oTimer;
    o->oPosX = o->oHomeX + 14.0f * sins(o->oTimer * 0x900 + o->oTbtN);
    o->oPosZ = o->oHomeZ + 14.0f * coss(o->oTimer * 0x700 + o->oTbtN);
    if (o->oPosY > TANK_WATER) {
        obj_mark_for_deletion(o);
    }
}

void bhv_tbt_air_stone_loop(void) {
    if (o->oDistanceToMario < 4000.0f && o->oTimer % 60 < 40 && o->oTimer % 5 == 0) {
        struct Object *b = spawn_object(o, MODEL_BUBBLE, bhvTbtBubble);

        if (b != NULL) {
            b->oHomeX = o->oPosX + (random_float() - 0.5f) * 40.0f;
            b->oHomeZ = o->oPosZ + (random_float() - 0.5f) * 40.0f;
            b->oTbtN = random_u16();
            obj_scale(b, 0.5f + 0.7f * random_float());
        }
    }
}

// -- fish ----------------------------------------------------------------------------------------------------------
// The game's own fish would swim out through the glass. These go round and round, faster when Mario is about. Byte 2: number 0-4.
void bhv_tbt_fish_loop(void) {
    s32 i = o->oBehParams2ndByte;
    f32 x, y, z, dx, dy, dz;
    s16 a;

    if (!o->oTbtReady) {
        o->oTbtReady = TRUE;
        o->oTbtA = i * 13100.0f;
        cur_obj_scale(1.7f);
        o->oTbtB = 1.0f;
    }
    if (i == 0) {
        cc_dive_camera(120.0f);     // the tank is too shallow for the game's own switch: from above, rim and ruin hide Mario
    }
    o->oTbtB = approach_f32_symmetric(o->oTbtB, o->oDistanceToMario < 450.0f ? 3.5f : 1.0f, 0.12f);
    o->oTbtA += (150.0f + 17.0f * i) * o->oTbtB;
    if (o->oTbtA > 65536.0f) o->oTbtA -= 65536.0f;
    a = (s16) (s32) o->oTbtA;
    x = o->oHomeX + (760.0f + 20.0f * i) * sins(a) * ((i & 1) ? -1.0f : 1.0f);
    z = o->oHomeZ + (405.0f + 10.0f * i) * coss(a);
    y = o->oHomeY + 60.0f * sins(2 * a + 0x3000 * i);
    dx = x - o->oPosX;
    dy = y - o->oPosY;
    dz = z - o->oPosZ;
    if (o->oTimer > 0) {
        o->oFaceAngleYaw = atan2s(dz, dx);
        o->oFaceAnglePitch = -atan2s(sqrtf(dx * dx + dz * dz), dy);
    }
    o->oPosX = x;
    o->oPosY = y;
    o->oPosZ = z;
}
