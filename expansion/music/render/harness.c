// Offline host for Ghostship's REAL US audio engine (src/audio/*.c compiled unmodified).
#include <libultraship.h>
#include "sm64.h"
#include "audio/internal.h"
#include "audio/heap.h"
#include "audio/load.h"
#include "audio/data.h"
#include "audio/seqplayer.h"
#include "audio/playback.h"
#include "audio/synthesis.h"
#include "audio/external.h"
#include <stdlib.h>
#include <string.h>
#include <stdio.h>
#define SW16(x) ((s16)(((u16)(x) << 8) | ((u16)(x) >> 8)))
#define EXPORT __attribute__((visibility("default")))
ALIGNED16 u8 gAudioHeap[0x80000 * 2];

static struct CtlEntry *sBanks[256];
static struct AudioSequenceData *sSeqs[256];
struct CtlEntry *GameEngine_LoadBank(u8 id) { return sBanks[id]; }
u8 GameEngine_IsBankLoaded(u8 id) { return sBanks[id] != NULL; }
void GameEngine_UnloadBank(u8 id) {}
struct AudioSequenceData *GameEngine_LoadSequence(u8 id) { return sSeqs[id]; }
u8 GameEngine_IsSequenceLoaded(u8 id) { return sSeqs[id] != NULL; }
void GameEngine_UnloadSequence(u8 id) {}
uint32_t GameEngine_GetSequenceCount(void) { return 512; }
uint32_t GameEngine_GetGameVersion(void) { return 0x635a2bff; }
int32_t CVarGetInteger(const char *n, int32_t d) { return d; }
void audio_set_player_volume(u8 p, f32 v) { gSequencePlayers[p].gameVolume = v; }
void osInvalDCache(void *a, int32_t b) {}
void osWritebackDCache(void *a, int32_t b) {}
void osWritebackDCacheAll(void) {}
void osCreateMesgQueue(OSMesgQueue *q, OSMesg *m, int c) {}
int osRecvMesg(OSMesgQueue *q, OSMesg *m, int f) { return 0; }
int osSendMesg(OSMesgQueue *q, OSMesg m, int f) { return 0; }
s32 osPiStartDma(OSIoMesg *mb, s32 p, s32 d, uintptr_t dev, void *v, size_t n, OSMesgQueue *mq) { return 0; }


extern struct AudioSessionSettings gAudioSessionPresetsUS[];

