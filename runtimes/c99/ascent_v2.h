/* PICO v2 loader (ASCENT). Decodes a v2 container into a pico_model_t (PICO_MODE_FP32 tensors) usable with the
 * vendored sonapse-pico-c99 agent API. SPDX-License-Identifier: MIT */
#ifndef ASCENT_V2_H
#define ASCENT_V2_H
#include "vendor/pico_runtime.h"
pico_status_t ascent_load_v2(const uint8_t *buf, size_t len, int verify, pico_model_t *out);
/* v1 or v2 by magic; mode applies to v1 only (v2 is always dequantised to FP32 at load) */
pico_status_t ascent_load_any(const uint8_t *buf, size_t len, pico_mode_t mode, int verify, pico_model_t *out);
#endif
