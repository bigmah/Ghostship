// The machines of course 16. Behavior scripts are in behaviors.c, models, places and paths in expansion/levels/tbt/machines.py.
#include <libultraship.h>
#include "sm64.h"
#include "types.h"
#include "audio/external.h"
#include "behavior_data.h"
#include "engine/behavior_script.h"
#include "engine/math_util.h"
#include "engine/surface_collision.h"
#include "engine/surface_load.h"
#include "game/area.h"
#include "game/camera.h"
#include "game/interaction.h"
#include "game/level_update.h"
#include "game/mario.h"
#include "game/obj_behaviors.h"
#include "game/object_helpers.h"
#include "game/object_list_processor.h"
#include "game/spawn_sound.h"
#include "game/platform_displacement.h"
#include "model_ids.h"
#include "object_constants.h"
#include "object_fields.h"
#include "seq_ids.h"
#include "cc_objects.h"
#include "objects.h"

#define o gCurrentObject
#define DEG(a) ((s16) ((a) * (65536.0f / 360.0f)))
#define FIRST_FRAME (o->oAction == 0 && o->oTimer == 0)

#define oTbtA OBJECT_FIELD_F32(0x1B)
#define oTbtB OBJECT_FIELD_F32(0x1C)
#define oTbtC OBJECT_FIELD_F32(0x1D)
#define oTbtN OBJECT_FIELD_S32(0x1E)
#define oTbtReady OBJECT_FIELD_S32(0x1F)
#define oTbtObj OBJECT_FIELD_OBJ(0x1B)

extern void obj_spawn_yellow_coins(struct Object *obj, s8 nCoins);

// -- what several of them need -----------------------------------------------------------------------------------

/** TRUE when Mario stands, walks or slides on this object; not in the air. */
static s32 mario_rides(void) {
    return gMarioObject->platform == o;
}

/** Mario stops and looks on as soon as he's on his feet. Call it every frame of a scene, then let_mario_go(). */
static void hold_mario(void) {
    if (gMarioState->action == ACT_WAITING_FOR_DIALOG && gMarioState->pos[1] > gMarioState->floorHeight + 20.0f) {
        set_mario_action(gMarioState, ACT_FREEFALL, 0);  // what he stood on is gone
        mario_set_forward_vel(gMarioState, 0.0f);
    } else if (!(gMarioState->action & (ACT_FLAG_AIR | ACT_FLAG_INTANGIBLE | ACT_FLAG_INVULNERABLE | ACT_FLAG_SWIMMING))) {
        mario_set_forward_vel(gMarioState, 0.0f);
        set_mario_action(gMarioState, ACT_WAITING_FOR_DIALOG, 0);
    }
}

static void let_mario_go(void) {
    if (gMarioState->action == ACT_WAITING_FOR_DIALOG) {
        set_mario_action(gMarioState, ACT_IDLE, 0);
    }
}

static f32 mario_distance(f32 x, f32 z) {
    f32 dx = gMarioState->pos[0] - x, dz = gMarioState->pos[2] - z;

    return sqrtf(dx * dx + dz * dz);
}

/** Moves the object and publishes how far, for whoever stands on it. */
static void move_to(f32 x, f32 y, f32 z, s16 pitch, s16 yaw, s16 roll) {
    o->oVelX = x - o->oPosX;
    o->oVelZ = z - o->oPosZ;
    o->oAngleVelPitch = (s16) (pitch - o->oFaceAnglePitch);
    o->oAngleVelYaw = (s16) (yaw - o->oFaceAngleYaw);
    o->oAngleVelRoll = (s16) (roll - o->oFaceAngleRoll);
    o->oPosX = x;
    o->oPosY = y;
    o->oPosZ = z;
    o->oFaceAnglePitch = pitch;
    o->oFaceAngleYaw = yaw;
    o->oFaceAngleRoll = roll;
}

static void not_moving(void) {
    o->oVelX = o->oVelZ = 0.0f;
    o->oAngleVelPitch = o->oAngleVelYaw = o->oAngleVelRoll = 0;
}

/** TRUE when a box that belongs to the object (left, right, bottom, top, back, front) is between the camera and Mario's chest. */
static s32 hides_mario(f32 x0, f32 x1, f32 y0, f32 y1, f32 z0, f32 z1) {
    f32 sn = sins(o->oFaceAngleYaw), cs = coss(o->oFaceAngleYaw), p[2][3], lo = 0.0f, hi = 1.0f, a, b, t, low[3], high[3];
    const f32 *at[2] = { gLakituState.pos, gMarioState->pos };
    s32 i;

    if (gMarioObject == NULL || o->oDistanceToMario > 1600.0f) {
        return FALSE;
    }
    for (i = 0; i < 2; i++) {
        f32 dx = at[i][0] - o->oPosX, dz = at[i][2] - o->oPosZ;

        p[i][0] = dx * cs - dz * sn;
        p[i][1] = at[i][1] - o->oPosY + 90.0f * i;
        p[i][2] = dx * sn + dz * cs;
    }
    vec3f_set(low, x0 - 40.0f, y0 - 20.0f, z0 - 40.0f);
    vec3f_set(high, x1 + 40.0f, y1 + 20.0f, z1 + 40.0f);
    for (i = 0; i < 3; i++) {   // clip the line of sight by the three pairs of planes
        f32 d = p[1][i] - p[0][i];

        if (absf(d) < 0.01f) {
            if (p[0][i] < low[i] || p[0][i] > high[i]) {
                return FALSE;
            }
            continue;
        }
        a = (low[i] - p[0][i]) / d;
        b = (high[i] - p[0][i]) / d;
        if (a > b) {
            t = a, a = b, b = t;
        }
        lo = max(lo, a);
        hi = min(hi, b);
    }
    return lo < hi && lo < 0.97f;
}

static struct ObjectHitbox sHitHitbox = {
    /* interactType:      */ INTERACT_DAMAGE,
    /* downOffset:        */ 0,
    /* damageOrCoinValue: */ 1,
    /* health:            */ 0,
    /* numLootCoins:      */ 0,
    /* radius:            */ 90,
    /* height:            */ 160,
    /* hurtboxRadius:     */ 0,
    /* hurtboxHeight:     */ 0,
};

/** Hurts Mario a little and knocks him over. */
static void hits_mario(s16 radius, s16 height, s16 down) {
    sHitHitbox.radius = radius;
    sHitHitbox.height = height;
    sHitHitbox.downOffset = down;
    obj_set_hitbox(o, &sHitHitbox);
    o->oInteractStatus = 0;
}

/** A cloud. oTbtA: size, oTbtB: rise per frame; keeps oVelX/oVelZ. Dust grows and fades, cotton wool (oTbtN) shrinks to nothing. */
void bhv_tbt_puff_loop(void) {
    f32 t = o->oTimer / 26.0f;

    if (o->oTbtN) {
        cur_obj_scale(o->oTbtA * (t < 0.3f ? 0.4f + 2.0f * t : 1.4f * (1.0f - t)));
        o->oFaceAngleYaw += 0x200;
    } else {
        cur_obj_scale(o->oTbtA * (0.35f + 0.65f * sqrtf(t)));
        o->oOpacity = 220.0f * (1.0f - t);
    }
    o->oPosX += o->oVelX;
    o->oPosY += o->oTbtB * (1.0f - 0.6f * t);
    o->oPosZ += o->oVelZ;
    if (o->oTimer >= 25) {
        obj_mark_for_deletion(o);
    }
}

static void puff(s32 cotton, f32 x, f32 y, f32 z, f32 size, f32 rise, f32 spread) {
    struct Object *p = spawn_object(o, cotton ? MODEL_TBT_COTTON : MODEL_MIST, cotton ? bhvTbtCotton : bhvTbtPuff);

    if (p != NULL) {
        p->oPosX = x;
        p->oPosY = y;
        p->oPosZ = z;
        p->oTbtA = size;
        p->oTbtB = rise;
        p->oTbtN = cotton;
        p->oFaceAngleYaw = random_u16();
        p->oVelX = (random_float() - 0.5f) * spread;
        p->oVelZ = (random_float() - 0.5f) * spread;
    }
}

/** Dust thrown out to all sides. */
static void dust_ring(f32 x, f32 y, f32 z, f32 size, s32 count, f32 speed) {
    s32 i;

    for (i = 0; i < count; i++) {
        struct Object *p = spawn_object(o, MODEL_MIST, bhvTbtPuff);

        if (p != NULL) {
            s16 a = i * 0x10000 / count + random_u16() / 16;

            p->oPosX = x;
            p->oPosY = y;
            p->oPosZ = z;
            p->oTbtA = size;
            p->oTbtB = 2.0f;
            p->oVelX = speed * sins(a);
            p->oVelZ = speed * coss(a);
        }
    }
}

// -- the train ---------------------------------------------------------------------------------------------------
// Four cars on one path. Whoever jumps up from a car keeps its speed until he lands, as on a real one.
#define STATION_STOP 1720.0f  // where the engine halts
#define STATION_WAIT 150
#define BOGIE 170.0f          // wheels are this far from the middle of a car
#define TUNNEL_IN 6500.0f     // the bed
#define CAR_FLOOR 200.0f       // above the rails

