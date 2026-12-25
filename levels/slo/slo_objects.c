#include <libultraship.h>
#include "sm64.h"
#include "types.h"
#include "behavior_data.h"
#include "model_ids.h"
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
#include "game/mario_step.h"
#include "game/object_helpers.h"
#include "game/object_list_processor.h"
#include "game/platform_displacement.h"
#include "game/save_file.h"
#include "game/spawn_sound.h"
#include "game/obj_behaviors.h"
#include "slo_assets.h"
#include "slo_objects.h"
#include "slo_plan.h"

#define o gCurrentObject

#define oSloRider   OBJECT_FIELD_S32(0x1B) // Mario belongs to this machine: stands on it or jumped up from it
#define oSloLoad    OBJECT_FIELD_S32(0x1C) // Mario stood on it in the last frame
#define oSloPhase   OBJECT_FIELD_F32(0x1D)
#define oSloSink    OBJECT_FIELD_F32(0x1E) // spring under Mario's weight
#define oSloSinkVel OBJECT_FIELD_F32(0x1F)
#define oSloSpeed   OBJECT_FIELD_F32(0x20)
#define oSloCount   OBJECT_FIELD_S32(0x21)
#define oSloSize    OBJECT_FIELD_F32(0x22)

#define SLO_POND_Y 276
#define DEG(x) ((s32)((x) * 65536.0f / 360.0f))

/* ------------------------------------------------------------------ *
 * Helpers                                                              *
 * ------------------------------------------------------------------ */

static s32 mario_stands_here(void) {
    return gMarioObject->platform == o;
}

static f32 mario_distance_xz(f32 x, f32 z) {
    f32 dx = gMarioObject->oPosX - x;
    f32 dz = gMarioObject->oPosZ - z;

    return sqrtf(dx * dx + dz * dz);
}

/** Moves the machine and publishes the change, so that Mario rides along. */
static void machine_move(f32 x, f32 y, f32 z, s32 pitch, s32 yaw, s32 roll) {
    o->oVelX = x - o->oPosX;
    o->oVelY = y - o->oPosY;
    o->oVelZ = z - o->oPosZ;
    o->oAngleVelPitch = (s16)(pitch - o->oFaceAnglePitch);
    o->oAngleVelYaw = (s16)(yaw - o->oFaceAngleYaw);
    o->oAngleVelRoll = (s16)(roll - o->oFaceAngleRoll);
    o->oPosX = x;
    o->oPosY = y;
    o->oPosZ = z;
    o->oFaceAnglePitch = (s16) pitch;
    o->oFaceAngleYaw = (s16) yaw;
    o->oFaceAngleRoll = (s16) roll;
}

/** Puts it somewhere else at once: nobody rides along. */
static void machine_place(f32 x, f32 y, f32 z, s32 pitch, s32 yaw, s32 roll) {
    machine_move(x, y, z, pitch, yaw, roll);
    o->oVelX = o->oVelY = o->oVelZ = 0.0f;
    o->oAngleVelPitch = o->oAngleVelYaw = o->oAngleVelRoll = 0;
}

/**
 * The small worlds pull Mario along even while he jumps: as long as he is within `radius` of the machine he took off
 * from, he keeps its motion. Without this, a jump on the spot would end in the void behind it. Call after machine_move().
 */
static void machine_carry_airborne_mario(f32 radius, f32 below, f32 above) {
    f32 dy = gMarioObject->oPosY - o->oPosY;

    if (mario_stands_here()) {
        o->oSloRider = TRUE; // platform displacement does the rest
    } else if (o->oSloRider) {
        if (gMarioObject->platform != NULL || !(gMarioState->action & ACT_FLAG_AIR) || dy < -below || dy > above
            || mario_distance_xz(o->oPosX, o->oPosZ) > radius) {
            o->oSloRider = FALSE;
        } else {
            apply_platform_displacement(TRUE, o);
        }
    }
}

/** How fast Mario was in the frame before: 0 on the ground, down to -75 in a fall. */
static f32 mario_last_vel_y(void) {
    static u32 sFrame;
    static f32 sNow, sLast;

    if (sFrame != gGlobalTimer) {
        sFrame = gGlobalTimer;
        sLast = sNow;
        sNow = (gMarioState->action & ACT_FLAG_AIR) ? gMarioState->vel[1] : 0.0f;
    }
    return sLast;
}

/** Something hanging or floating dips when Mario lands on it. Returns the offset of the height. */
static f32 machine_dip(f32 weight, f32 impact) {
    s32 load = mario_stands_here();
    f32 fall = mario_last_vel_y();

    if (load && !o->oSloLoad && fall < 0.0f) {
        o->oSloSinkVel += impact * fall / 50.0f;
    }
    o->oSloLoad = load;
    o->oSloSinkVel += ((load ? -weight : 0.0f) - o->oSloSink) * 0.03f - o->oSloSinkVel * 0.12f;
    o->oSloSink += o->oSloSinkVel;
    return o->oSloSink;
}

static f32 smooth(f32 t) {
    if (t <= 0.0f) {
        return 0.0f;
    }
    return t >= 1.0f ? 1.0f : t * t * (3.0f - 2.0f * t);
}

/** For the big wheels: their middle is far from the rim that makes the noise. */
static void play_sound_on_wheel(s32 sound, f32 r0, f32 r1, f32 y0, f32 y1) {
    f32 r = mario_distance_xz(o->oPosX, o->oPosZ);

    if (r > r0 && r < r1 && gMarioObject->oPosY > y0 && gMarioObject->oPosY < y1) {
        play_sound(sound, gGlobalSoundSource);
    }
}

/** A spark that shrinks away: trails of the comet and the meteors, light of the stars. */
static struct Object *spawn_ember(f32 x, f32 y, f32 z, f32 size, s32 life) {
    struct Object *ember = spawn_object(o, MODEL_SLO_GLOW, bhvSloEmber);

    ember->oPosX = x;
    ember->oPosY = y;
    ember->oPosZ = z;
    ember->oSloSize = size;
    ember->oSloCount = life;
    obj_scale(ember, size);
    return ember;
}

void bhv_slo_ember_loop(void) {
    f32 left = 1.0f - (f32) o->oTimer / o->oSloCount;

    if (left <= 0.0f) {
        obj_mark_for_deletion(o);
        return;
    }
    o->oPosY += o->oVelY;
    cur_obj_scale(o->oSloSize * left);
}

static void spawn_sparkles(s32 count, f32 spread, f32 offsetY) {
    s32 i;

    for (i = 0; i < count; i++) {
        struct Object *sparkle = spawn_object(o, MODEL_NONE, bhvSparkleSpawn);

        sparkle->oPosX += random_f32_around_zero(spread);
        sparkle->oPosY += offsetY + random_f32_around_zero(spread * 0.5f);
        sparkle->oPosZ += random_f32_around_zero(spread);
    }
}

/* ------------------------------------------------------------------ *
 * 1. The toothed ring: turns 30 degrees at a time, to and fro, so that  *
 *    the steps on it never pass under the arms at 120 and 240 degrees.  *
 *    A short pull back announces the turn.                              *
 * ------------------------------------------------------------------ */
#define RING_REST 70
#define RING_PULL 10
#define RING_TURN 30

static s16 sRingYaw;
static const s8 sRingStops[] = { 0, 1, 2, 1, 0, -1, -2, -1 };

void bhv_slo_gear_ring_loop(void) {
    s32 from = sRingStops[o->oSloCount % 8], to = sRingStops[(o->oSloCount + 1) % 8];
    f32 t = 0.0f;

    if (o->oTimer >= RING_REST) {
        s32 time = o->oTimer - RING_REST;

        if (time == 0) {
            play_sound_on_wheel(SOUND_GENERAL2_ROTATING_BLOCK_ALERT, 0.0f, 3300.0f, -100.0f, 1000.0f);
        }
        if (time < RING_PULL) {
            t = -0.05f * sins(time * 0x4000 / RING_PULL);
        } else if (time < RING_PULL + RING_TURN) {
            if (time == RING_PULL) {
                play_sound_on_wheel(SOUND_GENERAL_BIG_CLOCK, 0.0f, 3300.0f, -100.0f, 1000.0f);
            }
            t = -0.05f + 1.05f * smooth((f32)(time - RING_PULL) / RING_TURN);
        } else {
            t = 1.0f;
            o->oSloCount++;
            o->oTimer = 0;
            play_sound_on_wheel(SOUND_GENERAL_METAL_POUND, 0.0f, 2500.0f, 0.0f, 1000.0f);
            if (mario_stands_here()) {
                set_camera_shake_from_hit(SHAKE_POS_SMALL);
            }
        }
    }
    sRingYaw = DEG(30.0f * (from + (to - from) * t));
    machine_move(o->oHomeX, o->oHomeY, o->oHomeZ, 0, sRingYaw, 0);
}

void bhv_slo_gear_steps_loop(void) {
    machine_move(o->oHomeX, o->oHomeY, o->oHomeZ, 0, sRingYaw, 0); // the ring comes first in the object list
}

/* ------------------------------------------------------------------ *
 * 2. The hand of the great clock: six degrees every second.            *
 *    Hop on, or be pushed round the dial.                              *
 * ------------------------------------------------------------------ */
