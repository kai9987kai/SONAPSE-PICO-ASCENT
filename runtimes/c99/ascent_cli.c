/* ascent_cli - standalone C99 agent: PICO v1/v2 policy + optional ASCE filter.
 *
 *   ascent_cli info  <model> [--packed]
 *   ascent_cli run   <model> [--packed] [--filter none|orig|compact] [--dump]
 *        stdin:  R            reset filter + policy state
 *                O v1 .. v55  one observation  -> stdout "action gate l0 l1 l2 l3 [| 50 filtered bits | h...]"
 *                Q            quit
 *   ascent_cli bench <model> [--packed] [--filter ...] [--iters N]
 *   ascent_cli sizes
 *   ascent_cli selftest <model>     malformed-input rejection tests
 * SPDX-License-Identifier: MIT */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include "vendor/pico_runtime.h"
#include "ascent_v2.h"
#include "asce_filter.h"

#ifdef _WIN32
#include <windows.h>
static double now_s(void) { LARGE_INTEGER f, c; QueryPerformanceFrequency(&f); QueryPerformanceCounter(&c); return (double)c.QuadPart / (double)f.QuadPart; }
#else
#include <time.h>
static double now_s(void) { struct timespec t; clock_gettime(CLOCK_MONOTONIC, &t); return t.tv_sec + 1e-9 * t.tv_nsec; }
#endif

enum { F_NONE, F_ORIG, F_COMPACT };

static uint8_t *read_file(const char *p, size_t *n) {
    FILE *f = fopen(p, "rb");
    if (!f) return NULL;
    fseek(f, 0, SEEK_END); long L = ftell(f); fseek(f, 0, SEEK_SET);
    if (L <= 0 || L > (64L << 20)) { fclose(f); return NULL; }
    uint8_t *b = (uint8_t *)malloc((size_t)L);
    if (b && fread(b, 1, (size_t)L, f) != (size_t)L) { free(b); b = NULL; }
    fclose(f); *n = (size_t)L; return b;
}

static int load(const char *path, int packed, pico_model_t *m) {
    size_t n; uint8_t *b = read_file(path, &n);
    if (!b) { fprintf(stderr, "error: cannot read %s\n", path); return 2; }
    pico_status_t st = ascent_load_any(b, n, packed ? PICO_MODE_PACKED : PICO_MODE_FP32, 1, m);
    free(b);
    if (st != PICO_OK) { fprintf(stderr, "error: %s (%d)\n", pico_strerror(st), (int)st); return 3; }
    m->file_bytes = n;
    return 0;
}

static int parse_filter(const char *s) {
    if (!strcmp(s, "orig")) return F_ORIG;
    if (!strcmp(s, "compact")) return F_COMPACT;
    return F_NONE;
}

static asce_orig_t g_orig;
static asce_compact_t g_comp;

static int filt_apply(int kind, const float *in, float *out) {
    if (kind == F_ORIG) return asce_orig_apply(&g_orig, in, out);
    if (kind == F_COMPACT) return asce_compact_apply(&g_comp, in, out);
    memcpy(out, in, sizeof(float) * ASCE_OBS); return 0;
}
static void filt_reset(int kind) { if (kind == F_ORIG) asce_orig_reset(&g_orig); else if (kind == F_COMPACT) asce_compact_reset(&g_comp); }
static size_t filt_bytes(int kind) { return kind == F_ORIG ? sizeof(asce_orig_t) : kind == F_COMPACT ? sizeof(asce_compact_t) : 0; }

