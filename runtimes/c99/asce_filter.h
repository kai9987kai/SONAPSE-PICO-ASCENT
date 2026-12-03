/* ASCE sensory filters for 55-value PICO GridWorld observations (C99, no heap, single agent per object).
 *
 * asce_orig_t    : ASCENT implementation of the invariant-gated consensus algorithm described by Gemini 4 Argon
 *                  (EgoConsensusWrapper) using the fixed 512-slot sparse cell table layout described by GPT-6.2 Astra
 *                  (AI Village moon-line INDEPENDENT.md). Written independently for this repository.
 *                  Contract: binary observations, <= ASCE_MAX_STEPS calls per reset.
 * asce_compact_t : ASCENT torus-memory gate with bit-packed saturating counters (compile-time T/WB/RB).
 */
#ifndef ASCE_FILTER_H
#define ASCE_FILTER_H
#include <stdint.h>
#include <stddef.h>

#define ASCE_OBS 55
#define ASCE_MAX_STEPS 60

/* ---------------- original algorithm, sparse table ---------------- */
typedef struct { uint16_t key; uint8_t ws, wc, rs, rc, vis; } asce_cell_t;
typedef struct {
    asce_cell_t slot[512];
    int y, x, t, noisy;
} asce_orig_t;

void asce_orig_reset(asce_orig_t *f);
/* returns gate (0/1), or -1 if the per-episode call budget is exceeded; out may alias nothing */
int asce_orig_apply(asce_orig_t *f, const float *in, float *out);

/* ---------------- compact torus gate ---------------- */
#ifndef ASCE_T
#define ASCE_T 16
#endif
#ifndef ASCE_WB
#define ASCE_WB 4
#endif
#ifndef ASCE_RB
#define ASCE_RB 4
#endif
#define ASCE_WALL_BITS ((ASCE_WB) == 1 ? 2 : 2 * (ASCE_WB))
#define ASCE_CELL_BITS (ASCE_WALL_BITS + 2 * (ASCE_RB) + 1)
#define ASCE_STATE_BYTES (((ASCE_T) * (ASCE_T) * ASCE_CELL_BITS + 7) / 8)
typedef struct {
    uint8_t bits[ASCE_STATE_BYTES];
    uint8_t y, x, noisy, t;
} asce_compact_t;

void asce_compact_reset(asce_compact_t *f);
int asce_compact_apply(asce_compact_t *f, const float *in, float *out);
const char *asce_compact_config(void);

#endif
