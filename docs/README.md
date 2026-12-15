# Overview of the project

This page is written for a reader who has never worked on flies, on brain wiring maps or on metabolism. It
introduces the subject first and the project second. Nothing here assumes you already know the vocabulary;
every term is explained where it first appears.

## The question, in one paragraph

A hungry animal eats things it would refuse when full. That change does not happen in the mouth: it happens
in the brain, where a signal about the state of the body — low blood sugar, low insulin — reaches the
circuits that decide whether food is worth swallowing. We now have, for one animal, a complete map of which
neuron is connected to which. This project asks whether that map is enough to explain the change. You set the
body's state, the map runs as a simulation, and you read out whether the animal would feed.

## What you need to know first

**The animal.** *Drosophila melanogaster*, the fruit fly. Its brain has about 140,000 neurons, which is
small enough to simulate in full and complex enough to show real behaviour.

**The connectome.** A connectome is a wiring map: every neuron of a brain and every synapse between them,
traced from electron-microscope images. For the adult fly brain this map is called FAFB, and the version
reconstructed by the FlyWire community and used here is FAFB v783. The map gives the connections and, for
each one, a predicted sign — excitatory, which pushes the next neuron towards firing, or inhibitory, which
holds it back. It does not give anything that happens chemically outside the synapses, and that limit matters
throughout this work.

**The simulation.** A connectome is an anatomical map, not a working brain: to see it behave, every neuron is
given simple dynamics. We use the model published by Shiu et al. in 2024, in which each neuron is a
leaky integrate-and-fire (LIF) unit: it sums the input it receives, leaks it away over time, and fires a
spike when it crosses a threshold, then falls silent briefly. It is the standard minimal neuron model. Our
engine reproduces that published model spike for spike, so that any difference in our results comes from what
we add, not from how we simulate.

**The behaviour we read out.** When a fly's taste hairs touch something sweet, it unrolls its proboscis — the
tube it drinks with — and drinks. This is the proboscis extension response, abbreviated PER throughout. It is
the classic measurement in this field because it is unambiguous, and because a century of experiments has
measured how it shifts with hunger.

**Where the signal enters and how it comes out.** The taste hairs on the labellum, the fly's lower lip, hold
gustatory receptor neurons, abbreviated GRNs. There are sugar GRNs, which fire when they touch sugar, and
bitter GRNs, which fire for bitter compounds and veto feeding. They are the input of our simulation. The
output is a motor neuron called MN9, which drives the muscle that extends the proboscis. So one run of the
model is: sugar GRNs fire at some rate, the signal travels through the connectome, MN9 fires or does not. By
convention, as in the published work we build on, the proboscis counts as extended when MN9 fires above
20 Hz.

**The state of the body.** Four quantities, measured in multiples of a fed fly rather than in absolute units:
glucose in the haemolymph, which is the fly's blood; trehalose, the sugar flies actually store and
circulate; DILP, the fly insulin, which lowers circulating sugar and signals abundance; and AKH, the
adipokinetic hormone, which does roughly what glucagon does in us and signals shortage.

**The clamp.** In human medicine a glucose clamp holds a patient's blood glucose and insulin at chosen values
with two infusions, so that one variable can be studied at a time. This project does the same to a simulated
fly: you fix the haemolymph by hand and read the sweetness the fly then needs in order to drink. That is
where the name of the repository comes from.

## How a result is read

One run gives the firing rate of MN9 for a given sugar concentration. Repeat it across concentrations and you
get a dose-response curve: little response to weak sugar, full response to strong sugar, a rise in between.
The number that summarises the curve is **S50**, the sugar level at which the fly drinks half the time. A
hungry fly needs less sugar, so its S50 is lower. Nearly every result in this project is a ratio of two S50
values: how much more sensitive one state is than another. Ratios, rather than absolute rates, because the
absolute firing rates depend strongly on one global parameter of the simulation, while the direction and size
of a shift do not.

## How the model is built

Four layers, each answering a different question. Only the first is not ours.

| Layer | What it is | What it decides |
| --- | --- | --- |
| 0 · Connectome and the LIF model | who is wired to whom, and with what sign | *where* a signal arrives, and *how* it becomes behaviour |
| 1 · Neural knobs | four parameters we set on the neurons, plus the stimulus | which handles the state can pull |
| 2 · Haemolymph bath | glucose, trehalose, DILP, AKH | *how much* each knob moves |
| 3 · Clinical state | who the fly is before the test: hours of fasting, days of sugar diet | the experimenter's first choice |

Layer 0 is published work we reproduce and do not modify. Layers 1 to 3 are ours, and every number in them is
either read off a published figure or assumed; which of the two is recorded for each one.

The knobs of layer 1 are deliberately few, because the simulated neurons admit only a few kinds of change:

- **Sugar GRN gain** — how strongly the sugar neurons drive the rest of the circuit. It follows hunger,
  through low insulin and through dopamine, a signalling chemical here carrying the hunger signal.
- **Bitter GABA brake gain** — six neurons in the connectome sit just upstream of the bitter GRNs and inhibit
  them, using the inhibitory transmitter GABA. Strengthening that brake lowers the bitter veto.
- **Sugar GRN threshold** — how much input those neurons need before they fire. It follows a chronic sugar
  diet, and does not pass through the haemolymph at all.
