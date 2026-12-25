// The Forgotten Wing: three new areas of the castle. Everything about it is in expansion/levels/castle/NOTES.md.
#include <libultraship.h>
#include "sm64.h"
#include "behavior_data.h"
#include "model_ids.h"
#include "seq_ids.h"
#include "dialog_ids.h"
#include "segment_symbols.h"
#include "level_commands.h"
#include "geo_commands.h"
#include "surface_terrains.h"
#include "level_headers.h"
#include "align_asset_macro.h"
#include "make_const_nonconst.h"

#include "game/area.h"
#include "game/camera.h"
#include "game/envfx_snow.h"
#include "game/geo_misc.h"
#include "game/level_geo.h"
#include "game/level_update.h"
#include "game/object_helpers.h"
#include "game/paintings.h"
#include "game/save_file.h"
#include "game/screen_transition.h"
#include "game/scrolling_material.h"

#include "actors/common1.h"
#include "assets/actors/door.h"
#include "assets/levels/castle_inside.h"
#include "assets/textures/inside.h"

#include "wing.h"
#include "wing_objects.h"

#include "wing_assets.inc.c"
#include "wing_doorways.inc.c"
#include "wing_pictures.inc.c"

// -- paintings ---------------------------------------------------------------------------------------------------------

// Two halves of 614 x 307, bottom first, with the texture coordinates of the original paintings.
static const Vtx wing_painting_vtx[] = {
    {{{   0.0f,   0.0f, 0.0f }, 0, {  -32, 992 }, { 0x00, 0x00, 0x7F, 0xFF }}},
    {{{ 614.0f,   0.0f, 0.0f }, 0, { 2012, 992 }, { 0x00, 0x00, 0x7F, 0xFF }}},
    {{{ 614.0f, 307.0f, 0.0f }, 0, { 2012,   0 }, { 0x00, 0x00, 0x7F, 0xFF }}},
    {{{   0.0f, 307.0f, 0.0f }, 0, {  -32,   0 }, { 0x00, 0x00, 0x7F, 0xFF }}},
    {{{   0.0f, 307.0f, 0.0f }, 0, {  -32, 992 }, { 0x00, 0x00, 0x7F, 0xFF }}},
    {{{ 614.0f, 307.0f, 0.0f }, 0, { 2012, 992 }, { 0x00, 0x00, 0x7F, 0xFF }}},
    {{{ 614.0f, 614.0f, 0.0f }, 0, { 2012, -28 }, { 0x00, 0x00, 0x7F, 0xFF }}},
    {{{   0.0f, 614.0f, 0.0f }, 0, {  -32, -28 }, { 0x00, 0x00, 0x7F, 0xFF }}},
};

// More ambient light than on the original paintings (0x50), which turn dark when they're seen from the left.
static const Lights1 wing_painting_lights = gdSPDefLights1(0x98, 0x98, 0x98, 0xB0, 0xB0, 0xB0, 0x32, 0x32, 0x32);

// Set-up for the mesh that ripples: paintings.c loads the two halves and draws the triangles.
static const Gfx wing_painting_ripple_dl[] = {
    gsDPPipeSync(),
    gsSPSetGeometryMode(G_LIGHTING | G_SHADING_SMOOTH),
    gsDPSetCombineMode(G_CC_MODULATERGB, G_CC_MODULATERGB),
    gsSPLight(&wing_painting_lights.l[0], 1),
    gsSPLight(&wing_painting_lights.a, 2),
    gsDPSetTile(G_IM_FMT_RGBA, G_IM_SIZ_16b, 0, 0, G_TX_LOADTILE, 0, G_TX_WRAP | G_TX_NOMIRROR, G_TX_NOMASK,
                G_TX_NOLOD, G_TX_WRAP | G_TX_NOMIRROR, G_TX_NOMASK, G_TX_NOLOD),
    gsSPTexture(0xFFFF, 0xFFFF, 0, G_TX_RENDERTILE, G_ON),
    gsDPTileSync(),
    gsDPSetTile(G_IM_FMT_RGBA, G_IM_SIZ_16b, 16, 0, G_TX_RENDERTILE, 0, G_TX_CLAMP, 5, G_TX_NOLOD, G_TX_CLAMP, 6,
                G_TX_NOLOD),
    gsDPSetTileSize(G_TX_RENDERTILE, 0, 0, (64 - 1) << G_TEXTURE_IMAGE_FRAC, (32 - 1) << G_TEXTURE_IMAGE_FRAC),
    gsSPEndDisplayList(),
};

