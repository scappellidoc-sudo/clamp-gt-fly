# H6: a meal-scale fructose signal through the brain Gr43a candidates

100 trials per condition, window of 1000 ms, soft stimulus on the sugar GRNs at the Poisson lambdas below (about 45, 59 and 75 Hz of GRN firing; 3065.9 is the M2 calibration point). M2's protocol: left sugar GRNs only, no background input. Glucose is held at 5 mM and trehalose at 20 while fructose varies. The arm `fruttosio` carries Gr43a_fructose_sensor and no other rule; `nessuna_regola` carries none, so what it does is the simulation's own noise.

## 1. MN9, mean Hz, per arm and fructose

| arm | fructose_mm | 2500.0 | 3065.9 | 3750.0 |
| --- | --- | --- | --- | --- |
| fruttosio | 0 | 15 | 35.58 | 51.06 |
| fruttosio | 1.9 | 15.3 | 36.1 | 51.15 |
| fruttosio | 5 | 14.48 | 35.8 | 51.3 |
| fruttosio | 10 | 14.99 | 36.43 | 50.6 |
| fruttosio | 19.2 | 15.34 | 36.05 | 50.66 |
| nessuna_regola | 19.2 | 15.72 | 36.31 | 50.98 |

Standard deviation over the trials:

| arm | fructose_mm | 2500.0 | 3065.9 | 3750.0 |
| --- | --- | --- | --- | --- |
| fruttosio | 0 | 4.98 | 4.6 | 4.03 |
| fruttosio | 1.9 | 4.55 | 3.93 | 3.97 |
| fruttosio | 5 | 4.4 | 4.38 | 3.84 |
| fruttosio | 10 | 4.41 | 4.2 | 3.9 |
| fruttosio | 19.2 | 4.55 | 4.49 | 4.19 |
| nessuna_regola | 19.2 | 4.54 | 4.19 | 3.96 |

The two sides apart. Only the left sugar GRNs are stimulated, so MN9_L and MN9_R are not the same condition; the table above is their mean per trial.

| ('arm', '') | ('fructose_mm', '') | (2500.0, 'MN9_L') | (2500.0, 'MN9_R') | (3065.9, 'MN9_L') | (3065.9, 'MN9_R') | (3750.0, 'MN9_L') | (3750.0, 'MN9_R') |
| --- | --- | --- | --- | --- | --- | --- | --- |
| fruttosio | 0 | 11.11 | 18.89 | 27.22 | 43.95 | 39.04 | 63.07 |
| fruttosio | 1.9 | 11.16 | 19.45 | 27.23 | 44.97 | 38.91 | 63.39 |
| fruttosio | 5 | 10.52 | 18.44 | 26.97 | 44.64 | 39.49 | 63.1 |
| fruttosio | 10 | 10.87 | 19.11 | 28 | 44.86 | 38.8 | 62.41 |
| fruttosio | 19.2 | 11.22 | 19.45 | 27.65 | 44.45 | 38.99 | 62.34 |
| nessuna_regola | 19.2 | 11.46 | 19.99 | 27.89 | 44.73 | 39.34 | 62.62 |

## 2. Shift or slope: MN9 at the highest fructose minus MN9 at the lowest

A delta of the same size at every lambda is a shifted curve; one that grows with lambda is a changed slope. |t| > 4.1 is the cut-off used elsewhere in this repo.

| arm | input_hz | mn9_ref_hz | mn9_test_hz | delta_hz | t | n |
| --- | --- | --- | --- | --- | --- | --- |
| fruttosio | 2500 | 15 | 15.335 | 0.335 | 0.497 | 100 |
| fruttosio | 3065.9 | 35.585 | 36.05 | 0.465 | 0.724 | 100 |
| fruttosio | 3750 | 51.055 | 50.665 | -0.39 | -0.671 | 100 |

0 of 3 arm-lambda cells cleared |t| > 4.1.

## 3. Role rates

| ('arm', '') | ('group', '') | (2500.0, 0.0) | (2500.0, 1.9) | (2500.0, 5.0) | (2500.0, 10.0) | (2500.0, 19.2) | (3065.9, 0.0) | (3065.9, 1.9) | (3065.9, 5.0) | (3065.9, 10.0) | (3065.9, 19.2) | (3750.0, 0.0) | (3750.0, 1.9) | (3750.0, 5.0) | (3750.0, 10.0) | (3750.0, 19.2) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| fruttosio | CN_glucose_pair | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| fruttosio | Gr43a_brain_candidate | 0 | 1.72 | 10.05 | 24.68 | 38.74 | 0 | 1.75 | 10.07 | 25.03 | 39.67 | 0 | 1.76 | 9.95 | 24.97 | 38.81 |
| fruttosio | endocrine_IPC | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| fruttosio | sensor_DH44_PI | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| nessuna_regola | CN_glucose_pair |  |  |  |  | 0 |  |  |  |  | 0 |  |  |  |  | 0 |
| nessuna_regola | Gr43a_brain_candidate |  |  |  |  | 0 |  |  |  |  | 0 |  |  |  |  | 0 |
| nessuna_regola | endocrine_IPC |  |  |  |  | 0 |  |  |  |  | 0 |  |  |  |  | 0 |
| nessuna_regola | sensor_DH44_PI |  |  |  |  | 0 |  |  |  |  | 0 |  |  |  |  | 0 |

## 4. The driven cells, the insulin cells and the DH44, neuron by neuron

12 of 90 neuron rows moved beyond the cut-offs (|t| > 4.1 and at least 0.5 Hz).

| arm | input_hz | group | root_id | side | rate_ref_hz | rate_test_hz | delta_hz | t | direction |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| fruttosio | 2500 | Gr43a_brain_candidate | 720575940620360943 | right | 0 | 38.58 | 38.58 | 69.43 | up |
| fruttosio | 2500 | Gr43a_brain_candidate | 720575940624183699 | right | 0 | 38.63 | 38.63 | 62.26 | up |
| fruttosio | 2500 | Gr43a_brain_candidate | 720575940631914856 | left | 0 | 38.66 | 38.66 | 57.07 | up |
| fruttosio | 2500 | Gr43a_brain_candidate | 720575940641785845 | left | 0 | 39.08 | 39.08 | 66.69 | up |
| fruttosio | 3065.9 | Gr43a_brain_candidate | 720575940620360943 | right | 0 | 39.1 | 39.1 | 57.16 | up |
| fruttosio | 3065.9 | Gr43a_brain_candidate | 720575940631914856 | left | 0 | 39.49 | 39.49 | 68.74 | up |
| fruttosio | 3065.9 | Gr43a_brain_candidate | 720575940624183699 | right | 0 | 39.98 | 39.98 | 66.58 | up |
| fruttosio | 3065.9 | Gr43a_brain_candidate | 720575940641785845 | left | 0 | 40.11 | 40.11 | 66.63 | up |
| fruttosio | 3750 | Gr43a_brain_candidate | 720575940641785845 | left | 0 | 38.2 | 38.2 | 60.63 | up |
| fruttosio | 3750 | Gr43a_brain_candidate | 720575940631914856 | left | 0 | 38.31 | 38.31 | 64.68 | up |
| fruttosio | 3750 | Gr43a_brain_candidate | 720575940620360943 | right | 0 | 38.58 | 38.58 | 63.5 | up |
| fruttosio | 3750 | Gr43a_brain_candidate | 720575940624183699 | right | 0 | 40.15 | 40.15 | 60.17 | up |

0 of 54 IPC rows moved. No Gr43a candidate shares a synapse with any IPC, so movement there could only come through the network or from noise.
