/* ASCENT native streaming kernel for PICO v2 (see ascent_stream.h). SPDX-License-Identifier: MIT */
#include "ascent_stream.h"
#include <math.h>
#include <stdlib.h>
#include <string.h>

static uint16_t rd16(const uint8_t *p) { return (uint16_t)(p[0] | (p[1] << 8)); }
static float rdf32(const uint8_t *p) {
    uint32_t u = (uint32_t)p[0] | ((uint32_t)p[1] << 8) | ((uint32_t)p[2] << 16) | ((uint32_t)p[3] << 24);
    float f; memcpy(&f, &u, 4); return f;
}

static size_t tensor_bytes(unsigned code, uint32_t rows, uint32_t cols) {
    size_t n = (size_t)rows * cols;
    if (code == 32) return 4 * n;
    if (code == 16) return 2 * n;
    return 2u * rows + (n * code + 7) / 8;
}

/* signed b-bit code at flat index idx (LSB-first). Reads at most two bytes, both inside the payload. */
static int code_at(const uint8_t *q, size_t idx, unsigned b) {
    size_t bit = idx * b, k = bit >> 3;
    unsigned sh = (unsigned)(bit & 7u);
    unsigned w = q[k];
    if (sh + b > 8u) w |= (unsigned)q[k + 1] << 8;
    int v = (int)((w >> sh) & ((1u << b) - 1u));
    if (v >= (1 << (b - 1))) v -= (1 << b);
    return v;
}

/* one decoded element; identical arithmetic to ascent_load_v2's FP32 expansion */
static float elem(const ascent_stensor_t *T, size_t idx) {
    if (T->code == 32) return rdf32(T->data + 4 * idx);
    if (T->code == 16) return pico_f16_to_f32(rd16(T->data + 2 * idx));
    float sc = pico_f16_to_f32(rd16(T->scales + 2u * (idx / T->cols)));
    return (float)code_at(T->data, idx, T->code) * sc;
}

static float row_dot(const ascent_stensor_t *W, uint32_t r, const float *x) {
    uint32_t cols = W->cols;
    size_t base = (size_t)r * cols;
    float acc = 0.0f;
    if (W->code == 32) {
        for (uint32_t c = 0; c < cols; c++) acc += rdf32(W->data + 4 * (base + c)) * x[c];
    } else if (W->code == 16) {
        for (uint32_t c = 0; c < cols; c++) acc += pico_f16_to_f32(rd16(W->data + 2 * (base + c))) * x[c];
    } else {
        float sc = pico_f16_to_f32(rd16(W->scales + 2u * r));
        unsigned b = W->code;
        for (uint32_t c = 0; c < cols; c++) {
            float w = (float)code_at(W->data, base + c, b) * sc;
            acc += w * x[c];
        }
    }
    return acc;
}

static pico_status_t load_impl(const uint8_t *buf, size_t len, int verify, ascent_bias_mode_t bias_mode, int borrow,
                               ascent_stream_model_t *m) {
    if (!buf || !m) return PICO_ERR_ARG;
    memset(m, 0, sizeof *m);
    if (len < 16 + 8) return PICO_ERR_FORMAT;
    if (memcmp(buf, "PIC2", 4) != 0) return PICO_ERR_FORMAT;
    if (buf[4] != 2) return PICO_ERR_UNSUPPORTED;
    if (buf[5] != 0 || buf[13] != 0) return PICO_ERR_UNSUPPORTED;
    uint32_t in_dim = rd16(buf + 6), H = rd16(buf + 8), out_dim = rd16(buf + 10), nt = buf[12];
    if (nt != 6 || in_dim == 0 || in_dim > 4096 || H == 0 || H > 4096 || out_dim == 0 || out_dim > 256)
        return PICO_ERR_FORMAT;
    if (16 + 6 * nt > len - 8) return PICO_ERR_FORMAT;
    if (verify) {
        uint8_t d[32];
        pico_sha256(buf, len - 8, d);
        if (memcmp(d, buf + len - 8, 8) != 0) return PICO_ERR_CHECKSUM;
    }
    if (borrow) {
        m->buf = buf; m->owns_buf = 0;
    } else {
        uint8_t *copy = (uint8_t *)malloc(len);
        if (!copy) return PICO_ERR_NOMEM;
        memcpy(copy, buf, len);
        m->buf = copy; m->owns_buf = 1;
    }
    m->buf_len = len;
    m->in_dim = in_dim; m->hidden = H; m->out_dim = out_dim; m->bias_mode = bias_mode;
    uint32_t er[6] = {3 * H, 3 * H, 1, 1, out_dim, 1}, ec[6] = {in_dim, H, 3 * H, 3 * H, H, out_dim};
    size_t off = 16 + 6 * nt, end = len - 8;
    for (uint32_t k = 0; k < nt; k++) {
        const uint8_t *d = m->buf + 16 + 6 * k;
        unsigned id = d[0], code = d[1];
        uint32_t rows = rd16(d + 2), cols = rd16(d + 4);
        if (id != k || rows != er[k] || cols != ec[k]) { ascent_stream_free(m); return PICO_ERR_FORMAT; }
        if (!(code == 2 || code == 3 || code == 4 || code == 8 || code == 16 || code == 32)) {
            ascent_stream_free(m); return PICO_ERR_FORMAT;
        }
        size_t nb = tensor_bytes(code, rows, cols);
        if (nb > end - off) { ascent_stream_free(m); return PICO_ERR_FORMAT; }
        ascent_stensor_t *t = &m->t[k];
        t->code = (uint8_t)code; t->rows = rows; t->cols = cols;
        if (code <= 8) { t->scales = m->buf + off; t->data = m->buf + off + 2u * rows; t->data_bytes = nb - 2u * rows; }
        else { t->scales = NULL; t->data = m->buf + off; t->data_bytes = nb; }
        off += nb;
    }
    if (off != end) { ascent_stream_free(m); return PICO_ERR_FORMAT; }
    if (bias_mode == ASCENT_BIAS_CACHE) {
        const int bid[3] = {2, 3, 5};
        for (int j = 0; j < 3; j++) {
            const ascent_stensor_t *T = &m->t[bid[j]];
            size_t n = (size_t)T->rows * T->cols;
            m->bias_f32[j] = (float *)malloc(n * sizeof(float));
            if (!m->bias_f32[j]) { ascent_stream_free(m); return PICO_ERR_NOMEM; }
            for (size_t i = 0; i < n; i++) m->bias_f32[j][i] = elem(T, i);
        }
    }
    return PICO_OK;
}

