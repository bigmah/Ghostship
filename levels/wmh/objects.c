// The machines of Windmill Hollow: sails, water wheel, balloon, maze gate and the works inside the mill. Scripts: behaviors.c.
#include "sm64.h"
#include "model_ids.h"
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
#include "game/obj_behaviors.h"
#include "game/object_helpers.h"
#include "game/object_list_processor.h"
#include "game/spawn_sound.h"
#include "cc_objects.h"
#include "wmh_assets.h"
#include "wmh_models.h"
#include "wmh_objects.h"

#define o gCurrentObject

extern void spawn_orange_number(s8 behParam, s16 relX, s16 relY, s16 relZ);
extern void spawn_red_coin_cutscene_star(f32 x, f32 y, f32 z);

#define DEG(x) ((s16) ((x) * (0x10000 / 360.0f)))

/* ---- helpers ------------------------------------------------------------------------------------------------------------------ */

// fields that several machines use
#define oDip      OBJECT_FIELD_F32(0x1B) // how far the platform has given way under Mario
#define oDipVel   OBJECT_FIELD_F32(0x1C)
#define oWasUnder OBJECT_FIELD_S32(0x1D) // Mario stood on it in the last frame

/* Moves a platform and publishes its speed, by which it carries Mario. */
void wmh_place(f32 x, f32 y, f32 z) {
    o->oVelX = x - o->oPosX;
    o->oVelY = y - o->oPosY;
    o->oVelZ = z - o->oPosZ;
    o->oPosX = x;
    o->oPosY = y;
    o->oPosZ = z;
}

static s32 on_me(void) {
    return gMarioObject->platform == o;
}

/* A platform that hangs on something gives a little when Mario lands on it. Returns TRUE in the frame he does. */
static s32 give_way(f32 kick) {
    s32 landed = on_me() && !o->oWasUnder;

    if (landed) {
        o->oDipVel -= kick;
    }
    o->oWasUnder = on_me();
    o->oDipVel -= o->oDip * 0.13f + o->oDipVel * 0.20f;
    o->oDip += o->oDipVel;
    return landed;
}

static s32 mario_in(f32 x0, f32 y0, f32 z0, f32 x1, f32 y1, f32 z1) {
    f32 *p = gMarioState->pos;
    return p[0] > x0 && p[0] < x1 && p[1] > y0 && p[1] < y1 && p[2] > z0 && p[2] < z1;
}

static s32 mario_in_air(void) {
    return (gMarioState->action & ACT_FLAG_AIR) != 0;
}

static struct Object *platform_with(const BehaviorScript *behavior) {
    struct Object *p = gMarioObject->platform;
    return p != NULL && p->behavior == segmented_to_virtual(behavior) ? p : NULL;
}

/* Something small that flies off: see bhvWmhDebris. */
struct Object *wmh_throw(s32 model, f32 x, f32 y, f32 z, f32 forwardVel, f32 velY, f32 scale) {
    struct Object *p = spawn_object_abs_with_rot(o, 0, model, bhvWmhDebris, x, y, z, random_u16(), random_u16(), random_u16());
    p->oMoveAngleYaw = random_u16();
    p->oForwardVel = forwardVel * (0.5f + random_float());
    p->oVelY = velY * (0.6f + 0.8f * random_float());
    p->oAngleVelPitch = random_u16() % 0x1800 - 0xC00;
    p->oAngleVelRoll = random_u16() % 0x1800 - 0xC00;
    obj_scale(p, scale * (0.8f + 0.4f * random_float()));
    return p;
}

/* ---- the sails ---------------------------------------------------------------------------------------------------------------- *
 * The hub turns anticlockwise as seen from the front, so the east side rises. Arms 0 and 2 carry their board far out, 1 and 3 near
 * the hub. Way of the ride: gallery, near board, down onto the far one that follows, up over the top, across to the next near one.  */
#define HUB_X 0.0f
#define HUB_Y 3210.0f
#define HUB_Z -370.0f
#define BOARDS_Z -200.0f
#define SAIL_SPEED 0x48 // 30 s a turn

static const f32 sBoardRadius[2] = { 1060.0f, 500.0f };
static s16 sSails; // angle by which the sails have turned

#define oRide OBJECT_FIELD_S32(0x1B)

