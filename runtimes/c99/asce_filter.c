/* ASCE filters - see asce_filter.h. SPDX-License-Identifier: MIT */
#include "asce_filter.h"
#include <string.h>

static const int DY[4] = {-1, 1, 0, 0}, DX[4] = {0, 0, -1, 1};

static int last_action(const float *in) {
    for (int a = 0; a < 4; a++) if (in[50 + a] > 0.5f) return a;
    return -1;
}

/* ===================== original algorithm, sparse table (512 slots by default) ===================== */
#define SLOT_MASK ((unsigned)ASCE_ORIG_SLOTS - 1u)
static unsigned slot_of(unsigned key) { return (key * 2654435761u) >> (32 - ASCE_ORIG_SLOT_BITS) & SLOT_MASK; }

static asce_cell_t *find_cell(asce_orig_t *f, int y, int x) {
    unsigned key = (unsigned)(ASCE_ORIG_STRIDE * y + x + 1), i = slot_of(key);
    for (int n = 0; n < ASCE_ORIG_SLOTS; n++, i = (i + 1) & SLOT_MASK) {
        if (f->slot[i].key == key) return &f->slot[i];
        if (f->slot[i].key == 0) return NULL;
    }
    return NULL;
}

static asce_cell_t *get_cell(asce_orig_t *f, int y, int x) {
    unsigned key = (unsigned)(ASCE_ORIG_STRIDE * y + x + 1), i = slot_of(key);
    for (int n = 0; n < ASCE_ORIG_SLOTS; n++, i = (i + 1) & SLOT_MASK) {
        if (f->slot[i].key == key) return &f->slot[i];
        if (f->slot[i].key == 0) {
            memset(&f->slot[i], 0, sizeof f->slot[i]);
            f->slot[i].key = (uint16_t)key;
            return &f->slot[i];
        }
    }
    return NULL; /* unreachable within the ASCE_MAX_STEPS contract (<= 25 + 5*MAX_STEPS cells < 0.62 * slots) */
}

void asce_orig_reset(asce_orig_t *f) { memset(f, 0, sizeof *f); f->y = f->x = ASCE_ORIG_ORIGIN; }

int asce_orig_apply(asce_orig_t *f, const float *in, float *out) {
    asce_cell_t *c[25];
    int i, j;
    if (f->t >= ASCE_MAX_STEPS) return -1;
    f->t++;
    memcpy(out, in, ASCE_OBS * sizeof(float));
    int a = last_action(in);
    if (a >= 0) {
        int ny = f->y + DY[a], nx = f->x + DX[a];
        asce_cell_t *t = find_cell(f, ny, nx);
        int wall = t && t->wc > 0 && 2 * t->ws >= t->wc;
        if (!wall) { f->y = ny; f->x = nx; }
    }
    for (i = 0; i < 5; i++) for (j = 0; j < 5; j++) {
        c[i * 5 + j] = get_cell(f, f->y + i - 2, f->x + j - 2);
        if (!c[i * 5 + j]) return -1;
    }
    c[12]->vis = 1;
    if (in[12] > 0.5f || in[25 + 12] > 0.5f) f->noisy = 1;
    if (!f->noisy) {
        for (i = 0; i < 25; i++) {
            int ow = in[i] > 0.5f, orr = in[25 + i] > 0.5f;
            if (c[i]->wc >= 1 && ow != (2 * c[i]->ws >= c[i]->wc)) f->noisy = 1;
            if (!c[i]->vis && c[i]->rc >= 1 && orr != (2 * c[i]->rs >= c[i]->rc)) f->noisy = 1;
        }
    }
    for (i = 0; i < 25; i++) {
        asce_cell_t *k = c[i];
        if (i == 12) { k->ws = 0; k->wc = 100; k->rs = 0; k->rc = 100; continue; }
        k->ws += in[i] > 0.5f; k->wc++;
        if (k->vis) { k->rs = 0; k->rc = 100; }
        else { k->rs += in[25 + i] > 0.5f; k->rc++; }
    }
    if (!f->noisy) return 0;
    for (i = 0; i < 25; i++) {
        asce_cell_t *k = c[i];
        int wall = (i != 12) && 2 * k->ws >= k->wc;
        int res = (i != 12) && !k->vis && !wall && k->rs >= 2 && 20 * k->rs >= 7 * k->rc;
        out[i] = (float)wall; out[25 + i] = (float)res;
    }
    return 1;
}

/* ===================== compact torus gate ===================== */
#define WCAP ((1u << ASCE_WB) - 1u)
#define RCAP ((1u << ASCE_RB) - 1u)
#define F_WS 0
#define F_WC ((ASCE_WB) == 1 ? 1 : ASCE_WB)
#define F_RS (ASCE_WALL_BITS)
#define F_RC (ASCE_WALL_BITS + ASCE_RB)
#define F_VIS (ASCE_WALL_BITS + 2 * ASCE_RB)