static int cmd_run(pico_model_t *m, int kind, int dump) {
    pico_agent_t ag;
    if (pico_agent_init(&ag, m) != PICO_OK) return 4;
    filt_reset(kind); pico_agent_reset(&ag);
    char line[4096];
    float in[ASCE_OBS], x[ASCE_OBS], lg[16];
    while (fgets(line, sizeof line, stdin)) {
        if (line[0] == 'Q') break;
        if (line[0] == 'R') { filt_reset(kind); pico_agent_reset(&ag); continue; }
        if (line[0] != 'O') { printf("E bad-command\n"); fflush(stdout); continue; }
        char *p = line + 1; int ok = 1;
        for (int i = 0; i < ASCE_OBS; i++) { char *e; in[i] = strtof(p, &e); if (e == p) { ok = 0; break; } p = e; }
        if (!ok) { printf("E bad-observation\n"); fflush(stdout); continue; }
        int g = filt_apply(kind, in, x);
        if (g < 0) { printf("E filter-budget\n"); fflush(stdout); continue; }
        int a = pico_agent_step(&ag, x, lg);
        printf("%d %d", a, g);
        for (uint32_t k = 0; k < m->out_dim; k++) printf(" %.9g", lg[k]);
        if (dump) {
            printf(" | ");
            for (int i = 0; i < 50; i++) putchar(x[i] > 0.5f ? '1' : '0');
            printf(" |");
            for (uint32_t k = 0; k < ag.state_dim; k++) printf(" %.9g", ag.h[k]);
        }
        printf("\n"); fflush(stdout);
    }
    pico_agent_free(&ag);
    return 0;
}

static int cmp_d(const void *a, const void *b) { double x = *(const double *)a, y = *(const double *)b; return (x > y) - (x < y); }

static int cmd_bench(pico_model_t *m, int kind, int iters) {
    pico_agent_t ag;
    if (pico_agent_init(&ag, m) != PICO_OK) return 4;
    double *t = (double *)malloc(sizeof(double) * (size_t)iters);
    float in[ASCE_OBS], x[ASCE_OBS], lg[16];
    unsigned s = 12345u; volatile int sink = 0;
    for (int w = 0; w < 2000; w++) { for (int i = 0; i < ASCE_OBS; i++) { s = s * 1103515245u + 12345u; in[i] = (s >> 16) & 1 ? 1.f : 0.f; } sink += pico_agent_step(&ag, in, lg); }
    double T0 = now_s();
    for (int it = 0; it < iters; it++) {
        if (it % 60 == 0) { filt_reset(kind); pico_agent_reset(&ag); }
        for (int i = 0; i < 50; i++) { s = s * 1103515245u + 12345u; in[i] = ((s >> 16) % 7 == 0) ? 1.f : 0.f; }
        for (int i = 50; i < 55; i++) in[i] = 0.f;
        in[50 + (it % 4)] = 1.f;
        double a = now_s();
        filt_apply(kind, in, x);
        sink += pico_agent_step(&ag, x, lg);
        t[it] = now_s() - a;
    }
    double tot = now_s() - T0;
    qsort(t, (size_t)iters, sizeof(double), cmp_d);
    double mean = 0; for (int i = 0; i < iters; i++) mean += t[i]; mean /= iters;
    printf("{\"iters\":%d,\"mean_us\":%.3f,\"median_us\":%.3f,\"p95_us\":%.3f,\"p99_us\":%.3f,\"throughput_steps_s\":%.1f,\"filter\":%d,\"mode\":\"%s\"}\n",
           iters, mean * 1e6, t[iters / 2] * 1e6, t[(int)(iters * 0.95)] * 1e6, t[(int)(iters * 0.99)] * 1e6, iters / tot, kind,
           m->mode == PICO_MODE_PACKED ? "packed" : "fp32");
    free(t); pico_agent_free(&ag); (void)sink;
    return 0;
}

static int expect_fail(const uint8_t *b, size_t n, const char *what) {
    pico_model_t m;
    pico_status_t st = ascent_load_any(b, n, PICO_MODE_PACKED, 1, &m);
    if (st == PICO_OK) { pico_model_free(&m); printf("FAIL %s accepted\n", what); return 1; }
    printf("PASS %s rejected (%s)\n", what, pico_strerror(st));
    return 0;
}

