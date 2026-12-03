### eval_ablation_standard (split validation, seeds 1500000..1500511)

| Agent | Condition | Wins / n | Success [95% Wilson] | vs reference (+gain/−loss) | McNemar p (Holm) |
|---|---|---:|---|---|---|
| models/students/abl_init_random.pico | clean | 326/512 | 63.7% [59.4%, 67.7%] | reference |  |
| models/students/abl_no_dagger.pico | clean | 310/512 | 60.5% [56.2%, 64.7%] | +76/−92 vs models/students/abl_init_random.pico | 0.25 (1) |
| models/students/abl_ptq_only.pico | clean | 244/512 | 47.7% [43.4%, 52.0%] | +44/−126 vs models/students/abl_init_random.pico | 2.3e-10 (4.2e-09) |
| models/students/core28_v1.pico | clean | 339/512 | 66.2% [62.0%, 70.2%] | +87/−74 vs models/students/abl_init_random.pico | 0.34 (1) |
| models/students/core28_v1.pico+asce_c548 | clean | 339/512 | 66.2% [62.0%, 70.2%] | +87/−74 vs models/students/abl_init_random.pico | 0.34 (1) |
| models/students/core28_v1.pico+asce_original | clean | 339/512 | 66.2% [62.0%, 70.2%] | +87/−74 vs models/students/abl_init_random.pico | 0.34 (1) |
| models/students/core28_v1_noise.pico | clean | 329/512 | 64.3% [60.0%, 68.3%] | +90/−87 vs models/students/abl_init_random.pico | 0.88 (1) |
| models/students/core28_v1_noise.pico+asce_c548 | clean | 329/512 | 64.3% [60.0%, 68.3%] | +90/−87 vs models/students/abl_init_random.pico | 0.88 (1) |
| models/students/core37_v2i3.pico | clean | 339/512 | 66.2% [62.0%, 70.2%] | +94/−81 vs models/students/abl_init_random.pico | 0.36 (1) |
| models/students/core48_v2i2.pico | clean | 274/512 | 53.5% [49.2%, 57.8%] | +65/−117 vs models/students/abl_init_random.pico | 0.00014 (0.0024) |
| models/students/core_s0.pico | clean | 333/512 | 65.0% [60.8%, 69.0%] | +86/−79 vs models/students/abl_init_random.pico | 0.64 (1) |
| models/students/core_teacherlabel_s0.pico | clean | 338/512 | 66.0% [61.8%, 70.0%] | +88/−76 vs models/students/abl_init_random.pico | 0.39 (1) |
| models/students/abl_init_random.pico | noise 5% | 57/512 | 11.1% [8.7%, 14.2%] | reference |  |
| models/students/abl_no_dagger.pico | noise 5% | 61/512 | 11.9% [9.4%, 15.0%] | +33/−29 vs models/students/abl_init_random.pico | 0.7 (1) |
| models/students/abl_ptq_only.pico | noise 5% | 58/512 | 11.3% [8.9%, 14.4%] | +35/−34 vs models/students/abl_init_random.pico | 1 (1) |
| models/students/core28_v1.pico | noise 5% | 58/512 | 11.3% [8.9%, 14.4%] | +32/−31 vs models/students/abl_init_random.pico | 1 (1) |
| models/students/core28_v1.pico+asce_c548 | noise 5% | 296/512 | 57.8% [53.5%, 62.0%] | +257/−18 vs models/students/abl_init_random.pico | 2.5e-55 (5.6e-54) |
| models/students/core28_v1.pico+asce_original | noise 5% | 296/512 | 57.8% [53.5%, 62.0%] | +257/−18 vs models/students/abl_init_random.pico | 2.5e-55 (5.6e-54) |
| models/students/core28_v1_noise.pico | noise 5% | 182/512 | 35.5% [31.5%, 39.8%] | +143/−18 vs models/students/abl_init_random.pico | 2.4e-25 (4.6e-24) |
| models/students/core28_v1_noise.pico+asce_c548 | noise 5% | 249/512 | 48.6% [44.3%, 53.0%] | +207/−15 vs models/students/abl_init_random.pico | 2.4e-44 (4.7e-43) |
| models/students/core37_v2i3.pico | noise 5% | 58/512 | 11.3% [8.9%, 14.4%] | +34/−33 vs models/students/abl_init_random.pico | 1 (1) |
| models/students/core48_v2i2.pico | noise 5% | 50/512 | 9.8% [7.5%, 12.6%] | +35/−42 vs models/students/abl_init_random.pico | 0.49 (1) |
| models/students/core_s0.pico | noise 5% | 58/512 | 11.3% [8.9%, 14.4%] | +39/−38 vs models/students/abl_init_random.pico | 1 (1) |
| models/students/core_teacherlabel_s0.pico | noise 5% | 72/512 | 14.1% [11.3%, 17.3%] | +45/−30 vs models/students/abl_init_random.pico | 0.11 (1) |

### eval_continual_public_test_default (split public_test, seeds 2600000..2602047)

| Agent | Condition | Wins / n | Success [95% Wilson] | vs reference (+gain/−loss) | McNemar p (Holm) |
|---|---|---:|---|---|---|
| models/finalists/ascent_core28_5k.pico | clean | 1414/2048 | 69.0% [67.0%, 71.0%] | reference |  |
| models/students/cl_dense_naive_s0.pico | clean | 1458/2048 | 71.2% [69.2%, 73.1%] | +289/−245 vs models/finalists/ascent_core28_5k.pico | 0.063 (0.44) |
| models/students/cl_dense_ewc_s0.pico | clean | 1391/2048 | 67.9% [65.9%, 69.9%] | +141/−164 vs models/finalists/ascent_core28_5k.pico | 0.21 (1) |
| models/students/cl_dense_replay_s0.pico | clean | 1475/2048 | 72.0% [70.0%, 73.9%] | +294/−233 vs models/finalists/ascent_core28_5k.pico | 0.0089 (0.08) |
| models/students/cl_dense_naive_s1.pico | clean | 1418/2048 | 69.2% [67.2%, 71.2%] | +260/−256 vs models/finalists/ascent_core28_5k.pico | 0.89 (1) |
| models/students/cl_dense_ewc_s1.pico | clean | 1421/2048 | 69.4% [67.4%, 71.3%] | +150/−143 vs models/finalists/ascent_core28_5k.pico | 0.73 (1) |
| models/students/cl_dense_replay_s1.pico | clean | 1437/2048 | 70.2% [68.1%, 72.1%] | +207/−184 vs models/finalists/ascent_core28_5k.pico | 0.27 (1) |
| models/students/cl_dense_naive_s2.pico | clean | 1467/2048 | 71.6% [69.6%, 73.5%] | +268/−215 vs models/finalists/ascent_core28_5k.pico | 0.018 (0.14) |
| models/students/cl_dense_ewc_s2.pico | clean | 1427/2048 | 69.7% [67.7%, 71.6%] | +169/−156 vs models/finalists/ascent_core28_5k.pico | 0.51 (1) |
| models/students/cl_dense_replay_s2.pico | clean | 1422/2048 | 69.4% [67.4%, 71.4%] | +223/−215 vs models/finalists/ascent_core28_5k.pico | 0.74 (1) |

### eval_continual_public_test_dense (split public_test, seeds 2600000..2602047)

| Agent | Condition | Wins / n | Success [95% Wilson] | vs reference (+gain/−loss) | McNemar p (Holm) |
|---|---|---:|---|---|---|
| models/finalists/ascent_core28_5k.pico | clean | 1004/2048 | 49.0% [46.9%, 51.2%] | reference |  |
| models/students/cl_dense_naive_s0.pico | clean | 1054/2048 | 51.5% [49.3%, 53.6%] | +306/−256 vs models/finalists/ascent_core28_5k.pico | 0.039 (0.19) |
| models/students/cl_dense_ewc_s0.pico | clean | 1013/2048 | 49.5% [47.3%, 51.6%] | +156/−147 vs models/finalists/ascent_core28_5k.pico | 0.65 (1) |
| models/students/cl_dense_replay_s0.pico | clean | 1066/2048 | 52.1% [49.9%, 54.2%] | +295/−233 vs models/finalists/ascent_core28_5k.pico | 0.0079 (0.055) |
| models/students/cl_dense_naive_s1.pico | clean | 1075/2048 | 52.5% [50.3%, 54.6%] | +284/−213 vs models/finalists/ascent_core28_5k.pico | 0.0017 (0.013) |
| models/students/cl_dense_ewc_s1.pico | clean | 1031/2048 | 50.3% [48.2%, 52.5%] | +169/−142 vs models/finalists/ascent_core28_5k.pico | 0.14 (0.56) |
| models/students/cl_dense_replay_s1.pico | clean | 1052/2048 | 51.4% [49.2%, 53.5%] | +222/−174 vs models/finalists/ascent_core28_5k.pico | 0.018 (0.11) |
| models/students/cl_dense_naive_s2.pico | clean | 1090/2048 | 53.2% [51.1%, 55.4%] | +297/−211 vs models/finalists/ascent_core28_5k.pico | 0.00016 (0.0014) |
| models/students/cl_dense_ewc_s2.pico | clean | 998/2048 | 48.7% [46.6%, 50.9%] | +167/−173 vs models/finalists/ascent_core28_5k.pico | 0.79 (1) |
| models/students/cl_dense_replay_s2.pico | clean | 1022/2048 | 49.9% [47.7%, 52.1%] | +208/−190 vs models/finalists/ascent_core28_5k.pico | 0.39 (1) |

### eval_dev_screen1 (split dev, seeds 1000000..1000255)

| Agent | Condition | Wins / n | Success [95% Wilson] | vs reference (+gain/−loss) | McNemar p (Holm) |
|---|---|---:|---|---|---|
| teacher | clean | 211/256 | 82.4% [77.3%, 86.6%] | reference |  |
| student | clean | 129/256 | 50.4% [44.3%, 56.5%] | +11/−93 vs teacher | 2.5e-17 (3e-16) |
| expert | clean | 241/256 | 94.1% [90.6%, 96.4%] | +32/−2 vs teacher | 6.9e-08 (5.6e-07) |
| models/students/core_s0.pico | clean | 166/256 | 64.8% [58.8%, 70.4%] | +18/−63 vs teacher | 5.2e-07 (3.6e-06) |
| models/students/core_teacherlabel_s0.pico | clean | 164/256 | 64.1% [58.0%, 69.7%] | +11/−58 vs teacher | 7.6e-09 (6.8e-08) |
| teacher+asce_original | clean | 211/256 | 82.4% [77.3%, 86.6%] | +0/−0 vs teacher | 1 (1) |
| student+asce_original | clean | 129/256 | 50.4% [44.3%, 56.5%] | +11/−93 vs teacher | 2.5e-17 (3e-16) |
| models/students/core_s0.pico+asce_c548 | clean | 166/256 | 64.8% [58.8%, 70.4%] | +18/−63 vs teacher | 5.2e-07 (3.6e-06) |
| teacher | noise 5% | 31/256 | 12.1% [8.7%, 16.7%] | reference |  |
| student | noise 5% | 33/256 | 12.9% [9.3%, 17.6%] | +18/−16 vs teacher | 0.86 (1) |
| expert | noise 5% | 45/256 | 17.6% [13.4%, 22.7%] | +28/−14 vs teacher | 0.044 (0.22) |
| models/students/core_s0.pico | noise 5% | 36/256 | 14.1% [10.3%, 18.9%] | +20/−15 vs teacher | 0.5 (1) |
| models/students/core_teacherlabel_s0.pico | noise 5% | 40/256 | 15.6% [11.7%, 20.6%] | +22/−13 vs teacher | 0.18 (0.7) |
| teacher+asce_original | noise 5% | 170/256 | 66.4% [60.4%, 71.9%] | +145/−6 vs teacher | 1.1e-35 (1.5e-34) |
| student+asce_original | noise 5% | 108/256 | 42.2% [36.3%, 48.3%] | +86/−9 vs teacher | 6.6e-17 (6.6e-16) |
| models/students/core_s0.pico+asce_c548 | noise 5% | 141/256 | 55.1% [49.0%, 61.1%] | +114/−4 vs teacher | 4.8e-29 (6.2e-28) |

### eval_family_continuous (split ood, seeds 2700000..2700511)

| Agent | Condition | Wins / n | Success [95% Wilson] | vs reference (+gain/−loss) | McNemar p (Holm) |
|---|---|---:|---|---|---|
| teacher | clean | 376/512 | 73.4% [69.4%, 77.1%] | reference |  |
| student | clean | 239/512 | 46.7% [42.4%, 51.0%] | +45/−182 vs teacher | 1e-20 (5e-20) |
| expert | clean | 420/512 | 82.0% [78.5%, 85.1%] | +89/−45 vs teacher | 0.00018 (0.00036) |
| heuristic | clean | 87/512 | 17.0% [14.0%, 20.5%] | +8/−297 vs teacher | 5.3e-77 (4.8e-76) |
| random | clean | 0/512 | 0.0% [0.0%, 0.7%] | +0/−376 vs teacher | 1.3e-113 (1.3e-112) |
| models/finalists/ascent_plus52_10k.pico | clean | 337/512 | 65.8% [61.6%, 69.8%] | +56/−95 vs teacher | 0.0019 (0.0019) |
| models/finalists/ascent_core28_5k.pico | clean | 315/512 | 61.5% [57.2%, 65.6%] | +45/−106 vs teacher | 7.5e-07 (2.2e-06) |
| models/finalists/ascent_core28n_5k.pico | clean | 194/512 | 37.9% [33.8%, 42.2%] | +34/−216 vs teacher | 1.4e-33 (8.6e-33) |
| models/finalists/ascent_micro14_2k5.pico | clean | 291/512 | 56.8% [52.5%, 61.1%] | +50/−135 vs teacher | 3.2e-10 (1.3e-09) |
| models/finalists/ascent_nano9_1k.pico | clean | 157/512 | 30.7% [26.8%, 34.8%] | +24/−243 vs teacher | 8.9e-47 (6.3e-46) |
| models/finalists/ascent_pico4_512.pico | clean | 113/512 | 22.1% [18.7%, 25.9%] | +19/−282 vs teacher | 3e-61 (2.4e-60) |