static struct {
    f32 s;               // distance of the engine on the track
    f32 speed;
    f32 chug;            // distance since the last puff
    s32 halt;            // frames still to wait at the station
    s32 left;            // it has left the station and doesn't stop until it has been round
    s32 airTime;         // frames since the rider jumped up
    s32 star;
    struct Object *under; // the car that carries Mario
} sTrain;

static void track_at(f32 s, Vec3f out) {
    f32 t = s / TBT_TRACK_LENGTH;
    s32 i, k;

    t = (t - floorf(t)) * tbt_track_path_count;
    i = (s32) t % tbt_track_path_count;
    t -= (s32) t;
    for (k = 0; k < 3; k++) {
        f32 a = tbt_track_path[i][k];

        out[k] = a + (tbt_track_path[(i + 1) % tbt_track_path_count][k] - a) * t;
    }
}

/** Distance from a to b along the way of the train, 0 to one round. */
static f32 track_ahead(f32 a, f32 b) {
    f32 d = b - a;

    while (d < 0.0f) d += TBT_TRACK_LENGTH;
    while (d >= TBT_TRACK_LENGTH) d -= TBT_TRACK_LENGTH;
    return d;
}

static s32 train_passes(f32 s) {
    return track_ahead(sTrain.s - sTrain.speed, s) < sTrain.speed;
}

static void whistle(void) {
    if (mario_distance(o->oPosX, o->oPosZ) < 4500.0f || sTrain.under != NULL) {
        s32 i;

        cc_play_note(SEQ_TBT_WHISTLE, 0);
        for (i = 0; i < 4; i++) {
            puff(TRUE, o->oPosX, o->oPosY + 510.0f, o->oPosZ, 0.5f, 9.0f, 16.0f);
        }
    }
}

static void train_drive(void) {
    f32 target, d;

    if (sTrain.halt > 0) {
        sTrain.speed = 0.0f;
        sTrain.halt--;
        if (sTrain.halt == 45) {
            whistle();
        }
        if (sTrain.halt % 12 == 0) {
            puff(TRUE, o->oPosX + 90.0f, o->oPosY + 60.0f, o->oPosZ - 200.0f, 0.5f, 2.0f, 16.0f);
        }
        return;
    }
    target = sTrain.s < TBT_CLIMB || sTrain.s > TBT_FLOOR ? 25.0f
           : sTrain.s < TBT_BRIDGE                        ? 18.0f
           : sTrain.s < TBT_FALL                          ? 16.0f
                                                          : 26.0f;
    d = track_ahead(sTrain.s, STATION_STOP);
    if (sTrain.left && d > TBT_TRACK_LENGTH / 2.0f) {
        sTrain.left = FALSE;
    }
    if (!sTrain.left && d < 1300.0f) {
        f32 brake = sqrtf(0.5f * d) + 0.6f;

        if (brake < target) {
            target = brake;
        }
        if (d < 1.5f) {
            sTrain.left = TRUE;
            sTrain.halt = STATION_WAIT;
            cur_obj_play_sound_2(SOUND_GENERAL_FLAME_OUT);
            return;
        }
    }
    sTrain.speed = sTrain.speed < target ? min(sTrain.speed + 0.25f, target) : max(sTrain.speed - 0.7f, target);
    sTrain.s = track_ahead(0.0f, sTrain.s + sTrain.speed);
    if (train_passes(TUNNEL_IN) || train_passes(TBT_CLIMB - 700.0f) || train_passes(TBT_FLOOR - 200.0f)) {
        whistle();
    }
}

/** Mario on the rails before the engine is tossed aside. */
static void train_bumps(void) {
    struct MarioState *m = gMarioState;
    f32 dx = m->pos[0] - o->oPosX, dy = m->pos[1] - o->oPosY, dz = m->pos[2] - o->oPosZ;
    f32 sn = sins(o->oFaceAngleYaw), cs = coss(o->oFaceAngleYaw);
    f32 along = dx * sn + dz * cs, side = dx * cs - dz * sn;

    if (sTrain.speed < 6.0f || along < 200.0f || along > 420.0f || absf(side) > 215.0f || dy < -80.0f || dy > 165.0f
        || (m->action & (ACT_FLAG_INVULNERABLE | ACT_FLAG_INTANGIBLE))) {
        return;
    }
    m->faceAngle[1] = o->oFaceAngleYaw + (side > 0.0f ? 0x4000 : -0x4000) + 0x8000;
    drop_and_set_mario_action(m, ACT_THROWN_BACKWARD, 0);
    mario_set_forward_vel(m, -36.0f);
    m->vel[1] = 42.0f;
    if (m->invincTimer == 0) {
        m->hurtCounter += 4;
    }
    m->invincTimer = 30;
    cur_obj_play_sound_2(SOUND_GENERAL_BIG_POUND);
    cc_play_note(SEQ_TBT_WHISTLE, 3);
    dust_ring(m->pos[0], m->pos[1] + 60.0f, m->pos[2], 1.6f, 6, 12.0f);
}

/** Up on the viaduct, for whoever came by train. */
static void train_star(void) {
    if (!sTrain.star && sTrain.under != NULL && sTrain.s > TBT_CLIMB + 1000.0f && sTrain.s < TBT_BRIDGE - 500.0f) {
        sTrain.star = TRUE;
        spawn_default_star(-1500.0f, 1135.0f, -5850.0f);
    }
}

/**
 * Loads the collision so that walls stay upright on a slope: only the floors tilt. Turned with the car, the ends of cargo and cabins
 * would lean over whoever stands before them, count as a ceiling and squash him all the way down.
 */
static void load_upright_collision(void) {
    f32 up = 1.0f / coss(o->oFaceAnglePitch);
    s32 k;

    obj_build_transform_from_pos_and_angle(o, O_POS_INDEX, O_FACE_ANGLE_INDEX);
    for (k = 0; k < 3; k++) {   // the floor of the car stays where it is
        o->transform[3][k] += CAR_FLOOR * (o->transform[1][k] - (k == 1 ? up : 0.0f));
        o->transform[1][k] = k == 1 ? up : 0.0f;
    }
    o->header.gfx.throwMatrix = &o->transform;
    load_object_collision_model();
    o->header.gfx.throwMatrix = NULL;   // the model itself leans
}

// byte 1: star, byte 2: 0 engine, 1-3 cars
void bhv_tbt_train_loop(void) {
    static const Collision *const sCollision[] = { tbt_engine_collision, tbt_wagon_a_collision, tbt_wagon_b_collision, tbt_caboose_collision };
    s32 number = o->oBehParams2ndByte;
    struct Object *platform = gMarioObject->platform;
    Vec3f front, rear;
    f32 s, dx, dy, dz, wasY = o->oPosY;

    if (!o->oTbtReady && number == 0) {
        bzero(&sTrain, sizeof(sTrain));
        sTrain.s = TBT_TRAIN_START;
        sTrain.speed = 25.0f;
    } else if (number == 0) {
        train_drive();
    }
    s = sTrain.s - number * TBT_TRAIN_SPACING;
    track_at(s + BOGIE, front);
    track_at(s - BOGIE, rear);
    dx = front[0] - rear[0];
    dy = front[1] - rear[1];
    dz = front[2] - rear[2];
    move_to((front[0] + rear[0]) / 2.0f, (front[1] + rear[1]) / 2.0f, (front[2] + rear[2]) / 2.0f,
            -atan2s(sqrtf(dx * dx + dz * dz), dy), atan2s(dz, dx), 0);
    if (!o->oTbtReady) {
        o->oTbtReady = TRUE;
        o->collisionData = (Collision *) sCollision[number];
        not_moving();
    }

    if (platform == o) {
        sTrain.under = o;
        sTrain.airTime = 0;
    } else if (sTrain.under == o) {
        if (platform == NULL && (gMarioState->action & ACT_FLAG_AIR) && ++sTrain.airTime < 90) {
            apply_platform_displacement(TRUE, o);
            gMarioState->pos[1] += o->oPosY - wasY;
        } else {
            sTrain.under = NULL;
        }
    }
    load_upright_collision();

    // while Mario rides, the camera often sits in the cargo of the car behind him: that one isn't drawn then
    if (sTrain.under != NULL && sTrain.under != o && sqr(gLakituState.pos[0] - o->oPosX) + sqr(gLakituState.pos[2] - o->oPosZ) < sqr(430.0f)) {
        cur_obj_hide();
    } else {
        cur_obj_unhide();
    }
    if (number == 0) {
        sTrain.chug += sTrain.speed;
        if (sTrain.chug > 190.0f) {
            Vec3f f;

            sTrain.chug -= 190.0f;
            track_at(sTrain.s + 200.0f, f);
            puff(TRUE, f[0], f[1] + 600.0f, f[2], sTrain.s > TBT_CLIMB && sTrain.s < TBT_BRIDGE ? 1.5f : 1.0f, 12.0f, 5.0f);
            cur_obj_play_sound_2(SOUND_GENERAL_QUIET_POUND2);
        }
        train_bumps();
        train_star();
    }
}