static int cmd_selftest(const char *path) {
    size_t n; uint8_t *b = read_file(path, &n);
    if (!b) return 2;
    int fails = 0;
    uint8_t *c = (uint8_t *)malloc(n);
    memcpy(c, b, n); c[n / 2] ^= 0x10; fails += expect_fail(c, n, "payload bit flip");
    memcpy(c, b, n); c[0] = 'X'; fails += expect_fail(c, n, "bad magic");
    fails += expect_fail(b, n / 2, "truncated half");
    fails += expect_fail(b, 20, "truncated header");
    fails += expect_fail(b, 0, "empty");
    memcpy(c, b, n); c[n - 1] ^= 1; fails += expect_fail(c, n, "checksum flip");
    memcpy(c, b, n); c[4] = 9; fails += expect_fail(c, n, "bad version");
    pico_model_t m;
    if (ascent_load_any(b, n, PICO_MODE_PACKED, 1, &m) == PICO_OK) { printf("PASS original accepted\n"); pico_model_free(&m); }
    else { printf("FAIL original rejected\n"); fails++; }
    free(c); free(b);
    printf("selftest %s\n", fails ? "FAILED" : "OK");
    return fails ? 1 : 0;
}

int main(int argc, char **argv) {
    if (argc < 2) { fprintf(stderr, "usage: ascent_cli info|run|bench|sizes|selftest ...\n"); return 1; }
    const char *cmd = argv[1];
    if (!strcmp(cmd, "sizes")) {
        printf("{\"asce_orig_t\":%u,\"asce_compact_t\":%u,\"compact_config\":\"%s\",\"pico_agent_t\":%u,\"pico_model_t\":%u}\n",
               (unsigned)sizeof(asce_orig_t), (unsigned)sizeof(asce_compact_t), asce_compact_config(),
               (unsigned)sizeof(pico_agent_t), (unsigned)sizeof(pico_model_t));
        return 0;
    }
    if (argc < 3) { fprintf(stderr, "missing model path\n"); return 1; }
    if (!strcmp(cmd, "selftest")) return cmd_selftest(argv[2]);
    int packed = 0, dump = 0, kind = F_NONE, iters = 200000;
    for (int i = 3; i < argc; i++) {
        if (!strcmp(argv[i], "--packed")) packed = 1;
        else if (!strcmp(argv[i], "--dump")) dump = 1;
        else if (!strcmp(argv[i], "--filter") && i + 1 < argc) kind = parse_filter(argv[++i]);
        else if (!strcmp(argv[i], "--iters") && i + 1 < argc) iters = atoi(argv[++i]);
    }
    if (iters < 100) iters = 100;
    pico_model_t m;
    int rc = load(argv[2], packed, &m);
    if (rc) return rc;
    if (!strcmp(cmd, "info")) {
        pico_agent_t ag; pico_agent_init(&ag, &m);
        printf("{\"file_bytes\":%u,\"hidden\":%u,\"in_dim\":%u,\"out_dim\":%u,\"mode\":\"%s\",\"weight_ram_bytes\":%u,"
               "\"agent_state_scratch_bytes\":%u,\"tensor_descriptor_bytes\":%u,\"filter_orig_bytes\":%u,\"filter_compact_bytes\":%u}\n",
               (unsigned)m.file_bytes, m.hidden, m.in_dim, m.out_dim, m.mode == PICO_MODE_PACKED ? "packed" : "fp32",
               (unsigned)pico_model_weight_bytes(&m), (unsigned)pico_agent_state_bytes(&ag),
               (unsigned)(m.n_tensors * sizeof(pico_tensor_t) + sizeof(pico_model_t)),
               (unsigned)sizeof(asce_orig_t), (unsigned)sizeof(asce_compact_t));
        pico_agent_free(&ag);
    } else if (!strcmp(cmd, "run")) rc = cmd_run(&m, kind, dump);
    else if (!strcmp(cmd, "bench")) rc = cmd_bench(&m, kind, iters);
    else { fprintf(stderr, "unknown command\n"); rc = 1; }
    pico_model_free(&m);
    (void)filt_bytes;
    return rc;
}
