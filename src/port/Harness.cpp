// Scripted test harness: boots straight into a level, drives Mario, places the camera, takes
// screenshots and dumps state, so levels can be checked without a person at the controls.
// Only active when SM64_HARNESS names a script. The language is described in tools/harness/README.md.
#include <libultraship.h>
#include <fast/interpreter.h>
#include <fast/Fast3dWindow.h>
#include <ship/window/Window.h>
#include <SDL2/SDL.h>

#include <algorithm>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <deque>
#include <fstream>
#include <map>
#include <mutex>
#include <sstream>
#include <string>
#include <vector>
#ifndef _WIN32
#include <dlfcn.h>
#include <unistd.h>
#endif
#ifdef __APPLE__
#include <objc/message.h>
#include <objc/runtime.h>
#endif

#include "port/Engine.h"
#include "port/Harness.h"
#include "port/ShipCompat.h"

extern "C" {
#include "sm64.h"
#include "course_table.h"
#include "level_table.h"
#include "audio/internal.h"
#include "audio/load.h"
#include "engine/math_util.h"
#include "engine/surface_collision.h"
#include "engine/surface_load.h"
#include "game/area.h"
#include "game/camera.h"
#include "game/game_init.h"
#include "game/ingame_menu.h"
#include "game/interaction.h"
#include "game/level_update.h"
#include "game/mario.h"
#include "game/object_helpers.h"
#include "game/object_list_processor.h"
#include "game/save_file.h"
#include "object_constants.h"
#include "object_fields.h"

extern s16 gCurrSaveFileNum;
extern s16 sCurrPlayMode;
void initiate_warp(s16 destLevel, s16 destArea, s16 destWarpNode, s32 arg3);
extern struct WarpDest sWarpDest;
void level_set_transition(s16 length, void (*updateFunction)(s16*));
void set_play_mode(s16 playMode);
}