### eval_family_explore (split ood, seeds 2700000..2700511)

| Agent | Condition | Wins / n | Success [95% Wilson] | vs reference (+gain/−loss) | McNemar p (Holm) |
|---|---|---:|---|---|---|
| teacher | clean | 486/512 | 94.9% [92.7%, 96.5%] | reference |  |
| student | clean | 376/512 | 73.4% [69.4%, 77.1%] | +11/−121 vs teacher | 1.4e-24 (8.4e-24) |
| expert | clean | 512/512 | 100.0% [99.3%, 100.0%] | +26/−0 vs teacher | 3e-08 (9.2e-08) |
| heuristic | clean | 252/512 | 49.2% [44.9%, 53.5%] | +6/−240 vs teacher | 5.2e-63 (4.2e-62) |
| random | clean | 40/512 | 7.8% [5.8%, 10.5%] | +1/−447 vs teacher | 1.2e-132 (1.2e-131) |
| models/finalists/ascent_plus52_10k.pico | clean | 469/512 | 91.6% [88.9%, 93.7%] | +14/−31 vs teacher | 0.016 (0.016) |
| models/finalists/ascent_core28_5k.pico | clean | 439/512 | 85.7% [82.4%, 88.5%] | +11/−58 vs teacher | 7.6e-09 (3.8e-08) |
| models/finalists/ascent_core28n_5k.pico | clean | 456/512 | 89.1% [86.1%, 91.5%] | +12/−42 vs teacher | 5.2e-05 (0.0001) |
| models/finalists/ascent_micro14_2k5.pico | clean | 437/512 | 85.4% [82.0%, 88.2%] | +15/−64 vs teacher | 2.3e-08 (9.2e-08) |
| models/finalists/ascent_nano9_1k.pico | clean | 291/512 | 56.8% [52.5%, 61.1%] | +2/−197 vs teacher | 5e-56 (3.5e-55) |
| models/finalists/ascent_pico4_512.pico | clean | 171/512 | 33.4% [29.5%, 37.6%] | +2/−317 vs teacher | 9.6e-92 (8.6e-91) |

### eval_family_keydoor (split ood, seeds 2700000..2700511)

| Agent | Condition | Wins / n | Success [95% Wilson] | vs reference (+gain/−loss) | McNemar p (Holm) |
|---|---|---:|---|---|---|
| teacher | clean | 295/512 | 57.6% [53.3%, 61.8%] | reference |  |
| student | clean | 201/512 | 39.3% [35.1%, 43.6%] | +54/−148 vs teacher | 2.6e-11 (1.6e-10) |
| expert | clean | 298/512 | 58.2% [53.9%, 62.4%] | +94/−91 vs teacher | 0.88 (0.88) |
| heuristic | clean | 42/512 | 8.2% [6.1%, 10.9%] | +12/−265 vs teacher | 2.9e-63 (2.6e-62) |
| random | clean | 0/512 | 0.0% [0.0%, 0.7%] | +0/−295 vs teacher | 3.1e-89 (3.1e-88) |
| models/finalists/ascent_plus52_10k.pico | clean | 252/512 | 49.2% [44.9%, 53.5%] | +62/−105 vs teacher | 0.0011 (0.0022) |
| models/finalists/ascent_core28_5k.pico | clean | 243/512 | 47.5% [43.2%, 51.8%] | +62/−114 vs teacher | 0.00011 (0.00033) |
| models/finalists/ascent_core28n_5k.pico | clean | 237/512 | 46.3% [42.0%, 50.6%] | +68/−126 vs teacher | 3.8e-05 (0.00015) |
| models/finalists/ascent_micro14_2k5.pico | clean | 207/512 | 40.4% [36.3%, 44.7%] | +54/−142 vs teacher | 2.6e-10 (1.3e-09) |
| models/finalists/ascent_nano9_1k.pico | clean | 106/512 | 20.7% [17.4%, 24.4%] | +32/−221 vs teacher | 6.3e-36 (4.4e-35) |
| models/finalists/ascent_pico4_512.pico | clean | 72/512 | 14.1% [11.3%, 17.3%] | +15/−238 vs teacher | 8.2e-53 (6.6e-52) |

### eval_family_narrow (split ood, seeds 2700000..2700511)

| Agent | Condition | Wins / n | Success [95% Wilson] | vs reference (+gain/−loss) | McNemar p (Holm) |
|---|---|---:|---|---|---|
| teacher | clean | 17/512 | 3.3% [2.1%, 5.3%] | reference |  |
| student | clean | 21/512 | 4.1% [2.7%, 6.2%] | +19/−15 vs teacher | 0.61 (0.61) |
| expert | clean | 58/512 | 11.3% [8.9%, 14.4%] | +51/−10 vs teacher | 9.6e-08 (7.7e-07) |
| heuristic | clean | 38/512 | 7.4% [5.5%, 10.0%] | +34/−13 vs teacher | 0.0031 (0.0062) |
| random | clean | 1/512 | 0.2% [0.0%, 1.1%] | +1/−17 vs teacher | 0.00014 (0.00058) |
| models/finalists/ascent_plus52_10k.pico | clean | 46/512 | 9.0% [6.8%, 11.8%] | +37/−8 vs teacher | 1.5e-05 (9.2e-05) |
| models/finalists/ascent_core28_5k.pico | clean | 40/512 | 7.8% [5.8%, 10.5%] | +32/−9 vs teacher | 0.00043 (0.0013) |
| models/finalists/ascent_core28n_5k.pico | clean | 72/512 | 14.1% [11.3%, 17.3%] | +66/−11 vs teacher | 1.1e-10 (9.5e-10) |
| models/finalists/ascent_micro14_2k5.pico | clean | 75/512 | 14.6% [11.8%, 18.0%] | +66/−8 vs teacher | 1.8e-12 (1.8e-11) |
| models/finalists/ascent_nano9_1k.pico | clean | 53/512 | 10.4% [8.0%, 13.3%] | +48/−12 vs teacher | 3.2e-06 (2.2e-05) |
| models/finalists/ascent_pico4_512.pico | clean | 50/512 | 9.8% [7.5%, 12.6%] | +46/−13 vs teacher | 1.9e-05 (9.6e-05) |

### eval_family_survival (split ood, seeds 2700000..2700511)

| Agent | Condition | Wins / n | Success [95% Wilson] | vs reference (+gain/−loss) | McNemar p (Holm) |
|---|---|---:|---|---|---|
| teacher | clean | 325/512 | 63.5% [59.2%, 67.5%] | reference |  |
| student | clean | 193/512 | 37.7% [33.6%, 42.0%] | +37/−169 vs teacher | 2.4e-21 (1.2e-20) |
| expert | clean | 450/512 | 87.9% [84.8%, 90.4%] | +137/−12 vs teacher | 4.9e-28 (2.9e-27) |
| heuristic | clean | 43/512 | 8.4% [6.3%, 11.1%] | +5/−287 vs teacher | 4.4e-78 (3.9e-77) |
| random | clean | 0/512 | 0.0% [0.0%, 0.7%] | +0/−325 vs teacher | 2.9e-98 (2.9e-97) |
| models/finalists/ascent_plus52_10k.pico | clean | 290/512 | 56.6% [52.3%, 60.9%] | +56/−91 vs teacher | 0.0049 (0.0049) |
| models/finalists/ascent_core28_5k.pico | clean | 270/512 | 52.7% [48.4%, 57.0%] | +50/−105 vs teacher | 1.2e-05 (2.4e-05) |
| models/finalists/ascent_core28n_5k.pico | clean | 261/512 | 51.0% [46.7%, 55.3%] | +57/−121 vs teacher | 1.8e-06 (5.5e-06) |
| models/finalists/ascent_micro14_2k5.pico | clean | 237/512 | 46.3% [42.0%, 50.6%] | +52/−140 vs teacher | 1.6e-10 (6.5e-10) |
| models/finalists/ascent_nano9_1k.pico | clean | 103/512 | 20.1% [16.9%, 23.8%] | +15/−237 vs teacher | 1.5e-52 (1.1e-51) |
| models/finalists/ascent_pico4_512.pico | clean | 71/512 | 13.9% [11.1%, 17.1%] | +12/−266 vs teacher | 1.5e-63 (1.2e-62) |

### eval_locked_final (split locked_final, seeds 3200000..3204095)

| Agent | Condition | Wins / n | Success [95% Wilson] | vs reference (+gain/−loss) | McNemar p (Holm) |
|---|---|---:|---|---|---|
| teacher | clean | 3281/4096 | 80.1% [78.9%, 81.3%] | reference |  |
| student | clean | 2132/4096 | 52.1% [50.5%, 53.6%] | +225/−1374 vs teacher | 4.1e-201 (7.7e-200) |
| teacher+asce_c548 | clean | 3281/4096 | 80.1% [78.9%, 81.3%] | +0/−0 vs teacher | 1 (1) |
| student+asce_c548 | clean | 2132/4096 | 52.1% [50.5%, 53.6%] | +225/−1374 vs teacher | 4.1e-201 (7.7e-200) |
| models/finalists/ascent_plus52_10k.pico | clean | 3051/4096 | 74.5% [73.1%, 75.8%] | +366/−596 vs teacher | 1.2e-13 (1.1e-12) |
| models/finalists/ascent_plus52_10k.pico+asce_c548 | clean | 3051/4096 | 74.5% [73.1%, 75.8%] | +366/−596 vs teacher | 1.2e-13 (1.1e-12) |
| models/finalists/ascent_core28_5k.pico | clean | 2771/4096 | 67.7% [66.2%, 69.1%] | +287/−797 vs teacher | 5.2e-56 (5.7e-55) |
| models/finalists/ascent_core28_5k.pico+asce_c548 | clean | 2771/4096 | 67.7% [66.2%, 69.1%] | +287/−797 vs teacher | 5.2e-56 (5.7e-55) |
| models/finalists/ascent_core28n_5k.pico | clean | 2606/4096 | 63.6% [62.1%, 65.1%] | +286/−961 vs teacher | 1.3e-85 (1.9e-84) |
| models/finalists/ascent_core28n_5k.pico+asce_c548 | clean | 2606/4096 | 63.6% [62.1%, 65.1%] | +286/−961 vs teacher | 1.3e-85 (1.9e-84) |
| models/finalists/ascent_micro14_2k5.pico | clean | 2477/4096 | 60.5% [59.0%, 62.0%] | +266/−1070 vs teacher | 2e-114 (3.2e-113) |
| models/finalists/ascent_micro14_2k5.pico+asce_c548 | clean | 2477/4096 | 60.5% [59.0%, 62.0%] | +266/−1070 vs teacher | 2e-114 (3.2e-113) |
| models/finalists/ascent_nano9_1k.pico | clean | 1436/4096 | 35.1% [33.6%, 36.5%] | +147/−1992 vs teacher | 0 (0) |
| models/finalists/ascent_nano9_1k.pico+asce_c548 | clean | 1436/4096 | 35.1% [33.6%, 36.5%] | +147/−1992 vs teacher | 0 (0) |
| models/finalists/ascent_pico4_512.pico | clean | 1026/4096 | 25.0% [23.7%, 26.4%] | +101/−2356 vs teacher | 0 (0) |
| models/finalists/ascent_pico4_512.pico+asce_c548 | clean | 1026/4096 | 25.0% [23.7%, 26.4%] | +101/−2356 vs teacher | 0 (0) |
| teacher | noise 5% | 378/4096 | 9.2% [8.4%, 10.2%] | reference |  |
| student | noise 5% | 458/4096 | 11.2% [10.3%, 12.2%] | +293/−213 vs teacher | 0.00043 (0.0022) |
| teacher+asce_c548 | noise 5% | 2853/4096 | 69.7% [68.2%, 71.0%] | +2526/−51 vs teacher | 0 (0) |
| student+asce_c548 | noise 5% | 1702/4096 | 41.6% [40.1%, 43.1%] | +1454/−130 vs teacher | 2e-283 (4.2e-282) |
| models/finalists/ascent_plus52_10k.pico | noise 5% | 404/4096 | 9.9% [9.0%, 10.8%] | +234/−208 vs teacher | 0.23 (0.94) |
| models/finalists/ascent_plus52_10k.pico+asce_c548 | noise 5% | 2536/4096 | 61.9% [60.4%, 63.4%] | +2226/−68 vs teacher | 0 (0) |
| models/finalists/ascent_core28_5k.pico | noise 5% | 496/4096 | 12.1% [11.1%, 13.1%] | +324/−206 vs teacher | 3.4e-07 (2.3e-06) |
| models/finalists/ascent_core28_5k.pico+asce_c548 | noise 5% | 2325/4096 | 56.8% [55.2%, 58.3%] | +2017/−70 vs teacher | 0 (0) |
| models/finalists/ascent_core28n_5k.pico | noise 5% | 1487/4096 | 36.3% [34.8%, 37.8%] | +1249/−140 vs teacher | 8.3e-223 (1.7e-221) |
| models/finalists/ascent_core28n_5k.pico+asce_c548 | noise 5% | 2078/4096 | 50.7% [49.2%, 52.3%] | +1796/−96 vs teacher | 0 (0) |
| models/finalists/ascent_micro14_2k5.pico | noise 5% | 480/4096 | 11.7% [10.8%, 12.7%] | +322/−220 vs teacher | 1.4e-05 (8.2e-05) |
| models/finalists/ascent_micro14_2k5.pico+asce_c548 | noise 5% | 2068/4096 | 50.5% [49.0%, 52.0%] | +1775/−85 vs teacher | 0 (0) |
| models/finalists/ascent_nano9_1k.pico | noise 5% | 383/4096 | 9.4% [8.5%, 10.3%] | +261/−256 vs teacher | 0.86 (1) |
| models/finalists/ascent_nano9_1k.pico+asce_c548 | noise 5% | 1132/4096 | 27.6% [26.3%, 29.0%] | +925/−171 vs teacher | 1.2e-125 (2.1e-124) |
| models/finalists/ascent_pico4_512.pico | noise 5% | 366/4096 | 8.9% [8.1%, 9.8%] | +241/−253 vs teacher | 0.62 (1) |
| models/finalists/ascent_pico4_512.pico+asce_c548 | noise 5% | 901/4096 | 22.0% [20.8%, 23.3%] | +715/−192 vs teacher | 1.7e-71 (2.1e-70) |

