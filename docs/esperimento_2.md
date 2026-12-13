# Reduced experiment 2 (X2r): does the GABA brake of the connectome reproduce the loss of bitter sensitivity?

Design of 12 December 2026, chosen by Simone after step 0 (`docs/x2_passo0.md`). Predictions written before simulating.

## Rationale

In animals prolonged hunger reduces the response to bitter through AKH → sNPF of the lateral neurosecretory cells → sNPFR receptor on GABAergic neurons → inhibition of the bitter gustatory neurons (Inagaki et al. 2014, [doi:10.1016/j.neuron.2014.09.032](https://doi.org/10.1016/j.neuron.2014.09.032)). The receptor is not needed on the bitter neurons themselves.

In the connectome (FlyWire v783) three pairs of GABAergic neurons, CB0159, CB0860 and CB0211, receive input from the bitter GRNs and inhibit them in turn: about 1,700 synapses onto the bitter GRNs, almost none onto the sugar GRNs. In simulation they switch on only with bitter (47.5 Hz). They are the natural candidates as sNPF targets.

In X1 the effect of hunger on bitter was imposed directly on the bitter GRNs. Here we move it to where biology says it is, and let the connectome decide whether and how much reaches the PER.

## What stays imposed and what does not

- Imposed: the hunger level h and the fact that sNPF acts on those 6 neurons, increasing the strength of their outgoing synapses (or, in a variant, lowering their threshold). Amplitude: two values, gain up to ×2 and up to ×4.
- From the connectome: whom those neurons receive from, whom they inhibit, how much the brake loop onto the bitter GRNs weighs compared with their other outputs.
- The sign of the sNPFR effect on the GABA neurons is a hypothesis of the authors ("perhaps by stimulating inhibitory neurons"), not a measurement.

## Arms

Stimulus: sugar 100 Hz on the annotated left GRNs, with bitter on the left bitter GRNs at 0, 50 or 100 Hz. 30 trials per condition, 200 ms of state before the stimulus. Arm names are the condition identifiers used in the config.

| Arm | What hunger does | Hunger levels |
| --- | --- | --- |
| A_controllo | nothing (control) | — |
| G1, G3 | output gain of the 6 GABA neurons up to ×2 (G1) or ×4 (G3) | 0; 0.5; 0.75; 1 |
| T | threshold of the 6 GABA neurons lowered by up to 3 mV | 0; 1 |
| R1-R5 | as G3, but on 6 GABA neurons taken at random with a similar number of outgoing synapses | 1 |
| F | full model: dopamine on the sugar GRNs (X1 rule) + G3 | 0; 0.5; 1 |
| F_senza_sNPFR | lesion: dopamine on the sugar GRNs only (no sNPFR) | 0; 0.5; 1 |
| C_diretto | X1 reference: gain reduced directly on the bitter GRNs | 0; 1 |

Primary readout: mean of left and right MN9 per trial. Mechanistic readout: mean frequency of the left bitter GRNs.

## Predictions

- **Q1, effect.** In G3, with sugar 100 + bitter 100 Hz, MN9 at hunger 1 exceeds MN9 at hunger 0 by at least 4 Hz, and the bitter GRNs fire less.
- **Q2, specificity.** In G3, with sugar alone, the difference between hunger 1 and hunger 0 stays below 4 Hz, because those GABA neurons are silent without bitter.
- **Q3, targets.** The effect of G3 on the 100 + 100 Hz mixture exceeds that of all five random choices R1-R5.
- **Q4, lesion.** With sugar 100 + bitter 100 Hz at hunger 1, F exceeds F_senza_sNPFR by at least 4 Hz. With sugar alone the difference stays below 4 Hz.
- **Exploratory.** Comparison of the amplitude with C_diretto, and the threshold variant T.

## How to read the outcomes

- Q1-Q3 confirmed: the GABA brake of the connectome is enough to turn a diffuse signal (sNPF) into an effect specific to bitter, as in animals. It is the first part of the model in which the connectome does work that is not imposed.
- Q1 confirmed but Q3 not: the effect does not depend on which GABA neurons, so it is a generic effect of more inhibition.
- Q1 refuted: even with ×4 gain the brake is not enough, or the other outputs of those neurons compensate. To be understood by looking at the bitter GRNs and the other targets.

## Amendment before the launch (12 December 2026)

The code check revealed a limit of the Shiu model that concerns exactly this experiment. The stimulated neurons receive Poisson events of 68.75 mV each and have no refractory period: they fire exactly at every event, whatever inhibition they receive. With the standard stimulus the bitter GRNs stay at about 98 Hz even with the strengthened GABA brake, so direct inhibition of the bitter GRNs cannot act. Any effects on MN9 pass through the other outputs of those GABA neurons.

For this reason I add a family of arms with a "soft" bitter stimulus: 4 mV per event and a normal refractory period, so that the GRN integrates its inputs and inhibition can matter. Sugar keeps the standard stimulus. Soft bitter is given at 0, 100 and 200 Hz: at 200 Hz the bitter GRNs fire at about 65 Hz and MN9 is about halved relative to sugar alone, so there is room to see an effect in both directions.

Added arms: A_controllo_morbido, G3_morbido, R1-R5_morbido, F_morbido, F_senza_sNPFR_morbido (hunger 0 and 1; "morbido" = soft). Total: 114 jobs, 3,420 trials.

Predictions for the soft family: the same Q1-Q4, with "sugar 100 + soft bitter 200 Hz" instead of "sugar 100 + bitter 100 Hz". In addition:
- **Q5, mechanism.** With the soft stimulus, in G3 at hunger 1 the bitter GRNs fire less than in the control. With the standard stimulus they do not change.

Transparency: the pilot that revealed the limit (6 trials per condition, only G3 at hunger 1 against control) already showed, with the standard stimulus, MN9 going from 6 to 12 Hz with the bitter GRNs unchanged, and with the soft stimulus at 200 Hz MN9 from 30 to 42 Hz with the bitter GRNs from 66 to 56 Hz. It is an indication, not a result, and Q1, Q2 and Q5 are therefore not fully blind predictions.