void bhv_wmh_sails_loop(void) {
    struct MarioState *m = gMarioState;
    s16 before = sSails;

    sSails += SAIL_SPEED;
    o->oFaceAngleRoll = sSails;
    o->oAngleVelRoll = SAIL_SPEED;

    // an arm sweeps past the lowest point: the axle groans
    if ((((u16) sSails) >> 13) != (((u16) before) >> 13)) {
        cur_obj_play_sound_2((((u16) sSails) >> 13) & 1 ? SOUND_GENERAL_BOAT_TILT1 : SOUND_GENERAL_PENDULUM_SWING);
    }

    // the camera stands back and shows all four arms as long as Mario is up here; it looks straight at the mill,
    // so that left and right on the stick lead from board to board
    if (platform_with(bhvWmhSailBoard) != NULL) {
        o->oRide = 1;
    } else if (!mario_in_air()) {
        o->oRide = 0;
    }
    if (mario_in(-1500, 1800, -1450, 1500, 4900, 250)
        && (o->oRide || (mario_in(-1500, 1800, -900, 1500, 4900, 250) && (mario_in_air() || mario_in(-500, 2700, -900, 760, 3100, 0))))) {
        f32 x = HUB_X + (m->pos[0] - HUB_X) * 0.55f;
        f32 y = HUB_Y - 60.0f + (m->pos[1] - HUB_Y) * 0.6f;
        cc_camera_hold(x, y + 420.0f, HUB_Z + 2300.0f, x, y, HUB_Z, 30);
    } else if (mario_in(-620.0f, 3330.0f, -1920.0f, 620.0f, 4300.0f, -680.0f)) {
        // on the cap the sails would pass right in front of the valley's camera: seen from the east, with the nest in the picture
        cc_camera_hold(1450.0f, m->pos[1] + 520.0f, -950.0f, m->pos[0] * 0.5f, m->pos[1] + 190.0f, (m->pos[2] - 1300.0f) * 0.5f, 30);
    }
}

#define oRung OBJECT_FIELD_S32(0x1E)

static s32 bells_rung(void) {
    struct Object *obj = (struct Object *) gObjectLists[OBJ_LIST_SURFACE].next;
    s32 n = 0;

    while (obj != (struct Object *) &gObjectLists[OBJ_LIST_SURFACE]) {
        if (obj->activeFlags != ACTIVE_FLAG_DEACTIVATED && obj->behavior == segmented_to_virtual(bhvWmhSailBoard) && obj->oRung) {
            n++;
        }
        obj = (struct Object *) obj->header.next;
    }
    return n;
}

void bhv_wmh_sail_board_loop(void) {
    s32 arm = o->oBehParams2ndByte;
    s16 a = sSails + 0x4000 * (arm + 1);
    f32 r = sBoardRadius[arm & 1];

    if (o->oAction == 0) { // first frame. A bell that has rung stays so when Mario comes back from inside the mill
        o->oAction = 1;
        o->oRung = (o->oBehParams >> 8) & 1;
        spawn_object(o, MODEL_WMH_BELL, bhvWmhBell);
    }
    if (give_way(6.0f)) {
        cur_obj_play_sound_2(SOUND_GENERAL_SOFT_LANDING);
        if (!o->oRung) {
            o->oRung = TRUE;
            set_object_respawn_info_bits(o, 1);
            spawn_orange_number(bells_rung(), 0, 150, 0);
            play_sound(SOUND_MENU_COLLECT_SECRET + ((bells_rung() - 1) << 16), gGlobalSoundSource);
        }
    }
    wmh_place(HUB_X + r * coss(a), HUB_Y + r * sins(a) + o->oDip, BOARDS_Z);
}

#define oSwing OBJECT_FIELD_F32(0x1B)

void bhv_wmh_bell_loop(void) {
    struct Object *board = o->parentObj;

    o->oPosX = board->oPosX;
    o->oPosY = board->oPosY + 108.0f;
    o->oPosZ = board->oPosZ;
    if (board->oRung && o->oAction == 0) {
        o->oAction = 1;
        o->oSwing = 0x3000;
    }
    if (o->oAction == 0) { // waits for Mario: glitters now and then
        if ((o->oTimer + board->oBehParams2ndByte * 20) % 45 == 0) {
            struct Object *s = spawn_object_relative(0, 0, -50, 0, o, MODEL_SPARKLES, bhvSparkle);
            obj_scale(s, 1.5f);
        }
    } else {
        o->oFaceAngleRoll = o->oSwing * coss(o->oTimer * 0x900);
        o->oSwing += (0x500 - o->oSwing) * 0.03f; // goes on swinging softly
        if (o->oTimer < 60 && o->oTimer % 6 == 0) {
            spawn_object_relative(0, 0, -50, 0, o, MODEL_SPARKLES, bhvSparkle);
        }
    }
}

void bhv_wmh_bell_star_loop(void) {
    struct Object *star;

    if (bells_rung() < 4) {
        o->oTimer = 0;
        return;
    }
    if (o->oAction == 0) {
        o->oAction = gMarioObject->platform != NULL ? 1 : 2;
        if (o->oAction == 2) { // all bells had rung before Mario went into the mill
            star = spawn_object_abs_with_rot(o, 0, MODEL_STAR, bhvStar, o->oPosX, o->oPosY, o->oPosZ, 0, 0, 0);
            star->oBehParams = o->oBehParams;
            obj_mark_for_deletion(o);
        }
    } else if (o->oTimer > 20) {
        spawn_red_coin_cutscene_star(o->oPosX, o->oPosY, o->oPosZ);
        spawn_mist_particles();
        obj_mark_for_deletion(o);
    }
}

