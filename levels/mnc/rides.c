// Midnight Carnival's rides: giant wheel, carousel, teacups; trapezes and spotlights of the big top.
#include "levels/mnc/common.h"

// ---- giant wheel: one turn in 60 seconds, the bottom moves east, so gondolas rise on the east side ----
#define WHEEL_R 1420.0f
#define WHEEL_SPEED (65536.0f / 1800.0f)
#define oWheelAngle oMncF0

void bhv_mnc_wheel_init(void) {
    struct Object *gondola;
    s32 i;

    for (i = 0; i < 8; i++) {
        gondola = spawn_object(o, MODEL_MNC_GONDOLA + (i & 1), bhvMncGondola);
        gondola->oBehParams2ndByte = i;
        gondola->oFaceAngleYaw = 0;
    }
}

void bhv_mnc_wheel_loop(void) {
    o->oWheelAngle += WHEEL_SPEED;
    if (o->oWheelAngle >= 65536.0f) {
        o->oWheelAngle -= 65536.0f;
    }
    o->oFaceAngleRoll = (s32) o->oWheelAngle;
    if (o->oDistanceToMario < 3600.0f) {
        cur_obj_play_sound_1(SOUND_ENV_ELEVATOR1);
        if ((o->oTimer % 75) == 0) {
            cur_obj_play_sound_2(SOUND_GENERAL_BOAT_TILT1);
        }
    }
}

#define oSway oMncF0
#define oSwayVel oMncF1
#define oWasOn oMncS0
#define oJumpFrames oMncS1 // how long ago Mario left this gondola by air, 0 = he didn't
#define PLANK_X 1430.0f    // the helter-skelter's plank, layout.py
#define PLANK_Y 2700.0f

/**
 * Always west of the gondola, between the two rims, looking east past Mario: on the way up the plank comes down right ahead.
 * Only over the top it swings back behind the wheel and looks south under the rim, across the whole park; so far to the west
 * that no spoke gets in the way. It never changes sides, or it would fly through the spokes.
 */
static void gondola_ride_camera(s16 angle) {
    Vec3f eye, focus;

    if (angle > -0x500 && angle < 0xB00) {
        vec3f_set(eye, o->oPosX - 430.0f, o->oPosY - 225.0f, o->oPosZ - 660.0f);
        vec3f_set(focus, o->oPosX + 20.0f, o->oPosY - 325.0f, o->oPosZ);
    } else {
        vec3f_set(eye, o->oPosX - 640.0f, o->oPosY - 130.0f, o->oPosZ + 70.0f);
        vec3f_set(focus, o->oPosX + 60.0f, o->oPosY - 285.0f, o->oPosZ);
    }
    mnc_ride_camera(eye, focus, 0.08f);
}

/**
 * The leap to the plank, seen steeply from above over the parasol: Mario, the gap and the plank are all in the picture, and east stays
 * "up" on the stick. If he misses, the camera swings out to the south-east and goes down with him, outside the wheel.
 */
static void gondola_leap_camera(void) {
    struct MarioState *m = gMarioState;
    Vec3f eye, focus;

    if (m->pos[1] > PLANK_Y - 160.0f) {
        vec3f_set(eye, o->oPosX - 180.0f, o->oPosY + 530.0f, o->oPosZ + 90.0f);
        vec3f_set(focus, (m->pos[0] + PLANK_X) * 0.5f, (m->pos[1] + PLANK_Y) * 0.5f, m->pos[2]);
        mnc_ride_camera(eye, focus, 0.24f);
    } else {
        vec3f_set(eye, 1900.0f, m->pos[1] + 340.0f, o->oPosZ + 900.0f);
        vec3f_set(focus, m->pos[0], m->pos[1] + 60.0f, m->pos[2]);
        mnc_ride_camera(eye, focus, 0.16f);
    }
}

