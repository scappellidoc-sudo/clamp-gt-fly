# H5: the glucose rule moved across the three corazonin targets

100 trials per condition, window of 1000 ms, soft stimulus on the sugar GRNs at the Poisson lambdas below (about 45, 59 and 75 Hz of GRN firing; 3065.9 is the M2 calibration point). M2's protocol: left sugar GRNs only, no background input. The rule and its parameters are the same in every arm: only the cells it drives change, and no other coupling rule is on. `nessuna_regola` carries no rule, so what it does is the simulation's own noise.

## 1. MN9, mean Hz, per arm and glucose

| arm | glucose_mm | 2500.0 | 3065.9 | 3750.0 |
| --- | --- | --- | --- | --- |
| coppia | 1 | 15.38 | 35.91 | 51.64 |
| coppia | 20 | 15.57 | 35.8 | 51.1 |
| nessuna_regola | 20 | 14.99 | 36.39 | 51.32 |
| quattro | 1 | 14.64 | 35.56 | 51.52 |
| quattro | 20 | 14.64 | 35.83 | 51.04 |
| tutte_e_sei | 1 | 15.36 | 35.32 | 51.56 |
| tutte_e_sei | 20 | 15.11 | 35.93 | 51.29 |

Standard deviation over the trials:

| arm | glucose_mm | 2500.0 | 3065.9 | 3750.0 |
| --- | --- | --- | --- | --- |
| coppia | 1 | 4.68 | 4.21 | 3.72 |
| coppia | 20 | 4.38 | 4.54 | 3.49 |
| nessuna_regola | 20 | 5.17 | 4.87 | 4.06 |
| quattro | 1 | 4.77 | 4.82 | 3.58 |
| quattro | 20 | 4.44 | 4.71 | 3.69 |
| tutte_e_sei | 1 | 5 | 4.8 | 3.49 |
| tutte_e_sei | 20 | 4.22 | 4.62 | 3.67 |

The two sides apart. Only the left sugar GRNs are stimulated, so MN9_L and MN9_R are not the same condition; the table above is their mean per trial.

| ('arm', '') | ('glucose_mm', '') | (2500.0, 'MN9_L') | (2500.0, 'MN9_R') | (3065.9, 'MN9_L') | (3065.9, 'MN9_R') | (3750.0, 'MN9_L') | (3750.0, 'MN9_R') |
| --- | --- | --- | --- | --- | --- | --- | --- |
| coppia | 1 | 11.32 | 19.45 | 27.4 | 44.42 | 39.83 | 63.44 |
| coppia | 20 | 11.25 | 19.89 | 27.62 | 43.99 | 39.21 | 62.99 |
| nessuna_regola | 20 | 10.79 | 19.19 | 27.23 | 45.55 | 39.52 | 63.13 |
| quattro | 1 | 10.8 | 18.49 | 27.16 | 43.96 | 39.59 | 63.45 |
| quattro | 20 | 10.78 | 18.51 | 27.28 | 44.38 | 38.96 | 63.13 |
| tutte_e_sei | 1 | 11.15 | 19.57 | 26.73 | 43.9 | 39.74 | 63.37 |
| tutte_e_sei | 20 | 10.85 | 19.37 | 27.12 | 44.74 | 39.43 | 63.15 |

## 2. Shift or slope: MN9 at 20 mM minus MN9 at 1 mM

A delta of the same size at every lambda is a shifted curve; one that grows with lambda is a changed slope. |t| > 4.1 is the cut-off used elsewhere in this repo.

| arm | input_hz | mn9_ref_hz | mn9_test_hz | delta_hz | t | n |
| --- | --- | --- | --- | --- | --- | --- |
| coppia | 2500 | 15.385 | 15.57 | 0.185 | 0.289 | 100 |
| coppia | 3065.9 | 35.91 | 35.805 | -0.105 | -0.17 | 100 |
| coppia | 3750 | 51.635 | 51.1 | -0.535 | -1.049 | 100 |
| quattro | 2500 | 14.645 | 14.645 | 0 | 0 | 100 |
| quattro | 3065.9 | 35.56 | 35.83 | 0.27 | 0.401 | 100 |
| quattro | 3750 | 51.52 | 51.045 | -0.475 | -0.924 | 100 |
| tutte_e_sei | 2500 | 15.36 | 15.11 | -0.25 | -0.382 | 100 |
| tutte_e_sei | 3065.9 | 35.315 | 35.93 | 0.615 | 0.923 | 100 |
| tutte_e_sei | 3750 | 51.555 | 51.29 | -0.265 | -0.523 | 100 |

