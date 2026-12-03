/*
 * pico_cli.c — Inspector, trace parity verifier, benchmark & self-test CLI
 *              for the zero-dependency C99 .pico v1 runtime.
 *
 * Usage:
 *   pico_cli info     <model.pico> [--packed]
 *   pico_cli verify   <model.pico> <trace.bin> [--packed] [--tol 1e-5]
 *   pico_cli bench    <model.pico> [--packed] [--iters 20000]
 *   pico_cli selftest <model.pico>
 *
 * SPDX-License-Identifier: MIT
 */

#define _POSIX_C_SOURCE 200809L

#include "pico_runtime.h"

#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/resource.h>
#include <time.h>

static double now_sec(void) {
    struct timespec ts;
    clock_gettime(CLOCK_MONOTONIC, &ts);
    return (double)ts.tv_sec + (double)ts.tv_nsec * 1e-9;
}

static long peak_rss_kb(void) {
    struct rusage ru;
    if (getrusage(RUSAGE_SELF, &ru) != 0) return -1;
    return ru.ru_maxrss; /* Linux: kilobytes */
}

static uint32_t read_u32_le(const uint8_t *p) {
    return (uint32_t)p[0]
         | ((uint32_t)p[1] << 8)
         | ((uint32_t)p[2] << 16)
         | ((uint32_t)p[3] << 24);
}

static float read_f32_le(const uint8_t *p) {
    uint32_t u = read_u32_le(p);
    float f;
    memcpy(&f, &u, sizeof(f));
    return f;
}

static void print_hex(const uint8_t *b, size_t n) {
    for (size_t i = 0; i < n; i++) printf("%02x", b[i]);
}

static int cmd_info(const char *path, pico_mode_t mode) {
    pico_model_t m;
    pico_status_t st = pico_load_file(path, mode, 1, &m);
    if (st != PICO_OK) {
        fprintf(stderr, "error: failed to load %s: %s\n", path, pico_strerror(st));
        return 1;
    }

    pico_agent_t ag;
    st = pico_agent_init(&ag, &m);
    if (st != PICO_OK) {
        fprintf(stderr, "error: failed to init agent: %s\n", pico_strerror(st));
        pico_model_free(&m);
        return 1;
    }

    printf("file:         %s (%zu bytes)\n", path, m.file_bytes);
    printf("sha256:       "); print_hex(m.sha256, 32); printf(" (verified)\n");
    printf("mode:         %s\n", mode == PICO_MODE_PACKED ? "packed (on-the-fly dequant)" : "fp32 (dequant at load)");
    if (m.kind == PICO_KIND_GRU) {
        printf("model:        gru (in_dim=%u, hidden=%u, out_dim=%u)\n",
               m.in_dim, m.hidden, m.out_dim);
    } else {
        printf("model:        connectome (in_dim=%u, regions=%u, region_size=%u, edges=%u, out_dim=%u)\n",
               m.in_dim, m.regions, m.region_size, m.n_edges, m.out_dim);
    }
    if (m.meta_name[0] || m.meta_tag[0]) {
        printf("meta:         name=%s tag=%s\n", m.meta_name, m.meta_tag);
    }
    printf("weight_ram:   %zu bytes (%.2f KB)\n",
           pico_model_weight_bytes(&m), (double)pico_model_weight_bytes(&m) / 1024.0);
    printf("state_ram:    %zu bytes (%.2f KB)\n",
           pico_agent_state_bytes(&ag), (double)pico_agent_state_bytes(&ag) / 1024.0);
    printf("tensors (%u):\n", m.n_tensors);
    for (uint32_t i = 0; i < m.n_tensors; i++) {
        const pico_tensor_t *t = &m.tensors[i];
        printf("  %-10s %-4s [%4u, %4u]  disk=%7zu B\n",
               t->name, pico_dtype_name(t->dtype), t->rows, t->cols, t->raw_nbytes);
    }

    pico_agent_free(&ag);
    pico_model_free(&m);
    return 0;
}