#define WING_PICTURE(id)                                                                                               \
    static const Texture *const wing_picture_##id[] = { wing_picture_##id##_bottom, wing_picture_##id##_top };         \
    static const Gfx wing_painting_##id##_dl[] = {                                                                     \
        gsDPPipeSync(),                                                                                                \
        gsSPSetGeometryMode(G_LIGHTING | G_SHADING_SMOOTH),                                                            \
        gsDPSetCombineMode(G_CC_MODULATERGB, G_CC_MODULATERGB),                                                        \
        gsSPLight(&wing_painting_lights.l[0], 1),                                                                      \
        gsSPLight(&wing_painting_lights.a, 2),                                                                         \
        gsSPTexture(0xFFFF, 0xFFFF, 0, G_TX_RENDERTILE, G_ON),                                                         \
        gsSPVertex(wing_painting_vtx, 8, 0),                                                                           \
        gsDPLoadTextureBlock(wing_picture_##id##_bottom, G_IM_FMT_RGBA, G_IM_SIZ_16b, 64, 32, 0, G_TX_CLAMP,           \
                             G_TX_CLAMP, 6, 5, G_TX_NOLOD, G_TX_NOLOD),                                                \
        gsSP2Triangles(0, 1, 2, 0, 0, 2, 3, 0),                                                                        \
        gsDPLoadTextureBlock(wing_picture_##id##_top, G_IM_FMT_RGBA, G_IM_SIZ_16b, 64, 32, 0, G_TX_CLAMP,              \
                             G_TX_CLAMP, 6, 5, G_TX_NOLOD, G_TX_NOLOD),                                                \
        gsSP2Triangles(4, 5, 6, 0, 4, 6, 7, 0),                                                                        \
        gsSPTexture(0xFFFF, 0xFFFF, 0, G_TX_RENDERTILE, G_OFF),                                                        \
        gsDPPipeSync(),                                                                                                \
        gsDPSetCombineMode(G_CC_SHADE, G_CC_SHADE),                                                                    \
        gsSPEndDisplayList(),                                                                                          \
    }

WING_PICTURE(0); // Toybox Tumble
WING_PICTURE(1); // Windmill Hollow
WING_PICTURE(2); // Sweet, Sweet Summit
WING_PICTURE(3); // Starlight Orrery
WING_PICTURE(4); // Midnight Carnival

#define WING_PAINTING(id_, yaw_, x_, y_, z_, size_)                                                                    \
    static struct Painting wing_painting_##id_ = {                                                                     \
        .id = (id_), .imageCount = 2, .textureType = PAINTING_IMAGE,                                                   \
        .pitch = 0.0f, .yaw = (yaw_), .posX = (x_), .posY = (y_), .posZ = (z_),                                        \
        .currRippleMag = 0.0f,    .passiveRippleMag = 20.0f,        .entryRippleMag = 80.0f,                           \
        .rippleDecay = 1.0f,      .passiveRippleDecay = 0.9608f,    .entryRippleDecay = 0.9524f,                       \
        .currRippleRate = 0.0f,   .passiveRippleRate = 0.24f,       .entryRippleRate = 0.14f,                          \
        .dispersionFactor = 0.0f, .passiveDispersionFactor = 40.0f, .entryDispersionFactor = 30.0f,                    \
        .normalDisplayList = wing_painting_##id_##_dl,                                                                 \
        .textureMaps = (const void *) inside_castle_seg7_painting_texture_maps_07022518,                               \
        .textureArray = wing_picture_##id_, .textureWidth = 64, .textureHeight = 32,                                   \
        .rippleDisplayList = wing_painting_ripple_dl,                                                                  \
        .rippleTrigger = RIPPLE_TRIGGER_PROXIMITY, .alpha = 0xFF, .size = (size_),                                     \
    };

WING_PAINTINGS(WING_PAINTING)

struct Painting *sWingPaintings[] = {
    &wing_painting_0, &wing_painting_1, &wing_painting_2, &wing_painting_3, &wing_painting_4, NULL,
};

void castle_wing_exit_course(s16 levelNum, s32 *area, s32 *node) {
    s32 i;

    for (i = 0; i < (s32) ARRAY_COUNT(sWingExits); i++) {
        if (sWingExits[i].level == levelNum) {
            *area = sWingExits[i].area;
            *node = sWingExits[i].node;
        }
    }
}

