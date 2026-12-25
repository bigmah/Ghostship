// The Ghost Coaster: a cart on mnc_track, the way Mario leans in it, the spooks in the tunnel and the boom at the plunge.
// In act 4 it is a runaway: it never stops, whoever wants to ride has to jump in as it rolls through the station.
#include "levels/mnc/common.h"

#define TRACK_STEP 100.0f // units between two points of the track
// places on the track, as an index into mnc_track
#define AT_STATION 8.5f
#define AT_LIFT 27.0f     // the chain takes over
#define AT_TOP 72.0f
#define AT_LEAP 96.0f     // the rails end
#define AT_LANDING 124.0f // and go on
#define AT_BRAKE_END 142.0f // past the signal box
#define AT_PLUNGE 163.0f
#define AT_PLATFORM_END 16.0f
#define AT_TUNNEL 335.0f
#define AT_ARRIVING 367.0f
#define AT_LURKS 346.0f // in the dark of the tunnel

enum { CART_WAITS, CART_LEAVES, CART_RUNS, CART_STOPS, CART_LURKS };
#define RUNAWAY (gCurrActNum == 4)

#define oCartAt oMncF0      // index on the track, with fraction
#define oCartSpeed oMncF1   // units per frame
#define oCartRidden oMncF2  // how far Mario has come without getting off
#define oCartLost oMncS0    // frames without a rider
#define oCartBank oMncS1
#define oCartGreeted oMncS2 // 1 laughed at Mario, 2 the present for a whole round was given
#define oCartPitch oMncS3
#define oCartRaised oMncF3  // how high the solid cart is above the one that is drawn

static struct ObjectHitbox sCartHitbox = {
    /* interactType:      */ INTERACT_DAMAGE,
    /* downOffset:        */ 0,
    /* damageOrCoinValue: */ 2,
    /* health:            */ 0,
    /* numLootCoins:      */ 0,
    /* radius:            */ 200, // its nose reaches 155 in front of the middle
    /* height:            */ 140, // uphill, what stands in front of it stands higher
    /* hurtboxRadius:     */ 200,
    /* hurtboxHeight:     */ 140,
};

static void track_point(f32 at, Vec3f dest) {
    s32 i;
    f32 t;
    const s16 *a, *b;

    while (at < 0.0f) {
        at += MNC_TRACK_COUNT;
    }
    while (at >= MNC_TRACK_COUNT) {
        at -= MNC_TRACK_COUNT;
    }
    i = (s32) at;
    t = at - i;
    a = mnc_track[i];
    b = mnc_track[(i + 1) % MNC_TRACK_COUNT];
    dest[0] = a[0] + (b[0] - a[0]) * t;
    dest[1] = a[1] + (b[1] - a[1]) * t;
    dest[2] = a[2] + (b[2] - a[2]) * t;
}

/** Direction of travel; returns the slope, 1 = 45 degrees up. */
static f32 track_direction(f32 at, s16 *yaw, s16 *pitch) {
    Vec3f a, b;
    f32 flat;

    track_point(at - 1.4f, a);
    track_point(at + 1.4f, b);
    flat = sqrtf(sqr(b[0] - a[0]) + sqr(b[2] - a[2]));
    *yaw = atan2s(b[2] - a[2], b[0] - a[0]);
    *pitch = -atan2s(flat, b[1] - a[1]);
    return (b[1] - a[1]) / flat;
}

static void cart_sparks(s32 count) {
    struct Object *spark;
    s32 i, side;

    for (i = 0; i < count; i++) {
        side = (random_u16() & 1) ? 1 : -1;
        spark = spawn_object_relative(0, 100 * side, 14, -90 + (random_u16() % 180), o, MODEL_SPARKLES, bhvMncConfetti);
        spark->oMoveAngleYaw = o->oFaceAngleYaw + 0x8000 - side * 0x1800 + (s16) random_f32_around_zero(0x1000);
        spark->oForwardVel = 10.0f + 14.0f * random_float();
        spark->oVelY = 8.0f + 12.0f * random_float();
        spark->oTimer = 30;
        obj_set_billboard(spark);
        obj_scale(spark, 0.8f);
    }
}

/** 1 beside the platform, 0 anywhere else on the track, and a slope between. */
static f32 beside_platform(f32 at) {
    if (at > MNC_TRACK_COUNT / 2) {
        at -= MNC_TRACK_COUNT;
    }
    if (at < -14.0f || at > 30.0f) {
        return 0.0f;
    }
    return at < -6.0f ? (at + 14.0f) / 8.0f : at > 22.0f ? (30.0f - at) / 8.0f : 1.0f;
}

