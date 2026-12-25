#include <libultraship.h>
#include "sm64.h"
#include "audio/external.h"
#include "engine/behavior_script.h"
#include "engine/math_util.h"
#include "engine/surface_collision.h"
#include "engine/surface_load.h"
#include "game/area.h"
#include "game/behavior_actions.h"
#include "game/camera.h"
#include "game/interaction.h"
#include "game/level_update.h"
#include "game/game_init.h"
#include "game/mario.h"
#include "game/obj_behaviors.h"
#include "game/object_helpers.h"
#include "game/object_list_processor.h"
#include "game/spawn_sound.h"
#include "behavior_data.h"
#include "dialog_ids.h"
#include "model_ids.h"
#include "object_constants.h"
#include "object_fields.h"
#include "seq_ids.h"
#include "surface_terrains.h"
#include "levels/sss/objects.h"
#include "levels/sss/sss_assets.h"

#define o gCurrentObject
#define CLAMP(x, low, high) MIN(MAX(x, low), high)

extern void spawn_default_star(f32 x, f32 y, f32 z); // spawn_star.inc.c
extern s8 obj_lava_death(void);                      // obj_behaviors.c

/* -- helpers -------------------------------------------------------------------------------------------------------- */

/** A bit of something that flies, turns, shrinks and is gone. gravity: 0 for things that sink slowly. */
static struct Object *throw_debris(s32 model, s16 yaw, f32 forwardVel, f32 velY, f32 gravity, f32 scale, s32 life) {
    struct Object *bit = spawn_object_with_scale(o, model, bhvSssDebris, scale);

    bit->oMoveAngleYaw = bit->oFaceAngleYaw = yaw;
    bit->oForwardVel = forwardVel;
    bit->oVelY = velY;
    bit->oGravity = gravity;
    bit->oHealth = life;
    if (model == MODEL_SMOKE) { // a flat sheet, without its back
        obj_set_billboard(bit);
    }
    return bit;
}

static void burst(s32 model, s32 count, f32 speed, f32 scale) {
    s32 i;

    for (i = 0; i < count; i++) {
        struct Object *bit = throw_debris(model, i * 0x10000 / count + random_u16() / 16, speed * (0.5f + random_float()),
                                          speed * (0.8f + random_float()), -3.0f, scale * (0.6f + 0.6f * random_float()), 34);

        bit->oAngleVelPitch = 0x400 + random_u16() / 32;
        bit->oAngleVelYaw = random_u16() / 48;
    }
}

void bhv_sss_debris_loop(void) {
    f32 scale = o->header.gfx.scale[0];

    cur_obj_rotate_face_angle_using_vel();
    cur_obj_move_using_fvel_and_gravity();
    if (o->oTimer > o->oHealth - 8) {
        cur_obj_scale(scale * 0.8f);
    }
    if (o->oTimer >= o->oHealth) {
        obj_mark_for_deletion(o);
    }
}

/* A spring that things wobble with: pos goes back to 0. */
#define oWobble    OBJECT_FIELD_F32(0x1B)
#define oWobbleVel OBJECT_FIELD_F32(0x1C)

static void wobble_step(f32 stiffness, f32 damping) {
    o->oWobbleVel += -o->oWobble * stiffness - o->oWobbleVel * damping;
    o->oWobble += o->oWobbleVel;
}

static void scale_squashed(f32 height) {
    f32 width = 1.0f / sqrtf(height);

    obj_scale_xyz(o, width, height, width);
}

/* -- cookie raft ---------------------------------------------------------------------------------------------------- *
 * Drifts down the river (sss_raft_path), goes soft under Mario, cracks and breaks. A broken one stays away until it   *
 * would start again, so the distances never change.                                                                  */
#define oRaftClock   OBJECT_FIELD_S32(0x1B) // frames since it left the spring
#define oRaftStood   OBJECT_FIELD_S32(0x1C) // frames Mario has stood on it
#define oRaftDip     OBJECT_FIELD_F32(0x1D)
#define oRaftDipVel  OBJECT_FIELD_F32(0x1E)
#define oRaftHeading OBJECT_FIELD_S32(0x1F)
#define oRaftCarries OBJECT_FIELD_S32(0x20) // Mario has jumped off it and still has its speed

enum { RAFT_FLOATS, RAFT_CRACKS, RAFT_GONE };

#define RAFT_APART 64
#define RAFT_CRACK_AFTER 60
#define RAFT_BREAK_AFTER 125
#define RAFT_HEIGHT 52.0f

/** Where a raft is after `clock` frames. Returns how long it has been falling over the edge of the plate. */
static s32 raft_position(s32 clock, Vec3f pos, s32 *heading) {
    s32 end = (sss_raft_path_count - 1) * 8;
    s32 i = MIN(clock, end - 1) / 8;
    f32 f = MIN((f32) clock, (f32) end) / 8.0f - i;
    const f32 *p = sss_raft_path[i], *q = sss_raft_path[i + 1];
    s32 fall = MAX(clock - end, 0), k;

    for (k = 0; k < 3; k++) {
        pos[k] = p[k] + (q[k] - p[k]) * f + (k == 1 ? (3.0f - 0.42f * fall) * fall : (q[k] - p[k]) / 8.0f * fall);
    }
    *heading = atan2s(q[2] - p[2], q[0] - p[0]);
    return fall;
}

void bhv_sss_raft_init(void) {
    o->oRaftClock = o->oBehParams2ndByte * RAFT_APART;
    o->oFaceAngleYaw = o->oBehParams2ndByte * 0x2A00;
    o->oAngleVelYaw = (o->oBehParams2ndByte & 1) ? 0x50 : -0x60;
}

static void raft_breaks(void) {
    s32 i;

    for (i = 0; i < 4; i++) {
        struct Object *bit = throw_debris(MODEL_SSS_RAFT_BIT, o->oFaceAngleYaw + i * 0x4000 + 0x2000, 5.0f, 3.0f, -0.55f, 1.0f, 40);

        bit->oFaceAngleYaw -= 0x2000;
        bit->oAngleVelPitch = -0x90;
        bit->oAngleVelRoll = 0xA0;
        bit->oMoveAngleYaw += 0x100 * i;
    }
    burst(MODEL_SSS_RAFT_BIT, 8, 16.0f, 0.18f);
    spawn_mist_particles_variable(8, 20, 14.0f);
    cur_obj_play_sound_2(SOUND_GENERAL_DONUT_PLATFORM_EXPLOSION);
    cur_obj_hide();
    o->oAction = RAFT_GONE;
}

/**
 * Whoever jumps off a raft keeps its speed until he lands, so the next cookie is as far away as it looks. (Mario himself
 * forgets the speed of what he stood on.)
 */
static void raft_carries_mario(s32 onIt) {
    struct MarioState *m = gMarioState;

    if (onIt) {
        o->oRaftCarries = TRUE;
    } else if (o->oRaftCarries) {
        if ((m->action & ACT_FLAG_AIR) && m->action != ACT_LAVA_BOOST && !(m->action & ACT_FLAG_INTANGIBLE) && gMarioObject->platform == NULL) {
            m->pos[0] += o->oVelX;
            m->pos[2] += o->oVelZ;
        } else {
            o->oRaftCarries = FALSE;
        }
    }
}

