// Midnight Carnival's games: high striker, five balloons, brass ring; hoops and the show in the big top.
#include "levels/mnc/common.h"

// defined in src/game/behaviors/*.inc.c without a prototype
extern void spawn_default_star(f32 x, f32 y, f32 z);
extern void spawn_red_coin_cutscene_star(f32 x, f32 y, f32 z);
extern void spawn_orange_number(s8 behParam, s16 relX, s16 relY, s16 relZ);

/** Placed objects of a kind that somebody can touch: a hitbox we test ourselves. */
static struct ObjectHitbox sTouchHitbox = {
    /* interactType:      */ 0,
    /* downOffset:        */ 0,
    /* damageOrCoinValue: */ 0,
    /* health:            */ 0,
    /* numLootCoins:      */ 0,
    /* radius:            */ 0,
    /* height:            */ 0,
    /* hurtboxRadius:     */ 0,
    /* hurtboxHeight:     */ 0,
};

static s32 touched_by_mario(s16 radius, s16 height, s16 down) {
    sTouchHitbox.radius = radius;
    sTouchHitbox.height = height;
    sTouchHitbox.downOffset = down;
    obj_set_hitbox(o, &sTouchHitbox);
    return obj_check_if_collided_with_object(o, gMarioObject);
}

/** The scale of the secrets: 0 is the lowest note. */
static void play_note(s32 n) {
    play_sound(SOUND_MENU_COLLECT_SECRET + ((n > 7 ? 7 : n) << 16), gGlobalSoundSource);
}

// ---- high striker. The pad (AA = star index) makes the puck and the bell. The longer Mario's fall, the higher the puck. ----
#define PAD_TOP 46.0f
#define PUCK_LOW 200.0f   // above the striker's foot
#define PUCK_HIGH 1360.0f // the bell
#define PUCK_FULL 940.0f  // a fall that rings it: any jump from the top board
#define PUCK_GRAVITY 1.7f
#define oPadSquash oMncF0
#define oPadPuck OBJECT_FIELD_OBJ(0x1B)
#define oPadBell OBJECT_FIELD_OBJ(0x1C)
#define oPuckV oMncF0
#define oPuckAt oMncF1
#define oPuckTarget oMncF2
#define oPuckNote oMncS0
#define oBellSwing oMncF0
#define oBellRung oMncS0

static f32 sStrikerFoot[3]; // the striker's foot on the ground, set by the pad

void bhv_mnc_striker_pad_init(void) {
    f32 s = sins(o->oFaceAngleYaw), c = coss(o->oFaceAngleYaw);
    struct Object *obj;

    mnc_set_collision(MODEL_MNC_PAD);
    vec3f_set(sStrikerFoot, o->oPosX - 250.0f * s, o->oPosY - 22.0f, o->oPosZ - 250.0f * c);
    obj = spawn_object(o, MODEL_MNC_PUCK, bhvMncPuck);
    obj->oPosX = sStrikerFoot[0] + 44.0f * s;
    obj->oPosZ = sStrikerFoot[2] + 44.0f * c;
    obj->oPosY = sStrikerFoot[1] + PUCK_LOW;
    o->oPadPuck = obj;
    obj = spawn_object(o, MODEL_MNC_BELL, bhvMncBell);
    obj->oPosX = sStrikerFoot[0] + 90.0f * s;
    obj->oPosZ = sStrikerFoot[2] + 90.0f * c;
    obj->oPosY = sStrikerFoot[1] + PUCK_HIGH + 30.0f;
    obj->oBehParams = o->oBehParams;
    o->oPadBell = obj;
}

void bhv_mnc_striker_pad_loop(void) {
    struct Object *puck = o->oPadPuck;
    f32 fall, h;

    switch (o->oAction) {
        case 0:
            if (cur_obj_is_mario_ground_pounding_platform() && puck->oAction == 0) {
                fall = gMarioState->peakHeight - (o->oPosY + PAD_TOP);
                h = PUCK_LOW + (PUCK_HIGH - PUCK_LOW) * fall / PUCK_FULL;
                if (h >= PUCK_HIGH) {
                    h = PUCK_HIGH;
                } else if (h > PUCK_HIGH - 70.0f) { // so near, and yet
                    h = PUCK_HIGH - 70.0f;
                }
                puck->oPuckTarget = h;
                puck->oPuckV = sqrtf(2.0f * PUCK_GRAVITY * (h - PUCK_LOW)) + (h >= PUCK_HIGH ? 6.0f : 0.0f);
                puck->oPuckNote = 0;
                puck->oAction = 1;
                o->oPadSquash = 1.0f;
                o->oAction = 1;
                cur_obj_play_sound_2(SOUND_GENERAL_METAL_POUND);
                cur_obj_play_sound_2(SOUND_GENERAL_BOING2);
                spawn_mist_particles();
                cur_obj_shake_screen(SHAKE_POS_SMALL);
            }
            break;
        case 1:
            if (puck->oAction == 0 && gMarioState->action != ACT_GROUND_POUND_LAND) {
                o->oAction = 0;
            }
            break;
    }
    o->oPadSquash = o->oPadSquash * 0.86f;
    obj_scale_xyz(o, 1.0f + 0.10f * o->oPadSquash, 1.0f - 0.65f * o->oPadSquash * coss(o->oTimer * 0x1800), 1.0f + 0.10f * o->oPadSquash);
    load_object_collision_model();
}