/* ---- the water wheel ------------------------------------------------------------------------------------------------------------ */
#define WHEEL_SPEED 0x60 // 23 s a turn
#define WHEEL_PINS 740.0f

#define oFar OBJECT_FIELD_F32(0x1C) // the camera: 0 close to the water, 1 for the ride

static s16 sWheel; // 0: the first board is in the south at the height of the axle and rises

void bhv_wmh_wheel_loop(void) {
    s16 before = sWheel;
    struct Object *board = platform_with(bhvWmhWheelBoard);

    sWheel += WHEEL_SPEED;
    o->oFaceAnglePitch = -sWheel;
    if (((u16) before >> 13) != ((u16) sWheel >> 13)) {
        cur_obj_play_sound_2(SOUND_GENERAL_BOAT_TILT2);
    }
    if (o->oDistanceToMario < 3000.0f) {
        cur_obj_play_sound_1(SOUND_ENV_WATERFALL2);
    }
    // from the other bank: the mill's house stands where the camera would be. Up on the stick stays more or less up the river
    if (board != NULL || mario_in(4365, -400, -2300, 4790, 60, -300)) {
        o->oRide = 25;
    } else if (o->oRide > 0) {
        o->oRide--;
    }
    if (o->oRide > 0) {
        f32 y = MAX(gMarioState->pos[1], 0.0f) * 0.7f + 130.0f;
        f32 z = o->oPosZ + (gMarioState->pos[2] - o->oPosZ) * 0.6f;

        // while he swims it hangs on this side of the plank bridge and looks down on the water, where the boards come up; then it draws back
        o->oFar = approach_f32_symmetric(o->oFar, board != NULL ? 1.0f : 0.0f, 0.025f);
        cc_camera_hold(o->oPosX - 900.0f - 150.0f * o->oFar, y + 640.0f - 160.0f * o->oFar, z + 440.0f + 560.0f * o->oFar, o->oPosX - 40.0f + 40.0f * o->oFar, y - 110.0f + 110.0f * o->oFar,
                       z + 60.0f - 100.0f * o->oFar, 30);
    }
}

void bhv_wmh_wheel_board_loop(void) {
    s16 a = sWheel + 0x2000 * o->oBehParams2ndByte;
    f32 y = o->oHomeY + WHEEL_PINS * sins(a);
    s32 i;

    if (give_way(5.0f)) {
        cur_obj_play_sound_2(SOUND_GENERAL_SOFT_LANDING);
    }
    // it comes out of the river: water runs off for a while
    if (o->oPosY < 90.0f && y >= 90.0f) {
        o->oAction = 1;
        cur_obj_play_sound_2(SOUND_GENERAL_SWISH_WATER);
        spawn_object(o, MODEL_NONE, bhvObjectWaterSplash);
    } else if (o->oPosY >= 60.0f && y < 60.0f) {
        cur_obj_play_sound_2(SOUND_OBJ_DIVING_INTO_WATER);
        spawn_object(o, MODEL_NONE, bhvObjectWaterSplash);
    }
    if (o->oAction == 1 && o->oDistanceToMario < 3000.0f) {
        if (o->oTimer < 60 && o->oTimer % 4 == 0) {
            for (i = -1; i <= 1; i += 2) {
                struct Object *drop = wmh_throw(MODEL_WHITE_PARTICLE_SMALL, o->oPosX + i * 175.0f, o->oPosY - 90.0f, o->oPosZ + 220.0f * (random_float() - 0.5f), 1.0f, 0.0f, 0.8f);
                obj_set_billboard(drop);
            }
        } else if (o->oTimer >= 60) {
            o->oAction = 0;
        }
    }
    wmh_place(o->oHomeX, y + o->oDip, o->oHomeZ + WHEEL_PINS * coss(a));
}

/* ---- the balloon ---------------------------------------------------------------------------------------------------------------- */
enum { BALLOON_WAIT, BALLOON_DOOR, BALLOON_OUT, BALLOON_THERE, BALLOON_BACK };

// a curve over the water wheel and past the waterfall; from the stage on the barn to the edge of the Old Stone
static const Vec3f sBalloonPath[3] = { { 5250, 1476, 1520 }, { 4600, 0, -3300 }, { -8, 2350, -5484 } };
#define BALLOON_CLIMB 640.0f  // so much higher than the straight line between both ends
#define BALLOON_TURN -143.0f  // degrees by which it turns on the way, so that the door faces the stone

#define oS     OBJECT_FIELD_F32(0x1E) // 0 at the barn, 1 at the stone
#define oSpeed OBJECT_FIELD_F32(0x1F)
#define oDoor  OBJECT_FIELD_F32(0x20) // 0 open (down), 1 closed
#define oAway  OBJECT_FIELD_S32(0x21) // frames since Mario was in the basket
#define oBurn  OBJECT_FIELD_S32(0x22) // the burner burns
#define oWasIn OBJECT_FIELD_S32(0x49) // counts how long Mario has been in the basket
#define oBoost OBJECT_FIELD_F32(0x4A) // how much higher than its way: Mario works the burner
#define oGas   OBJECT_FIELD_S32(0x48) // frames for which the burner still roars
#define BOOST_HIGH 250.0f

