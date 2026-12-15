# Experiment 1 (X1): does hunger change the PER in the model? Through which route?

Design approved by Simone on 10 December 2026 (all arms). Predictions and success criteria are written here before seeing the data.

## Question

In animals, hunger increases the response to sugar and reduces the response to bitter. Does the model reproduce this? And if so, does the effect come from the circuits of the connectome or only from the modulation that we impose?

## What we know from the literature

- Starvation increases sensitivity to sugar and reduces sensitivity to bitter through two separate neuromodulatory cascades, one per modality, acting on the peripheral gustatory neurons. Sugar sensitivity changes already with mild hunger, bitter sensitivity only with stronger hunger (Inagaki, Panse and Anderson 2014, [doi:10.1016/j.neuron.2014.09.032](https://doi.org/10.1016/j.neuron.2014.09.032)).
- Dopamine increases the PER to sugar, but not to bitter or water. A single dopaminergic neuron in the subesophageal ganglion triggers the PER and its activity changes with satiety (Marella, Mann and Scott 2012, [doi:10.1016/j.neuron.2011.12.032](https://doi.org/10.1016/j.neuron.2011.12.032)).

## Pre-analysis on the connectome (FAFB v783)

Distance of the state-sensing neurons from MN9 and outgoing chemical synapses (median per neuron):

| Group | Steps to MN9 | Outgoing synapses |
| --- | --- | --- |
| Hugin (ring gland) | 3 | 3 |
| DH44 (pars intercerebralis) | 2-3 | 10 |
| IPC (insulin) | 3 | 8 |
| CN (CRZ, pars lateralis) | 2-3 | 44 |
| Annotated sugar GRNs | 2 | 172 |
| Annotated bitter GRNs | 2 | 136 |

The state sensors are close to the PER circuit but have very few chemical synapses: they act mostly through peptides and hormones, which the connectome does not contain. The few synapses leading towards MN9 have a net excitatory sign, Hugin included, although in animals Hugin reduces feeding. So the synaptic route alone should give a small effect or an effect of the wrong sign.

## State variable and clamp

Hunger level h from 0 (fed) to 1 (about 24 hours of starvation), held fixed for the whole trial: 200 ms of state alone and 1000 ms of stimulus. It is a clamp in the sense that the state does not change while it is measured. This is legitimate because metabolism changes over minutes or hours and neurons over milliseconds.

**This is not yet the biochemical clamp.** X1 fixes a summary variable, "hunger", not the measurable quantities (glucose, trehalose, fructose, insulin/DILP). X1 only asks whether the model responds to the state and through which route.

The real biochemical clamp is the next step. It needs the M1 module, which translates G, T, F and insulin into effects on neurons. With M1 we will be able to do as in the clinic: hold glucose fixed and vary insulin, or dissociate glucose and trehalose, to find out which variable causes the effect.

## Arms

All with 30 trials per condition, h = 0; 0.25; 0.5; 0.75; 1, and 200 ms of state before the stimulus.

| Arm | How hunger enters | What it tells us |
| --- | --- | --- |
| A. Control | no state | reference |
| B. Network route | h drives DH44, CN and Hugin (decreasing with hunger) and IPC, only through their synapses | does the connectome alone transmit the state to the PER? |
| C. Neuromodulation route | h increases the output gain of the sugar GRNs (low hunger threshold) and reduces it in the bitter GRNs (high threshold) | positive control calibrated on the literature: how much must the gain change to shift the PER? |
| D. Dissociation | C with only the sugar part or only the bitter part; C with w_syn ±20% | which component matters, and does the effect exceed the calibration uncertainty? |

Stimuli:
1. sugar on the annotated left-side GRNs at 50 and 100 Hz;
2. mixture of sugar 100 Hz + bitter on the left bitter GRNs at 0, 50 and 100 Hz.

Primary readout: for each trial the mean of left and right MN9 over the 1000 ms of stimulus. Secondary: response probability (≥ 20 Hz) and the brain neurons that change most with h.

## Predictions, written before the data

- **P1 (arm C).** With sugar at 50 Hz MN9 grows monotonically with h. At h = 1 the difference from fed is at least 4 Hz, the minimum detectable with 30 trials.
- **P2 (arm C, mixture).** The suppression of the PER by bitter decreases only at high h (≥ 0.75), after the increase in the response to sugar: the two-phase pattern of Inagaki 2014.
- **P3 (arm B).** Effect below the detection threshold, or of the opposite sign to the one expected for Hugin. Either way it is a result: it tells us what the connectome lacks to represent hunger.
- **P4 (arm D).** A state effect equal to or smaller than the one produced by w_syn ±20% cannot be told apart from a calibration error, and must be declared as such.

## What it does not show

Arm C produces the effect by construction: it tells how much gain is needed, not that the model "discovers" hunger. The new scientific result is the comparison between B and C. The comparison with behaviour remains qualitative (direction and order of the effects), because the literature measures PER probabilities, not MN9 frequencies.

## Work needed (done on 10 December)

1. Layer H in `coupling.yaml`: gain rules on sugar and bitter GRNs as a function of h, with sources.
2. State h in the protocol and in the sweeps, and multiple stimuli (mixture).
3. Config `configs/x1_hunger.yaml` and a report with the curves against h.
4. Sweep on GitHub Actions: about 5 h × 4 arms × 5 stimuli × 30 trials, i.e. about 3,000 trials, one hour of Actions.
