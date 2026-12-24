#include "sm64.h"
#include "seq_ids.h"
#include "audio/internal.h"

// Our own music, written in expansion/music/<course>.py. It plays the game's instruments but holds none of its data.
#if __has_include("custom/tbt.inc.c")
#include "custom/tbt.inc.c" // gSeqTbt, gSeqTbt_banks
#define HAS_TBT 1
#endif
#if __has_include("custom/wmh.inc.c")
#include "custom/wmh.inc.c" // gSeqWmh, gSeqWmh_banks
#define HAS_WMH 1
#endif
#if __has_include("custom/sss.inc.c")
#include "custom/sss.inc.c" // gSeqSss, gSeqSss_banks
#define HAS_SSS 1
#endif
#if __has_include("custom/mnc.inc.c")
#include "custom/mnc.inc.c" // gSeqMnc, gSeqMnc_banks
#define HAS_MNC 1
#endif
#if __has_include("custom/slo.inc.c")
#include "custom/slo.inc.c" // gSeqSlo, gSeqSlo_banks
#define HAS_SLO 1
#endif

#define CUSTOM_SEQ(seqId, sym) [seqId] = { ARRAY_COUNT(sym##_banks), sym##_banks, sym, seqId }

static struct AudioSequenceData sCustomSequences[SEQ_COUNT] = {
#ifdef HAS_TBT
    CUSTOM_SEQ(SEQ_LEVEL_TBT, gSeqTbt),
#endif
#ifdef HAS_WMH
    CUSTOM_SEQ(SEQ_LEVEL_WMH, gSeqWmh),
#endif
#ifdef HAS_SSS
    CUSTOM_SEQ(SEQ_LEVEL_SSS, gSeqSss),
#endif
#ifdef HAS_MNC
    CUSTOM_SEQ(SEQ_LEVEL_MNC, gSeqMnc),
#endif
#ifdef HAS_SLO
    CUSTOM_SEQ(SEQ_LEVEL_SLO, gSeqSlo),
#endif
};

/** Returns the built-in sequence with this id, or NULL when it comes from the game's archive. */
struct AudioSequenceData *CustomSeq_Get(u8 seqId) {
    if (seqId < SEQ_COUNT && sCustomSequences[seqId].data != NULL) {
        return &sCustomSequences[seqId];
    }
    return NULL;
}