/* The bar at the edge of the landing stage. Without the balloon behind it there is nothing but air. */
void bhv_wmh_stage_gate_loop(void) {
    struct Object *b = cur_obj_nearest_object_with_behavior(bhvWmhBalloon);
    s32 open = b != NULL && b->oS < 0.004f && b->oDoor < 0.5f;

    if (o->oTimer == 0) {
        o->oPosY = o->oHomeY - 178.0f;
    }
    if (o->oAction != open && o->oDistanceToMario < 3000.0f) {
        cur_obj_play_sound_2(open ? SOUND_GENERAL_OPEN_WOOD_DOOR : SOUND_GENERAL_CLOSE_WOOD_DOOR);
    }
    o->oAction = open;
    o->oPosY = approach_f32_symmetric(o->oPosY, o->oHomeY - (open ? 178.0f : 0.0f), 18.0f);
}

static f32 ease(f32 t) {
    t = CLAMP(t, 0.0f, 1.0f);
    return t * t * (3.0f - 2.0f * t);
}

static void balloon_at(f32 s, Vec3f p) {
    f32 a = (1.0f - s) * (1.0f - s), b = 2.0f * s * (1.0f - s), c = s * s;

    p[0] = a * sBalloonPath[0][0] + b * sBalloonPath[1][0] + c * sBalloonPath[2][0];
    p[2] = a * sBalloonPath[0][2] + b * sBalloonPath[1][2] + c * sBalloonPath[2][2];
    // up first, then along: it has to clear the watermill
    p[1] = sBalloonPath[0][1] + (sBalloonPath[2][1] - sBalloonPath[0][1]) * ease(s * 1.6f) + BALLOON_CLIMB * ease(s * 4.5f) * ease((1.0f - s) * 3.0f);
}

/* Horizontal direction of the path and how far it goes for a step of 1 in s. */
static f32 balloon_heading(f32 s, f32 *dx, f32 *dz) {
    f32 a = 2.0f * (1.0f - s), b = 2.0f * s, l;

    *dx = a * (sBalloonPath[1][0] - sBalloonPath[0][0]) + b * (sBalloonPath[2][0] - sBalloonPath[1][0]);
    *dz = a * (sBalloonPath[1][2] - sBalloonPath[0][2]) + b * (sBalloonPath[2][2] - sBalloonPath[1][2]);
    l = sqrtf(*dx * *dx + *dz * *dz);
    *dx /= l;
    *dz /= l;
    return l;
}

/* The camera hangs behind and to the outside of the valley, with the way ahead in view. The valley's own camera would sit in the wicker. */
static void balloon_camera(s32 outward) {
    f32 dx, dz, side = outward ? 620.0f : -420.0f;
    Vec3f p;

    balloon_heading(o->oS, &dx, &dz);
    if (!outward) {
        dx = -dx;
        dz = -dz;
    }
    balloon_at(o->oS, p);
    cc_camera_hold(p[0] - dx * 1500.0f + side, p[1] + 640.0f, p[2] - dz * 1500.0f + 300.0f, p[0] + dx * 260.0f, p[1] + 260.0f, p[2] + dz * 260.0f, 40);
}

static void balloon_fly(s32 outward) {
    s32 aboard = o->oAway < 40;
    f32 dx, dz, l = balloon_heading(o->oS, &dx, &dz);
    f32 left = (outward ? 1.0f - o->oS : o->oS) * l;
    f32 top = aboard ? 17.0f : 42.0f;

    // starts gently, stops gently
    top = MIN(top, 1.2f + sqrtf(2.0f * 0.22f * MAX(left, 0.0f)));
    o->oSpeed = MIN(o->oSpeed + 0.22f, top);
    o->oS += (outward ? 1.0f : -1.0f) * o->oSpeed / l;
    o->oS = CLAMP(o->oS, 0.0f, 1.0f);
}

/* Whoever jumps in the basket goes on flying with it: otherwise its back wall would run into him and leave him behind in the air. */
static void keep_aboard(void) {
    f32 *p = gMarioState->pos;
    f32 s = sins(o->oFaceAngleYaw), c = coss(o->oFaceAngleYaw);
    f32 dx = p[0] + o->oVelX - o->oPosX, dz = p[2] + o->oVelZ - o->oPosZ;
    f32 x = dx * c - dz * s, z = dx * s + dz * c;

    if (absf(x) > 260.0f || absf(z) > 260.0f || p[1] < o->oPosY - 80.0f || p[1] > o->oPosY + 700.0f) {
        return;
    }
    x = CLAMP(x, -118.0f, 118.0f);
    z = CLAMP(z, -118.0f, 118.0f);
    p[0] = o->oPosX + x * c + z * s;
    p[1] = MAX(p[1] + o->oVelY, o->oPosY);
    p[2] = o->oPosZ - x * s + z * c;
}

