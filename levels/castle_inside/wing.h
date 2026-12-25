#ifndef CASTLE_INSIDE_WING_H
#define CASTLE_INSIDE_WING_H

#include "types.h"

struct Painting;

// The Forgotten Wing: areas 4-6 of the castle and the doors that lead there from the original rooms. See
// expansion/levels/castle/NOTES.md.

extern const LevelScript castle_wing_models[];  // models, before the first area
extern const LevelScript castle_wing_doors_1[]; // new doors in the lobby...
extern const LevelScript castle_wing_doors_2[]; // ...on the second floor...
extern const LevelScript castle_wing_doors_3[]; // ...and in the basement
extern const LevelScript castle_wing_areas[];   // areas 4, 5 and 6

/** Cuts the doorways into the display lists of the original rooms. Level script function. */
s32 castle_doorways_init(s16 arg, s32 unused);

/** Floors behind the new doors, loaded after the area's own collision, or NULL. */
s16 *castle_doorways_get_terrain(s16 area, s8 **rooms);

/** Where "exit course" leads: changes area and node if the level was entered from the wing. */
void castle_wing_exit_course(s16 levelNum, s32 *area, s32 *node);

/** TRUE when all 35 stars of the five new courses are found. */
s32 castle_wing_all_stars(void);

/** What a Toad of the castle says instead of dialogId, depending on the stars. talked: he has just said dialogId. */
s32 castle_wing_dialog(s32 dialogId, s32 talked);

/** Painting group 3. */
extern struct Painting *sWingPaintings[];

#endif // CASTLE_INSIDE_WING_H
