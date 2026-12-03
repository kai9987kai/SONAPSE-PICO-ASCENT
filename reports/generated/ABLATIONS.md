| Mechanism | Arm | Reference | Condition | Ref | Arm | Δ [95% CI] | +/− | p (Holm) | Evidence |
|---|---|---|---|---:|---:|---|---|---:|---|
| Causal-unit pruning + ridge initialisation (removed) | abl_init_random | core_s0 | clean | 65.0% | 63.7% | -1.4 pp [-6.2, +3.7] | +79/−86 | 1 | Neutral |
| On-policy DAgger (removed: behaviour cloning only) | abl_no_dagger | core_s0 | clean | 65.0% | 60.5% | -4.5 pp [-9.6, +0.6] | +73/−96 | 0.72 | Inconclusive |
| Quantisation-aware training (removed: PTQ only) | abl_ptq_only | core_s0 | clean | 65.0% | 47.7% | -17.4 pp [-22.5, -12.5] | +49/−138 | 5.9e-10 | Harmful |
| Teacher-logit labels instead of MapperExpert labels | core_teacherlabel_s0 | core_s0 | clean | 65.0% | 66.0% | +1.0 pp [-3.7, +6.1] | +83/−78 | 1 | Neutral |
| Longer DAgger (8 rounds x 1024 vs 6 x 768) | core28_v1 | core_s0 | clean | 65.0% | 66.2% | +1.2 pp [-3.5, +6.1] | +77/−71 | 1 | Neutral |
| Noise-aware distillation (clean-stream targets) | core28_v1_noise | core28_v1 | noise0.05 | 11.3% | 35.5% | +24.2 pp [+19.7, +28.7] | +149/−25 | 1.3e-21 | Supported |
| Noise-aware distillation, clean regression | core28_v1_noise | core28_v1 | clean | 66.2% | 64.3% | -2.0 pp [-7.0, +3.1] | +76/−86 | 1 | Neutral |
| PICO v2 INT3 at H=37 vs v1 INT4 at H=28 (same budget) | core37_v2i3 | core28_v1 | clean | 66.2% | 66.2% | +0.0 pp [-4.9, +4.9] | +79/−79 | 1 | Neutral |
| PICO v2 INT2 at H=48 vs v1 INT4 at H=28 (same budget) | core48_v2i2 | core28_v1 | clean | 66.2% | 53.5% | -12.7 pp [-17.8, -7.8] | +57/−122 | 1.3e-05 | Harmful |
| Compact 548 B gate vs original 4,112 B gate | core28_v1+asce_c548 | core28_v1+asce_original | noise0.05 | 57.8% | 57.8% | +0.0 pp [+0.0, +0.0] | +0/−0 | 1 | Neutral |
| Compact gate vs no filter | core28_v1+asce_c548 | core28_v1 | noise0.05 | 11.3% | 57.8% | +46.5 pp [+41.8, +51.2] | +252/−14 | 1.7e-56 | Supported |
| Filter on top of noise-aware student | core28_v1_noise+asce_c548 | core28_v1_noise | noise0.05 | 35.5% | 48.6% | +13.1 pp [+7.8, +18.4] | +132/−65 | 1.9e-05 | Supported |
| Compact gate, clean regression | core28_v1+asce_c548 | core28_v1 | clean | 66.2% | 66.2% | +0.0 pp [+0.0, +0.0] | +0/−0 | 1 | Neutral |
