/* SPDX-License-Identifier: MIT */
#include "ascent_v2.h"
#include <stdlib.h>
#include <string.h>

static const char *NAMES[6] = {"w_ih", "w_hh", "b_ih", "b_hh", "head_w", "head_b"};

static uint16_t rd16(const uint8_t *p) { return (uint16_t)(p[0] | (p[1] << 8)); }
static float rdf32(const uint8_t *p) { uint32_t u = (uint32_t)p[0] | ((uint32_t)p[1] << 8) | ((uint32_t)p[2] << 16) | ((uint32_t)p[3] << 24); float f; memcpy(&f, &u, 4); return f; }

static size_t tensor_bytes(unsigned code, uint32_t rows, uint32_t cols) {
    size_t n = (size_t)rows * cols;
    if (code == 32) return 4 * n;
    if (code == 16) return 2 * n;
    return 2u * rows + (n * code + 7) / 8;
}

pico_status_t ascent_load_v2(const uint8_t *buf, size_t len, int verify, pico_model_t *m) {
    if (!buf || !m) return PICO_ERR_ARG;
    memset(m, 0, sizeof *m);
    if (len < 16 + 8) return PICO_ERR_FORMAT;
    if (memcmp(buf, "PIC2", 4) != 0) return PICO_ERR_FORMAT;
    if (buf[4] != 2) return PICO_ERR_UNSUPPORTED;
    if (buf[5] != 0 || buf[13] != 0) return PICO_ERR_UNSUPPORTED;
    uint32_t in_dim = rd16(buf + 6), H = rd16(buf + 8), out_dim = rd16(buf + 10), nt = buf[12];
    if (nt != 6 || in_dim == 0 || in_dim > 4096 || H == 0 || H > 4096 || out_dim == 0 || out_dim > 256) return PICO_ERR_FORMAT;
    if (16 + 6 * nt > len - 8) return PICO_ERR_FORMAT;
    if (verify) {
        uint8_t d[32];
        pico_sha256(buf, len - 8, d);
        if (memcmp(d, buf + len - 8, 8) != 0) return PICO_ERR_CHECKSUM;
    }
    uint32_t er[6] = {3 * H, 3 * H, 1, 1, out_dim, 1}, ec[6] = {in_dim, H, 3 * H, 3 * H, H, out_dim};
    m->tensors = (pico_tensor_t *)calloc(6, sizeof(pico_tensor_t));
    if (!m->tensors) return PICO_ERR_NOMEM;
    m->n_tensors = 6;
    size_t off = 16 + 6 * nt, end = len - 8;
    for (uint32_t k = 0; k < nt; k++) {
        const uint8_t *d = buf + 16 + 6 * k;
        unsigned id = d[0], code = d[1];
        uint32_t rows = rd16(d + 2), cols = rd16(d + 4);
        if (id != k || rows != er[k] || cols != ec[k]) { pico_model_free(m); return PICO_ERR_FORMAT; }
        if (!(code == 2 || code == 3 || code == 4 || code == 8 || code == 16 || code == 32)) { pico_model_free(m); return PICO_ERR_FORMAT; }
        size_t nb = tensor_bytes(code, rows, cols);
        if (nb > end - off) { pico_model_free(m); return PICO_ERR_FORMAT; }
        pico_tensor_t *t = &m->tensors[k];
        strncpy(t->name, NAMES[k], sizeof t->name - 1);
        t->dtype = PICO_DTYPE_F32; t->rows = rows; t->cols = cols; t->raw_nbytes = nb;
        size_t n = (size_t)rows * cols;
        t->f32 = (float *)malloc(n * sizeof(float));
        if (!t->f32) { pico_model_free(m); return PICO_ERR_NOMEM; }
        const uint8_t *p = buf + off;
        if (code == 32) { for (size_t i = 0; i < n; i++) t->f32[i] = rdf32(p + 4 * i); }
        else if (code == 16) { for (size_t i = 0; i < n; i++) t->f32[i] = pico_f16_to_f32(rd16(p + 2 * i)); }
        else {
            const uint8_t *q = p + 2u * rows;
            for (uint32_t r = 0; r < rows; r++) {
                float sc = pico_f16_to_f32(rd16(p + 2u * r));
                for (uint32_t c = 0; c < cols; c++) {
                    size_t idx = (size_t)r * cols + c, bit = idx * code;
                    int v = 0;
                    for (unsigned b = 0; b < code; b++, bit++) v |= ((q[bit >> 3] >> (bit & 7)) & 1) << b;
                    if (v >= (1 << (code - 1))) v -= (1 << code);
                    t->f32[idx] = (float)v * sc;
                }
            }
        }
        off += nb;
    }
    if (off != end) { pico_model_free(m); return PICO_ERR_FORMAT; }
    m->kind = PICO_KIND_GRU; m->mode = PICO_MODE_FP32; m->in_dim = in_dim; m->hidden = H; m->out_dim = out_dim;
    m->file_bytes = len;
    m->w_ih = &m->tensors[0]; m->w_hh = &m->tensors[1]; m->b_ih = &m->tensors[2];
    m->b_hh = &m->tensors[3]; m->head_w = &m->tensors[4]; m->head_b = &m->tensors[5];
    return PICO_OK;
}

pico_status_t ascent_load_any(const uint8_t *buf, size_t len, pico_mode_t mode, int verify, pico_model_t *out) {
    if (len >= 4 && memcmp(buf, "PIC2", 4) == 0) return ascent_load_v2(buf, len, verify, out);
    return pico_load_buffer(buf, len, mode, verify, out);
}
