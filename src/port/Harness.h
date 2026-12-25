#pragma once
// Scripted test harness for level development. Inactive unless the environment variable
// SM64_HARNESS names a script file. See tools/harness/README.md.

#include "types.h"

#ifdef __cplusplus
extern "C" {
#endif

s32 Harness_IsActive(void);
// Level to start instead of the title screen, or 0.
s32 Harness_BootLevel(void);
// TRUE when the star select screen should be skipped.
s32 Harness_SkipActSelect(void);
s32 Harness_HideHud(void);
void Harness_ApplyPad(void* pad);
void Harness_OverrideCamera(Vec3f pos, Vec3f focus, s16* roll);

#ifdef __cplusplus
}
void Harness_Init();
// TRUE when this frame's display list doesn't have to be drawn.
bool Harness_SkipRender();
void Harness_PostRender();
// Called by the audio thread with each buffer, before the master volume (interleaved stereo, 32 kHz).
void Harness_Audio(const s16* samples, size_t count);
#endif