static int cmd_verify(const char *model_path, const char *trace_path,
                      pico_mode_t mode, double tol) {
    pico_model_t m;
    pico_status_t st = pico_load_file(model_path, mode, 1, &m);
    if (st != PICO_OK) {
        fprintf(stderr, "error: load model failed: %s\n", pico_strerror(st));
        return 1;
    }

    pico_agent_t ag;
    st = pico_agent_init(&ag, &m);
    if (st != PICO_OK) {
        fprintf(stderr, "error: agent init failed: %s\n", pico_strerror(st));
        pico_model_free(&m);
        return 1;
    }

    FILE *fp = fopen(trace_path, "rb");
    if (!fp) {
        fprintf(stderr, "error: cannot open trace %s\n", trace_path);
        pico_agent_free(&ag);
        pico_model_free(&m);
        return 1;
    }

    uint8_t hdr[16];
    if (fread(hdr, 1, 16, fp) != 16 || memcmp(hdr, "PTRC", 4) != 0) {
        fprintf(stderr, "error: invalid PTRC trace header\n");
        fclose(fp);
        pico_agent_free(&ag);
        pico_model_free(&m);
        return 1;
    }

    uint32_t n_eps   = read_u32_le(hdr + 4);
    uint32_t in_dim  = read_u32_le(hdr + 8);
    uint32_t out_dim = read_u32_le(hdr + 12);
    if (in_dim != m.in_dim || out_dim != m.out_dim) {
        fprintf(stderr, "error: dim mismatch (trace %u->%u vs model %u->%u)\n",
                in_dim, out_dim, m.in_dim, m.out_dim);
        fclose(fp);
        pico_agent_free(&ag);
        pico_model_free(&m);
        return 1;
    }

    size_t step_bytes = (size_t)(in_dim + out_dim) * 4u + 4u;
    uint8_t *sbuf = (uint8_t *)malloc(step_bytes);
    float *obs = (float *)malloc((size_t)in_dim * sizeof(float));
    float *logits = (float *)malloc((size_t)out_dim * sizeof(float));
    if (!sbuf || !obs || !logits) {
        fprintf(stderr, "error: out of memory\n");
        free(sbuf); free(obs); free(logits);
        fclose(fp);
        pico_agent_free(&ag);
        pico_model_free(&m);
        return 1;
    }

    uint64_t total_steps = 0;
    uint64_t action_matches = 0;
    double max_abs_err = 0.0;
    double sum_abs_err = 0.0;
    uint64_t total_logits = 0;
    int read_ok = 1;

    for (uint32_t ep = 0; ep < n_eps && read_ok; ep++) {
        uint8_t eh[12];
        if (fread(eh, 1, 12, fp) != 12) { read_ok = 0; break; }
        uint32_t n_steps = read_u32_le(eh + 4);
        pico_agent_reset(&ag);

        for (uint32_t s = 0; s < n_steps; s++) {
            if (fread(sbuf, 1, step_bytes, fp) != step_bytes) { read_ok = 0; break; }
            for (uint32_t i = 0; i < in_dim; i++) {
                obs[i] = read_f32_le(sbuf + (size_t)i * 4u);
            }
            int act = pico_agent_step(&ag, obs, logits);
            uint32_t ref_act = read_u32_le(sbuf + (size_t)(in_dim + out_dim) * 4u);

            if ((uint32_t)act == ref_act) action_matches++;
            for (uint32_t j = 0; j < out_dim; j++) {
                float ref_l = read_f32_le(sbuf + (size_t)(in_dim + j) * 4u);
                double err = fabs((double)logits[j] - (double)ref_l);
                if (err > max_abs_err) max_abs_err = err;
                sum_abs_err += err;
                total_logits++;
            }
            total_steps++;
        }
    }

    free(sbuf); free(obs); free(logits);
    fclose(fp);
    pico_agent_free(&ag);
    pico_model_free(&m);

    if (!read_ok) {
        fprintf(stderr, "error: truncated trace file\n");
        return 1;
    }

    double mean_abs_err = total_logits ? (sum_abs_err / (double)total_logits) : 0.0;
    double act_pct = total_steps ? (100.0 * (double)action_matches / (double)total_steps) : 0.0;
    int pass = (action_matches == total_steps) && (max_abs_err <= tol);

    printf("mode:           %s\n", mode == PICO_MODE_PACKED ? "packed" : "fp32");
    printf("episodes:       %u\n", n_eps);
    printf("steps:          %llu\n", (unsigned long long)total_steps);
    printf("action_parity:  %llu/%llu (%.2f%%)\n",
           (unsigned long long)action_matches, (unsigned long long)total_steps, act_pct);
    printf("max_logit_err:  %.3e (tol %.1e)\n", max_abs_err, tol);
    printf("mean_logit_err: %.3e\n", mean_abs_err);
    printf("status:         %s\n", pass ? "PASS" : "FAIL");
    return pass ? 0 : 2;
}