void bhv_wmh_balloon_loop(void) {
    Vec3f p;
    s32 t = o->oTimer;
    s16 yaw;
    f32 bob;

    if (o->oAction == BALLOON_WAIT && o->oSubAction == 0) {
        s32 i;
        static const s32 models[3] = { MODEL_WMH_BALLOON_DOOR, MODEL_WMH_PILOT, MODEL_WMH_BURNER_FLAME };
        o->oSubAction = 1;
        o->oAway = 1000;
        for (i = 0; i < 3; i++) {
            spawn_object(o, models[i], bhvWmhPart)->oBehParams2ndByte = i;
        }
    }
    if (give_way(4.0f)) {
        cur_obj_play_sound_2(SOUND_GENERAL_SOFT_LANDING);
    }
    if (on_me()) {
        o->oAway = 0;
    } else if (o->oAway < 10000) {
        o->oAway++;
    }

    switch (o->oAction) {
        case BALLOON_WAIT:
            o->oS = o->oSpeed = 0.0f;
            o->oBurn = t % 150 < 20;
            o->oDoor = MAX(o->oDoor - 0.1f, 0.0f); // open, also for the one who comes back in it
            if (!on_me()) {
                o->oTimer = o->oTimer % 150;
                o->oWasIn = 0;
            } else if (++o->oWasIn > 14) {
                o->oWasIn = 0;
                o->oAction = BALLOON_DOOR;
                cur_obj_play_sound_2(SOUND_GENERAL_OPEN_WOOD_DOOR);
            }
            break;

        case BALLOON_DOOR: // the door slides up, the burner roars
            o->oDoor = MIN(t / 12.0f, 1.0f);
            o->oBurn = t > 8;
            if (t == 12) {
                cur_obj_play_sound_2(SOUND_GENERAL_CLOSE_WOOD_DOOR);
            }
            if (t > 30) {
                o->oAction = o->oS > 0.5f ? BALLOON_BACK : BALLOON_OUT;
            }
            break;

        case BALLOON_OUT:
        case BALLOON_BACK:
            o->oDoor = 1.0f;
            o->oBurn = t < 170 || t % 120 < 34;
            balloon_fly(o->oAction == BALLOON_OUT);
            // a stamp on the floor or a tug at the burner, and it jumps
            if (o->oAway < 12 && o->oGas == 0 && t > 40 && (gMarioState->action == ACT_GROUND_POUND_LAND || (gPlayer1Controller->buttonPressed & B_BUTTON))) {
                o->oGas = 60;
                cur_obj_play_sound_2(SOUND_GENERAL_LOUD_POUND);
            }
            o->oBurn |= o->oGas > 0;
            if (o->oAction == BALLOON_OUT && o->oAway > 45) { // he jumped off: back to the barn
                o->oAction = BALLOON_BACK;
                o->oSpeed = 0.0f;
            } else if (o->oS >= 1.0f && o->oAction == BALLOON_OUT) {
                o->oAction = BALLOON_THERE;
                o->oWasIn = 0;
                cur_obj_play_sound_2(SOUND_GENERAL_OPEN_WOOD_DOOR);
            } else if (o->oS <= 0.0f && o->oAction == BALLOON_BACK) {
                o->oAction = BALLOON_WAIT;
                o->oWasIn = -240; // time to step out
                cur_obj_play_sound_2(SOUND_GENERAL_OPEN_WOOD_DOOR);
            }
            break;

        case BALLOON_THERE: // waits at the stone; leaves with Mario when he gets in again, and alone when he is gone
            o->oSpeed = 0.0f;
            o->oDoor = MAX(1.0f - t / 12.0f, 0.0f);
            o->oBurn = t % 150 < 20;
            if (o->oAway > 20) {
                o->oWasIn = 1;
            }
            if (on_me() && (o->oWasIn || t > 300)) {
                if (++o->oSubAction > 14) {
                    o->oSubAction = 1;
                    o->oAction = BALLOON_DOOR;
                    cur_obj_play_sound_2(SOUND_GENERAL_OPEN_WOOD_DOOR);
                }
            } else {
                o->oSubAction = 1;
            }
            if (o->oAway > 60 && gMarioState->pos[1] < 2000.0f) {
                o->oAction = BALLOON_BACK;
            }
            break;
    }

    o->oGas = MAX(o->oGas - 1, 0);
    o->oBoost += CLAMP(((o->oGas > 0 ? BOOST_HIGH * MIN(1.0f, 5.0f * MIN(o->oS, 1.0f - o->oS)) : 0.0f) - o->oBoost) * 0.09f, -7.0f, 14.0f);

    if (o->oAway >= 8 && mario_in(-1000, 2250, -6600, 300, 3400, -5300)) {
        // on top of the Old Stone the cliffs behind it would be in the way of the valley's camera: seen from the valley instead
        cc_camera_hold(-1450.0f, 3000.0f, -4350.0f, gMarioState->pos[0] * 0.6f - 100.0f, gMarioState->pos[1] + 130.0f, gMarioState->pos[2] * 0.6f - 2350.0f, 40);
    }
    if (o->oAway < (o->oAction == BALLOON_OUT || o->oAction == BALLOON_BACK ? 40 : 8)) {
        balloon_camera(o->oAction == BALLOON_THERE || o->oAction == BALLOON_OUT || o->oS < 0.5f);
    }
    balloon_at(o->oS, p);
    bob = 7.0f * sins(gGlobalTimer * 0x1A0);
    wmh_place(p[0], p[1] + bob + o->oDip + o->oBoost, p[2]);
    yaw = DEG(BALLOON_TURN * ease((o->oS - 0.08f) / 0.84f));
    o->oAngleVelYaw = (s16) (yaw - o->oFaceAngleYaw);
    o->oFaceAngleYaw = yaw;
    if ((o->oAction == BALLOON_OUT || o->oAction == BALLOON_BACK) && o->oAway > 0 && o->oAway < 60) {
        keep_aboard();
    }
    if (o->oDistanceToMario < 5000.0f) {
        if (o->oBurn) {
            cur_obj_play_sound_1(SOUND_AIR_BLOW_FIRE);
        }
        if (o->oAction == BALLOON_OUT || o->oAction == BALLOON_BACK) {
            cur_obj_play_sound_1(SOUND_ENV_WIND1);
        }
    }

    // the basket: open in front, or closed all round and a little higher
    o->oCollisionDistance = 1500.0f;
    o->oDrawingDistance = 25000.0f;
    o->collisionData = (void *) (o->oDoor > 0.5f ? wmh_balloon_shut_collision : wmh_balloon_collision);
    load_object_collision_model();
}