/** While Mario is in the air after leaving this gondola: a hop inside it doesn't disturb the view, a leap to the east gets its own. */
static void gondola_follow_jump(s16 angle) {
    struct MarioState *m = gMarioState;
    f32 floor = o->oPosY - 380.0f;
    s32 inside = absf(m->pos[0] - o->oPosX) < 230.0f && absf(m->pos[2] - o->oPosZ) < 230.0f && m->pos[1] > floor - 20.0f;
    s32 near_plank = angle > 0 && floor > PLANK_Y - 500.0f && floor < PLANK_Y + 500.0f;

    if (!(m->action & ACT_FLAG_AIR) || o->oJumpFrames > 110) {
        o->oJumpFrames = 0;
        return;
    }
    o->oJumpFrames++;
    if (near_plank && (!inside || (m->forwardVel > 12.0f && sins(m->faceAngle[1]) > 0.5f)) && m->pos[0] > o->oPosX - 230.0f) {
        gondola_leap_camera();
    } else if (inside) {
        gondola_ride_camera(angle);
    } else {
        o->oJumpFrames = 0;
    }
}

void bhv_mnc_gondola_loop(void) {
    struct Object *wheel = o->parentObj;
    s16 angle = (s16) (0x2000 * o->oBehParams2ndByte - (s32) wheel->oWheelAngle); // from the top, clockwise seen from the south
    f32 x = wheel->oPosX + WHEEL_R * sins(angle);
    f32 y = wheel->oPosY + WHEEL_R * coss(angle);
    s32 on = mnc_mario_on();

    if (o->oAction == 0) {
        mnc_set_collision(MODEL_MNC_GONDOLA);
        o->oPosX = x;
        o->oPosY = y;
        o->oAction = 1;
    }
    mnc_move_to(x, y, wheel->oPosZ);

    // It swings a little on its pin when Mario lands on it. Only what is seen swings, the floor stays level.
    if (on && !(absf(o->oPosX - wheel->oPosX) < 420.0f && o->oPosY < wheel->oPosY)) {
        gondola_ride_camera(angle);
        o->oJumpFrames = 1;
    } else if (o->oJumpFrames != 0) {
        gondola_follow_jump(angle);
    }
    if (on && !o->oWasOn) {
        o->oSwayVel += (gMarioState->pos[0] < o->oPosX) ? -90.0f : 90.0f;
        cur_obj_play_sound_2(SOUND_GENERAL_BOAT_TILT2);
    }
    o->oWasOn = on;
    o->oSwayVel = (o->oSwayVel - o->oSway * 0.012f) * 0.975f;
    o->oSway += o->oSwayVel;

    load_object_collision_model();
    mnc_draw_tilted(0, 0, (s16) (o->oSway + 0x90 * sins(o->oTimer * 0x1A0 + o->oBehParams2ndByte * 0x2B00)));
}

// ---- carousel: one turn in 20 seconds, eight horses go up and down on it ----
#define CAROUSEL_SPEED 109

void bhv_mnc_carousel_init(void) {
    struct Object *horse;
    s32 i;

    mnc_set_collision(MODEL_MNC_CAROUSEL);
    for (i = 0; i < 8; i++) {
        horse = spawn_object(o, (i & 1) ? MODEL_MNC_HORSE_DARK : MODEL_MNC_HORSE, bhvMncHorse);
        horse->oBehParams2ndByte = i;
    }
}

void bhv_mnc_carousel_loop(void) {
    o->oAngleVelYaw = CAROUSEL_SPEED;
    o->oFaceAngleYaw += CAROUSEL_SPEED;
    if (o->oDistanceToMario < 2200.0f) {
        cur_obj_play_sound_1(SOUND_ENV_MERRY_GO_ROUND_CREAKING);
    }
    load_object_collision_model();
}

void bhv_mnc_horse_loop(void) {
    struct Object *carousel = o->parentObj;
    s32 i = o->oBehParams2ndByte;
    s16 angle = carousel->oFaceAngleYaw + 0x2000 * i;
    f32 r = (i & 1) ? 440.0f : 650.0f;
    f32 up = 35.0f - 35.0f * coss(o->oTimer * 0x140 + (i / 2) * 0x4000 + (i & 1) * 0x8000);

    if (o->oAction == 0) {
        mnc_set_collision(MODEL_MNC_HORSE);
        o->oAction = 1;
        o->oPosX = carousel->oPosX + r * sins(angle);
        o->oPosZ = carousel->oPosZ + r * coss(angle);
    }
    mnc_move_to(carousel->oPosX + r * sins(angle), carousel->oPosY + 45.0f + up, carousel->oPosZ + r * coss(angle));
    o->oAngleVelYaw = CAROUSEL_SPEED;
    o->oFaceAngleYaw = (s16) (angle + 0x4000);
    load_object_collision_model();
    // galloping: the nose goes up on the way down and down on the way up
    mnc_draw_tilted((s16) (0x280 * sins(o->oTimer * 0x140 + (i / 2) * 0x4000 + (i & 1) * 0x8000)), o->oFaceAngleYaw, 0);
}