/** Behind the cart, always above the track, so that it never ends up in a wall. The leap is shown from over the lake. */
static void cart_camera(void) {
    Vec3f eye, focus;
    f32 at = o->oCartAt, out = beside_platform(at);

    if (at > AT_LEAP - 3.0f && at < AT_LANDING - 7.0f) {
        vec3f_set(eye, o->oPosX * 0.55f - 250.0f, 2330.0f, -7560.0f);
        vec3f_set(focus, o->oPosX, o->oPosY + 60.0f, o->oPosZ);
        mnc_ride_camera(eye, focus, 0.35f);
        return;
    }
    track_point(at - 6.6f, eye);
    track_point(at + 2.6f, focus);
    eye[1] += (at > AT_TUNNEL && at < AT_ARRIVING + 4.0f) ? 330.0f : 430.0f; // the tunnel is low
    eye[0] += 330.0f * out; // out of the way of the station's awning
    eye[1] -= 110.0f * out;
    focus[1] += 150.0f;
    mnc_ride_camera(eye, focus, o->oAction == CART_LEAVES ? 0.25f : 0.4f);
}

#define SEAT_BACK 36.0f // the seat is behind the middle of the cart

/**
 * On the plunge the track behind the middle of the cart is higher than the cart's floor, and it is waxed: Mario would sit down and slide
 * out through the back. There the solid cart is lifted out of the track; the rider's own drawing (bhv_mnc_rider_loop) takes it back.
 */
static f32 cart_lift(void) {
    f32 slope = sins(o->oCartPitch) / coss(o->oCartPitch); // nose down is positive

    return slope < 0.8f ? 0.0f : slope > 1.8f ? 80.0f : (slope - 0.8f) * 80.0f;
}

/** Standing still in the cart, Mario slides to the middle of the seat. */
static void cart_seat_mario(void) {
    f32 dx = o->oPosX - SEAT_BACK * sins(o->oFaceAngleYaw) - gMarioState->pos[0];
    f32 dz = o->oPosZ - SEAT_BACK * coss(o->oFaceAngleYaw) - gMarioState->pos[2];

    if (gMarioState->intendedMag < 4.0f && !(gMarioState->action & ACT_FLAG_AIR)) {
        gMarioState->pos[0] += dx * 0.12f;
        gMarioState->pos[2] += dz * 0.12f;
    }
}

static void cart_update_speed(f32 slope, s32 ridden) {
    f32 at = o->oCartAt, v = o->oCartSpeed;

    if (at >= AT_LIFT && at < AT_TOP) {
        v = approach_f32_symmetric(v, 17.0f, 0.4f);
        cur_obj_play_sound_1(SOUND_ENV_ELEVATOR2);
        if ((s32) at != (s32) (at + v / TRACK_STEP) && ((s32) at & 1)) {
            cur_obj_play_sound_2(SOUND_GENERAL2_ROTATING_BLOCK_CLICK);
        }
    } else if (at >= AT_LANDING + 2.0f && at < AT_BRAKE_END) { // the brakes screech past the signal box: time to hop off
        v = approach_f32_symmetric(v, 10.0f, 1.3f);
        cur_obj_play_sound_1(SOUND_AIR_ROUGH_SLIDE);
        cart_sparks(2);
    } else if (at >= AT_ARRIVING || at < (RUNAWAY ? AT_PLATFORM_END : AT_STATION)) {
        v = approach_f32_symmetric(v, RUNAWAY ? 13.0f : 15.0f, 0.5f);
    } else {
        v += -0.5f * slope + (26.0f - v) * 0.012f;
        if (v > 40.0f) {
            v = 40.0f;
        }
        if (v < 15.0f) {
            v = 15.0f;
        }
    }
    if (!ridden && o->oCartLost > 60 && v < 34.0f && at < AT_ARRIVING && at > AT_PLATFORM_END) {
        v += 0.8f; // empty it hurries home
    }
    o->oCartSpeed = v;
    // Two sounds of one bank from one object cut each other off, so on the chain he only hears the chain.
    if (v > 6.0f && !(at >= AT_LIFT && at < AT_TOP)) {
        cur_obj_play_sound_1(SOUND_ENV_UNKNOWN2); // rolling
    }
}

