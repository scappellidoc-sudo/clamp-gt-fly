# C1: soft-stimulus calibration

30 trials per condition. Soft sugar and bitter with the same weight w; lambda chosen so that the GRNs fire at 50 or 100 Hz without state. MN9 = mean of the two sides; GRN = mean of the stimulated left GRNs. Mean ± sd.

## GRN rate obtained (parity check)

| w (mV) | sugar, S50 | sugar, S100 | bitter, S100B50 | bitter, S100B100 |
| --- | --- | --- | --- | --- |
| 0.25 | 50.0 | 99.8 | 50.5 | 99.9 |
| 0.5 | 49.9 | 100.0 | 50.5 | 100.2 |
| 1.0 | 50.3 | 99.9 | 51.6 | 99.7 |
| 2.0 | 50.0 | 99.6 | 51.4 | 99.5 |
| 4.0 | 50.0 | 99.6 | 53.0 | 99.5 |
| 6.0 | 49.6 | 99.5 | 50.7 | 101.4 |
| 8.0 | 51.0 | 101.1 | 50.6 | 102.8 |
| std | 49.4 | 99.5 | 49.8 | 98.9 |

## R1: without modulation, does MN9 stay as with the standard stimulus?

Δ = soft − standard, at equal GRN rate. Threshold: |Δ| < 4 Hz in the conditions without bitter (S50, S100).

| w (mV) | S50 | Δ | S100 | Δ | S100+B50 | Δ | S100+B100 | Δ | R1 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0.25 | 16.1 ± 4.4 | -13.9 | 58.7 ± 4.3 | -3.0 | 42.6 ± 3.6 | +3.9 | 5.8 ± 1.4 | -1.2 | no |
| 0.5 | 20.7 ± 5.2 | -9.3 | 58.6 ± 3.5 | -3.1 | 43.5 ± 4.0 | +4.8 | 6.2 ± 1.6 | -0.8 | no |
| 1.0 | 21.6 ± 5.1 | -8.4 | 60.5 ± 3.8 | -1.2 | 43.6 ± 4.9 | +4.9 | 7.1 ± 2.3 | +0.1 | no |
| 2.0 | 23.5 ± 5.0 | -6.5 | 60.2 ± 3.4 | -1.5 | 40.6 ± 3.3 | +1.9 | 7.1 ± 2.7 | +0.1 | no |
| 4.0 | 23.4 ± 5.0 | -6.6 | 59.9 ± 3.2 | -1.9 | 38.9 ± 3.1 | +0.2 | 7.5 ± 2.1 | +0.5 | no |
| 6.0 | 26.3 ± 5.3 | -3.7 | 62.3 ± 3.4 | +0.6 | 41.8 ± 4.0 | +3.1 | 5.7 ± 2.4 | -1.3 | yes |
| 8.0 | 24.1 ± 5.1 | -5.9 | 58.5 ± 3.8 | -3.2 | 41.9 ± 4.6 | +3.2 | 8.5 ± 2.8 | +1.5 | no |
| std | 30.0 ± 5.6 | +0.0 | 61.7 ± 4.3 | +0.0 | 38.7 ± 4.6 | +0.0 | 7.0 ± 3.0 | +0.0 | yes |

## Effects of inhibition by weight

Cell: Δ in Hz (Welch p).

| Effect | 0.25 | 0.5 | 1.0 | 2.0 | 4.0 | 6.0 | 8.0 | std |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| G3 on MN9 (bitter 50) | +5.5 (0.000) | +4.9 (0.000) | +5.1 (0.000) | +6.9 (0.000) | +7.9 (0.000) | +6.1 (0.000) | +5.1 (0.000) | +2.5 (0.027) |
| G3 on MN9 (bitter 100) | +21.9 (0.000) | +21.1 (0.000) | +20.2 (0.000) | +18.7 (0.000) | +16.0 (0.000) | +14.5 (0.000) | +17.0 (0.000) | +5.5 (0.000) |
| G3 on bitter GRNs (bitter 100) | -19.6 (0.000) | -19.3 (0.000) | -18.2 (0.000) | -16.7 (0.000) | -16.0 (0.000) | -10.2 (0.000) | -17.6 (0.000) | -0.2 (0.670) |
| 6 GABA silenced: bitter GRNs | +9.6 (0.000) | +9.2 (0.000) | +9.0 (0.000) | +9.6 (0.000) | +11.4 (0.000) | +0.9 (0.002) | +10.8 (0.000) | -0.0 (0.934) |
| 6 GABA silenced: MN9 | -5.0 (0.000) | -5.3 (0.000) | -6.0 (0.000) | -5.8 (0.000) | -6.1 (0.000) | -2.1 (0.001) | -6.7 (0.000) | -0.4 (0.597) |
| inhibitors of sweet GRNs silenced: sweet GRNs | +16.6 (0.000) | +15.9 (0.000) | +14.8 (0.000) | +14.2 (0.000) | +14.2 (0.000) | +6.2 (0.000) | +12.9 (0.000) | +0.3 (0.569) |
| inhibitors of sweet GRNs silenced: MN9 | +10.0 (0.000) | +10.5 (0.000) | +7.8 (0.000) | +8.8 (0.000) | +9.3 (0.000) | +4.7 (0.000) | +8.6 (0.000) | +2.0 (0.060) |
| bitter 100 on sweet GRNs (Chu 2014) | -0.2 (0.013) | -0.3 (0.012) | +0.1 (0.486) | +0.2 (0.434) | -0.3 (0.263) | +0.4 (0.095) | -0.4 (0.229) | -1.0 (0.074) |

## R2: convergence towards the current limit (w = 0.25 mV)

Ratio effect(w) / effect(limit), only for effects above 4 Hz at the limit. Threshold: between 0.8 and 1.2.

| w (mV) | G3 on MN9 (bitter 50) | G3 on MN9 (bitter 100) | G3 on bitter GRNs (bitter 100) | 6 GABA silenced: bitter GRNs | 6 GABA silenced: MN9 | inhibitors of sweet GRNs silenced: sweet GRNs | inhibitors of sweet GRNs silenced: MN9 | R2 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0.25 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | yes |
| 0.5 | 0.90 | 0.97 | 0.98 | 0.96 | 1.05 | 0.96 | 1.05 | yes |
| 1.0 | 0.93 | 0.92 | 0.93 | 0.93 | 1.19 | 0.90 | 0.78 | no |
| 2.0 | 1.26 | 0.86 | 0.85 | 1.00 | 1.15 | 0.86 | 0.88 | no |
| 4.0 | 1.43 | 0.73 | 0.81 | 1.18 | 1.22 | 0.86 | 0.93 | no |
| 6.0 | 1.11 | 0.66 | 0.52 | 0.10 | 0.41 | 0.38 | 0.47 | no |
| 8.0 | 0.93 | 0.78 | 0.90 | 1.13 | 1.33 | 0.78 | 0.86 | no |
| std | 0.45 | 0.25 | 0.01 | -0.01 | 0.09 | 0.02 | 0.20 | no |

## Choice

No weight meets R1 and R2 together: by the rule the smallest tested one is used, and this must be stated.