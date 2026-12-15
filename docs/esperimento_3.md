# Experiment 3: calibration of the soft stimulus (C1) and exploration of the peptide producers (E10)

Written on 12 December 2026, before the main simulations. Phase A of C1 (input → output curve of the GRNs) is a preparatory measurement and runs while I write: it only serves to compare the weights on an equal footing, not to choose.

Simone's request: "Calibrate the 4 mV. The whole project needs it to have modulation. Also confirm whether the network can switch on the peptide producers in some other way."

## C1. Calibration of the per-event weight of the soft stimulus

### The problem

In the stimulus of Shiu et al. 2024 ([doi:10.1038/s41586-024-07763-9](https://doi.org/10.1038/s41586-024-07763-9)) each Poisson event is worth 68.75 mV and the stimulated neuron has no refractory period: it fires at every event, so the GRN frequency is exactly the imposed one (10–200 Hz in the paper) and no inhibition can change it. With the soft stimulus each event is worth w mV (so far 4, chosen by eye), refractoriness is normal and inhibition can act. w has to be chosen.

### How we treat it

The soft stimulus represents the current of the gustatory receptor: many small contributions instead of one large one. In the limit w → 0 (with λ·w constant) it becomes a continuous current, which is the most physiological description. Therefore:

1. **Weights are compared on an equal footing.** Shiu defines the stimulus as GRN frequency, so for each w we use the λ that gives the same GRN output frequency without state (phase A: 7 weights from 0.25 to 8 mV, plus the standard one).
2. **Phase B, at equal frequency** (soft sugar and bitter with the same w, left-side GRNs, 30 trials of 1.2 s, first 200 ms of state alone), eight conditions for each weight:

| Condition | What it measures |
| --- | --- |
| sugar 50 Hz; sugar 100 Hz | MN9 without modulation: it must stay as with the standard stimulus |
| sugar 100 + bitter 50; + bitter 100 | suppression of the PER by bitter; effect of bitter on the output of the sugar GRNs (Chu et al. 2014, [doi:10.1016/j.cub.2014.07.020](https://doi.org/10.1016/j.cub.2014.07.020): GABA brakes the sugar GRNs presynaptically, also when bitter is present) |
| sugar 100 + bitter 50 / 100, with G3 (×4 gain on the 6 GABA neurons, hunger 1) | the X2 effect on MN9 and on the bitter GRNs |
| sugar 100 + bitter 100, with the 6 GABA neurons silenced | endogenous inhibition of the bitter GRNs |
| sugar 100, with the inhibitory neurons presynaptic to the sugar GRNs silenced | endogenous inhibition of the sugar GRNs |

### Choice rule (fixed now)

- **R1, equivalence.** Without modulation, at equal GRN frequency, MN9 with the soft stimulus differs from the standard one by less than 4 Hz (the minimum detectable difference with n = 30). This keeps Shiu's validation valid.
- **R2, convergence.** The effects of inhibition (G3 on MN9 and on the bitter GRNs, silencings) are within 20% of the value at the current limit (w = 0.25 mV). This makes the result independent of the arbitrary choice of w.
- **We choose the largest w that satisfies R1 and R2** (fewer events to simulate, closer to Shiu). If none satisfies them, we choose the smallest and declare it.

The literature serves as a check, not as a criterion: Chu 2014 predicts that bitter reduces the output of the sugar GRNs; with the standard stimulus this is impossible by construction. Inagaki 2014 gives a behavioural threshold change for bitter of about 4.8-fold with starvation: it will be used to calibrate the amplitude of sNPF (gmax), not w. That is a later step.

## E10. Can the network switch on the peptide producers?

Exploratory: no predictions, but fixed criteria.

- **E10a, connectome.** For each group of neurosecretory cells (80 annotated cells, plus the 2 NPFL1-I) we count the incoming synapses by presynaptic class and look for one presynaptic type that could bring them to threshold on its own (about 51 excitatory synapses at 100 Hz).
- **E10b, screening of inputs without background activity.** Each annotated sensory group (gustatory by subclass, mechanosensory, olfactory, hygro- and thermosensory, ascending sensory) and the ascending neurons from the body that are the main presynaptic partners of the producers, activated bilaterally at 100 Hz (standard stimulus), 5 trials. Criterion: a group of producers "switches on" if it fires (> 0 Hz on average).
- **E10c, sufficiency of the presynaptic partners.** The strongest presynaptic types of each producer group, activated at 100 Hz. It tells whether a route exists, even if no sense uses it.
- **E10d, brain with background activity.** Each neuron receives an independent, weak Poisson input (soft stimulus) tuned so that the brain has a spontaneous activity of a few Hz without exploding. The E10b screening is repeated with 30 trials against "background only". Criterion: a producer group changes if the difference is ≥ 1 Hz and p < 0.05 after Bonferroni correction for the number of comparisons.

Reading: if no input switches on the producers, not even with the background, the conclusion of step 0 is confirmed (in the brain-only model the peptide levels must be imposed from outside). If something switches them on, that route enters the model in place of the imposed sensors.