EXPORT void *eng_sample(const u8 *data, u32 size, u32 ls, u32 le, u32 cnt, const s16 *state, u32 nstate, s32 order, s32 np, const s16 *book, u32 nbook) {
    struct AudioBankSample *s = calloc(1, sizeof(*s));
    s->loaded = 1; s->sampleSize = size;
    s->sampleAddr = aligned_alloc(16, (size + 64 + 15) & ~15); memset(s->sampleAddr, 0, (size + 64 + 15) & ~15); memcpy(s->sampleAddr, data, size);
    s->loop = calloc(1, sizeof(struct AdpcmLoop)); s->loop->start = ls; s->loop->end = le; s->loop->count = cnt;
    if (nstate) { s->loop->state = malloc(nstate * 2); memcpy(s->loop->state, state, nstate * 2); }
    s->book = calloc(1, sizeof(struct AdpcmBook)); s->book->order = order; s->book->npredictors = np;
    s->book->book = malloc(nbook * 2); memcpy(s->book->book, book, nbook * 2);
    return s;
}
EXPORT void eng_bank(int id, int ni, int nd) {
    struct CtlEntry *c = calloc(1, sizeof(*c)); c->bankId = id; c->numInstruments = ni; c->numDrums = nd;
    c->instruments = calloc(ni + 1, sizeof(void *)); c->drums = calloc(nd + 1, sizeof(void *)); sBanks[id] = c;
}
static struct AdsrEnvelope *mkenv(const s16 *e, int n) { // host-endian pairs in, big-endian out as the engine wants
    struct AdsrEnvelope *r = calloc(n + 1, sizeof(*r));
    for (int i = 0; i < n; i++) { r[i].delay = SW16(e[2 * i]); r[i].arg = SW16(e[2 * i + 1]); }
    return r;
}
EXPORT void eng_inst(int b, int i, int lo, int hi, int rel, const s16 *env, int nenv, void *s0, f32 t0, void *s1, f32 t1, void *s2, f32 t2) {
    struct Instrument *n = calloc(1, sizeof(*n)); n->loaded = 1; n->normalRangeLo = lo; n->normalRangeHi = hi; n->releaseRate = rel; n->envelope = mkenv(env, nenv);
    n->lowNotesSound.sample = s0; n->lowNotesSound.tuning = t0; n->normalNotesSound.sample = s1; n->normalNotesSound.tuning = t1; n->highNotesSound.sample = s2; n->highNotesSound.tuning = t2;
    sBanks[b]->instruments[i] = n;
}
EXPORT void eng_drum(int b, int i, int rel, int pan, const s16 *env, int nenv, void *s, f32 t) {
    struct Drum *n = calloc(1, sizeof(*n)); n->releaseRate = rel; n->pan = pan; n->loaded = 1; n->envelope = mkenv(env, nenv); n->sound.sample = s; n->sound.tuning = t;
    sBanks[b]->drums[i] = n;
}
EXPORT void eng_seq(int id, const u8 *data, u32 len, const u8 *banks, u32 nb) {
    struct AudioSequenceData *q = calloc(1, sizeof(*q)); q->id = id; q->bankCount = nb; q->banks = malloc(nb); memcpy(q->banks, banks, nb);
    q->data = calloc(len + 64, 1); memcpy(q->data, data, len); memset(q->data + len, 0xFF, 64); sSeqs[id] = q;
}
EXPORT void eng_init(void) { audio_init(); gSoundMode = SOUND_MODE_STEREO; }
EXPORT int eng_reset(int preset, int notes) {
    for (int i = 0; i < SEQUENCE_PLAYERS; i++) sequence_player_disable(&gSequencePlayers[i]);
    struct AudioSessionSettings s = gAudioSessionPresetsUS[preset];
    if (notes) s.maxSimultaneousNotes = notes;
    audio_reset_session(&s);
    return gNotes != NULL;
}
EXPORT void eng_play(int player, int seq, int vol, int variation) {
    gSequencePlayers[player].seqVariation = variation;
    load_sequence(player, seq, 0);
    gSequencePlayers[player].gameVolume = 1.0f;
    gSequencePlayers[player].volume = gSequencePlayers[player].fadeVolume = vol / 127.0f;
}
EXPORT void eng_mute(int player, int m) { gSequencePlayers[player].muted = m; }
EXPORT int eng_enabled(int player) { return gSequencePlayers[player].enabled; }
EXPORT void eng_fade(int player, f32 v) { gSequencePlayers[player].fadeVolume = v; }
EXPORT void eng_chanscale(int player, int ch, f32 v) {
    if (gSequencePlayers[player].channels[ch] != &gSequenceChannelNone) gSequencePlayers[player].channels[ch]->volumeScale = v;
}
EXPORT int eng_chanvalid(int player, int ch) { return gSequencePlayers[player].channels[ch] != &gSequenceChannelNone && gSequencePlayers[player].channels[ch]->enabled; }
EXPORT int eng_notes(void) { int n = 0; for (int i = 0; i < gMaxSimultaneousNotes; i++) n += gNotes[i].enabled; return n; }
EXPORT int eng_errflags(void) { extern s32 gAudioErrorFlags; int e = gAudioErrorFlags; gAudioErrorFlags = 0; return e; }
// layers that want a note but have none => dropped voices
EXPORT int eng_dropped(int player) {
    int n = 0;
    for (int c = 0; c < CHANNELS_MAX; c++) { struct SequenceChannel *ch = gSequencePlayers[player].channels[c];
        if (ch == &gSequenceChannelNone || !ch->enabled) continue;
        for (int l = 0; l < LAYERS_MAX; l++) { struct SequenceChannelLayer *la = ch->layers[l];
            if (la && la->enabled && !la->stopSomething && la->note == NULL && la->delay > 1) n++; } }
    return n;
}
s32 gAudioErrorFlags;
EXPORT int eng_buffer(s16 *out, int n) { // n = 528 or 544 stereo frames; same as create_next_audio_buffer
    s32 w; gAudioFrameCount++;
    synthesis_execute(gAudioCmdBuffers[0], &w, out, n);
    gAudioRandom = ((gAudioRandom + gAudioFrameCount) * gAudioFrameCount);
    decrease_sample_dma_ttls();
    return eng_notes();
}