void bhv_slo_clock_hand_loop(void) {
    f32 t = 1.0f;

    if (o->oTimer < 9) {
        static const f32 sTick[] = { 0.0f, 0.18f, 0.5f, 0.84f, 1.08f, 1.1f, 1.04f, 0.98f, 1.0f };

        t = sTick[o->oTimer];
    }
    if (o->oTimer == 0) {
        f32 dx = 2650.0f * sins(o->oFaceAngleYaw) - gMarioObject->oPosX;
        f32 dz = 2650.0f * coss(o->oFaceAngleYaw) - gMarioObject->oPosZ;

        if (dx * dx + dz * dz < 1300.0f * 1300.0f) {
            play_sound_on_wheel(SOUND_GENERAL2_ROTATING_BLOCK_CLICK, 2300.0f, 3200.0f, -50.0f, 500.0f);
        }
    }
    // clockwise as seen from above: from XII over III to VI the angle falls
    machine_move(o->oHomeX, o->oHomeY, o->oHomeZ, 0, DEG(-6.0f * (o->oSloCount + t)) + o->oMoveAngleYaw, 0);
    if (o->oTimer >= 29) {
        o->oTimer = -1;
        o->oSloCount = (o->oSloCount + 1) % 60;
    }
}

/* ------------------------------------------------------------------ *
 * 3. The mobile: three arms on the mast, a small world hangs from each. *
 *    The worlds are objects of their own (second byte 0-2).             *
 * ------------------------------------------------------------------ */
#define MOBILE_TURN 42 // per frame: 52 seconds for one round

static s16 sMobileYaw;

void bhv_slo_mobile_loop(void) {
    if (o->oAction == 0) {
        sMobileYaw = o->oFaceAngleYaw;
        o->oAction = 1;
    }
    sMobileYaw += MOBILE_TURN;
    o->oFaceAngleYaw = sMobileYaw;
}

void bhv_slo_mobile_world_init(void) {
    static const Collision *const sWorlds[] = { slo_world_0_collision, slo_world_1_collision, slo_world_2_collision };

    o->collisionData = (void *) sWorlds[o->oBehParams2ndByte % 3];
}

void bhv_slo_mobile_world_loop(void) {
    s16 yaw = sMobileYaw + o->oBehParams2ndByte * 0x5555;
    f32 y = o->oHomeY + machine_dip(26.0f, 7.0f);

    if (o->oAction == 0) { // first frame: to its place under the arm
        o->oAction = 1;
        machine_place(SLO_MOBILE_R * sins(yaw), y, SLO_MOBILE_R * coss(yaw), 0, yaw, 0);
        return;
    }
    if (mario_stands_here() && o->oSloRider == FALSE) {
        cur_obj_play_sound_2(SOUND_GENERAL_QUIET_POUND1);
    }
    machine_move(SLO_MOBILE_R * sins(yaw), y, SLO_MOBILE_R * coss(yaw), 0, yaw, 0);
    machine_carry_airborne_mario(420.0f, 60.0f, 900.0f);
    if (mario_distance_xz(o->oPosX, o->oPosZ) < 480.0f && absf(gMarioObject->oPosY - o->oPosY - 350.0f) < 700.0f) {
        mario_set_zone_gravity(0.6f);
    }
}

/* ------------------------------------------------------------------ *
 * 4. Little moons: float up and down, and tire under Mario's weight.   *
 *    0x00BB0000: BB = phase                                            *
 * ------------------------------------------------------------------ */
#define MOONLET_DEEP 300.0f

void bhv_slo_moonlet_loop(void) {
    f32 dip = machine_dip(20.0f, 9.0f);

    o->oSloPhase += 1.0f;
    if (mario_stands_here()) {
        if (o->oSloCount < 70) {
            o->oSloCount++;
        } else if (o->oSloSpeed > -MOONLET_DEEP) {
            if (o->oSloCount == 70) { // the first sign that it gives way
                o->oSloCount++;
                cur_obj_play_sound_2(SOUND_GENERAL_BOAT_ROCK);
                spawn_mist_particles_variable(8, -60, 20.0f);
            }
            o->oSloSpeed -= 1.8f;
        }
    } else {
        o->oSloCount = 0;
        o->oSloSpeed = approach_f32_symmetric(o->oSloSpeed, 0.0f, 3.0f);
    }
    machine_move(o->oHomeX, o->oHomeY + dip + o->oSloSpeed + 28.0f * sins((s32)(o->oSloPhase * 420.0f) + o->oBehParams2ndByte * 0x5000),
                 o->oHomeZ, DEG(2.5f) * sins((s32)(o->oSloPhase * 300.0f)), o->oFaceAngleYaw, 0);
}

/* ------------------------------------------------------------------ *
 * 5. The comet. 0x00BB0000: BB 0 waits at the dock and leaves when      *
 *    Mario is on board; BB 1 (acts 1 and 2) races by without stopping.  *
 *    Its path is a closed loop of points (slo_plan.h).                  *
 * ------------------------------------------------------------------ */
enum { COMET_DOCKED, COMET_FLYING, COMET_GONE, COMET_BACK };

#define COMET_LENGTH (SLO_COMET_POINTS * SLO_COMET_STEP)

static f32 comet_sample(f32 run, s32 what) {
    s32 i = (s32)(run / SLO_COMET_STEP);
    f32 t = run / SLO_COMET_STEP - i;
    f32 a = sCometPath[(i + SLO_COMET_POINTS - 1) % SLO_COMET_POINTS][what];
    f32 b = sCometPath[i % SLO_COMET_POINTS][what];
    f32 c = sCometPath[(i + 1) % SLO_COMET_POINTS][what];
    f32 d = sCometPath[(i + 2) % SLO_COMET_POINTS][what];

    return 0.5f * (2.0f * b + (c - a) * t + (2.0f * a - 5.0f * b + 4.0f * c - d) * t * t + (3.0f * b - a - 3.0f * c + d) * t * t * t);
}

/** Where the comet is after `run` units: place, heading, slope and how far it leans into the curve. */
static void comet_state(f32 run, Vec3f pos, s16 *pitch, s16 *yaw, s16 *roll) {
    f32 ahead = run + 200.0f, behind = run + COMET_LENGTH - 200.0f;
    f32 dx, dy, dz;
    s16 before, after;
    s32 i;

    for (i = 0; i < 3; i++) {
        pos[i] = comet_sample(run, i);
    }
    dx = comet_sample(ahead, 0) - comet_sample(behind, 0);
    dy = comet_sample(ahead, 1) - comet_sample(behind, 1);
    dz = comet_sample(ahead, 2) - comet_sample(behind, 2);
    *yaw = atan2s(dz, dx);
    *pitch = -atan2s(sqrtf(dx * dx + dz * dz), dy) / 2; // half of the real slope: Mario has to stand on it
    before = atan2s(pos[2] - comet_sample(behind, 2), pos[0] - comet_sample(behind, 0));
    after = atan2s(comet_sample(ahead, 2) - pos[2], comet_sample(ahead, 0) - pos[0]);
    *roll = -(s16)(after - before) / 2;
}

static void comet_trail(s32 many) {
    s32 i;
    f32 back = -650.0f;
    f32 s = sins(o->oFaceAngleYaw), c = coss(o->oFaceAngleYaw);

    for (i = 0; i < many; i++) {
        f32 side = random_f32_around_zero(500.0f);
        f32 along = back - random_float() * 500.0f;

        spawn_ember(o->oPosX + c * side + s * along, o->oPosY + random_f32_around_zero(160.0f), o->oPosZ - s * side + c * along,
                    0.35f + random_float() * 0.5f, 18 + (random_u16() & 15));
    }
}

void bhv_slo_comet_init(void) {
    Vec3f pos;
    s16 pitch, yaw, roll;

    comet_state(0.0f, pos, &pitch, &yaw, &roll);
    machine_place(pos[0], pos[1], pos[2], 0, yaw, 0);
    if (o->oBehParams2ndByte == 1) {
        o->oSloPhase = COMET_LENGTH * 0.35f;
        o->oAction = COMET_FLYING;
    }
}

static void comet_fly(f32 topSpeed) {
    Vec3f pos;
    s16 pitch, yaw, roll;

    o->oSloSpeed = approach_f32_symmetric(o->oSloSpeed, topSpeed, 0.6f);
    o->oSloPhase += o->oSloSpeed;
    if (o->oSloPhase >= COMET_LENGTH) {
        o->oSloPhase -= COMET_LENGTH;
        if (o->oBehParams2ndByte == 0) { // home again
            o->oSloPhase = 0.0f;
            o->oAction = COMET_DOCKED;
            cur_obj_play_sound_2(SOUND_GENERAL_ELEVATOR_MOVE_2);
        }
    }
    comet_state(o->oSloPhase, pos, &pitch, &yaw, &roll);
    machine_move(pos[0], pos[1] + machine_dip(16.0f, 5.0f), pos[2], pitch, yaw, roll);
}

