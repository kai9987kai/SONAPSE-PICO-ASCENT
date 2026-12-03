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
/* Episode-length contract of asce_orig_t. Default 60 (v0.1/v0.2 behaviour, byte-identical state layout).
 * v0.3: compile with -DASCE_MAX_STEPS=N (N <= 120) for longer horizons (big15 = 90, big17 = 120 steps); the
 * sparse table and coordinate keys then widen automatically so no cell key can alias (see ASCE_ORIG_*). */
#ifndef ASCE_MAX_STEPS
#define ASCE_MAX_STEPS 60
#endif
#if ASCE_MAX_STEPS < 1 || ASCE_MAX_STEPS > 120
#error "ASCE_MAX_STEPS must be in 1..120"
#endif
/* Dead-reckoned coordinates start at ORIGIN and move <= MAX_STEPS cells, view radius 2: keys stay unique when
 * ORIGIN - MAX_STEPS - 2 >= 0 and ORIGIN + MAX_STEPS + 2 < STRIDE. Distinct cells touched <= 25 + 5*MAX_STEPS. */
#if ASCE_MAX_STEPS <= 61
#define ASCE_ORIG_ORIGIN 64
#define ASCE_ORIG_STRIDE 128
#define ASCE_ORIG_SLOT_BITS 9
#else
#define ASCE_ORIG_ORIGIN 128
#define ASCE_ORIG_STRIDE 256
#define ASCE_ORIG_SLOT_BITS 10
#endif
#define ASCE_ORIG_SLOTS (1 << ASCE_ORIG_SLOT_BITS)

/* ---------------- original algorithm, sparse table ---------------- */
typedef struct { uint16_t key; uint8_t ws, wc, rs, rc, vis; } asce_cell_t;
typedef struct {
    asce_cell_t slot[ASCE_ORIG_SLOTS];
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