// -- yo-yos ------------------------------------------------------------------------------------------------------
// They hang from the slats of the bed and drop on the wagons that pass below. Byte 2: which one.
#define YOYO_HIGH 770.0f
#define YOYO_LOW 330.0f
#define YOYO_TIME 66

/** Lowest height at which it doesn't touch the car below; cars are high at different places. */
static f32 yoyo_clearance(f32 at) {
    f32 low = YOYO_LOW;
    s32 i;

    for (i = 0; i < 4; i++) {
        f32 d = track_ahead(sTrain.s - i * TBT_TRAIN_SPACING - 400.0f, at) - 400.0f; // how far before the middle of the car
        f32 top = i == 0 ? 700.0f : i == 2 ? 690.0f : i == 3 ? 600.0f : YOYO_LOW;

        if (d > -340.0f && d < 340.0f + 9.0f * sTrain.speed && top > low) {
            low = top;
        }
    }
    return low;
}

void bhv_tbt_yoyo_loop(void) {
    s32 t = (o->oTimer + o->oBehParams2ndByte * YOYO_TIME / 3) % YOYO_TIME;
    f32 y, low = yoyo_clearance(tbt_yoyo_places[o->oBehParams2ndByte]);

    if (t < 20) {
        y = YOYO_HIGH - (YOYO_HIGH - YOYO_LOW) * t * t / 400.0f;
    } else if (t < 36) {
        y = YOYO_LOW + 14.0f * absf(sins((t - 20) * 0x1000));
    } else if (t < 56) {
        f32 u = (56 - t) / 20.0f;

        y = YOYO_HIGH - (YOYO_HIGH - YOYO_LOW) * u * u;
    } else {
        y = YOYO_HIGH;
    }
    y = max(y, low);
    if (absf(y - o->oPosY) > 46.0f) {
        y = o->oPosY + (y > o->oPosY ? 46.0f : -46.0f);
    }
    o->oFaceAngleRoll += t < 36 ? 0x1200 : -0x1200;
    o->oPosY = y;
    if (o->oDistanceToMario < 1500.0f && (t == 1 || t == 36)) {
        cur_obj_play_sound_2(t == 1 ? SOUND_GENERAL_SWISH_AIR : SOUND_GENERAL_SWISH_AIR_2);
    }
    hits_mario(80, 170, 85);
}

// -- dominoes ----------------------------------------------------------------------------------------------------
// Number 0 is pushed over by Mario; each one falls onto the next. Lying they are the way up into the toy chest.
#define CHEST_X 3300.0f  // edge of the toy chest, and how high it is
#define CHEST_Y 800.0f

enum { DOMINO_STANDS, DOMINO_FALLS, DOMINO_LIES };

static struct {
    struct Object *tile[TBT_DOMINO_COUNT];
    s32 running;       // the wave is under way
    s32 front;         // number of the last one that has been hit
    s32 pushed;        // frames that Mario has been leaning on the first one
    s32 chest;         // 0 closed, 1 opening, 2 open
    Vec3f eye, look;   // of the camera
} sDominoes;

/** How far (0 to 0x4000) domino i can fall before it touches the next one. */
static s16 domino_limit(s32 i) {
    f32 h = tbt_domino_chain[i][3], x, y, dx, dy, cd, u, r, thick;
    s16 a, best;

    if (i == TBT_DOMINO_COUNT - 1) {
        return atan2s(CHEST_Y, CHEST_X - tbt_domino_chain[i][0]);
    }
    // the back of the next one, as a line from its lower edge up, seen from the pivot of this one; lengths in heights of this one
    a = sDominoes.tile[i + 1]->oFaceAnglePitch;
    r = tbt_domino_chain[i + 1][3] / h;
    thick = 0.15f * r;
    x = tbt_domino_chain[i + 1][0] - tbt_domino_chain[i][0];
    y = tbt_domino_chain[i + 1][1] - tbt_domino_chain[i][1];
    x = sqrtf(x * x + y * y) / h - thick * coss(a);
    y = thick * sins(a);
    dx = sins(a);
    dy = coss(a);
    best = atan2s(y, x);
    cd = x * dx + y * dy;
    u = cd * cd - x * x - y * y + 1.0f;
    if (u > 0.0f) {
        u = -cd + sqrtf(u);  // where the upper edge of this one meets that line
        if (u > 0.0f && u < r) {
            s16 top = atan2s(y + u * dy, x + u * dx);

            best = min(best, top);
        }
    }
    return best;
}

static void domino_hit(s32 i) {
    struct Object *d = sDominoes.tile[i];

    d->oAction = DOMINO_FALLS;
    d->oTbtB = 4.4f - 0.15f * i;  // degrees per frame
    sDominoes.front = i;
}

/** Follows the wave from the side, the chest ahead. */
static void domino_camera(s32 start) {
    const f32 *d = tbt_domino_chain[sDominoes.front];
    f32 h = d[3];
    Vec3f look, eye;
    s32 k;

    vec3f_set(look, d[0] + 0.5f * h + 80.0f, 0.45f * h, d[1]);
    vec3f_set(eye, d[0] - 120.0f - 0.55f * h, 230.0f + 0.62f * h, max(3790.0f, d[1] - 620.0f - 0.95f * h)); // not onto the rails
    for (k = 0; k < 3; k++) {
        if (start) {
            sDominoes.look[k] = look[k];
            sDominoes.eye[k] = eye[k];
        } else {
            sDominoes.look[k] += (look[k] - sDominoes.look[k]) * 0.16f;
            sDominoes.eye[k] += (eye[k] - sDominoes.eye[k]) * 0.11f;
        }
    }
    cc_watch(sDominoes.eye[0], sDominoes.eye[1], sDominoes.eye[2], sDominoes.look[0], sDominoes.look[1], sDominoes.look[2], TRUE);
}

static s32 mario_hits_domino(s32 i) {
    struct MarioState *m = gMarioState;
    f32 h = tbt_domino_chain[i][3], sn = sins(o->oFaceAngleYaw), cs = coss(o->oFaceAngleYaw);
    f32 dx = m->pos[0] - o->oPosX, dz = m->pos[2] - o->oPosZ;
    f32 along = dx * sn + dz * cs + 0.075f * h, side = dx * cs - dz * sn;

    if (absf(along) > 0.075f * h + 115.0f || absf(side) > 0.25f * h + 110.0f || m->pos[1] > h + 60.0f) {
        return FALSE;
    }
    if (m->action == ACT_GROUND_POUND_LAND || (m->flags & (MARIO_PUNCHING | MARIO_KICKING | MARIO_TRIPPING))
        || ((m->action & ACT_FLAG_ATTACKING) && m->action != ACT_GROUND_POUND && m->forwardVel > 20.0f)) {
        return TRUE;
    }
    // a gentle push is enough for the smallest one
    if (i == 0 && m->wall != NULL && m->wall->object == o && m->intendedMag > 4.0f) {
        return ++sDominoes.pushed > 12;
    }
    return FALSE;
}

/** He stands where it would fall: it only rocks, and he goes round it. */
static s32 mario_before_domino(void) {
    f32 dx = gMarioState->pos[0] - o->oPosX, dz = gMarioState->pos[2] - o->oPosZ;

    return dx * sins(o->oFaceAngleYaw) + dz * coss(o->oFaceAngleYaw) > 30.0f;
}

