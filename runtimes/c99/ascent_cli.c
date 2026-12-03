/* ascent_cli - standalone C99 agent: PICO v1/v2 policy + optional ASCE filter.
 *
 *   ascent_cli info  <model> [mode flags]
 *   ascent_cli run   <model> [mode flags] [--filter none|orig|compact] [--dump]
 *        stdin:  R            reset filter + policy state
 *                O v1 .. v55  one observation  -> stdout "action gate l0 l1 l2 l3 [| 50 filtered bits | h...]"
 *                Q            quit
 *   ascent_cli bench <model> [mode flags] [--filter ...] [--iters N]
 *   ascent_cli verify <model> <trace.bin> [mode flags] [--tol 1e-5]   PTRC trace check (sonapse-pico-c99 format)
 *   ascent_cli sizes
 *   ascent_cli selftest <model>     malformed-input rejection tests
 *
 * Mode flags (v0.3; the default is unchanged from v0.2 and is called "legacy"):
 *   --packed                 v0.2 flag, kept: v1 tensors stay packed (vendored kernel); v2 is expanded to FP32
 *   --mode legacy            FP32 unless --packed (v0.2 behaviour, the default)
 *   --mode expanded          every tensor expanded to FP32 at load (v1 and v2)
 *   --mode packed            v1: vendored packed kernel; v2: expanded (no vendored v2 kernel) - reported as such
 *   --mode packed-stream     v2: ASCENT native streaming kernel (ascent_stream.c); v1: vendored packed kernel
 *   --mode auto              packed-stream for v2, packed for v1
 *   --lazy-bias              packed-stream only: decode biases on demand instead of caching them as FP32
 *   --borrow                 packed-stream only: execute from the caller's file buffer without a copy (models a
 *                            flash/ROM-resident weight image; the buffer is then counted as flash, not heap RAM)
 * SPDX-License-Identifier: MIT */
#if !defined(_WIN32) && !defined(__APPLE__) && !defined(_POSIX_C_SOURCE)
/* clock_gettime/CLOCK_MONOTONIC and getrusage are POSIX, hidden by strict -std=c99 on glibc/musl.
 * 200809L matches the vendored sonapse-pico-c99 pico_cli.c (one macro value project-wide); 199309L is the
 * minimum for clock_gettime and also works - both were compiled and tested, see docs/EXTERNAL_REVIEW_RESPONSE.md.
 * Not defined on Apple: macOS exposes clock_gettime without it, and defining it hides rusage.ru_maxrss. */
#define _POSIX_C_SOURCE 200809L
#endif
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include "vendor/pico_runtime.h"
#include "ascent_v2.h"
#include "ascent_stream.h"
#include "asce_filter.h"

#ifdef _WIN32
#include <windows.h>
#define PSAPI_VERSION 2
#include <psapi.h>
static double now_s(void) { LARGE_INTEGER f, c; QueryPerformanceFrequency(&f); QueryPerformanceCounter(&c); return (double)c.QuadPart / (double)f.QuadPart; }
static long long proc_peak_bytes(void) {
    PROCESS_MEMORY_COUNTERS pmc;
    if (!GetProcessMemoryInfo(GetCurrentProcess(), &pmc, sizeof pmc)) return -1;
    return (long long)pmc.PeakWorkingSetSize;
}
#else
#include <time.h>
#include <sys/resource.h>
static double now_s(void) { struct timespec t; clock_gettime(CLOCK_MONOTONIC, &t); return t.tv_sec + 1e-9 * t.tv_nsec; }
static long long proc_peak_bytes(void) {
    struct rusage ru;
    if (getrusage(RUSAGE_SELF, &ru) != 0) return -1;
#ifdef __APPLE__
    return (long long)ru.ru_maxrss;          /* bytes on macOS */
#else
    return (long long)ru.ru_maxrss * 1024LL; /* kilobytes on Linux */
#endif
}
#endif

