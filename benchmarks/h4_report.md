# H4: can a meal-scale fructose signal enter the model?

30 trials per condition; glucose held at 5 mM, trehalose at 20 mM, sugar GRNs at λ 3065.9 with the soft stimulus. `senza_F` carries no fructose rule; `F_K5` and `F_K25` give the CN pair a fructose drive with that K.

## 1. MN9, the behavioural readout, against fructose

| arm | 0.0 | 1.9 | 5.0 | 10.0 | 19.2 |
| --- | --- | --- | --- | --- | --- |
| F_K25 | 4.67 | 8.15 | 6.7 | 7.08 | 2.82 |
| F_K5 | 8.25 | 0.42 | 7.13 | 13.62 | 7.27 |
| senza_F | 3.62 | 10.47 | 3.75 | 3.68 | 3.63 |

## 2. Role rates against fructose

| arm | group | 0.0 | 1.9 | 5.0 | 10.0 | 19.2 |
| --- | --- | --- | --- | --- | --- | --- |
| F_K25 | CN_glucose_pair | 47.02 | 45.43 | 47 | 50.4 | 62.28 |
| F_K25 | CRZ_DNg27_branch | 4.9 | 4.82 | 4.95 | 5.06 | 5.28 |
| F_K25 | endocrine_IPC | 5.4 | 5.27 | 5.41 | 5.5 | 5.47 |
| F_K25 | sensor_DH44_PI | 39.51 | 40.56 | 38.96 | 39.26 | 39.36 |
| F_K5 | CN_glucose_pair | 44.65 | 50.35 | 66.72 | 79.28 | 87.63 |
| F_K5 | CRZ_DNg27_branch | 5.28 | 5.08 | 5.3 | 5.21 | 5.29 |
| F_K5 | endocrine_IPC | 5.46 | 5.18 | 5.41 | 5.44 | 5.58 |
| F_K5 | sensor_DH44_PI | 39.43 | 39.74 | 39.49 | 39.57 | 39.58 |
| senza_F | CN_glucose_pair | 45.43 | 44.73 | 44.6 | 46.48 | 46.5 |
| senza_F | CRZ_DNg27_branch | 4.96 | 4.99 | 5.19 | 5.14 | 5.03 |
| senza_F | endocrine_IPC | 5.56 | 5.61 | 5.45 | 5.56 | 5.59 |
| senza_F | sensor_DH44_PI | 40.31 | 40.21 | 39.91 | 39.9 | 39.71 |

## 3. Lowest against highest fructose, neuron by neuron

| arm | group | n_neurons | n_up | n_down | n_flat | mean_delta_hz | max_up_hz | max_down_hz | mixed |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| F_K25 | CN_glucose_pair | 2 | 2 | 0 | 0 | 15.27 | 17.23 | 13.3 | False |
| F_K25 | CRZ_DNg27_branch | 4 | 0 | 0 | 4 | 0.38 | 1.77 | -0.73 | False |
| F_K25 | endocrine_IPC | 18 | 0 | 0 | 18 | 0.07 | 0.9 | -0.73 | False |
| F_K25 | sensor_DH44_PI | 6 | 0 | 0 | 6 | -0.14 | 1.27 | -1.97 | False |
| F_K5 | CN_glucose_pair | 2 | 2 | 0 | 0 | 42.98 | 44.73 | 41.23 | False |
| F_K5 | CRZ_DNg27_branch | 4 | 0 | 0 | 4 | 0.02 | 0.4 | -0.27 | False |
| F_K5 | endocrine_IPC | 18 | 0 | 0 | 18 | 0.11 | 0.77 | -0.5 | False |
| F_K5 | sensor_DH44_PI | 6 | 0 | 0 | 6 | 0.16 | 1.43 | -1.07 | False |
| senza_F | CN_glucose_pair | 2 | 0 | 0 | 2 | 1.07 | 1.73 | 0.4 | False |
| senza_F | CRZ_DNg27_branch | 4 | 0 | 0 | 4 | 0.08 | 0.63 | -0.5 | False |
| senza_F | endocrine_IPC | 18 | 0 | 0 | 18 | 0.03 | 0.83 | -1.2 | False |
| senza_F | sensor_DH44_PI | 6 | 0 | 0 | 6 | -0.59 | 0.83 | -2.23 | False |

4 of 90 neurons moved beyond the cut-offs.

| arm | group | root_id | side | rate_ref_hz | rate_test_hz | delta_hz | t | direction |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| F_K25 | CN_glucose_pair | 720575940609268316 | left | 51.47 | 64.77 | 13.3 | 7.95 | up |
| F_K25 | CN_glucose_pair | 720575940620332141 | right | 42.57 | 59.8 | 17.23 | 10.01 | up |
| F_K5 | CN_glucose_pair | 720575940609268316 | left | 47.8 | 89.03 | 41.23 | 19.45 | up |
| F_K5 | CN_glucose_pair | 720575940620332141 | right | 41.5 | 86.23 | 44.73 | 29.53 | up |