static void cart_events(f32 before, f32 after, s32 ridden) {
#define PASSES(place) (before < (place) && after >= (place))
    if (PASSES(AT_LIFT)) {
        cur_obj_play_sound_2(SOUND_GENERAL_ELEVATOR_MOVE_2);
        cur_obj_shake_screen(SHAKE_POS_SMALL);
    }
    if (PASSES(AT_TOP) && ridden) {
        cur_obj_play_sound_2(SOUND_OBJ_BOO_LAUGH_LONG);
    }
    if (PASSES(AT_LEAP)) {
        cur_obj_play_sound_2(SOUND_GENERAL_SWISH_AIR_2);
        if (ridden) {
            play_sound(SOUND_MARIO_YAHOO, gMarioState->marioObj->header.gfx.cameraToObject);
        }
    }
    if (PASSES(AT_LANDING)) {
        cur_obj_play_sound_2(SOUND_GENERAL_BIG_POUND);
        cart_sparks(12);
        if (ridden) {
            cur_obj_shake_screen(SHAKE_POS_MEDIUM);
        }
    }
    if (PASSES(AT_PLUNGE) && ridden) {
        play_sound(SOUND_MARIO_WAAAOOOW, gMarioState->marioObj->header.gfx.cameraToObject);
    }
#undef PASSES
}

/** An empty cart that nobody sees doesn't have to go all the way round. */
static void cart_hurry_home(void) {
    f32 dx = gMarioState->pos[0] - mnc_track[(s32) AT_STATION][0], dz = gMarioState->pos[2] - mnc_track[(s32) AT_STATION][2];

    if (RUNAWAY) {
        if (o->oDistanceToMario > 4200.0f || (o->oCartAt > 50.0f && o->oCartAt < AT_TUNNEL - 30.0f && o->oDistanceToMario > 2600.0f)) {
            o->oCartAt = AT_LURKS;
            o->oAction = CART_LURKS;
        }
    } else if (o->oDistanceToMario > 4200.0f) {
        if (dx * dx + dz * dz > 3300.0f * 3300.0f) {
            o->oCartAt = AT_STATION;
            o->oAction = CART_WAITS;
        } else if (o->oCartAt < AT_TUNNEL) { // he stands at the station: it comes rolling out of the tunnel
            o->oCartAt = AT_LURKS;
        }
    }
}

/** Puts the cart on the track at oCartAt and leans it into the curve. */
static void cart_place(f32 moved) {
    Vec3f pos;
    s16 yaw, pitch, turn;

    track_point(o->oCartAt, pos);
    track_direction(o->oCartAt, &yaw, &pitch);
    turn = yaw - (s16) o->oFaceAngleYaw;
    mnc_move_to(pos[0], pos[1], pos[2]);
    o->oAngleVelYaw = turn;
    o->oFaceAngleYaw = yaw;
    o->oMoveAngleYaw = yaw;
    if (moved > 1.0f) {
        o->oCartBank = approach_s16_symmetric(o->oCartBank, (s16) (-turn * 14), 0x90);
    } else {
        o->oCartBank = approach_s16_symmetric(o->oCartBank, 0, 0x90);
    }
    o->oCartPitch = pitch;
}

void bhv_mnc_cart_init(void) {
    struct Object *rider;

    mnc_set_collision(MODEL_MNC_CART);
    obj_set_hitbox(o, &sCartHitbox);
    cur_obj_become_intangible();
    o->oCartAt = RUNAWAY ? AT_LURKS : AT_STATION;
    if (RUNAWAY) {
        o->oAction = CART_LURKS;
    }
    rider = spawn_object(o, MODEL_NONE, bhvMncRider);
    rider->parentObj = o;
    cart_place(0.0f);
    o->oVelX = o->oVelY = o->oVelZ = 0.0f;
    o->oAngleVelYaw = 0;
}