// -- stars and what the Toads know of them ---------------------------------------------------------------------------------

s32 castle_wing_all_stars(void) {
    s32 course;

    for (course = COURSE_TBT; course <= COURSE_SLO; course++) {
        if (save_file_get_course_star_count(gCurrSaveFileNum - 1, COURSE_NUM_TO_INDEX(course)) < 7) {
            return FALSE;
        }
    }
    return TRUE;
}

s32 castle_wing_dialog(s32 dialogId, s32 talked) {
    if (gCurrLevelNum != LEVEL_CASTLE) {
        return dialogId;
    }
    switch (dialogId) {
        case DIALOG_133: // the Toad in the lobby: from the first star on he also talks about the door behind him
            return save_file_get_total_star_count(gCurrSaveFileNum - 1, COURSE_MIN - 1, COURSE_MAX - 1) > 0 ? DIALOG_179 : DIALOG_133;
        case DIALOG_179:
            return talked ? DIALOG_133 : DIALOG_179;
        case DIALOG_170: // the Toad in the gallery
            return castle_wing_all_stars() ? DIALOG_245 : DIALOG_170;
    }
    return dialogId;
}

// -- models --------------------------------------------------------------------------------------------------------------

// The castle's polished door with another sign on it. The door's animation turns the second part, so the leaf hangs there.
#define WING_STAR_DOOR(n)                                                                                              \
    static const GeoLayout wing_door_##n##_stars_geo[] = {                                                             \
        GEO_CULLING_RADIUS(400),                                                                                       \
        GEO_OPEN_NODE(),                                                                                               \
            GEO_TRANSLATE_NODE(LAYER_FORCE, 78, 0, 0),                                                                 \
            GEO_OPEN_NODE(),                                                                                           \
                GEO_SCALE(LAYER_FORCE, 0x4000),                                                                        \
                GEO_OPEN_NODE(),                                                                                       \
                    GEO_ANIMATED_PART(LAYER_OPAQUE, -300, 0, 0, NULL),                                                 \
                    GEO_OPEN_NODE(),                                                                                   \
                        GEO_ANIMATED_PART(LAYER_OPAQUE, 0, 0, 0, door_seg3_dl_03013E28),                               \
                        GEO_OPEN_NODE(),                                                                               \
                            GEO_DISPLAY_LIST(LAYER_ALPHA, wing_door_sign_##n##_alpha),                                 \
                        GEO_CLOSE_NODE(),                                                                              \
                    GEO_CLOSE_NODE(),                                                                                  \
                    GEO_ANIMATED_PART(LAYER_OPAQUE, 0, 0, 0, NULL),                                                    \
                    GEO_ANIMATED_PART(LAYER_OPAQUE, 0, 0, 0, NULL),                                                    \
                GEO_CLOSE_NODE(),                                                                                      \
            GEO_CLOSE_NODE(),                                                                                          \
        GEO_CLOSE_NODE(),                                                                                              \
        GEO_END(),                                                                                                     \
    }

WING_STAR_DOOR(5);
WING_STAR_DOOR(10);
WING_STAR_DOOR(15);
WING_STAR_DOOR(35);

// Mario's picture for the frame in the gallery, 300 x 380, in the same two halves as the paintings.
static const Vtx wing_hero_vtx[] = {
    {{{ -150.0f, -190.0f, 0.0f }, 0, {    0, 1008 }, { 0x00, 0x00, 0x7F, 0xFF }}},
    {{{  150.0f, -190.0f, 0.0f }, 0, { 2032, 1008 }, { 0x00, 0x00, 0x7F, 0xFF }}},
    {{{  150.0f,    0.0f, 0.0f }, 0, { 2032,    0 }, { 0x00, 0x00, 0x7F, 0xFF }}},
    {{{ -150.0f,    0.0f, 0.0f }, 0, {    0,    0 }, { 0x00, 0x00, 0x7F, 0xFF }}},
    {{{  150.0f,  190.0f, 0.0f }, 0, { 2032,    0 }, { 0x00, 0x00, 0x7F, 0xFF }}},
    {{{ -150.0f,  190.0f, 0.0f }, 0, {    0,    0 }, { 0x00, 0x00, 0x7F, 0xFF }}},
    {{{ -150.0f,    0.0f, 0.0f }, 0, {    0, 1008 }, { 0x00, 0x00, 0x7F, 0xFF }}},
    {{{  150.0f,    0.0f, 0.0f }, 0, { 2032, 1008 }, { 0x00, 0x00, 0x7F, 0xFF }}},
};