/** Seen from the plaza, the whole height of the tower in the picture. */
static void striker_camera(f32 puckY) {
    Vec3f eye, focus;
    f32 s = sins(o->oFaceAngleYaw), c = coss(o->oFaceAngleYaw);

    vec3f_set(eye, sStrikerFoot[0] + 1500.0f * s + 720.0f * c, sStrikerFoot[1] + 420.0f, sStrikerFoot[2] + 1500.0f * c - 720.0f * s);
    vec3f_set(focus, sStrikerFoot[0], sStrikerFoot[1] + 330.0f + puckY * 0.55f, sStrikerFoot[2]);
    hold_camera(eye, focus, 0.22f);
}

void bhv_mnc_puck_loop(void) {
    struct Object *pad = o->parentObj;
    struct Object *bell = pad->oPadBell;
    s32 note;

    if (o->oAction == 0) {
        o->oPuckAt = PUCK_LOW;
        o->oFaceAngleYaw = pad->oFaceAngleYaw;
    } else {
        if (o->oAction == 1 || o->oTimer < 40) {
            striker_camera(o->oPuckAt);
        }
        o->oPuckAt += o->oPuckV;
        o->oPuckV -= PUCK_GRAVITY;
    }
    switch (o->oAction) {
        case 1: // up: a rising scale
            note = (s32) ((o->oPuckAt - PUCK_LOW) / 145.0f) + 1;
            if (note > o->oPuckNote) {
                o->oPuckNote = note;
                play_note(note - 1);
            }
            if (o->oPuckAt >= PUCK_HIGH && o->oPuckTarget >= PUCK_HIGH) {
                o->oPuckAt = PUCK_HIGH;
                o->oPuckV = 0.0f;
                bell->oAction = 1;
                o->oAction = 2;
            } else if (o->oPuckV <= 0.0f) {
                spawn_orange_number((s8) (1 + 8 * (o->oPuckAt - PUCK_LOW) / (PUCK_HIGH - PUCK_LOW)), 0, 60, 60);
                cur_obj_play_sound_2(o->oPuckTarget > 1000.0f ? SOUND_OBJ_BOO_LAUGH_LONG : SOUND_OBJ_BOO_LAUGH_SHORT);
                o->oAction = 2;
            }
            break;
        case 2: // down
            if (o->oPuckAt <= PUCK_LOW) {
                o->oPuckAt = PUCK_LOW;
                cur_obj_play_sound_2(SOUND_GENERAL_QUIET_POUND1);
                if (o->oPuckV < -14.0f) {
                    o->oPuckV *= -0.3f; // it bounces
                } else {
                    o->oAction = 0;
                }
            }
            break;
    }
    o->oPosY = sStrikerFoot[1] + o->oPuckAt;
}

void bhv_mnc_bell_loop(void) {
    struct Object *pad = o->parentObj;

    o->oFaceAngleYaw = pad->oFaceAngleYaw;
    if (o->oAction == 1) { // rung
        if (o->oTimer == 0) {
            gMncCheerUntil = gGlobalTimer + 130;
            o->oBellSwing = 1.0f;
            play_sound(SOUND_GENERAL_RACE_GUN_SHOT, o->header.gfx.cameraToObject);
            play_sound(SOUND_GENERAL_SHORT_STAR, gGlobalSoundSource);
            cur_obj_play_sound_2(SOUND_GENERAL_METAL_POUND);
            mnc_confetti(o, 0.0f, 36, 30.0f);
        }
        if (o->oTimer == 24) {
            if (o->oBellRung == 0) {
                spawn_default_star(pad->oPosX, pad->oPosY + 300.0f, pad->oPosZ);
            } else if (o->oBellRung == 1) {
                obj_spawn_loot_yellow_coins(pad, 5, 20.0f);
            }
            o->oBellRung++;
            o->oAction = 0;
        }
    }
    o->oBellSwing *= 0.97f;
    o->oFaceAngleRoll = (s16) (0x1800 * o->oBellSwing * sins(o->oMncS1));
    o->oMncS1 += 0x1C00;
}

