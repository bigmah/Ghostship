// The shine round every lamp of Midnight Carnival. The build writes a list per area (expansion/levels/mnc/park.py, halos());
// here the whole list becomes one batch of quads that face the camera. A halo fades while the camera comes close, or it would
// fill the screen; the one round the camp fire flickers.
#include "levels/mnc/common.h"
#include "game/geo_misc.h"
#include "game/memory.h"
#include "game/rendering_graph_node.h"

#define HALO_ALPHA 191.0f
#define HALO_FIRE 3

static const u8 sHaloColours[][3] = {
    { 255, 180, 88 },  // warm lamps
    { 120, 168, 255 }, // blue lamps
    { 255, 96, 60 },   // warning lamps
    { 255, 150, 60 },  // the camp fire
};

static f32 dot(Vec3f a, Vec3f b) {
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
}

static void halo_vertex(Vtx *v, Vec3f p, s16 s, s16 t, const u8 *colour, u8 alpha) {
    v->v.ob[0] = p[0];
    v->v.ob[1] = p[1];
    v->v.ob[2] = p[2];
    v->v.flag = 0;
    v->v.tc[0] = s;
    v->v.tc[1] = t;
    v->v.cn[0] = colour[0];
    v->v.cn[1] = colour[1];
    v->v.cn[2] = colour[2];
    v->v.cn[3] = alpha;
}

Gfx *geo_mnc_halos(s32 callContext, struct GraphNode *node, UNUSED Mat4 mtx) {
    struct GraphNodeGenerated *gen = (struct GraphNodeGenerated *) node;
    const struct MncHalo *halo;
    Gfx *head, *gfx;
    Vtx *vtx;
    Vec3f forward, right, up, d, p;
    f32 length, depth, dist, alpha, r, near, far;
    s32 count = 0, n, i, k;

    if (callContext != GEO_CONTEXT_RENDER || gCurGraphNodeCamera == NULL) {
        return NULL;
    }
    for (halo = (gen->parameter == 1) ? mnc_halos_1 : mnc_halos_2; halo->r != 0; halo++) {
        count++;
    }
    vtx = alloc_display_list(4 * count * sizeof(Vtx));
    head = gfx = alloc_display_list((24 + 2 * count) * sizeof(Gfx));
    if (vtx == NULL || head == NULL) {
        return NULL;
    }
    gen->fnNode.node.flags = (gen->fnNode.node.flags & 0xFF) | (LAYER_TRANSPARENT << 8);

    for (k = 0; k < 3; k++) {
        forward[k] = gCurGraphNodeCamera->focus[k] - gCurGraphNodeCamera->pos[k];
    }
    vec3f_normalize(forward);
    length = sqrtf(sqr(forward[0]) + sqr(forward[2]));
    if (length < 0.001f) {
        vec3f_set(right, 1.0f, 0.0f, 0.0f);
    } else {
        vec3f_set(right, -forward[2] / length, 0.0f, forward[0] / length);
    }
    vec3f_cross(up, right, forward);

    gDPPipeSync(gfx++);
    gSPClearGeometryMode(gfx++, G_LIGHTING);
    gDPSetCombineLERP(gfx++, 0, 0, 0, SHADE, TEXEL0, 0, SHADE, 0, 0, 0, 0, SHADE, TEXEL0, 0, SHADE, 0);
    gSPTexture(gfx++, 0xFFFF, 0xFFFF, 0, G_TX_RENDERTILE, G_ON);
    gDPLoadTextureBlock(gfx++, mnc_halo_texture, G_IM_FMT_IA, G_IM_SIZ_16b, 32, 32, 0, G_TX_WRAP, G_TX_WRAP, 5, 5, G_TX_NOLOD, G_TX_NOLOD);

    n = 0;
    for (halo = (gen->parameter == 1) ? mnc_halos_1 : mnc_halos_2; halo->r != 0; halo++) {
        d[0] = halo->x - gCurGraphNodeCamera->pos[0];
        d[1] = halo->y - gCurGraphNodeCamera->pos[1];
        d[2] = halo->z - gCurGraphNodeCamera->pos[2];
        depth = dot(d, forward);
        dist = sqrtf(dot(d, d));
        r = halo->r;
        near = r * 1.5f;
        far = r * 3.9f;
        if (depth < 100.0f || dist <= near) {
            continue;
        }
        alpha = (dist >= far) ? 1.0f : (dist - near) / (far - near);
        if (halo->colour == HALO_FIRE) {
            r *= 0.92f + 0.05f * sins(gAreaUpdateCounter * 0x1300) + 0.04f * sins(gAreaUpdateCounter * 0x2F00);
        }
        for (i = 0; i < 4; i++) { // counter-clockwise from the lower left, a little in front of the lamp itself
            f32 a = (i == 1 || i == 2) ? r : -r;
            f32 b = (i >= 2) ? r : -r;
            for (k = 0; k < 3; k++) {
                p[k] = gCurGraphNodeCamera->pos[k] + d[k] * (1.0f - 50.0f / dist) + right[k] * a + up[k] * b;
            }
            halo_vertex(&vtx[n * 4 + i], p, (i == 1 || i == 2) ? 1024 : 0, (i >= 2) ? 0 : 1024, sHaloColours[halo->colour], (u8) (HALO_ALPHA * alpha));
        }
        gSPVertex(gfx++, VIRTUAL_TO_PHYSICAL(&vtx[n * 4]), 4, 0);
        gSP2Triangles(gfx++, 0, 1, 2, 0x0, 0, 2, 3, 0x0);
        n++;
    }
    gSPTexture(gfx++, 0xFFFF, 0xFFFF, 0, G_TX_RENDERTILE, G_OFF);
    gDPPipeSync(gfx++);
    gSPSetGeometryMode(gfx++, G_LIGHTING);
    gDPSetCombineMode(gfx++, G_CC_SHADE, G_CC_SHADE);
    gSPEndDisplayList(gfx);
    return head;
}