void bhv_slo_comet_loop(void) {
    Vec3f pos;
    s16 pitch, yaw, roll;
    f32 size = 1.0f;

    switch (o->oAction) {
        case COMET_DOCKED: // floats beside the dock; a moment after Mario boards it wakes up
            comet_state(0.0f, pos, &pitch, &yaw, &roll);
            o->oSloSpeed = 0.0f;
            if (!mario_stands_here() && !o->oSloRider) {
                o->oTimer = 0;
            } else if (o->oTimer == 1) {
                cur_obj_play_sound_2(SOUND_GENERAL2_SWITCH_TICK_FAST);
                play_sound(SOUND_GENERAL2_RIGHT_ANSWER, gGlobalSoundSource);
                spawn_sparkles(8, 700.0f, 60.0f);
            }
            pos[1] += machine_dip(9.0f, 4.0f) + 5.0f * sins(gGlobalTimer * 700);
            if (o->oTimer > 10) { // trembles before it leaves
                pos[1] += (o->oTimer & 1) ? 3.0f : -3.0f;
                comet_trail(1);
            }
            machine_move(pos[0], pos[1], pos[2], 0, yaw, 0);
            if (o->oTimer > 40) {
                o->oAction = COMET_FLYING;
                o->oSloCount = 0;
                cur_obj_play_sound_2(SOUND_OBJ_CANNON4);
            }
            break;

        case COMET_FLYING:
            comet_fly(comet_sample(o->oSloPhase, 3) + (o->oBehParams2ndByte == 1 ? 16.0f : 0.0f));
            comet_trail(2);
            cur_obj_play_sound_1(SOUND_ENV_STAR);
            if (o->oBehParams2ndByte == 0) {
                // nobody on board any more: fade away and be back at the dock soon
                if (o->oSloRider) {
                    o->oSloCount = 0;
                } else if (++o->oSloCount > 60 && (o->oDistanceToMario > 1800.0f || o->oSloCount > 240)) {
                    o->oAction = COMET_GONE;
                }
            }
            break;

        case COMET_GONE:
            comet_fly(comet_sample(o->oSloPhase, 3));
            size = 1.0f - o->oTimer / 20.0f;
            comet_trail(3);
            if (o->oTimer >= 19) {
                comet_state(0.0f, pos, &pitch, &yaw, &roll);
                machine_place(pos[0], pos[1], pos[2], 0, yaw, 0);
                o->oSloPhase = 0.0f;
                o->oSloSpeed = 0.0f;
                size = 0.02f;
                o->oAction = COMET_BACK;
            }
            break;

        case COMET_BACK:
            size = 0.02f + 0.98f * smooth(o->oTimer / 30.0f);
            if (o->oTimer == 5) {
                cur_obj_play_sound_2(SOUND_GENERAL_SHORT_STAR);
                spawn_sparkles(10, 700.0f, 60.0f);
            }
            if (o->oTimer >= 30) {
                o->oAction = COMET_DOCKED;
            }
            break;
    }
    cur_obj_scale(size);
    if (o->oAction == COMET_DOCKED || o->oAction == COMET_FLYING) {
        machine_carry_airborne_mario(760.0f, 120.0f, 1000.0f);
        if (o->oSloRider) {
            mario_set_zone_gravity(0.6f);
            camera_set_zone_view(o->oAction == COMET_FLYING ? 450.0f : 0.0f, DEG(5));
        }
    }
}

/* ------------------------------------------------------------------ *
 * 6. The star chart. Five switches; from the last one Mario touched a   *
 *    line of light follows him like the lead of a pencil. The next star *
 *    may not be a neighbour, and he must not walk through a line that   *
 *    is drawn already: the stardust is still wet.                       *
 *    Manager: 0xAA000000, AA = star. Switch: BB = 0-4, clockwise.       *
 * ------------------------------------------------------------------ */
#define PADS 5

enum { CHART_IDLE, CHART_DONE, CHART_STAR };

static struct {
    struct Object *pad[PADS];
    struct Object *line[PADS]; // line i goes from order[i] to order[i + 1]
    struct Object *pencil;
    s8 lit[PADS];
    s8 order[PADS];
    s8 count;
    s8 pressed; // switch Mario has just stepped on, or -1
    f32 oldX, oldZ;
    f32 lift, spin;
} sChart;

void bhv_slo_star_switch_loop(void) {
    s32 me = o->oBehParams2ndByte % PADS;
    s32 lit = sChart.lit[me];

    sChart.pad[me] = o;
    if (o->oSloCount != lit) { // flat and bright, or raised and dark
        o->oSloCount = lit;
        cur_obj_set_model(lit ? MODEL_SLO_STAR_SWITCH_ON : MODEL_SLO_STAR_SWITCH);
        obj_set_collision_data(o, lit ? slo_star_switch_on_collision : slo_star_switch_collision);
        o->oSloSize = lit ? 1.25f : 0.8f;
    }
    if (mario_stands_here() && !o->oSloLoad) {
        sChart.pressed = me;
    }
    o->oSloLoad = mario_stands_here();
    // glows a little when it could be the next one
    o->oSloSize = approach_f32_symmetric(o->oSloSize, 1.0f, 0.03f);
    cur_obj_scale(o->oSloSize);
}

void bhv_slo_light_line_loop(void) {
    if (o->oAction == 1) { // smudged
        o->header.gfx.scale[0] -= 0.08f;
        o->header.gfx.scale[1] -= 0.08f;
        o->oPosY += 2.0f;
        if ((o->oTimer & 3) == 0) {
            spawn_sparkles(1, 300.0f, 30.0f);
        }
        if (o->oTimer > 11) {
            obj_mark_for_deletion(o);
        }
    }
}

static void stretch_line(struct Object *line, f32 x0, f32 z0, f32 x1, f32 z1, f32 y, f32 thick) {
    f32 dx = x1 - x0, dz = z1 - z0;

    line->oPosX = x0;
    line->oPosY = y;
    line->oPosZ = z0;
    line->oFaceAngleYaw = atan2s(dz, dx);
    line->header.gfx.scale[0] = thick;
    line->header.gfx.scale[1] = thick;
    line->header.gfx.scale[2] = sqrtf(dx * dx + dz * dz) / 100.0f;
}

static void chart_clear(s32 smudged) {
    s32 i;

    for (i = 0; i < PADS; i++) {
        sChart.lit[i] = FALSE;
        if (sChart.line[i] != NULL) {
            sChart.line[i]->oAction = 1;
            sChart.line[i] = NULL;
        }
    }
    if (sChart.pencil != NULL) {
        obj_mark_for_deletion(sChart.pencil);
        sChart.pencil = NULL;
    }
    sChart.count = 0;
    if (smudged) {
        play_sound(SOUND_MENU_CAMERA_BUZZ, gGlobalSoundSource);
    }
}

void bhv_slo_constellation_init(void) {
    bzero(&sChart, sizeof(sChart));
    sChart.pressed = -1;
}

/** Did Mario's last step lead through a line? The ends at the switches don't count. */
static s32 mario_crossed_line(s32 i) {
    struct Object *a = sChart.pad[sChart.order[i]], *b = sChart.pad[sChart.order[i + 1]];
    f32 ex = b->oPosX - a->oPosX, ez = b->oPosZ - a->oPosZ;
    f32 len = sqrtf(ex * ex + ez * ez);
    f32 mx = gMarioState->pos[0] - a->oPosX, mz = gMarioState->pos[2] - a->oPosZ;
    f32 along = (mx * ex + mz * ez) / len;
    f32 side = (mx * ez - mz * ex) / len;
    f32 oldSide = ((sChart.oldX - a->oPosX) * ez - (sChart.oldZ - a->oPosZ) * ex) / len;

    return along > 230.0f && along < len - 230.0f && (absf(side) < 14.0f || side * oldSide < 0.0f);
}

static void chart_draw(void) {
    struct Object *last, *pad;
    s32 i;

    if (sChart.pressed >= 0) {
        s32 me = sChart.pressed;

        sChart.pressed = -1;
        if (!sChart.lit[me]) {
            pad = sChart.pad[me];
            if (sChart.count > 0) {
                s32 gap = (me - sChart.order[sChart.count - 1] + PADS) % PADS;

                last = sChart.pad[sChart.order[sChart.count - 1]];
                if (gap == 1 || gap == PADS - 1) { // the one next door
                    chart_clear(TRUE);
                    return;
                }
                sChart.line[sChart.count - 1] = spawn_object(o, MODEL_SLO_LIGHT_LINE, bhvSloLightLine);
                stretch_line(sChart.line[sChart.count - 1], last->oPosX, last->oPosZ, pad->oPosX, pad->oPosZ, o->oPosY + 6.0f, 1.0f);
            } else {
                sChart.pencil = spawn_object(o, MODEL_SLO_LIGHT_LINE, bhvSloLightLine);
            }
            sChart.lit[me] = TRUE;
            sChart.order[sChart.count++] = me;
            play_sound(SOUND_MENU_COLLECT_SECRET + ((sChart.count - 1) << 16), gGlobalSoundSource);
            pad->oSloSize = 1.4f;
            for (i = 0; i < 6; i++) {
                struct Object *ember = spawn_ember(pad->oPosX + random_f32_around_zero(240.0f), pad->oPosY + 30.0f,
                                                   pad->oPosZ + random_f32_around_zero(240.0f), 0.8f, 24);
                ember->oVelY = 6.0f + random_float() * 8.0f;
            }
            if (sChart.count == PADS) { // back to where it began
                sChart.line[PADS - 1] = spawn_object(o, MODEL_SLO_LIGHT_LINE, bhvSloLightLine);
                obj_mark_for_deletion(sChart.pencil);
                sChart.pencil = NULL;
                o->oAction = CHART_DONE;
                play_puzzle_jingle();
                return;
            }
        }
    }
    if (sChart.count == 0) {
        return;
    }
    camera_set_zone_view(700.0f, DEG(24)); // from above, so that the lines can be seen
    last = sChart.pad[sChart.order[sChart.count - 1]];
    stretch_line(sChart.pencil, last->oPosX, last->oPosZ, gMarioObject->oPosX, gMarioObject->oPosZ, o->oPosY + 6.0f,
                 0.6f + 0.15f * sins(gGlobalTimer * 0x1200));
    if (gMarioState->pos[1] < o->oPosY + 12.0f && !(gMarioState->action & ACT_FLAG_AIR)) {
        for (i = 0; i < sChart.count - 1; i++) {
            if (mario_crossed_line(i)) {
                chart_clear(TRUE);
                return;
            }
        }
    }
    if (mario_distance_xz(o->oPosX, o->oPosZ) > 1500.0f || absf(gMarioObject->oPosY - o->oPosY) > 900.0f) {
        chart_clear(FALSE);
    }
}