// ---- five balloons. Balloon: BB = colour 0-4. Goal: AA = star index, the star appears where it stands. ----
static s32 sBalloonsPopped;

void bhv_mnc_balloon_loop(void) {
    s32 t = o->oTimer * 0x120 + o->oBehParams2ndByte * 0x3000;

    if (o->oAction == 0) {
        o->oAction = 1;
        cur_obj_set_model(MODEL_MNC_BALLOON + o->oBehParams2ndByte);
        obj_scale(o, 1.5f);
    }
    // it tugs at the wind
    o->oPosY = o->oHomeY + 26.0f * sins(t);
    o->oPosX = o->oHomeX + 18.0f * sins(t / 2);
    o->oPosZ = o->oHomeZ + 18.0f * coss(t / 2);
    o->oFaceAngleYaw += 0xC0;
    o->oFaceAngleRoll = (s16) (0x500 * sins(t / 2 + 0x4000));
    o->oFaceAnglePitch = (s16) (0x400 * sins(t));
    o->oIntangibleTimer = 0;
    if (touched_by_mario(95, 300, 180)) {
        sBalloonsPopped++;
        create_sound_spawner(SOUND_GENERAL_RACE_GUN_SHOT);
        play_note(sBalloonsPopped + 1);
        spawn_orange_number(sBalloonsPopped, 0, 0, 0);
        mnc_confetti(o, 0.0f, 24, 24.0f);
        spawn_mist_particles();
        obj_mark_for_deletion(o);
    }
}

void bhv_mnc_balloon_goal_loop(void) {
    struct Object *star;
    s32 left = count_objects_with_behavior(bhvMncBalloon);

    switch (o->oAction) {
        case 0:
            sBalloonsPopped = 5 - left;
            if (o->oTimer > 2) {
                if (left == 0) { // Mario comes back from the big top after he had popped them all
                    star = spawn_object(o, MODEL_STAR, bhvStar);
                    star->oBehParams = o->oBehParams;
                    obj_mark_for_deletion(o);
                } else {
                    o->oAction = 1;
                }
            }
            break;
        case 1:
            if (left == 0) {
                o->oAction = 2;
            }
            break;
        case 2:
            if (o->oTimer > 12) {
                spawn_red_coin_cutscene_star(o->oPosX, o->oPosY, o->oPosZ);
                spawn_mist_particles();
                obj_mark_for_deletion(o);
            }
            break;
    }
}

// ---- brass ring beside the carousel: whoever catches it from a horse's back gets a 1-up ----
void bhv_mnc_brass_ring_loop(void) {
    struct Object *prize;

    o->oFaceAngleRoll = (s16) (0x900 * sins(o->oTimer * 0x280));
    o->oIntangibleTimer = 0;
    if (touched_by_mario(80, 130, 65)) {
        prize = spawn_object(o, MODEL_1UP, bhv1Up);
        prize->oPosX = gMarioState->pos[0];
        prize->oPosY = gMarioState->pos[1];
        prize->oPosZ = gMarioState->pos[2];
        create_sound_spawner(SOUND_GENERAL_SHORT_STAR);
        mnc_confetti(o, 0.0f, 24, 22.0f);
        play_puzzle_jingle();
        obj_mark_for_deletion(o);
    }
}

// ---- hoops in the big top: jump through one for five coins, through both for a 1-up. The hoop looks along x. ----
#define HOOP_R 165.0f
#define oHoopSide oMncF0
#define oHoopDone oMncS0
#define oHoopSpin oMncF1
static s32 sHoops;