void bhv_tbt_domino_loop(void) {
    s32 i = o->oBehParams2ndByte, last = i == TBT_DOMINO_COUNT - 1;

    if (!o->oTbtReady) {
        o->oTbtReady = TRUE;
        sDominoes.tile[i] = o;
        cur_obj_scale(tbt_domino_chain[i][3] / 1000.0f);
        if (last) {
            sDominoes.running = sDominoes.chest = sDominoes.pushed = 0;
        }
    }
    not_moving();

    switch (o->oAction) {
        case DOMINO_STANDS:
            o->collisionData = (Collision *) tbt_domino_a_collision;
            if (o->oTbtN > 0) {  // too heavy for him: it rocks
                o->oTbtN--;
                o->oFaceAngleRoll = DEG(1.6f) * sins(o->oTbtN * 0x1400) * o->oTbtN / 24.0f;
            } else if (!sDominoes.running && o->oDistanceToMario < 1500.0f && mario_hits_domino(i)) {
                sDominoes.pushed = 0;
                if (i == 0 && !mario_before_domino()) {
                    sDominoes.running = TRUE;
                    domino_hit(0);
                    domino_camera(TRUE);
                    cur_obj_play_sound_2(SOUND_GENERAL_POUND_WOOD_POST);
                } else {
                    o->oTbtN = 24;
                    cur_obj_play_sound_2(SOUND_GENERAL_POUND_WOOD_POST);
                }
            }
            break;

        case DOMINO_FALLS:
            o->collisionData = (Collision *) (i == 0 ? tbt_domino_c_collision : tbt_domino_b_collision); // see machines.py
            {
                f32 h = tbt_domino_chain[i][3];
                s16 limit = domino_limit(i);
                f32 angle = o->oTbtA + o->oTbtB, most = limit * (360.0f / 65536.0f);

                o->oTbtB += (0.12f + 60.0f / h) * (0.3f + sins(o->oFaceAnglePitch));
                if (angle >= most) {
                    if (!last && sDominoes.tile[i + 1]->oAction == DOMINO_STANDS) {
                        // clack: one note higher every time
                        static const u8 sScale[] = { 0, 2, 4, 5, 7, 9, 11, 12, 14, 16, 17, 19, 21, 23 };

                        domino_hit(i + 1);
                        cc_play_note(SEQ_TBT_NOTE, sScale[i] - 5);
                        cur_obj_play_sound_2(i < 9 ? SOUND_GENERAL_POUND_WOOD_POST : SOUND_GENERAL_BOX_LANDING);
                    } else if (last && o->oTbtN == 0) {
                        o->oTbtN = 1;
                        cur_obj_play_sound_2(SOUND_GENERAL_LOUD_POUND);
                        cur_obj_shake_screen(SHAKE_POS_MEDIUM);
                        dust_ring(CHEST_X, CHEST_Y + 40.0f, o->oPosZ, 4.0f, 10, 16.0f);
                        sDominoes.chest = 1;
                    } else if (!last && o->oTbtN == 0 && o->oTbtB > 1.0f) {
                        o->oTbtN = 1;
                        dust_ring(o->oPosX + 0.8f * h * sins(o->oFaceAngleYaw), 30.0f, o->oPosZ + 0.8f * h * coss(o->oFaceAngleYaw), 0.6f + h / 500.0f, 5, 4.0f + h / 140.0f);
                    }
                    angle = most;
                    o->oTbtB = last ? -0.3f * o->oTbtB : 0.4f * o->oTbtB;
                    if (last && o->oTbtB > -0.5f) {
                        o->oAction = DOMINO_LIES;
                    }
                }
                if (!last && sDominoes.tile[TBT_DOMINO_COUNT - 1]->oAction == DOMINO_LIES && angle > most - 0.05f) {
                    o->oAction = DOMINO_LIES;
                }
                o->oTbtA = angle;
                o->oFaceAnglePitch = DEG(angle);
            }
            break;

        case DOMINO_LIES:
            break;
    }
    {   // when it stands before the camera one can look through it
        static const u8 sSolid[] = { MODEL_TBT_DOMINO_A, MODEL_TBT_DOMINO_B, MODEL_TBT_DOMINO_C, MODEL_TBT_DOMINO_D };
        static const u8 sClear[] = { MODEL_TBT_DOMINO_A_CLEAR, MODEL_TBT_DOMINO_B_CLEAR, MODEL_TBT_DOMINO_C_CLEAR, MODEL_TBT_DOMINO_D_CLEAR };
        f32 h = tbt_domino_chain[i][3];

        cur_obj_set_model(o->oAction == DOMINO_STANDS && hides_mario(-0.25f * h, 0.25f * h, 0.0f, h, -0.15f * h, 0.0f) ? sClear[i % 4] : sSolid[i % 4]);
    }
    if (last && sDominoes.running && sDominoes.chest < 2) {
        hold_mario();
        if (sDominoes.chest == 0) {
            domino_camera(FALSE);
        }
    }
    load_object_collision_model();
}

/** Lid of the toy chest: the last domino bangs on the rim, it flies open, and there is the star. Byte 1: star. */
void bhv_tbt_chest_lid_loop(void) {
    f32 t;

    o->collisionData = (Collision *) tbt_chest_lid_collision;
    not_moving();
    if (!o->oTbtReady) {
        o->oTbtReady = TRUE;
        o->oTbtA = o->oTbtB = 0.0f;
    }
    if (sDominoes.chest == 1) {
        if (o->oTbtN++ == 8) {
            cur_obj_play_sound_2(SOUND_GENERAL_OPEN_CHEST);
        }
        if (o->oTbtN > 8 && o->oTbtN < 75) {
            o->oTbtB += o->oTbtN < 30 ? 0.22f : 0.08f;
            o->oTbtA += o->oTbtB;
            if (o->oTbtA > 98.0f) {
                if (o->oTbtB > 2.0f) {
                    cur_obj_play_sound_2(SOUND_GENERAL_CLOSE_WOOD_DOOR);
                }
                o->oTbtA = 98.0f;
                o->oTbtB *= -0.35f;
            }
            if (o->oTbtN % 6 == 0) {
                puff(FALSE, o->oPosX + (random_float() - 0.5f) * 2400.0f, 820.0f, o->oPosZ - 900.0f - random_float() * 600.0f, 3.0f, 6.0f, 10.0f);
            }
        }
        o->oFaceAnglePitch = DEG(o->oTbtA);
        t = min(1.0f, o->oTbtN / 90.0f);
        cc_watch(3250.0f + 850.0f * t, 1500.0f - 220.0f * t, 3790.0f + 760.0f * t, 4700.0f + 80.0f * t, 620.0f - 240.0f * t, 5700.0f, TRUE);
        if (o->oTbtN == 78) {  // the star rises from among the toys while the camera is still there
            f32 y = o->oPosY, z = o->oPosZ;

            o->oPosY = 100.0f;
            o->oPosZ = 5900.0f;
            spawn_default_star(4800.0f, 350.0f, 5650.0f);
            o->oPosY = y;
            o->oPosZ = z;
            o->activeFlags |= ACTIVE_FLAG_INITIATED_TIME_STOP;
        } else if (o->oTbtN > 82 && !(gTimeStopState & TIME_STOP_ENABLED)) {
            o->activeFlags &= ~ACTIVE_FLAG_INITIATED_TIME_STOP;
            sDominoes.chest = 2;
            let_mario_go();
        }
    }
    load_object_collision_model();
}

// -- jack-in-the-box ---------------------------------------------------------------------------------------------
#define JACK_UNIT 4                 // frames per eighth
#define JACK_POP (12 * JACK_UNIT)   // when he comes
#define JACK_LAUNCH 155.0f

enum { JACK_SLEEPS, JACK_PLAYS, JACK_OUT, JACK_CLOSES };

static struct {
    s32 state, timer;
    f32 lid, lidSpeed;  // degrees
    s32 flies;          // Mario is on his way up
} sJack;

/** "That's the way the money goes, pop! goes the weasel": beat and note. */
static const s8 sWeasel[][2] = { { 0, 0 }, { 2, 0 }, { 3, 2 }, { 5, 2 }, { 6, 4 }, { 7, 7 }, { 8, 4 }, { 9, 0 }, { 12, 9 }, { 15, 2 }, { 17, 5 }, { 18, 4 }, { 21, 0 } };

static void jack_music(s32 frame) {
    u32 i;

    for (i = 0; i < ARRAY_COUNT(sWeasel); i++) {
        if (frame == sWeasel[i][0] * JACK_UNIT) {
            cc_play_note(SEQ_TBT_NOTE | SEQ_VARIATION, sWeasel[i][1]);
        }
    }
}

void bhv_tbt_jack_box_loop(void) {
    o->collisionData = (Collision *) tbt_jack_box_collision;
    // it swells and shrinks with the music
    if (sJack.state == JACK_PLAYS) {
        f32 k = 0.02f * sins(sJack.timer * 0x10000 / (3 * JACK_UNIT));

        obj_scale_xyz(o, 1.0f + k, 1.0f - k, 1.0f + k);
    } else {
        cur_obj_scale(1.0f);
    }
    load_object_collision_model();
}