enum { F_NONE, F_ORIG, F_COMPACT };
enum { M_LEGACY, M_EXPANDED, M_PACKED, M_STREAM, M_AUTO };
static const char *MODE_NAMES[] = {"legacy", "expanded", "packed", "packed-stream", "auto"};

/* ---------------------------------------------------------------- runner: vendored agent or streaming agent */
typedef struct {
    int stream;                 /* 1 = ascent_stream kernel */
    int is_v2;
    const char *exec;           /* effective execution path, reported verbatim */
    pico_model_t m;
    pico_agent_t ag;
    ascent_stream_model_t sm;
    ascent_stream_agent_t sa;
    size_t file_bytes;
    uint8_t *borrowed;          /* file image kept alive for --borrow (stands in for flash) */
    uint32_t in_dim, out_dim, hidden;
} runner_t;

static uint8_t *read_file(const char *p, size_t *n) {
    FILE *f = fopen(p, "rb");
    if (!f) return NULL;
    fseek(f, 0, SEEK_END); long L = ftell(f); fseek(f, 0, SEEK_SET);
    if (L <= 0 || L > (64L << 20)) { fclose(f); return NULL; }
    uint8_t *b = (uint8_t *)malloc((size_t)L);
    if (b && fread(b, 1, (size_t)L, f) != (size_t)L) { free(b); b = NULL; }
    fclose(f); *n = (size_t)L; return b;
}

static int runner_load(const char *path, int mode, int packed_flag, int lazy_bias, int borrow, runner_t *r) {
    memset(r, 0, sizeof *r);
    size_t n; uint8_t *b = read_file(path, &n);
    if (!b) { fprintf(stderr, "error: cannot read %s\n", path); return 2; }
    r->is_v2 = n >= 4 && memcmp(b, "PIC2", 4) == 0;
    r->file_bytes = n;
    int stream = (mode == M_STREAM || mode == M_AUTO) && r->is_v2;
    pico_status_t st;
    if (stream) {
        ascent_bias_mode_t bm = lazy_bias ? ASCENT_BIAS_LAZY : ASCENT_BIAS_CACHE;
        if (borrow) { st = ascent_stream_load_borrowed(b, n, 1, bm, &r->sm); if (st == PICO_OK) { r->borrowed = b; b = NULL; } }
        else st = ascent_stream_load(b, n, 1, bm, &r->sm);
        r->exec = borrow ? (lazy_bias ? "v2-packed-stream-lazy-bias-borrowed" : "v2-packed-stream-borrowed")
                         : (lazy_bias ? "v2-packed-stream-lazy-bias" : "v2-packed-stream");
    } else {
        int packed = (mode == M_LEGACY && packed_flag) || mode == M_PACKED || mode == M_STREAM || mode == M_AUTO;
        st = ascent_load_any(b, n, packed ? PICO_MODE_PACKED : PICO_MODE_FP32, 1, &r->m);
        r->exec = r->is_v2 ? "v2-expanded-fp32" : (packed ? "v1-packed" : "v1-expanded-fp32");
    }
    free(b);
    if (st != PICO_OK) { fprintf(stderr, "error: %s (%d)\n", pico_strerror(st), (int)st); return 3; }
    r->stream = stream;
    if (stream) {
        r->in_dim = r->sm.in_dim; r->out_dim = r->sm.out_dim; r->hidden = r->sm.hidden;
        if (ascent_stream_agent_init(&r->sa, &r->sm) != PICO_OK) { ascent_stream_free(&r->sm); return 4; }
    } else {
        r->m.file_bytes = n;
        r->in_dim = r->m.in_dim; r->out_dim = r->m.out_dim; r->hidden = r->m.hidden;
        if (pico_agent_init(&r->ag, &r->m) != PICO_OK) { pico_model_free(&r->m); return 4; }
    }
    return 0;
}

