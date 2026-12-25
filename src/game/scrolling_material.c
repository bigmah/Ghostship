#include <math.h>

#include "sm64.h"
#include "area.h"
#include "memory.h"
#include "rendering_graph_node.h"
#include "scrolling_material.h"

static f64 scroll_offset(f32 speed, f32 step, s16 size) {
    f64 offset = fmod((f64) gAreaUpdateCounter * speed, size);

    return step > 0.0f ? floor(offset / step + 0.001) * step : offset;
}

/**
 * Draws entry `parameter` of a level's table with its texture shifted. Moves the tile window, so neither
 * the texture nor the vertices change. gAreaUpdateCounter stands still while the game is paused.
 */
Gfx *geo_scroll_material(s32 callContext, struct GraphNode *node, const struct ScrollingMaterial *table) {
    struct GraphNodeGenerated *gen = (struct GraphNodeGenerated *) node;
    const struct ScrollingMaterial *mat;
    Gfx *head, *gfx;
    s32 u, v;

    if (callContext != GEO_CONTEXT_RENDER) {
        return NULL;
    }
    mat = &table[gen->parameter];
    head = gfx = alloc_display_list(4 * sizeof(Gfx));
    if (head == NULL) {
        return NULL;
    }
    gen->fnNode.node.flags = (gen->fnNode.node.flags & 0xFF) | (mat->layer << 8);

    // Quarter texels, kept positive: the tile origin is unsigned.
    u = (s32) (scroll_offset(mat->du, mat->step, mat->width) * 4.0);
    v = (s32) (scroll_offset(mat->dv, mat->step, mat->height) * 4.0);
    u = (u + mat->width * 4) % (mat->width * 4);
    v = (v + mat->height * 4) % (mat->height * 4);

    gSPDisplayList(gfx++, mat->begin);
    gDPSetTileSize(gfx++, G_TX_RENDERTILE, u, v, u + (mat->width - 1) * 4, v + (mat->height - 1) * 4);
    gSPDisplayList(gfx++, mat->draw);
    gSPEndDisplayList(gfx);
    return head;
}