/** The lid leads: it feels Mario, plays, throws him up to the mobile. Hinge at the back; oFaceAnglePitch opens it. */
void bhv_tbt_jack_lid_loop(void) {
    struct MarioState *m = gMarioState;

    o->collisionData = (Collision *) tbt_jack_lid_collision;
    if (!o->oTbtReady) {
        o->oTbtReady = TRUE;
        bzero(&sJack, sizeof(sJack));
    }
    not_moving();
    sJack.timer++;
    switch (sJack.state) {
        case JACK_SLEEPS:
            sJack.lid = 0.0f;
            if (o->oDistanceToMario < 2200.0f && sJack.timer % 130 < 24) {  // something in there turns over
                sJack.lid = 1.6f * absf(sins(sJack.timer % 130 * 0x1555));
                if (sJack.timer % 130 == 1) {
                    cur_obj_play_sound_2(SOUND_GENERAL_HAUNTED_CHAIR);
                }
            }
            if (mario_rides()) {
                if (++o->oTbtN > 12) {
                    sJack.state = JACK_PLAYS;
                    sJack.timer = -1;
                }
            } else {
                o->oTbtN = 0;
            }
            break;

        case JACK_PLAYS:
            sJack.lid = (0.4f + 1.8f * sJack.timer / JACK_POP) * absf(sins(sJack.timer * 0x2AAA));
            jack_music(sJack.timer);
            sJack.flies = FALSE;
            if (sJack.timer < JACK_POP && mario_distance(o->oPosX, o->oPosZ) < 700.0f) {  // the crank, the lid, the moon above
                cc_watch(-2900.0f, 700.0f, 5400.0f, -3880.0f, 700.0f, 4250.0f, TRUE);
            }
            if (sJack.timer == JACK_POP) {
                if (mario_rides() || (mario_distance(o->oPosX + 300.0f * sins(o->oFaceAngleYaw), o->oPosZ + 300.0f * coss(o->oFaceAngleYaw)) < 360.0f && m->pos[1] > 500.0f && m->pos[1] < 700.0f)) {
                    m->pos[1] += 30.0f;
                    drop_and_set_mario_action(m, ACT_TWIRLING, 0);
                    mario_set_forward_vel(m, 0.0f);
                    m->vel[1] = JACK_LAUNCH;
                    sJack.flies = TRUE;
                    play_sound(SOUND_MARIO_YAHOO, m->marioObj->header.gfx.cameraToObject);
                }
                cur_obj_play_sound_2(SOUND_GENERAL_BOING1);
                cur_obj_shake_screen(SHAKE_POS_SMALL);
                sJack.state = JACK_OUT;
                sJack.timer = 0;
                sJack.lidSpeed = 21.0f;
                dust_ring(o->oPosX + 300.0f * sins(o->oFaceAngleYaw), 600.0f, o->oPosZ + 300.0f * coss(o->oFaceAngleYaw), 3.0f, 9, 18.0f);
            }
            break;

        case JACK_OUT:
            jack_music(sJack.timer + JACK_POP);
            if (sJack.flies && sJack.timer < 22) {  // up he goes; the stick is his again before he gets to the moon
                cc_watch(-3300.0f, 2200.0f, 5700.0f, -4500.0f, 3200.0f, 3600.0f, TRUE);
            }
            sJack.lid += sJack.lidSpeed;
            sJack.lidSpeed = 0.88f * sJack.lidSpeed + 0.1f * (114.0f - sJack.lid);  // swings out and stays open
            if (sJack.timer == 12) {
                cur_obj_play_sound_2(SOUND_OBJ_BOO_LAUGH_SHORT);
            }
            if (sJack.timer > 105) {
                sJack.state = JACK_CLOSES;
                sJack.timer = 0;
            }
            break;

        case JACK_CLOSES:
            sJack.lid = 114.0f * (1.0f - sqr(sJack.timer / 14.0f));
            if (sJack.timer >= 14) {
                sJack.lid = 0.0f;
                sJack.state = JACK_SLEEPS;
                sJack.timer = 24;
                o->oTbtN = 0;
                cur_obj_play_sound_2(SOUND_GENERAL_CLOSE_WOOD_DOOR);
            }
            break;
    }
    o->oFaceAnglePitch = -DEG(sJack.lid);
    if (sJack.state <= JACK_PLAYS) {
        load_object_collision_model();
    }
}

void bhv_tbt_jack_crank_loop(void) {
    if (sJack.state == JACK_PLAYS) {
        o->oFaceAnglePitch += 0x10000 / (6 * JACK_UNIT);
    }
}

/** Stays in the box; springs up, sways and sinks back. */
void bhv_tbt_jack_clown_loop(void) {
    f32 t = sJack.timer, h;

    if (sJack.state != JACK_OUT && sJack.state != JACK_CLOSES) {
        cur_obj_hide();
        return;
    }
    cur_obj_unhide();
    if (sJack.state == JACK_OUT) {
        f32 fade = 1.0f / (1.0f + t * 0.09f);

        h = 1.0f - fade * coss(t * 0x1300);
        h = t < 4.0f ? 0.3f + 0.33f * t : h;
        o->oFaceAngleRoll = DEG(16.0f) * fade * sins(t * 0xE00);
        o->oFaceAnglePitch = DEG(10.0f) * fade * sins(t * 0xB00);
        if (t > 90.0f) {
            h *= (106.0f - t) / 16.0f;
        }
        h = max(h, 0.15f);
        o->oPosY = o->oHomeY + 200.0f * min(1.0f, h);
    } else {
        h = 0.1f;
        o->oPosY = o->oHomeY;
    }
    obj_scale_xyz(o, 1.0f + 0.12f * (1.0f - h), h, 1.0f + 0.12f * (1.0f - h));
}

// -- the mobile --------------------------------------------------------------------------------------------------
// Turns slowly and carries what lies on it: the star on the moon (index 5), a 1-up on the cloud.
#define MOBILE_SPEED 0x55

static void mobile_carry(struct Object *thing, const BehaviorScript *behavior, f32 x, f32 y, f32 z) {
    if (thing != NULL && (thing->activeFlags & ACTIVE_FLAG_ACTIVE) && thing->behavior == segmented_to_virtual(behavior)) {
        thing->oPosX = o->oPosX + x * coss(o->oFaceAngleYaw) + z * sins(o->oFaceAngleYaw);
        thing->oPosY = o->oPosY + y;
        thing->oPosZ = o->oPosZ - x * sins(o->oFaceAngleYaw) + z * coss(o->oFaceAngleYaw);
    }
}

void bhv_tbt_mobile_loop(void) {
    static struct Object *sStar, *sLife;

    o->collisionData = (Collision *) tbt_mobile_collision;
    if (!o->oTbtReady) {
        o->oTbtReady = TRUE;
        sStar = cur_obj_nearest_object_with_behavior(bhvStar);
        sLife = cur_obj_nearest_object_with_behavior(bhv1Up);
        if (sStar != NULL && (sStar->oBehParams >> 24) != 5) sStar = NULL;
        if (sLife != NULL && sLife->oPosY < 2500.0f) sLife = NULL;
    }
    o->oFaceAngleYaw += MOBILE_SPEED;
    o->oAngleVelYaw = MOBILE_SPEED;
    mobile_carry(sStar, bhvStar, 0.0f, -545.0f, 800.0f);
    mobile_carry(sLife, bhv1Up, 0.0f, -470.0f, -800.0f);
    if (o->oDistanceToMario < 1600.0f && o->oTimer % 90 == 0) {
        cur_obj_play_sound_2(SOUND_GENERAL_BOAT_TILT2);
    }
    load_object_collision_model();
}

// -- the spinning top --------------------------------------------------------------------------------------------
// Wanders in a circle, leaning. When Mario climbs on, it spins up and throws him off, high enough for the balloon's basket.
enum { TOP_DANCES, TOP_WINDS, TOP_TUMBLES };

void bhv_tbt_top_loop(void) {
    struct MarioState *m = gMarioState;
    s16 pitch, roll, lean, spin = 0x3C0;
    f32 r = 220.0f;

    o->collisionData = (Collision *) tbt_top_collision;
    if (!o->oTbtReady) {
        o->oTbtReady = TRUE;
        o->oTbtA = 6.0f;
    }
    switch (o->oAction) {
        case TOP_DANCES:
            o->oTbtA = approach_f32_symmetric(o->oTbtA, 6.0f, 0.3f);
            if (mario_rides()) {
                if (++o->oTbtN > 8) {
                    o->oAction = TOP_WINDS;
                }
            } else {
                o->oTbtN = 0;
            }
            break;

        case TOP_WINDS:  // straightens up and hums
            o->oTbtA = approach_f32_symmetric(o->oTbtA, 0.0f, 0.2f);
            spin += o->oTimer * 0x18;
            if (o->oTimer % 10 == 0) {
                cur_obj_play_sound_2(o->oTimer < 30 ? SOUND_GENERAL_SWISH_AIR : SOUND_GENERAL_SWISH_AIR_2);
                dust_ring(o->oPosX, 20.0f, o->oPosZ, 1.4f, 4, 14.0f);
            }
            if (o->oTimer >= 50) {
                if (mario_rides()) {
                    // away from the middle, or where the player wants to go
                    m->faceAngle[1] = m->intendedMag > 8.0f ? m->intendedYaw : atan2s(m->pos[2] - o->oPosZ, m->pos[0] - o->oPosX);
                    m->pos[1] += 20.0f;
                    drop_and_set_mario_action(m, ACT_TWIRLING, 0);
                    mario_set_forward_vel(m, 16.0f);
                    m->vel[1] = 94.0f;
                    play_sound(SOUND_MARIO_WAAAOOOW, m->marioObj->header.gfx.cameraToObject);
                }
                cur_obj_play_sound_2(SOUND_GENERAL_BOING2);
                o->oAction = TOP_TUMBLES;
            }
            break;

        case TOP_TUMBLES:  // out of breath
            spin = 0x3C0 + max(0, 90 - o->oTimer) * 0xC;
            o->oTbtA = o->oTimer < 60 ? min(16.0f, o->oTbtA + 0.8f) : approach_f32_symmetric(o->oTbtA, 6.0f, 0.3f);
            if (o->oTimer > 100) {
                o->oAction = TOP_DANCES;
                o->oTbtN = 0;
            }
            break;
    }
    o->oTbtB += 0x100;
    if (o->oTbtB >= 65536.0f) o->oTbtB -= 65536.0f;
    o->oTbtC += 0x300;
    if (o->oTbtC >= 65536.0f) o->oTbtC -= 65536.0f;
    // leaning goes round: pitch and roll are those of the leaning axis seen in the turning model
    lean = (s16) (s32) o->oTbtC - o->oFaceAngleYaw - spin;
    pitch = DEG(o->oTbtA) * coss(lean);
    roll = -DEG(o->oTbtA) * sins(lean);
    move_to(o->oHomeX + r * sins((s16) (s32) o->oTbtB), o->oHomeY, o->oHomeZ + r * coss((s16) (s32) o->oTbtB), pitch, o->oFaceAngleYaw + spin, roll);
    if (o->oDistanceToMario < 1800.0f) {
        cur_obj_play_sound_1(SOUND_ENV_ELEVATOR2);
    }
    // an upright wall under the rim, so that he bumps into the top (and can pull himself up) and never gets below it
    lean = o->oFaceAnglePitch;
    roll = o->oFaceAngleRoll;
    o->oFaceAnglePitch = o->oFaceAngleRoll = 0;
    o->collisionData = (Collision *) tbt_top_wall_collision;
    load_object_collision_model();
    o->header.gfx.throwMatrix = NULL;
    o->oFaceAnglePitch = lean;
    o->oFaceAngleRoll = roll;
    o->collisionData = (Collision *) tbt_top_collision;
    load_object_collision_model();
}