void bhv_mnc_cart_loop(void) {
    s32 ridden = mnc_mario_on();
    f32 before = o->oCartAt, slope;
    s16 yaw, pitch, rattle = 0;

    o->oIntangibleTimer = -1;
    o->oInteractStatus = 0;

    switch (o->oAction) {
        case CART_WAITS:
            o->oCartSpeed = 0.0f;
            o->oCartRidden = 0.0f;
            if (!o->oCartGreeted && o->oDistanceToMario < 900.0f) {
                o->oCartGreeted = 1;
                cur_obj_play_sound_2(SOUND_OBJ_BOO_LAUGH_SHORT);
            }
            if (ridden) {
                cart_seat_mario();
                if (o->oTimer > 12) {
                    o->oAction = CART_LEAVES;
                    cur_obj_play_sound_2(SOUND_OBJ_BOO_LAUGH_LONG);
                    cur_obj_shake_screen(SHAKE_POS_SMALL);
                }
            } else {
                o->oTimer = 0;
            }
            break;

        case CART_LEAVES: // it shudders, then it's off
            rattle = (o->oTimer & 1) ? 0x100 : -0x100;
            if (ridden) {
                cart_seat_mario();
                cart_camera();
            }
            if (o->oTimer == 20) {
                cur_obj_play_sound_2(SOUND_GENERAL_ELEVATOR_MOVE_2);
            }
            if (o->oTimer > 24) {
                o->oCartSpeed = 4.0f;
                o->oCartLost = 0;
                o->oAction = CART_RUNS;
            }
            break;

        case CART_RUNS:
            slope = track_direction(o->oCartAt, &yaw, &pitch);
            cart_update_speed(slope, ridden);
            o->oCartAt += o->oCartSpeed / TRACK_STEP;
            cart_events(before, o->oCartAt, ridden);
            if (o->oCartAt >= MNC_TRACK_COUNT) {
                o->oCartAt -= MNC_TRACK_COUNT;
                before -= MNC_TRACK_COUNT;
            }
            if (ridden) {
                o->oCartLost = 0;
                o->oCartRidden += o->oCartSpeed;
                cart_seat_mario();
                cart_camera();
            } else {
                o->oCartLost++;
                o->oCartRidden = 0.0f;
                if (o->oCartLost == 40) {
                    cur_obj_play_sound_2(SOUND_OBJ_BOO_LAUGH_SHORT);
                }
                if (o->oCartLost > 4 && abs_angle_diff(obj_angle_to_object(o, gMarioObject), o->oFaceAngleYaw) < 0x1C00) {
                    o->oIntangibleTimer = 0; // empty it's dangerous to stand in its way, but only there
                }
                if (o->oCartLost > 90) {
                    cart_hurry_home();
                    if (o->oAction != CART_RUNS) {
                        break;
                    }
                }
            }
            rattle = (s16) random_f32_around_zero(o->oCartSpeed * 5.0f);
            if (before < AT_STATION && o->oCartAt >= AT_STATION && o->oTimer > 60) {
                if (RUNAWAY) {
                    cur_obj_play_sound_2(SOUND_OBJ_BOO_LAUGH_LONG);
                } else {
                    o->oCartAt = AT_STATION;
                    o->oAction = CART_STOPS;
                    cur_obj_play_sound_2(SOUND_GENERAL_ELEVATOR_MOVE_2);
                    cur_obj_shake_screen(SHAKE_POS_SMALL);
                }
            }
            if (o->oCartRidden > (MNC_TRACK_COUNT - 12) * TRACK_STEP && o->oCartGreeted < 2) { // once round the park without getting off
                struct Object *present = spawn_object(o, MODEL_1UP, bhv1Up);
                present->oPosX = gMarioState->pos[0];
                present->oPosY = gMarioState->pos[1] + 40.0f;
                present->oPosZ = gMarioState->pos[2];
                mnc_confetti(o, 120.0f, 24, 26.0f);
                play_puzzle_jingle();
                o->oCartGreeted = 2;
            }
            break;

        case CART_LURKS: // act 4: in the tunnel, until somebody comes near the station
            o->oCartSpeed = 0.0f;
            o->oCartRidden = 0.0f;
            o->oCartLost = 0;
            if (ridden || (o->oTimer > 45 && mario_is_within_rectangle(2900, 6400, -2100, 2300))) {
                o->oCartSpeed = 14.0f;
                o->oAction = CART_RUNS;
                cur_obj_play_sound_2(SOUND_OBJ_BOO_LAUGH_LONG);
            }
            break;

        case CART_STOPS: // waits until everybody is out
            if (!ridden && o->oTimer > 20) {
                o->oAction = CART_WAITS;
            }
            break;
    }

    cart_place(o->oCartSpeed);
    if (o->oAction == CART_WAITS || o->oAction == CART_STOPS || o->oAction == CART_LURKS) {
        o->oVelX = o->oVelY = o->oVelZ = 0.0f;
        o->oAngleVelYaw = 0;
    }
    o->oFaceAnglePitch = 0;
    o->oFaceAngleRoll = 0;
    o->oCartRaised = cart_lift();
    o->oPosY += o->oCartRaised;
    load_object_collision_model(); // level, so that Mario doesn't slide
    o->oPosY -= o->oCartRaised;
    mnc_draw_tilted((s16) (o->oCartPitch + rattle), (s16) o->oFaceAngleYaw, (s16) (o->oCartBank + rattle));
}