void bhv_sss_raft_loop(void) {
    Vec3f pos, before;
    s32 heading, fall, sinking, onIt = gMarioObject->platform == o;
    f32 tiltX = 0.0f, tiltZ = 0.0f, up;

    raft_position(o->oRaftClock, before, &heading);
    if (++o->oRaftClock >= sss_raft_loop) { // a fresh cookie comes up in the spring
        o->oRaftClock = 0;
        o->oRaftStood = 0;
        o->oAction = RAFT_FLOATS;
        cur_obj_set_model(MODEL_SSS_RAFT);
        cur_obj_unhide();
        raft_position(0, before, &heading);
    }
    fall = raft_position(o->oRaftClock, pos, &heading);
    o->oRaftHeading = heading;
    o->oVelX = pos[0] - before[0];
    o->oVelZ = pos[2] - before[2];
    raft_carries_mario(onIt && o->oAction != RAFT_GONE);
    if (o->oAction == RAFT_GONE) {
        o->oPosX = pos[0];
        o->oPosZ = pos[2];
        return;
    }

    if (onIt) {
        if (o->oRaftStood == 0) {
            cur_obj_play_sound_2(SOUND_GENERAL_BOAT_TILT1);
        }
        if (o->oTimer > 5) { // just landed
            o->oRaftDipVel -= 5.0f;
        }
        o->oTimer = 0;
        o->oRaftStood++;
        tiltX = gMarioObject->oPosX - o->oPosX;
        tiltZ = gMarioObject->oPosZ - o->oPosZ;
    } else if (o->oAction == RAFT_CRACKS) {
        o->oRaftStood++; // too late
    } else if (o->oRaftStood > 0 && (o->oTimer & 1)) {
        o->oRaftStood--;
    }
    if (o->oAction == RAFT_FLOATS && o->oRaftStood >= RAFT_CRACK_AFTER) {
        o->oAction = RAFT_CRACKS;
        cur_obj_set_model(MODEL_SSS_RAFT_CRACKED);
        cur_obj_play_sound_2(SOUND_GENERAL_POUND_ROCK);
        burst(MODEL_SSS_RAFT_BIT, 5, 12.0f, 0.13f);
    } else if (o->oAction == RAFT_CRACKS && o->oRaftStood >= RAFT_BREAK_AFTER) {
        raft_breaks();
        return;
    }

    // it bobs, dips where Mario stands and sinks as it goes soft
    sinking = MIN(o->oRaftStood, RAFT_BREAK_AFTER);
    o->oRaftDipVel += ((onIt ? -9.0f : 0.0f) - sinking * 0.09f - o->oRaftDip) * 0.10f - o->oRaftDipVel * 0.16f;
    o->oRaftDip += o->oRaftDipVel;
    up = MAX(o->oRaftDip, -24.0f) + sins(o->oRaftClock * 0x260 + o->oBehParams2ndByte * 0x3000) * 4.0f - 12.0f;
    if (o->oRaftClock < 40) { // out of the spring
        up -= sqr(40 - o->oRaftClock) * 0.06f;
    }
    o->oPosX = pos[0];
    o->oPosY = pos[1] + up;
    o->oPosZ = pos[2];
    if (o->oAction == RAFT_CRACKS && !fall) { // shivers
        f32 k = 1.0f + (o->oRaftStood - RAFT_CRACK_AFTER) * 0.05f;

        o->oPosX += (random_float() - 0.5f) * 3.0f * k;
        o->oPosZ += (random_float() - 0.5f) * 3.0f * k;
        if (o->oRaftStood % 22 == 0) {
            cur_obj_play_sound_2(SOUND_GENERAL_POUND_ROCK);
            burst(MODEL_SSS_RAFT_BIT, 4, 11.0f, 0.12f);
        }
    }
    o->oFaceAngleYaw += o->oAngleVelYaw;
    if (fall) { // tips over the edge
        tiltX = sins(heading) * fall * 90.0f;
        tiltZ = coss(heading) * fall * 90.0f;
        if (fall == 1) {
            cur_obj_play_sound_2(SOUND_GENERAL_SWISH_AIR);
        }
    }
    {
        f32 s = sins(o->oFaceAngleYaw), c = coss(o->oFaceAngleYaw);
        s32 speed = fall ? 0x1000 : 0x40;

        o->oFaceAnglePitch = approach_s16_symmetric(o->oFaceAnglePitch, (tiltX * s + tiltZ * c) * 2.4f, speed);
        o->oFaceAngleRoll = approach_s16_symmetric(o->oFaceAngleRoll, -(tiltX * c - tiltZ * s) * 2.4f, speed);
    }
    if (fall == 0) {
        load_object_collision_model();
    }
}

/* -- peppermint disc ------------------------------------------------------------------------------------------------ */
#define oMintDip OBJECT_FIELD_F32(0x1B)

void bhv_sss_mint_loop(void) {
    s32 onIt = cur_obj_is_mario_on_platform();

    o->oAngleVelYaw = o->oBehParams2ndByte ? -0xB6 : 0xB6;
    o->oFaceAngleYaw += o->oAngleVelYaw;
    o->oMintDip = approach_f32(o->oMintDip, onIt ? 16.0f : 0.0f, 3.0f, 1.0f);
    o->oPosY = o->oHomeY - o->oMintDip + sins(o->oTimer * 0x180) * 3.0f;
    if (onIt && (o->oTimer & 15) == 0) {
        cur_obj_play_sound_2(SOUND_GENERAL2_ROTATING_BLOCK_CLICK);
    }
}

/* -- trick candles -------------------------------------------------------------------------------------------------- */
#define oCandleLeft  OBJECT_FIELD_S32(0x1B) // frames until it lights up again
#define oCandleFlame OBJECT_FIELD_F32(0x1C) // size of its flame
#define oCandleLast  OBJECT_FIELD_S32(0x1D) // the one that brings the star

enum { CANDLE_LIT, CANDLE_DARK, CANDLE_WISHED };

#define CANDLE_DARK_FRAMES (20 * 30)

/** Looks at all candles: how many burn, how long until the next one does again. With `wish` they stay dark. */
static s32 candles_burning(s32 *soonest, s32 wish) {
    struct ObjectNode *list = &gObjectLists[OBJ_LIST_SURFACE], *node;
    s32 burning = 0;

    *soonest = CANDLE_DARK_FRAMES + 1;
    for (node = list->next; node != list; node = node->next) {
        struct Object *candle = (struct Object *) node;

        if (candle->behavior == segmented_to_virtual(bhvSssCandle) && candle->activeFlags != ACTIVE_FLAG_DEACTIVATED) {
            if (candle->oAction == CANDLE_LIT) {
                burning++;
            } else if (candle->oCandleLeft < *soonest) {
                *soonest = candle->oCandleLeft;
            }
            if (wish) {
                candle->oAction = CANDLE_WISHED;
            }
        }
    }
    return burning;
}

void bhv_sss_candle_init(void) {
    struct Object *flame = spawn_object(o, MODEL_SSS_FLAME, bhvSssFlame);

    flame->oPosY += 318.0f;
    o->oCandleFlame = 1.0f;
}