void bhv_wmh_part_loop(void) {
    struct Object *b = o->parentObj;
    static const f32 at[3][3] = { { 0, 0, 190 }, { -150, 128, -150 }, { 0, 486, 0 } };
    f32 x, y, z;

    if (o->oBehParams2ndByte == 3) { // rope of the lift: from its hook to the roof
        obj_copy_pos(o, b);
        o->oPosY += 330.0f;
        obj_scale_xyz(o, 1.0f, (4350.0f - o->oPosY) / 1000.0f, 1.0f);
        return;
    }
    x = at[o->oBehParams2ndByte][0];
    y = at[o->oBehParams2ndByte][1];
    z = at[o->oBehParams2ndByte][2];
    if (o->oBehParams2ndByte == 0) { // the door comes up from under the floor
        y -= 118.0f * (1.0f - b->oDoor);
        cur_obj_set_model(MODEL_WMH_BALLOON_DOOR);
    } else if (o->oBehParams2ndByte == 1) { // the pilot nods when it goes up
        o->oFaceAngleRoll = 0x200 * sins(gGlobalTimer * 0x500);
        o->oFaceAnglePitch = (b->oAction == BALLOON_DOOR ? 0x700 : 0x100) * sins(gGlobalTimer * 0x900);
        if (b->oGas > 30) { // that gave him a start
            y += 46.0f * absf(sins((60 - b->oGas) * 0x888));
        }
    } else {
        f32 size = b->oBurn ? 1.0f + 0.25f * random_float() : 0.16f + 0.05f * random_float();
        obj_scale_xyz(o, b->oBurn ? 0.9f : 0.4f, size, b->oBurn ? 0.9f : 0.4f);
    }
    o->oPosX = b->oPosX + x * coss(b->oFaceAngleYaw) + z * sins(b->oFaceAngleYaw);
    o->oPosY = b->oPosY + y;
    o->oPosZ = b->oPosZ + z * coss(b->oFaceAngleYaw) - x * sins(b->oFaceAngleYaw);
    o->oFaceAngleYaw = b->oFaceAngleYaw;
}

/* ---- the gate of the maze --------------------------------------------------------------------------------------------------------- *
 * Placed where it is closed, with yaw 90. The purple switch (bhvFloorSwitchHiddenObjects) opens it for as long as it ticks. Once
 * Mario has gone through, it stays open.                                                                                             */
enum { GATE_SHUT, GATE_SHOW, GATE_OPEN, GATE_CLOSING, GATE_DONE };
#define GATE_HALF 215.0f
#define oOpen OBJECT_FIELD_F32(0x1B) // 0..1

static void place_gate(void) {
    // hinged at its northern end, swings to the east
    s16 a = ease(o->oOpen) * 0x4000;
    f32 hingeZ = o->oHomeZ - GATE_HALF;

    o->oPosX = o->oHomeX + GATE_HALF * sins(a);
    o->oPosZ = hingeZ + GATE_HALF * coss(a);
    o->oFaceAngleYaw = a - 0x4000;
}