/** The finished constellation leaves the chart and turns over it in the air. */
static void chart_raise(void) {
    s32 i;
    f32 x[PADS], z[PADS];
    f32 s, c;

    sChart.lift = approach_f32_symmetric(sChart.lift, 620.0f, 620.0f / 60.0f);
    sChart.spin += 0.35f * smooth(sChart.lift / 620.0f);
    s = sins(DEG(sChart.spin));
    c = coss(DEG(sChart.spin));
    for (i = 0; i < PADS; i++) {
        f32 dx = sChart.pad[sChart.order[i]]->oPosX - o->oPosX, dz = sChart.pad[sChart.order[i]]->oPosZ - o->oPosZ;

        x[i] = o->oPosX + dx * c + dz * s;
        z[i] = o->oPosZ - dx * s + dz * c;
        if (((gGlobalTimer + i * 3) & 7) == 0) {
            spawn_ember(x[i], o->oPosY + 10.0f + sChart.lift, z[i], 1.5f, 16);
        }
    }
    for (i = 0; i < PADS; i++) {
        s32 j = (i + 1) % PADS;

        stretch_line(sChart.line[i], x[i], z[i], x[j], z[j], o->oPosY + 6.0f + sChart.lift, 1.0f + 0.2f * sins(gGlobalTimer * 0x900));
    }
}

void bhv_slo_constellation_loop(void) {
    switch (o->oAction) {
        case CHART_IDLE:
            if (sChart.pad[0] != NULL) {
                chart_draw();
            }
            break;

        case CHART_DONE:
            chart_raise();
            if (o->oTimer == 62) {
                spawn_default_star(o->oPosX, o->oPosY + 260.0f, o->oPosZ);
                o->oAction = CHART_STAR;
            }
            break;

        case CHART_STAR:
            chart_raise();
            break;
    }
    sChart.oldX = gMarioState->pos[0];
    sChart.oldZ = gMarioState->pos[2];
}

/* ------------------------------------------------------------------ *
 * 7. Meteors. Shower: 0xAABB00DD: AA 1 = only while the constellation   *
 *    is being drawn, BB = radius / 50, DD = pause in frames / 2 (even)  *
 * ------------------------------------------------------------------ */
#define METEOR_TIME 48

static struct ObjectHitbox sMeteorHitbox = {
    /* interactType:      */ INTERACT_DAMAGE,
    /* downOffset:        */ 60,
    /* damageOrCoinValue: */ 2,
    /* health:            */ 0,
    /* numLootCoins:      */ 0,
    /* radius:            */ 120,
    /* height:            */ 230,
    /* hurtboxRadius:     */ 0,
    /* hurtboxHeight:     */ 0,
};

void bhv_slo_meteor_shower_loop(void) {
    f32 radius = o->oBehParams2ndByte * 50.0f;
    s32 pause = (o->oBehParams & 0xFE) * 2;
    s32 active = mario_distance_xz(o->oPosX, o->oPosZ) < radius && absf(gMarioObject->oPosY - o->oPosY) < 420.0f;

    if ((o->oBehParams >> 24) == 1 && (sChart.count == 0 || sChart.count == PADS)) {
        active = FALSE;
    }
    if (!active) {
        o->oTimer = pause / 2; // give him a moment when he comes in
        return;
    }
    if (o->oTimer >= pause) {
        struct Surface *floor;
        struct Object *mark, *meteor;
        f32 x = gMarioState->pos[0] + gMarioState->vel[0] * 20.0f + random_f32_around_zero(260.0f);
        f32 z = gMarioState->pos[2] + gMarioState->vel[2] * 20.0f + random_f32_around_zero(260.0f);
        f32 y = find_floor(x, gMarioState->pos[1] + 120.0f, z, &floor);

        o->oTimer = 0;
        if (floor == NULL || floor->object != NULL || absf(y - o->oPosY) > 300.0f) {
            o->oTimer = pause - 10;
            return;
        }
        mark = spawn_object(o, MODEL_SLO_METEOR_MARK, bhvSloMeteorMark);
        mark->oPosX = x;
        mark->oPosY = y + 4.0f;
        mark->oPosZ = z;
        meteor = spawn_object(o, MODEL_SLO_METEOR, bhvSloMeteor);
        meteor->oPosX = x * 1.12f; // comes from outside, where the camera looks from
        meteor->oPosY = y + 2600.0f;
        meteor->oPosZ = z * 1.12f;
        meteor->oVelX = (x - meteor->oPosX) / METEOR_TIME;
        meteor->oVelY = -2600.0f / METEOR_TIME;
        meteor->oVelZ = (z - meteor->oPosZ) / METEOR_TIME;
        mark->parentObj = meteor;
    }
}

void bhv_slo_meteor_mark_loop(void) {
    f32 t = (f32) o->oTimer / METEOR_TIME;

    if (t >= 1.0f) {
        obj_mark_for_deletion(o);
        return;
    }
    cur_obj_scale(0.25f + 0.75f * t + ((o->oTimer & 4) ? 0.06f : 0.0f));
}

void bhv_slo_meteor_loop(void) {
    if (o->oTimer == 0) {
        obj_set_hitbox(o, &sMeteorHitbox);
        o->oIntangibleTimer = -1;
        cur_obj_play_sound_2(SOUND_GENERAL_SWISH_AIR);
    }
    if (o->oTimer < METEOR_TIME) {
        cur_obj_move_using_vel();
        o->oFaceAnglePitch += 0x900;
        o->oFaceAngleRoll += 0x500;
        spawn_ember(o->oPosX, o->oPosY + 60.0f, o->oPosZ, 1.6f, 14);
        if (o->oTimer == METEOR_TIME - 4) {
            cur_obj_become_tangible();
        }
    } else if (o->oTimer == METEOR_TIME) {
        o->oVelX = o->oVelY = o->oVelZ = 0.0f;
        cur_obj_hide();
        spawn_mist_particles_variable(12, 0, 40.0f);
        spawn_triangle_break_particles(14, MODEL_DIRT_ANIMATION, 1.6f, 4);
        create_sound_spawner(SOUND_GENERAL_WALL_EXPLOSION);
        cur_obj_shake_screen(SHAKE_POS_SMALL);
    } else if (o->oTimer > METEOR_TIME + 2) {
        obj_mark_for_deletion(o);
    }
}

/* ------------------------------------------------------------------ *
 * 8. Goombas on the moon wear a glass helmet and jump in low gravity.  *
 * ------------------------------------------------------------------ */
#define oSloGoomba OBJECT_FIELD_OBJ(0x1B)

void bhv_slo_moon_goomba_loop(void) {
    struct Object *goomba = o->oSloGoomba;

    if (o->oAction == 0) {
        goomba = spawn_object(o, MODEL_GOOMBA, bhvGoomba);
        goomba->oBehParams = 0;
        goomba->oBehParams2ndByte = 0;
        goomba->parentObj = goomba; // not a child: it lives and dies on its own
        goomba->oHomeX = o->oPosX;
        goomba->oHomeY = o->oPosY;
        goomba->oHomeZ = o->oPosZ;
        o->oSloGoomba = goomba;
        o->oAction = 1;
        cur_obj_hide();
        return;
    }
    if (o->oTimer == 2) {
        goomba->oGravity *= 0.5f;
        cur_obj_unhide();
    }
    if (goomba->activeFlags == ACTIVE_FLAG_DEACTIVATED || goomba->behavior != segmented_to_virtual(bhvGoomba) || goomba->oAction >= 100) {
        spawn_triangle_break_particles(10, MODEL_SLO_HELMET_SHARD, 1.0f, 0);
        create_sound_spawner(SOUND_GENERAL_COIN_SPURT);
        obj_mark_for_deletion(o);
        return;
    }
    o->oPosX = goomba->header.gfx.pos[0];
    o->oPosY = goomba->header.gfx.pos[1] + 2.0f;
    o->oPosZ = goomba->header.gfx.pos[2];
    o->oFaceAngleYaw = goomba->oFaceAngleYaw;
    vec3f_copy(o->header.gfx.scale, goomba->header.gfx.scale);
}