### eval_mpmc_dev_conf (split dev, seeds 1000000..1000255)

| Agent | Condition | Wins / n | Success [95% Wilson] | vs reference (+gain/−loss) | McNemar p (Holm) |
|---|---|---:|---|---|---|
| models/students/mpmc28_s0.pico | noise 5% | 27/256 | 10.5% [7.4%, 14.9%] | reference |  |
| models/students/mpmc28_s0.pico+asce_c548 | noise 5% | 129/256 | 50.4% [44.3%, 56.5%] | +108/−6 vs models/students/mpmc28_s0.pico | 2.7e-25 (1.6e-23) |
| models/students/mpmc28_s0.pico+mpmc70 | noise 5% | 1/256 | 0.4% [0.1%, 2.2%] | +1/−27 vs models/students/mpmc28_s0.pico | 2.2e-07 (9.7e-06) |
| models/students/mpmc28_s0.pico+mpmc80 | noise 5% | 1/256 | 0.4% [0.1%, 2.2%] | +0/−26 vs models/students/mpmc28_s0.pico | 3e-08 (1.4e-06) |
| models/students/mpmc28_s0.pico+mpmc90 | noise 5% | 4/256 | 1.6% [0.6%, 3.9%] | +4/−27 vs models/students/mpmc28_s0.pico | 3.4e-05 (0.0012) |
| models/students/mpmc28_s0.pico+mpmc95 | noise 5% | 7/256 | 2.7% [1.3%, 5.5%] | +3/−23 vs models/students/mpmc28_s0.pico | 8.8e-05 (0.0029) |
| models/students/mpmc28_s0.pico+mpmc99 | noise 5% | 81/256 | 31.6% [26.3%, 37.6%] | +67/−13 vs models/students/mpmc28_s0.pico | 6.4e-10 (3.4e-08) |
| models/students/mpmc28_s0.pico+mpmcw70 | noise 5% | 19/256 | 7.4% [4.8%, 11.3%] | +11/−19 vs models/students/mpmc28_s0.pico | 0.2 (1) |
| models/students/mpmc28_s0.pico+mpmcw80 | noise 5% | 28/256 | 10.9% [7.7%, 15.4%] | +15/−14 vs models/students/mpmc28_s0.pico | 1 (1) |
| models/students/mpmc28_s0.pico+mpmcw90 | noise 5% | 33/256 | 12.9% [9.3%, 17.6%] | +16/−10 vs models/students/mpmc28_s0.pico | 0.33 (1) |
| models/students/mpmc28_s0.pico+mpmcw95 | noise 5% | 32/256 | 12.5% [9.0%, 17.1%] | +13/−8 vs models/students/mpmc28_s0.pico | 0.38 (1) |
| models/students/mpmc28_s0.pico+mpmcw99 | noise 5% | 32/256 | 12.5% [9.0%, 17.1%] | +10/−5 vs models/students/mpmc28_s0.pico | 0.3 (1) |
| models/students/mpmc28_s0.pico+asce_c548,mpmc70 | noise 5% | 1/256 | 0.4% [0.1%, 2.2%] | +1/−27 vs models/students/mpmc28_s0.pico | 2.2e-07 (9.7e-06) |
| models/students/mpmc28_s0.pico+asce_c548,mpmc80 | noise 5% | 3/256 | 1.2% [0.4%, 3.4%] | +3/−27 vs models/students/mpmc28_s0.pico | 8.4e-06 (0.0003) |
| models/students/mpmc28_s0.pico+asce_c548,mpmc90 | noise 5% | 7/256 | 2.7% [1.3%, 5.5%] | +6/−26 vs models/students/mpmc28_s0.pico | 0.00054 (0.016) |
| models/students/mpmc28_s0.pico+asce_c548,mpmc95 | noise 5% | 15/256 | 5.9% [3.6%, 9.4%] | +12/−24 vs models/students/mpmc28_s0.pico | 0.065 (1) |
| models/students/mpmc28_s0.pico+asce_c548,mpmc99 | noise 5% | 54/256 | 21.1% [16.5%, 26.5%] | +44/−17 vs models/students/mpmc28_s0.pico | 0.00073 (0.02) |
| models/students/mpmc28_s0.pico+asce_c548,mpmcw70 | noise 5% | 30/256 | 11.7% [8.3%, 16.2%] | +25/−22 vs models/students/mpmc28_s0.pico | 0.77 (1) |
| models/students/mpmc28_s0.pico+asce_c548,mpmcw80 | noise 5% | 55/256 | 21.5% [16.9%, 26.9%] | +43/−15 vs models/students/mpmc28_s0.pico | 0.00031 (0.0095) |
| models/students/mpmc28_s0.pico+asce_c548,mpmcw90 | noise 5% | 89/256 | 34.8% [29.2%, 40.8%] | +78/−16 vs models/students/mpmc28_s0.pico | 5.8e-11 (3.1e-09) |
| models/students/mpmc28_s0.pico+asce_c548,mpmcw95 | noise 5% | 98/256 | 38.3% [32.5%, 44.4%] | +81/−10 vs models/students/mpmc28_s0.pico | 5.9e-15 (3.3e-13) |
| models/students/mpmc28_s0.pico+asce_c548,mpmcw99 | noise 5% | 128/256 | 50.0% [43.9%, 56.1%] | +108/−7 vs models/students/mpmc28_s0.pico | 2.3e-24 (1.3e-22) |
| models/students/mpmc28_s1.pico | noise 5% | 39/256 | 15.2% [11.3%, 20.1%] | +24/−12 vs models/students/mpmc28_s0.pico | 0.065 (1) |
| models/students/mpmc28_s1.pico+asce_c548 | noise 5% | 152/256 | 59.4% [53.3%, 65.2%] | +129/−4 vs models/students/mpmc28_s0.pico | 2.4e-33 (1.5e-31) |
| models/students/mpmc28_s1.pico+mpmc70 | noise 5% | 1/256 | 0.4% [0.1%, 2.2%] | +1/−27 vs models/students/mpmc28_s0.pico | 2.2e-07 (9.7e-06) |
| models/students/mpmc28_s1.pico+mpmc80 | noise 5% | 1/256 | 0.4% [0.1%, 2.2%] | +1/−27 vs models/students/mpmc28_s0.pico | 2.2e-07 (9.7e-06) |
| models/students/mpmc28_s1.pico+mpmc90 | noise 5% | 11/256 | 4.3% [2.4%, 7.5%] | +8/−24 vs models/students/mpmc28_s0.pico | 0.007 (0.18) |
| models/students/mpmc28_s1.pico+mpmc95 | noise 5% | 23/256 | 9.0% [6.1%, 13.1%] | +16/−20 vs models/students/mpmc28_s0.pico | 0.62 (1) |
| models/students/mpmc28_s1.pico+mpmc99 | noise 5% | 83/256 | 32.4% [27.0%, 38.4%] | +71/−15 vs models/students/mpmc28_s0.pico | 7.1e-10 (3.7e-08) |
| models/students/mpmc28_s1.pico+mpmcw70 | noise 5% | 29/256 | 11.3% [8.0%, 15.8%] | +21/−19 vs models/students/mpmc28_s0.pico | 0.87 (1) |
| models/students/mpmc28_s1.pico+mpmcw80 | noise 5% | 31/256 | 12.1% [8.7%, 16.7%] | +18/−14 vs models/students/mpmc28_s0.pico | 0.6 (1) |
| models/students/mpmc28_s1.pico+mpmcw90 | noise 5% | 26/256 | 10.2% [7.0%, 14.5%] | +20/−21 vs models/students/mpmc28_s0.pico | 1 (1) |
| models/students/mpmc28_s1.pico+mpmcw95 | noise 5% | 43/256 | 16.8% [12.7%, 21.9%] | +27/−11 vs models/students/mpmc28_s0.pico | 0.014 (0.33) |
| models/students/mpmc28_s1.pico+mpmcw99 | noise 5% | 41/256 | 16.0% [12.0%, 21.0%] | +26/−12 vs models/students/mpmc28_s0.pico | 0.034 (0.74) |
| models/students/mpmc28_s1.pico+asce_c548,mpmc70 | noise 5% | 0/256 | 0.0% [0.0%, 1.5%] | +0/−27 vs models/students/mpmc28_s0.pico | 1.5e-08 (7.5e-07) |
| models/students/mpmc28_s1.pico+asce_c548,mpmc80 | noise 5% | 0/256 | 0.0% [0.0%, 1.5%] | +0/−27 vs models/students/mpmc28_s0.pico | 1.5e-08 (7.5e-07) |
| models/students/mpmc28_s1.pico+asce_c548,mpmc90 | noise 5% | 4/256 | 1.6% [0.6%, 3.9%] | +4/−27 vs models/students/mpmc28_s0.pico | 3.4e-05 (0.0012) |
| models/students/mpmc28_s1.pico+asce_c548,mpmc95 | noise 5% | 9/256 | 3.5% [1.9%, 6.5%] | +6/−24 vs models/students/mpmc28_s0.pico | 0.0014 (0.037) |
| models/students/mpmc28_s1.pico+asce_c548,mpmc99 | noise 5% | 72/256 | 28.1% [23.0%, 33.9%] | +61/−16 vs models/students/mpmc28_s0.pico | 2.4e-07 (9.7e-06) |
| models/students/mpmc28_s1.pico+asce_c548,mpmcw70 | noise 5% | 35/256 | 13.7% [10.0%, 18.4%] | +28/−20 vs models/students/mpmc28_s0.pico | 0.31 (1) |
| models/students/mpmc28_s1.pico+asce_c548,mpmcw80 | noise 5% | 71/256 | 27.7% [22.6%, 33.5%] | +57/−13 vs models/students/mpmc28_s0.pico | 1e-07 (4.7e-06) |
| models/students/mpmc28_s1.pico+asce_c548,mpmcw90 | noise 5% | 106/256 | 41.4% [35.5%, 47.5%] | +87/−8 vs models/students/mpmc28_s0.pico | 6.7e-18 (3.8e-16) |
| models/students/mpmc28_s1.pico+asce_c548,mpmcw95 | noise 5% | 134/256 | 52.3% [46.2%, 58.4%] | +115/−8 vs models/students/mpmc28_s0.pico | 2.1e-25 (1.3e-23) |
| models/students/mpmc28_s1.pico+asce_c548,mpmcw99 | noise 5% | 150/256 | 58.6% [52.5%, 64.5%] | +128/−5 vs models/students/mpmc28_s0.pico | 6.1e-32 (3.9e-30) |
| models/students/mpmc28_s2.pico | noise 5% | 35/256 | 13.7% [10.0%, 18.4%] | +24/−16 vs models/students/mpmc28_s0.pico | 0.27 (1) |
| models/students/mpmc28_s2.pico+asce_c548 | noise 5% | 136/256 | 53.1% [47.0%, 59.1%] | +114/−5 vs models/students/mpmc28_s0.pico | 5.7e-28 (3.6e-26) |
| models/students/mpmc28_s2.pico+mpmc70 | noise 5% | 0/256 | 0.0% [0.0%, 1.5%] | +0/−27 vs models/students/mpmc28_s0.pico | 1.5e-08 (7.5e-07) |
| models/students/mpmc28_s2.pico+mpmc80 | noise 5% | 2/256 | 0.8% [0.2%, 2.8%] | +2/−27 vs models/students/mpmc28_s0.pico | 1.6e-06 (6.3e-05) |
| models/students/mpmc28_s2.pico+mpmc90 | noise 5% | 7/256 | 2.7% [1.3%, 5.5%] | +6/−26 vs models/students/mpmc28_s0.pico | 0.00054 (0.016) |
| models/students/mpmc28_s2.pico+mpmc95 | noise 5% | 14/256 | 5.5% [3.3%, 9.0%] | +13/−26 vs models/students/mpmc28_s0.pico | 0.053 (1) |
| models/students/mpmc28_s2.pico+mpmc99 | noise 5% | 74/256 | 28.9% [23.7%, 34.7%] | +58/−11 vs models/students/mpmc28_s0.pico | 7.6e-09 (3.9e-07) |
| models/students/mpmc28_s2.pico+mpmcw70 | noise 5% | 19/256 | 7.4% [4.8%, 11.3%] | +11/−19 vs models/students/mpmc28_s0.pico | 0.2 (1) |
| models/students/mpmc28_s2.pico+mpmcw80 | noise 5% | 16/256 | 6.2% [3.9%, 9.9%] | +11/−22 vs models/students/mpmc28_s0.pico | 0.08 (1) |
| models/students/mpmc28_s2.pico+mpmcw90 | noise 5% | 28/256 | 10.9% [7.7%, 15.4%] | +14/−13 vs models/students/mpmc28_s0.pico | 1 (1) |
| models/students/mpmc28_s2.pico+mpmcw95 | noise 5% | 27/256 | 10.5% [7.4%, 14.9%] | +18/−18 vs models/students/mpmc28_s0.pico | 1 (1) |
| models/students/mpmc28_s2.pico+mpmcw99 | noise 5% | 34/256 | 13.3% [9.7%, 18.0%] | +23/−16 vs models/students/mpmc28_s0.pico | 0.34 (1) |
| models/students/mpmc28_s2.pico+asce_c548,mpmc70 | noise 5% | 1/256 | 0.4% [0.1%, 2.2%] | +1/−27 vs models/students/mpmc28_s0.pico | 2.2e-07 (9.7e-06) |
| models/students/mpmc28_s2.pico+asce_c548,mpmc80 | noise 5% | 2/256 | 0.8% [0.2%, 2.8%] | +2/−27 vs models/students/mpmc28_s0.pico | 1.6e-06 (6.3e-05) |
| models/students/mpmc28_s2.pico+asce_c548,mpmc90 | noise 5% | 6/256 | 2.3% [1.1%, 5.0%] | +4/−25 vs models/students/mpmc28_s0.pico | 0.0001 (0.0033) |
| models/students/mpmc28_s2.pico+asce_c548,mpmc95 | noise 5% | 13/256 | 5.1% [3.0%, 8.5%] | +9/−23 vs models/students/mpmc28_s0.pico | 0.02 (0.46) |
| models/students/mpmc28_s2.pico+asce_c548,mpmc99 | noise 5% | 63/256 | 24.6% [19.7%, 30.2%] | +49/−13 vs models/students/mpmc28_s0.pico | 4.8e-06 (0.00018) |
| models/students/mpmc28_s2.pico+asce_c548,mpmcw70 | noise 5% | 24/256 | 9.4% [6.4%, 13.6%] | +20/−23 vs models/students/mpmc28_s0.pico | 0.76 (1) |
| models/students/mpmc28_s2.pico+asce_c548,mpmcw80 | noise 5% | 53/256 | 20.7% [16.2%, 26.1%] | +43/−17 vs models/students/mpmc28_s0.pico | 0.0011 (0.029) |
| models/students/mpmc28_s2.pico+asce_c548,mpmcw90 | noise 5% | 88/256 | 34.4% [28.8%, 40.4%] | +76/−15 vs models/students/mpmc28_s0.pico | 5.5e-11 (3e-09) |
| models/students/mpmc28_s2.pico+asce_c548,mpmcw95 | noise 5% | 123/256 | 48.0% [42.0%, 54.2%] | +105/−9 vs models/students/mpmc28_s0.pico | 6.8e-22 (4e-20) |
| models/students/mpmc28_s2.pico+asce_c548,mpmcw99 | noise 5% | 132/256 | 51.6% [45.5%, 57.6%] | +111/−6 vs models/students/mpmc28_s0.pico | 4e-26 (2.5e-24) |