static void runner_free(runner_t *r) {
    if (r->stream) { ascent_stream_agent_free(&r->sa); ascent_stream_free(&r->sm); free(r->borrowed); }
    else { pico_agent_free(&r->ag); pico_model_free(&r->m); }
}
static void runner_reset(runner_t *r) { if (r->stream) ascent_stream_agent_reset(&r->sa); else pico_agent_reset(&r->ag); }
static int runner_step(runner_t *r, const float *x, float *lg) {
    return r->stream ? ascent_stream_agent_step(&r->sa, x, lg) : pico_agent_step(&r->ag, x, lg);
}
static const float *runner_h(const runner_t *r) { return r->stream ? r->sa.h : r->ag.h; }
static uint32_t runner_state_dim(const runner_t *r) { return r->stream ? r->sm.hidden : r->ag.state_dim; }
static size_t runner_weight_bytes(const runner_t *r) { return r->stream ? ascent_stream_model_bytes(&r->sm) : pico_model_weight_bytes(&r->m); }
static size_t runner_agent_bytes(const runner_t *r) { return r->stream ? ascent_stream_agent_bytes(&r->sa) : pico_agent_state_bytes(&r->ag); }
static size_t runner_struct_bytes(const runner_t *r) {
    return r->stream ? sizeof(ascent_stream_model_t) : r->m.n_tensors * sizeof(pico_tensor_t) + sizeof(pico_model_t);
}

/* ---------------------------------------------------------------- filters */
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

/* ---------------------------------------------------------------- commands */
static int cmd_run(runner_t *r, int kind, int dump) {
    filt_reset(kind); runner_reset(r);
    char line[4096];
    float in[ASCE_OBS], x[ASCE_OBS], lg[256];
    while (fgets(line, sizeof line, stdin)) {
        if (line[0] == 'Q') break;
        if (line[0] == 'R') { filt_reset(kind); runner_reset(r); continue; }
        if (line[0] != 'O') { printf("E bad-command\n"); fflush(stdout); continue; }
        char *p = line + 1; int ok = 1;
        for (int i = 0; i < ASCE_OBS; i++) { char *e; in[i] = strtof(p, &e); if (e == p) { ok = 0; break; } p = e; }
        if (!ok) { printf("E bad-observation\n"); fflush(stdout); continue; }
        int g = filt_apply(kind, in, x);
        if (g < 0) { printf("E filter-budget\n"); fflush(stdout); continue; }
        int a = runner_step(r, x, lg);
        printf("%d %d", a, g);
        for (uint32_t k = 0; k < r->out_dim; k++) printf(" %.9g", lg[k]);
        if (dump) {
            const float *h = runner_h(r);
            printf(" | ");
            for (int i = 0; i < 50; i++) putchar(x[i] > 0.5f ? '1' : '0');
            printf(" |");
            for (uint32_t k = 0; k < runner_state_dim(r); k++) printf(" %.9g", h[k]);
        }
        printf("\n"); fflush(stdout);
    }
    return 0;
}

static int cmp_d(const void *a, const void *b) { double x = *(const double *)a, y = *(const double *)b; return (x > y) - (x < y); }