// -- the cannon ---------------------------------------------------------------------------------------------------
// The game lets Mario aim 90 degrees to either side. From the middle of the castle that would reach the stars of the
// tower, the bookcase and the mobile. This one, an object of its own beside the cannon, keeps him to byte 2 in degrees.
void bhv_tbt_cannon_rest_loop(void) {
    s32 limit = DEG(o->oBehParams2ndByte) - 640;  // the stick adds up to 640 before anybody sees it

    if (gMarioState->action == ACT_IN_CANNON && gMarioState->actionState == 2) {
        gMarioObject->oMarioCannonInputYaw = max(-limit, min(limit, gMarioObject->oMarioCannonInputYaw));
    }
}

// -- the piano ---------------------------------------------------------------------------------------------------
// byte 2: note, 0 is the low C; byte 4: 1 for black keys
static struct {
    u8 walked[8], hopped[7]; // the last notes, and the last ones he landed on
    s32 reward, rewarded; // bit 0 scale, bit 1 the star song
    s32 landing;          // Mario was in the air a moment ago
    s32 timer;
} sPiano;

static const u8 sScaleSong[] = { 0, 2, 4, 5, 7, 9, 11, 12 };
static const u8 sTwinkleSong[] = { 0, 0, 7, 7, 9, 9, 7 };

/** Adds a note to the last ones; TRUE when they are the song. */
static s32 song_played(u8 *last, const u8 *song, s32 length, s32 note) {
    s32 i, same = TRUE;

    for (i = 0; i < length; i++) {
        last[i] = i + 1 < length ? last[i + 1] : note;
        same &= last[i] == song[i];
    }
    return same;
}

static void piano_reward(void) {
    if (sPiano.reward != 0 && ++sPiano.timer > 20) {
        s32 k;

        play_puzzle_jingle();
        if (sPiano.reward & 1) {
            obj_spawn_yellow_coins(o, 5);
        }
        if (sPiano.reward & 2) {
            struct Object *life = spawn_object(o, MODEL_1UP, bhv1Up);

            life->oPosX = 3950.0f;
            life->oPosY = 560.0f;
            life->oPosZ = 1370.0f;
            for (k = 0; k < 8; k++) {
                puff(FALSE, 3950.0f, 560.0f, 1370.0f, 2.0f, 4.0f, 24.0f);
            }
        }
        sPiano.rewarded |= sPiano.reward;
        sPiano.reward = sPiano.timer = 0;
    }
}

void bhv_tbt_piano_key_loop(void) {
    s32 note = o->oBehParams2ndByte, black = o->oBehParams & 0xFF;
    s32 down = mario_rides();

    if (!o->oTbtReady) {
        o->oTbtReady = TRUE;
        o->collisionData = (Collision *) (black ? tbt_key_black_collision : tbt_key_white_collision);
        if (note == 0) {
            bzero(&sPiano, sizeof(sPiano));
        }
    }
    if (down && !o->oTbtN) {
        cc_play_note(SEQ_TBT_NOTE, note);
        puff(FALSE, o->oPosX + 200.0f, o->oPosY + 150.0f, o->oPosZ, 0.9f, 7.0f, 4.0f);
        if (song_played(sPiano.walked, sScaleSong, ARRAY_COUNT(sScaleSong), note)) {
            sPiano.reward |= 1 & ~sPiano.rewarded;
        }
        // the star song is hopped, or nobody could get from 1 to 5
        if (sPiano.landing != 0 && song_played(sPiano.hopped, sTwinkleSong, ARRAY_COUNT(sTwinkleSong), note)) {
            sPiano.reward |= 2 & ~sPiano.rewarded;
        }
    }
    if (down || !mario_rides()) {
        o->oTbtN = down;
    }
    o->oPosY = approach_f32_symmetric(o->oPosY, o->oHomeY - (down ? 42.0f : 0.0f), down ? 14.0f : 7.0f);
    if (note == 12) {
        sPiano.landing = (gMarioState->action & ACT_FLAG_AIR) ? 4 : max(0, sPiano.landing - 1);
        piano_reward();
    }
    load_object_collision_model();
}

// -- marbles -----------------------------------------------------------------------------------------------------
// Roll down the chute from wall to wall; at the bottom they start again at the top. Byte 2: place in the queue, 0-4.
#define MARBLE_R 125.0f
#define MARBLE_SPEED 17.0f

static f32 sMarbleAt[80];  // distance of every point of the path

static void marble_path_length(void) {
    s32 i, k;

    sMarbleAt[0] = 0.0f;
    for (i = 1; i < tbt_marble_path_count; i++) {
        f32 sum = 0.0f;

        for (k = 0; k < 3; k++) {
            sum += sqr(tbt_marble_path[i][k] - tbt_marble_path[i - 1][k]);
        }
        sMarbleAt[i] = sMarbleAt[i - 1] + sqrtf(sum);
    }
}

void bhv_tbt_marble_loop(void) {
    f32 length, t, dx, dz, d, side;
    s32 i;
    const f32 *a, *b;

    if (!o->oTbtReady) {
        o->oTbtReady = TRUE;
        marble_path_length();
        o->oTbtA = sMarbleAt[tbt_marble_path_count - 1] * o->oBehParams2ndByte / 5.0f;
        o->oTbtC = 1.0f;
    }
    length = sMarbleAt[tbt_marble_path_count - 1];
    o->oTbtA += MARBLE_SPEED;
    if (o->oTbtA >= length) {
        o->oTbtA = 0.0f;
        o->oTbtC = 0.0f;
        o->oTbtB = 260.0f;  // height it falls from
        o->oVelY = 0.0f;
        spawn_mist_particles();
        cur_obj_play_sound_2(SOUND_GENERAL_POUND_WOOD_POST);
    }
    if (o->oTbtB > 0.0f) {
        o->oTbtA = 0.0f;
        o->oTbtC = min(1.0f, o->oTbtC + 0.1f);
        o->oVelY -= 3.0f;
        o->oTbtB += o->oVelY;
        if (o->oTbtB <= 0.0f) {
            o->oTbtB = 0.0f;
            cur_obj_play_sound_2(SOUND_GENERAL_BOX_LANDING);
        }
    }
    for (i = 0; i < tbt_marble_path_count - 2 && sMarbleAt[i + 1] <= o->oTbtA; i++) {
    }
    a = tbt_marble_path[i];
    b = tbt_marble_path[i + 1];
    t = (o->oTbtA - sMarbleAt[i]) / (sMarbleAt[i + 1] - sMarbleAt[i]);
    dx = b[0] - a[0];
    dz = b[2] - a[2];
    d = sqrtf(dx * dx + dz * dz);
    side = 82.0f * sins((s16) (s32) (o->oTbtA * 38.0f));
    o->oPosX = a[0] + dx * t - dz / d * side;
    o->oPosY = a[1] + (b[1] - a[1]) * t + MARBLE_R + 2.0f + o->oTbtB;
    o->oPosZ = a[2] + dz * t + dx / d * side;
    o->oFaceAngleYaw = atan2s(dz, dx);
    o->oFaceAnglePitch += (s16) (MARBLE_SPEED / MARBLE_R * 10430.0f);
    cur_obj_scale(max(0.05f, o->oTbtC));
    if (o->oDistanceToMario < 2000.0f) {
        cur_obj_play_sound_1(SOUND_ENV_UNKNOWN2);
    }
    if (o->oDistanceToMario < 2000.0f && (s32) (o->oTbtA / 210.0f) != o->oTbtN) {  // over the joints of the chute
        o->oTbtN = (s32) (o->oTbtA / 210.0f);
        cur_obj_play_sound_2(SOUND_GENERAL_QUIET_POUND1_LOWPRIO);
    }
    hits_mario(92, 200, 110);
    if (o->oTbtB > 0.0f) {
        cur_obj_become_intangible();
    } else {
        cur_obj_become_tangible();
    }
}

// -- the doll's house --------------------------------------------------------------------------------------------
#define SEAT_X 882.0f  // the empty chair: middle of the seat and how far one can stand from it
#define SEAT_Z 420.0f
#define SEAT_HALF_X 105.0f
#define SEAT_HALF_Z 120.0f

static s32 sFireMoves;
#define PANEL_SINKS 62     // frames after the scene begins: first the fire steps aside
static s32 sFireOpen;   // until Mario leaves the course