/* ------------------------------------------------------------------ *
 * 9. The sun looks at Mario. It blinks, gasps when he falls and laughs  *
 *    while he stands on its crown. Only its head turns: the rays, the    *
 *    crown and everything solid belong to the level.                    *
 * ------------------------------------------------------------------ */
enum { SUN_AWAKE, SUN_BLINK, SUN_LAUGH, SUN_GASP };

#define oSloMood  OBJECT_FIELD_S32(0x1B)
#define oSloBlink OBJECT_FIELD_S32(0x1C)
#define oSloShock OBJECT_FIELD_S32(0x1D)

/** Turns towards `want`, gently at the start and at the end, at most `most` a frame. */
static s16 turn_softly(s16 now, s16 want, s32 most) {
    s32 step = (s16)(want - now) / 14;

    if (step > most) {
        step = most;
    } else if (step < -most) {
        step = -most;
    }
    return now + step;
}

void bhv_slo_sun_loop(void) {
    static const s16 sFaces[] = { MODEL_SLO_SUN, MODEL_SLO_SUN_BLINK, MODEL_SLO_SUN_LAUGH, MODEL_SLO_SUN_GASP };
    f32 r = mario_distance_xz(o->oPosX, o->oPosZ);
    f32 dy = gMarioObject->oPosY - o->oPosY;
    s32 mood = SUN_AWAKE;
    s16 pitch = 0;
    Vec3f away;

    if (o->oAction == 0) { // looks at the balcony when Mario arrives
        o->prevObj = spawn_object(o, MODEL_SLO_HALO, bhvSloHalo);
        o->prevObj->header.gfx.node.flags |= GRAPH_RENDER_BILLBOARD;
        o->oAction = 1;
        o->oFaceAngleYaw = 0;
        o->oSloBlink = 100;
    }
    if (r > 200.0f) {
        o->oFaceAngleYaw = turn_softly(o->oFaceAngleYaw, atan2s(gMarioObject->oPosZ - o->oPosZ, gMarioObject->oPosX - o->oPosX), 0x1A0);
        pitch = -atan2s(r, dy);
        pitch = pitch > DEG(17) ? DEG(17) : pitch < DEG(-17) ? DEG(-17) : pitch;
    }
    o->oFaceAnglePitch = turn_softly(o->oFaceAnglePitch, pitch, 0x80);
    o->oFaceAngleRoll = DEG(3.0f) * sins(o->oTimer * 330);

    if (r < 760.0f && dy > 850.0f) { // it tickles
        mood = SUN_LAUGH;
        o->oFaceAngleRoll = DEG(5.0f) * sins(o->oTimer * 1900);
        o->oSloShock = 0;
    } else {
        if ((gMarioState->action & ACT_FLAG_AIR) && gMarioState->vel[1] < -40.0f && gMarioState->peakHeight - gMarioState->pos[1] > 700.0f) {
            o->oSloShock = 25;
        }
        if (o->oSloShock > 0) {
            o->oSloShock--;
            mood = SUN_GASP;
        } else if (--o->oSloBlink < 5) {
            mood = SUN_BLINK;
            if (o->oSloBlink <= 0) {
                o->oSloBlink = (random_u16() & 3) == 0 ? 10 : 80 + random_u16() % 70;
            }
        }
    }
    // the halo stays behind the sun, or it would lie over Mario when he stands on the crown
    away[0] = o->oPosX - gLakituState.pos[0];
    away[1] = o->oPosY - gLakituState.pos[1];
    away[2] = o->oPosZ - gLakituState.pos[2];
    vec3f_normalize(away);
    o->prevObj->oPosX = o->oPosX + away[0] * 700.0f;
    o->prevObj->oPosY = o->oPosY + away[1] * 700.0f;
    o->prevObj->oPosZ = o->oPosZ + away[2] * 700.0f;

    if (mood != o->oSloMood) {
        o->oSloMood = mood;
        cur_obj_set_model(sFaces[mood]);
    }
}

/** Turns for ever: 0xAABB00DD, AA size / 10 (0: as modelled), BB bit 0 like a wheel (else round the upright), bit 1 the other way, DD angle per frame / 4. */
void bhv_slo_turner_loop(void) {
    s16 speed = (o->oBehParams & 0xFF) * ((o->oBehParams2ndByte & 2) ? -4 : 4);
    s32 size = (o->oBehParams >> 24) & 0xFF;

    if (o->oTimer == 0 && size != 0) {
        cur_obj_scale(size / 10.0f);
    }
    if (o->oBehParams2ndByte & 1) {
        o->oFaceAngleRoll += speed;
    } else {
        o->oFaceAngleYaw += speed;
    }
}

/* ------------------------------------------------------------------ *
 * 10. Launch stars on the great wheel throw Mario back up to the dial,   *
 *     the one on the desert planet over to the chart, the one on the hub  *
 *     up to the crown (for those who have climbed there once and got its  *
 *     star). With wings he flies off instead, past the sun.              *
 *     0x00BB0000: BB = entry of sLaunchGoals (slo_plan.h)               *
 * ------------------------------------------------------------------ */
enum { LAUNCH_READY, LAUNCH_FLY, LAUNCH_REST };

#define LAUNCH_GRAVITY 2.2f
#define WING_TIME 34

void bhv_slo_launch_star_init(void) {
    if (o->oBehParams2ndByte == SLO_LAUNCH_HUB
        && !(save_file_get_star_flags(gCurrSaveFileNum - 1, COURSE_NUM_TO_INDEX(gCurrCourseNum)) & 1)) {
        obj_mark_for_deletion(o);
        return;
    }
    o->prevObj = spawn_object(o, MODEL_SLO_LAUNCH_TOP, bhvSloLaunchTop);
}

void bhv_slo_launch_star_loop(void) {
    struct MarioState *m = gMarioState;
    s32 which = o->oBehParams2ndByte % (sizeof(sLaunchGoals) / sizeof(sLaunchGoals[0]));
    const s16 *goal = sLaunchGoals[which];
    f32 dx = goal[0] - o->oPosX, dz = goal[2] - o->oPosZ;
    f32 r = mario_distance_xz(o->oPosX, o->oPosZ), dy = m->pos[1] - o->oPosY;
    struct Object *top = o->prevObj;
    f32 lift = 185.0f + 14.0f * sins(gGlobalTimer * 0x380);

    if (top == NULL) {
        return; // the one on the hub, taken away in its first frame
    }
    top->oFaceAngleYaw += 0x300;
    switch (o->oAction) {
        case LAUNCH_READY:
            if (r < 130.0f && dy > -30.0f && dy < 90.0f && !(m->action & ACT_FLAG_AIR) && (m->action & ACT_GROUP_MASK) != ACT_GROUP_CUTSCENE
                && !(m->action & (ACT_FLAG_INTANGIBLE | ACT_FLAG_INVULNERABLE)) && m->heldObj == NULL) {
                m->pos[0] = o->oPosX;
                m->pos[2] = o->oPosZ;
                m->pos[1] += 20.0f;
                m->faceAngle[1] = atan2s(dz, dx);
                o->oAction = LAUNCH_FLY;
                play_sound(SOUND_OBJ_CANNON4, gGlobalSoundSource);
                play_sound(SOUND_GENERAL_SHORT_STAR, gGlobalSoundSource);
                spawn_mist_particles_variable(10, 0, 30.0f);
                spawn_sparkles(6, 200.0f, 60.0f);
                if ((m->flags & MARIO_WING_CAP) && sWingSides[which] != 0) { // off into the sky, close past the sun
                    f32 far = mario_distance_xz(0.0f, 0.0f);

                    m->faceAngle[1] = atan2s(-o->oPosZ, -o->oPosX) - sWingSides[which] * atan2s(sqrtf(far * far - SLO_WING_R * SLO_WING_R), SLO_WING_R);
                    mario_set_forward_vel(m, 40.0f);
                    set_mario_action(m, ACT_FLYING_TRIPLE_JUMP, 0);
                    o->oSloSpeed = 2.0f * (SLO_WING_Y - m->pos[1]) / WING_TIME;
                    break;
                }
                set_mario_action(m, ACT_TRIPLE_JUMP, 0);
                o->oSloSpeed = (goal[1] - m->pos[1]) / SLO_LAUNCH_TIME + LAUNCH_GRAVITY * SLO_LAUNCH_TIME * 0.5f;
            }
            break;

        case LAUNCH_FLY: // leads him along a parabola; the stick still shifts him a little, a pound or a dive ends it
            if (m->action == ACT_TRIPLE_JUMP && o->oTimer < SLO_LAUNCH_TIME) {
                m->vel[1] = o->oSloSpeed - LAUNCH_GRAVITY * o->oTimer;
                m->faceAngle[1] = atan2s(dz, dx);
                mario_set_forward_vel(m, sqrtf(dx * dx + dz * dz) / SLO_LAUNCH_TIME);
                m->peakHeight = m->pos[1];
                spawn_ember(m->pos[0], m->pos[1] + 50.0f, m->pos[2], 1.1f, 20);
                lift += 16.0f * o->oTimer;
                if (o->oTimer > 4 && gLakituState.goalPos[1] < m->pos[1] + 130.0f) { // the camera climbs with him, or he lands out of its sight
                    gLakituState.goalPos[1] = approach_f32_symmetric(gLakituState.goalPos[1], m->pos[1] + 130.0f, 90.0f);
                }
                top->oFaceAngleYaw += 0x1800;
            } else if (m->action == ACT_FLYING_TRIPLE_JUMP && o->oTimer < WING_TIME) { // high above everything that he could bump into
                m->vel[1] = 4.0f + o->oSloSpeed * (1.0f - (f32) o->oTimer / WING_TIME);
                m->peakHeight = m->pos[1];
                spawn_ember(m->pos[0], m->pos[1] + 50.0f, m->pos[2], 1.3f, 24);
                lift += 16.0f * o->oTimer;
                top->oFaceAngleYaw += 0x1800;
            } else {
                o->oAction = LAUNCH_REST;
            }
            break;

        case LAUNCH_REST:
            if (r > 260.0f) {
                o->oAction = LAUNCH_READY;
            }
            break;
    }
    top->oPosX = o->oPosX;
    top->oPosZ = o->oPosZ;
    top->oPosY += (o->oPosY + lift - top->oPosY) * 0.2f;
}