### eval_mpmc_public_test (split public_test, seeds 2600000..2602047)

| Agent | Condition | Wins / n | Success [95% Wilson] | vs reference (+gain/−loss) | McNemar p (Holm) |
|---|---|---:|---|---|---|
| models/finalists/ascent_core28_5k.pico | clean | 1414/2048 | 69.0% [67.0%, 71.0%] | reference |  |
| models/finalists/ascent_core28_5k.pico+asce_c548 | clean | 1414/2048 | 69.0% [67.0%, 71.0%] | +0/−0 vs models/finalists/ascent_core28_5k.pico | 1 (1) |
| models/students/mpmc28_s0.pico | clean | 1228/2048 | 60.0% [57.8%, 62.1%] | +254/−440 vs models/finalists/ascent_core28_5k.pico | 1.6e-12 (3.7e-11) |
| models/students/mpmc28_s0.pico+asce_c548 | clean | 1228/2048 | 60.0% [57.8%, 62.1%] | +254/−440 vs models/finalists/ascent_core28_5k.pico | 1.6e-12 (3.7e-11) |
| models/students/mpmc28_s0.pico+mpmc99 | clean | 939/2048 | 45.8% [43.7%, 48.0%] | +170/−645 vs models/finalists/ascent_core28_5k.pico | 7.6e-66 (2.8e-64) |
| models/students/mpmc28_s0.pico+mpmcw99 | clean | 1227/2048 | 59.9% [57.8%, 62.0%] | +255/−442 vs models/finalists/ascent_core28_5k.pico | 1.4e-12 (3.4e-11) |
| models/students/mpmc28_s0.pico+asce_c548,mpmc99 | clean | 939/2048 | 45.8% [43.7%, 48.0%] | +170/−645 vs models/finalists/ascent_core28_5k.pico | 7.6e-66 (2.8e-64) |
| models/students/mpmc28_s0.pico+asce_c548,mpmcw99 | clean | 1227/2048 | 59.9% [57.8%, 62.0%] | +255/−442 vs models/finalists/ascent_core28_5k.pico | 1.4e-12 (3.4e-11) |
| models/students/core28_v1_s1.pico | clean | 1404/2048 | 68.6% [66.5%, 70.5%] | +281/−291 vs models/finalists/ascent_core28_5k.pico | 0.71 (1) |
| models/students/core28_v1_s1.pico+asce_c548 | clean | 1404/2048 | 68.6% [66.5%, 70.5%] | +281/−291 vs models/finalists/ascent_core28_5k.pico | 0.71 (1) |
| models/students/mpmc28_s1.pico | clean | 1387/2048 | 67.7% [65.7%, 69.7%] | +285/−312 vs models/finalists/ascent_core28_5k.pico | 0.29 (1) |
| models/students/mpmc28_s1.pico+asce_c548 | clean | 1387/2048 | 67.7% [65.7%, 69.7%] | +285/−312 vs models/finalists/ascent_core28_5k.pico | 0.29 (1) |
| models/students/mpmc28_s1.pico+mpmc99 | clean | 1166/2048 | 56.9% [54.8%, 59.1%] | +222/−470 vs models/finalists/ascent_core28_5k.pico | 2.2e-21 (6.1e-20) |
| models/students/mpmc28_s1.pico+mpmcw99 | clean | 1383/2048 | 67.5% [65.5%, 69.5%] | +284/−315 vs models/finalists/ascent_core28_5k.pico | 0.22 (1) |
| models/students/mpmc28_s1.pico+asce_c548,mpmc99 | clean | 1166/2048 | 56.9% [54.8%, 59.1%] | +222/−470 vs models/finalists/ascent_core28_5k.pico | 2.2e-21 (6.1e-20) |
| models/students/mpmc28_s1.pico+asce_c548,mpmcw99 | clean | 1383/2048 | 67.5% [65.5%, 69.5%] | +284/−315 vs models/finalists/ascent_core28_5k.pico | 0.22 (1) |
| models/students/core28_v1_s2.pico | clean | 1380/2048 | 67.4% [65.3%, 69.4%] | +263/−297 vs models/finalists/ascent_core28_5k.pico | 0.16 (1) |
| models/students/core28_v1_s2.pico+asce_c548 | clean | 1380/2048 | 67.4% [65.3%, 69.4%] | +263/−297 vs models/finalists/ascent_core28_5k.pico | 0.16 (1) |
| models/students/mpmc28_s2.pico | clean | 1378/2048 | 67.3% [65.2%, 69.3%] | +270/−306 vs models/finalists/ascent_core28_5k.pico | 0.14 (1) |
| models/students/mpmc28_s2.pico+asce_c548 | clean | 1378/2048 | 67.3% [65.2%, 69.3%] | +270/−306 vs models/finalists/ascent_core28_5k.pico | 0.14 (1) |
| models/students/mpmc28_s2.pico+mpmc99 | clean | 1058/2048 | 51.7% [49.5%, 53.8%] | +184/−540 vs models/finalists/ascent_core28_5k.pico | 2e-41 (6e-40) |
| models/students/mpmc28_s2.pico+mpmcw99 | clean | 1357/2048 | 66.3% [64.2%, 68.3%] | +258/−315 vs models/finalists/ascent_core28_5k.pico | 0.019 (0.4) |
| models/students/mpmc28_s2.pico+asce_c548,mpmc99 | clean | 1058/2048 | 51.7% [49.5%, 53.8%] | +184/−540 vs models/finalists/ascent_core28_5k.pico | 2e-41 (6e-40) |
| models/students/mpmc28_s2.pico+asce_c548,mpmcw99 | clean | 1357/2048 | 66.3% [64.2%, 68.3%] | +258/−315 vs models/finalists/ascent_core28_5k.pico | 0.019 (0.4) |
| models/finalists/ascent_core28_5k.pico | noise 5% | 236/2048 | 11.5% [10.2%, 13.0%] | reference |  |
| models/finalists/ascent_core28_5k.pico+asce_c548 | noise 5% | 1167/2048 | 57.0% [54.8%, 59.1%] | +975/−44 vs models/finalists/ascent_core28_5k.pico | 1.3e-229 (5.6e-228) |
| models/students/mpmc28_s0.pico | noise 5% | 219/2048 | 10.7% [9.4%, 12.1%] | +132/−149 vs models/finalists/ascent_core28_5k.pico | 0.34 (1) |
| models/students/mpmc28_s0.pico+asce_c548 | noise 5% | 993/2048 | 48.5% [46.3%, 50.7%] | +829/−72 vs models/finalists/ascent_core28_5k.pico | 6.3e-164 (2.5e-162) |
| models/students/mpmc28_s0.pico+mpmc99 | noise 5% | 596/2048 | 29.1% [27.2%, 31.1%] | +473/−113 vs models/finalists/ascent_core28_5k.pico | 2.6e-53 (8.6e-52) |
| models/students/mpmc28_s0.pico+mpmcw99 | noise 5% | 210/2048 | 10.3% [9.0%, 11.6%] | +119/−145 vs models/finalists/ascent_core28_5k.pico | 0.12 (1) |
| models/students/mpmc28_s0.pico+asce_c548,mpmc99 | noise 5% | 443/2048 | 21.6% [19.9%, 23.5%] | +343/−136 vs models/finalists/ascent_core28_5k.pico | 1.1e-21 (3.1e-20) |
| models/students/mpmc28_s0.pico+asce_c548,mpmcw99 | noise 5% | 980/2048 | 47.9% [45.7%, 50.0%] | +819/−75 vs models/finalists/ascent_core28_5k.pico | 6.2e-159 (2.3e-157) |
| models/students/core28_v1_s1.pico | noise 5% | 243/2048 | 11.9% [10.5%, 13.3%] | +139/−132 vs models/finalists/ascent_core28_5k.pico | 0.72 (1) |
| models/students/core28_v1_s1.pico+asce_c548 | noise 5% | 1173/2048 | 57.3% [55.1%, 59.4%] | +996/−59 vs models/finalists/ascent_core28_5k.pico | 1.8e-220 (7.3e-219) |
| models/students/mpmc28_s1.pico | noise 5% | 238/2048 | 11.6% [10.3%, 13.1%] | +123/−121 vs models/finalists/ascent_core28_5k.pico | 0.95 (1) |
| models/students/mpmc28_s1.pico+asce_c548 | noise 5% | 1188/2048 | 58.0% [55.9%, 60.1%] | +1002/−50 vs models/finalists/ascent_core28_5k.pico | 5.5e-231 (2.5e-229) |
| models/students/mpmc28_s1.pico+mpmc99 | noise 5% | 600/2048 | 29.3% [27.4%, 31.3%] | +462/−98 vs models/finalists/ascent_core28_5k.pico | 1.8e-57 (6.1e-56) |
| models/students/mpmc28_s1.pico+mpmcw99 | noise 5% | 219/2048 | 10.7% [9.4%, 12.1%] | +119/−136 vs models/finalists/ascent_core28_5k.pico | 0.32 (1) |
| models/students/mpmc28_s1.pico+asce_c548,mpmc99 | noise 5% | 646/2048 | 31.5% [29.6%, 33.6%] | +530/−120 vs models/finalists/ascent_core28_5k.pico | 2.4e-62 (8.3e-61) |
| models/students/mpmc28_s1.pico+asce_c548,mpmcw99 | noise 5% | 1182/2048 | 57.7% [55.6%, 59.8%] | +996/−50 vs models/finalists/ascent_core28_5k.pico | 2.6e-229 (1.1e-227) |
| models/students/core28_v1_s2.pico | noise 5% | 247/2048 | 12.1% [10.7%, 13.5%] | +132/−121 vs models/finalists/ascent_core28_5k.pico | 0.53 (1) |
| models/students/core28_v1_s2.pico+asce_c548 | noise 5% | 1162/2048 | 56.7% [54.6%, 58.9%] | +982/−56 vs models/finalists/ascent_core28_5k.pico | 1.8e-219 (7.2e-218) |
| models/students/mpmc28_s2.pico | noise 5% | 270/2048 | 13.2% [11.8%, 14.7%] | +156/−122 vs models/finalists/ascent_core28_5k.pico | 0.048 (0.9) |
| models/students/mpmc28_s2.pico+asce_c548 | noise 5% | 1168/2048 | 57.0% [54.9%, 59.2%] | +977/−45 vs models/finalists/ascent_core28_5k.pico | 3.9e-229 (1.6e-227) |
| models/students/mpmc28_s2.pico+mpmc99 | noise 5% | 601/2048 | 29.3% [27.4%, 31.4%] | +486/−121 vs models/finalists/ascent_core28_5k.pico | 9.6e-53 (3.1e-51) |
| models/students/mpmc28_s2.pico+mpmcw99 | noise 5% | 243/2048 | 11.9% [10.5%, 13.3%] | +137/−130 vs models/finalists/ascent_core28_5k.pico | 0.71 (1) |
| models/students/mpmc28_s2.pico+asce_c548,mpmc99 | noise 5% | 572/2048 | 27.9% [26.0%, 29.9%] | +449/−113 vs models/finalists/ascent_core28_5k.pico | 2.3e-48 (7.2e-47) |
| models/students/mpmc28_s2.pico+asce_c548,mpmcw99 | noise 5% | 1177/2048 | 57.5% [55.3%, 59.6%] | +989/−48 vs models/finalists/ascent_core28_5k.pico | 2.2e-229 (9.6e-228) |