void bhv_sss_candle_loop(void) {
    s32 soonest, onIt = gMarioObject->platform == o && gMarioState->action != ACT_LEDGE_GRAB;

    switch (o->oAction) {
        case CANDLE_LIT:
            o->oCandleFlame = approach_f32(o->oCandleFlame, 1.0f, 0.12f, 0.12f);
            if (onIt) {
                o->oAction = CANDLE_DARK;
                o->oCandleLeft = CANDLE_DARK_FRAMES;
                cur_obj_play_sound_2(SOUND_GENERAL_FLAME_OUT);
                spawn_mist_particles_variable(6, 120, 9.0f);
                if (candles_burning(&soonest, FALSE) == 0) {
                    candles_burning(&soonest, TRUE);
                    o->oCandleLast = TRUE;
                    burst(MODEL_SSS_SHARD, 14, 26.0f, 0.3f);
                }
            }
            break;

        case CANDLE_DARK:
            o->oCandleLeft--;
            if (onIt && o->oCandleLeft < 45) {
                o->oCandleLeft = 45; // it can't while he stands on the wick
            }
            candles_burning(&soonest, FALSE);
            if (soonest == o->oCandleLeft) { // one clock for all of them
                play_sound(soonest < 100 ? SOUND_GENERAL2_SWITCH_TICK_FAST : SOUND_GENERAL2_SWITCH_TICK_SLOW, gGlobalSoundSource);
            }
            if (o->oCandleLeft < 75) { // sparks announce it
                o->oCandleFlame = 0.16f + 0.10f * sins(o->oTimer * 0x1A00);
            } else {
                o->oCandleFlame = approach_f32(o->oCandleFlame, 0.0f, 0.25f, 0.25f);
            }
            if (o->oCandleLeft <= 0) {
                o->oAction = CANDLE_LIT;
                cur_obj_play_sound_2(SOUND_OBJ_FLAME_BLOWN);
            }
            break;

        case CANDLE_WISHED:
            if (o->oTimer == 0) { // confetti from all five
                s32 i;

                for (i = 0; i < 8; i++) {
                    struct Object *bit = throw_debris(MODEL_SSS_SHARD, i * 0x2000 + random_u16() / 16, 6.0f + 9.0f * random_float(), 24.0f + 16.0f * random_float(),
                                                      -1.8f, 0.16f + 0.10f * random_float(), 46);

                    bit->oPosY += 310.0f;
                    bit->oAngleVelPitch = 0x700 + random_u16() / 32;
                    bit->oAngleVelYaw = random_u16() / 40;
                }
            }
            o->oCandleFlame = approach_f32(o->oCandleFlame, 0.0f, 0.25f, 0.25f);
            if (o->oCandleLast && o->oTimer == 20) { // the star stops the time, so first the flame goes out and the smoke rises
                spawn_default_star(o->oPosX, o->oPosY + 500.0f, o->oPosZ); // flies to the marker in the level
            }
            break;
    }
    if (o->oAction != CANDLE_LIT && o->oCandleFlame < 0.05f && o->oTimer % 9 == 0) {
        struct Object *smoke = spawn_object_with_scale(o, MODEL_SMOKE, bhvWhitePuffSmoke2, 1.6f);

        smoke->oPosY += 330.0f;
        smoke->oVelY = 7.0f;
    }
}

void bhv_sss_flame_loop(void) {
    f32 size = o->parentObj->oCandleFlame;
    f32 flicker = sins(o->oTimer * 0x900 + (s16) o->oPosX * 77) * 0.06f + sins(o->oTimer * 0x1700) * 0.05f;

    if (size < 0.05f) {
        cur_obj_hide();
    } else {
        cur_obj_unhide();
        obj_scale_xyz(o, size * (1.0f - flicker), size * (1.0f + flicker * 2.0f), size * (1.0f - flicker));
    }
    o->oFaceAngleYaw += 0x200;
}

/* -- jelly ---------------------------------------------------------------------------------------------------------- *
 * Catches Mario out of the air, goes flat with him and throws him up: the further he fell, the higher, highest of all  *
 * after a ground pound. A held down adds a little.                                                                     */
#define oJellyFlat   OBJECT_FIELD_F32(0x1D) // how flat this bounce makes it
#define oJellyLaunch OBJECT_FIELD_F32(0x1E) // speed upwards
#define oJellySpeed  OBJECT_FIELD_F32(0x1F) // Mario's speed when he came
#define oJellyWait   OBJECT_FIELD_S32(0x20) // frames it lets Mario pass after a throw

enum { JELLY_WAITS, JELLY_SQUASHES };

#define JELLY_HEIGHT 200.0f
#define JELLY_RADIUS 212.0f
#define JELLY_FRAMES 6

void bhv_sss_jelly_init(void) {
    o->oTimer = random_u16() & 63;
}

static void jelly_throws(struct MarioState *m) {
    u32 action = o->oJellyLaunch > 72.0f ? ACT_TRIPLE_JUMP : ACT_DOUBLE_JUMP;

    if (m->intendedMag > 8.0f) { // where the stick points
        m->faceAngle[1] = m->intendedYaw;
        o->oJellySpeed = MAX(o->oJellySpeed, 22.0f);
    } else {
        o->oJellySpeed = MIN(o->oJellySpeed, 8.0f);
    }
    set_mario_action(m, action, 0);
    m->flags &= ~MARIO_UNKNOWN_08; // letting go of A must not cut the jump
    m->vel[1] = o->oJellyLaunch;
    mario_set_forward_vel(m, o->oJellySpeed);
    m->peakHeight = m->pos[1];
    cur_obj_play_sound_2(o->oJellyLaunch > 72.0f ? SOUND_GENERAL_BOING1 : SOUND_GENERAL_BOING2);
    burst(MODEL_SSS_BUBBLE, o->oJellyLaunch > 72.0f ? 8 : 4, 14.0f, 0.10f);
}

void bhv_sss_jelly_loop(void) {
    struct MarioState *m = gMarioState;
    f32 dx = m->pos[0] - o->oPosX, dz = m->pos[2] - o->oPosZ;
    f32 distance = sqrtf(dx * dx + dz * dz), top = o->oPosY + JELLY_HEIGHT;

    if (o->oJellyWait > 0) {
        o->oJellyWait--;
    }
    switch (o->oAction) {
        case JELLY_WAITS: {
            s32 falls = (m->action & ACT_FLAG_AIR) && m->vel[1] < 0.0f && m->pos[1] > top - 40.0f && m->pos[1] + m->vel[1] <= top + 4.0f
                        && !(m->action & (ACT_FLAG_RIDING_SHELL | ACT_FLAG_INTANGIBLE)) && m->heldObj == NULL;

            if (distance < JELLY_RADIUS && o->oJellyWait == 0 && (falls || gMarioObject->platform == o)) {
                f32 fell = falls ? CLAMP(m->peakHeight - top, 0.0f, 1200.0f) : 0.0f;
                s32 pounds = m->action == ACT_GROUND_POUND;
                f32 height = pounds ? 1000.0f : MIN(300.0f + fell * 0.95f, 900.0f);

                if (m->input & INPUT_A_DOWN) {
                    height += 100.0f;
                }
                o->oJellyLaunch = sqrtf(8.0f * height + 4.0f) - 2.0f; // with a gravity of 4
                o->oJellyFlat = pounds ? 0.62f : 0.30f + 0.25f * MIN(fell / 700.0f, 1.0f);
                o->oJellySpeed = m->forwardVel;
                o->oAction = JELLY_SQUASHES;
                set_mario_action(m, ACT_FREEFALL, 0);
                cur_obj_play_sound_2(SOUND_GENERAL_SOFT_LANDING);
            } else if (distance < 300.0f && m->pos[1] < top && m->forwardVel > 8.0f && o->oTimer > 25) {
                o->oWobbleVel += 0.05f; // brushed it
                o->oTimer = 0;
            }
            break;
        }

        case JELLY_SQUASHES:
            o->oWobble = -o->oJellyFlat * sins(0x4000 * MIN(o->oTimer + 1, JELLY_FRAMES) / JELLY_FRAMES);
            o->oWobbleVel = 0.0f;
            if (distance > 400.0f || (m->action & ACT_FLAG_INTANGIBLE)) { // something else has taken him away
                o->oAction = JELLY_WAITS;
            } else if (o->oTimer + 1 < JELLY_FRAMES + 2) {
                m->pos[0] += (o->oPosX - m->pos[0]) * 0.1f;
                m->pos[1] = o->oPosY + JELLY_HEIGHT * (1.0f + o->oWobble);
                m->pos[2] += (o->oPosZ - m->pos[2]) * 0.1f;
                m->vel[1] = 0.0f;
                mario_set_forward_vel(m, 0.0f);
            } else {
                jelly_throws(m);
                o->oWobbleVel = 0.30f * o->oJellyFlat;
                o->oJellyWait = 12;
                o->oAction = JELLY_WAITS;
            }
            break;
    }
    if (o->oAction == JELLY_WAITS) {
        wobble_step(0.22f, 0.10f);
    }
    scale_squashed(1.0f + CLAMP(o->oWobble, -0.65f, 0.6f) + 0.02f * sins(o->oTimer * 0x500));
    if (o->oAction == JELLY_WAITS && (o->oJellyWait == 0 || m->pos[1] > top + 20.0f)) {
        load_object_collision_model();
    }
}