namespace {

struct Command {
    int line;
    std::vector<std::string> args;
};

bool sActive = false;
std::deque<Command> sCommands;
int sBootLevel = 0;
int sBootAct = 1;
bool sActSelect = false;
bool sFast = false;
bool sGod = false;
bool sHudOff = false;
int sWait = 0;
int sFailures = 0;
bool sInLevel = false;

// Input
u16 sHeldButtons = 0;
struct TimedButton {
    u16 mask;
    int frames;
};
std::vector<TimedButton> sTimed;
int sStickX = 0, sStickY = 0;
enum class Aim { None, Yaw, Point, Object, Land, Swim } sAim = Aim::None;
float sAimMag = 1.0f;
s16 sAimYaw = 0;
float sAimX = 0, sAimZ = 0;
float sAimY = 0; // Swim
std::string sAimWho;
int sAimIndex = 0;

// Camera
bool sCamOn = false;
Vec3f sCamPos, sCamFocus;

// Screenshots
std::string sShotPath;
int sShotStage = 0;
std::vector<uint16_t> sShotPixels;

// Sound, filled in by the audio thread
std::mutex sAudioMutex;
struct {
    int maxNotes, dropped, loops;
    u8* lastPc;
    u8 lastSeq;
} sHeard;
bool sRecording = false;
std::string sRecordPath;
std::vector<s16> sRecorded;

void WriteRecording() {
    std::lock_guard<std::mutex> lock(sAudioMutex);
    if (!sRecording) {
        return;
    }
    sRecording = false;
    FILE* out = fopen(sRecordPath.c_str(), "wb");
    if (out == nullptr) {
        printf("RECORD failed to open %s\n", sRecordPath.c_str());
        return;
    }
    const uint32_t bytes = (uint32_t)(sRecorded.size() * sizeof(s16));
    const uint32_t riff = bytes + 36, format = 16, rate = 32000, byteRate = rate * 4;
    const uint16_t pcm = 1, channels = 2, align = 4, bits = 16;
    const std::pair<const void*, size_t> parts[] = {
        { "RIFF", 4 },     { &riff, 4 },     { "WAVEfmt ", 8 }, { &format, 4 }, { &pcm, 2 },  { &channels, 2 },
        { &rate, 4 },      { &byteRate, 4 }, { &align, 2 },     { &bits, 2 },   { "data", 4 }, { &bytes, 4 },
        { sRecorded.data(), bytes },
    };
    for (const auto& part : parts) {
        fwrite(part.first, 1, part.second, out);
    }
    fclose(out);
    printf("RECORD %s %.1f s\n", sRecordPath.c_str(), sRecorded.size() / 64000.0);
    fflush(stdout);
    sRecorded.clear();
}

// Tracing
int sTraceEvery = 0;
int sFrame = 0;
int sBlockFrames = 0;

const std::map<std::string, u16> kButtons = {
    { "A", A_BUTTON },     { "B", B_BUTTON },     { "Z", Z_TRIG },       { "START", START_BUTTON },
    { "L", L_TRIG },       { "R", R_TRIG },       { "CU", U_CBUTTONS },  { "CD", D_CBUTTONS },
    { "CL", L_CBUTTONS },  { "CR", R_CBUTTONS },  { "DU", U_JPAD },      { "DD", D_JPAD },
    { "DL", L_JPAD },      { "DR", R_JPAD },
};

void Out(const char* fmt, ...) {
    va_list va;
    va_start(va, fmt);
    vprintf(fmt, va);
    va_end(va);
    fflush(stdout);
}

float F(const Command& c, size_t i, float fallback = 0) {
    return i < c.args.size() ? strtof(c.args[i].c_str(), nullptr) : fallback;
}
int I(const Command& c, size_t i, int fallback = 0) {
    return i < c.args.size() ? (int)strtol(c.args[i].c_str(), nullptr, 0) : fallback;
}
std::string S(const Command& c, size_t i, const char* fallback = "") {
    return i < c.args.size() ? c.args[i] : fallback;
}

s16 DegToYaw(float deg) {
    return (s16)(int)(deg * 65536.0f / 360.0f);
}
float YawToDeg(s16 yaw) {
    return yaw * 360.0f / 65536.0f;
}

std::string SymbolName(const void* ptr) {
#ifndef _WIN32
    Dl_info info;
    if (ptr != nullptr && dladdr(ptr, &info) != 0 && info.dli_sname != nullptr) {
        std::string name = info.dli_sname;
        return name[0] == '_' ? name.substr(1) : name;
    }
#endif
    char text[32];
    snprintf(text, sizeof(text), "%p", ptr);
    return text;
}

int LevelByName(const std::string& name) {
#define STUB_LEVEL(_0, levelenum, ...) \
    if (name == #levelenum)            \
        return levelenum;
#define DEFINE_LEVEL(_0, levelenum, _2, folder, ...) \
    if (name == #levelenum || name == #folder)       \
        return levelenum;
#include "levels/level_defines.h"
#undef STUB_LEVEL
#undef DEFINE_LEVEL
    return (int)strtol(name.c_str(), nullptr, 0);
}

/** Without `boot`, the game starts at the title screen as always, and a file picked there counts as well. */
bool Started() {
    return sInLevel || sBootLevel == 0;
}

bool Playing() {
    return Started() && gCurrentArea != nullptr && gMarioState != nullptr && gMarioState->marioObj != nullptr &&
           gMarioState->action != ACT_UNINITIALIZED;
}

void PrintState(const char* tag) {
    if (!Playing()) {
        Out("%s frame=%d not in a level\n", tag, sFrame);
        return;
    }
    MarioState* m = gMarioState;
    const int course = gCurrCourseNum;
    const u32 stars = course > 0 ? save_file_get_star_flags(gCurrSaveFileNum - 1, COURSE_NUM_TO_INDEX(course)) : 0;
    Out("%s frame=%d level=%d area=%d course=%d act=%d pos=(%.0f,%.0f,%.0f) vel=(%.1f,%.1f,%.1f) fvel=%.1f yaw=%.0f "
        "action=0x%08X floorY=%.0f floorType=0x%02X room=%d ceil=%.0f water=%d hp=0x%03X coins=%d lives=%d stars=%d "
        "courseStars=0x%02X timer=%d cam=(%.0f,%.0f,%.0f) camMode=%d playMode=%d\n",
        tag, sFrame, gCurrLevelNum, gCurrAreaIndex, course, gCurrActNum, m->pos[0], m->pos[1], m->pos[2], m->vel[0],
        m->vel[1], m->vel[2], m->forwardVel, YawToDeg(m->faceAngle[1]), m->action, m->floorHeight,
        m->floor != nullptr ? (u16)m->floor->type : 0xFFFF, gMarioCurrentRoom, m->ceilHeight, m->waterLevel,
        (u16)m->health, m->numCoins, m->numLives, m->numStars, stars, m->actionTimer, gLakituState.curPos[0],
        gLakituState.curPos[1], gLakituState.curPos[2], m->area != nullptr && m->area->camera != nullptr ? m->area->camera->mode : -1,
        sCurrPlayMode);
}

void Fail(const Command& c, const char* fmt, ...) {
    char text[512];
    va_list va;
    va_start(va, fmt);
    vsnprintf(text, sizeof(text), fmt, va);
    va_end(va);
    sFailures++;
    Out("FAIL line %d: %s\n", c.line, text);
}

void PrintObjects(const std::string& filter) {
    int total = 0;
    for (int i = 0; i < OBJECT_POOL_CAPACITY; i++) {
        Object* o = &gObjectPool[i];
        if (!(o->activeFlags & ACTIVE_FLAG_ACTIVE)) {
            continue;
        }
        total++;
        const std::string name = SymbolName(o->behavior);
        if (!filter.empty() && name.find(filter) == std::string::npos) {
            continue;
        }
        Out("OBJ %-32s pos=(%.0f,%.0f,%.0f) yaw=%.0f params=0x%08X action=%d dist=%.0f floorY=%.0f room=%d flags=0x%X\n",
            name.c_str(), o->oPosX, o->oPosY, o->oPosZ, YawToDeg((s16)o->oFaceAngleYaw), o->oBehParams, o->oAction,
            o->oDistanceToMario, o->oFloorHeight, o->oRoom, (u16)o->activeFlags);
    }
    Out("OBJECTS active=%d capacity=%d\n", total, OBJECT_POOL_CAPACITY);
}

Object* FindObject(const std::string& filter, int index) {
    for (int i = 0; i < OBJECT_POOL_CAPACITY; i++) {
        Object* o = &gObjectPool[i];
        if ((o->activeFlags & ACTIVE_FLAG_ACTIVE) && SymbolName(o->behavior).find(filter) != std::string::npos &&
            index-- == 0) {
            return o;
        }
    }
    return nullptr;
}

void Teleport(float x, float y, float z) {
    MarioState* m = gMarioState;
    m->pos[0] = x;
    m->pos[1] = y;
    m->pos[2] = z;
    vec3f_copy(m->marioObj->header.gfx.pos, m->pos);
    m->vel[0] = m->vel[1] = m->vel[2] = 0;
    m->forwardVel = 0;
    m->peakHeight = y;
    m->marioObj->oPosX = x;
    m->marioObj->oPosY = y;
    m->marioObj->oPosZ = z;
    m->floorHeight = find_floor(x, y, z, &m->floor);
    if (m->floor != nullptr) {
        gMarioCurrentRoom = m->floor->room;
        set_mario_action(m, y > m->floorHeight + 100 ? ACT_FREEFALL : ACT_IDLE, 0);
    }
    if (m->area != nullptr && m->area->camera != nullptr) {
        reset_camera(m->area->camera);
    }
}

bool Compare(float value, const std::string& op, float target) {
    if (op == ">") return value > target;
    if (op == "<") return value < target;
    if (op == ">=") return value >= target;
    if (op == "<=") return value <= target;
    if (op == "==") return value == target;
    if (op == "!=") return value != target;
    return false;
}

bool Grounded() {
    return !(gMarioState->action & ACT_FLAG_AIR) && gMarioState->pos[1] <= gMarioState->floorHeight + 5.0f;
}

// Values usable in `until` and `expect`.
bool Value(const std::string& name, float* out) {
    MarioState* m = gMarioState;
    if (name == "x") *out = m->pos[0];
    else if (name == "y") *out = m->pos[1];
    else if (name == "z") *out = m->pos[2];
    else if (name == "vy") *out = m->vel[1];
    else if (name == "fvel") *out = m->forwardVel;
    else if (name == "yaw") *out = m->faceAngle[1] * 180.0f / 32768.0f;
    else if (name == "floory") *out = m->floorHeight;
    else if (name == "ceil") *out = m->ceilHeight;
    else if (name == "hp") *out = (float)(m->health >> 8);
    else if (name == "coins") *out = m->numCoins;
    else if (name == "stars") *out = m->numStars;
    else if (name == "lives") *out = m->numLives;
    else if (name == "level") *out = gCurrLevelNum;
    else if (name == "area") *out = gCurrAreaIndex;
    else if (name == "act") *out = gCurrActNum;
    else if (name == "room") *out = gMarioCurrentRoom;
    else if (name == "grounded") *out = Grounded();
    else if (name == "action") *out = (float)(m->action & 0x1FF);
    else if (name == "redcoins") *out = gRedCoinsCollected;
    else if (name == "music") *out = gSequencePlayers[0].enabled ? gSequencePlayers[0].seqId : 0;
    else if (name == "loops") *out = sHeard.loops;
    else if (name == "dropped") *out = sHeard.dropped;
    else if (name == "camx") *out = gLakituState.pos[0];
    else if (name == "camy") *out = gLakituState.pos[1];
    else if (name == "camz") *out = gLakituState.pos[2];
    else if (name == "cammode") *out = gCamera != nullptr ? gCamera->mode : 0;
    else if (name.size() == 5 && name.compare(0, 4, "star") == 0 && name[4] >= '0' && name[4] <= '6') { // star0..star6: is it collected?
        const u32 stars =
            gCurrCourseNum > 0 ? save_file_get_star_flags(gCurrSaveFileNum - 1, COURSE_NUM_TO_INDEX(gCurrCourseNum)) : 0;
        *out = (float)((stars >> (name[4] - '0')) & 1);
    }
    else if (name == "coursestars") {
        const u32 stars =
            gCurrCourseNum > 0 ? save_file_get_star_flags(gCurrSaveFileNum - 1, COURSE_NUM_TO_INDEX(gCurrCourseNum)) : 0;
        *out = (float)__builtin_popcount(stars & 0x7F);
    } else if (name.find(':') != std::string::npos) {
        // <behavior>:<index>:<x|y|z|dist|action|timer> of an object, <behavior>:count
        const size_t a = name.find(':'), b = name.find(':', a + 1);
        const std::string who = name.substr(0, a), what = name.substr((b == std::string::npos ? a : b) + 1);
        if (what == "count") {
            int n = 0;
            while (FindObject(who, n) != nullptr) n++;
            *out = (float)n;
            return true;
        }
        Object* o = FindObject(who, atoi(name.c_str() + a + 1));
        if (what == "x") *out = o != nullptr ? o->oPosX : NAN;
        else if (what == "y") *out = o != nullptr ? o->oPosY : NAN;
        else if (what == "z") *out = o != nullptr ? o->oPosZ : NAN;
        else if (what == "dist") *out = o != nullptr ? o->oDistanceToMario : NAN;
        else if (what == "action") *out = o != nullptr ? (float)o->oAction : NAN;
        else if (what == "timer") *out = o != nullptr ? (float)o->oTimer : NAN;
        else return false;
    } else return false;
    return true;
}

// Runs one command. Returns true when it's finished, false to be called again next frame.
bool Run(const Command& c) {
    const std::string& op = c.args[0];
    MarioState* m = gMarioState;
    const bool first = sBlockFrames == 0;

    if (op == "wait") {
        return ++sWait > I(c, 1, 1) ? (sWait = 0, true) : false;
    } else if (op == "echo") {
        std::string text;
        for (size_t i = 1; i < c.args.size(); i++) text += c.args[i] + " ";
        Out("ECHO %s\n", text.c_str());
    } else if (op == "exit") {
        WriteRecording();
        Out("HARNESS done frames=%d failures=%d\n", sFrame, sFailures);
        fflush(stdout);
        _exit(sFailures > 0 ? 3 : 0);
    } else if (op == "warp") {
        if (first) {
            const int level = LevelByName(S(c, 1));
            const int act = I(c, 4, 0);
            if (act > 0) {
                gCurrActNum = act;
                sBootAct = act;
            }
            // Force a change of level even when it's the current one, so `act` takes effect.
            initiate_warp(level, I(c, 2, 1), I(c, 3, 0x0A), 0);
            sWarpDest.type = 1; // WARP_TYPE_CHANGE_LEVEL
            level_set_transition(2, nullptr);
            set_play_mode(4); // PLAY_MODE_CHANGE_LEVEL
            return false;
        }
        // Wait until the warp is done and Mario can act.
        if (sBlockFrames > 20 && Playing() && gCurrLevelNum == LevelByName(S(c, 1)) && sCurrPlayMode == 0) {
            return true;
        }
        // The star select screen stays open: the script picks the star itself, then waits for the level.
        if (sActSelect && sBlockFrames > 120) {
            return true;
        }
        if (sBlockFrames > 600) {
            Fail(c, "warp timed out");
            return true;
        }
        return false;
    } else if (op == "tp") {
        Teleport(F(c, 1), F(c, 2), F(c, 3));
        if (c.args.size() > 4) {
            m->faceAngle[1] = DegToYaw(F(c, 4));
        }
    } else if (op == "hp") {
        // hp <0-8>: wedges of health; with 0 he dies as soon as he stands
        m->health = (s16)(I(c, 1, 8) * 0x100 + (I(c, 1, 8) > 0 ? 0x80 : 0xFF));
    } else if (op == "face") {
        m->faceAngle[1] = DegToYaw(F(c, 1));
    } else if (op == "tpobj") {
        // tpobj <behavior> [index] [dx dy dz]
        Object* o = FindObject(S(c, 1), I(c, 2, 0));
        if (o == nullptr) {
            Fail(c, "no object %s #%d", S(c, 1).c_str(), I(c, 2, 0));
        } else {
            Teleport(o->oPosX + F(c, 3), o->oPosY + F(c, 4), o->oPosZ + F(c, 5));
        }
    } else if (op == "objaction") {
        // objaction <behavior> <index> <action>
        Object* o = FindObject(S(c, 1), I(c, 2, 0));
        if (o == nullptr) {
            Fail(c, "no object %s #%d", S(c, 1).c_str(), I(c, 2, 0));
        } else {
            o->oAction = I(c, 3, 0);
        }
    } else if (op == "vel") {
        m->forwardVel = F(c, 1);
        if (c.args.size() > 2) m->vel[1] = F(c, 2);
    } else if (op == "action") {
        set_mario_action(m, (u32)strtoul(S(c, 1).c_str(), nullptr, 0), (u32)I(c, 2, 0));
    } else if (op == "cap") {
        // cap wing|metal|vanish [frames]
        const std::string kind = S(c, 1);
        m->flags |= kind == "wing" ? MARIO_WING_CAP : kind == "metal" ? MARIO_METAL_CAP : MARIO_VANISH_CAP;
        m->flags |= MARIO_CAP_ON_HEAD;
        m->capTimer = (u16)I(c, 2, 1800);
    } else if (op == "stick") {
        sAim = Aim::None;
        sStickX = I(c, 1);
        sStickY = I(c, 2);
    } else if (op == "dir") {
        // dir <yaw degrees> [magnitude 0..1]: run in a world direction (0 = +z, 90 = +x)
        sAim = Aim::Yaw;
        sAimYaw = DegToYaw(F(c, 1));
        sAimMag = F(c, 2, 1.0f);
    } else if (op == "aim") {
        // aim <x> <z> [magnitude]: keep running towards a point
        sAim = Aim::Point;
        sAimX = F(c, 1);
        sAimZ = F(c, 2);
        sAimMag = F(c, 3, 1.0f);
    } else if (op == "aimobj") {
        // aimobj <behavior> [index] [magnitude]: keep running towards an object
        sAim = Aim::Object;
        sAimWho = S(c, 1);
        sAimIndex = I(c, 2, 0);
        sAimMag = F(c, 3, 1.0f);
    } else if (op == "landon") {
        // landon <behavior> [index]: steer like someone who wants to come down on an object, braking in time
        sAim = Aim::Land;
        sAimWho = S(c, 1);
        sAimIndex = I(c, 2, 0);
    } else if (op == "stop") {
        sAim = Aim::None;
        sStickX = sStickY = 0;
        sHeldButtons = 0;
        sTimed.clear();
    } else if (op == "goto") {
        // goto <x> <z> [radius] [timeout] [magnitude]
        sAim = Aim::Point;
        sAimX = F(c, 1);
        sAimZ = F(c, 2);
        sAimMag = F(c, 5, 1.0f);
        const float dx = m->pos[0] - sAimX, dz = m->pos[2] - sAimZ;
        if (sqrtf(dx * dx + dz * dz) < F(c, 3, 80.0f)) {
            sAim = Aim::None;
            sStickX = sStickY = 0;
            return true;
        }
        if (sBlockFrames > I(c, 4, 300)) {
            sAim = Aim::None;
            sStickX = sStickY = 0;
            Fail(c, "goto (%.0f,%.0f) timed out at (%.0f,%.0f,%.0f)", sAimX, sAimZ, m->pos[0], m->pos[1], m->pos[2]);
            return true;
        }
        return false;
    } else if (op == "swim") {
        // swim <x> <z> [y] [radius] [timeout]: the same in water, with strokes. Swimming takes the stick as it is, not relative to the camera.
        sAim = Aim::Swim;
        sAimX = F(c, 1);
        sAimZ = F(c, 2);
        sAimY = F(c, 3, m->waterLevel - 80.0f);
        sAimMag = 1.0f;
        const float dx = m->pos[0] - sAimX, dz = m->pos[2] - sAimZ;
        const bool there = sqrtf(dx * dx + dz * dz) < F(c, 4, 120.0f);
        if (there || sBlockFrames > I(c, 5, 300)) {
            sAim = Aim::None;
            sStickX = sStickY = 0;
            if (!there) {
                Fail(c, "swim (%.0f,%.0f) timed out at (%.0f,%.0f,%.0f)", sAimX, sAimZ, m->pos[0], m->pos[1], m->pos[2]);
            }
            return true;
        }
        if (sBlockFrames % 17 == 0 && (m->action & ACT_GROUP_MASK) == ACT_GROUP_SUBMERGED) {
            sTimed.push_back({ A_BUTTON, 3 });
        }
        return false;
    } else if (op == "press") {
        // press <button> [frames]: doesn't block
        auto it = kButtons.find(S(c, 1));
        if (it == kButtons.end()) {
            Fail(c, "unknown button %s", S(c, 1).c_str());
        } else {
            sTimed.push_back({ it->second, I(c, 2, 2) });
        }
    } else if (op == "hold" || op == "release") {
        auto it = kButtons.find(S(c, 1));
        if (it != kButtons.end()) {
            if (op == "hold") sHeldButtons |= it->second;
            else sHeldButtons &= ~it->second;
        }
    } else if (op == "until" || op == "expect") {
        // until <value> <op> <number> [timeout] | until near <x> <y> <z> <radius> [timeout]
        bool ok = false;
        int timeout;
        if (S(c, 1) == "near") {
            const float dx = m->pos[0] - F(c, 2), dy = m->pos[1] - F(c, 3), dz = m->pos[2] - F(c, 4);
            ok = sqrtf(dx * dx + dy * dy + dz * dz) < F(c, 5, 100);
            timeout = I(c, 6, 300);
        } else if (S(c, 1) == "obj") {
            // until obj <behavior> <index> near <x> <y> <z> <radius> [timeout] | ... yaw <degrees> <tolerance> [timeout]
            // until obj <behavior> <index> exists|gone [timeout]
            // With `any` as the index every object of that behavior is looked at: which one has which index depends on what ran before
            const bool any = S(c, 3) == "any";
            const std::string what = S(c, 4);
            if (what == "exists" || what == "gone") {
                ok = (FindObject(S(c, 2), any ? 0 : I(c, 3, 0)) != nullptr) == (what == "exists");
            } else {
                for (int i = any ? 0 : I(c, 3, 0); !ok; i++) {
                    Object* o = FindObject(S(c, 2), i);
                    if (o == nullptr) break;
                    if (what == "near") {
                        const float dx = o->oPosX - F(c, 5), dy = o->oPosY - F(c, 6), dz = o->oPosZ - F(c, 7);
                        ok = sqrtf(dx * dx + dy * dy + dz * dz) < F(c, 8, 100);
                    } else {
                        ok = fabsf(remainderf(o->oFaceAngleYaw * 360.0f / 65536.0f - F(c, 5), 360.0f)) < F(c, 6, 3);
                    }
                    if (!any) break;
                }
            }
            timeout = I(c, what == "near" ? 9 : what == "yaw" ? 7 : 5, 300);
        } else {
            float value = 0;
            if (!Value(S(c, 1), &value)) {
                Fail(c, "unknown value %s", S(c, 1).c_str());
                return true;
            }
            ok = Compare(value, S(c, 2), F(c, 3));
            timeout = I(c, 4, 300);
        }
        if (ok) {
            if (op == "expect") Out("PASS line %d\n", c.line);
            return true;
        }
        if (op == "expect" || sBlockFrames > timeout) {
            std::string text;
            for (auto& a : c.args) text += a + " ";
            Fail(c, "%s", text.c_str());
            PrintState("  at");
            return true;
        }
        return false;
    } else if (op == "cam") {
        if (S(c, 1) == "off") {
            sCamOn = false;
        } else {
            sCamOn = true;
            vec3f_set(sCamPos, F(c, 1), F(c, 2), F(c, 3));
            vec3f_set(sCamFocus, F(c, 4), F(c, 5), F(c, 6));
        }
    } else if (op == "shot") {
        if (first) {
            sShotPath = S(c, 1, "shot.raw");
            sShotStage = 1;
            return false;
        }
        return sShotStage == 0;
    } else if (op == "state") {
        PrintState("STATE");
    } else if (op == "objects") {
        PrintObjects(S(c, 1));
    } else if (op == "trace") {
        sTraceEvery = I(c, 1, 0);
    } else if (op == "floor") {
        Surface* floor = nullptr;
        const float y = find_floor(F(c, 1), F(c, 2), F(c, 3), &floor);
        if (floor == nullptr) {
            Out("FLOOR (%.0f,%.0f,%.0f) none\n", F(c, 1), F(c, 2), F(c, 3));
        } else {
            Out("FLOOR (%.0f,%.0f,%.0f) y=%.0f type=0x%02X normal=(%.2f,%.2f,%.2f) room=%d object=%s\n", F(c, 1), F(c, 2),
                F(c, 3), y, (u16)floor->type, floor->normal.x, floor->normal.y, floor->normal.z, floor->room,
                floor->object != nullptr ? SymbolName(floor->object->behavior).c_str() : "-");
        }
    } else if (op == "stars") {
        // stars <count>: gives the save file that many stars, from course 1 up
        int count = I(c, 1);
        for (int course = 1; course <= COURSE_STAGES_MAX; course++) {
            const int n = count > 7 ? 7 : count;
            save_file_set_star_flags(gCurrSaveFileNum - 1, COURSE_NUM_TO_INDEX(course), (1 << n) - 1);
            count -= n;
        }
        m->numStars = m->prevNumStarsForDialog =
            save_file_get_total_star_count(gCurrSaveFileNum - 1, COURSE_MIN - 1, COURSE_MAX - 1);
        gHudDisplay.stars = m->numStars;
    } else if (op == "flags") {
        save_file_set_flags((u32)strtoul(S(c, 1).c_str(), nullptr, 0));
    } else if (op == "actselect") {
        sActSelect = S(c, 1) == "on";
    } else if (op == "fast") {
        sFast = S(c, 1) != "off";
    } else if (op == "god") {
        sGod = S(c, 1) != "off";
    } else if (op == "coins") {
        m->numCoins = I(c, 1);
        gHudDisplay.coins = m->numCoins;
    } else if (op == "cvar") {
        CVarSetInteger(S(c, 1).c_str(), I(c, 2));
    } else if (op == "hud") {
        sHudOff = S(c, 1) == "off";
    } else if (op == "star") {
        // star <index 0..6>: marks a star of the current course as collected
        save_file_set_star_flags(gCurrSaveFileNum - 1, COURSE_NUM_TO_INDEX(gCurrCourseNum), 1 << I(c, 1));
    } else if (op == "music") {
        int notes = 0;
        for (int i = 0; i < gMaxSimultaneousNotes; i++) {
            notes += gNotes[i].enabled;
        }
        std::lock_guard<std::mutex> lock(sAudioMutex);
        Out("MUSIC playing=%d seq=0x%02X tempo=%d notes=%d max=%d dropped=%d loops=%d\n", gSequencePlayers[0].enabled,
            gSequencePlayers[0].seqId, gSequencePlayers[0].tempo / 48, notes, sHeard.maxNotes, sHeard.dropped,
            sHeard.loops);
        sHeard.maxNotes = sHeard.dropped = sHeard.loops = 0;
    } else if (op == "record") {
        WriteRecording();
        if (S(c, 1) != "off") {
            std::lock_guard<std::mutex> lock(sAudioMutex);
            sRecordPath = S(c, 1, "sound.wav");
            sRecording = true;
        }
    } else if (op == "surfaces") {
        Out("SURFACES static=%d nodes=%d\n", gNumStaticSurfaces, gNumStaticSurfaceNodes);
    } else {
        Fail(c, "unknown command %s", op.c_str());
    }
    return true;
}

void Tick() {
    sFrame++;
    if (sGod && Playing()) {
        gMarioState->health = 0x880;
        gMarioState->numLives = 99;
    }
    if (sTraceEvery > 0 && sFrame % sTraceEvery == 0) {
        PrintState("TRACE");
    }
    // Commands wait for the level to start; ones that aren't about Mario run in between.
    int guard = 0;
    while (!sCommands.empty() && guard++ < 1000) {
        if (!Playing()) {
            if (Started() && sBlockFrames > 0) {
                sBlockFrames++;
            }
            const std::string& op = sCommands.front().args[0];
            if (op == "warp" && sActSelect && sBlockFrames > 0) { // waiting for the star select screen
                if (++sBlockFrames > 120) {
                    sBlockFrames = 0;
                    sCommands.pop_front();
                }
                return;
            }
            if (op != "wait" && op != "shot" && op != "echo" && op != "fast" && op != "exit" && op != "press" &&
                op != "stick" && op != "stop" && op != "cam" && op != "actselect" && op != "hud" && op != "record") {
                return;
            }
            if (!sInLevel && sBootLevel != 0) {
                return;
            }
        }
        if (!Run(sCommands.front())) {
            sBlockFrames++;
            return;
        }
        sBlockFrames = 0;
        sCommands.pop_front();
    }
    if (sCommands.empty()) {
        Run({ 0, { "exit" } });
    }
}

#ifdef __APPLE__
unsigned long AlwaysVisible(id, SEL) {
    return 2; // NSWindowOcclusionStateVisible
}

// Keep the window out of the way: transparent, click-through and never reported as covered, because the renderer
// stops drawing covered windows.
void HideWindow() {
    Class window = objc_getClass("NSWindow");
    Method method = class_getInstanceMethod(window, sel_registerName("occlusionState"));
    if (method != nullptr) {
        method_setImplementation(method, (IMP)AlwaysVisible);
    }
    id app = ((id(*)(Class, SEL))objc_msgSend)(objc_getClass("NSApplication"), sel_registerName("sharedApplication"));
    id windows = ((id(*)(id, SEL))objc_msgSend)(app, sel_registerName("windows"));
    const unsigned long count = ((unsigned long(*)(id, SEL))objc_msgSend)(windows, sel_registerName("count"));
    for (unsigned long i = 0; i < count; i++) {
        id w = ((id(*)(id, SEL, unsigned long))objc_msgSend)(windows, sel_registerName("objectAtIndex:"), i);
        ((void (*)(id, SEL, double))objc_msgSend)(w, sel_registerName("setAlphaValue:"), 0.0);
        ((void (*)(id, SEL, signed char))objc_msgSend)(w, sel_registerName("setIgnoresMouseEvents:"), 1);
    }
}
#endif

} // namespace

void Harness_Init() {
    const char* path = getenv("SM64_HARNESS");
    if (path == nullptr || path[0] == '\0') {
        return;
    }
    std::ifstream file(path);
    if (!file) {
        fprintf(stderr, "SM64_HARNESS: can't read %s\n", path);
        _exit(2);
    }
    std::string text;
    for (int line = 1; std::getline(file, text); line++) {
        std::istringstream words(text.substr(0, text.find('#')));
        Command command{ line, {} };
        for (std::string word; words >> word;) {
            command.args.push_back(word);
        }
        if (command.args.empty()) {
            continue;
        }
        if ((command.args[0] == "boot" || command.args[0] == "warp") && LevelByName(S(command, 1)) <= 0) {
            fprintf(stderr, "SM64_HARNESS: line %d: there is no level \"%s\"\n", line, S(command, 1).c_str());
            _exit(2);
        }
        if (command.args[0] == "boot") {
            sBootLevel = LevelByName(S(command, 1));
            sBootAct = I(command, 2, 1);
            continue;
        }
        sCommands.push_back(command);
    }
    sActive = true;
#ifdef __APPLE__
    if (getenv("SM64_HARNESS_SHOW") == nullptr) {
        HideWindow();
    }
#endif
}

bool Harness_SkipRender() {
    if (!sActive) {
        return false;
    }
    if (sShotStage > 0) {
        return false;
    }
    return sFast || !sInLevel;
}

void Harness_PostRender() {
    if (!sActive || sShotStage == 0) {
        return;
    }
    auto window = std::dynamic_pointer_cast<Fast::Fast3dWindow>(ShipCompat::GetWindow());
    auto interpreter = window->GetInterpreterWeak().lock();
    uint32_t width = interpreter->mGfxCurrentWindowDimensions.width;
    uint32_t height = interpreter->mGfxCurrentWindowDimensions.height;
    // The drawable is larger than the window on a high-density display.
    for (uint32_t id = 1; id < 16; id++) {
        SDL_Window* sdl = SDL_GetWindowFromID(id);
        int w = 0, h = 0;
        if (sdl != nullptr) {
            SDL_Metal_GetDrawableSize(sdl, &w, &h);
        }
        if (w > (int)width && h > (int)height) {
            width = w;
            height = h;
        }
    }
    sShotPixels.assign((size_t)width * height, 0);
    interpreter->mRapi->ReadFramebufferToCPU(0, width, height, sShotPixels.data());
    // The first reads only ask for the pixels; give the camera and the read-back a few frames.
    if (++sShotStage < 5) {
        return;
    }
    sShotStage = 0;
    FILE* out = fopen(sShotPath.c_str(), "wb");
    if (out == nullptr) {
        Out("SHOT failed to open %s\n", sShotPath.c_str());
        return;
    }
    fprintf(out, "P6\n%u %u\n255\n", width, height);
    std::vector<uint8_t> row(width * 3);
    for (uint32_t y = 0; y < height; y++) {
        for (uint32_t x = 0; x < width; x++) {
            const uint16_t p = sShotPixels[(size_t)y * width + x];
            row[x * 3 + 0] = (uint8_t)(((p >> 11) & 31) * 255 / 31);
            row[x * 3 + 1] = (uint8_t)(((p >> 6) & 31) * 255 / 31);
            row[x * 3 + 2] = (uint8_t)(((p >> 1) & 31) * 255 / 31);
        }
        fwrite(row.data(), 1, row.size(), out);
    }
    fclose(out);
    Out("SHOT %s %ux%u\n", sShotPath.c_str(), width, height);
}

void Harness_Audio(const s16* samples, size_t count) {
    if (!sActive) {
        return;
    }
    std::lock_guard<std::mutex> lock(sAudioMutex);
    if (sRecording) {
        sRecorded.insert(sRecorded.end(), samples, samples + count);
    }
    int notes = 0;
    for (int i = 0; i < gMaxSimultaneousNotes; i++) {
        notes += gNotes[i].enabled;
    }
    sHeard.maxNotes = max(sHeard.maxNotes, notes);
    const SequencePlayer& music = gSequencePlayers[SEQ_PLAYER_LEVEL];
    if (!music.enabled) {
        sHeard.lastPc = nullptr;
        return;
    }
    // A sequence that runs backwards has jumped to its loop point.
    if (sHeard.lastPc != nullptr && music.seqId == sHeard.lastSeq && music.scriptState.pc < sHeard.lastPc) {
        sHeard.loops++;
    }
    sHeard.lastPc = music.scriptState.pc;
    sHeard.lastSeq = music.seqId;
    if (music.muted) { // the pause menu silences notes on purpose
        return;
    }
    for (SequenceChannel* channel : music.channels) {
        if (channel == &gSequenceChannelNone || !channel->enabled) {
            continue;
        }
        for (const SequenceChannelLayer* layer : channel->layers) {
            // Should be sounding, but has no voice: it never got one or a sound effect took it.
            if (layer != nullptr && layer->enabled && !layer->stopSomething && layer->note == nullptr && layer->delay > 1) {
                sHeard.dropped++;
            }
        }
    }
}

extern "C" s32 Harness_IsActive(void) {
    return sActive;
}

extern "C" s32 Harness_BootLevel(void) {
    if (!sActive || sBootLevel == 0 || sInLevel) {
        return 0;
    }
    sInLevel = true;
    gCurrSaveFileNum = 1;
    gCurrActNum = sBootAct;
    save_file_set_flags(SAVE_FLAG_FILE_EXISTS);
    return sBootLevel;
}

extern "C" s32 Harness_HideHud(void) {
    return sActive && sHudOff;
}

extern "C" s32 Harness_SkipActSelect(void) {
    return sActive && !sActSelect;
}

extern "C" void Harness_ApplyPad(void* data) {
    if (!sActive) {
        return;
    }
    Tick();
    OSContPad* pad = static_cast<OSContPad*>(data);
    u16 buttons = sHeldButtons;
    for (auto it = sTimed.begin(); it != sTimed.end();) {
        buttons |= it->mask;
        it = --it->frames <= 0 ? sTimed.erase(it) : it + 1;
    }
    float x = (float)sStickX, y = (float)sStickY;
    if (sAim != Aim::None && Playing() && gMarioState->area != nullptr && gMarioState->area->camera != nullptr) {
        s16 yaw = sAimYaw;
        float mag = sAimMag;
        if (sAim == Aim::Land) {
            mag = 0.0f;
            if (Object* o = FindObject(sAimWho, sAimIndex); o != nullptr) {
                // Speeds are measured: something may carry Mario, and not every object has its speed in oVel.
                static float lastX, lastZ;
                const float x = o->oPosX - gMarioState->pos[0], z = o->oPosZ - gMarioState->pos[2];
                float dx = x - lastX, dz = z - lastZ;
                if (dx * dx + dz * dz > 100.0f * 100.0f) {
                    dx = dz = 0.0f; // another object
                }
                lastX = x;
                lastZ = z;
                const float vx = x / 12.0f + dx, vz = z / 12.0f + dz;
                mag = fminf(1.0f, sqrtf(vx * vx + vz * vz) / 8.0f);
                yaw = atan2s(vz, vx);
            }
        } else if (sAim == Aim::Object) {
            if (Object* o = FindObject(sAimWho, sAimIndex); o != nullptr) {
                sAimX = o->oPosX;
                sAimZ = o->oPosZ;
            }
        }
        if (sAim == Aim::Point || sAim == Aim::Object || sAim == Aim::Swim) {
            yaw = atan2s(sAimZ - gMarioState->pos[2], sAimX - gMarioState->pos[0]);
        }
        // Inverse of update_mario_joystick_inputs.
        const s16 relative = yaw - gMarioState->area->camera->yaw;
        x = sins(relative) * 80.0f * mag;
        y = -coss(relative) * 80.0f * mag;
        if (sAim == Aim::Swim && (gMarioState->action & ACT_GROUP_MASK) == ACT_GROUP_SUBMERGED) {
            const s16 turn = yaw - gMarioState->faceAngle[1] - gMarioState->angleVel[1] * 8;
            x = std::clamp(-turn / 200.0f, -80.0f, 80.0f);
            y = std::clamp((gMarioState->pos[1] - sAimY) * 0.5f, -70.0f, 70.0f);
        }
    }
    pad->button = buttons;
    pad->stick_x = (s8)x;
    pad->stick_y = (s8)y;
    pad->right_stick_x = 0;
    pad->right_stick_y = 0;
}

extern "C" void Harness_OverrideCamera(Vec3f pos, Vec3f focus, s16* roll) {
    if (sActive && sCamOn) {
        vec3f_copy(pos, sCamPos);
        vec3f_copy(focus, sCamFocus);
        *roll = 0;
    }
}
