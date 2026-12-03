## Training-seed replicates (3 seeds per recipe; seed 0 = frozen finalist)

| Recipe | Split | Clean mean ± sd [min, max] | 5% + c548 mean ± sd | 5% raw mean ± sd |
|---|---|---|---|---|
| ascent_plus52_10k | public_test | 75.4 ± 1.5 [74.4, 77.1] | 63.2 ± 2.0 [61.0, 64.7] | 10.0 ± 0.3 [9.8, 10.3] |
| ascent_plus52_10k | locked_final | 75.8 ± 1.2 [74.5, 76.7] | 63.2 ± 1.2 [61.9, 64.3] | 9.9 ± 0.5 [9.3, 10.4] |
| ascent_core28_5k | public_test | 68.3 ± 0.9 [67.4, 69.0] | 57.0 ± 0.3 [56.7, 57.3] | 11.8 ± 0.3 [11.5, 12.1] |
| ascent_core28_5k | locked_final | 68.0 ± 0.8 [67.4, 68.9] | 56.1 ± 0.6 [55.6, 56.8] | 12.1 ± 0.3 [11.8, 12.4] |
| ascent_core28n_5k | public_test | 62.8 ± 3.1 [60.0, 66.2] | 47.1 ± 3.4 [43.3, 49.9] | 33.2 ± 3.6 [29.2, 35.9] |
| ascent_core28n_5k | locked_final | 61.5 ± 2.5 [58.7, 63.6] | 47.0 ± 4.1 [42.7, 50.7] | 33.6 ± 3.8 [29.2, 36.3] |
| ascent_micro14_2k5 | public_test | 56.8 ± 4.2 [52.5, 61.0] | 46.1 ± 3.5 [43.5, 50.0] | 11.7 ± 0.6 [11.1, 12.4] |
| ascent_micro14_2k5 | locked_final | 57.1 ± 3.9 [52.8, 60.5] | 46.1 ± 4.3 [41.8, 50.5] | 11.5 ± 0.5 [10.9, 11.8] |
| ascent_nano9_1k | public_test | 38.7 ± 4.3 [35.8, 43.6] | 30.2 ± 4.1 [27.1, 34.8] | 9.7 ± 0.4 [9.5, 10.2] |
| ascent_nano9_1k | locked_final | 37.5 ± 3.2 [35.1, 41.1] | 30.8 ± 3.8 [27.6, 35.0] | 10.0 ± 0.6 [9.4, 10.6] |
| ascent_pico4_512 | public_test | 17.5 ± 8.1 [12.5, 26.9] | 14.2 ± 5.9 [10.5, 21.0] | 7.7 ± 2.0 [6.1, 10.0] |
| ascent_pico4_512 | locked_final | 17.0 ± 6.9 [12.7, 25.0] | 14.9 ± 6.2 [10.8, 22.0] | 7.4 ± 1.7 [5.5, 8.9] |

## MPMC (public test, 2,048 layouts per cell; Holm across all rows)

| Comparison | Ref | Arm | Δ [95% CI] | +/− | p (Holm) |
|---|---:|---:|---|---|---:|
| seed 0: MPMC-trained vs core28, clean | 69.0% | 60.0% | -9.1 pp [-11.6, -6.5] | +254/−440 | 2.9e-11 |
| seed 0: MPMC-trained vs core28, 5% raw | 11.5% | 10.7% | -0.8 pp [-2.5, +0.7] | +132/−149 | 1 |
| seed 0: MPMC-trained+c548 vs core28+c548, 5% | 57.0% | 48.5% | -8.5 pp [-11.2, -5.9] | +298/−472 | 6.5e-09 |
| seed 0: MPMC gate (all bits) vs no filter, 5% | 10.7% | 29.1% | +18.4 pp [+16.3, +20.7] | +487/−110 | 3.3e-56 |
| seed 0: MPMC gate (walls only) vs no filter, 5% | 10.7% | 10.3% | -0.4 pp [-1.4, +0.5] | +45/−54 | 1 |
| seed 0: c548+MPMC(walls) vs c548, 5% | 48.5% | 47.9% | -0.6 pp [-1.3, +0.0] | +16/−29 | 1 |
| seed 0: MPMC gate (walls only), clean regression | 60.0% | 59.9% | -0.0 pp [-0.5, +0.4] | +13/−14 | 1 |
| seed 1: MPMC-trained vs core28, clean | 68.6% | 67.7% | -0.8 pp [-3.1, +1.6] | +275/−292 | 1 |
| seed 1: MPMC-trained vs core28, 5% raw | 11.9% | 11.6% | -0.2 pp [-1.9, +1.3] | +138/−143 | 1 |
| seed 1: MPMC-trained+c548 vs core28+c548, 5% | 57.3% | 58.0% | +0.7 pp [-1.9, +3.3] | +357/−342 | 1 |
| seed 1: MPMC gate (all bits) vs no filter, 5% | 11.6% | 29.3% | +17.7 pp [+15.4, +19.9] | +472/−110 | 4.7e-53 |
| seed 1: MPMC gate (walls only) vs no filter, 5% | 11.6% | 10.7% | -0.9 pp [-2.0, +0.1] | +43/−62 | 1 |
| seed 1: c548+MPMC(walls) vs c548, 5% | 58.0% | 57.7% | -0.3 pp [-0.8, +0.2] | +11/−17 | 1 |
| seed 1: MPMC gate (walls only), clean regression | 67.7% | 67.5% | -0.2 pp [-0.4, +0.0] | +1/−5 | 1 |
| seed 2: MPMC-trained vs core28, clean | 67.4% | 67.3% | -0.1 pp [-2.3, +2.1] | +288/−290 | 1 |
| seed 2: MPMC-trained vs core28, 5% raw | 12.1% | 13.2% | +1.1 pp [-0.4, +2.7] | +149/−126 | 1 |
| seed 2: MPMC-trained+c548 vs core28+c548, 5% | 56.7% | 57.0% | +0.3 pp [-2.2, +2.7] | +341/−335 | 1 |
| seed 2: MPMC gate (all bits) vs no filter, 5% | 13.2% | 29.3% | +16.2 pp [+13.9, +18.4] | +467/−136 | 3.9e-42 |
| seed 2: MPMC gate (walls only) vs no filter, 5% | 13.2% | 11.9% | -1.3 pp [-2.4, -0.2] | +53/−80 | 0.36 |
| seed 2: c548+MPMC(walls) vs c548, 5% | 57.0% | 57.5% | +0.4 pp [-0.3, +1.3] | +38/−29 | 1 |
| seed 2: MPMC gate (walls only), clean regression | 67.3% | 66.3% | -1.0 pp [-1.7, -0.4] | +11/−32 | 0.031 |