/* -- sugar bells and the glass dome ---------------------------------------------------------------------------------- *
 * Five bells hang over the river and ring when Mario comes through below them. The star in the Swiss roll lies under a *
 * dome of glass that lifts when all of them have rung. A bell stays rung when Mario has to start again further up, and  *
 * also while he is on the slide.                                                                                       */
#define oBellSwing    OBJECT_FIELD_F32(0x1B) // angle
#define oBellSwingVel OBJECT_FIELD_F32(0x1C)
#define oBellSide     OBJECT_FIELD_F32(0x1D) // how far downstream of it Mario was a frame ago

enum { BELL_WAITS, BELL_RUNG };
enum { DOME_SHUT, DOME_LIFTS };

#define DOME_LIFT_FRAMES 36

/** How many bells haven't rung yet, and how many there are. */
static s32 bells_left(s32 *all) {
    struct ObjectNode *list = &gObjectLists[OBJ_LIST_DEFAULT], *node;
    s32 left = 0;

    *all = 0;
    for (node = list->next; node != list; node = node->next) {
        struct Object *bell = (struct Object *) node;

        if (bell->behavior == segmented_to_virtual(bhvSssBell) && bell->activeFlags != ACTIVE_FLAG_DEACTIVATED) {
            *all += 1;
            left += bell->oAction == BELL_WAITS;
        }
    }
    return left;
}

static void sparkle_at(f32 x, f32 y, f32 z) {
    struct Object *sparkle = spawn_object(o, MODEL_NONE, bhvSparkleSpawn);

    sparkle->oPosX += x;
    sparkle->oPosY += y;
    sparkle->oPosZ += z;
}

/** The orange number of the red coins, over Mario's head: the bells themselves hang too high for his camera. */
static void number_over_mario(s32 number, f32 ahead) {
    struct Object *digit = spawn_object_relative(number, 0, 0, 0, o, MODEL_NUMBER, bhvOrangeNumber);

    digit->oPosX = gMarioState->pos[0] + ahead * sins(o->oMoveAngleYaw);
    digit->oPosY = gMarioState->pos[1] + 90.0f;
    digit->oPosZ = gMarioState->pos[2] + ahead * coss(o->oMoveAngleYaw);
}

void bhv_sss_bell_init(void) {
    if ((o->oBehParams >> 8) & 1) { // has rung before Mario left the area
        o->oAction = BELL_RUNG;
        cur_obj_set_model(MODEL_SSS_BELL_GOLD);
    }
}

void bhv_sss_bell_loop(void) {
    struct MarioState *m = gMarioState;
    f32 dx = m->pos[0] - o->oPosX, dz = m->pos[2] - o->oPosZ;
    f32 s = sins(o->oMoveAngleYaw), c = coss(o->oMoveAngleYaw);
    f32 side = dx * s + dz * c, across = dx * c - dz * s;
    s32 i, all, left;

    if (o->oTimer > 1 && side * o->oBellSide < 0.0f && ABS(side) < 200.0f && ABS(across) < 540.0f && m->pos[1] < o->oPosY + 100.0f) {
        o->oBellSwingVel += side > 0.0f ? 1500.0f : -1500.0f;
        if (o->oAction == BELL_WAITS) {
            o->oAction = BELL_RUNG;
            set_object_respawn_info_bits(o, 1);
            cur_obj_set_model(MODEL_SSS_BELL_GOLD);
            left = bells_left(&all);
            number_over_mario(all - left, 170.0f); // where he will be in a moment
            play_sound(SOUND_MENU_COLLECT_SECRET + ((u8) (all - left - 1) << 16), gGlobalSoundSource);
            for (i = 0; i < 6; i++) {
                sparkle_at(130.0f * sins(i * 0x2AAA), -120.0f + 90.0f * coss(i * 0x2AAA), 0.0f);
            }
            if (left == 0) {
                play_puzzle_jingle();
            }
        }
    }
    o->oBellSide = side;
    o->oBellSwingVel += -o->oBellSwing * 0.045f - o->oBellSwingVel * 0.025f;
    o->oBellSwing += o->oBellSwingVel;
    o->oFaceAnglePitch = (s32) CLAMP(o->oBellSwing, -9000.0f, 9000.0f) + (s32) (sins(gGlobalTimer * 0x1C0 + o->oBehParams2ndByte * 0x3000) * 500.0f);
    if (o->oAction == BELL_WAITS && o->oDistanceToMario < 4500.0f && (o->oTimer + o->oBehParams2ndByte * 11) % 45 == 0) { // "here!"
        sparkle_at(60.0f * (random_float() - 0.5f), -130.0f, 60.0f * (random_float() - 0.5f));
    }
}

void bhv_sss_dome_loop(void) {
    struct Object *star = cur_obj_nearest_object_with_behavior(bhvStar);
    s32 all, left;
    f32 t;

    if (star != NULL && dist_between_objects(o, star) > 300.0f) {
        star = NULL;
    }
    switch (o->oAction) {
        case DOME_SHUT:
            if (star != NULL) {
                star->oIntangibleTimer = -1;
            }
            load_object_collision_model();
            if (o->oDistanceToMario > 1700.0f || o->oTimer < 10) {
                break;
            }
            left = bells_left(&all);
            if (left == 0) { // where he can see it
                cur_obj_play_sound_2(SOUND_GENERAL_SWISH_AIR);
                o->oAction = DOME_LIFTS;
            } else if (o->oDistanceToMario < 330.0f && !(gMarioState->action & ACT_FLAG_AIR) && o->oTimer > 90) { // so many are missing
                number_over_mario(left, 0.0f);
                play_sound(SOUND_MENU_CAMERA_BUZZ, gGlobalSoundSource);
                o->oTimer = 0;
            }
            break;

        case DOME_LIFTS:
            t = (f32) o->oTimer / DOME_LIFT_FRAMES;
            o->oPosY = o->oHomeY + 330.0f * t * t;
            o->oFaceAngleYaw += 0x300 + o->oTimer * 0x60;
            cur_obj_scale(t < 0.6f ? 1.0f : (1.0f - t) / 0.4f);
            if (o->oTimer % 4 == 0) {
                sparkle_at(120.0f * sins(o->oTimer * 0x1900), 40.0f, 120.0f * coss(o->oTimer * 0x1900));
            }
            if (o->oTimer >= DOME_LIFT_FRAMES) {
                if (star != NULL) {
                    star->oIntangibleTimer = 0;
                }
                obj_mark_for_deletion(o);
            }
            break;
    }
}

/* -- jawbreaker ----------------------------------------------------------------------------------------------------- */
#define oJawWay OBJECT_FIELD_F32(0x1B) // how far it has rolled

#define JAW_RADIUS 170.0f
#define JAW_SPACE 120.0f

static struct ObjectHitbox sJawbreakerHitbox = {
    /* interactType:      */ INTERACT_DAMAGE,
    /* downOffset:        */ 150,
    /* damageOrCoinValue: */ 2,
    /* health:            */ 0,
    /* numLootCoins:      */ 0,
    /* radius:            */ 140,
    /* height:            */ 290,
    /* hurtboxRadius:     */ 0,
    /* hurtboxHeight:     */ 0,
};

void bhv_sss_jaw_maker_loop(void) {
    s32 period = o->oBehParams2ndByte * 30;

    if (o->oDistanceToMario > 7000.0f) {
        o->oTimer = MIN(o->oTimer, period - 40);
    } else if (o->oTimer == period - 20) { // something rumbles inside
        cur_obj_play_sound_2(SOUND_GENERAL_SHAKE_COFFIN);
        spawn_mist_particles_variable(5, 60, 12.0f);
    } else if (o->oTimer >= period) {
        spawn_object(o, MODEL_SSS_JAWBREAKER, bhvSssJawbreaker);
        cur_obj_play_sound_2(SOUND_OBJ_CANNON4);
        o->oTimer = 0;
    }
}