void bhv_mnc_hoop_loop(void) {
    f32 side = gMarioState->pos[0] - o->oPosX;
    f32 dy = gMarioState->pos[1] + 70.0f - o->oPosY;
    f32 dz = gMarioState->pos[2] - o->oPosZ;
    struct Object *prize;

    if (o->oAction == 0) {
        o->oAction = 1;
        o->oHoopSide = side;
        sHoops = 0;
    }
    if (o->oHoopSide * side < 0.0f && absf(side) < 90.0f && dy * dy + dz * dz < HOOP_R * HOOP_R && (gMarioState->action & ACT_FLAG_AIR)) {
        o->oHoopSpin = 0x1800;
        cur_obj_play_sound_2(SOUND_GENERAL_SWISH_AIR_2);
        if (!o->oHoopDone) {
            o->oHoopDone = TRUE;
            sHoops++;
            play_note(sHoops * 3);
            obj_spawn_loot_yellow_coins(o, 5, 20.0f);
            mnc_confetti(o, 0.0f, 18, 22.0f);
            if (sHoops == 2) {
                prize = spawn_object(o, MODEL_1UP, bhv1Up);
                prize->oPosY += 40.0f;
                play_puzzle_jingle();
            }
        }
    }
    o->oHoopSide = side;
    o->oHoopSpin *= 0.95f;
    o->oFaceAngleYaw += (s32) o->oHoopSpin;
    if (absf(o->oHoopSpin) < 0x200) { // comes to rest as it was placed
        o->oFaceAngleYaw = approach_s16_symmetric(o->oFaceAngleYaw, 0, 0x200);
    }
}

// ---- the show: waits until Mario steps into the ring, announces Big Boo (AA = star index) on the middle tub, music, confetti ----
#define TUB_Y 190.0f
#define TUB_Z -760.0f

static void show_camera(void) { // the great Boo stands right of the middle: on the left he would be behind his own words
    Vec3f eye, focus;

    vec3f_set(eye, 120.0f, 330.0f, 330.0f);
    vec3f_set(focus, -330.0f, 300.0f, TUB_Z);
    hold_camera(eye, focus, 0.18f);
}

/** For the first moments of the fight: over Mario's shoulder at the boss. */
static void fight_camera(struct Object *boo) {
    Vec3f eye, focus;
    s16 yaw = obj_angle_to_object(gMarioObject, boo);

    vec3f_set(eye, gMarioState->pos[0] - 750.0f * sins(yaw), gMarioState->pos[1] + 380.0f, gMarioState->pos[2] - 750.0f * coss(yaw));
    vec3f_set(focus, (gMarioState->pos[0] + boo->oPosX) / 2, gMarioState->pos[1] + 170.0f, (gMarioState->pos[2] + boo->oPosZ) / 2);
    hold_camera(eye, focus, 0.16f);
}

void bhv_mnc_ringmaster_loop(void) {
    struct Object *boo;
    f32 r = sqrtf(sqr(gMarioState->pos[0]) + sqr(gMarioState->pos[2]));

    switch (o->oAction) {
        case 0:
            gMncShowState = 0;
            if (r < 1080.0f && gMarioState->pos[1] < 300.0f) {
                o->oAction = 1;
                gMncShowState = 1;
                play_sound(SOUND_OBJ_BOO_LAUGH_LONG, gGlobalSoundSource);
            }
            break;
        case 1: // all lights on the middle tub
            show_camera();
            if (o->oTimer == 40) {
                boo = spawn_object(o, MODEL_BOO, bhvBalconyBigBoo);
                boo->oBehParams = o->oBehParams;
                spawn_mist_particles_with_sound(SOUND_OBJ_THWOMP);
                mnc_confetti(o, 80.0f, 30, 28.0f);
                cur_obj_shake_screen(SHAKE_POS_SMALL);
            }
            if (o->oTimer > 60) {
                o->oAction = 2;
            }
            break;
        case 2:
            show_camera();
            if (cur_obj_update_dialog(MARIO_DIALOG_LOOK_FRONT, DIALOG_FLAG_TEXT_DEFAULT, DIALOG_227, 0)) {
                play_music(SEQ_PLAYER_LEVEL, SEQUENCE_ARGS(4, SEQ_EVENT_BOSS), 0);
                gMncShowState = 2;
                boo = mnc_find(bhvBalconyBigBoo);
                if (boo != NULL) { // he goes 1500 from home: from the middle that's the whole ring
                    boo->oHomeX = 0.0f;
                    boo->oHomeY = 40.0f;
                    boo->oHomeZ = 0.0f;
                }
                o->oAction = 3;
            }
            break;
        case 3:
            boo = mnc_find(bhvBalconyBigBoo);
            if (boo != NULL && o->oTimer < 32) {
                fight_camera(boo);
            }
            if (boo == NULL || boo->oAction == 4) {
                gMncShowState = 3;
                stop_background_music(SEQUENCE_ARGS(4, SEQ_EVENT_BOSS));
                mnc_confetti(o, 200.0f, 45, 40.0f);
                o->oAction = 4;
            }
            break;
    }
}
