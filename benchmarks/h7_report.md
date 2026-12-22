# H7: DH44 and Hugin, the other glucose sensors of layer B

100 trials per condition, window of 1000 ms, soft stimulus on the sugar GRNs at the Poisson lambdas below (about 45, 59 and 75 Hz of GRN firing; 3065.9 is the M2 calibration point). M2's protocol: left sugar GRNs only, no background input. The arms switch on DH44_glucose_sensor, Hugin_glucose and then both of those with CN_glucose_sensor, each rule with the parameters it has in coupling.yaml and nothing else on. `nessuna_regola` carries no rule, so what it does is the simulation's own noise. Structure computed before the run: benchmarks/h7_reach.csv.

## 1. MN9, mean Hz, per arm and glucose

| arm | glucose_mm | 2500.0 | 3065.9 | 3750.0 |
| --- | --- | --- | --- | --- |
| DH44 | 1 | 14.51 | 35.49 | 50.84 |
| DH44 | 20 | 14.61 | 36.35 | 51.02 |
| Hugin | 1 | 14.66 | 35.15 | 51.22 |
| Hugin | 20 | 14.49 | 35.82 | 51.22 |
| nessuna_regola | 20 | 14.99 | 36.39 | 51.32 |
| tutti_i_sensori | 1 | 14.57 | 36.26 | 51.84 |
| tutti_i_sensori | 20 | 14.84 | 35.63 | 50.6 |

Standard deviation over the trials:

| arm | glucose_mm | 2500.0 | 3065.9 | 3750.0 |
| --- | --- | --- | --- | --- |
| DH44 | 1 | 4.56 | 4.7 | 3.85 |
| DH44 | 20 | 4.78 | 4.6 | 3.71 |
| Hugin | 1 | 4.28 | 4.32 | 3.78 |
| Hugin | 20 | 5.05 | 5.1 | 3.8 |
| nessuna_regola | 20 | 5.17 | 4.87 | 4.06 |
| tutti_i_sensori | 1 | 4.46 | 4.46 | 3.44 |
| tutti_i_sensori | 20 | 4.2 | 4.85 | 3.88 |

The two sides apart. Only the left sugar GRNs are stimulated, so MN9_L and MN9_R are not the same condition; the table above is their mean per trial.

| ('arm', '') | ('glucose_mm', '') | (2500.0, 'MN9_L') | (2500.0, 'MN9_R') | (3065.9, 'MN9_L') | (3065.9, 'MN9_R') | (3750.0, 'MN9_L') | (3750.0, 'MN9_R') |
| --- | --- | --- | --- | --- | --- | --- | --- |
| DH44 | 1 | 10.49 | 18.53 | 27.45 | 43.53 | 39.08 | 62.59 |
| DH44 | 20 | 10.48 | 18.74 | 28.04 | 44.66 | 39.41 | 62.64 |
| Hugin | 1 | 10.54 | 18.77 | 26.69 | 43.61 | 39.39 | 63.06 |
| Hugin | 20 | 10.38 | 18.6 | 27.62 | 44.01 | 39.19 | 63.26 |
| nessuna_regola | 20 | 10.79 | 19.19 | 27.23 | 45.55 | 39.52 | 63.13 |
| tutti_i_sensori | 1 | 10.65 | 18.49 | 27.93 | 44.58 | 39.93 | 63.76 |
| tutti_i_sensori | 20 | 10.62 | 19.07 | 27.31 | 43.95 | 38.58 | 62.61 |

## 2. Shift or slope: MN9 at 20 mM minus MN9 at 1 mM

A delta of the same size at every lambda is a shifted curve; one that grows with lambda is a changed slope. |t| > 4.1 is the cut-off used elsewhere in this repo.

| arm | input_hz | mn9_ref_hz | mn9_test_hz | delta_hz | t | n |
| --- | --- | --- | --- | --- | --- | --- |
| DH44 | 2500 | 14.51 | 14.61 | 0.1 | 0.151 | 100 |
| DH44 | 3065.9 | 35.49 | 36.35 | 0.86 | 1.308 | 100 |
| DH44 | 3750 | 50.835 | 51.025 | 0.19 | 0.355 | 100 |
| Hugin | 2500 | 14.655 | 14.49 | -0.165 | -0.249 | 100 |
| Hugin | 3065.9 | 35.15 | 35.815 | 0.665 | 0.995 | 100 |
| Hugin | 3750 | 51.225 | 51.225 | 0 | 0 | 100 |
| tutti_i_sensori | 2500 | 14.57 | 14.845 | 0.275 | 0.449 | 100 |
| tutti_i_sensori | 3065.9 | 36.255 | 35.63 | -0.625 | -0.949 | 100 |
| tutti_i_sensori | 3750 | 51.845 | 50.595 | -1.25 | -2.412 | 100 |