0 of 9 arm-lambda cells cleared |t| > 4.1.

## 3. Role rates

| ('arm', '') | ('group', '') | (2500.0, 1.0) | (2500.0, 20.0) | (3065.9, 1.0) | (3065.9, 20.0) | (3750.0, 1.0) | (3750.0, 20.0) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| coppia | CN_glucose_pair | 10.64 | 55.94 | 10.5 | 54.9 | 10.31 | 55.16 |
| coppia | CRZ_DNg27_branch | 0 | 0 | 0 | 0 | 0 | 0 |
| coppia | endocrine_IPC | 0 | 0 | 0 | 0 | 0 | 0 |
| coppia | sensor_DH44_PI | 0 | 0 | 0 | 0 | 0 | 0 |
| coppia | sensor_Hugin_RG | 0 | 0 | 0 | 0 | 0 | 0 |
| nessuna_regola | CN_glucose_pair |  | 0 |  | 0 |  | 0 |
| nessuna_regola | CRZ_DNg27_branch |  | 0 |  | 0 |  | 0 |
| nessuna_regola | endocrine_IPC |  | 0 |  | 0 |  | 0 |
| nessuna_regola | sensor_DH44_PI |  | 0 |  | 0 |  | 0 |
| nessuna_regola | sensor_Hugin_RG |  | 0 |  | 0 |  | 0 |
| quattro | CN_glucose_pair | 0 | 0 | 0 | 0 | 0 | 0 |
| quattro | CRZ_DNg27_branch | 10.18 | 54.87 | 10.3 | 55.14 | 10.32 | 55.46 |
| quattro | endocrine_IPC | 0 | 0 | 0 | 0 | 0 | 0 |
| quattro | sensor_DH44_PI | 0 | 0 | 0 | 0 | 0 | 0 |
| quattro | sensor_Hugin_RG | 0 | 0 | 0 | 0 | 0 | 0 |
| tutte_e_sei | CN_glucose_pair | 10.62 | 55.24 | 10.52 | 55.28 | 10.68 | 53.52 |
| tutte_e_sei | CRZ_DNg27_branch | 10.46 | 55.38 | 10.4 | 55.26 | 10.79 | 55.65 |
| tutte_e_sei | endocrine_IPC | 0 | 0 | 0 | 0 | 0 | 0 |
| tutte_e_sei | sensor_DH44_PI | 0 | 0 | 0 | 0 | 0 | 0 |
| tutte_e_sei | sensor_Hugin_RG | 0 | 0 | 0 | 0 | 0 | 0 |

## 4. The driven cells and the insulin cells, neuron by neuron

36 of 306 neuron rows moved beyond the cut-offs (|t| > 4.1 and at least 0.5 Hz).

