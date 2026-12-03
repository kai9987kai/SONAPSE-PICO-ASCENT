# v0.3 limitations

The v0.1 and v0.2 limitations (`LIMITATIONS.md`) still apply.

* **Platform coverage.**
  * Executed: Windows x86-64 only, running under emulation on an ARM64 host.
  * Cross-compiled and linked but **not executed**: Linux glibc/musl (x86-64, aarch64), macOS aarch64 and Windows GNU.
  * CI (`.github/workflows/c99-portability.yml`) would execute these and run ASan/UBSan on Linux. **It has not yet run.**
  * UBSan in trap mode ran on the host with no traps. ASan has not been run.
* **No microcontroller.** The embedded figures are host-measured working sets. Stack, code size and FPU behaviour are not measured. `double` gate arithmetic has not been checked on targets that lack hardware double precision.
* **Stream kernel scope.**
  * v2 GRU only.
  * v1 models cannot be borrowed from flash.
  * No caller-provided memory pool.
  * No SIMD or fixed-point paths.
* **ASCE horizon.** The original filter is limited to 120 steps even with `orig120`, and the long-horizon build doubles its state to 8,208 B. The compact filters' torus aliasing and odometry drift remain approximations.
* **Statistics.** The only new behavioural result, c2180 vs c548 on big17, is exploratory: dev split, n = 256, one condition, uncorrected. It is not confirmatory and does not change any default.
* **External replication.** The Argon report is an AI-agent claim, not a witnessed replication. Only its counts and its C99 finding are consistent with local evidence.
* **Student artifact.** The Argon sub-5 KB student is not vendored. Its licence names a hash that matches no published file, so reproduction still depends on the download-by-hash path or a local copy.
* **Unimplemented specification items.** Several items in the v0.3 specification were not done; they are listed in `reports/V03_EXECUTIVE_SUMMARY.md`. No result is claimed for any of them.
