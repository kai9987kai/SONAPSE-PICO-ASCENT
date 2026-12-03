/* ASCENT native streaming kernel for PICO v2 GRU policies.
 *
 * Weights stay in their packed v2 form (2/3/4/8-bit LSB-first codes + f16 row scales, or f16/f32) inside one
 * retained copy of the file payload; every matrix-vector product decodes codes on the fly. Nothing is expanded
 * to a float32 weight matrix.
 *
 * Bias handling (ASCENT v0.3):
 *   ASCENT_BIAS_CACHE (reference)  b_ih, b_hh, head_b decoded once to float32 at load (same as the vendored
 *                                  sonapse-pico-c99 runtime after upstream commit f1cea07).
 *   ASCENT_BIAS_LAZY  (optional)   biases decoded element by element from the packed payload at every step;
 *                                  saves the float32 bias cache, costs a few decodes per row.
 * Both modes compute w = (float)code * (float)scale and accumulate in the same order as the FP32 path, so they
 * are expected to match it exactly; the tests measure, rather than assume, this.
 * SPDX-License-Identifier: MIT */
#ifndef ASCENT_STREAM_H
#define ASCENT_STREAM_H
#include <stddef.h>
#include <stdint.h>
#include "vendor/pico_runtime.h"

typedef enum { ASCENT_BIAS_CACHE = 0, ASCENT_BIAS_LAZY = 1 } ascent_bias_mode_t;

typedef struct {
    uint8_t code;              /* 2,3,4,8 quantised; 16 f16; 32 f32 */
    uint32_t rows, cols;
    const uint8_t *scales;     /* rows x f16 (quantised codes only) */
    const uint8_t *data;       /* codes / values */
    size_t data_bytes;
} ascent_stensor_t;

typedef struct {
    uint32_t in_dim, hidden, out_dim;
    ascent_bias_mode_t bias_mode;
    const uint8_t *buf;        /* file bytes (packed payload lives here) */
    size_t buf_len;
    int owns_buf;              /* 1: heap copy made at load; 0: borrowed (e.g. const array in flash/ROM) */
    ascent_stensor_t t[6];     /* w_ih w_hh b_ih b_hh head_w head_b */
    float *bias_f32[3];        /* cache mode only: b_ih, b_hh, head_b */
} ascent_stream_model_t;

typedef struct {
    const ascent_stream_model_t *m;
    float *h, *gi, *gh, *logits;
} ascent_stream_agent_t;

/* buf must be a PICO v2 container; it is copied. Returns PICO_OK or a pico_status_t error. */
pico_status_t ascent_stream_load(const uint8_t *buf, size_t len, int verify, ascent_bias_mode_t bias_mode,
                                 ascent_stream_model_t *out);
/* Borrowed variant: no copy; buf must stay valid and unchanged while the model is used (flash-resident weights). */
pico_status_t ascent_stream_load_borrowed(const uint8_t *buf, size_t len, int verify, ascent_bias_mode_t bias_mode,
                                          ascent_stream_model_t *out);
void ascent_stream_free(ascent_stream_model_t *m);
/* persistent heap bytes held by the model (retained file copy when owned + bias cache) */
size_t ascent_stream_model_bytes(const ascent_stream_model_t *m);
size_t ascent_stream_bias_cache_bytes(const ascent_stream_model_t *m);
pico_status_t ascent_stream_agent_init(ascent_stream_agent_t *a, const ascent_stream_model_t *m);
void ascent_stream_agent_reset(ascent_stream_agent_t *a);
int ascent_stream_agent_step(ascent_stream_agent_t *a, const float *obs, float *logits_out);
void ascent_stream_agent_free(ascent_stream_agent_t *a);
size_t ascent_stream_agent_bytes(const ascent_stream_agent_t *a);
#endif
