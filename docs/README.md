# Overview of the project

This repository runs metabolic state on a connectome. It takes the fly brain reconstruction FAFB v783, the
leaky integrate-and-fire model of Shiu et al. 2024 that runs on it, and asks one question: how does the state
of the body — fasting, glucose, insulin, a sugar diet — change a known reflex, the proboscis extension
response (PER) to sugar and bitter?

The reflex is the readout because it is measured in the animal: the fly extends its proboscis when the sugar
on its labellum is sweet enough, and fasting lowers that threshold. The model reproduces that shift and lets
you clamp the haemolymph the way an endocrinologist clamps a patient: fix glucose and insulin by hand, read
how much sugar the fly now needs.

The long-term aim is to run patient data (CGM, clamps, pump, meals) through a fly brain. That is not this
work: see "What is out of scope" below.

## How to read the model

The model is built in four layers. Each layer answers a different question, and only the first is not ours.

| Layer | What it is | What it decides |
| --- | --- | --- |
| 0 · Connectome and Shiu's LIF | who is wired to whom and with what sign | *where* a signal arrives and *how* it becomes behaviour |
| 1 · Neural knobs | the soft stimulus and four parameters we set on the neurons | the handles state can pull |
| 2 · Haemolymph bath | glucose, DILP (insulin), AKH, trehalose | *how much* each knob moves |
| 3 · Clinical state | who the fly is before the test: hours of fasting, days of sugar diet | the experimenter's first choice |

Layer 0 is published work that we reproduce, not modify. Layers 1 to 3 are ours, and every number in them is
either taken from a published figure or assumed; which is which is recorded per parameter.

The four knobs of layer 1:

- **Sugar GRN gain** — follows hunger and satiety, through DILP and dopamine.
- **Bitter GABA brake gain** — follows AKH; it acts through 6 connectome neurons presynaptic to the bitter
  gustatory receptor neurons.
- **Sugar GRN threshold** — follows the chronic sugar diet, not satiety; it does not pass through the
  haemolymph.
- **Whole-network weight factor** — only under the energy hypothesis.

Hormone layers act humorally, not synaptically: the insulin-producing cells have no synaptic effect on the
taste circuit at any firing rate, so their synapses are left out of the network (notebook entry I1).

## The circuits

Four circuits carry state into the reflex. Each one is a path from a quantity in the bath to a knob in
layer 1.

| Circuit | Path | Effect on the reflex |
| --- | --- | --- |
| A | low insulin and hunger dopamine → sugar GRNs | lowers the sugar threshold when the fly is hungry |
| B | AKH → sNPF → the 6 GABA neurons → bitter GRNs | makes a generic gain change specific to bitter |
| C | chronic sugar diet → sugar GRN threshold | raises the sugar threshold after days of sugar |
| D | nutrient sensors (Hugin, DH44, CN, IPC) | none: the synaptic route does not reach the PER |

Circuit D is a negative result and one of the most solid things here: the nutrient sensors sit 2 to 3 synapses
from the proboscis motor neuron MN9 but have very few outputs, and in the model they do not move the reflex,
not even together with neuromodulation. The synaptic network does not carry hunger to the PER; what the
connectome decides is *where* a diffuse state signal has an effect. McKim et al. 2026, published after our
result, agrees from the anatomy.

## The live app

`app/clamp_live/` is the interactive model: 639 neurons of the PER sub-circuit of FAFB v783, the LIF engine in
the browser, the dose-response curves computed live, and preset buttons for the standard human clamps. The
sub-circuit is a faithful emulator of the whole brain on every knob tested (182 conditions, r ≥ 0.996, mean
error about 1 Hz), so the app is not a cartoon of the model: it is the model.

Reading it: the left panel is the network firing, the readout at the bottom is the rate of MN9, and the
proboscis counts as extended above 20 Hz. The curve on the right is the sugar dose-response, with S50 — the
sugar frequency at which the fly drinks half the time — and its equivalent in mM. The knob strip shows what
the current state has done to each of the four knobs.

The app and this documentation describe the same model. Where they disagree, that is a bug in one of them.

## What is established and what is not

Established, each tied to a commit and an Actions run: the engine reproduces Shiu's model spike for spike;
the 639-neuron sub-circuit reproduces the whole brain; the synaptic network alone does not carry hunger to
the PER (X1, X1b); a GABA brake of 6 connectome neurons turns a generic gain into a bitter-specific effect,
where 5 random sets of GABA neurons with comparable output do not (X2r); and the standard stimulus of Shiu et
al. prevents inhibition of the stimulated GRNs, which makes it unsuitable for state experiments (C1).

Not established: every published dataset we compare against was also used to calibrate, so there is no
out-of-sample prediction yet; the bridge from concentration to GRN frequency is assumed, not measured; and
the model's readout (Hz of MN9) is not the data's readout (fraction of flies that extend the proboscis).

The full record of methods, experiments and results, in order, is [docs/QUADERNO.md](QUADERNO.md).

## What is out of scope

Patient data, the slow physiology module with time (equations for glucose, trehalose, DILP and AKH over
hours), and metabolic-disease cognitive decline. The clamp fixes the bath by hand instead; the time course is
later work.

## Where things live

| Path | What |
| --- | --- |
| `flystate/` | the engine: LIF network, state coupling, readout |
| `coupling.yaml` | which neurons see the state and how, with a source and a confidence per rule |
| `configs/` | sweep definitions run by the `sweep` workflow on Actions |
| `experiments/` | one script per notebook entry |
| `benchmarks/` | the summary CSVs and reports behind the results |
| `app/clamp_live/` | the live app |
| `ids/` | the FlyWire id lists the model selects on |
| `docs/` | this documentation and the lab notebook |

`app/clamp_live/`, `docs/QUADERNO.md` and `coupling.yaml` are owned by the model thread, on branch
`claude/project-thread-mxo33n`.

## The pages to come

This documentation replaces the project document section by section, as each section is frozen. The rule is
one source of truth: a section lives either in the working document or here, never in both.

Planned, in reading order:

1. **Overview of the project** — this page.
2. **Layer 0 · connectome and LIF** — not written yet.
3. **Layer 1 · neural knobs** — not written yet.
4. **Layer 2 · haemolymph bath** — not written yet.
5. **Layer 3 · clinical state** — not written yet.
6. **Circuits A to D** — not written yet.
7. **Parameter provenance** — every number, its value, its status (measured, estimated from data, assumed),
   its source and its sweep range. Not written yet.
8. **Known limits** — not written yet.
9. **Experiments and analyses still to do** — not written yet.
10. **Decision log** — not written yet.