// ---- teacups: the dish turns slowly, the cups turn the other way. In a cup Mario is spun faster and faster until it throws him up ----
#define TEACUPS_SPEED 70
#define CUP_R 345.0f
#define CUP_DIZZY 75 // frames until the throw
#define oCupSpin oMncF0
#define oCupFrames oMncS0

void bhv_mnc_teacups_init(void) {
    struct Object *cup;
    s32 i;

    mnc_set_collision(MODEL_MNC_TEACUPS);
    for (i = 0; i < 5; i++) {
        cup = spawn_object(o, MODEL_MNC_CUP + i, bhvMncCup);
        cup->oBehParams2ndByte = i;
    }
}

void bhv_mnc_teacups_loop(void) {
    o->oAngleVelYaw = TEACUPS_SPEED;
    o->oFaceAngleYaw += TEACUPS_SPEED;
    if (o->oDistanceToMario < 1500.0f) {
        cur_obj_play_sound_1(SOUND_ENV_ELEVATOR2);
    }
    load_object_collision_model();
}

void bhv_mnc_cup_loop(void) {
    struct Object *dish = o->parentObj;
    s16 angle = dish->oFaceAngleYaw + o->oBehParams2ndByte * (65536 / 5);
    f32 dx = gMarioState->pos[0] - o->oPosX;
    f32 dz = gMarioState->pos[2] - o->oPosZ;

    if (o->oAction == 0) {
        mnc_set_collision(MODEL_MNC_CUP);
        o->oAction = 1;
        o->oPosX = dish->oPosX + CUP_R * sins(angle);
        o->oPosZ = dish->oPosZ + CUP_R * coss(angle);
    }
    if (mnc_mario_on() && dx * dx + dz * dz < 100.0f * 100.0f) {
        o->oCupFrames++;
        o->oCupSpin = approach_f32_symmetric(o->oCupSpin, 0x1200, 0x40);
        if ((o->oCupFrames % 12) == 1) {
            play_sound(SOUND_GENERAL2_ROTATING_BLOCK_CLICK, o->header.gfx.cameraToObject);
        }
        if (o->oCupFrames >= CUP_DIZZY) { // up he goes
            o->oCupFrames = 0;
            gMarioState->pos[1] += 20.0f;
            gMarioState->vel[1] = 74.0f;
            mario_set_forward_vel(gMarioState, 0.0f);
            set_mario_action(gMarioState, ACT_TWIRLING, 1);
            play_sound(SOUND_MARIO_TWIRL_BOUNCE, gMarioState->marioObj->header.gfx.cameraToObject);
            cur_obj_play_sound_2(SOUND_GENERAL_BOING1);
            spawn_mist_particles();
        }
    } else {
        o->oCupFrames = 0;
        o->oCupSpin = approach_f32_symmetric(o->oCupSpin, -190.0f, 0x30);
    }
    mnc_move_to(dish->oPosX + CUP_R * sins(angle), dish->oPosY, dish->oPosZ + CUP_R * coss(angle));
    o->oAngleVelYaw = (s32) o->oCupSpin;
    o->oFaceAngleYaw += (s32) o->oCupSpin;
    load_object_collision_model();
}

// ---- trapeze: placed at the seat's lowest point, hangs from 900 above. BB = 0 or 1: the two swing against each other ----
#define TRAPEZE_L 900.0f
#define TRAPEZE_SWING DEG(20.5) // in the middle the two seats almost touch
#define TRAPEZE_STEP (65536 / 150)