static unsigned getb(const asce_compact_t *f, unsigned cell, unsigned off, unsigned w) {
    unsigned v = 0, p = cell * ASCE_CELL_BITS + off;
    for (unsigned k = 0; k < w; k++, p++) v |= (unsigned)((f->bits[p >> 3] >> (p & 7)) & 1u) << k;
    return v;
}
static void setb(asce_compact_t *f, unsigned cell, unsigned off, unsigned w, unsigned v) {
    unsigned p = cell * ASCE_CELL_BITS + off;
    for (unsigned k = 0; k < w; k++, p++) {
        if ((v >> k) & 1u) f->bits[p >> 3] |= (uint8_t)(1u << (p & 7));
        else f->bits[p >> 3] &= (uint8_t)~(1u << (p & 7));
    }
}
#define WSW ((ASCE_WB) == 1 ? 1 : ASCE_WB)
static unsigned cell_idx(int y, int x) { return (unsigned)(((y % ASCE_T) + ASCE_T) % ASCE_T) * ASCE_T + (unsigned)(((x % ASCE_T) + ASCE_T) % ASCE_T); }
static int wall_belief(const asce_compact_t *f, unsigned c) {
    if (getb(f, c, F_VIS, 1)) return 0;
    unsigned ws = getb(f, c, F_WS, WSW), wc = getb(f, c, F_WC, WSW);
    if (ASCE_WB == 1) return wc > 0 && ws > 0;
    return wc > 0 && 2 * ws >= wc;
}
static void halve(unsigned *s, unsigned *c, unsigned cap, unsigned num, unsigned den) {
    if (*c < cap) return;
    int above = (*s) * den >= (*c) * num;
    *c = (*c + 1) / 2;
    *s = above ? (*s + 1) / 2 : *s / 2;
}

void asce_compact_reset(asce_compact_t *f) { memset(f, 0, sizeof *f); }

const char *asce_compact_config(void) {
#define STR2(x) #x
#define STR(x) STR2(x)
    return "T=" STR(ASCE_T) " WB=" STR(ASCE_WB) " RB=" STR(ASCE_RB);
}

int asce_compact_apply(asce_compact_t *f, const float *in, float *out) {
    unsigned c[25];
    int i;
    memcpy(out, in, ASCE_OBS * sizeof(float));
    if (f->t < 255) f->t++;
    int a = last_action(in);
    if (a >= 0) {
        int ny = (f->y + DY[a] + ASCE_T) % ASCE_T, nx = (f->x + DX[a] + ASCE_T) % ASCE_T;
        if (!wall_belief(f, cell_idx(ny, nx))) { f->y = (uint8_t)ny; f->x = (uint8_t)nx; }
    }
    for (i = 0; i < 25; i++) c[i] = cell_idx(f->y + i / 5 - 2, f->x + i % 5 - 2);
    setb(f, c[12], F_VIS, 1, 1);
    if (in[12] > 0.5f || in[25 + 12] > 0.5f) f->noisy = 1;
    if (!f->noisy) {
        for (i = 0; i < 25; i++) {
            unsigned ow = in[i] > 0.5f, orr = in[25 + i] > 0.5f;
            unsigned vis = getb(f, c[i], F_VIS, 1);
            unsigned known = vis || getb(f, c[i], F_WC, WSW) >= 1;
            if (known && ow != (unsigned)wall_belief(f, c[i])) f->noisy = 1;
#if ASCE_RB > 0
            unsigned rs = getb(f, c[i], F_RS, ASCE_RB), rc = getb(f, c[i], F_RC, ASCE_RB);
            if (!vis && rc >= 1 && orr != (2 * rs >= rc)) f->noisy = 1;
#else
            (void)orr;
#endif
        }
    }
    for (i = 0; i < 25; i++) {
        unsigned ow = in[i] > 0.5f, orr = in[25 + i] > 0.5f;
        unsigned vis = getb(f, c[i], F_VIS, 1);
#if ASCE_WB == 1
        setb(f, c[i], F_WS, 1, ow); setb(f, c[i], F_WC, 1, 1);
#else
        unsigned ws = getb(f, c[i], F_WS, ASCE_WB), wc = getb(f, c[i], F_WC, ASCE_WB);
        halve(&ws, &wc, WCAP, 1, 2);
        setb(f, c[i], F_WS, ASCE_WB, ws + ow); setb(f, c[i], F_WC, ASCE_WB, wc + 1);
#endif
#if ASCE_RB > 0
        unsigned rs = getb(f, c[i], F_RS, ASCE_RB), rc = getb(f, c[i], F_RC, ASCE_RB);
        halve(&rs, &rc, RCAP, 7, 20);
        if (vis) { rs = 0; rc = 0; } else { rs += orr; rc += 1; }
        setb(f, c[i], F_RS, ASCE_RB, rs); setb(f, c[i], F_RC, ASCE_RB, rc);
#else
        (void)orr;
#endif
    }
    if (!f->noisy) return 0;
    for (i = 0; i < 25; i++) {
        unsigned vis = getb(f, c[i], F_VIS, 1);
        int wall = wall_belief(f, c[i]);
#if ASCE_RB > 0
        unsigned rs = getb(f, c[i], F_RS, ASCE_RB), rc = getb(f, c[i], F_RC, ASCE_RB);
        int res = rs >= 2 && 20 * rs >= 7 * rc;
#else
        int res = in[25 + i] > 0.5f;
#endif
        res = res && !vis && !wall;
        if (i == 12) { wall = 0; res = 0; }
        out[i] = (float)wall; out[25 + i] = (float)res;
    }
    return 1;
}