static int cmd_bench(const char *path, pico_mode_t mode, int iters) {
    pico_model_t m;
    double t0 = now_sec();
    pico_status_t st = pico_load_file(path, mode, 1, &m);
    double load_ms = (now_sec() - t0) * 1000.0;
    if (st != PICO_OK) {
        fprintf(stderr, "error: load failed: %s\n", pico_strerror(st));
        return 1;
    }

    pico_agent_t ag;
    st = pico_agent_init(&ag, &m);
    if (st != PICO_OK) {
        fprintf(stderr, "error: init failed: %s\n", pico_strerror(st));
        pico_model_free(&m);
        return 1;
    }

    float *obs = (float *)calloc(m.in_dim, sizeof(float));
    if (!obs) {
        pico_agent_free(&ag);
        pico_model_free(&m);
        return 1;
    }
    for (uint32_t i = 0; i < m.in_dim; i++) {
        obs[i] = 0.01f * (float)((i % 7u) + 1u);
    }

    pico_agent_reset(&ag);
    volatile int sink = 0;
    for (int i = 0; i < 200; i++) {
        sink += pico_agent_step(&ag, obs, NULL);
    }

    double b0 = now_sec();
    for (int i = 0; i < iters; i++) {
        sink += pico_agent_step(&ag, obs, NULL);
    }
    double elapsed = now_sec() - b0;
    double us_per_step = (elapsed * 1e6) / (double)iters;
    double steps_per_sec = (double)iters / elapsed;
    long rss = peak_rss_kb();

    printf("mode:           %s\n", mode == PICO_MODE_PACKED ? "packed" : "fp32");
    printf("file_bytes:     %zu B (%.2f KB)\n", m.file_bytes, (double)m.file_bytes / 1024.0);
    printf("weight_ram:     %zu B (%.2f KB)\n",
           pico_model_weight_bytes(&m), (double)pico_model_weight_bytes(&m) / 1024.0);
    printf("state_ram:      %zu B (%.2f KB)\n",
           pico_agent_state_bytes(&ag), (double)pico_agent_state_bytes(&ag) / 1024.0);
    printf("load_ms:        %.3f ms\n", load_ms);
    printf("iters:          %d\n", iters);
    printf("step_us_b1:     %.3f us/step (%.0f steps/sec)\n", us_per_step, steps_per_sec);
    printf("peak_rss_kb:    %ld KB (%.2f MB)\n", rss, (double)rss / 1024.0);
    printf("sink_checksum:  %d\n", (int)sink);

    free(obs);
    pico_agent_free(&ag);
    pico_model_free(&m);
    return 0;
}