void bhv_sss_jawbreaker_loop(void) {
    s32 i = o->oJawWay / JAW_SPACE, k;
    const f32 *p, *q;
    f32 f, steep;

    if (i >= sss_jaw_path_count - 1) { // it lands in the meadow and bursts
        burst(MODEL_SSS_SHARD, 12, 24.0f, 1.0f);
        spawn_mist_particles_variable(0, 0, 60.0f);
        create_sound_spawner(SOUND_GENERAL_BREAK_BOX);
        obj_mark_for_deletion(o);
        return;
    }
    p = sss_jaw_path[i];
    q = sss_jaw_path[i + 1];
    f = o->oJawWay / JAW_SPACE - i;
    steep = (p[1] - q[1]) / JAW_SPACE;
    o->oForwardVel = o->oTimer == 0 ? 10.0f : approach_f32(o->oForwardVel, 17.0f + 42.0f * MAX(steep, 0.0f), 0.5f, 0.25f);
    o->oJawWay += o->oForwardVel;
    for (k = 0; k < 3; k++) {
        (&o->oPosX)[k] = p[k] + (q[k] - p[k]) * f;
    }
    o->oPosY += JAW_RADIUS;
    o->oMoveAngleYaw = o->oTimer == 0 ? atan2s(q[2] - p[2], q[0] - p[0]) : approach_s16_symmetric(o->oMoveAngleYaw, atan2s(q[2] - p[2], q[0] - p[0]), 0x300);
    o->oFaceAngleYaw = o->oMoveAngleYaw;
    o->oFaceAnglePitch += o->oForwardVel / JAW_RADIUS * 10430.0f; // rolls without slipping
    if (o->oTimer % 12 == 0) {
        cur_obj_play_sound_2(SOUND_GENERAL2_SPINDEL_ROLL);
    }
    obj_set_hitbox(o, &sJawbreakerHitbox);
    cur_obj_become_tangible();
    o->oInteractStatus = 0;
}

/* -- gumdrop bumper on the slide ------------------------------------------------------------------------------------- */
#define oBumperWait OBJECT_FIELD_S32(0x1D)

/** Throws Mario past itself, never back up the slide, so that nobody gets caught between two of them. */
void bhv_sss_bumper_loop(void) {
    struct MarioState *m = gMarioState;
    f32 dx = m->pos[0] - o->oPosX, dy = m->pos[1] - o->oPosY, dz = m->pos[2] - o->oPosZ;
    f32 distance = sqrtf(dx * dx + dz * dz);

    if (o->oBumperWait > 0) {
        o->oBumperWait--;
    }
    if (distance < 205.0f && dy > -120.0f && dy < 190.0f && distance > 1.0f) {
        f32 nx = dx / distance, nz = dz / distance;
        f32 speed = sqrtf(sqr(m->vel[0]) + sqr(m->vel[2]));

        m->pos[0] = o->oPosX + nx * 206.0f;
        m->pos[2] = o->oPosZ + nz * 206.0f;
        if (o->oBumperWait == 0 && speed > 6.0f) {
            f32 side = m->vel[0] * -nz + m->vel[2] * nx > 0.0f ? 1.0f : -1.0f;
            f32 x = nx * 0.75f - nz * side, z = nz * 0.75f + nx * side; // along its flank and a bit away from it
            f32 v = MAX(speed * 0.72f, 24.0f) / 1.25f;
            s16 yaw = atan2s(z, x);

            m->vel[0] = m->slideVelX = x * v;
            m->vel[2] = m->slideVelZ = z * v;
            m->slideYaw = yaw;
            if (!(m->action & ACT_FLAG_BUTT_OR_STOMACH_SLIDE)) {
                m->faceAngle[1] = yaw;
            }
            m->forwardVel = v * 1.25f;
            o->oWobbleVel = -0.22f;
            o->oBumperWait = 12;
            cur_obj_play_sound_2(SOUND_GENERAL_BOING2);
            set_camera_shake_from_hit(SHAKE_SMALL_DAMAGE);
        }
    }
    wobble_step(0.25f, 0.12f);
    scale_squashed(1.0f + CLAMP(o->oWobble, -0.5f, 0.5f));
}

/* -- doughnut ------------------------------------------------------------------------------------------------------- */
#define oDoughnutSide OBJECT_FIELD_F32(0x1B)
#define oDoughnutPaid OBJECT_FIELD_S32(0x1C)

void bhv_sss_doughnut_loop(void) {
    f32 *pos = gMarioState->pos;
    f32 dx = pos[0] - o->oPosX, dy = pos[1] + 60.0f - o->oPosY, dz = pos[2] - o->oPosZ;
    f32 s = sins(o->oFaceAngleYaw), c = coss(o->oFaceAngleYaw);
    f32 side = dx * s + dz * c, across = dx * c - dz * s;

    if (o->oTimer > 1 && side * o->oDoughnutSide < 0.0f && ABS(side) < 200.0f && across * across + dy * dy < sqr(390.0f)) {
        s32 i;

        for (i = 0; i < 8; i++) {
            struct Object *sparkle = spawn_object(o, MODEL_NONE, bhvSparkleSpawn);

            sparkle->oPosX += c * 330.0f * sins(i * 0x2000);
            sparkle->oPosY += 330.0f * coss(i * 0x2000);
            sparkle->oPosZ -= s * 330.0f * sins(i * 0x2000);
        }
        play_sound(SOUND_GENERAL2_RIGHT_ANSWER, gGlobalSoundSource);
        if (!o->oDoughnutPaid) {
            o->oDoughnutPaid = TRUE;
            o->oNumLootCoins = 5;
            obj_spawn_loot_yellow_coins(o, 5, 20.0f);
        }
    }
    o->oDoughnutSide = side;
}

/* -- the burnt bully ------------------------------------------------------------------------------------------------ *
 * A Big Bully who isn't done after one bath: twice he jumps back out of the fudge, a bit bigger and a bit quicker.     *
 * The fight is the original's. His looks are his own: a sandwich biscuit that rocks along on two feet of chocolate,   *
 * which are objects too. There is only one of him, so what only his looks need lies in plain variables.               */
#define oBossDunks OBJECT_FIELD_S32(0x21)
#define oBossAwake OBJECT_FIELD_S32(0x22)

enum { BOSS_ROARS = 110, BOSS_SIZZLES, BOSS_LEAPS, BOSS_DIES };

#define BOSS_BATHS 3
#define BOSS_LEAP_FRAMES 34

#define BOSS_SIZE(boss) (1.0f + 0.07f * (boss)->oBossDunks)
#define BOSS_MIDDLE 152.0f // above his feet

static s16 sBossStride;                // turns once for two steps
static f32 sBossStep;                  // 0: stands, 1: walks
static f32 sBossSquash, sBossSquashVel; // spring, 0 is his own shape
static s32 sBossWas;                   // his action a frame ago
static s32 sBossPuff;                  // counts frames between two puffs of smoke

void bhv_sss_bully_init(void) {
    s32 i;

    bhv_big_bully_init();
    o->oFriction = 0.945f; // slides further than his cousin, he has to get wet three times
    sBossStride = 0;
    sBossStep = sBossSquash = sBossSquashVel = 0.0f;
    sBossWas = o->oAction;
    for (i = 0; i < 2; i++) {
        spawn_object(o, MODEL_SSS_BOSS_FOOT, bhvSssBossFoot)->oBehParams2ndByte = i;
    }
}

static void boss_gets_wet(void) {
    static const s32 models[] = { MODEL_SSS_BOSS0, MODEL_SSS_BOSS1, MODEL_SSS_BOSS2 };

    cur_obj_set_model(models[MIN(o->oBossDunks, 2)]);
}