### eval_ood_big15 (split ood, seeds 2700000..2700511)

| Agent | Condition | Wins / n | Success [95% Wilson] | vs reference (+gain/−loss) | McNemar p (Holm) |
|---|---|---:|---|---|---|
| teacher | clean | 391/512 | 76.4% [72.5%, 79.8%] | reference |  |
| student | clean | 229/512 | 44.7% [40.5%, 49.1%] | +39/−201 vs teacher | 1.8e-27 (2.5e-26) |
| teacher+asce_c548 | clean | 391/512 | 76.4% [72.5%, 79.8%] | +0/−0 vs teacher | 1 (1) |
| models/finalists/ascent_plus52_10k.pico | clean | 339/512 | 66.2% [62.0%, 70.2%] | +55/−107 vs teacher | 5.4e-05 (0.00043) |
| models/finalists/ascent_core28_5k.pico | clean | 333/512 | 65.0% [60.8%, 69.0%] | +47/−105 vs teacher | 2.9e-06 (2.9e-05) |
| models/finalists/ascent_core28_5k.pico+asce_c548 | clean | 333/512 | 65.0% [60.8%, 69.0%] | +47/−105 vs teacher | 2.9e-06 (2.9e-05) |
| models/finalists/ascent_core28n_5k.pico | clean | 292/512 | 57.0% [52.7%, 61.3%] | +42/−141 vs teacher | 1e-13 (1.3e-12) |
| models/finalists/ascent_micro14_2k5.pico | clean | 290/512 | 56.6% [52.3%, 60.9%] | +46/−147 vs teacher | 1.7e-13 (1.8e-12) |
| models/finalists/ascent_nano9_1k.pico | clean | 130/512 | 25.4% [21.8%, 29.3%] | +21/−282 vs teacher | 1.6e-59 (2.5e-58) |
| models/finalists/ascent_pico4_512.pico | clean | 73/512 | 14.3% [11.5%, 17.6%] | +15/−333 vs teacher | 2.7e-79 (4.6e-78) |
| teacher | noise 5% | 31/512 | 6.1% [4.3%, 8.5%] | reference |  |
| student | noise 5% | 40/512 | 7.8% [5.8%, 10.5%] | +29/−20 vs teacher | 0.25 (0.76) |
| teacher+asce_c548 | noise 5% | 341/512 | 66.6% [62.4%, 70.5%] | +317/−7 vs teacher | 4.2e-84 (7.5e-83) |
| models/finalists/ascent_plus52_10k.pico | noise 5% | 45/512 | 8.8% [6.6%, 11.6%] | +32/−18 vs teacher | 0.065 (0.39) |
| models/finalists/ascent_core28_5k.pico | noise 5% | 59/512 | 11.5% [9.0%, 14.6%] | +49/−21 vs teacher | 0.0011 (0.0077) |
| models/finalists/ascent_core28_5k.pico+asce_c548 | noise 5% | 258/512 | 50.4% [46.1%, 54.7%] | +232/−5 vs teacher | 5.5e-62 (8.8e-61) |
| models/finalists/ascent_core28n_5k.pico | noise 5% | 155/512 | 30.3% [26.5%, 34.4%] | +138/−14 vs teacher | 8.5e-27 (1.1e-25) |
| models/finalists/ascent_micro14_2k5.pico | noise 5% | 45/512 | 8.8% [6.6%, 11.6%] | +39/−25 vs teacher | 0.1 (0.52) |
| models/finalists/ascent_nano9_1k.pico | noise 5% | 20/512 | 3.9% [2.5%, 6.0%] | +17/−28 vs teacher | 0.14 (0.54) |
| models/finalists/ascent_pico4_512.pico | noise 5% | 26/512 | 5.1% [3.5%, 7.3%] | +17/−22 vs teacher | 0.52 (1) |

### eval_ood_dense (split ood, seeds 2700000..2700511)

| Agent | Condition | Wins / n | Success [95% Wilson] | vs reference (+gain/−loss) | McNemar p (Holm) |
|---|---|---:|---|---|---|
| teacher | clean | 317/512 | 61.9% [57.6%, 66.0%] | reference |  |
| student | clean | 181/512 | 35.4% [31.3%, 39.6%] | +42/−178 vs teacher | 4e-21 (5.6e-20) |
| teacher+asce_c548 | clean | 317/512 | 61.9% [57.6%, 66.0%] | +0/−0 vs teacher | 1 (1) |
| models/finalists/ascent_plus52_10k.pico | clean | 272/512 | 53.1% [48.8%, 57.4%] | +56/−101 vs teacher | 0.00041 (0.0033) |
| models/finalists/ascent_core28_5k.pico | clean | 246/512 | 48.0% [43.7%, 52.4%] | +46/−117 vs teacher | 2.5e-08 (2.5e-07) |
| models/finalists/ascent_core28_5k.pico+asce_c548 | clean | 246/512 | 48.0% [43.7%, 52.4%] | +46/−117 vs teacher | 2.5e-08 (2.5e-07) |
| models/finalists/ascent_core28n_5k.pico | clean | 240/512 | 46.9% [42.6%, 51.2%] | +54/−131 vs teacher | 1.4e-08 (1.6e-07) |
| models/finalists/ascent_micro14_2k5.pico | clean | 205/512 | 40.0% [35.9%, 44.3%] | +29/−141 vs teacher | 7.2e-19 (9.4e-18) |
| models/finalists/ascent_nano9_1k.pico | clean | 92/512 | 18.0% [14.9%, 21.5%] | +14/−239 vs teacher | 5.1e-54 (8.2e-53) |
| models/finalists/ascent_pico4_512.pico | clean | 57/512 | 11.1% [8.7%, 14.2%] | +7/−267 vs teacher | 1.4e-69 (2.6e-68) |
| teacher | noise 5% | 45/512 | 8.8% [6.6%, 11.6%] | reference |  |
| student | noise 5% | 35/512 | 6.8% [5.0%, 9.4%] | +18/−28 vs teacher | 0.18 (0.92) |
| teacher+asce_c548 | noise 5% | 260/512 | 50.8% [46.5%, 55.1%] | +223/−8 vs teacher | 1.1e-55 (1.8e-54) |
| models/finalists/ascent_plus52_10k.pico | noise 5% | 42/512 | 8.2% [6.1%, 10.9%] | +28/−31 vs teacher | 0.79 (1) |
| models/finalists/ascent_core28_5k.pico | noise 5% | 43/512 | 8.4% [6.3%, 11.1%] | +23/−25 vs teacher | 0.89 (1) |
| models/finalists/ascent_core28_5k.pico+asce_c548 | noise 5% | 194/512 | 37.9% [33.8%, 42.2%] | +161/−12 vs teacher | 1.8e-34 (2.7e-33) |
| models/finalists/ascent_core28n_5k.pico | noise 5% | 133/512 | 26.0% [22.4%, 29.9%] | +109/−21 vs teacher | 1.6e-15 (1.9e-14) |
| models/finalists/ascent_micro14_2k5.pico | noise 5% | 43/512 | 8.4% [6.3%, 11.1%] | +24/−26 vs teacher | 0.89 (1) |
| models/finalists/ascent_nano9_1k.pico | noise 5% | 31/512 | 6.1% [4.3%, 8.5%] | +15/−29 vs teacher | 0.049 (0.34) |
| models/finalists/ascent_pico4_512.pico | noise 5% | 33/512 | 6.4% [4.6%, 8.9%] | +22/−34 vs teacher | 0.14 (0.85) |

### eval_ood_dynamic (split ood, seeds 2700000..2700511)

| Agent | Condition | Wins / n | Success [95% Wilson] | vs reference (+gain/−loss) | McNemar p (Holm) |
|---|---|---:|---|---|---|
| teacher | clean | 411/512 | 80.3% [76.6%, 83.5%] | reference |  |
| student | clean | 259/512 | 50.6% [46.3%, 54.9%] | +24/−176 vs teacher | 9.2e-30 (1.3e-28) |
| teacher+asce_c548 | clean | 399/512 | 77.9% [74.1%, 81.3%] | +22/−34 vs teacher | 0.14 (0.7) |
| models/finalists/ascent_plus52_10k.pico | clean | 383/512 | 74.8% [70.9%, 78.4%] | +39/−67 vs teacher | 0.0084 (0.067) |
| models/finalists/ascent_core28_5k.pico | clean | 355/512 | 69.3% [65.2%, 73.2%] | +37/−93 vs teacher | 9.7e-07 (8.7e-06) |
| models/finalists/ascent_core28_5k.pico+asce_c548 | clean | 321/512 | 62.7% [58.4%, 66.8%] | +31/−121 vs teacher | 9.2e-14 (1e-12) |
| models/finalists/ascent_core28n_5k.pico | clean | 319/512 | 62.3% [58.0%, 66.4%] | +36/−128 vs teacher | 2.7e-13 (2.7e-12) |
| models/finalists/ascent_micro14_2k5.pico | clean | 308/512 | 60.2% [55.9%, 64.3%] | +34/−137 vs teacher | 7.4e-16 (8.9e-15) |
| models/finalists/ascent_nano9_1k.pico | clean | 185/512 | 36.1% [32.1%, 40.4%] | +17/−243 vs teacher | 2.2e-52 (3.5e-51) |
| models/finalists/ascent_pico4_512.pico | clean | 133/512 | 26.0% [22.4%, 29.9%] | +15/−293 vs teacher | 4.7e-68 (7.9e-67) |
| teacher | noise 5% | 52/512 | 10.2% [7.8%, 13.1%] | reference |  |
| student | noise 5% | 67/512 | 13.1% [10.4%, 16.3%] | +45/−30 vs teacher | 0.11 (0.63) |
| teacher+asce_c548 | noise 5% | 344/512 | 67.2% [63.0%, 71.1%] | +299/−7 vs teacher | 7.3e-79 (1.3e-77) |
| models/finalists/ascent_plus52_10k.pico | noise 5% | 55/512 | 10.7% [8.3%, 13.7%] | +30/−27 vs teacher | 0.79 (1) |
| models/finalists/ascent_core28_5k.pico | noise 5% | 71/512 | 13.9% [11.1%, 17.1%] | +48/−29 vs teacher | 0.04 (0.28) |
| models/finalists/ascent_core28_5k.pico+asce_c548 | noise 5% | 273/512 | 53.3% [49.0%, 57.6%] | +238/−17 vs teacher | 4.9e-51 (7.4e-50) |
| models/finalists/ascent_core28n_5k.pico | noise 5% | 191/512 | 37.3% [33.2%, 41.6%] | +156/−17 vs teacher | 2.6e-29 (3.4e-28) |
| models/finalists/ascent_micro14_2k5.pico | noise 5% | 48/512 | 9.4% [7.1%, 12.2%] | +30/−34 vs teacher | 0.71 (1) |
| models/finalists/ascent_nano9_1k.pico | noise 5% | 55/512 | 10.7% [8.3%, 13.7%] | +37/−34 vs teacher | 0.81 (1) |
| models/finalists/ascent_pico4_512.pico | noise 5% | 58/512 | 11.3% [8.9%, 14.4%] | +39/−33 vs teacher | 0.56 (1) |

### eval_public_test_final (split public_test, seeds 2600000..2602047)