- **Whole-network weight factor** — a global scaling, used only under the hypothesis that a starving brain
  runs weaker synapses.

An important structural finding sits behind this: the insulin-producing cells have no synaptic effect on the
taste circuit at any firing rate we tried. Hormones therefore enter the model as a bath acting on the
neurons, not as wires in the map.

## The four circuits

Each circuit is a path from a quantity in the body to a knob on the neurons.

| Circuit | Path | Effect on feeding |
| --- | --- | --- |
| A | low insulin and hunger dopamine → sugar GRNs | a hungry fly accepts weaker sugar |
| B | AKH → the peptide sNPF → the 6 GABA neurons → bitter GRNs | a hungry fly tolerates more bitterness |
| C | days of sugar diet → sugar GRN threshold | a fly on a sweet diet needs stronger sugar |
| D | nutrient sensors inside the brain | none, and that is the result |

Circuit D deserves its own sentence, because it is a negative result and one of the most solid things here.
Several groups of neurons sense nutrients inside the fly and are only two or three synapses away from MN9, so
you would expect them to tell the proboscis that the animal is starving. In the model they do not: they have
very few outgoing connections, and driving them hard moves MN9 no more than noise does. The synaptic network
alone does not carry hunger to this reflex. What the connectome decides is *where* a diffuse, chemical state
signal has its effect — and circuit B is the clearest case, where six specific neurons turn a general change
in gain into an effect on bitter alone. An anatomical study published after our simulations, McKim et al.
2026, reaches the same conclusion from the wiring.

## The live app

`app/clamp_live/` is the model you can touch: 639 neurons of the feeding circuit, the same simulation engine
rewritten to run in a browser, the dose-response curve computed live as you move the controls, and preset
buttons for the standard human clamp protocols.

Those 639 neurons are a sub-circuit, not the whole brain, and that is tested rather than assumed: across 182
conditions the sub-circuit tracks the whole-brain model closely (correlation 0.996 or better, average error
about 1 Hz). The app is the model, not a cartoon of it.

Reading the screen: the left panel shows the network firing, each dot a neuron; the readout below is the
firing rate of MN9, and the proboscis counts as extended above 20 Hz; the curve on the right is the
dose-response, with S50 shown both in GRN firing rate and in millimolar sugar; the strip of bars shows what
the current state has done to each knob.

The app and this documentation describe the same model. Where they disagree, one of them has a bug.

## What is established and what is not

Established, each result tied to a commit and an automated run:

- Our engine reproduces the published simulation spike for spike, and the 639-neuron sub-circuit reproduces
  the whole brain.
- The synaptic network alone does not carry hunger to the PER, even combined with chemical modulation.
- A brake of six connectome neurons turns a generic gain increase into an effect specific to bitter, while
  five randomly chosen sets of comparable inhibitory neurons do not.
- The stimulus used in the published model prevents the stimulated taste neurons from being inhibited, which
  makes it unsuitable for experiments about internal state. This is a methodological result for anyone reusing
  that model.

Not established, stated plainly because it decides what the work still needs:

- Every published dataset we compare against was also used to set our parameters, so there is no prediction
  yet that was made before seeing the data.
- The step from sugar concentration to taste-neuron firing rate is assumed, not measured, and every
  comparison expressed in concentration inherits that assumption.
- The model's readout is a firing rate, while the published data are fractions of flies that extend the
  proboscis. The two are not the same quantity yet.

The full record of methods, experiments and results, in the order they happened, is
[docs/QUADERNO.md](QUADERNO.md).

## What is out of scope

Patient data; a module that lets the body change over hours instead of being fixed; and metabolic disease
with cognitive decline. The clamp sidesteps all of this by fixing the bath by hand. They are later work.

## Where things live

| Path | What |
| --- | --- |
| `flystate/` | the engine: the LIF network, how state couples into it, how the readout is taken |
| `coupling.yaml` | which neurons see the state and how, with a source and a confidence for each rule |
| `configs/` | parameter sweeps, run automatically on GitHub Actions |
| `experiments/` | one script per notebook entry |
| `benchmarks/` | the summary tables and reports behind the results |
| `app/clamp_live/` | the live app |
| `ids/` | the FlyWire neuron id lists the model selects on |
| `docs/` | this documentation and the lab notebook |

`app/clamp_live/`, `docs/QUADERNO.md` and `coupling.yaml` are owned by the model thread, on branch
`claude/project-thread-mxo33n`.

## The pages to come

This documentation takes over the project document section by section, as each section is finished. The rule
is one source of truth: a section lives either in the working document or here, never in both.

Planned, in reading order:

1. **Overview of the project** — this page.
2. **Layer 0 · the connectome and the LIF model** — not written yet.
3. **Layer 1 · the neural knobs** — not written yet.
4. **Layer 2 · the haemolymph bath** — not written yet.
5. **Layer 3 · the clinical state** — not written yet.
6. **Circuits A to D** — not written yet.
7. **Parameter provenance** — every number, its value, whether it is measured, estimated or assumed, its
   source, and the range we sweep it over. Not written yet.
8. **Known limits** — not written yet.
9. **Experiments and analyses still to do** — not written yet.
10. **Decision log** — not written yet.