/* ------------------------------------------------------------------ *
 * 11. The world as a whole: camera, pond, and the pull of the sun.      *
 * ------------------------------------------------------------------ */

/** Mario fell off the side of something and the camera is still above it: it would stay there and look at the roof. */
static void bring_camera_down(void) {
    u32 i;
    f32 y = gMarioState->pos[1];

    for (i = 0; i < sizeof(sPlanets) / sizeof(sPlanets[0]); i++) {
        const s16 *roof = sPlanets[i]; // x, z, radius, height

        if (y < roof[3] - 500.0f && y < -100.0f && gCamera->pos[1] > roof[3] - 220.0f
            && sqr(gCamera->pos[0] - roof[0]) + sqr(gCamera->pos[2] - roof[1]) < sqr(roof[2] + 60.0f)) {
            f32 low = y + 300.0f < roof[3] - 250.0f ? y + 300.0f : roof[3] - 250.0f;

            gCamera->pos[1] = gLakituState.curPos[1] = gLakituState.goalPos[1] = low;
            return;
        }
    }
}

/**
 * Nobody gets lost in space. Beyond the outer net the sun draws Mario back, as fast as it takes to have him over the net before he has
 * fallen past its edge, and he falls softly. Whoever gets below the net all the same (with wings, for example) is lifted up through it:
 * nets have no underside.
 */
#define PULL_TOP -150.0f                      // below the lowest place where one can stand out there
#define PULL_R 6900.0f                        // begins gently here
#define SAFE_R 7250.0f                        // the net is certainly below him
#define RIM_Y (SLO_WHEEL_Y + 200.0f)          // a little above the edge of the net
#define PULL_FALL 30.0f
#define PULL_MOST 95.0f
#define LIFT_R 6950.0f

static void sun_sparkle(void) {
    if (gGlobalTimer & 1) {
        spawn_ember(gMarioState->pos[0] + random_f32_around_zero(120.0f), gMarioState->pos[1] + 80.0f + random_f32_around_zero(120.0f),
                    gMarioState->pos[2] + random_f32_around_zero(120.0f), 0.9f, 18);
    }
    cur_obj_play_sound_1(SOUND_ENV_STAR);
}

/** Up through the net, first sideways to where nothing else is above him. */
static void sun_lift(f32 r) {
    struct MarioState *m = gMarioState;
    f32 out = LIFT_R - r;

    if (m->action == ACT_FLYING || m->action == ACT_FLYING_TRIPLE_JUMP) {
        if (m->pos[1] > SLO_WHEEL_Y - 700.0f) {
            return; // a look at the underside is allowed
        }
        set_camera_mode(m->area->camera, m->area->camera->defMode, 1);
        set_mario_action(m, ACT_FREEFALL, 0);
    }
    if (r > 1.0f) {
        f32 step = out > 70.0f ? 70.0f : out < -70.0f ? -70.0f : out;
        f32 aside = absf(out) > 150.0f ? 45.0f : 0.0f; // in a spiral, so that no post can hold him up
        f32 x = m->pos[0] / r, z = m->pos[2] / r;

        m->pos[0] += x * step + z * aside;
        m->pos[2] += z * step - x * aside;
    }
    mario_set_forward_vel(m, 0.0f);
    m->vel[1] = absf(out) < 200.0f ? 56.0f : m->pos[1] < SLO_WHEEL_Y - 600.0f ? 30.0f : 0.0f;
    m->peakHeight = m->pos[1];
    sun_sparkle();
}

static void sun_pull(f32 r) {
    struct MarioState *m = gMarioState;
    f32 y = m->pos[1];
    f32 top = (m->pos[0] < -3000.0f && m->pos[2] < -3000.0f && r > 8000.0f) ? 850.0f : PULL_TOP; // the violet world's own net hangs higher
    f32 pull, need = r - SAFE_R, fall = PULL_FALL;

    if (!(m->action & ACT_FLAG_AIR)) {
        return;
    }
    if (y < SLO_WHEEL_Y - 200.0f) {
        sun_lift(r);
        return;
    }
    if (m->action == ACT_FLYING) { // the world ends at 8192: a wide turn, instead of a wall that nobody sees
        if (absf(m->pos[0]) > 7650.0f || absf(m->pos[2]) > 7650.0f) {
            s16 turn = atan2s(-m->pos[2], -m->pos[0]) - m->faceAngle[1];

            if (turn > 0x2000 || turn < -0x2000) {
                m->faceAngle[1] += turn > 0 ? 0x3C0 : -0x3C0;
                sun_sparkle();
            }
        }
        return;
    }
    if (r < PULL_R || y > top) {
        return;
    }
    pull = (r - PULL_R) * 0.09f;
    if (pull > 62.0f) {
        pull = 62.0f;
    }
    if (need > 0.0f) {
        f32 left = y - RIM_Y; // as deep as he may still fall outside

        if (left <= 0.0f) { // too deep already: up over the edge
            pull = r > SLO_NET_R + 60.0f && left < -40.0f ? 0.0f : PULL_MOST;
            fall = r > SLO_NET_R + 60.0f ? -30.0f : PULL_FALL;
        } else if (pull * left < need * fall) {
            pull = need * fall / left;
            if (pull > PULL_MOST) {
                pull = PULL_MOST;
                fall = left * PULL_MOST / need;
            }
        }
    }
    m->pos[0] -= m->pos[0] / r * pull;
    m->pos[2] -= m->pos[2] / r * pull;
    if (m->forwardVel * (sins(m->faceAngle[1]) * m->pos[0] + coss(m->faceAngle[1]) * m->pos[2]) > 0.0f) {
        m->forwardVel *= 0.8f;
    }
    if (m->vel[1] < -fall) {
        m->vel[1] = -fall;
    }
    m->peakHeight = m->pos[1];
    sun_sparkle();
}

/**
 * The star for 100 coins appears 250 above Mario, wherever he is. On the comet or a small world it would hang in the void as soon as
 * they fly on, and at the top of a jump in low gravity it is out of reach: it goes where the ride ends, or down to a height one can jump.
 */
static void place_coin_star(void) {
    struct Object *star = cur_obj_nearest_object_with_behavior(bhvSpawnedStarNoLevelExit), *ride;
    const s16 *stop = NULL;
    f32 x = gMarioObject->oPosX, y = gMarioObject->oPosY, z = gMarioObject->oPosZ;

    if (star == NULL || star->oAction != 0 || star->oTimer > 1 || ((star->oBehParams >> 24) & 0xFF) != 6) {
        return;
    }
    if (gCurrAreaIndex == 1) {
        ride = cur_obj_nearest_object_with_behavior(bhvSloComet);
        if (ride != NULL && (ride->oSloRider || gMarioObject->platform == ride)) {
            stop = sDock;
        }
        ride = cur_obj_nearest_object_with_behavior(bhvSloMobileWorld);
        if (ride != NULL && (ride->oSloRider || gMarioObject->platform == ride)) {
            stop = sLookout;
        }
    }
    if (stop != NULL) {
        x = stop[0];
        y = stop[1];
        z = stop[2];
    } else {
        struct Surface *floor;
        f32 floorY = find_floor(x, y + 80.0f, z, &floor);

        if (floor == NULL || floor->type == SURFACE_DEATH_PLANE) { // out in the void
            x = sDock[0];
            y = sDock[1];
            z = sDock[2];
        } else if (y - floorY > 90.0f) {
            y = floorY;
        } else {
            return;
        }
    }
    star->oPosX = star->oHomeX = x;
    star->oPosY = star->oHomeY = y + 250.0f;
    star->oPosZ = star->oHomeZ = z;
}

/** Behind the foot of a ramp up from the wheel, the ramp and its railing lie between Mario and the camera: look over them. */
static s16 behind_a_ramp(f32 r, f32 y) {
    s32 angle = (u16) atan2s(gMarioObject->oPosZ, gMarioObject->oPosX), i;

    if (y > -700.0f) {
        return 0;
    }
    for (i = 0; i < 2; i++) {
        const s16 *ramp = sRamps[i]; // from this angle and radius to that
        f32 turn = (s16)(angle - DEG(ramp[0])) * 360.0f / 65536.0f;
        f32 t = turn / (ramp[2] - ramp[0]);

        if (t > -0.02f && t < 0.37f) {
            f32 in = ramp[1] + (ramp[3] - ramp[1]) * t - r; // how far inside of the ramp's middle

            if (in > 180.0f && in < 1300.0f) {
                return t < 0.28f ? DEG(34) : DEG(-9);
            }
        }
    }
    return 0;
}