/** Runs after Mario: he leans with the cart he stands in. */
void bhv_mnc_rider_loop(void) {
    struct Object *cart = o->parentObj;
    struct Object *mario = gMarioObject;
    Vec3f local, world;
    f32 dx, dz, s, c;
    s16 turn, pitch, roll;

    if (cart->oAction != CART_RUNS || mario->platform != cart || (gMarioState->action & ACT_FLAG_AIR)) {
        return;
    }
    dx = mario->header.gfx.pos[0] - cart->oPosX;
    dz = mario->header.gfx.pos[2] - cart->oPosZ;
    s = sins(cart->oFaceAngleYaw);
    c = coss(cart->oFaceAngleYaw);
    vec3f_set(local, dx * c - dz * s, mario->header.gfx.pos[1] - cart->oPosY - cart->oCartRaised, dx * s + dz * c);
    linear_mtxf_mul_vec3f(cart->transform, world, local);
    vec3f_set(mario->header.gfx.pos, cart->oPosX + world[0], cart->oPosY + world[1], cart->oPosZ + world[2]);
    turn = gMarioState->faceAngle[1] - (s16) cart->oFaceAngleYaw;
    pitch = cart->oCartPitch;
    roll = cart->oCartBank;
    mario->header.gfx.angle[0] = (s16) (pitch * coss(turn) - roll * sins(turn));
    mario->header.gfx.angle[2] = (s16) (roll * coss(turn) + pitch * sins(turn));
}

// ---- boom at the top of the plunge: opens for the cart and is down for whoever comes up on foot. BB = its place on the track ----
#define GATE_UP 0x3400
#define oGateRoll oMncS0

void bhv_mnc_gate_loop(void) {
    struct Object *cart = mnc_find(bhvMncCart);
    f32 ahead = (cart != NULL) ? o->oBehParams2ndByte - cart->oCartAt : 1000.0f; // how far the cart still has to come
    s32 open = cart != NULL && cart->oAction == CART_RUNS && ahead > -5.0f && ahead < 20.0f;

    if (o->oAction == 0) {
        mnc_set_collision(MODEL_MNC_GATE);
        o->oAction = 1;
    }
    if (open && o->oGateRoll == 0) {
        cur_obj_play_sound_2(SOUND_GENERAL_BOAT_TILT1);
    }
    o->oGateRoll = approach_s16_symmetric(o->oGateRoll, open ? GATE_UP : 0, open ? 0x500 : 0x280);
    o->oFaceAngleRoll = 0;
    if (o->oGateRoll < 0x400) {
        load_object_collision_model();
    }
    o->oFaceAngleRoll = o->oGateRoll;
}

// ---- spook: waits invisibly beside the track and swoops over the cart when it comes. BB: 1 = from the other side ----
#define SPOOK_FRAMES 34

void bhv_mnc_spook_loop(void) {
    struct Object *cart = mnc_find(bhvMncCart);
    s16 across = o->oMoveAngleYaw;
    f32 t;

    switch (o->oAction) {
        case 0:
            cur_obj_hide();
            if (cart != NULL && cart->oAction == CART_RUNS && dist_between_objects(o, cart) < 950.0f && mario_is_within_rectangle(2000, 6400, 1500, 4600)) {
                o->oAction = 1;
                cur_obj_unhide();
                play_sound(o->oBehParams2ndByte ? SOUND_OBJ_BOO_LAUGH_SHORT : SOUND_OBJ_BOO_LAUGH_LONG, o->header.gfx.cameraToObject);
            }
            break;
        case 1:
            t = o->oTimer / (f32) SPOOK_FRAMES;
            o->oPosX = o->oHomeX + (t * 460.0f) * sins(across);
            o->oPosZ = o->oHomeZ + (t * 460.0f) * coss(across);
            o->oPosY = o->oHomeY - 130.0f * sins(t * 0x8000);
            o->oOpacity = (s32) (190.0f * sins(t * 0x8000));
            o->oFaceAngleYaw = obj_angle_to_object(o, gMarioObject);
            o->oFaceAngleRoll = (s16) (0x1000 * sins(t * 0x10000));
            obj_scale(o, 1.4f + 0.8f * sins(t * 0x8000));
            if (o->oTimer >= SPOOK_FRAMES) {
                o->oAction = 2;
                cur_obj_hide();
                o->oPosX = o->oHomeX;
                o->oPosY = o->oHomeY;
                o->oPosZ = o->oHomeZ;
            }
            break;
        case 2:
            if (o->oTimer > 150) {
                o->oAction = 0;
            }
            break;
    }
}