0 of 9 arm-lambda cells cleared |t| > 4.1.

## 3. Role rates

| ('arm', '') | ('group', '') | (2500.0, 1.0) | (2500.0, 20.0) | (3065.9, 1.0) | (3065.9, 20.0) | (3750.0, 1.0) | (3750.0, 20.0) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| DH44 | CN_glucose_pair | 0 | 0 | 0 | 0 | 0 | 0 |
| DH44 | endocrine_IPC | 0 | 0 | 0 | 0 | 0 | 0 |
| DH44 | sensor_DH44_PI | 13.7 | 56.75 | 13.51 | 56.91 | 13.19 | 56.84 |
| DH44 | sensor_Hugin_RG | 0 | 0 | 0 | 0 | 0 | 0 |
| Hugin | CN_glucose_pair | 0 | 0 | 0 | 0 | 0 | 0 |
| Hugin | endocrine_IPC | 0 | 0 | 0 | 0 | 0 | 0 |
| Hugin | sensor_DH44_PI | 0 | 0 | 0 | 0 | 0 | 0 |
| Hugin | sensor_Hugin_RG | 0.96 | 44.28 | 0.98 | 43.98 | 1.02 | 44.25 |
| nessuna_regola | CN_glucose_pair |  | 0 |  | 0 |  | 0 |
| nessuna_regola | endocrine_IPC |  | 0 |  | 0 |  | 0 |
| nessuna_regola | sensor_DH44_PI |  | 0 |  | 0 |  | 0 |
| nessuna_regola | sensor_Hugin_RG |  | 0 |  | 0 |  | 0 |
| tutti_i_sensori | CN_glucose_pair | 10.32 | 55.3 | 10.4 | 55.53 | 10.25 | 54.78 |
| tutti_i_sensori | endocrine_IPC | 0 | 0 | 0 | 0 | 0 | 0 |
| tutti_i_sensori | sensor_DH44_PI | 13.51 | 56.48 | 13.47 | 56.76 | 13.37 | 57.39 |
| tutti_i_sensori | sensor_Hugin_RG | 0.86 | 44.42 | 1.02 | 44.46 | 1.06 | 43.77 |

## 4. The driven sensors and the insulin cells, neuron by neuron

66 of 270 neuron rows moved beyond the cut-offs (|t| > 4.1 and at least 0.5 Hz).