static u8 sSeenHeart; // the camera has shown the heart of the sun during this visit

void bhv_slo_world_loop(void) {
    f32 r = mario_distance_xz(0.0f, 0.0f), y = gMarioState->pos[1];

    // a water box has no bottom: while Mario is below the moss planet its pond must not reach down to him
    if (gEnvironmentRegions != NULL) {
        gEnvironmentRegions[6] = y > -250.0f ? SLO_POND_Y : -11000;
    }
    bring_camera_down();
    sun_pull(r);
    place_coin_star();
    if (o->oTimer == 0 && gMarioState->pos[2] > 5000.0f) {
        sSeenHeart = FALSE; // a new visit begins on the balcony
    }
    if (r > 2330.0f && r < 3160.0f && y > -20.0f && y < 160.0f) {
        camera_set_zone_view(0.0f, DEG(9)); // over the railing, so that one can read the hours
    } else if (behind_a_ramp(r, y) != 0) {
        camera_set_zone_view(0.0f, behind_a_ramp(r, y));
    }
}

/* ------------------------------------------------------------------ *
 * 12. Inside the sun                                                   *
 * ------------------------------------------------------------------ */

/** Big gear to stand on. BB 1 turns the other way. */
void bhv_slo_core_gear_loop(void) {
    machine_move(o->oHomeX, o->oHomeY, o->oHomeZ, 0, o->oFaceAngleYaw + (o->oBehParams2ndByte ? -0x70 : 0x70), 0);
    if ((gGlobalTimer % 40) == 0 && o->oDistanceToMario < 900.0f) {
        cur_obj_play_sound_2(SOUND_GENERAL2_ROTATING_BLOCK_CLICK);
    }
}

/** Piston, 0x00BB0000: BB = place in the wave. It shoots up, holds, and sinks back slowly. */
#define PISTON_TIME 150
#define PISTON_STROKE 210.0f

void bhv_slo_core_piston_loop(void) {
    s32 t = (gGlobalTimer + PISTON_TIME * 4 - o->oBehParams2ndByte * 34) % PISTON_TIME;
    f32 up;

    if (t < 6) {
        up = -0.04f * t; // draws breath
    } else if (t < 26) {
        up = -0.24f + 1.24f * smooth((t - 6) / 20.0f);
    } else if (t < 86) {
        up = 1.0f;
    } else {
        up = 1.0f - smooth((t - 86) / 60.0f);
    }
    if (o->oDistanceToMario < 1100.0f) {
        if (t == 6) {
            cur_obj_play_sound_2(SOUND_GENERAL_ELEVATOR_MOVE);
        } else if (t == 26) {
            cur_obj_play_sound_2(SOUND_GENERAL_METAL_POUND);
            spawn_mist_particles_variable(6, -60, 16.0f);
        }
    }
    machine_move(o->oHomeX, o->oHomeY + 40.0f - PISTON_STROKE * (1.0f - up), o->oHomeZ, 0, o->oFaceAngleYaw, 0);
}

/** The pendulum carries Mario over the gap in the ledges. It is placed at its hook. */
#define PENDULUM_LENGTH 1180.0f
#define PENDULUM_SWING 20.0f
#define PENDULUM_TIME 150.0f

void bhv_slo_core_pendulum_init(void) {
    o->prevObj = spawn_object(o, MODEL_SLO_PENDULUM_ROD, bhvSloPendulumRod);
}

void bhv_slo_core_pendulum_loop(void) {
    f32 now = sins((s32)(o->oSloPhase * 65536.0f / PENDULUM_TIME));
    s16 roll = DEG(PENDULUM_SWING * now);
    f32 along = PENDULUM_LENGTH * sins(roll), down = PENDULUM_LENGTH * coss(roll);

    o->oSloPhase += 1.0f;
    if (o->oSloPhase >= PENDULUM_TIME) {
        o->oSloPhase -= PENDULUM_TIME;
    }
    if (((s32) o->oSloPhase % (s32)(PENDULUM_TIME / 2)) == 1 && o->oDistanceToMario < 1500.0f) {
        cur_obj_play_sound_2(SOUND_GENERAL_PENDULUM_SWING);
    }
    machine_move(o->oHomeX + along * coss(o->oFaceAngleYaw), o->oHomeY - down, o->oHomeZ - along * sins(o->oFaceAngleYaw), 0,
                 o->oFaceAngleYaw, 0);
    machine_carry_airborne_mario(260.0f, 60.0f, 700.0f);
    if (o->prevObj != NULL) {
        o->prevObj->oPosX = o->oHomeX;
        o->prevObj->oPosY = o->oHomeY;
        o->prevObj->oPosZ = o->oHomeZ;
        o->prevObj->oFaceAngleRoll = roll;
    }
}

/** The ring that turns round the heart; it has three gaps. */
void bhv_slo_core_wheel_loop(void) {
    machine_move(o->oHomeX, o->oHomeY, o->oHomeZ, 0, o->oFaceAngleYaw - 0x48, 0);
    if (mario_stands_here()) {
        cur_obj_play_sound_1(SOUND_ENV_ELEVATOR1);
    }
}

/** Two pairs of cogs on long arms circle the heart, against each other. BB 0 the lower, 1 the upper one. */
void bhv_slo_core_cog_init(void) {
    static const Collision *const sCogs[] = { slo_core_cog_collision, slo_core_cog_1_collision };

    o->collisionData = (void *) sCogs[o->oBehParams2ndByte % 2];
}

void bhv_slo_core_cog_loop(void) {
    static const s16 sTurns[] = { 0x58, -0x60 };

    machine_move(o->oHomeX, o->oHomeY, o->oHomeZ, 0, o->oFaceAngleYaw + sTurns[o->oBehParams2ndByte % 2], 0);
}

/**
 * The camera of this room looks outwards from the middle. From the bridge inwards the heart itself would be in its way:
 * there it swings round and looks at the heart, with Mario in front of it.
 */
static void heart_camera(void) {
    f32 r = mario_distance_xz(o->oPosX, o->oPosZ);
    f32 y = gMarioState->pos[1];
    s32 mode = gLakituState.defMode;

    if (y > 1660.0f && r < 1330.0f) {
        mode = CAMERA_MODE_RADIAL;
        camera_set_zone_view(0.0f, DEG(13));
    } else if (y < 1600.0f || r > 1390.0f) {
        mode = CAMERA_MODE_OUTWARD_RADIAL;
        // Mario fell past the deck and the camera is still above it: it would stay there, looking at planks
        if (y < 1700.0f && gCamera->pos[1] > 1900.0f && sqr(gCamera->pos[0]) + sqr(gCamera->pos[2]) < sqr(900.0f)) {
            gCamera->pos[1] = gLakituState.curPos[1] = gLakituState.goalPos[1] = 1580.0f;
        }
    }
    gCamera->defMode = gLakituState.defMode = mode; // the camera takes it from there in the next frame
    if (y > 650.0f && y < 1200.0f && r > 1400.0f) {
        s32 angle = (u16) atan2s(gMarioState->pos[2], gMarioState->pos[0]);

        if (angle > DEG(334) || angle < DEG(22)) {
            camera_set_zone_view(0.0f, DEG(20)); // over the raised piston in front of him
        }
    }
}

/**
 * The first look into the room: the camera waits high up behind Mario, who drops past it, and looks at the heart, the wheel round it and
 * the star above. Then it swings round him, down to its usual place. Only once in a visit, and not longer than he stands still.
 */
#define SHOW_TIME 58
#define SHOW_SWING 46

static void show_heart(void) {
    static Vec3f sHeart = { 0.0f, 2130.0f, 0.0f }, sEye;
    struct LakituState *l = &gLakituState;
    f32 mx = gMarioState->pos[0], mz = gMarioState->pos[2], t, dx, dz;
    s32 i, from, turn;

    if (o->oAction == 0) {
        o->oAction = (sSeenHeart || gMarioState->pos[1] < 900.0f || mz > -1000.0f) ? 3 : 1;
    }
    if (gCamera->cutscene != 0) {
        o->oAction = 3;
    }
    switch (o->oAction) {
        case 1:
            sSeenHeart = TRUE;
            t = smooth(o->oTimer / 75.0f);
            vec3f_set(sEye, 260.0f - 330.0f * t, 1700.0f + 60.0f * t, -1760.0f);
            vec3f_copy(l->curPos, sEye);
            vec3f_copy(l->curFocus, sHeart);
            if (o->oTimer > SHOW_TIME || (!(gMarioState->action & ACT_FLAG_AIR) && gPlayer1Controller->stickMag > 10.0f)) {
                o->oAction = 2;
            }
            break;

        case 2:
            t = smooth((f32) o->oTimer / SHOW_SWING);
            dx = l->goalPos[0] - mx;
            dz = l->goalPos[2] - mz;
            from = atan2s(sEye[2] - mz, sEye[0] - mx);
            turn = (u16)(atan2s(dz, dx) - from) - 0x10000; // to the left, past the gear and below the topmost ledge
            dx = sqrtf(sqr(sEye[0] - mx) + sqr(sEye[2] - mz)) * (1.0f - t) + sqrtf(sqr(dx) + sqr(dz)) * t;
            vec3f_set(l->curPos, mx + dx * sins(from + (s32)(turn * t)), sEye[1] + (l->goalPos[1] - sEye[1]) * t * t,
                      mz + dx * coss(from + (s32)(turn * t)));
            for (i = 0; i < 3; i++) {
                l->curFocus[i] = sHeart[i] + (l->goalFocus[i] - sHeart[i]) * t;
            }
            if (o->oTimer >= SHOW_SWING) {
                o->oAction = 3;
            }
            break;

        default:
            return;
    }
    l->posHSpeed = l->posVSpeed = l->focHSpeed = l->focVSpeed = 0.0f; // stay there. It goes back to its own speed by itself
}