## Continual learning: default -> dense (public test, 2,048 layouts per world)

Start (ascent_core28_5k): default 69.0%, dense 49.0%.

| Arm | Default (old task) mean ± sd | Dense (new task) mean ± sd |
|---|---|---|
| naive | 70.7 ± 1.3 | 52.4 ± 0.9 |
| ewc | 69.0 ± 0.9 | 49.5 ± 0.8 |
| replay | 70.5 ± 1.3 | 51.1 ± 1.1 |

| Comparison | Ref | Arm | Δ [95% CI] | +/− | p (Holm) |
|---|---:|---:|---|---|---:|
| seed 0: ewc vs naive, default (retention) | 71.2% | 67.9% | -3.3 pp [-5.5, -1.1] | +232/−299 | 0.058 |
| seed 0: ewc vs naive, dense (new task) | 51.5% | 49.5% | -2.0 pp [-4.2, +0.2] | +247/−288 | 0.59 |
| seed 1: ewc vs naive, default (retention) | 69.2% | 69.4% | +0.1 pp [-2.0, +2.2] | +243/−240 | 1 |
| seed 1: ewc vs naive, dense (new task) | 52.5% | 50.3% | -2.1 pp [-4.2, -0.1] | +202/−246 | 0.46 |
| seed 2: ewc vs naive, default (retention) | 71.6% | 69.7% | -2.0 pp [-4.1, +0.1] | +206/−246 | 0.56 |
| seed 2: ewc vs naive, dense (new task) | 53.2% | 48.7% | -4.5 pp [-6.6, -2.4] | +201/−293 | 0.00073 |
| seed 0: replay vs naive, default (retention) | 71.2% | 72.0% | +0.8 pp [-1.4, +3.0] | +276/−259 | 1 |
| seed 0: replay vs naive, dense (new task) | 51.5% | 52.1% | +0.6 pp [-1.6, +2.8] | +273/−261 | 1 |
| seed 1: replay vs naive, default (retention) | 69.2% | 70.2% | +0.9 pp [-1.1, +2.9] | +229/−210 | 1 |
| seed 1: replay vs naive, dense (new task) | 52.5% | 51.4% | -1.1 pp [-3.2, +1.0] | +217/−240 | 1 |
| seed 2: replay vs naive, default (retention) | 71.6% | 69.4% | -2.2 pp [-4.3, -0.2] | +211/−256 | 0.46 |
| seed 2: replay vs naive, dense (new task) | 53.2% | 49.9% | -3.3 pp [-5.6, -1.1] | +222/−290 | 0.045 |
| seed 0: naive vs start, default (forgetting) | 69.0% | 71.2% | +2.1 pp [+0.0, +4.3] | +289/−245 | 0.56 |
| seed 0: naive vs start, dense (learning) | 49.0% | 51.5% | +2.4 pp [+0.1, +4.7] | +306/−256 | 0.46 |
| seed 1: naive vs start, default (forgetting) | 69.0% | 69.2% | +0.2 pp [-2.0, +2.4] | +260/−256 | 1 |
| seed 1: naive vs start, dense (learning) | 49.0% | 52.5% | +3.5 pp [+1.3, +5.6] | +284/−213 | 0.027 |
| seed 2: naive vs start, default (forgetting) | 69.0% | 71.6% | +2.6 pp [+0.5, +4.7] | +268/−215 | 0.23 |
| seed 2: naive vs start, dense (learning) | 49.0% | 53.2% | +4.2 pp [+2.0, +6.3] | +297/−211 | 0.0027 |