static int cmd_bench(runner_t *r, int kind, int iters) {
    if (r->in_dim != ASCE_OBS) { fprintf(stderr, "error: bench needs a %d-input model\n", ASCE_OBS); return 1; }
    double *t = (double *)malloc(sizeof(double) * (size_t)iters);
    if (!t) return 4;
    float in[ASCE_OBS], x[ASCE_OBS], lg[256];
    unsigned s = 12345u; volatile int sink = 0;
    for (int w = 0; w < 2000; w++) { for (int i = 0; i < ASCE_OBS; i++) { s = s * 1103515245u + 12345u; in[i] = (s >> 16) & 1 ? 1.f : 0.f; } sink += runner_step(r, in, lg); }
    double T0 = now_s();
    for (int it = 0; it < iters; it++) {
        if (it % 60 == 0) { filt_reset(kind); runner_reset(r); }
        for (int i = 0; i < 50; i++) { s = s * 1103515245u + 12345u; in[i] = ((s >> 16) % 7 == 0) ? 1.f : 0.f; }
        for (int i = 50; i < 55; i++) in[i] = 0.f;
        in[50 + (it % 4)] = 1.f;
        double a = now_s();
        filt_apply(kind, in, x);
        sink += runner_step(r, x, lg);
        t[it] = now_s() - a;
    }
    double tot = now_s() - T0;
    qsort(t, (size_t)iters, sizeof(double), cmp_d);
    double mean = 0; for (int i = 0; i < iters; i++) mean += t[i]; mean /= iters;
    printf("{\"iters\":%d,\"mean_us\":%.3f,\"median_us\":%.3f,\"p95_us\":%.3f,\"p99_us\":%.3f,\"throughput_steps_s\":%.1f,\"filter\":%d,\"mode\":\"%s\",\"exec\":\"%s\",\"process_peak_bytes\":%lld}\n",
           iters, mean * 1e6, t[iters / 2] * 1e6, t[(int)(iters * 0.95)] * 1e6, t[(int)(iters * 0.99)] * 1e6, iters / tot, kind,
           (!r->stream && r->m.mode == PICO_MODE_PACKED) || r->stream ? "packed" : "fp32", r->exec, proc_peak_bytes());
    free(t); (void)sink;
    return 0;
}

static uint32_t rd_u32(const uint8_t *p) { return (uint32_t)p[0] | ((uint32_t)p[1] << 8) | ((uint32_t)p[2] << 16) | ((uint32_t)p[3] << 24); }
static float rd_f32(const uint8_t *p) { uint32_t u = rd_u32(p); float f; memcpy(&f, &u, 4); return f; }

/* PTRC trace verification with the same semantics as sonapse-pico-c99 `pico_cli verify` (f1cea07): per step
 * the model sees the recorded observation, its argmax must equal the recorded action and every logit must be
 * within tol. Exit 0 only when all actions match and max |dlogit| < tol. */
static int cmd_verify(runner_t *r, const char *trace, double tol) {
    FILE *fp = fopen(trace, "rb");
    if (!fp) { fprintf(stderr, "error: cannot open trace %s\n", trace); return 2; }
    uint8_t hdr[16];
    if (fread(hdr, 1, 16, fp) != 16 || memcmp(hdr, "PTRC", 4) != 0) { fclose(fp); fprintf(stderr, "error: invalid PTRC header\n"); return 3; }
    uint32_t n_eps = rd_u32(hdr + 4), in_dim = rd_u32(hdr + 8), out_dim = rd_u32(hdr + 12);
    if (in_dim != r->in_dim || out_dim != r->out_dim || out_dim > 256) {
        fclose(fp); fprintf(stderr, "error: dim mismatch (trace %u->%u vs model %u->%u)\n", in_dim, out_dim, r->in_dim, r->out_dim); return 3;
    }
    size_t sb = (size_t)(in_dim + out_dim) * 4u + 4u;
    uint8_t *buf = (uint8_t *)malloc(sb);
    float *obs = (float *)malloc(in_dim * sizeof(float));
    float lg[256];
    if (!buf || !obs) { free(buf); free(obs); fclose(fp); return 4; }
    unsigned long long steps = 0, match = 0, nlog = 0; double maxe = 0, sume = 0; int ok = 1;
    unsigned succ = 0;
    for (uint32_t e = 0; e < n_eps && ok; e++) {
        uint8_t eh[12];
        if (fread(eh, 1, 12, fp) != 12) { ok = 0; break; }
        uint32_t ns = rd_u32(eh + 4);
        succ += rd_u32(eh + 8) != 0;
        runner_reset(r);
        for (uint32_t s = 0; s < ns; s++) {
            if (fread(buf, 1, sb, fp) != sb) { ok = 0; break; }
            for (uint32_t i = 0; i < in_dim; i++) obs[i] = rd_f32(buf + 4u * i);
            int a = runner_step(r, obs, lg);
            if ((uint32_t)a == rd_u32(buf + (size_t)(in_dim + out_dim) * 4u)) match++;
            for (uint32_t j = 0; j < out_dim; j++) {
                double d = fabs((double)lg[j] - (double)rd_f32(buf + (size_t)(in_dim + j) * 4u));
                if (d > maxe) maxe = d;
                sume += d; nlog++;
            }
            steps++;
        }
    }
    free(buf); free(obs); fclose(fp);
    if (!ok) { fprintf(stderr, "error: truncated trace\n"); return 3; }
    int pass = match == steps && maxe < tol;
    printf("{\"episodes\":%u,\"trace_successes\":%u,\"steps\":%llu,\"action_matches\":%llu,\"max_abs_logit_err\":%.6e,"
           "\"mean_abs_logit_err\":%.6e,\"tol\":%g,\"exec\":\"%s\",\"pass\":%s}\n",
           n_eps, succ, steps, match, maxe, nlog ? sume / (double)nlog : 0.0, tol, r->exec, pass ? "true" : "false");
    return pass ? 0 : 1;
}