/** Leans, rocks, wobbles. Runs last, and places what is drawn by itself. */
static void boss_looks(void) {
    s32 walks = o->oAction == BULLY_ACT_PATROL || o->oAction == BULLY_ACT_CHASE_MARIO || o->oAction == BULLY_ACT_BACK_UP;
    s32 pawing = o->oAction == BULLY_ACT_CHASE_MARIO && o->oTimer < 10; // before each charge
    s16 yaw = (o->oFlags & OBJ_FLAG_SET_FACE_YAW_TO_MOVE_YAW) ? o->oMoveAngleYaw : o->oFaceAngleYaw;
    f32 size = BOSS_SIZE(o), height, *pos = o->header.gfx.pos;
    s32 pitch = 0;

    sBossStride += pawing ? 0x2000 : (s16) (CLAMP(o->oForwardVel, 0.0f, 40.0f) * 300.0f);
    sBossStep += ((walks ? 1.0f : 0.0f) - sBossStep) * 0.3f;
    if (o->oAction != sBossWas) {
        if (o->oAction == BULLY_ACT_KNOCKBACK) { // a bit of him crumbles away
            sBossSquashVel = -0.13f;
            burst(MODEL_SSS_RAFT_BIT, 4 + 2 * o->oBossDunks, 15.0f, 0.15f);
        } else if (sBossWas == BOSS_LEAPS) {
            sBossSquashVel = -0.21f;
        }
        sBossWas = o->oAction;
    }
    switch (o->oAction) {
        case BULLY_ACT_CHASE_MARIO:
            pitch = pawing ? -0x500 : 0x980;
            break;
        case BULLY_ACT_KNOCKBACK:
            pitch = -(s32) (MIN(o->oForwardVel, 40.0f) * 0x4C);
            break;
        case BULLY_ACT_BACK_UP:
            pitch = -0x300;
            break;
        case BOSS_ROARS:
            pitch = o->oTimer < 12 ? -0x900 : 0x500;
            if (o->oTimer == 15 || o->oTimer == 30) {
                sBossSquashVel = -0.11f;
            }
            break;
    }
    if (o->oAction == BOSS_LEAPS) { // two somersaults
        o->oFaceAnglePitch = (s16) -(o->oTimer * 0x20000 / BOSS_LEAP_FRAMES);
    } else {
        o->oFaceAnglePitch = (s16) o->oFaceAnglePitch + (pitch - (s16) o->oFaceAnglePitch) / 3;
    }
    o->oFaceAngleRoll = sins(sBossStride) * 0x4C0 * sBossStep;
    if (o->oAction == BOSS_SIZZLES || o->oAction == BOSS_DIES) {
        o->oFaceAngleRoll = (random_float() - 0.5f) * 0x900;
    }

    sBossSquashVel += -sBossSquash * 0.30f - sBossSquashVel * 0.24f;
    sBossSquash = CLAMP(sBossSquash + sBossSquashVel, -0.4f, 0.4f);
    height = 1.0f + sBossSquash;
    obj_scale_xyz(o, size / sqrtf(height), size * height, size / sqrtf(height));

    vec3f_copy(pos, &o->oPosX);
    pos[1] += ABS(sins(sBossStride)) * 12.0f * sBossStep + 4.0f;
    if (o->oAction == BOSS_LEAPS) { // turns round his middle
        f32 r = BOSS_MIDDLE * size;

        pos[0] -= sins(yaw) * sins(o->oFaceAnglePitch) * r;
        pos[1] += r - coss(o->oFaceAnglePitch) * r;
        pos[2] -= coss(yaw) * sins(o->oFaceAnglePitch) * r;
    }
    vec3s_set(o->header.gfx.angle, o->oFaceAnglePitch, yaw, o->oFaceAngleRoll);

    if (++sBossPuff % 14 == 0 && o->oDistanceToMario < 5000.0f && o->oAction != BOSS_DIES) { // still smokes from the oven
        struct Object *puff = throw_debris(MODEL_SMOKE, random_u16(), 2.0f, 5.0f, 0.0f, 0.9f, 26);

        puff->oPosY += 250.0f * size;
    }
}

void bhv_sss_boss_foot_loop(void) {
    struct Object *boss = o->parentObj;
    f32 side = o->oBehParams2ndByte ? 1.0f : -1.0f, size, x, y, z, reach;
    s16 phase = sBossStride + (o->oBehParams2ndByte ? 0x8000 : 0), yaw;

    if (!(boss->activeFlags & ACTIVE_FLAG_ACTIVE) || boss->behavior != segmented_to_virtual(bhvSssBully)) {
        obj_mark_for_deletion(o);
        return;
    }
    size = BOSS_SIZE(boss);
    yaw = boss->header.gfx.angle[1];
    x = side * 50.0f;
    y = MAX(coss(phase), 0.0f) * 30.0f * sBossStep;
    z = sins(phase) * 42.0f * sBossStep;
    o->oFaceAnglePitch = -(s32) (sins(phase) * 0xC00 * sBossStep);
    if (boss->oAction == BULLY_ACT_KNOCKBACK) { // heels dug in
        reach = MIN(boss->oForwardVel, 40.0f) / 40.0f;
        z += 48.0f * reach;
        o->oFaceAnglePitch = -(s32) (0x1400 * reach);
    } else if (boss->oAction == BOSS_LEAPS) { // goes round with him
        s16 pitch = boss->oFaceAnglePitch;

        z = -BOSS_MIDDLE * sins(pitch);
        y = BOSS_MIDDLE - BOSS_MIDDLE * coss(pitch);
        o->oFaceAnglePitch = pitch;
    }
    o->oPosX = boss->oPosX + (x * coss(yaw) + z * sins(yaw)) * size;
    o->oPosY = boss->oPosY + y * size;
    o->oPosZ = boss->oPosZ + (z * coss(yaw) - x * sins(yaw)) * size;
    o->oFaceAngleYaw = yaw + (s32) (side * 0x700);
    cur_obj_scale(size);
}

static void boss_music(s32 on) {
    if (on != o->oBossAwake) {
        o->oBossAwake = on;
        if (on) {
            play_music(SEQ_PLAYER_LEVEL, SEQUENCE_ARGS(4, SEQ_EVENT_BOSS), 0);
        } else {
            stop_background_music(SEQUENCE_ARGS(4, SEQ_EVENT_BOSS));
        }
    }
}

static void boss_steps(void) {
    f32 dx, dz, r;
    s32 asleep = !o->oBossAwake;

    if (asleep && o->oAction == BULLY_ACT_PATROL && sqr(gMarioObject->oPosX - o->oHomeX) + sqr(gMarioObject->oPosZ - o->oHomeZ) < sqr(960.0f)
        && gMarioObject->oPosY < o->oHomeY + 200.0f) { // a foot on his biscuit
        o->oAction = BOSS_ROARS;
        return;
    }
    bhv_bully_loop();
    o->header.gfx.node.flags &= ~GRAPH_RENDER_INVISIBLE; // the original hides him too soon
    if (o->oAction == BULLY_ACT_CHASE_MARIO) {
        if (asleep) {
            o->oAction = BOSS_ROARS;
        } else if (o->oTimer >= 10) {
            o->oPosX += sins(o->oMoveAngleYaw) * 2.5f * o->oBossDunks;
            o->oPosZ += coss(o->oMoveAngleYaw) * 2.5f * o->oBossDunks;
        }
    }
    dx = o->oPosX - o->oHomeX;
    dz = o->oPosZ - o->oHomeZ;
    r = sqrtf(dx * dx + dz * dz);
    if (r > 950.0f && o->oPosY > o->oHomeY - 30.0f) { // the wafer that leads ashore is not for him
        struct Surface *floor;

        find_floor(o->oPosX + dx / r * 60.0f, o->oPosY, o->oPosZ + dz / r * 60.0f, &floor);
        if (floor != NULL && floor->type != SURFACE_BURNING) {
            r = MAX(r - 45.0f, 945.0f) / r;
            o->oPosX = o->oHomeX + dx * r;
            o->oPosZ = o->oHomeZ + dz * r;
        }
    }
    if (o->oAction == BULLY_ACT_LAVA_DEATH) {
        o->oAction = ++o->oBossDunks < BOSS_BATHS ? BOSS_SIZZLES : BOSS_DIES;
        cur_obj_play_sound_2(SOUND_OBJ2_LARGE_BULLY_ATTACKED);
        cur_obj_become_intangible();
        boss_gets_wet();
        spawn_mist_particles_variable(0, 0, 40.0f);
        o->oForwardVel = 0.0f;
        o->oBullyPrevX = o->oPosX;
        o->oBullyPrevY = o->oPosY;
        o->oBullyPrevZ = o->oPosZ;
    }
}

