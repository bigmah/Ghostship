// Midnight Carnival's people and small life: ghost guests and stall keepers, the ducks, the camp fire's flames, searchlights and alarm
// lamps of single acts, and the first look at the park.
#include "levels/mnc/common.h"

extern void spawn_orange_number(s8 behParam, s16 relX, s16 relY, s16 relZ);

// ---- guest: floats where it was placed and looks at Mario. Harmless; when he comes too close it melts away. AA = mood, BB = model ----
#define oGuestMood oMncS0
#define oGuestYaw oMncS1
#define oGuestSize oMncF0

u32 gMncCheerUntil = 0; // until this frame everybody round the high striker is beside himself

void bhv_mnc_guest_init(void) {
    o->oGuestMood = (o->oBehParams >> 24) & 0xFF;
    o->oGuestYaw = o->oMoveAngleYaw;
    o->oGuestSize = 1.0f;
    o->oMncS2 = random_u16();
    if (o->oGuestMood == MNC_CHEER) {
        o->activeFlags |= ACTIVE_FLAG_INITIATED_TIME_STOP; // goes on cheering while the star's cutscene stops time
    }
    if (o->oGuestMood == MNC_WORRY) {
        cur_obj_set_model(MODEL_MNC_GUEST_WORRIED);
    }
}

void bhv_mnc_guest_loop(void) {
    s32 t = gGlobalTimer * 0x2C0 + o->oMncS2;
    s32 cheering = o->oGuestMood == MNC_CHEER && gGlobalTimer < gMncCheerUntil;
    s16 toMario = obj_angle_to_object(o, gMarioObject), yaw = o->oGuestYaw, turn;
    f32 near = (o->oGuestMood == MNC_CHEER) ? 2400.0f : 1000.0f, up = 9.0f * sins(t), size;

    if (o->oDistanceToMario < near) {
        turn = toMario - yaw;
        if (o->oGuestMood == MNC_KEEPER) { // stays behind his counter
            turn = (turn > 0x2800) ? 0x2800 : (turn < -0x2800) ? -0x2800 : turn;
        }
        yaw += turn;
    }
    o->oFaceAngleYaw = approach_s16_symmetric(o->oFaceAngleYaw, yaw, 0x280);
    o->oFaceAngleRoll = (s16) (0x240 * sins(t / 2));
    if (cheering) {
        up += 70.0f * absf(sins(t * 3));
        o->oFaceAngleRoll = (s16) (0xA00 * sins(t * 3));
    } else if (o->oGuestMood == MNC_WORRY) {
        o->oFaceAngleRoll = (gGlobalTimer & 2) ? 0x180 : -0x180;
    }
    o->oPosY = o->oHomeY + up;

    switch (o->oAction) {
        case 0:
            if (o->oGuestMood != MNC_KEEPER && o->oDistanceToMario < 300.0f) {
                o->oAction = 1;
                cur_obj_play_sound_2(SOUND_OBJ_BOO_LAUGH_SHORT);
            }
            break;
        case 1: // melts away, turning
            o->oGuestSize = approach_f32_symmetric(o->oGuestSize, 0.0f, 0.09f);
            o->oFaceAngleYaw += 0x1400;
            if (o->oGuestSize <= 0.0f) {
                cur_obj_hide();
                o->oAction = 2;
            }
            break;
        case 2:
            if (o->oDistanceToMario > 760.0f && o->oTimer > 60) {
                cur_obj_unhide();
                o->oAction = 3;
            }
            break;
        case 3:
            o->oGuestSize = approach_f32_symmetric(o->oGuestSize, 1.0f, 0.05f);
            if (o->oGuestSize >= 1.0f) {
                o->oAction = 0;
            }
            break;
    }
    size = o->oGuestSize;
    obj_scale_xyz(o, size, size * (1.0f + 0.04f * sins(t)) + (1.0f - size) * 0.6f * size, size);
}

// ---- ducks on the counter of their stall: they glide to and fro, a touch wins a coin, all five win a 1-up. BB = 0-4 ----
static struct ObjectHitbox sDuckHitbox = {
    /* interactType:      */ 0,
    /* downOffset:        */ 10,
    /* damageOrCoinValue: */ 0,
    /* health:            */ 0,
    /* numLootCoins:      */ 0,
    /* radius:            */ 42,
    /* height:            */ 110,
    /* hurtboxRadius:     */ 0,
    /* hurtboxHeight:     */ 0,
};
static s32 sDucks;