/** Molten gold drips from the heart into the pool, one drop every second beat. */
#define DROP_TIME 112
#define DROP_HANG 44

void bhv_slo_heart_drop_loop(void) {
    s32 t = o->oTimer % DROP_TIME, i;

    if (t < DROP_HANG) {
        f32 size = smooth((f32) t / DROP_HANG);

        cur_obj_unhide();
        o->oVelY = 0.0f;
        o->oPosY = o->oHomeY - 46.0f * size;
        cur_obj_scale(0.1f + 0.9f * size);
    } else if (o->oPosY > -56.0f) {
        o->oVelY -= 2.4f;
        o->oPosY += o->oVelY;
        o->header.gfx.scale[1] = 1.0f - o->oVelY * 0.007f;
        if (o->oPosY <= -56.0f) {
            cur_obj_hide();
            for (i = 0; i < 9; i++) {
                struct Object *ember = spawn_ember(sins(i * 0x1C72) * 70.0f, -20.0f, coss(i * 0x1C72) * 70.0f, 1.8f, 20);

                ember->oVelY = 7.0f + random_float() * 9.0f;
            }
            if (o->oDistanceToMario < 1900.0f) {
                cur_obj_play_sound_2(SOUND_GENERAL_QUIET_BUBBLE);
            }
        }
    }
}

/** The heart of the sun beats. */
void bhv_slo_heart_glow_loop(void) {
    s32 t = o->oTimer % 56;
    f32 beat = 0.0f;

    if (t < 10) {
        beat = sins(t * 0x8000 / 10);
    } else if (t >= 14 && t < 26) {
        beat = 0.7f * sins((t - 14) * 0x8000 / 12);
    }
    if ((t == 0 || t == 14) && o->oDistanceToMario < 1600.0f) {
        cur_obj_play_sound_2(SOUND_GENERAL_QUIET_POUND2);
    }
    cur_obj_scale(9.0f + 2.0f * beat);
    heart_camera();
    show_heart();
    place_coin_star();
}

/* ------------------------------------------------------------------ *
 * 13. What is in the air. One bhvSloAir stands at each source,          *
 *     0x00BB0000: BB = one of these. They rest while Mario is far away.  *
 * ------------------------------------------------------------------ */

enum { AIR_STEAM, AIR_VOLCANO, AIR_SNOW, AIR_WATERFALL, AIR_FALLING_STAR, AIR_POOL };

/** A soft cloud or a flake: grows, drifts, fades. */
static struct Object *spawn_puff(s32 model, f32 x, f32 y, f32 z, f32 size, f32 grow, s32 life) {
    struct Object *puff = spawn_object(o, model, bhvSloPuff);

    puff->header.gfx.node.flags |= GRAPH_RENDER_BILLBOARD;
    puff->oPosX = x;
    puff->oPosY = y;
    puff->oPosZ = z;
    puff->oSloSize = size;
    puff->oSloSpeed = grow;
    puff->oSloCount = life;
    puff->oSloPhase = random_float() * 65536.0f;
    puff->oOpacity = 0;
    obj_scale(puff, size);
    return puff;
}

void bhv_slo_puff_loop(void) {
    f32 t = (f32) o->oTimer / o->oSloCount;

    if (t >= 1.0f) {
        obj_mark_for_deletion(o);
        return;
    }
    o->oOpacity = 170.0f * sins(t * 0x8000);
    o->oPosX += o->oVelX + sins((s32) o->oSloPhase + o->oTimer * 0x500) * 1.6f;
    o->oPosY += o->oVelY;
    o->oPosZ += o->oVelZ + coss((s32) o->oSloPhase + o->oTimer * 0x380) * 1.6f;
    cur_obj_scale(o->oSloSize + o->oSloSpeed * o->oTimer);
}

/** Now and then one falls, high up and far behind everything, where the camera looks. */
static void falling_star(void) {
    if (o->oAction == 0) {
        if (o->oTimer > 200 + o->oSloCount) {
            s32 angle = atan2s(gLakituState.focus[2] - gLakituState.pos[2], gLakituState.focus[0] - gLakituState.pos[0])
                        + (s32) random_f32_around_zero(0x2000);
            s32 side = random_u16() & 1 ? 0x4000 : -0x4000;

            angle -= side / 7; // so that it crosses the middle of the picture
            o->oPosX = gLakituState.pos[0] + sins(angle) * 15000.0f;
            o->oPosY = gLakituState.pos[1] + 2300.0f + random_float() * 2000.0f;
            o->oPosZ = gLakituState.pos[2] + coss(angle) * 15000.0f;
            o->oVelX = sins(angle + side) * 260.0f;
            o->oVelY = -95.0f;
            o->oVelZ = coss(angle + side) * 260.0f;
            o->oSloCount = random_float() * 260.0f;
            o->oAction = 1;
        }
        return;
    }
    o->oPosX += o->oVelX;
    o->oPosY += o->oVelY;
    o->oPosZ += o->oVelZ;
    spawn_ember(o->oPosX, o->oPosY, o->oPosZ, 9.0f * sins(o->oTimer * 0x8000 / 26), 16);
    if (o->oTimer >= 25) {
        o->oAction = 0;
    }
}

void bhv_slo_air_loop(void) {
    s32 kind = o->oBehParams2ndByte;
    s32 t = gGlobalTimer;
    struct Object *puff;

    if (kind == AIR_FALLING_STAR) {
        falling_star();
        return;
    }
    if (o->oDistanceToMario > 3000.0f || (gTimeStopState & TIME_STOP_ENABLED)) {
        return;
    }
    switch (kind) {
        case AIR_STEAM: // the tea is still hot
            if ((t % 9) == 0) {
                puff = spawn_puff(MODEL_MIST, o->oPosX + random_f32_around_zero(150.0f), o->oPosY, o->oPosZ + random_f32_around_zero(150.0f), 0.8f, 0.045f, 55);
                puff->oVelY = 5.0f;
            }
            break;

        case AIR_VOLCANO: // the size of a stool, and active
            if ((t % 80) == (((o->oBehParams >> 24) & 0xFF) ? 40 : 0)) {
                s32 i;

                for (i = 0; i < 3; i++) {
                    puff = spawn_puff(MODEL_SMOKE, o->oPosX, o->oPosY + 12.0f * i, o->oPosZ, 0.9f, 0.05f, 40 + 6 * i);
                    puff->oVelY = 4.0f + i;
                }
                for (i = 0; i < 4; i++) {
                    puff = spawn_ember(o->oPosX, o->oPosY, o->oPosZ, 0.8f, 22);
                    puff->oPosX += random_f32_around_zero(50.0f);
                    puff->oPosZ += random_f32_around_zero(50.0f);
                    puff->oVelY = 5.0f + random_float() * 5.0f;
                }
                if (o->oDistanceToMario < 1200.0f) {
                    cur_obj_play_sound_2(SOUND_GENERAL_QUIET_BUBBLE2);
                }
            }
            break;

        case AIR_SNOW:
            if (t & 1) {
                puff = spawn_puff(MODEL_WHITE_PARTICLE_SMALL, o->oPosX + random_f32_around_zero(1900.0f), o->oPosY + 650.0f + random_f32_around_zero(400.0f),
                                  o->oPosZ + random_f32_around_zero(1900.0f), 0.9f + random_float() * 0.8f, 0.0f, 90);
                puff->oVelX = -2.0f;
                puff->oVelY = -7.0f;
            }
            cur_obj_play_sound_1(SOUND_ENV_WIND2);
            break;

        case AIR_WATERFALL: // of the moss planet, over the edge into the void
            if ((t % 5) == 0) {
                puff = spawn_puff(MODEL_MIST, o->oPosX + random_f32_around_zero(180.0f), o->oPosY + random_f32_around_zero(60.0f), o->oPosZ + random_f32_around_zero(180.0f),
                                  0.9f, 0.06f, 40);
                puff->oVelY = -7.0f;
            }
            cur_obj_play_sound_1(SOUND_ENV_WATERFALL2);
            break;

        case AIR_POOL: // sparks over the molten gold inside the sun
            if ((t % 5) == 0) {
                s32 angle = random_u16();
                f32 r = 130.0f + 430.0f * random_float();

                puff = spawn_ember(sins(angle) * r, -40.0f, coss(angle) * r, 0.5f + 0.5f * random_float(), 70);
                puff->oVelY = 4.0f + 4.0f * random_float();
            }
            if ((t % 47) == 0 && gMarioObject->oPosY < 700.0f) {
                cur_obj_play_sound_2(SOUND_GENERAL_QUIET_BUBBLE2);
            }
            break;
    }
}