pico_status_t ascent_stream_load(const uint8_t *buf, size_t len, int verify, ascent_bias_mode_t bias_mode,
                                 ascent_stream_model_t *m) {
    return load_impl(buf, len, verify, bias_mode, 0, m);
}

pico_status_t ascent_stream_load_borrowed(const uint8_t *buf, size_t len, int verify, ascent_bias_mode_t bias_mode,
                                          ascent_stream_model_t *m) {
    return load_impl(buf, len, verify, bias_mode, 1, m);
}

void ascent_stream_free(ascent_stream_model_t *m) {
    if (!m) return;
    if (m->owns_buf) free((void *)m->buf);
    for (int j = 0; j < 3; j++) free(m->bias_f32[j]);
    memset(m, 0, sizeof *m);
}

size_t ascent_stream_bias_cache_bytes(const ascent_stream_model_t *m) {
    if (!m || m->bias_mode != ASCENT_BIAS_CACHE) return 0;
    return sizeof(float) * (6u * (size_t)m->hidden + m->out_dim);
}

size_t ascent_stream_model_bytes(const ascent_stream_model_t *m) {
    return m ? (m->owns_buf ? m->buf_len : 0) + ascent_stream_bias_cache_bytes(m) : 0;
}

pico_status_t ascent_stream_agent_init(ascent_stream_agent_t *a, const ascent_stream_model_t *m) {
    if (!a || !m) return PICO_ERR_ARG;
    memset(a, 0, sizeof *a);
    a->m = m;
    size_t H = m->hidden;
    a->h = (float *)calloc(H, sizeof(float));
    a->gi = (float *)malloc(3 * H * sizeof(float));
    a->gh = (float *)malloc(3 * H * sizeof(float));
    a->logits = (float *)calloc(m->out_dim, sizeof(float));
    if (!a->h || !a->gi || !a->gh || !a->logits) { ascent_stream_agent_free(a); return PICO_ERR_NOMEM; }
    return PICO_OK;
}

void ascent_stream_agent_reset(ascent_stream_agent_t *a) {
    if (a && a->h) memset(a->h, 0, (size_t)a->m->hidden * sizeof(float));
}

static float bias_at(const ascent_stream_model_t *m, int j, uint32_t i) {
    static const int bid[3] = {2, 3, 5};
    if (m->bias_mode == ASCENT_BIAS_CACHE) return m->bias_f32[j][i];
    return elem(&m->t[bid[j]], i);
}

static double sigmoid_d(double x) { return 1.0 / (1.0 + exp(-x)); }

int ascent_stream_agent_step(ascent_stream_agent_t *a, const float *obs, float *logits_out) {
    const ascent_stream_model_t *m = a->m;
    uint32_t H = m->hidden;
    for (uint32_t r = 0; r < 3u * H; r++) {
        a->gi[r] = row_dot(&m->t[0], r, obs) + bias_at(m, 0, r);
        a->gh[r] = row_dot(&m->t[1], r, a->h) + bias_at(m, 1, r);
    }
    for (uint32_t i = 0; i < H; i++) {
        double r = sigmoid_d((double)a->gi[i] + (double)a->gh[i]);
        double z = sigmoid_d((double)a->gi[H + i] + (double)a->gh[H + i]);
        double n = tanh((double)a->gi[2u * H + i] + r * (double)a->gh[2u * H + i]);
        a->h[i] = (float)((1.0 - z) * n + z * (double)a->h[i]);
    }
    int best = 0;
    for (uint32_t k = 0; k < m->out_dim; k++) {
        a->logits[k] = row_dot(&m->t[4], k, a->h) + bias_at(m, 2, k);
        if (a->logits[k] > a->logits[best]) best = (int)k;
    }
    if (logits_out) memcpy(logits_out, a->logits, (size_t)m->out_dim * sizeof(float));
    return best;
}

void ascent_stream_agent_free(ascent_stream_agent_t *a) {
    if (!a) return;
    free(a->h); free(a->gi); free(a->gh); free(a->logits);
    memset(a, 0, sizeof *a);
}

size_t ascent_stream_agent_bytes(const ascent_stream_agent_t *a) {
    return a && a->m ? sizeof(float) * (7u * (size_t)a->m->hidden + a->m->out_dim) : 0;
}