static int expect_fail(const uint8_t *b, size_t n, const char *what) {
    pico_model_t m;
    pico_status_t st = ascent_load_any(b, n, PICO_MODE_PACKED, 1, &m);
    if (st == PICO_OK) { pico_model_free(&m); printf("FAIL %s accepted\n", what); return 1; }
    printf("PASS %s rejected (%s)\n", what, pico_strerror(st));
    if (n >= 4 && memcmp(b, "PIC2", 4) == 0) {
        ascent_stream_model_t sm;
        st = ascent_stream_load(b, n, 1, ASCENT_BIAS_CACHE, &sm);
        if (st == PICO_OK) { ascent_stream_free(&sm); printf("FAIL %s accepted by stream loader\n", what); return 1; }
        printf("PASS %s rejected by stream loader (%s)\n", what, pico_strerror(st));
    }
    return 0;
}

static int cmd_selftest(const char *path) {
    size_t n; uint8_t *b = read_file(path, &n);
    if (!b) return 2;
    int fails = 0;
    uint8_t *c = (uint8_t *)malloc(n);
    if (!c) { free(b); return 4; }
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
    if (n >= 4 && memcmp(b, "PIC2", 4) == 0) {
        ascent_stream_model_t sm;
        if (ascent_stream_load(b, n, 1, ASCENT_BIAS_LAZY, &sm) == PICO_OK) { printf("PASS original accepted by stream loader\n"); ascent_stream_free(&sm); }
        else { printf("FAIL original rejected by stream loader\n"); fails++; }
    }
    free(c); free(b);
    printf("selftest %s\n", fails ? "FAILED" : "OK");
    return fails ? 1 : 0;
}

static int parse_mode(const char *s) {
    for (int i = 0; i < 5; i++) if (!strcmp(s, MODE_NAMES[i])) return i;
    return -1;
}