| arm | input_hz | group | root_id | side | rate_ref_hz | rate_test_hz | delta_hz | t | direction |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| DH44 | 2500 | sensor_DH44_PI | 720575940623011845 | right | 13.81 | 55.58 | 41.77 | 50.32 | up |
| DH44 | 2500 | sensor_DH44_PI | 720575940622872870 | right | 13.86 | 56.86 | 43 | 48.24 | up |
| DH44 | 2500 | sensor_DH44_PI | 720575940616153371 | left | 14.19 | 57.21 | 43.02 | 55.08 | up |
| DH44 | 2500 | sensor_DH44_PI | 720575940626619398 | left | 13.37 | 56.59 | 43.22 | 50.24 | up |
| DH44 | 2500 | sensor_DH44_PI | 720575940618385718 | left | 13.81 | 57.13 | 43.32 | 54.04 | up |
| DH44 | 2500 | sensor_DH44_PI | 720575940635861146 | right | 13.16 | 57.13 | 43.97 | 51.73 | up |
| DH44 | 3065.9 | sensor_DH44_PI | 720575940626619398 | left | 13.98 | 55.63 | 41.65 | 45.02 | up |
| DH44 | 3065.9 | sensor_DH44_PI | 720575940618385718 | left | 14.01 | 56.76 | 42.75 | 54.04 | up |
| DH44 | 3065.9 | sensor_DH44_PI | 720575940616153371 | left | 13.13 | 56.1 | 42.97 | 51.92 | up |
| DH44 | 3065.9 | sensor_DH44_PI | 720575940635861146 | right | 13.38 | 57.35 | 43.97 | 54.76 | up |
| DH44 | 3065.9 | sensor_DH44_PI | 720575940622872870 | right | 13.46 | 57.47 | 44.01 | 52.86 | up |
| DH44 | 3065.9 | sensor_DH44_PI | 720575940623011845 | right | 13.08 | 58.15 | 45.07 | 57.36 | up |
| DH44 | 3750 | sensor_DH44_PI | 720575940635861146 | right | 13.08 | 55.47 | 42.39 | 54.18 | up |
| DH44 | 3750 | sensor_DH44_PI | 720575940622872870 | right | 12.91 | 56.23 | 43.32 | 52.71 | up |
| DH44 | 3750 | sensor_DH44_PI | 720575940618385718 | left | 13.69 | 57.09 | 43.4 | 56.39 | up |
| DH44 | 3750 | sensor_DH44_PI | 720575940616153371 | left | 13.33 | 57.32 | 43.99 | 49.14 | up |
| DH44 | 3750 | sensor_DH44_PI | 720575940626619398 | left | 13.16 | 57.42 | 44.26 | 49.18 | up |
| DH44 | 3750 | sensor_DH44_PI | 720575940623011845 | right | 12.96 | 57.54 | 44.58 | 61.79 | up |
| Hugin | 2500 | sensor_Hugin_RG | 720575940637851069 | left | 1.02 | 43.48 | 42.46 | 62.42 | up |
| Hugin | 2500 | sensor_Hugin_RG | 720575940627293201 | right | 0.97 | 43.74 | 42.77 | 59.51 | up |
| Hugin | 2500 | sensor_Hugin_RG | 720575940638394446 | left | 0.96 | 44.83 | 43.87 | 66.32 | up |
| Hugin | 2500 | sensor_Hugin_RG | 720575940643847022 | right | 0.9 | 45.06 | 44.16 | 70.64 | up |
| Hugin | 3065.9 | sensor_Hugin_RG | 720575940627293201 | right | 0.96 | 43.56 | 42.6 | 64.82 | up |
| Hugin | 3065.9 | sensor_Hugin_RG | 720575940638394446 | left | 1.06 | 43.89 | 42.83 | 61.76 | up |
| Hugin | 3065.9 | sensor_Hugin_RG | 720575940637851069 | left | 0.89 | 44.05 | 43.16 | 62.29 | up |
| Hugin | 3065.9 | sensor_Hugin_RG | 720575940643847022 | right | 0.99 | 44.43 | 43.44 | 61.86 | up |
| Hugin | 3750 | sensor_Hugin_RG | 720575940637851069 | left | 0.92 | 43.82 | 42.9 | 65.51 | up |
| Hugin | 3750 | sensor_Hugin_RG | 720575940627293201 | right | 1.11 | 44.04 | 42.93 | 61.4 | up |
| Hugin | 3750 | sensor_Hugin_RG | 720575940643847022 | right | 1.06 | 44.18 | 43.12 | 81.19 | up |
| Hugin | 3750 | sensor_Hugin_RG | 720575940638394446 | left | 0.99 | 44.96 | 43.97 | 59.6 | up |
| tutti_i_sensori | 2500 | CN_glucose_pair | 720575940609268316 | left | 10.15 | 54.84 | 44.69 | 60.97 | up |
| tutti_i_sensori | 2500 | CN_glucose_pair | 720575940620332141 | right | 10.49 | 55.77 | 45.28 | 55.58 | up |
| tutti_i_sensori | 2500 | sensor_DH44_PI | 720575940626619398 | left | 14.18 | 56.35 | 42.17 | 54.31 | up |
| tutti_i_sensori | 2500 | sensor_DH44_PI | 720575940623011845 | right | 13.03 | 55.54 | 42.51 | 56.53 | up |
| tutti_i_sensori | 2500 | sensor_DH44_PI | 720575940618385718 | left | 13.31 | 56.08 | 42.77 | 51.25 | up |
| tutti_i_sensori | 2500 | sensor_DH44_PI | 720575940622872870 | right | 13.99 | 56.95 | 42.96 | 52.91 | up |
| tutti_i_sensori | 2500 | sensor_DH44_PI | 720575940635861146 | right | 13.27 | 56.31 | 43.04 | 53.48 | up |
| tutti_i_sensori | 2500 | sensor_DH44_PI | 720575940616153371 | left | 13.27 | 57.65 | 44.38 | 50.26 | up |
| tutti_i_sensori | 2500 | sensor_Hugin_RG | 720575940627293201 | right | 0.97 | 43.53 | 42.56 | 57.27 | up |
| tutti_i_sensori | 2500 | sensor_Hugin_RG | 720575940638394446 | left | 0.72 | 43.87 | 43.15 | 66.57 | up |
| tutti_i_sensori | 2500 | sensor_Hugin_RG | 720575940637851069 | left | 0.96 | 45.19 | 44.23 | 61.92 | up |
| tutti_i_sensori | 2500 | sensor_Hugin_RG | 720575940643847022 | right | 0.81 | 45.08 | 44.27 | 74.26 | up |
| tutti_i_sensori | 3065.9 | CN_glucose_pair | 720575940609268316 | left | 10.32 | 55.3 | 44.98 | 55.92 | up |
| tutti_i_sensori | 3065.9 | CN_glucose_pair | 720575940620332141 | right | 10.47 | 55.76 | 45.29 | 57.62 | up |
| tutti_i_sensori | 3065.9 | sensor_DH44_PI | 720575940622872870 | right | 13.71 | 56.6 | 42.89 | 49.46 | up |
| tutti_i_sensori | 3065.9 | sensor_DH44_PI | 720575940618385718 | left | 13.48 | 56.46 | 42.98 | 55.64 | up |
| tutti_i_sensori | 3065.9 | sensor_DH44_PI | 720575940616153371 | left | 13.56 | 56.69 | 43.13 | 56.56 | up |
| tutti_i_sensori | 3065.9 | sensor_DH44_PI | 720575940623011845 | right | 13 | 56.34 | 43.34 | 53.06 | up |
| tutti_i_sensori | 3065.9 | sensor_DH44_PI | 720575940626619398 | left | 13.23 | 56.69 | 43.46 | 53.26 | up |
| tutti_i_sensori | 3065.9 | sensor_DH44_PI | 720575940635861146 | right | 13.84 | 57.77 | 43.93 | 52.94 | up |
| tutti_i_sensori | 3065.9 | sensor_Hugin_RG | 720575940637851069 | left | 0.97 | 43.55 | 42.58 | 62.39 | up |
| tutti_i_sensori | 3065.9 | sensor_Hugin_RG | 720575940643847022 | right | 0.92 | 44.47 | 43.55 | 62.91 | up |
| tutti_i_sensori | 3065.9 | sensor_Hugin_RG | 720575940627293201 | right | 1.22 | 44.97 | 43.75 | 78.51 | up |
| tutti_i_sensori | 3065.9 | sensor_Hugin_RG | 720575940638394446 | left | 0.99 | 44.84 | 43.85 | 63.84 | up |
| tutti_i_sensori | 3750 | CN_glucose_pair | 720575940620332141 | right | 10.4 | 54.27 | 43.87 | 60.14 | up |
| tutti_i_sensori | 3750 | CN_glucose_pair | 720575940609268316 | left | 10.1 | 55.29 | 45.19 | 61.69 | up |
| tutti_i_sensori | 3750 | sensor_DH44_PI | 720575940626619398 | left | 13.59 | 55.56 | 41.97 | 52.55 | up |
| tutti_i_sensori | 3750 | sensor_DH44_PI | 720575940635861146 | right | 13.3 | 57.01 | 43.71 | 52.66 | up |
| tutti_i_sensori | 3750 | sensor_DH44_PI | 720575940618385718 | left | 13.42 | 57.74 | 44.32 | 47.42 | up |
| tutti_i_sensori | 3750 | sensor_DH44_PI | 720575940622872870 | right | 13.36 | 57.7 | 44.34 | 51.49 | up |
| tutti_i_sensori | 3750 | sensor_DH44_PI | 720575940623011845 | right | 13.44 | 58.32 | 44.88 | 57.02 | up |
| tutti_i_sensori | 3750 | sensor_DH44_PI | 720575940616153371 | left | 13.09 | 58.02 | 44.93 | 53.47 | up |
| tutti_i_sensori | 3750 | sensor_Hugin_RG | 720575940638394446 | left | 0.99 | 43.23 | 42.24 | 61.17 | up |
| tutti_i_sensori | 3750 | sensor_Hugin_RG | 720575940627293201 | right | 1.02 | 43.54 | 42.52 | 65.29 | up |
| tutti_i_sensori | 3750 | sensor_Hugin_RG | 720575940637851069 | left | 1.02 | 43.57 | 42.55 | 69.11 | up |
| tutti_i_sensori | 3750 | sensor_Hugin_RG | 720575940643847022 | right | 1.21 | 44.75 | 43.54 | 62.52 | up |

0 of 162 IPC rows moved. No glucose sensor of layer B shares a synapse with any IPC, so movement there could only come from a rule or from noise.
