# H2: the two corazonin subgroups against glucose

30 trials per condition; sugar GRNs at 3065.9 Hz with the soft stimulus; window of 500 ms. The arm `glucosio_senza_regole` runs the same glucose levels with no coupling rule, so whatever moves there is the simulation's own noise.

## 1. Role means, the reading earlier sweeps gave

| arm | group | 1.0 | 2.5 | 5.0 | 7.5 | 10.0 | 15.0 | 20.0 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| glucosio | CN_glucose_pair | 21.47 | 32.6 | 45.77 | 52.3 | 58 | 59.93 | 60.87 |
| glucosio | CRZ_DNg27_branch | 4.9 | 4.62 | 5.13 | 5.37 | 5.23 | 5.17 | 5.47 |
| glucosio | endocrine_IPC | 5.54 | 5.32 | 5.33 | 5.69 | 5.5 | 5.57 | 5.53 |
| glucosio | sensor_DH44_PI | 26.43 | 29.89 | 39.74 | 48.41 | 54.71 | 62.47 | 63.52 |
| glucosio | sensor_Hugin_RG | 15.25 | 18.05 | 26.8 | 35.4 | 40.2 | 46.35 | 50.18 |
| glucosio_senza_regole | CN_glucose_pair | 14.27 | 13.83 | 14.1 | 14.17 | 14.23 | 14.37 | 13.6 |
| glucosio_senza_regole | CRZ_DNg27_branch | 5.07 | 4.68 | 4.85 | 5.05 | 4.95 | 5.32 | 4.73 |
| glucosio_senza_regole | endocrine_IPC | 5.51 | 5.63 | 5.37 | 5.18 | 5.05 | 5.29 | 5.35 |
| glucosio_senza_regole | sensor_DH44_PI | 14.54 | 15.31 | 15.31 | 15.09 | 15.11 | 15.48 | 15.32 |
| glucosio_senza_regole | sensor_Hugin_RG | 13.58 | 14.1 | 14.32 | 13.53 | 13.3 | 13.27 | 14.22 |

## 2. The same roles opened neuron by neuron

Lowest against highest glucose. `mixed` is true where members move both ways.

| arm | group | n_neurons | n_up | n_down | n_flat | mean_delta_hz | max_up_hz | max_down_hz | mixed |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| glucosio | CN_glucose_pair | 2 | 2 | 0 | 0 | 39.4 | 40.6 | 38.2 | False |
| glucosio | CRZ_DNg27_branch | 4 | 0 | 0 | 4 | 0.57 | 1.67 | -0.13 | False |
| glucosio | endocrine_IPC | 18 | 0 | 0 | 18 | -0.01 | 1.73 | -1.53 | False |
| glucosio | sensor_DH44_PI | 6 | 6 | 0 | 0 | 37.09 | 40 | 32.4 | False |
| glucosio | sensor_Hugin_RG | 4 | 4 | 0 | 0 | 34.93 | 36.67 | 32.67 | False |
| glucosio_senza_regole | CN_glucose_pair | 2 | 0 | 0 | 2 | -0.67 | -0.47 | -0.87 | False |
| glucosio_senza_regole | CRZ_DNg27_branch | 4 | 0 | 0 | 4 | -0.33 | 0.07 | -0.87 | False |
| glucosio_senza_regole | endocrine_IPC | 18 | 0 | 0 | 18 | -0.16 | 0.93 | -1.4 | False |
| glucosio_senza_regole | sensor_DH44_PI | 6 | 0 | 0 | 6 | 0.78 | 1.53 | -0.27 | False |
| glucosio_senza_regole | sensor_Hugin_RG | 4 | 0 | 0 | 4 | 0.63 | 1.47 | -0.4 | False |

12 of 68 neurons moved beyond the cut-offs (|t| > 4.1 and at least 0.5 Hz).

| arm | group | root_id | side | rate_ref_hz | rate_test_hz | delta_hz | t | direction |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| glucosio | CN_glucose_pair | 720575940609268316 | left | 25.73 | 63.93 | 38.2 | 15.26 | up |
| glucosio | CN_glucose_pair | 720575940620332141 | right | 17.2 | 57.8 | 40.6 | 18.32 | up |
| glucosio | sensor_DH44_PI | 720575940635861146 | right | 33.87 | 66.27 | 32.4 | 15.12 | up |
| glucosio | sensor_DH44_PI | 720575940623011845 | right | 28.87 | 61.53 | 32.67 | 18.55 | up |
| glucosio | sensor_DH44_PI | 720575940622872870 | right | 20.27 | 58.93 | 38.67 | 18.73 | up |
| glucosio | sensor_DH44_PI | 720575940618385718 | left | 34.87 | 73.8 | 38.93 | 21.28 | up |
| glucosio | sensor_DH44_PI | 720575940626619398 | left | 18.13 | 58 | 39.87 | 17.41 | up |
| glucosio | sensor_DH44_PI | 720575940616153371 | left | 22.6 | 62.6 | 40 | 24.74 | up |
| glucosio | sensor_Hugin_RG | 720575940638394446 | left | 16.6 | 49.27 | 32.67 | 18.17 | up |
| glucosio | sensor_Hugin_RG | 720575940627293201 | right | 17.93 | 52.2 | 34.27 | 19.02 | up |
| glucosio | sensor_Hugin_RG | 720575940637851069 | left | 16.2 | 52.33 | 36.13 | 17.41 | up |
| glucosio | sensor_Hugin_RG | 720575940643847022 | right | 10.27 | 46.93 | 36.67 | 24.61 | up |

## 3. Did anything reach the insulin cells?

0 of 36 IPC rows moved. No corazonin neuron shares a synapse with any IPC, so any movement here comes from a rule in coupling.yaml or from noise, never from the graph.