| arm | input_hz | group | root_id | side | rate_ref_hz | rate_test_hz | delta_hz | t | direction |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| coppia | 2500 | CN_glucose_pair | 720575940620332141 | right | 10.77 | 54.79 | 44.02 | 45.23 | up |
| coppia | 2500 | CN_glucose_pair | 720575940609268316 | left | 10.5 | 57.09 | 46.59 | 55.7 | up |
| coppia | 3065.9 | CN_glucose_pair | 720575940620332141 | right | 10.46 | 54.39 | 43.93 | 58.11 | up |
| coppia | 3065.9 | CN_glucose_pair | 720575940609268316 | left | 10.53 | 55.4 | 44.87 | 54.85 | up |
| coppia | 3750 | CN_glucose_pair | 720575940609268316 | left | 10.13 | 54.71 | 44.58 | 53.23 | up |
| coppia | 3750 | CN_glucose_pair | 720575940620332141 | right | 10.49 | 55.62 | 45.13 | 54.08 | up |
| quattro | 2500 | CRZ_DNg27_branch | 720575940642666440 | right | 10.57 | 53.76 | 43.19 | 54.8 | up |
| quattro | 2500 | CRZ_DNg27_branch | 720575940614254534 | left | 10.03 | 54.58 | 44.55 | 59.35 | up |
| quattro | 2500 | CRZ_DNg27_branch | 720575940619845552 | right | 10 | 55.07 | 45.07 | 53.22 | up |
| quattro | 2500 | CRZ_DNg27_branch | 720575940610895474 | left | 10.13 | 56.06 | 45.93 | 52.25 | up |
| quattro | 3065.9 | CRZ_DNg27_branch | 720575940610895474 | left | 10.72 | 54.95 | 44.23 | 53.53 | up |
| quattro | 3065.9 | CRZ_DNg27_branch | 720575940642666440 | right | 10.24 | 55.11 | 44.87 | 57.03 | up |
| quattro | 3065.9 | CRZ_DNg27_branch | 720575940614254534 | left | 9.93 | 54.98 | 45.05 | 52.15 | up |
| quattro | 3065.9 | CRZ_DNg27_branch | 720575940619845552 | right | 10.31 | 55.54 | 45.23 | 58.92 | up |
| quattro | 3750 | CRZ_DNg27_branch | 720575940642666440 | right | 10.33 | 55.07 | 44.74 | 49.97 | up |
| quattro | 3750 | CRZ_DNg27_branch | 720575940614254534 | left | 10 | 54.81 | 44.81 | 59.52 | up |
| quattro | 3750 | CRZ_DNg27_branch | 720575940619845552 | right | 10.49 | 55.45 | 44.96 | 55.68 | up |
| quattro | 3750 | CRZ_DNg27_branch | 720575940610895474 | left | 10.47 | 56.53 | 46.06 | 52.98 | up |
| tutte_e_sei | 2500 | CN_glucose_pair | 720575940620332141 | right | 10.73 | 54.31 | 43.58 | 56.01 | up |
| tutte_e_sei | 2500 | CN_glucose_pair | 720575940609268316 | left | 10.51 | 56.16 | 45.65 | 64.58 | up |
| tutte_e_sei | 2500 | CRZ_DNg27_branch | 720575940610895474 | left | 10.71 | 54.45 | 43.74 | 49.24 | up |
| tutte_e_sei | 2500 | CRZ_DNg27_branch | 720575940642666440 | right | 10.45 | 54.68 | 44.23 | 53.88 | up |
| tutte_e_sei | 2500 | CRZ_DNg27_branch | 720575940614254534 | left | 10.61 | 55.91 | 45.3 | 59.9 | up |
| tutte_e_sei | 2500 | CRZ_DNg27_branch | 720575940619845552 | right | 10.09 | 56.47 | 46.38 | 63.35 | up |
| tutte_e_sei | 3065.9 | CN_glucose_pair | 720575940620332141 | right | 10.68 | 54.01 | 43.33 | 53.97 | up |
| tutte_e_sei | 3065.9 | CN_glucose_pair | 720575940609268316 | left | 10.36 | 56.54 | 46.18 | 60.48 | up |
| tutte_e_sei | 3065.9 | CRZ_DNg27_branch | 720575940614254534 | left | 10.67 | 54.58 | 43.91 | 62.23 | up |
| tutte_e_sei | 3065.9 | CRZ_DNg27_branch | 720575940642666440 | right | 10.67 | 55.59 | 44.92 | 57.81 | up |
| tutte_e_sei | 3065.9 | CRZ_DNg27_branch | 720575940619845552 | right | 10.24 | 55.26 | 45.02 | 54.76 | up |
| tutte_e_sei | 3065.9 | CRZ_DNg27_branch | 720575940610895474 | left | 10.03 | 55.6 | 45.57 | 59.25 | up |
| tutte_e_sei | 3750 | CN_glucose_pair | 720575940609268316 | left | 10.62 | 53.33 | 42.71 | 50.48 | up |
| tutte_e_sei | 3750 | CN_glucose_pair | 720575940620332141 | right | 10.74 | 53.7 | 42.96 | 52.17 | up |
| tutte_e_sei | 3750 | CRZ_DNg27_branch | 720575940610895474 | left | 10.61 | 54.75 | 44.14 | 61.2 | up |
| tutte_e_sei | 3750 | CRZ_DNg27_branch | 720575940619845552 | right | 10.83 | 55.35 | 44.52 | 62.13 | up |
| tutte_e_sei | 3750 | CRZ_DNg27_branch | 720575940614254534 | left | 11.21 | 56.02 | 44.81 | 51.41 | up |
| tutte_e_sei | 3750 | CRZ_DNg27_branch | 720575940642666440 | right | 10.52 | 56.49 | 45.97 | 60.38 | up |

0 of 162 IPC rows moved. No corazonin neuron shares a synapse with any IPC, so movement there could only come from a rule or from noise.

---

*Added by hand after the run.* **Scope.** The three arms move the glucose rule across the corazonin cells only. `DH44_glucose_sensor` and `Hugin_glucose` also read haemolymph glucose in layer B and were switched off in every arm, so this run says nothing about them: the null result is about the corazonin route, not about layer B as a whole. H7 has since run those two, alone and together with the corazonin rule, and found the same null. The run resolves a change of 2.7 Hz at λ 2500 and 3065.9 and 2.1 Hz at λ 3750, that is 18%, 7.6% and 4.1% of MN9's baseline.
