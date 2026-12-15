# Experiment 4 · M1 v0 and v1: calibration of the two Inagaki routes

Written before the data, 12/12/2026. Context: strategy S2 (document "M1 · Strategy S2"), X1m.

## Question
How much gain is needed, on each of the two routes described by Inagaki et al. 2014
([doi:10.1016/j.neuron.2014.09.032](https://doi.org/10.1016/j.neuron.2014.09.032)), to reproduce the behavioural
shifts of starvation?
- **v0, dopamine route** (dNPF → dopamine → DopEcR on the sugar GRNs): the sugar S50 falls 4.6-fold in concentration;
  most of the shift happens within the first 6 h.
- **v1, AKH → sNPF route** (LNC → sNPFR on GABA neurons → inhibition of the bitter GRNs): the bitter B50 rises 4.8-fold,
  only after about 24 h. In Inagaki's test sugar is "normalised": the concentration is chosen to give 50-60% PER in
  each state (800, 300 and 200 mM sucrose in fed flies and after 1 and 2 days of starvation).

## Method
Config `configs/m1_calibrazione.yaml` (from `experiments/make_m1_config.py`), report `experiments/report_m1.py`.
Soft stimulus 0.25 mV (C1), 30 trials of 1.2 s, readout over the last 1000 ms.
- **v0.** Constant gain on the outputs of the sugar GRNs, g ∈ {0; 0.5; 1; 2; 4} (outputs × (1 + g)), × sugar GRNs at
  25, 35, 50, 60, 65, 75, 100 and 150 Hz. S50 = GRN frequency at which MN9 reaches half of the control maximum.
- **v1.** Constant gain on the outputs of the 6 GABA neurons presynaptic to the bitter GRNs (GABA6), g ∈ {0, 1, 3, 6, 10},
  × bitter GRNs at 0, 25, 50, 75, 100 and 150 Hz, with sugar fixed at 65 Hz (mid-curve, B0m). B50 = bitter GRN
  frequency at which MN9 falls to half of its value without bitter.

## Predictions
- P1. S50 falls monotonically with g; with g = 0.5 the shift is about 1.3× (expected from X1m).
- P2. The gain of the sugar GRNs saturates: beyond g = 2 the shift grows little, because the GRNs excite MN9 through
  few steps and the baseline curve has a fixed maximum.
- P3. B50 rises monotonically with g in v1; MN9 without bitter does not change by more than 4 Hz (the route is specific to bitter).
- P4. In v1 the measured frequency of the bitter GRNs falls with g (the inhibition is presynaptic, C1).

## From frequency to concentration
The model gives thresholds in Hz of GRN; Inagaki gives them in mM. To compare them we need the concentration → frequency
curve of the GRNs (sugar and bitter). It is not yet in the project: it must be found in the literature (recordings from
labellar sensilla). Candidate source found on PubMed: Hiroi et al. 2002
([doi:10.2108/zsj.19.1009](https://doi.org/10.2108/zsj.19.1009)), dose-response curves (tip recording) to several sugars
for L, I and S sensilla; the values are in the figures, not in the abstract, and must be read from the full text. Until then the result is reported as a shift in frequency, and the choice of g stays open.
Criterion stated now: we choose the smallest g whose shift in frequency corresponds, through that curve, to 4.6×
(sugar) and 4.8× (bitter) in concentration. If no tested g gets there, the route must be moved further downstream or a
second route must be added (to be reported as a result, not corrected).

## Limits
Constant gains, no hourly dynamics: the time scale (6 h and 24 h) enters only in the bath (M2). The two routes are
calibrated separately; X1m shows that they interact in mixtures, so a joint check on mixtures follows the calibration.