int main(int argc, char **argv) {
    if (argc < 2) { fprintf(stderr, "usage: ascent_cli info|run|bench|verify|sizes|selftest ...\n"); return 1; }
    const char *cmd = argv[1];
    if (!strcmp(cmd, "sizes")) {
        printf("{\"asce_orig_t\":%u,\"asce_compact_t\":%u,\"compact_config\":\"%s\",\"asce_max_steps\":%d,\"pico_agent_t\":%u,\"pico_model_t\":%u,"
               "\"ascent_stream_model_t\":%u,\"ascent_stream_agent_t\":%u}\n",
               (unsigned)sizeof(asce_orig_t), (unsigned)sizeof(asce_compact_t), asce_compact_config(), ASCE_MAX_STEPS,
               (unsigned)sizeof(pico_agent_t), (unsigned)sizeof(pico_model_t),
               (unsigned)sizeof(ascent_stream_model_t), (unsigned)sizeof(ascent_stream_agent_t));
        return 0;
    }
    if (argc < 3) { fprintf(stderr, "missing model path\n"); return 1; }
    if (!strcmp(cmd, "selftest")) return cmd_selftest(argv[2]);
    int packed = 0, dump = 0, kind = F_NONE, iters = 200000, mode = M_LEGACY, lazy = 0, borrow = 0;
    double tol = 1e-5;
    const char *trace = NULL;
    int first_opt = 3;
    if (!strcmp(cmd, "verify")) {
        if (argc < 4) { fprintf(stderr, "usage: ascent_cli verify <model> <trace.bin> [--mode M] [--packed] [--lazy-bias] [--tol T]\n"); return 1; }
        trace = argv[3]; first_opt = 4;
    }
    for (int i = first_opt; i < argc; i++) {
        if (!strcmp(argv[i], "--packed")) packed = 1;
        else if (!strcmp(argv[i], "--dump")) dump = 1;
        else if (!strcmp(argv[i], "--lazy-bias")) lazy = 1;
        else if (!strcmp(argv[i], "--borrow")) borrow = 1;
        else if (!strcmp(argv[i], "--filter") && i + 1 < argc) kind = parse_filter(argv[++i]);
        else if (!strcmp(argv[i], "--iters") && i + 1 < argc) iters = atoi(argv[++i]);
        else if (!strcmp(argv[i], "--tol") && i + 1 < argc) tol = atof(argv[++i]);
        else if (!strcmp(argv[i], "--mode") && i + 1 < argc) {
            mode = parse_mode(argv[++i]);
            if (mode < 0) { fprintf(stderr, "error: unknown --mode %s (legacy|expanded|packed|packed-stream|auto)\n", argv[i]); return 1; }
        }
    }
    if (iters < 100) iters = 100;
    if (packed && mode == M_LEGACY) mode = M_LEGACY; /* --packed keeps its v0.2 meaning */
    runner_t r;
    int rc = runner_load(argv[2], mode, packed, lazy, borrow, &r);
    if (rc) return rc;
    if (!strcmp(cmd, "info")) {
        printf("{\"file_bytes\":%u,\"hidden\":%u,\"in_dim\":%u,\"out_dim\":%u,\"mode\":\"%s\",\"exec\":\"%s\",\"weight_ram_bytes\":%u,"
               "\"bias_cache_bytes\":%u,\"agent_state_scratch_bytes\":%u,\"recurrent_state_bytes\":%u,\"tensor_descriptor_bytes\":%u,"
               "\"filter_orig_bytes\":%u,\"filter_compact_bytes\":%u,\"flash_weight_bytes\":%u,\"process_peak_bytes\":%lld}\n",
               (unsigned)r.file_bytes, r.hidden, r.in_dim, r.out_dim,
               r.stream ? "packed" : (r.m.mode == PICO_MODE_PACKED ? "packed" : "fp32"), r.exec,
               (unsigned)runner_weight_bytes(&r), (unsigned)(r.stream ? ascent_stream_bias_cache_bytes(&r.sm) : 0),
               (unsigned)runner_agent_bytes(&r), (unsigned)(runner_state_dim(&r) * sizeof(float)),
               (unsigned)runner_struct_bytes(&r),
               (unsigned)sizeof(asce_orig_t), (unsigned)sizeof(asce_compact_t),
               (unsigned)(r.borrowed ? r.file_bytes : 0), proc_peak_bytes());
    } else if (!strcmp(cmd, "run")) rc = cmd_run(&r, kind, dump);
    else if (!strcmp(cmd, "bench")) rc = cmd_bench(&r, kind, iters);
    else if (!strcmp(cmd, "verify")) rc = cmd_verify(&r, trace, tol);
    else { fprintf(stderr, "unknown command\n"); rc = 1; }
    runner_free(&r);
    (void)filt_bytes;
    return rc;
}