void bhv_wmh_maze_gate_loop(void) {
    struct Object *button = cur_obj_nearest_object_with_behavior(bhvFloorSwitchHiddenObjects);
    s32 inside = mario_in(-5330, 100, -5330, -4290, 900, -4190);

    switch (o->oAction) {
        case GATE_SHUT:
            o->oOpen = 0.0f;
            if (button != NULL && button->oAction == 2) {
                o->oAction = GATE_SHOW;
                enable_time_stop_including_mario();
            }
            break;

        case GATE_SHOW: // everything waits while the camera looks at it
            cc_camera_hold(o->oHomeX - 560.0f, o->oHomeY + 620.0f, o->oHomeZ + 470.0f, o->oHomeX + 40.0f, o->oHomeY + 130.0f, o->oHomeZ, 0);
            if (o->oTimer > 10 && o->oTimer < 20) {
                o->oFaceAngleRoll = (o->oTimer & 1) ? 0x100 : -0x100;
            } else {
                o->oFaceAngleRoll = 0;
            }
            if (o->oTimer == 10) {
                play_sound(SOUND_GENERAL_DOOR_TURN_KEY, gGlobalSoundSource);
            }
            if (o->oTimer == 20) {
                play_sound(SOUND_GENERAL_OPEN_WOOD_DOOR, gGlobalSoundSource);
            }
            o->oOpen = CLAMP((o->oTimer - 20) / 22.0f, 0.0f, 1.0f);
            if (o->oTimer == 42) {
                play_sound(SOUND_GENERAL_BOX_LANDING, gGlobalSoundSource);
            }
            if (o->oTimer > 58) {
                disable_time_stop_including_mario();
                o->oAction = GATE_OPEN;
            }
            break;

        case GATE_OPEN:
            if (inside) {
                o->oAction = GATE_DONE;
                play_puzzle_jingle();
            } else if (button == NULL || button->oAction != 2) {
                o->oAction = GATE_CLOSING;
                cur_obj_play_sound_2(SOUND_GENERAL_CLOSE_WOOD_DOOR);
            }
            break;

        case GATE_CLOSING:
            o->oOpen = MAX(1.0f - o->oTimer / 14.0f, 0.0f);
            if (inside) {
                o->oOpen = 1.0f;
                o->oAction = GATE_DONE;
            } else if (o->oTimer > 14 && (button == NULL || button->oAction == 0)) {
                o->oAction = GATE_SHUT;
            }
            break;

        case GATE_DONE:
            break;
    }
    place_gate();

    // at the entrance the valley's camera would stand in the corn: this one follows him in, till the maze's own camera has taken over
    if (o->oAction != GATE_SHOW && mario_in(-3680, 100, -4300, -3140, 700, -2350)) {
        f32 *p = gMarioState->pos;
        cc_camera_hold(-3410.0f + (p[0] + 3410.0f) * 0.4f, p[1] + 330.0f, p[2] + 620.0f, p[0], p[1] + 130.0f, p[2] - 60.0f, 20);
    }
}

/* ---- inside the mill -------------------------------------------------------------------------------------------------------------- */
static const struct {
    const Collision *collision;
    f32 reach;
    f32 speed; // angle units a frame; neighbours turn against each other, by the ratio of their teeth
    s32 upright;
} sGears[] = {
    { wmh_gear_mid_collision, 1500, -72.0f * 22 / 14, FALSE },
    { wmh_gear_great_collision, 1800, 72.0f, FALSE },
    { wmh_gear_pinion_collision, 1500, -72.0f * 22 / 9, FALSE },
    { wmh_runner_stone_collision, 1500, 72.0f * 2, FALSE },
    { wmh_brake_wheel_collision, 1800, SAIL_SPEED, TRUE },
};

#define oTurn OBJECT_FIELD_F32(0x1B)

void bhv_wmh_gear_loop(void) {
    s32 k = o->oBehParams2ndByte;
    s16 a, before = (s16) (s32) o->oTurn;

    o->oTurn += sGears[k].speed;
    if (o->oTurn >= 65536.0f) {
        o->oTurn -= 65536.0f;
    } else if (o->oTurn < 0.0f) {
        o->oTurn += 65536.0f;
    }
    a = (s16) (s32) o->oTurn;
    if (sGears[k].upright) {
        o->oFaceAngleRoll = a;
        o->oAngleVelRoll = (s16) (a - before);
    } else {
        o->oFaceAngleYaw = a;
        o->oAngleVelYaw = (s16) (a - before);
    }

    if (k == 1) { // the clatter of the works, once a tooth
        s32 tooth = (s32) (o->oTurn * 22 / 65536.0f);
        if (tooth != o->oSubAction) {
            o->oSubAction = tooth;
            cur_obj_play_sound_2(tooth & 1 ? SOUND_GENERAL2_ROTATING_BLOCK_CLICK : SOUND_GENERAL_UNKNOWN1_2);
        }
    } else if (k == 3) { // grinding, with a breath of flour
        cur_obj_play_sound_1(SOUND_ENV_MOVING_BIG_PLATFORM);
        if (o->oTimer % 14 == 0 && o->oDistanceToMario < 2500.0f) {
            s16 yaw = random_u16();
            struct Object *dust = spawn_object(o, MODEL_MIST, bhvWhitePuff1);
            dust->oPosX += 430.0f * sins(yaw);
            dust->oPosY -= 90.0f;
            dust->oPosZ += 430.0f * coss(yaw);
        }
    }
    o->oCollisionDistance = sGears[k].reach;
    o->collisionData = (void *) sGears[k].collision;
    load_object_collision_model();
}