static const Gfx wing_hero_dl[] = {
    gsDPPipeSync(),
    gsDPSetCombineMode(G_CC_MODULATERGB, G_CC_MODULATERGB),
    gsSPLight(&wing_painting_lights.l[0], 1),
    gsSPLight(&wing_painting_lights.a, 2),
    gsSPTexture(0xFFFF, 0xFFFF, 0, G_TX_RENDERTILE, G_ON),
    gsSPVertex(wing_hero_vtx, 8, 0),
    gsDPLoadTextureBlock(wing_picture_5_bottom, G_IM_FMT_RGBA, G_IM_SIZ_16b, 64, 32, 0, G_TX_CLAMP, G_TX_CLAMP, 6, 5,
                         G_TX_NOLOD, G_TX_NOLOD),
    gsSP2Triangles(0, 1, 2, 0, 0, 2, 3, 0),
    gsDPLoadTextureBlock(wing_picture_5_top, G_IM_FMT_RGBA, G_IM_SIZ_16b, 64, 32, 0, G_TX_CLAMP, G_TX_CLAMP, 6, 5,
                         G_TX_NOLOD, G_TX_NOLOD),
    gsSP2Triangles(6, 7, 4, 0, 6, 4, 5, 0),
    gsSPTexture(0xFFFF, 0xFFFF, 0, G_TX_RENDERTILE, G_OFF),
    gsDPPipeSync(),
    gsDPSetCombineMode(G_CC_SHADE, G_CC_SHADE),
    gsSPEndDisplayList(),
};

static const GeoLayout wing_hero_geo[] = {
    GEO_CULLING_RADIUS(400),
    GEO_OPEN_NODE(),
        GEO_DISPLAY_LIST(LAYER_OPAQUE, wing_hero_dl),
    GEO_CLOSE_NODE(),
    GEO_END(),
};

const LevelScript castle_wing_models[] = {
    JUMP_LINK(wing_object_models),
    LOAD_MODEL_FROM_GEO(/*model*/ MODEL_WING_DOOR_5_STARS,  /*geo*/ wing_door_5_stars_geo),
    LOAD_MODEL_FROM_GEO(/*model*/ MODEL_WING_DOOR_10_STARS, /*geo*/ wing_door_10_stars_geo),
    LOAD_MODEL_FROM_GEO(/*model*/ MODEL_WING_DOOR_15_STARS, /*geo*/ wing_door_15_stars_geo),
    LOAD_MODEL_FROM_GEO(/*model*/ MODEL_WING_DOOR_35_STARS, /*geo*/ wing_door_35_stars_geo),
    LOAD_MODEL_FROM_GEO(/*model*/ MODEL_WING_HERO,          /*geo*/ wing_hero_geo),
    RETURN(),
};

// -- areas ----------------------------------------------------------------------------------------------------------------

#define WING_AREA(i, hallArea)                                                                                         \
    AREA(/*index*/ i, wing_area_##i##_geo),                                                                            \
        JUMP_LINK(wing_area_##i##_objects),                                                                            \
        JUMP_LINK(wing_area_##i##_nodes),                                                                              \
        WARP_NODE(/*id*/ 0x00, /*destLevel*/ LEVEL_CASTLE, /*destArea*/ hallArea, /*destNode*/ 0x40, /*flags*/ WARP_NO_CHECKPOINT), \
        WARP_NODE(/*id*/ 0xF1, /*destLevel*/ LEVEL_CASTLE_GROUNDS, /*destArea*/ 0x01, /*destNode*/ 0x03, /*flags*/ WARP_NO_CHECKPOINT), \
        TERRAIN(/*terrainData*/ wing_area_##i##_collision),                                                            \
        ROOMS(/*surfaceRooms*/ wing_area_##i##_rooms),                                                                 \
        SET_BACKGROUND_MUSIC(/*settingsPreset*/ 0x0001, /*seq*/ SEQ_LEVEL_INSIDE_CASTLE),                              \
        TERRAIN_TYPE(/*terrainType*/ TERRAIN_STONE),                                                                   \
    END_AREA()

const LevelScript castle_wing_areas[] = {
    WING_AREA(4, 0x01), // gallery, nursery, conservatory, royal kitchen
    WING_AREA(5, 0x02), // observatory
    WING_AREA(6, 0x03), // old cellar
    RETURN(),
};