void bhv_tbt_doll_loop(void) {
    o->collisionData = (Collision *) tbt_doll_a_collision;
    load_object_collision_model();
}

/** The heads follow Mario, but only while he looks away. When the fire moves they all look there. */
void bhv_tbt_doll_head_loop(void) {
    s16 target = o->oAngleToMario;
    s32 seen = abs_angle_diff(o->oAngleToMario + 0x8000, gMarioState->faceAngle[1]) < 0x3000;

    if (sFireMoves) {
        target = atan2s(-1460.0f - o->oPosZ, 1500.0f - o->oPosX);
        seen = FALSE;
    }
    if (o->oDistanceToMario > 3000.0f) {
        return;
    }
    if (!seen && abs_angle_diff(target, o->oFaceAngleYaw) > 0x600) {
        o->oFaceAngleYaw = approach_s16_symmetric(o->oFaceAngleYaw, target, 0x500);
        o->oFaceAngleRoll = approach_s16_symmetric(o->oFaceAngleRoll, 0x700, 0x60);
        if (o->oTimer % 14 == 0) {
            cur_obj_play_sound_2(SOUND_GENERAL_BOAT_TILT1);
        }
    }
}

#define FIRE_HOPS 3
#define FIRE_HOP 15         // frames
#define FIRE_ASIDE (6 + FIRE_HOPS * FIRE_HOP)

/** The fire on its log. When Mario has sat down it hops out of the fireplace and stands beside it. Who touches it burns, as everywhere. */
void bhv_tbt_fire_loop(void) {
    static const Vec3f sSteps[FIRE_HOPS + 1] = { { 1500.0f, 0.0f, -1405.0f }, { 1530.0f, 0.0f, -1190.0f }, { 1710.0f, 0.0f, -1150.0f }, { 1880.0f, 0.0f, -1190.0f } };
    static struct ObjectHitbox sHitbox = { INTERACT_FLAME, 0, 0, 0, 0, 75, 130, 0, 0 };
    f32 flicker = 1.0f + 0.10f * sins(o->oTimer * 0x1300) + 0.07f * sins(o->oTimer * 0x2B00), squash = 1.0f, t;
    s32 hop;

    if (sFireOpen) {
        o->oTbtN = FIRE_ASIDE;
    } else if (!sFireMoves) {
        o->oTbtN = 0;
    } else if (++o->oTbtN > FIRE_ASIDE) {
        o->oTbtN = FIRE_ASIDE;
    }
    hop = max(0, o->oTbtN - 6) / FIRE_HOP;
    if (hop >= FIRE_HOPS) {
        vec3f_copy(&o->oPosX, sSteps[FIRE_HOPS]);
        if (o->oTbtN == FIRE_ASIDE && !sFireOpen) {
            squash = 1.0f - 0.25f * max(0, 8 - o->oTbtC) / 8.0f;
            o->oTbtC += 1.0f;
        }
    } else {
        s32 k = max(0, o->oTbtN - 6) % FIRE_HOP;

        t = k / (f32) FIRE_HOP;
        o->oPosX = sSteps[hop][0] + (sSteps[hop + 1][0] - sSteps[hop][0]) * t;
        o->oPosZ = sSteps[hop][2] + (sSteps[hop + 1][2] - sSteps[hop][2]) * t;
        o->oPosY = o->oTbtN > 6 ? 75.0f * sins(t * 0x8000) : 0.0f;
        squash = o->oTbtN > 6 ? 0.8f + 0.35f * sins(t * 0x8000) : 1.0f - 0.03f * o->oTbtN;
        o->oFaceAngleRoll = o->oTbtN > 6 ? DEG(9.0f) * sins(t * 0x10000) : 0;
        if (o->oTbtN > 6 && k == 0) {
            cur_obj_play_sound_2(SOUND_GENERAL_POUND_WOOD_POST);
        }
    }
    obj_scale_xyz(o, 1.0f + 0.4f * (1.0f - squash), squash * flicker, 1.0f + 0.4f * (1.0f - squash));
    if (o->oDistanceToMario < 1500.0f && o->oTimer % 13 == 0) {
        puff(FALSE, o->oPosX + (random_float() - 0.5f) * 90.0f, o->oPosY + 190.0f, o->oPosZ, 0.7f, 5.0f, 3.0f);
    }
    obj_set_hitbox(o, &sHitbox);
    o->oInteractStatus = 0;
}

/** Back of the fireplace: sinks into the floor when Mario sits down with the dolls. */
void bhv_tbt_fire_panel_loop(void) {
    struct MarioState *m = gMarioState;

    o->collisionData = (Collision *) tbt_fire_panel_collision;
    switch (o->oAction) {
        case 0:
            sFireMoves = FALSE;
            if (sFireOpen) {
                o->oAction = 2;
                return;
            }
            if (absf(m->pos[0] - SEAT_X) < SEAT_HALF_X && absf(m->pos[2] - SEAT_Z) < SEAT_HALF_Z && m->pos[1] == m->floorHeight && m->pos[1] > 100.0f && m->pos[1] < 200.0f) {
                if (++o->oTbtN > 15) {
                    o->oAction = 1;
                    play_puzzle_jingle();
                }
            } else {
                o->oTbtN = 0;
            }
            break;

        case 1:
            sFireMoves = TRUE;
            hold_mario();
            cc_watch(o->oHomeX - 420.0f, 330.0f, o->oHomeZ + 1000.0f, o->oHomeX + 90.0f, 190.0f, o->oHomeZ, FALSE);
            if (o->oTimer > PANEL_SINKS) {
                o->oPosY = o->oHomeY - (o->oTimer - PANEL_SINKS) * 6.2f;
                o->oPosX = o->oHomeX + ((o->oTimer & 1) ? 2.0f : -2.0f);
                cur_obj_play_sound_1(SOUND_ENV_METAL_BOX_PUSH);
                if (o->oTimer % 8 == 0) {
                    puff(FALSE, o->oHomeX + (random_float() - 0.5f) * 300.0f, 30.0f, o->oHomeZ + 90.0f, 1.6f, 3.0f, 8.0f);
                }
            }
            if (o->oTimer >= PANEL_SINKS + 59) {
                cur_obj_play_sound_2(SOUND_GENERAL_BOX_LANDING);
                let_mario_go();
                sFireOpen = TRUE;
                o->oAction = 2;
            }
            break;

        case 2:
            o->oPosY = o->oHomeY - 366.0f;
            if (o->oTimer == 30) {
                sFireMoves = FALSE;
            }
            return;
    }
    load_object_collision_model();
}

/** The chimney of the doll's house, seen from the room: it smokes when the way behind the fire is open. */
void bhv_tbt_chimney_loop(void) {
    if (sFireOpen && o->oTimer % 11 == 0) {
        puff(FALSE, o->oPosX + 40.0f * (random_float() - 0.5f), o->oPosY, o->oPosZ, 5.0f, 13.0f, 5.0f);
    }
}

/** The rocking horse upstairs: rocks by itself, stops dead when Mario comes near or looks at it for long. */
void bhv_tbt_rocker_loop(void) {
    o->collisionData = (Collision *) tbt_rocking_horse_collision;
    if (o->oDistanceToMario < 420.0f || (o->oDistanceToMario < 900.0f && abs_angle_diff(o->oAngleToMario + 0x8000, gMarioState->faceAngle[1]) < 0x1400)) {
        o->oTbtA *= 0.8f;
    } else {
        o->oTbtA += (1.0f - o->oTbtA) * 0.03f;
    }
    o->oTbtN += 0x380;
    o->oFaceAnglePitch = DEG(11.0f) * o->oTbtA * sins(o->oTbtN);
    if (o->oTbtA > 0.4f && o->oDistanceToMario < 1600.0f && (o->oTbtN & 0x7FFF) < 0x380) {
        cur_obj_play_sound_2(SOUND_GENERAL_BOAT_TILT1);
    }
    load_object_collision_model();
}

/** Pupils of a portrait: they stay on Mario. */
void bhv_tbt_portrait_eyes_loop(void) {
    f32 dx = gMarioState->pos[0] - o->oHomeX, dz = gMarioState->pos[2] - o->oHomeZ, cs = coss(o->oFaceAngleYaw), sn = sins(o->oFaceAngleYaw);
    f32 side = dx * cs - dz * sn, front = dx * sn + dz * cs, dy = gMarioState->pos[1] + 100.0f - o->oHomeY, d = sqrtf(side * side + front * front + dy * dy) + 1.0f;

    side = 7.0f * side / d;
    o->oPosX = o->oHomeX + side * cs;
    o->oPosZ = o->oHomeZ - side * sn;
    o->oPosY = o->oHomeY + 5.0f * dy / d;
}