/* Two pallets on one rope: one goes up while the other comes down. Placed at their lowest point. */
#define HOIST_WAY 320.0f
#define HOIST_MOVE 62 // frames
#define HOIST_REST 34

void bhv_wmh_hoist_loop(void) {
    s32 whole = 2 * (HOIST_MOVE + HOIST_REST);
    s32 t = (gGlobalTimer + (o->oBehParams2ndByte ? whole / 2 : 0)) % whole;
    f32 up;

    if (t < HOIST_MOVE) {
        up = ease((f32) t / HOIST_MOVE);
    } else if (t < HOIST_MOVE + HOIST_REST) {
        up = 1.0f;
    } else if (t < 2 * HOIST_MOVE + HOIST_REST) {
        up = 1.0f - ease((f32) (t - HOIST_MOVE - HOIST_REST) / HOIST_MOVE);
    } else {
        up = 0.0f;
    }
    if (o->oDistanceToMario < 2500.0f) {
        if (t == 0) {
            cur_obj_play_sound_2(SOUND_GENERAL_ELEVATOR_MOVE);
        } else if (t == HOIST_MOVE) {
            cur_obj_play_sound_2(SOUND_GENERAL_BOX_LANDING);
        }
    }
    give_way(7.0f);
    wmh_place(o->oHomeX, o->oHomeY + HOIST_WAY * up + o->oDip, o->oHomeZ);
    // it sways while it moves
    o->oFaceAngleYaw = 0x180 * sins(gGlobalTimer * 0x180);
}

/* Takes Mario from the floor to the third landing. From the second act on: in the first one he climbs. */
enum { LIFT_DOWN, LIFT_UP, LIFT_TOP, LIFT_RETURN };
#define LIFT_WAY 2455.0f

void bhv_wmh_lift_loop(void) {
    f32 y = o->oPosY - o->oDip - o->oHomeY;

    if (o->oTimer == 0 && o->oAction == LIFT_DOWN && o->oSubAction == 0) {
        o->oSubAction = 1;
        spawn_object(o, MODEL_WMH_ROPE, bhvWmhPart)->oBehParams2ndByte = 3;
    }
    give_way(8.0f);
    switch (o->oAction) {
        case LIFT_DOWN:
            y = 0.0f;
            o->oForwardVel = 0.0f;
            if (!on_me()) {
                o->oTimer = 0;
            } else if (o->oTimer > 14) {
                o->oAction = LIFT_UP;
                cur_obj_play_sound_2(SOUND_GENERAL_ELEVATOR_MOVE);
            }
            break;

        case LIFT_UP:
            o->oForwardVel = MIN(o->oForwardVel + 0.5f, MIN(15.0f, 1.0f + sqrtf(1.0f * MAX(LIFT_WAY - y, 0.0f))));
            y += o->oForwardVel;
            cur_obj_play_sound_1(SOUND_ENV_ELEVATOR2);
            if (y >= LIFT_WAY) {
                y = LIFT_WAY;
                o->oAction = LIFT_TOP;
                cur_obj_play_sound_2(SOUND_GENERAL_BOX_LANDING);
            }
            break;

        case LIFT_TOP:
            y = LIFT_WAY;
            o->oForwardVel = 0.0f;
            if (on_me()) {
                o->oTimer = 0;
            } else if (o->oTimer > 45) {
                o->oAction = LIFT_RETURN;
                cur_obj_play_sound_2(SOUND_GENERAL_ELEVATOR_MOVE);
            }
            break;

        case LIFT_RETURN: // stops above Mario's head when he stands below
            if (y < 420.0f && gMarioState->pos[1] < o->oPosY && lateral_dist_between_objects(o, gMarioObject) < 300.0f) {
                break;
            }
            y -= 14.0f;
            if (y <= 0.0f) {
                y = 0.0f;
                o->oAction = LIFT_DOWN;
                cur_obj_play_sound_2(SOUND_GENERAL_BOX_LANDING);
            }
            break;
    }
    wmh_place(o->oHomeX, o->oHomeY + y + o->oDip, o->oHomeZ);
}