static int cmd_selftest(const char *model_path) {
    /* 1. SHA-256 NIST vector: SHA-256("abc") */
    uint8_t digest[32];
    static const uint8_t kAbcRef[32] = {
        0xba,0x78,0x16,0xbf, 0x8f,0x01,0xcf,0xea, 0x41,0x41,0x40,0xde, 0x5d,0xae,0x22,0x23,
        0xb0,0x03,0x61,0xa3, 0x96,0x17,0x7a,0x9c, 0xb4,0x10,0xff,0x61, 0xf2,0x00,0x15,0xad
    };
    pico_sha256((const uint8_t *)"abc", 3, digest);
    if (memcmp(digest, kAbcRef, 32) != 0) {
        fprintf(stderr, "FAIL: SHA-256('abc') mismatch\n");
        return 1;
    }
    printf("[PASS] SHA-256 NIST vector ('abc')\n");

    /* 2. IEEE-754 f16 edge cases */
    if (pico_f16_to_f32(0x0000u) != 0.0f ||
        pico_f16_to_f32(0x3c00u) != 1.0f ||
        pico_f16_to_f32(0xc000u) != -2.0f ||
        pico_f16_to_f32(0x7bffu) != 65504.0f ||
        fabsf(pico_f16_to_f32(0x0001u) - 5.960464477539063e-8f) > 1e-12f ||
        !isinf(pico_f16_to_f32(0x7c00u)) ||
        !isnan(pico_f16_to_f32(0x7e00u))) {
        fprintf(stderr, "FAIL: f16 edge case decode\n");
        return 1;
    }
    printf("[PASS] IEEE-754 f16 edge cases (0, 1, -2, max, min-subnormal, inf, nan)\n");

    /* 3. Corruption & format rejection tests against real .pico buffer */
    FILE *fp = fopen(model_path, "rb");
    if (!fp) { fprintf(stderr, "FAIL: cannot open %s\n", model_path); return 1; }
    fseek(fp, 0, SEEK_END);
    size_t len = (size_t)ftell(fp);
    fseek(fp, 0, SEEK_SET);
    uint8_t *buf = (uint8_t *)malloc(len);
    if (!buf || fread(buf, 1, len, fp) != len) {
        fprintf(stderr, "FAIL: read %s\n", model_path);
        free(buf); fclose(fp); return 1;
    }
    fclose(fp);

    pico_model_t m;
    /* 3a: Valid load */
    if (pico_load_buffer(buf, len, PICO_MODE_PACKED, 1, &m) != PICO_OK) {
        fprintf(stderr, "FAIL: valid model rejected\n");
        free(buf); return 1;
    }
    pico_model_free(&m);

    /* 3b: Single-bit payload flip must trigger PICO_ERR_CHECKSUM */
    buf[len / 2] ^= 0x01u;
    if (pico_load_buffer(buf, len, PICO_MODE_PACKED, 1, &m) != PICO_ERR_CHECKSUM) {
        fprintf(stderr, "FAIL: 1-bit payload flip not caught by SHA-256\n");
        free(buf); return 1;
    }
    buf[len / 2] ^= 0x01u;
    printf("[PASS] 1-bit payload corruption rejected (PICO_ERR_CHECKSUM)\n");

    /* 3c: Bad magic must trigger PICO_ERR_FORMAT */
    buf[0] = 'X';
    if (pico_load_buffer(buf, len, PICO_MODE_PACKED, 1, &m) != PICO_ERR_FORMAT) {
        fprintf(stderr, "FAIL: bad magic not rejected\n");
        free(buf); return 1;
    }
    buf[0] = 'P';
    printf("[PASS] Bad magic rejected (PICO_ERR_FORMAT)\n");

    /* 3d: Truncated buffer must trigger PICO_ERR_FORMAT */
    if (pico_load_buffer(buf, 20, PICO_MODE_PACKED, 1, &m) != PICO_ERR_FORMAT) {
        fprintf(stderr, "FAIL: truncated file not rejected\n");
        free(buf); return 1;
    }
    printf("[PASS] Truncated buffer rejected (PICO_ERR_FORMAT)\n");

    free(buf);
    printf("ALL SELFTESTS PASSED\n");
    return 0;
}

static void usage(const char *prog) {
    fprintf(stderr,
        "Usage:\n"
        "  %s info     <model.pico> [--packed]\n"
        "  %s verify   <model.pico> <trace.bin> [--packed] [--tol 1e-5]\n"
        "  %s bench    <model.pico> [--packed] [--iters 20000]\n"
        "  %s selftest <model.pico>\n",
        prog, prog, prog, prog);
}

int main(int argc, char **argv) {
    if (argc < 3) {
        usage(argv[0]);
        return 1;
    }
    const char *cmd = argv[1];
    pico_mode_t mode = PICO_MODE_FP32;
    double tol = 1e-5;
    int iters = 20000;

    for (int i = 2; i < argc; i++) {
        if (strcmp(argv[i], "--packed") == 0) {
            mode = PICO_MODE_PACKED;
        } else if (strcmp(argv[i], "--tol") == 0 && i + 1 < argc) {
            tol = atof(argv[++i]);
        } else if (strcmp(argv[i], "--iters") == 0 && i + 1 < argc) {
            iters = atoi(argv[++i]);
            if (iters < 1) iters = 1;
        }
    }

    if (strcmp(cmd, "info") == 0) {
        return cmd_info(argv[2], mode);
    } else if (strcmp(cmd, "verify") == 0) {
        if (argc < 4) { usage(argv[0]); return 1; }
        return cmd_verify(argv[2], argv[3], mode, tol);
    } else if (strcmp(cmd, "bench") == 0) {
        return cmd_bench(argv[2], mode, iters);
    } else if (strcmp(cmd, "selftest") == 0) {
        return cmd_selftest(argv[2]);
    } else {
        usage(argv[0]);
        return 1;
    }
}
