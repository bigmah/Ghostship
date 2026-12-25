#ifndef SCROLLING_MATERIAL_H
#define SCROLLING_MATERIAL_H

#include "types.h"

/** A material whose texture moves. The tables are written by expansion/kit/exporter.py. */
struct ScrollingMaterial {
    const Gfx *begin; // sets the combiner and loads the texture
    const Gfx *draw;  // vertices, triangles, and back to the default state
    s16 width, height;
    f32 du, dv; // texels per frame
    u8 layer;
    f32 step;   // jump by this many texels instead of gliding, 0 = glide
};

Gfx *geo_scroll_material(s32 callContext, struct GraphNode *node, const struct ScrollingMaterial *table);

#endif // SCROLLING_MATERIAL_H