void bhv_mnc_trapeze_loop(void) {
    s16 swing;

    if (o->oAction == 0) {
        mnc_set_collision(MODEL_MNC_TRAPEZE);
        o->oAction = 1;
    }
    o->oMncS0 += TRAPEZE_STEP;
    swing = (s16) (TRAPEZE_SWING * sins(o->oMncS0 + o->oBehParams2ndByte * 0x8000));
    mnc_move_to(o->oHomeX + TRAPEZE_L * sins(swing), o->oHomeY + TRAPEZE_L * (1.0f - coss(swing)), o->oHomeZ);
    if (((o->oMncS0 & 0x7FFF) < TRAPEZE_STEP) && o->oDistanceToMario < 1500.0f) {
        cur_obj_play_sound_2(SOUND_GENERAL_PENDULUM_SWING);
    }
    load_object_collision_model();
    mnc_draw_tilted(-swing, 0x4000, 0);
}

// ---- spotlight: a cone of light that follows somebody. BB = 0: Mario, 1 and 2: wander, Big Boo while he performs ----
#define SPOT_LENGTH 2300.0f
#define oSpotX oMncF0
#define oSpotZ oMncF1
#define oSpotPool OBJECT_FIELD_OBJ(0x1D)

void bhv_mnc_spotlight_init(void) {
    o->oSpotPool = spawn_object(o, MODEL_MNC_SPOT_POOL, bhvMncSpotPool);
    o->oSpotX = o->oPosX;
    o->oSpotZ = o->oPosZ;
}

void bhv_mnc_spotlight_loop(void) {
    struct Object *boo = mnc_find(bhvBalconyBigBoo);
    struct Object *star = mnc_find(bhvStarSpawnCoordinates);
    s32 i = o->oBehParams2ndByte;
    s32 t = o->oTimer * (i == 1 ? 0xB0 : -0xD0);
    f32 x = (i == 1 ? -250.0f : 250.0f) + 620.0f * sins(t);
    f32 z = 520.0f * coss(t + 0x1800);
    f32 speed = 0.06f, dx, dz, d, length;

    if (star != NULL) {
        x = star->oPosX + 90.0f * sins(0x5555 * i);
        z = star->oPosZ + 90.0f * coss(0x5555 * i);
        speed = 0.12f;
    } else if (i == 0) {
        x = gMarioState->pos[0];
        z = gMarioState->pos[2];
        speed = 0.12f;
    } else if (gMncShowState == 1 || (gMncShowState == 2 && boo == NULL)) { // the announcement: all on the middle tub
        x = (i == 1) ? -60.0f : 60.0f;
        z = -760.0f;
        speed = 0.15f;
    } else if (boo != NULL) {
        x = boo->oPosX + 60.0f * sins(t * 4);
        z = boo->oPosZ + 60.0f * coss(t * 4);
        speed = 0.09f;
    }
    d = sqrtf(x * x + z * z);
    if (d > 1500.0f) { // the lamps don't reach the seats
        x *= 1500.0f / d;
        z *= 1500.0f / d;
    }
    o->oSpotX += (x - o->oSpotX) * speed;
    o->oSpotZ += (z - o->oSpotZ) * speed;

    dx = o->oSpotX - o->oPosX;
    dz = o->oSpotZ - o->oPosZ;
    d = sqrtf(dx * dx + dz * dz);
    length = sqrtf(d * d + o->oPosY * o->oPosY) / SPOT_LENGTH;
    obj_scale_xyz(o, 1.0f, length, 1.0f);
    o->oFaceAngleYaw = atan2s(dz, dx);
    o->oFaceAnglePitch = -atan2s(o->oPosY, d); // the cone hangs down, -y; a negative pitch lifts its end forwards
    if (o->oSpotPool != NULL) {
        o->oSpotPool->oPosX = o->oSpotX;
        o->oSpotPool->oPosY = 3.0f;
        o->oSpotPool->oPosZ = o->oSpotZ;
        o->oSpotPool->oFaceAngleYaw = o->oFaceAngleYaw;
        obj_scale_xyz(o->oSpotPool, 1.0f, 1.0f, length);
    }
}