void bhv_sss_bully_loop(void) {
    f32 *mario = gMarioState->pos;
    f32 t;

    if (sqr(mario[0] - o->oHomeX) + sqr(mario[2] - o->oHomeZ) > sqr(2600.0f)) {
        boss_music(FALSE); // Mario has gone away
    }
    switch (o->oAction) {
        case BOSS_ROARS:
            obj_turn_toward_object(o, gMarioObject, 16, 0x800);
            o->oForwardVel = 0.0f;
            if (o->oTimer == 0) {
                boss_music(TRUE);
                cur_obj_init_animation(1);
            }
            if (o->oTimer == 12) {
                cur_obj_play_sound_2(SOUND_OBJ2_BOSS_DIALOG_GRUNT);
            }
            o->oPosY = o->oHomeY + 90.0f * ABS(sins(o->oTimer * 0x8000 / 15)); // stamps twice
            if (o->oTimer == 15 || o->oTimer == 30) {
                cur_obj_play_sound_2(SOUND_OBJ_THWOMP);
                cur_obj_shake_screen(SHAKE_POS_SMALL);
                spawn_mist_particles();
            }
            if (o->oTimer >= 30) {
                o->oPosY = o->oHomeY;
                o->oAction = BULLY_ACT_CHASE_MARIO;
            }
            break;

        case BOSS_SIZZLES:
            o->oPosY = o->oBullyPrevY - MIN(o->oTimer, 20) * 7.0f;
            if (o->oTimer % 6 == 0) {
                struct Object *smoke = spawn_object(o, MODEL_SMOKE, bhvBobombBullyDeathSmoke);

                smoke->oPosY += 120.0f;
                smoke->oForwardVel = random_float() * 10.0f;
                cur_obj_play_sound_2(SOUND_OBJ_BULLY_EXPLODE_2);
            }
            if (o->oTimer >= 34) {
                cur_obj_play_sound_2(SOUND_OBJ_KING_BOBOMB_JUMP);
                burst(MODEL_SSS_BUBBLE, 12, 24.0f, 0.22f);
                o->oBullyPrevY = o->oPosY;
                o->oAction = BOSS_LEAPS;
            }
            break;

        case BOSS_LEAPS:
            t = (f32) o->oTimer / BOSS_LEAP_FRAMES;
            o->oPosX = o->oBullyPrevX + (o->oHomeX - o->oBullyPrevX) * t;
            o->oPosY = o->oBullyPrevY + (o->oHomeY - o->oBullyPrevY) * t + 520.0f * 4.0f * t * (1.0f - t);
            o->oPosZ = o->oBullyPrevZ + (o->oHomeZ - o->oBullyPrevZ) * t;
            obj_turn_toward_object(o, gMarioObject, 16, 0xC00);
            o->oFaceAngleYaw = o->oMoveAngleYaw;
            if (o->oTimer % 3 == 0) {
                throw_debris(MODEL_SSS_BUBBLE, random_u16(), 3.0f, 0.0f, -3.0f, 0.2f, 30);
            }
            if (o->oTimer >= BOSS_LEAP_FRAMES) {
                cur_obj_play_sound_2(SOUND_OBJ_THWOMP);
                cur_obj_shake_screen(SHAKE_POS_MEDIUM);
                spawn_mist_particles_variable(0, 0, 60.0f);
                burst(MODEL_SSS_BUBBLE, 14, 20.0f, 0.18f);
                o->oNumLootCoins = 3;
                obj_spawn_loot_yellow_coins(o, 3, 20.0f);
                o->oMoveAngleYaw = o->oFaceAngleYaw;
                o->oVelY = 0.0f;
                o->oBullyKBTimerAndMinionKOCounter = 0;
                cur_obj_scale(BOSS_SIZE(o));
                bhv_big_bully_init(); // hitbox of his new size
                o->oFriction = 0.945f;
                cur_obj_become_tangible();
                o->oInteractStatus = 0;
                o->oAction = BOSS_ROARS;
            }
            break;

        case BOSS_DIES:
            if (obj_lava_death() == TRUE) {
                boss_music(FALSE);
                spawn_mist_particles();
                burst(MODEL_SSS_SHARD, 14, 26.0f, 0.5f);
                spawn_default_star(o->oHomeX, o->oHomeY + 250.0f, o->oHomeZ);
            }
            break;

        default:
            boss_steps();
            break;
    }
    if (o->activeFlags & ACTIVE_FLAG_ACTIVE) {
        boss_looks();
    }
}

/* -- the river itself ------------------------------------------------------------------------------------------------ */
#define oFudgeAt     OBJECT_FIELD_S32(0x1B) // point of the river that is nearest to Mario
#define oFudgeBounce OBJECT_FIELD_S32(0x1C) // Mario has just burnt his feet in the Swiss roll

static void spawn_bubble(f32 x, f32 y, f32 z) {
    struct Object *bubble = spawn_object(o, MODEL_SSS_BUBBLE, bhvSssBubble);

    bubble->oPosX = x;
    bubble->oPosY = y - 4.0f;
    bubble->oPosZ = z;
    bubble->oHealth = 35 + random_u16() % 90; // percent of the model
    obj_scale(bubble, 0.01f);
}

/** Is Mario in the tunnel of the Swiss roll, 17 degrees from the z axis and 1990 long? */
static s32 in_swiss_roll(f32 margin) {
    f32 *pos = gMarioState->pos;
    f32 x = pos[0] + 4589.0f, z = pos[2] - 5751.0f; // from its middle

    return pos[1] < 650.0f && ABS(x * 0.292f + z * 0.956f) < 1000.0f + margin && ABS(x * 0.956f - z * 0.292f) < 720.0f;
}

#define TUNNEL_BOUNCE 48.0f

/**
 * Burnt feet throw Mario 1100 high. Below the roof of the Swiss roll that ended in the fudge again and again. In there he goes
 * less high, sets off where the stick points once he is above the ledges, and comes down on what he flies over.
 */
static void tunnel_bounce(void) {
    struct MarioState *m = gMarioState;

    if (m->action != ACT_LAVA_BOOST || !in_swiss_roll(0.0f)) {
        o->oFudgeBounce = FALSE;
    } else if (m->vel[1] > TUNNEL_BOUNCE) {
        m->vel[1] = TUNNEL_BOUNCE;
        mario_set_forward_vel(m, 0.0f); // the side of a ledge would throw him back
        o->oFudgeBounce = TRUE;
    } else if (o->oFudgeBounce) {
        if (m->vel[1] < 30.0f) {
            o->oFudgeBounce = FALSE;
            if (m->intendedMag > 8.0f) {
                m->faceAngle[1] = m->intendedYaw;
                mario_set_forward_vel(m, 16.0f);
            }
        }
    } else if (m->floor != NULL && m->floor->type != SURFACE_BURNING) {
        mario_set_forward_vel(m, m->forwardVel * 0.6f);
    }
}