| Agent | Condition | Wins / n | Success [95% Wilson] | vs reference (+gain/−loss) | McNemar p (Holm) |
|---|---|---:|---|---|---|
| teacher | clean | 1625/2048 | 79.3% [77.5%, 81.0%] | reference |  |
| student | clean | 1046/2048 | 51.1% [48.9%, 53.2%] | +125/−704 vs teacher | 1.2e-98 (3e-97) |
| expert | clean | 1974/2048 | 96.4% [95.5%, 97.1%] | +367/−18 vs teacher | 9.6e-86 (1.9e-84) |
| teacher+asce_original | clean | 1625/2048 | 79.3% [77.5%, 81.0%] | +0/−0 vs teacher | 1 (1) |
| student+asce_original | clean | 1046/2048 | 51.1% [48.9%, 53.2%] | +125/−704 vs teacher | 1.2e-98 (3e-97) |
| teacher+asce_c548 | clean | 1625/2048 | 79.3% [77.5%, 81.0%] | +0/−0 vs teacher | 1 (1) |
| student+asce_c548 | clean | 1046/2048 | 51.1% [48.9%, 53.2%] | +125/−704 vs teacher | 1.2e-98 (3e-97) |
| models/finalists/ascent_plus52_10k.pico | clean | 1524/2048 | 74.4% [72.5%, 76.3%] | +184/−285 vs teacher | 3.6e-06 (3.6e-05) |
| models/finalists/ascent_plus52_10k.pico+asce_c548 | clean | 1524/2048 | 74.4% [72.5%, 76.3%] | +184/−285 vs teacher | 3.6e-06 (3.6e-05) |
| models/finalists/ascent_core28_5k.pico | clean | 1414/2048 | 69.0% [67.0%, 71.0%] | +162/−373 vs teacher | 3.5e-20 (4.6e-19) |
| models/finalists/ascent_core28_5k.pico+asce_c548 | clean | 1414/2048 | 69.0% [67.0%, 71.0%] | +162/−373 vs teacher | 3.5e-20 (4.6e-19) |
| models/finalists/ascent_core28n_5k.pico | clean | 1356/2048 | 66.2% [64.1%, 68.2%] | +184/−453 vs teacher | 4.1e-27 (6.1e-26) |
| models/finalists/ascent_core28n_5k.pico+asce_c548 | clean | 1356/2048 | 66.2% [64.1%, 68.2%] | +184/−453 vs teacher | 4.1e-27 (6.1e-26) |
| models/finalists/ascent_micro14_2k5.pico | clean | 1250/2048 | 61.0% [58.9%, 63.1%] | +142/−517 vs teacher | 6.1e-51 (1.1e-49) |
| models/finalists/ascent_micro14_2k5.pico+asce_c548 | clean | 1250/2048 | 61.0% [58.9%, 63.1%] | +142/−517 vs teacher | 6.1e-51 (1.1e-49) |
| models/finalists/ascent_nano9_1k.pico | clean | 734/2048 | 35.8% [33.8%, 37.9%] | +73/−964 vs teacher | 3.5e-199 (1e-197) |
| models/finalists/ascent_nano9_1k.pico+asce_c548 | clean | 734/2048 | 35.8% [33.8%, 37.9%] | +73/−964 vs teacher | 3.5e-199 (1e-197) |
| models/finalists/ascent_pico4_512.pico | clean | 550/2048 | 26.9% [25.0%, 28.8%] | +47/−1122 vs teacher | 6.1e-268 (2.1e-266) |
| models/finalists/ascent_pico4_512.pico+asce_c548 | clean | 550/2048 | 26.9% [25.0%, 28.8%] | +47/−1122 vs teacher | 6.1e-268 (2.1e-266) |
| teacher | noise 5% | 202/2048 | 9.9% [8.6%, 11.2%] | reference |  |
| student | noise 5% | 217/2048 | 10.6% [9.3%, 12.0%] | +135/−120 vs teacher | 0.38 (1) |
| expert | noise 5% | 353/2048 | 17.2% [15.7%, 18.9%] | +245/−94 vs teacher | 1.2e-16 (1.3e-15) |
| teacher+asce_original | noise 5% | 1393/2048 | 68.0% [66.0%, 70.0%] | +1227/−36 vs teacher | 9.4e-311 (3.4e-309) |
| student+asce_original | noise 5% | 866/2048 | 42.3% [40.2%, 44.4%] | +730/−66 vs teacher | 1.7e-142 (4.5e-141) |
| teacher+asce_c548 | noise 5% | 1393/2048 | 68.0% [66.0%, 70.0%] | +1227/−36 vs teacher | 9.4e-311 (3.4e-309) |
| student+asce_c548 | noise 5% | 866/2048 | 42.3% [40.2%, 44.4%] | +731/−67 vs teacher | 5.7e-142 (1.4e-140) |
| models/finalists/ascent_plus52_10k.pico | noise 5% | 202/2048 | 9.9% [8.6%, 11.2%] | +116/−116 vs teacher | 1 (1) |
| models/finalists/ascent_plus52_10k.pico+asce_c548 | noise 5% | 1249/2048 | 61.0% [58.9%, 63.1%] | +1098/−51 vs teacher | 6.8e-257 (2.2e-255) |
| models/finalists/ascent_core28_5k.pico | noise 5% | 236/2048 | 11.5% [10.2%, 13.0%] | +148/−114 vs teacher | 0.041 (0.29) |
| models/finalists/ascent_core28_5k.pico+asce_c548 | noise 5% | 1167/2048 | 57.0% [54.8%, 59.1%] | +1011/−46 vs teacher | 1.2e-237 (3.6e-236) |
| models/finalists/ascent_core28n_5k.pico | noise 5% | 735/2048 | 35.9% [33.8%, 38.0%] | +625/−92 vs teacher | 3.1e-98 (6.5e-97) |
| models/finalists/ascent_core28n_5k.pico+asce_c548 | noise 5% | 1022/2048 | 49.9% [47.7%, 52.1%] | +900/−80 vs teacher | 2.2e-176 (5.8e-175) |
| models/finalists/ascent_micro14_2k5.pico | noise 5% | 253/2048 | 12.4% [11.0%, 13.8%] | +162/−111 vs teacher | 0.0024 (0.019) |
| models/finalists/ascent_micro14_2k5.pico+asce_c548 | noise 5% | 1024/2048 | 50.0% [47.8%, 52.2%] | +887/−65 vs teacher | 3e-185 (8.4e-184) |
| models/finalists/ascent_nano9_1k.pico | noise 5% | 195/2048 | 9.5% [8.3%, 10.9%] | +126/−133 vs teacher | 0.71 (1) |
| models/finalists/ascent_nano9_1k.pico+asce_c548 | noise 5% | 556/2048 | 27.1% [25.3%, 29.1%] | +445/−91 vs teacher | 5.6e-57 (1.1e-55) |
| models/finalists/ascent_pico4_512.pico | noise 5% | 205/2048 | 10.0% [8.8%, 11.4%] | +136/−133 vs teacher | 0.9 (1) |
| models/finalists/ascent_pico4_512.pico+asce_c548 | noise 5% | 430/2048 | 21.0% [19.3%, 22.8%] | +343/−115 vs teacher | 2.1e-27 (3.4e-26) |

### eval_replicates_locked_final (split locked_final, seeds 3200000..3204095)

| Agent | Condition | Wins / n | Success [95% Wilson] | vs reference (+gain/−loss) | McNemar p (Holm) |
|---|---|---:|---|---|---|
| models/students/plus52_v2i4_s1.pico | clean | 3124/4096 | 76.3% [74.9%, 77.5%] | reference |  |
| models/students/plus52_v2i4_s1.pico+asce_c548 | clean | 3124/4096 | 76.3% [74.9%, 77.5%] | +0/−0 vs models/students/plus52_v2i4_s1.pico | 1 (1) |
| models/students/plus52_v2i4_s2.pico | clean | 3140/4096 | 76.7% [75.3%, 77.9%] | +488/−472 vs models/students/plus52_v2i4_s1.pico | 0.63 (1) |
| models/students/plus52_v2i4_s2.pico+asce_c548 | clean | 3140/4096 | 76.7% [75.3%, 77.9%] | +488/−472 vs models/students/plus52_v2i4_s1.pico | 0.63 (1) |
| models/students/core28_v1_s1.pico | clean | 2821/4096 | 68.9% [67.4%, 70.3%] | +389/−692 vs models/students/plus52_v2i4_s1.pico | 2.3e-20 (3.7e-19) |
| models/students/core28_v1_s1.pico+asce_c548 | clean | 2821/4096 | 68.9% [67.4%, 70.3%] | +389/−692 vs models/students/plus52_v2i4_s1.pico | 2.3e-20 (3.7e-19) |
| models/students/core28_v1_s2.pico | clean | 2762/4096 | 67.4% [66.0%, 68.8%] | +374/−736 vs models/students/plus52_v2i4_s1.pico | 7.9e-28 (1.4e-26) |
| models/students/core28_v1_s2.pico+asce_c548 | clean | 2762/4096 | 67.4% [66.0%, 68.8%] | +374/−736 vs models/students/plus52_v2i4_s1.pico | 7.9e-28 (1.4e-26) |
| models/students/core28_v1_noise_s1.pico | clean | 2406/4096 | 58.7% [57.2%, 60.2%] | +338/−1056 vs models/students/plus52_v2i4_s1.pico | 3.7e-86 (8.1e-85) |
| models/students/core28_v1_noise_s1.pico+asce_c548 | clean | 2406/4096 | 58.7% [57.2%, 60.2%] | +338/−1056 vs models/students/plus52_v2i4_s1.pico | 3.7e-86 (8.1e-85) |
| models/students/core28_v1_noise_s2.pico | clean | 2548/4096 | 62.2% [60.7%, 63.7%] | +386/−962 vs models/students/plus52_v2i4_s1.pico | 5e-57 (1e-55) |
| models/students/core28_v1_noise_s2.pico+asce_c548 | clean | 2548/4096 | 62.2% [60.7%, 63.7%] | +386/−962 vs models/students/plus52_v2i4_s1.pico | 5e-57 (1e-55) |
| models/students/micro14_v1_s1.pico | clean | 2378/4096 | 58.1% [56.5%, 59.6%] | +329/−1075 vs models/students/plus52_v2i4_s1.pico | 1.6e-92 (3.8e-91) |
| models/students/micro14_v1_s1.pico+asce_c548 | clean | 2378/4096 | 58.1% [56.5%, 59.6%] | +329/−1075 vs models/students/plus52_v2i4_s1.pico | 1.6e-92 (3.8e-91) |
| models/students/micro14_v1_s2.pico | clean | 2162/4096 | 52.8% [51.3%, 54.3%] | +307/−1269 vs models/students/plus52_v2i4_s1.pico | 8.1e-139 (2.2e-137) |
| models/students/micro14_v1_s2.pico+asce_c548 | clean | 2162/4096 | 52.8% [51.3%, 54.3%] | +307/−1269 vs models/students/plus52_v2i4_s1.pico | 8.1e-139 (2.2e-137) |
| models/students/nano9_v2i3_s1.pico | clean | 1482/4096 | 36.2% [34.7%, 37.7%] | +182/−1824 vs models/students/plus52_v2i4_s1.pico | 0 (0) |
| models/students/nano9_v2i3_s1.pico+asce_c548 | clean | 1482/4096 | 36.2% [34.7%, 37.7%] | +182/−1824 vs models/students/plus52_v2i4_s1.pico | 0 (0) |
| models/students/nano9_v2i3_s2.pico | clean | 1684/4096 | 41.1% [39.6%, 42.6%] | +211/−1651 vs models/students/plus52_v2i4_s1.pico | 1.2e-276 (3.9e-275) |
| models/students/nano9_v2i3_s2.pico+asce_c548 | clean | 1684/4096 | 41.1% [39.6%, 42.6%] | +211/−1651 vs models/students/plus52_v2i4_s1.pico | 1.2e-276 (3.9e-275) |
| models/students/pico4_v2i3_s1.pico | clean | 549/4096 | 13.4% [12.4%, 14.5%] | +65/−2640 vs models/students/plus52_v2i4_s1.pico | 0 (0) |
| models/students/pico4_v2i3_s1.pico+asce_c548 | clean | 549/4096 | 13.4% [12.4%, 14.5%] | +65/−2640 vs models/students/plus52_v2i4_s1.pico | 0 (0) |
| models/students/pico4_v2i3_s2.pico | clean | 520/4096 | 12.7% [11.7%, 13.7%] | +53/−2657 vs models/students/plus52_v2i4_s1.pico | 0 (0) |
| models/students/pico4_v2i3_s2.pico+asce_c548 | clean | 520/4096 | 12.7% [11.7%, 13.7%] | +53/−2657 vs models/students/plus52_v2i4_s1.pico | 0 (0) |
| models/students/plus52_v2i4_s1.pico | noise 5% | 381/4096 | 9.3% [8.4%, 10.2%] | reference |  |
| models/students/plus52_v2i4_s1.pico+asce_c548 | noise 5% | 2634/4096 | 64.3% [62.8%, 65.8%] | +2309/−56 vs models/students/plus52_v2i4_s1.pico | 0 (0) |
| models/students/plus52_v2i4_s2.pico | noise 5% | 426/4096 | 10.4% [9.5%, 11.4%] | +268/−223 vs models/students/plus52_v2i4_s1.pico | 0.047 (0.23) |
| models/students/plus52_v2i4_s2.pico+asce_c548 | noise 5% | 2600/4096 | 63.5% [62.0%, 64.9%] | +2282/−63 vs models/students/plus52_v2i4_s1.pico | 0 (0) |
| models/students/core28_v1_s1.pico | noise 5% | 509/4096 | 12.4% [11.5%, 13.5%] | +343/−215 vs models/students/plus52_v2i4_s1.pico | 6.7e-08 (8.7e-07) |
| models/students/core28_v1_s1.pico+asce_c548 | noise 5% | 2279/4096 | 55.6% [54.1%, 57.2%] | +1989/−91 vs models/students/plus52_v2i4_s1.pico | 0 (0) |
| models/students/core28_v1_s2.pico | noise 5% | 485/4096 | 11.8% [10.9%, 12.9%] | +309/−205 vs models/students/plus52_v2i4_s1.pico | 5.2e-06 (6.2e-05) |
| models/students/core28_v1_s2.pico+asce_c548 | noise 5% | 2290/4096 | 55.9% [54.4%, 57.4%] | +1992/−83 vs models/students/plus52_v2i4_s1.pico | 0 (0) |
| models/students/core28_v1_noise_s1.pico | noise 5% | 1198/4096 | 29.2% [27.9%, 30.7%] | +993/−176 vs models/students/plus52_v2i4_s1.pico | 1.2e-138 (3.1e-137) |
| models/students/core28_v1_noise_s1.pico+asce_c548 | noise 5% | 1748/4096 | 42.7% [41.2%, 44.2%] | +1489/−122 vs models/students/plus52_v2i4_s1.pico | 4.1e-299 (1.4e-297) |
| models/students/core28_v1_noise_s2.pico | noise 5% | 1445/4096 | 35.3% [33.8%, 36.8%] | +1226/−162 vs models/students/plus52_v2i4_s1.pico | 1.8e-202 (5.3e-201) |
| models/students/core28_v1_noise_s2.pico+asce_c548 | noise 5% | 1945/4096 | 47.5% [46.0%, 49.0%] | +1687/−123 vs models/students/plus52_v2i4_s1.pico | 0 (0) |
| models/students/micro14_v1_s1.pico | noise 5% | 446/4096 | 10.9% [10.0%, 11.9%] | +287/−222 vs models/students/plus52_v2i4_s1.pico | 0.0045 (0.041) |
| models/students/micro14_v1_s1.pico+asce_c548 | noise 5% | 1881/4096 | 45.9% [44.4%, 47.5%] | +1617/−117 vs models/students/plus52_v2i4_s1.pico | 0 (0) |
| models/students/micro14_v1_s2.pico | noise 5% | 482/4096 | 11.8% [10.8%, 12.8%] | +322/−221 vs models/students/plus52_v2i4_s1.pico | 1.7e-05 (0.00019) |
| models/students/micro14_v1_s2.pico+asce_c548 | noise 5% | 1713/4096 | 41.8% [40.3%, 43.3%] | +1463/−131 vs models/students/plus52_v2i4_s1.pico | 5.2e-285 (1.7e-283) |
| models/students/nano9_v2i3_s1.pico | noise 5% | 415/4096 | 10.1% [9.2%, 11.1%] | +269/−235 vs models/students/plus52_v2i4_s1.pico | 0.14 (0.57) |
| models/students/nano9_v2i3_s1.pico+asce_c548 | noise 5% | 1216/4096 | 29.7% [28.3%, 31.1%] | +999/−164 vs models/students/plus52_v2i4_s1.pico | 1.9e-146 (5.3e-145) |
| models/students/nano9_v2i3_s2.pico | noise 5% | 434/4096 | 10.6% [9.7%, 11.6%] | +300/−247 vs models/students/plus52_v2i4_s1.pico | 0.026 (0.16) |
| models/students/nano9_v2i3_s2.pico+asce_c548 | noise 5% | 1432/4096 | 35.0% [33.5%, 36.4%] | +1195/−144 vs models/students/plus52_v2i4_s1.pico | 2.1e-206 (6.3e-205) |
| models/students/pico4_v2i3_s1.pico | noise 5% | 318/4096 | 7.8% [7.0%, 8.6%] | +219/−282 vs models/students/plus52_v2i4_s1.pico | 0.0056 (0.044) |
| models/students/pico4_v2i3_s1.pico+asce_c548 | noise 5% | 482/4096 | 11.8% [10.8%, 12.8%] | +373/−272 vs models/students/plus52_v2i4_s1.pico | 8e-05 (0.0008) |
| models/students/pico4_v2i3_s2.pico | noise 5% | 226/4096 | 5.5% [4.9%, 6.3%] | +151/−306 vs models/students/plus52_v2i4_s1.pico | 3.5e-13 (4.9e-12) |
| models/students/pico4_v2i3_s2.pico+asce_c548 | noise 5% | 442/4096 | 10.8% [9.9%, 11.8%] | +325/−264 vs models/students/plus52_v2i4_s1.pico | 0.013 (0.094) |