void bhv_mnc_duck_loop(void) {
    s16 along = o->oMoveAngleYaw + 0x4000;
    s32 t = o->oTimer * (0x140 + 0x28 * o->oBehParams2ndByte) + o->oBehParams2ndByte * 0x3333;
    struct Object *prize;

    if (o->oAction == 0) {
        o->oAction = 1;
        sDucks = 0;
        obj_set_hitbox(o, &sDuckHitbox);
    }
    o->oPosX = o->oHomeX + 290.0f * sins(t) * sins(along);
    o->oPosZ = o->oHomeZ + 290.0f * sins(t) * coss(along);
    o->oPosY = o->oHomeY + 5.0f * sins(t * 5);
    o->oFaceAngleYaw = approach_s16_symmetric(o->oFaceAngleYaw, (coss(t) > 0.0f) ? along : (s16) (along + 0x8000), 0x900);
    o->oFaceAngleRoll = (s16) (0x300 * sins(t * 5 + 0x2000));
    o->oIntangibleTimer = 0;
    if (obj_check_if_collided_with_object(o, gMarioObject)) {
        sDucks++;
        play_sound(SOUND_MENU_COLLECT_SECRET + (sDucks << 16), gGlobalSoundSource);
        spawn_orange_number(sDucks, 0, 40, 0);
        prize = spawn_object(o, MODEL_YELLOW_COIN, bhvTemporaryYellowCoin); // straight into his hand: loot would roll behind the counter
        vec3f_to_object_pos(prize, gMarioState->pos);
        mnc_confetti(o, 20.0f, 10, 18.0f);
        if (sDucks == 5) {
            prize = spawn_object(o, MODEL_1UP, bhv1Up);
            prize->oPosX = gMarioState->pos[0];
            prize->oPosY = gMarioState->pos[1] + 30.0f;
            prize->oPosZ = gMarioState->pos[2];
            mnc_confetti(o, 60.0f, 26, 26.0f);
            play_puzzle_jingle();
        }
        obj_mark_for_deletion(o);
    }
}

// ---- the camp fire's flames: two pictures take turns, embers fly up ----
void bhv_mnc_campfire_loop(void) {
    struct Object *ember;
    f32 s = 1.0f + 0.05f * sins(o->oTimer * 0x1300);

    if ((o->oTimer % 4) == 0) {
        cur_obj_set_model(MODEL_MNC_FLAMES + ((o->oTimer / 4) & 1));
    }
    obj_scale_xyz(o, 2.0f - s, s + 0.04f * sins(o->oTimer * 0x2F00), 2.0f - s);
    if (o->oDistanceToMario < 3500.0f && (o->oTimer % 7) == 0) {
        ember = spawn_object(o, MODEL_MNC_CONFETTI + 1, bhvMncConfetti);
        ember->oPosY += 170.0f;
        ember->oMoveAngleYaw = random_u16();
        ember->oAngleVelPitch = 0x900;
        ember->oAngleVelYaw = 0x500;
        ember->oForwardVel = 5.0f * random_float();
        ember->oVelY = 20.0f + 12.0f * random_float();
        obj_scale(ember, 0.55f);
    }
}

// ---- act 2: searchlights sweep the sky over the big top. BB = 0 or 1 ----
void bhv_mnc_searchlight_loop(void) {
    s32 t = gAreaUpdateCounter * 0x70 + o->oBehParams2ndByte * 0x6000;

    o->oFaceAngleYaw = (s16) (t * 2);
    o->oFaceAnglePitch = (s16) (0x1100 + 0x700 * sins(t * 3));
}

// ---- act 4: an alarm lamp turns on the station's roof ----
void bhv_mnc_alarm_loop(void) {
    o->oFaceAngleYaw += 0xC00;
    if (o->oBehParams2ndByte == 0 && (o->oTimer % 45) == 0 && o->oDistanceToMario < 2600.0f) {
        cur_obj_play_sound_2(SOUND_GENERAL2_SWITCH_TICK_SLOW);
    }
}

// ---- the first look: over the gate at the whole park, then the camera sinks down to Mario. Any input ends it. ----
#define OPENING_STILL 70
#define OPENING_END 165

void bhv_mnc_opening_loop(void) {
    Vec3f eye, focus;
    f32 speed;

    if (absf(gMarioState->pos[0]) > 700.0f || gMarioState->pos[2] < 5600.0f || o->oTimer > OPENING_END || gPlayer1Controller->stickMag > 10.0f
        || gPlayer1Controller->buttonPressed != 0) {
        obj_mark_for_deletion(o);
        return;
    }
    if (o->oTimer < OPENING_STILL) {
        vec3f_set(eye, 0.0f, 1160.0f, 7420.0f);
        vec3f_set(focus, 0.0f, 1500.0f, 0.0f);
        hold_camera(eye, focus, (o->oTimer < 3) ? 1.0f : 0.3f);
    } else {
        speed = 0.02f + 0.0012f * (o->oTimer - OPENING_STILL);
        vec3f_set(eye, gMarioState->pos[0], gMarioState->pos[1] + 330.0f, gMarioState->pos[2] + 850.0f);
        vec3f_set(focus, gMarioState->pos[0], gMarioState->pos[1] + 160.0f, gMarioState->pos[2]);
        hold_camera(eye, focus, speed);
    }
}