/** Sits in the river next to Mario: its sound, and slow bubbles between the rafts and the banks. */
void bhv_sss_fudge_loop(void) {
    f32 *mario = gMarioState->pos, best = 1e12f;
    s32 i;

    tunnel_bounce();
    if (o->oTimer % 8 == 0) {
        for (i = 0; i < sss_raft_path_count; i++) {
            f32 d = sqr(sss_raft_path[i][0] - mario[0]) + sqr(sss_raft_path[i][2] - mario[2]);

            if (d < best) {
                best = d;
                o->oFudgeAt = i;
            }
        }
        vec3f_copy(&o->oPosX, sss_raft_path[o->oFudgeAt]);
        o->oDistanceToMario = sqrtf(best);
    }
    if (o->oDistanceToMario > 4000.0f) {
        return;
    }
    cur_obj_play_sound_1(o->oFudgeAt > sss_raft_path_count - 20 ? SOUND_ENV_WATERFALL2 : SOUND_ENV_MOVINGSAND);
    if (o->oTimer % 5 == 0 && !in_swiss_roll(300.0f)) { // steam, over as much of the river as one sees from here
        struct Object *steam = throw_debris(MODEL_SMOKE, random_u16(), 1.5f, 5.0f, 0.0f, 4.5f + 3.0f * random_float(), 60);

        i = CLAMP(o->oFudgeAt + (s32) (random_float() * 260.0f) - 130, 0, sss_raft_path_count - 1);
        steam->oPosX = sss_raft_path[i][0] + (random_float() - 0.5f) * 800.0f;
        steam->oPosY = sss_raft_path[i][1] + 30.0f;
        steam->oPosZ = sss_raft_path[i][2] + (random_float() - 0.5f) * 800.0f;
        steam->oOpacity = 110;
    }
    if (o->oTimer % 5 == 0) {
        i = o->oFudgeAt + (s32) (random_float() * 50.0f) - 25;
        if (i >= 0 && i < sss_raft_path_count - 1) {
            const f32 *p = sss_raft_path[i], *q = sss_raft_path[i + 1];
            s16 yaw = atan2s(q[2] - p[2], q[0] - p[0]) + ((random_u16() & 1) ? 0x4000 : -0x4000);
            f32 side = 300.0f + 200.0f * random_float();

            spawn_bubble(p[0] + sins(yaw) * side, p[1], p[2] + coss(yaw) * side);
        } else { // the lake round the burnt biscuit
            s16 yaw = random_u16();
            f32 r = 1080.0f + 300.0f * random_float();

            spawn_bubble(-4150.0f + sins(yaw) * r, 60.0f, -4550.0f + coss(yaw) * r);
        }
    }
}

void bhv_sss_bubble_loop(void) {
    f32 size = o->oHealth / 100.0f, t = MIN(o->oTimer / 26.0f, 1.0f);

    if (o->oTimer < 30) {
        obj_scale_xyz(o, size * (0.35f + 0.65f * t), size * t * (1.0f + 0.1f * sins(o->oTimer * 0x1400)), size * (0.35f + 0.65f * t));
        return;
    }
    burst(MODEL_SSS_BUBBLE, 3, 7.0f, size * 0.16f);
    if (lateral_dist_between_objects(o, gMarioObject) < 1500.0f) {
        create_sound_spawner(SOUND_GENERAL_QUIET_BUBBLE);
    }
    obj_mark_for_deletion(o);
}

/* -- camera --------------------------------------------------------------------------------------------------------- */

/**
 * The camera of area 1 circles outside Mario and looks at the cake. Behind something big (between it and the cake) it would
 * sit inside that thing, so there it follows Mario instead, until he comes out on the other side. The same on a raft, where
 * one wants to see what comes next, and on top of the cake.
 */
static const struct {
    f32 x, z, radius, top;
} sBigThings[] = {
    { 900, -6450, 960, 640 },   // teacup
    { 4000, -4100, 930, 1100 }, // gingerbread house
    { 5350, 700, 1000, 1100 },  // the big scoop
    { 6490, 2107, 520, 880 },   { 6743, -275, 520, 910 }, { 3900, 2350, 460, 520 }, // the small ones
    { 2950, 2600, 300, 260 },   // the lost cone
    { 2450, 3850, 560, 700 },   // slice of cake
    { -6150, 1000, 560, 330 },  { -6750, 250, 600, 580 }, { -6850, -700, 600, 860 }, // bars of chocolate
    { -4784, 5115, 960, 850 },  { -4589, 5751, 960, 850 },  { -4395, 6387, 960, 850 }, // Swiss roll
};

/** Is there something big between Mario and a camera that stands in the direction (outX, outZ) from him? */
static s32 camera_would_be_inside(f32 outX, f32 outZ, f32 margin) {
    f32 *pos = gMarioState->pos;
    u32 i;

    for (i = 0; i < ARRAY_COUNT(sBigThings); i++) {
        f32 dx = sBigThings[i].x - pos[0], dz = sBigThings[i].z - pos[2], r = sBigThings[i].radius + margin;
        f32 along = dx * outX + dz * outZ, aside = dx * outZ - dz * outX;

        if (along > 0.0f && along < 1200.0f + r && aside > -r && aside < r && pos[1] + 100.0f < sBigThings[i].top
            && dx * dx + dz * dz > sBigThings[i].radius * sBigThings[i].radius * 0.6f) { // not when he is inside
            return TRUE;
        }
    }
    return FALSE;
}

/** In the tunnel of the Swiss roll or on top of the cake, where every step over the middle would whirl the camera round. */
static s32 circling_is_no_good(f32 margin) {
    f32 *pos = gMarioState->pos;

    if (pos[1] > 2750.0f - margin && sqr(pos[0]) + sqr(pos[2] + 2300.0f) < sqr(950.0f + margin)) {
        return TRUE;
    }
    return in_swiss_roll(margin);
}

#define oLakituRide OBJECT_FIELD_S32(0x1B) // rises while Mario rides on rafts, falls when he has left them

void bhv_sss_lakitu_loop(void) {
    f32 *pos = gMarioState->pos;
    struct Object *platform = gMarioObject->platform;
    s16 outward = atan2s(pos[2] - gCamera->areaCenZ, pos[0] - gCamera->areaCenX);
    s16 yaw = atan2s(gCamera->pos[2] - pos[2], gCamera->pos[0] - pos[0]); // C buttons and running turn it away from "outward"

    if (o->oTimer > 30 && !(gMarioState->action & ACT_FLAG_INTANGIBLE)) { // greeted once is enough, not each time he comes back from the slide
        gCurrentArea->dialog[0] = (u8) DIALOG_NONE;
    }
    if (platform != NULL && platform->behavior == segmented_to_virtual(bhvSssRaft)) {
        o->oLakituRide = MIN(o->oLakituRide + 3, 75);
    } else if (o->oLakituRide > 0) {
        o->oLakituRide--;
    }

    { // on the burnt biscuit the camera circles round that, so that the bully is always in front of it
        s32 inArena = sqr(pos[0] + 4150.0f) + sqr(pos[2] + 4550.0f) < sqr(1130.0f);

        gCamera->areaCenX += ((inArena ? -4150.0f : 0.0f) - gCamera->areaCenX) * 0.12f;
        gCamera->areaCenZ += ((inArena ? -4550.0f : -2300.0f) - gCamera->areaCenZ) * 0.12f;
    }

    // Only the area's own mode is changed; swimming, cannons and C-up have theirs, and camera_course_processing does the rest.
    if (gCamera->defMode == CAMERA_MODE_RADIAL) {
        if (o->oLakituRide > 45 || circling_is_no_good(0.0f) || camera_would_be_inside(sins(outward), coss(outward), 70.0f)
            || (o->oTimer > 60 && camera_would_be_inside(sins(yaw), coss(yaw), 0.0f))) {
            gCamera->defMode = gLakituState.defMode = CAMERA_MODE_FREE_ROAM;
            if (gCamera->mode == CAMERA_MODE_RADIAL && gCamera->cutscene == 0) {
                set_camera_mode(gCamera, CAMERA_MODE_FREE_ROAM, 30); // quicker than the usual two seconds
            }
            o->oTimer = 0;
        }
    } else if (o->oTimer > 45 && o->oLakituRide == 0 && !circling_is_no_good(150.0f) && !camera_would_be_inside(sins(outward), coss(outward), 220.0f)
               && !camera_would_be_inside(sins(outward + DEGREES(35)), coss(outward + DEGREES(35)), 0.0f)
               && !camera_would_be_inside(sins(outward - DEGREES(35)), coss(outward - DEGREES(35)), 0.0f)) {
        gCamera->defMode = gLakituState.defMode = CAMERA_MODE_RADIAL;
        o->oTimer = 0;
    }
}