### eval_replicates_public_test (split public_test, seeds 2600000..2602047)

| Agent | Condition | Wins / n | Success [95% Wilson] | vs reference (+gain/−loss) | McNemar p (Holm) |
|---|---|---:|---|---|---|
| models/students/plus52_v2i4_s1.pico | clean | 1579/2048 | 77.1% [75.2%, 78.9%] | reference |  |
| models/students/plus52_v2i4_s1.pico+asce_c548 | clean | 1579/2048 | 77.1% [75.2%, 78.9%] | +0/−0 vs models/students/plus52_v2i4_s1.pico | 1 (1) |
| models/students/plus52_v2i4_s2.pico | clean | 1532/2048 | 74.8% [72.9%, 76.6%] | +218/−265 vs models/students/plus52_v2i4_s1.pico | 0.036 (0.33) |
| models/students/plus52_v2i4_s2.pico+asce_c548 | clean | 1532/2048 | 74.8% [72.9%, 76.6%] | +218/−265 vs models/students/plus52_v2i4_s1.pico | 0.036 (0.33) |
| models/students/core28_v1_s1.pico | clean | 1404/2048 | 68.6% [66.5%, 70.5%] | +175/−350 vs models/students/plus52_v2i4_s1.pico | 1.8e-14 (2.9e-13) |
| models/students/core28_v1_s1.pico+asce_c548 | clean | 1404/2048 | 68.6% [66.5%, 70.5%] | +175/−350 vs models/students/plus52_v2i4_s1.pico | 1.8e-14 (2.9e-13) |
| models/students/core28_v1_s2.pico | clean | 1380/2048 | 67.4% [65.3%, 69.4%] | +156/−355 vs models/students/plus52_v2i4_s1.pico | 7.1e-19 (1.3e-17) |
| models/students/core28_v1_s2.pico+asce_c548 | clean | 1380/2048 | 67.4% [65.3%, 69.4%] | +156/−355 vs models/students/plus52_v2i4_s1.pico | 7.1e-19 (1.3e-17) |
| models/students/core28_v1_noise_s1.pico | clean | 1229/2048 | 60.0% [57.9%, 62.1%] | +182/−532 vs models/students/plus52_v2i4_s1.pico | 1.3e-40 (2.8e-39) |
| models/students/core28_v1_noise_s1.pico+asce_c548 | clean | 1229/2048 | 60.0% [57.9%, 62.1%] | +182/−532 vs models/students/plus52_v2i4_s1.pico | 1.3e-40 (2.8e-39) |
| models/students/core28_v1_noise_s2.pico | clean | 1274/2048 | 62.2% [60.1%, 64.3%] | +181/−486 vs models/students/plus52_v2i4_s1.pico | 4e-33 (8e-32) |
| models/students/core28_v1_noise_s2.pico+asce_c548 | clean | 1274/2048 | 62.2% [60.1%, 64.3%] | +181/−486 vs models/students/plus52_v2i4_s1.pico | 4e-33 (8e-32) |
| models/students/micro14_v1_s1.pico | clean | 1162/2048 | 56.7% [54.6%, 58.9%] | +152/−569 vs models/students/plus52_v2i4_s1.pico | 1.7e-57 (4e-56) |
| models/students/micro14_v1_s1.pico+asce_c548 | clean | 1162/2048 | 56.7% [54.6%, 58.9%] | +152/−569 vs models/students/plus52_v2i4_s1.pico | 1.7e-57 (4e-56) |
| models/students/micro14_v1_s2.pico | clean | 1076/2048 | 52.5% [50.4%, 54.7%] | +130/−633 vs models/students/plus52_v2i4_s1.pico | 3.7e-80 (1e-78) |
| models/students/micro14_v1_s2.pico+asce_c548 | clean | 1076/2048 | 52.5% [50.4%, 54.7%] | +130/−633 vs models/students/plus52_v2i4_s1.pico | 3.7e-80 (1e-78) |
| models/students/nano9_v2i3_s1.pico | clean | 748/2048 | 36.5% [34.5%, 38.6%] | +86/−917 vs models/students/plus52_v2i4_s1.pico | 3.2e-176 (1.2e-174) |
| models/students/nano9_v2i3_s1.pico+asce_c548 | clean | 748/2048 | 36.5% [34.5%, 38.6%] | +86/−917 vs models/students/plus52_v2i4_s1.pico | 3.2e-176 (1.2e-174) |
| models/students/nano9_v2i3_s2.pico | clean | 893/2048 | 43.6% [41.5%, 45.8%] | +108/−794 vs models/students/plus52_v2i4_s1.pico | 9.5e-130 (3e-128) |
| models/students/nano9_v2i3_s2.pico+asce_c548 | clean | 893/2048 | 43.6% [41.5%, 45.8%] | +108/−794 vs models/students/plus52_v2i4_s1.pico | 9.5e-130 (3e-128) |
| models/students/pico4_v2i3_s1.pico | clean | 269/2048 | 13.1% [11.7%, 14.7%] | +24/−1334 vs models/students/plus52_v2i4_s1.pico | 0 (0) |
| models/students/pico4_v2i3_s1.pico+asce_c548 | clean | 269/2048 | 13.1% [11.7%, 14.7%] | +24/−1334 vs models/students/plus52_v2i4_s1.pico | 0 (0) |
| models/students/pico4_v2i3_s2.pico | clean | 255/2048 | 12.5% [11.1%, 14.0%] | +24/−1348 vs models/students/plus52_v2i4_s1.pico | 0 (0) |
| models/students/pico4_v2i3_s2.pico+asce_c548 | clean | 255/2048 | 12.5% [11.1%, 14.0%] | +24/−1348 vs models/students/plus52_v2i4_s1.pico | 0 (0) |
| models/students/plus52_v2i4_s1.pico | noise 5% | 200/2048 | 9.8% [8.6%, 11.1%] | reference |  |
| models/students/plus52_v2i4_s1.pico+asce_c548 | noise 5% | 1309/2048 | 63.9% [61.8%, 66.0%] | +1141/−32 vs models/students/plus52_v2i4_s1.pico | 6.6e-291 (2.7e-289) |
| models/students/plus52_v2i4_s2.pico | noise 5% | 210/2048 | 10.3% [9.0%, 11.6%] | +125/−115 vs models/students/plus52_v2i4_s1.pico | 0.56 (1) |
| models/students/plus52_v2i4_s2.pico+asce_c548 | noise 5% | 1326/2048 | 64.7% [62.7%, 66.8%] | +1151/−25 vs models/students/plus52_v2i4_s1.pico | 5.7e-303 (2.4e-301) |
| models/students/core28_v1_s1.pico | noise 5% | 243/2048 | 11.9% [10.5%, 13.3%] | +145/−102 vs models/students/plus52_v2i4_s1.pico | 0.0074 (0.081) |
| models/students/core28_v1_s1.pico+asce_c548 | noise 5% | 1173/2048 | 57.3% [55.1%, 59.4%] | +1021/−48 vs models/students/plus52_v2i4_s1.pico | 2.3e-238 (9e-237) |
| models/students/core28_v1_s2.pico | noise 5% | 247/2048 | 12.1% [10.7%, 13.5%] | +148/−101 vs models/students/plus52_v2i4_s1.pico | 0.0035 (0.042) |
| models/students/core28_v1_s2.pico+asce_c548 | noise 5% | 1162/2048 | 56.7% [54.6%, 58.9%] | +1013/−51 vs models/students/plus52_v2i4_s1.pico | 4.8e-233 (1.9e-231) |
| models/students/core28_v1_noise_s1.pico | noise 5% | 598/2048 | 29.2% [27.3%, 31.2%] | +474/−76 vs models/students/plus52_v2i4_s1.pico | 2.8e-71 (7.2e-70) |
| models/students/core28_v1_noise_s1.pico+asce_c548 | noise 5% | 886/2048 | 43.3% [41.1%, 45.4%] | +758/−72 vs models/students/plus52_v2i4_s1.pico | 3.2e-145 (1e-143) |
| models/students/core28_v1_noise_s2.pico | noise 5% | 709/2048 | 34.6% [32.6%, 36.7%] | +594/−85 vs models/students/plus52_v2i4_s1.pico | 7e-95 (2e-93) |
| models/students/core28_v1_noise_s2.pico+asce_c548 | noise 5% | 985/2048 | 48.1% [45.9%, 50.3%] | +841/−56 vs models/students/plus52_v2i4_s1.pico | 1.1e-180 (4.3e-179) |
| models/students/micro14_v1_s1.pico | noise 5% | 227/2048 | 11.1% [9.8%, 12.5%] | +141/−114 vs models/students/plus52_v2i4_s1.pico | 0.1 (0.72) |
| models/students/micro14_v1_s1.pico+asce_c548 | noise 5% | 915/2048 | 44.7% [42.5%, 46.8%] | +783/−68 vs models/students/plus52_v2i4_s1.pico | 6.5e-155 (2.3e-153) |
| models/students/micro14_v1_s2.pico | noise 5% | 237/2048 | 11.6% [10.3%, 13.0%] | +153/−116 vs models/students/plus52_v2i4_s1.pico | 0.028 (0.28) |
| models/students/micro14_v1_s2.pico+asce_c548 | noise 5% | 891/2048 | 43.5% [41.4%, 45.7%] | +759/−68 vs models/students/plus52_v2i4_s1.pico | 1.4e-148 (4.9e-147) |
| models/students/nano9_v2i3_s1.pico | noise 5% | 195/2048 | 9.5% [8.3%, 10.9%] | +115/−120 vs models/students/plus52_v2i4_s1.pico | 0.79 (1) |
| models/students/nano9_v2i3_s1.pico+asce_c548 | noise 5% | 584/2048 | 28.5% [26.6%, 30.5%] | +469/−85 vs models/students/plus52_v2i4_s1.pico | 2.6e-65 (6.5e-64) |
| models/students/nano9_v2i3_s2.pico | noise 5% | 209/2048 | 10.2% [9.0%, 11.6%] | +140/−131 vs models/students/plus52_v2i4_s1.pico | 0.63 (1) |
| models/students/nano9_v2i3_s2.pico+asce_c548 | noise 5% | 713/2048 | 34.8% [32.8%, 36.9%] | +578/−65 vs models/students/plus52_v2i4_s1.pico | 9e-104 (2.7e-102) |
| models/students/pico4_v2i3_s1.pico | noise 5% | 144/2048 | 7.0% [6.0%, 8.2%] | +82/−138 vs models/students/plus52_v2i4_s1.pico | 0.00019 (0.0025) |
| models/students/pico4_v2i3_s1.pico+asce_c548 | noise 5% | 230/2048 | 11.2% [9.9%, 12.7%] | +180/−150 vs models/students/plus52_v2i4_s1.pico | 0.11 (0.72) |
| models/students/pico4_v2i3_s2.pico | noise 5% | 125/2048 | 6.1% [5.1%, 7.2%] | +80/−155 vs models/students/plus52_v2i4_s1.pico | 1.1e-06 (1.6e-05) |
| models/students/pico4_v2i3_s2.pico+asce_c548 | noise 5% | 215/2048 | 10.5% [9.2%, 11.9%] | +162/−147 vs models/students/plus52_v2i4_s1.pico | 0.43 (1) |