// -- the room itself ---------------------------------------------------------------------------------------------
/** First look at the room: the camera comes down with Mario while the block castle and the moon stand behind him. */
void bhv_tbt_arrival_loop(void) {
    struct MarioState *m = gMarioState;
    s32 lands = m->action == ACT_SPAWN_SPIN_AIRBORNE || m->action == ACT_SPAWN_SPIN_LANDING;
    f32 t = o->oTimer / 46.0f;

    if (o->oTimer == 0) {
        if (!lands) {   // came through a door or out of the dark: nothing to show
            obj_mark_for_deletion(o);
            return;
        }
        sFireOpen = FALSE;
    }
    t = t < 1.0f ? t * t * (3.0f - 2.0f * t) : 1.0f;
    if (!lands && (++o->oTbtN > 24 || m->controller->buttonPressed != 0 || m->controller->stickMag > 20.0f || mario_distance(o->oHomeX, o->oHomeZ) > 300.0f)) {
        obj_mark_for_deletion(o);
        return;
    }
    cc_watch(-2850.0f - 90.0f * t, 850.0f - 390.0f * t, 6300.0f + 60.0f * t, -2350.0f - 130.0f * t, 1030.0f - 730.0f * t, 4800.0f + 400.0f * t, !lands);
}

/** Drawn as glass as long as Mario is behind it: the castle's south front, ruin and rim of the tank, stacking rings. Byte 2: number in machines.py, GLASS. */
void bhv_tbt_glass_loop(void) {
    s32 part = o->oBehParams2ndByte, hides = FALSE;
    const f32(*b)[7];

    for (b = tbt_glass_boxes; (*b)[0] >= 0.0f && !hides; b++) {
        hides = (s32) (*b)[0] == part && hides_mario((*b)[1], (*b)[2], (*b)[3], (*b)[4], (*b)[5], (*b)[6]);
    }
    if (hides) {
        o->oTbtN = 8;
    } else if (o->oTbtN > 0) {
        o->oTbtN--;
    }
    cur_obj_set_model(tbt_glass_models[part][o->oTbtN > 0]);
}

/** Head of the teddy bear. Turns, very slowly, to whoever climbs about on the bed. */
void bhv_tbt_teddy_head_loop(void) {
    s16 body = DEG(28.0f), turn = o->oAngleToMario - body;

    if (o->oDistanceToMario > 3400.0f || gMarioState->pos[1] < 1300.0f || absf(turn) > DEG(120.0f)) {
        turn = 0;
    }
    turn = max(-DEG(62.0f), min(DEG(62.0f), turn));
    o->oFaceAngleYaw = approach_s16_symmetric(o->oFaceAngleYaw, body + turn, 0x70);
    o->oFaceAngleRoll = approach_s16_symmetric(o->oFaceAngleRoll, (s16) (body + turn - o->oFaceAngleYaw) / 6, 0x30);
}

// -- the paper plane ---------------------------------------------------------------------------------------------
// Lies on top of the bookshelf. With Mario on it, it slides over the edge and sails past the window to the bed.
#define PLANE_SPEED 42.0f
#define PLANE_STEP 60.0f     // between two points of tbt_plane_path

enum { PLANE_WAITS, PLANE_FLIES, PLANE_LIES };

static void plane_at(f32 s, Vec3f out) {
    s32 i = s / PLANE_STEP, k;
    f32 t;

    i = max(0, min(tbt_plane_path_count - 2, i));
    t = s / PLANE_STEP - i;
    for (k = 0; k < 3; k++) {
        out[k] = tbt_plane_path[i][k] + (tbt_plane_path[i + 1][k] - tbt_plane_path[i][k]) * t;
    }
}

/** From behind and above, a bit to the right, over the shoulder of the pilot. */
static void plane_camera(f32 *dir) {
    f32 *eye = &o->oHomeX;  // not needed for anything else
    f32 x = o->oPosX - dir[0] * 950.0f - dir[2] * 260.0f, y = o->oPosY + 470.0f, z = o->oPosZ - dir[2] * 950.0f + dir[0] * 260.0f;

    if (o->oTbtN == 0) {
        o->oTbtN = 1;
        eye[0] = x, eye[1] = y, eye[2] = z;
    }
    eye[0] += (x - eye[0]) * 0.12f;
    eye[1] += (y - eye[1]) * 0.12f;
    eye[2] += (z - eye[2]) * 0.12f;
    cc_watch(eye[0], eye[1], eye[2], o->oPosX + dir[0] * 700.0f, o->oPosY + 60.0f, o->oPosZ + dir[2] * 700.0f, TRUE);
}

/** The star for 100 coins, if the hundredth lay on the way of the plane: it flies along to the bed, or it would hang high in the air. */
static void plane_takes_star(f32 rise) {
    struct Object *star = cur_obj_nearest_object_with_behavior(bhvSpawnedStarNoLevelExit);
    f32 up;

    if (star == NULL || star->oAction != 3) {
        return;
    }
    up = star->oPosY - o->oPosY;
    if (up > 0.0f && up < 600.0f && lateral_dist_between_objects(o, star) < 700.0f) {
        star->oPosX += o->oVelX;
        star->oPosY += rise;
        star->oPosZ += o->oVelZ;
    }
}

void bhv_tbt_plane_loop(void) {
    struct MarioState *m = gMarioState;
    f32 length = (tbt_plane_path_count - 1) * PLANE_STEP, dx, dz, d, speed, bank;
    s32 rides = mario_rides();
    Vec3f p, q;
    s16 yaw, pitch, roll;

    o->collisionData = (Collision *) tbt_paper_plane_collision;
    switch (o->oAction) {
        case PLANE_WAITS:
            not_moving();
            plane_at(0.0f, p);
            plane_at(PLANE_STEP, q);
            o->oPosX = p[0], o->oPosY = p[1], o->oPosZ = p[2];
            o->oFaceAngleYaw = atan2s(q[2] - p[2], q[0] - p[0]);
            o->oFaceAnglePitch = 0;
            o->oFaceAngleRoll = rides ? 0 : DEG(1.2f) * sins(o->oTimer * 0x300);  // a draught
            o->oTbtA = o->oTbtB = 0.0f;
            o->oTbtN = 0;
            if (!rides) {
                o->oTimer = o->oTimer > 0x1000 ? 0 : o->oTimer;
                o->oTbtC = 0.0f;
            } else if (++o->oTbtC > 18.0f) {
                o->oAction = PLANE_FLIES;
                cur_obj_play_sound_2(SOUND_ACTION_SPIN);
            }
            break;

        case PLANE_FLIES:
            // a push, then down the wind, and at last it slides over the quilt
            speed = min(PLANE_SPEED, 6.0f + 0.9f * o->oTimer);
            d = length - o->oTbtA;
            speed = min(speed, 3.0f + d * 0.045f);
            o->oTbtA += speed;
            plane_at(o->oTbtA, p);
            plane_at(min(length, o->oTbtA + 240.0f), q);
            dx = q[0] - p[0], dz = q[2] - p[2];
            d = sqrtf(dx * dx + dz * dz);
            yaw = d > 20.0f ? (s16) atan2s(dz, dx) : (s16) o->oFaceAngleYaw;
            yaw = approach_s16_symmetric(o->oFaceAngleYaw, yaw, 0x200);
            pitch = d > 20.0f ? (s16) (-0.7f * (s16) atan2s(d, q[1] - p[1])) : 0;
            // it leans into the bend, and to the side where Mario stands
            bank = (s16) (yaw - o->oFaceAngleYaw) * -3.4f;
            if (rides) {
                f32 side = (m->pos[0] - o->oPosX) * coss(yaw) - (m->pos[2] - o->oPosZ) * sins(yaw);

                bank += -5.0f * side;
            }
            roll = max(-DEG(11.0f), min(DEG(11.0f), bank)) + DEG(1.5f) * sins(o->oTimer * 0x500);
            if (length - o->oTbtA < 500.0f) {
                roll = pitch = 0;
            }
            roll = approach_s16_symmetric(o->oFaceAngleRoll, roll, 0x50);
            pitch = approach_s16_symmetric(o->oFaceAnglePitch, pitch, 0x40);
            d = p[1] - o->oPosY;
            move_to(p[0], p[1], p[2], pitch, yaw, roll);
            plane_takes_star(d);
            if (o->oDistanceToMario < 2000.0f) {
                cur_obj_play_sound_1(SOUND_ENV_WIND2);
            }
            if (o->oTimer == 45 && rides) {
                play_sound(SOUND_MARIO_YAHOO, m->marioObj->header.gfx.cameraToObject);
            }
            if (rides && o->oTbtA > 1500.0f && length - o->oTbtA > 700.0f) {
                Vec3f dir;

                vec3f_set(dir, sins(yaw), 0.0f, coss(yaw));
                plane_camera(dir);
            }
            if (length - o->oTbtA < 8.0f) {
                o->oAction = PLANE_LIES;
                dust_ring(o->oPosX, o->oPosY, o->oPosZ, 1.6f, 6, 8.0f);
            }
            break;

        case PLANE_LIES:
            not_moving();
            o->oFaceAnglePitch = approach_s16_symmetric(o->oFaceAnglePitch, 0, 0x40);
            o->oFaceAngleRoll = approach_s16_symmetric(o->oFaceAngleRoll, 0, 0x40);
            if (o->oTimer > 60 && !rides && (o->oDistanceToMario > 900.0f || o->oTimer > 300)) {
                dust_ring(o->oPosX, o->oPosY + 40.0f, o->oPosZ, 3.0f, 8, 12.0f);
                o->oAction = PLANE_WAITS;
            }
            break;
    }
    load_object_collision_model();
}