### eval_v03_asce_big17 (split dev, seeds 1000000..1000255)

| Agent | Condition | Wins / n | Success [95% Wilson] | vs reference (+gain/−loss) | McNemar p (Holm) |
|---|---|---:|---|---|---|
| teacher+asce_c548 | noise 5% | 145/256 | 56.6% [50.5%, 62.6%] | reference |  |
| teacher+asce_c854 | noise 5% | 146/256 | 57.0% [50.9%, 62.9%] | +25/−24 vs teacher+asce_c548 | 1 (1) |
| teacher+asce_c2180 | noise 5% | 146/256 | 57.0% [50.9%, 62.9%] | +25/−24 vs teacher+asce_c548 | 1 (1) |
| teacher+asce_original120 | noise 5% | 146/256 | 57.0% [50.9%, 62.9%] | +25/−24 vs teacher+asce_c548 | 1 (1) |
| teacher | noise 5% | 4/256 | 1.6% [0.6%, 3.9%] | +1/−142 vs teacher+asce_c548 | 2.6e-41 (1.8e-40) |
| models/finalists/ascent_core28_5k.pico+asce_c548 | noise 5% | 118/256 | 46.1% [40.1%, 52.2%] | +38/−65 vs teacher+asce_c548 | 0.01 (0.05) |
| models/finalists/ascent_core28_5k.pico+asce_c2180 | noise 5% | 135/256 | 52.7% [46.6%, 58.8%] | +50/−60 vs teacher+asce_c548 | 0.39 (1) |
| models/finalists/ascent_core28_5k.pico | noise 5% | 17/256 | 6.6% [4.2%, 10.4%] | +5/−133 vs teacher+asce_c548 | 2.3e-33 (1.4e-32) |

### eval_validation_selection (split validation, seeds 1500000..1500511)

| Agent | Condition | Wins / n | Success [95% Wilson] | vs reference (+gain/−loss) | McNemar p (Holm) |
|---|---|---:|---|---|---|
| teacher | clean | 420/512 | 82.0% [78.5%, 85.1%] | reference |  |
| student | clean | 267/512 | 52.1% [47.8%, 56.4%] | +27/−180 vs teacher | 6e-29 (2.3e-27) |
| student+asce_c548 | clean | 267/512 | 52.1% [47.8%, 56.4%] | +27/−180 vs teacher | 6e-29 (2.3e-27) |
| models/students/core_s0.pico | clean | 333/512 | 65.0% [60.8%, 69.0%] | +31/−118 vs teacher | 3.7e-13 (9.7e-12) |
| models/students/core_s0.pico+asce_c548 | clean | 333/512 | 65.0% [60.8%, 69.0%] | +31/−118 vs teacher | 3.7e-13 (9.7e-12) |
| models/students/core_teacherlabel_s0.pico | clean | 338/512 | 66.0% [61.8%, 70.0%] | +32/−114 vs teacher | 5.4e-12 (1.2e-10) |
| models/students/core_teacherlabel_s0.pico+asce_c548 | clean | 338/512 | 66.0% [61.8%, 70.0%] | +32/−114 vs teacher | 5.4e-12 (1.2e-10) |
| models/students/core28_v1.pico | clean | 339/512 | 66.2% [62.0%, 70.2%] | +29/−110 vs teacher | 2.6e-12 (6.4e-11) |
| models/students/core28_v1.pico+asce_c548 | clean | 339/512 | 66.2% [62.0%, 70.2%] | +29/−110 vs teacher | 2.6e-12 (6.4e-11) |
| models/students/core28_v1_noise.pico | clean | 329/512 | 64.3% [60.0%, 68.3%] | +32/−123 vs teacher | 8.8e-14 (2.5e-12) |
| models/students/core28_v1_noise.pico+asce_c548 | clean | 329/512 | 64.3% [60.0%, 68.3%] | +32/−123 vs teacher | 8.8e-14 (2.5e-12) |
| models/students/core37_v2i3.pico | clean | 339/512 | 66.2% [62.0%, 70.2%] | +32/−113 vs teacher | 8.5e-12 (1.7e-10) |
| models/students/core37_v2i3.pico+asce_c548 | clean | 339/512 | 66.2% [62.0%, 70.2%] | +32/−113 vs teacher | 8.5e-12 (1.7e-10) |
| models/students/core48_v2i2.pico | clean | 274/512 | 53.5% [49.2%, 57.8%] | +34/−180 vs teacher | 3.4e-25 (1.1e-23) |
| models/students/core48_v2i2.pico+asce_c548 | clean | 274/512 | 53.5% [49.2%, 57.8%] | +34/−180 vs teacher | 3.4e-25 (1.1e-23) |
| models/students/plus52_v2i4.pico | clean | 380/512 | 74.2% [70.3%, 77.8%] | +40/−80 vs teacher | 0.00033 (0.005) |
| models/students/plus52_v2i4.pico+asce_c548 | clean | 380/512 | 74.2% [70.3%, 77.8%] | +40/−80 vs teacher | 0.00033 (0.005) |
| models/students/micro21_v2i3.pico | clean | 274/512 | 53.5% [49.2%, 57.8%] | +24/−170 vs teacher | 2.7e-28 (9.6e-27) |
| models/students/micro21_v2i3.pico+asce_c548 | clean | 274/512 | 53.5% [49.2%, 57.8%] | +24/−170 vs teacher | 2.7e-28 (9.6e-27) |
| models/students/micro14_v1.pico | clean | 309/512 | 60.4% [56.1%, 64.5%] | +32/−143 vs teacher | 5.9e-18 (1.8e-16) |
| models/students/micro14_v1.pico+asce_c548 | clean | 309/512 | 60.4% [56.1%, 64.5%] | +32/−143 vs teacher | 5.9e-18 (1.8e-16) |
| models/students/nano9_v2i3.pico | clean | 187/512 | 36.5% [32.5%, 40.8%] | +17/−250 vs teacher | 2.7e-54 (1.2e-52) |
| models/students/nano9_v2i3.pico+asce_c548 | clean | 187/512 | 36.5% [32.5%, 40.8%] | +17/−250 vs teacher | 2.7e-54 (1.2e-52) |
| models/students/nano12_v2i2.pico | clean | 128/512 | 25.0% [21.4%, 28.9%] | +11/−303 vs teacher | 3.8e-75 (2.1e-73) |
| models/students/nano12_v2i2.pico+asce_c548 | clean | 128/512 | 25.0% [21.4%, 28.9%] | +11/−303 vs teacher | 3.8e-75 (2.1e-73) |
| models/students/pico4_v2i3.pico | clean | 132/512 | 25.8% [22.2%, 29.7%] | +13/−301 vs teacher | 2.3e-72 (1.2e-70) |
| models/students/pico4_v2i3.pico+asce_c548 | clean | 132/512 | 25.8% [22.2%, 29.7%] | +13/−301 vs teacher | 2.3e-72 (1.2e-70) |
| models/students/pico6_v2i2.pico | clean | 30/512 | 5.9% [4.1%, 8.2%] | +0/−390 vs teacher | 7.9e-118 (4.4e-116) |
| models/students/pico6_v2i2.pico+asce_c548 | clean | 30/512 | 5.9% [4.1%, 8.2%] | +0/−390 vs teacher | 7.9e-118 (4.4e-116) |
| teacher | noise 5% | 50/512 | 9.8% [7.5%, 12.6%] | reference |  |
| student | noise 5% | 60/512 | 11.7% [9.2%, 14.8%] | +37/−27 vs teacher | 0.26 (1) |
| student+asce_c548 | noise 5% | 227/512 | 44.3% [40.1%, 48.7%] | +193/−16 vs teacher | 9.3e-40 (3.7e-38) |
| models/students/core_s0.pico | noise 5% | 58/512 | 11.3% [8.9%, 14.4%] | +42/−34 vs teacher | 0.42 (1) |
| models/students/core_s0.pico+asce_c548 | noise 5% | 285/512 | 55.7% [51.3%, 59.9%] | +245/−10 vs teacher | 9.6e-60 (4.6e-58) |
| models/students/core_teacherlabel_s0.pico | noise 5% | 72/512 | 14.1% [11.3%, 17.3%] | +41/−19 vs teacher | 0.0062 (0.075) |
| models/students/core_teacherlabel_s0.pico+asce_c548 | noise 5% | 282/512 | 55.1% [50.7%, 59.3%] | +242/−10 vs teacher | 6.8e-59 (3.2e-57) |
| models/students/core28_v1.pico | noise 5% | 58/512 | 11.3% [8.9%, 14.4%] | +36/−28 vs teacher | 0.38 (1) |
| models/students/core28_v1.pico+asce_c548 | noise 5% | 296/512 | 57.8% [53.5%, 62.0%] | +256/−10 vs teacher | 7.2e-63 (3.5e-61) |
| models/students/core28_v1_noise.pico | noise 5% | 182/512 | 35.5% [31.5%, 39.8%] | +146/−14 vs teacher | 7e-29 (2.5e-27) |
| models/students/core28_v1_noise.pico+asce_c548 | noise 5% | 249/512 | 48.6% [44.3%, 53.0%] | +214/−15 vs teacher | 3e-46 (1.3e-44) |
| models/students/core37_v2i3.pico | noise 5% | 58/512 | 11.3% [8.9%, 14.4%] | +36/−28 vs teacher | 0.38 (1) |
| models/students/core37_v2i3.pico+asce_c548 | noise 5% | 265/512 | 51.8% [47.4%, 56.1%] | +223/−8 vs teacher | 1.1e-55 (4.9e-54) |
| models/students/core48_v2i2.pico | noise 5% | 50/512 | 9.8% [7.5%, 12.6%] | +31/−31 vs teacher | 1 (1) |
| models/students/core48_v2i2.pico+asce_c548 | noise 5% | 225/512 | 43.9% [39.7%, 48.3%] | +192/−17 vs teacher | 1.1e-38 (4.1e-37) |
| models/students/plus52_v2i4.pico | noise 5% | 50/512 | 9.8% [7.5%, 12.6%] | +29/−29 vs teacher | 1 (1) |
| models/students/plus52_v2i4.pico+asce_c548 | noise 5% | 316/512 | 61.7% [57.4%, 65.8%] | +275/−9 vs teacher | 1.9e-69 (9.7e-68) |
| models/students/micro21_v2i3.pico | noise 5% | 60/512 | 11.7% [9.2%, 14.8%] | +35/−25 vs teacher | 0.25 (1) |
| models/students/micro21_v2i3.pico+asce_c548 | noise 5% | 232/512 | 45.3% [41.1%, 49.6%] | +197/−15 vs teacher | 1.2e-41 (4.9e-40) |
| models/students/micro14_v1.pico | noise 5% | 56/512 | 10.9% [8.5%, 13.9%] | +38/−32 vs teacher | 0.55 (1) |
| models/students/micro14_v1.pico+asce_c548 | noise 5% | 252/512 | 49.2% [44.9%, 53.5%] | +217/−15 vs teacher | 4.5e-47 (2e-45) |
| models/students/nano9_v2i3.pico | noise 5% | 46/512 | 9.0% [6.8%, 11.8%] | +22/−26 vs teacher | 0.67 (1) |
| models/students/nano9_v2i3.pico+asce_c548 | noise 5% | 126/512 | 24.6% [21.1%, 28.5%] | +89/−13 vs teacher | 4.3e-15 (1.2e-13) |
| models/students/nano12_v2i2.pico | noise 5% | 42/512 | 8.2% [6.1%, 10.9%] | +29/−37 vs teacher | 0.39 (1) |
| models/students/nano12_v2i2.pico+asce_c548 | noise 5% | 93/512 | 18.2% [15.1%, 21.7%] | +74/−31 vs teacher | 3.3e-05 (0.00052) |
| models/students/pico4_v2i3.pico | noise 5% | 46/512 | 9.0% [6.8%, 11.8%] | +28/−32 vs teacher | 0.7 (1) |
| models/students/pico4_v2i3.pico+asce_c548 | noise 5% | 105/512 | 20.5% [17.2%, 24.2%] | +82/−27 vs teacher | 1.3e-07 (2.1e-06) |
| models/students/pico6_v2i2.pico | noise 5% | 5/512 | 1.0% [0.4%, 2.3%] | +3/−48 vs teacher | 2e-11 (3.5e-10) |
| models/students/pico6_v2i2.pico+asce_c548 | noise 5% | 27/512 | 5.3% [3.6%, 7.6%] | +18/−41 vs teacher | 0.0038 (0.049) |
