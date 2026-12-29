# The project wiki: layers, circuits, provenance and limits

This is the reasoned introduction to the project. It assumes no background: every abbreviation is spelled
out the first time it appears, and nothing that we worked out along the way is taken for granted.

The live app that runs this model is linked from the repository front page. The app and this documentation
describe the same model. Where they disagree, one of them has a bug.

## Contents

- [In brief](#in-brief)
- [Glossary](#glossary)
- [Layered architecture](#layered-architecture)
- [Layer 0: connectome and the Shiu model](#layer-0-connectome-and-the-shiu-model)
- [Layer 1: the PER reflex arc and the soft stimulus](#layer-1-the-per-reflex-arc-and-the-soft-stimulus)
- [Layer 2: the haemolymph bath and the state-to-knob laws](#layer-2-the-haemolymph-bath-and-the-state-to-knob-laws)
- [Layer 3: clinical state](#layer-3-clinical-state)
- [Circuit A: dopamine and the insulin brake on the sugar GRNs](#circuit-a-dopamine-and-the-insulin-brake-on-the-sugar-grns)
- [Circuit B: AKH to sNPF to the bitter GABA brake](#circuit-b-akh-to-snpf-to-the-bitter-gaba-brake)
- [Circuit C: sugar diet and the sugar GRN threshold](#circuit-c-sugar-diet-and-the-sugar-grn-threshold)
- [Circuit D: glucose sensors and ascending pathways, tried and not used](#circuit-d-glucose-sensors-and-ascending-pathways-tried-and-not-used)
- [Circuit E: fructose and the Gr43a neurons](#circuit-e-fructose-and-the-gr43a-neurons)
- [Trehalose](#trehalose)
- [Limits of the protocol: what can be settled and what cannot](#limits-of-the-protocol-what-can-be-settled-and-what-cannot)

## In brief

**The question.** A hungry fly accepts food that a fed fly would refuse: the same drop of sugar, the same
taste, a different decision. What changes inside the brain when the state of the body changes? It is the
question medicine asks about hunger, blood glucose and insulin, asked here in an animal in which we can see
every neuron and every synapse, and repeat the experiment on a computer as often as we like.

**The brain we work on.** For the fruit fly (*Drosophila melanogaster*) there is a complete map of the
brain, reconstructed with electron microscopy: 138,639 neurons and 15.1 million connections. This is the
FlyWire connectome. Shiu and colleagues (2024) turned that map into a model that fires: every neuron is a
small accumulator that charges when it receives signals and emits a spike as soon as it passes a threshold.
That model reproduces behaviours observed in the real fly. We take it exactly as it is, without touching its
parameters, and add metabolism on top, which the map does not contain: hormones and sugars do not travel
along synapses, they bathe the neurons.

**The reflex.** At rest the fly keeps its proboscis folded under its head. When the gustatory hairs of the
labellum, the tip of the proboscis, touch something sweet, the fly extends it and drinks: this is the PER
(proboscis extension reflex), the simplest behaviour this brain produces and one of the most measured. The
stimulus enters through the taste neurons of those hairs: the sugar ones push towards extension, the bitter
ones hold it back. The signal crosses the interneurons of the SEZ (subesophageal zone, the region below the
oesophagus that receives taste) and leaves through motor neuron 9 (MN9), the one that opens the proboscis:
in the model we count the fly as feeding when MN9 passes 20 Hz.

**The clamp.** In the clinic, to find out what a hormone does, the blood is held at values the experimenter
chooses and the change is observed: this is the clamp, for instance the hyperinsulinaemic euglycaemic clamp.
Here we do the same to a virtual fly. We decide who the fly is before the test (how many hours of fasting,
how many days of a sugar diet) and what is in its haemolymph, the blood of insects: glucose, insulin, AKH
(the hormone that releases the reserves, the equivalent of our glucagon), fructose and trehalose (the sugar
that circulates in insects). Then we let it taste sugar and bitter, and watch the decision.

**What we measure.** A threshold: how strong the sweet taste has to be for the proboscis to extend. In the
model the strength of the stimulus is not a sugar concentration but the frequency at which the taste neurons
of the labellum fire (GRN, gustatory receptor neurons), measured in spikes per second (Hz). The threshold is
called S50: the frequency at which the response reaches half of its maximum. The lower the threshold, the
more sensitive the fly.

The model has four floors, from the inside out: connectome, knobs, haemolymph bath and clinical state.
Provenance changes from one floor to the next.

- **Connectome and Shiu's LIF.** Who is connected to whom and with what sign. It decides where a signal
  arrives and how it becomes behaviour.
- **Neuronal knobs:** model parameters that we set ourselves: the gain of the sugar GRNs (which follows
  hunger and satiety, through DILP and dopamine), the gain of the bitter GABA brake, and the threshold of the
  sugar GRNs, all calibrated by us against published figures.
- **Haemolymph bath.** Glucose, insulin (DILP), AKH and trehalose. The clinical state fixes them, or the
  clamp imposes them directly. It moves the knobs through laws taken from the literature where a measurement
  exists, and assumed where it does not.
- **Clinical state.** Who the fly is before the test. It is the experimenter's first choice, distinct from
  the hormones and from the sugar and bitter stimulus. It has two independent axes.
  - *Hunger or satiety:* how many hours of fasting. It fixes glucose, DILP and AKH through an assumed, not
    measured, law: the logarithm of each hormone varies linearly with the hours, between three points at 0, 6
    and 24 h (G 1 → 0.8 → 0.6; DILP 1 → 0.5 → 0.25; AKH 1 → 1.5 → 4, in multiples of the fed fly). If we
    change the haemolymph independently of the clinical state, as in an infusion, it becomes a clamp.
  - *Sugar diet:* at equal fasting, how many days of a sugar-rich diet. In the model it does not change the
    haemolymph: it only raises the threshold of the sugar GRNs. The law from diet to sugar GRN threshold: the
    firing threshold of the sugar GRNs (dv) stays at 0 up to 1 day of diet, then rises to 2.6 mV at 7 days,
    with a time constant of 1.8 days. It is calibrated on May 2019: the calcium signal of the sugar GRNs, the
    measure that shows how strongly a neuron responds, falls to 0.79 at 3 days and 0.69 at 7 days, which in
    the model correspond to dv ≈ 1.7 and 2.6 mV. This law does not pass through the haemolymph bath.

**The codes in brackets.** Labels such as E9, C1, B0m, L2, M2d or V1 point to entries in the project's lab
notebook ([docs/QUADERNO.md](QUADERNO.md) in this repository): each entry has the question, the method, the
numbers and the date. We cite them here only to say where a result comes from; you do not need them to read
this page.

## Glossary

This is a reference table, not a chapter to read now: a first-time reader should skip it and come back when
an abbreviation turns up. It lists every abbreviation used in the app, in the notebook and in this document,
in order of floor.

| Abbreviation | In full | What it is in the model |
| --- | --- | --- |
| FAFB, FlyWire v783 | Full Adult Fly Brain, version 783 | The connectome of the brain: 138,639 neurons, 15,091,983 connections with synapse counts and predicted neurotransmitter |
| BANC v888 | Brain And Nerve Cord | Connectome of brain and ventral nerve cord; used only as an anatomical control |
| LIF | Leaky Integrate-and-Fire | The neuron of Shiu's model: it integrates the currents, leaks back to rest, fires at threshold |
| w_syn | synaptic weight | 0.275 mV per synapse, multiplied by the number of synapses and by the sign (+ acetylcholine, − GABA and glutamate) |
| PER | Proboscis Extension Response | The reflex we read: the fly extends its proboscis when the labellum senses sugar |
| MN9 | motor neuron 9 of the proboscis (type CB0701) | The output of the model: the rate of left and right MN9, in Hz |
| GRN | Gustatory Receptor Neuron | Taste neurons of the labellum: sugar (types LB3b/c) and bitter (LB1a-d), stimulated on the left side |
| GNG, SEZ | gnathal ganglion, subesophageal zone | The region of the brain that holds the whole PER arc |
| Standard stimulus | — | Poisson with 68.75 mV per event: every event is a spike, and the stimulated GRN cannot be inhibited |
| Soft stimulus | — | Poisson with 0.25 mV per event (C1): it is the receptor current, and the GRN stays inhibitable |
| S50 | — | The sugar GRN frequency at which MN9 reaches half of the control maximum; shift = S50 control / S50 condition |
| B50 | — | The bitter GRN frequency at which MN9 (sugar at 65 Hz) falls to half |
| G | haemolymph glucose | The fly's blood sugar, in multiples of baseline |
| T | haemolymph trehalose | A disaccharide of two glucoses, the most abundant sugar in haemolymph |
| IPC | Insulin-Producing Cells | 18 cells of the pars intercerebralis that secrete the DILPs; present in the connectome |
| DILP | Drosophila Insulin-Like Peptides (2, 3, 5) | The fly's insulin, in haemolymph |
| InR | Insulin Receptor | The insulin receptor on the sugar GRNs (Arntsen 2026): a brake |
| AKH | Adipokinetic Hormone | The analogue of glucagon, from the corpora cardiaca; outside the connectome |
| sNPF, sNPFR | short Neuropeptide F and its receptor | Peptide released by the LNCs when AKH rises (Inagaki 2014) |
| LNC | Lateral Neurosecretory Cells | Cells that make corazonin (CRZ) and sNPF |
| dNPF | Drosophila Neuropeptide F | Hunger signal that switches on the dopamine pathway to the sugar GRNs (Inagaki 2014) |
| DopEcR | Dopamine/Ecdysteroid Receptor | Dopamine receptor on the sugar GRNs |
| CB0573 | FlyWire cell type | 2 dopaminergic neurons, the only ones with direct synapses onto the sugar GRNs (6 and 7 synapses); switched on by sugar, in the model they are ordinary neurons |
| CB4202 | FlyWire cell type | 1 dopaminergic neuron on the midline of the SEZ, the best candidate for the hunger neuron TH-VUM; in the model it is the hunger neuron |
| GABA6 | — | 6 GABA neurons (the pairs CB0159, CB0860, CB0211) presynaptic to the bitter GRNs: the bitter brake |
| OGT | O-GlcNAc Transferase | Sensor of glucose metabolism inside the GRNs; it mediates the effect of the diet (May 2019) |
| g, gDA, gInR | gain of the sugar GRNs | The synaptic outputs of the sugar GRNs are worth ×(1 + g); g = (1 + gInR)(1 + gDA) − 1 |
| gb | gain of the GABA6 | The outputs of the 6 GABA neurons are worth ×(1 + gb) |
| dv | threshold shift | Millivolts added to the threshold of the sugar GRNs: the chronic state of the diet |
| h, "hunger" | — | A derived variable in [0, 1]: h = clip(−ln DILP / ln 4); it is not an input |
| H-insulin, H-glucose | hypothesis | What drives the dopamine pathway: the DILPs (default) or G directly |
| DH44, CN, Hugin | Diuretic Hormone 44, CN/corazonin, pyrokinin | Central nutrient sensors; tried in X1, not used in the app. The CNs are six cells in two distinct groups (see Layer 2) |
| Gr43a | Gustatory receptor 43a | The fructose receptor: in the brain it is carried by the 4 candidate neurons of type CRZ01,CRZ02 (Circuit E) |
| AN, DN, ENS | Ascending, Descending, Esophageal Sensory neurons | Neurons that ascend from the body, descend to the body, and sense the oesophagus |
| Subcircuit | — | The 620 neurons that are active in the whole brain with sugar and bitter, plus the 18 IPCs (input synapses only) and the hunger neuron CB4202: 639 neurons, 33,899 connections |
| Clamp | — | Holding the composition of the haemolymph fixed for the whole trial |

## Layered architecture

How the pieces fit together: four floors, from the brain of synapses up to who the fly is that day.

The signal descends from the clinical state to the behaviour. Hours of fasting and days of diet are the
starting choice. Fasting fixes the bath (or the clamp imposes it), assumed laws translate the bath into three
knobs, and the knobs act on specific neurons of the connectome. From there on it is Shiu's network that
decides what reaches MN9, given the sugar and bitter stimulus.

The app draws this as a diagram. The abbreviations in it, from the top down. In the haemolymph bath: G
glucose; DILP the fly's insulin (Drosophila insulin-like peptides); AKH adipokinetic hormone, the equivalent
of glucagon, which releases the reserves; T trehalose, the storage sugar that circulates in haemolymph. The
three knobs: gb the gain of the bitter brake; g the gain of the sugar taste neurons; dv the millivolts added
to their firing threshold. Inside the knobs: sNPF short neuropeptide F, the peptide released when AKH rises;
InR the insulin receptor on the taste neurons; IPC the 18 insulin-producing cells; CB0573 and CB4202 the
dopamine neurons present in the network, CB4202 being the hunger neuron today; OGT O-GlcNAc transferase, the
enzyme that senses glucose metabolism inside the taste neurons; mV millivolts. In the connectome: GRN
gustatory receptor neurons, the taste neurons on the labellum (33 for sugar, 21 for bitter); GABA6 the 6 GABA
neurons that brake the bitter GRNs; GNG gnathal ganglion, the ganglion below the oesophagus where the taste
nerves arrive; MN9 motor neuron 9, the one that extends the proboscis; PER proboscis extension reflex, the
output we read. FlyWire is the map of the brain and Shiu the model that makes it fire: together they are
floor 1.

Glucose is at the top but touches no neuron: it acts through AKH, DILP (only if that is switched on) and
trehalose. Dashed arrows are assumed laws; the end points of the knobs are calibrated on Inagaki 2014,
Arntsen 2026 and May 2019.

## Layer 0: connectome and the Shiu model

The brain exactly as the map has it: neurons, synapses and nothing else of ours.

This layer is taken entirely from FlyWire and from Shiu et al. 2024: we changed no parameter. Every neuron is
a LIF (leaky integrate-and-fire): an accumulator that charges with the signals it receives, fires a spike as
soon as it passes the threshold, and starts again. Every connection weighs the number of synapses between the
two neurons times a fixed value that is the same for all (w_syn, 0.275 mV), with the sign given by the
neurotransmitter: excitatory or inhibitory.

- **Inputs.**
  - *From the connectome:* none of its own. Without stimuli the network is silent.
  - *From the stimulus:* random spike trains (Poisson) injected into the GRNs, the taste neurons (Layer 1).
  - *From the fly's blood:* nothing arrives directly. The map contains only neurons and synapses, while
    hormones and sugars sit in the haemolymph, the blood of insects, and do not travel along synapses. To let
    them into the model we translate them in two ways, explained in Layer 2. First, as knobs: we change how
    strongly some groups of neurons that are already in the map respond (how much they amplify the signal, at
    what threshold they fire, how much their synapses weigh), without adding or removing connections. Second,
    as an extra drive on two kinds of neuron that in the fly read the state of the body: the IPCs, the
    insulin-producing cells, and CB4202, the dopamine neuron that switches on with hunger.
- **Actors.**
  - *The LIF neuron:* it sums the currents it receives; when its potential passes the threshold of −45 mV it
    fires a spike and returns to −52 mV. Every neuron in the model is of this kind.
  - *The synapse:* every connection is worth the number of synapses × 0.275 mV, excitatory or inhibitory
    according to the neurotransmitter predicted by FlyWire.
  - *The network:* the whole brain has 138,639 neurons and 15.1 million connections; the app uses a
    subcircuit of 639 neurons (the 620 that are active with taste, the 18 IPCs and CB4202).
- **Outputs.** The spikes of every neuron. We read one: MN9, the motor neuron that extends the proboscis
  (PER).

| Parameter | Value | Provenance |
| --- | --- | --- |
| Connections and signs | FAFB v783, sign from the predicted neurotransmitter | FlyWire, Shiu 2024 files |
| Resting and reset potential | −52 mV | Shiu 2024 |
| Threshold | −45 mV | Shiu 2024 |
| Membrane, synaptic time constant | 20 ms, 5 ms | Shiu 2024 |
| Refractory period, delay | 2.2 ms, 1.8 ms | Shiu 2024 |
| w_syn | 0.275 mV per synapse | Shiu 2024 (fixed so as to reproduce the PER) |
| Integration step | 0.1 ms | Shiu 2024 |
| Engine | sparse NumPy, PyTorch, JavaScript (app) | Ours; reproduces Brian2 spike for spike (E1, E6, E7) |
| Subcircuit of 639 neurons | 620 active with taste + 18 IPCs + CB4202 | Ours; reproduces the whole brain over 182 conditions, r 0.996-0.999, mean error about 1 Hz (M3) |

**What this layer cannot do.** It contains no peptides, hormones, electrical junctions, plasticity or slow
dynamics. Every metabolic effect can only enter as a current, a threshold or a gain on existing neurons. The
right side of taste in FAFB is incompletely reconstructed (E4, confirmed on BANC), which is why only the left
side is stimulated.

## Layer 1: the PER reflex arc and the soft stimulus

The short road from the taste on the tip of the proboscis to the muscle that extends it, and the two brakes
that regulate it.

This is floor 1, taken entirely from Shiu's connectome. The PER arc is short: from a GRN to MN9 there are 2-3
synaptic steps, all inside the GNG (gnathal ganglion, the ganglion below the oesophagus where the taste nerves
arrive: it is the same territory that the literature also calls SEZ). The stimulus enters through the GRNs,
the taste receptor neurons on the labellum. Sugar excites the sugar GRNs, which through the interneurons
switch MN9 on; bitter excites the bitter GRNs, which switch it off. On the terminals of the GRNs, the points
where they discharge their signal onto the next neuron, two GABA brakes from the connectome regulate how much
gets through on each of the two pathways, sugar and bitter.

- **Inputs.**
  - *From the stimulus:* a random rain of spikes (a Poisson train) injected directly into the GRNs, in place
    of the taste. 33 sugar GRNs and 21 bitter GRNs, all on the fly's left side, because in FAFB the right side
    of the labellum is incompletely reconstructed and barely activates MN9 (T0). Every spike is worth 0.25 mV
    (soft stimulus, see below). The quantity we set is the frequency at which the GRNs fire (25-150 Hz), not
    the sugar concentration.
  - *From the connectome:* the synapses the GRNs receive from the network. They are mostly inhibitory: 71% of
    the inputs of the sugar GRNs and 72% of those of the bitter GRNs are GABA, and they come from the two
    brakes described below.
  - *From the haemolymph bath:* only indirectly, through the Layer 2 knobs, which change the gain and the
    threshold of the sugar GRNs and the gain of the bitter brake.
- **Actors.**
  - *Sugar GRNs (33):* receptor neurons for sweet taste on the labellum, the tip of the proboscis. Through the
    interneurons they switch MN9 on.
  - *Bitter GRNs (21):* receptor neurons for bitter. Through inhibitory interneurons they switch MN9 off.
  - *GNG interneurons (414):* the GNG is the ganglion below the oesophagus where the taste nerves arrive. They
    connect the GRNs to MN9 in 2-3 synaptic steps.
  - *Sugar brake (18 GABA neurons, 13 of them in the subcircuit):* it brakes the terminals of the sugar GRNs
    when they fire. Described below.
  - *Bitter brake, GABA6 (6 GABA neurons):* it brakes the terminals of the bitter GRNs and is the target of
    the gb knob. Described below.
  - *The rest of the network:* 130 output neurons, that is motor neurons (which drive the muscles of the head)
    and descending neurons (which carry the brain's commands to the rest of the body), plus 18 sensory and
    ascending neurons.
- **Outputs.** The firing rate of MN9, that is the PER. With the soft stimulus the maximum is about 72 Hz and
  half of the maximum is reached with the sugar GRNs at about 64 Hz (B0m).

**The sugar brake.** It belongs to floor 1 and comes only from the connectome. It is 18 GABAergic neurons with
at least 10 synapses each onto the terminals of the left sugar GRNs, among them the types CB0248, CB0008,
CB0964 and DNg103. Together they provide 96% of the inhibitory synapses those GRNs receive. In the subcircuit
13 of them remain, because the other 5 are not active with taste.

- *What comes in:* 53% excitatory synapses from the same sugar GRNs; the rest from GNG interneurons (24%
  inhibitory, 12% excitatory).
- *How it acts:* the more the sugar GRNs fire, the more the brake switches on, and it inhibits their
  terminals. It is feedback inhibition: the brake is switched on by the very neurons it then brakes, like a
  thermostat. Silencing it raises the sugar GRNs by 16.6 Hz and MN9 by 10 Hz (C1). The circuit therefore
  limits itself: the more sugar there is on the labellum, the more the sugar GRNs fire; the more they fire,
  the more they excite the 18 brake neurons; the more the brake is on, the more it holds back the signal the
  GRNs pass to the next neuron. The result is that the signal grows with sugar, but less than it would without
  the brake: it does not saturate at once, and the fly can tell a barely sweet drop from a very sweet one.
- *Support:* it is consistent with Chu 2014, where GABA_B on the terminals of the GRNs widens the range of
  concentrations they respond to.

**The bitter brake (GABA6).** The anatomy belongs to floor 1, but it is also the target of the gb knob of
floor 2. It is 6 GABAergic neurons, three left-right pairs (CB0159, CB0860, CB0211). They provide most of the
72% of GABA inputs the bitter GRNs receive (E9). One CB0860 is the only neuron shared with the sugar brake.

- *What comes in from the network:* 36% excitatory synapses from the bitter GRNs; the rest from GNG
  interneurons (27% inhibitory, 25% excitatory).
- *What comes in from the state:* with fasting AKH rises, which releases sNPF. In the model this multiplies
  their outputs by (1 + gb) (Inagaki 2014, circuit B, see below).
- *How it acts:* it brakes the terminals of the bitter GRNs, so with hunger bitter weighs less on MN9.
  Silencing it raises the bitter GRNs by 9.6 Hz and lowers MN9 by 5 Hz (C1).
- *In practice:* it works the same way as the sugar brake, but on the bitter side: the more bitter there is,
  the more the bitter GRNs fire, the more they switch on the GABA6, the more the GABA6 hold their signal back.
  The difference is that here the state of the body acts: with fasting AKH rises and, through sNPF, the brake
  becomes stronger (the gb knob). A hungry fly therefore "tastes" less bitter and accepts food that a fed fly
  would refuse.

The two brakes have a single neuron in common: the state can act on sugar and on bitter independently.

**Why the soft stimulus.** In Shiu's standard stimulus every Poisson event is worth 68.75 mV, so the GRN fires
at every event and no inhibition can hold it back. For a model of state that is unacceptable: the GABA brakes
are precisely the points where the state acts. With 0.25 mV per event the stimulus becomes a receptor current
and the GRN is inhibitable again.

| Element | Provenance | Defensible? |
| --- | --- | --- |
| The arc GRN → interneurons → MN9 and its signs | Connectome, Shiu 2024 | Yes: validated by Shiu with in vivo activations and silencings |
| The two GABA brakes (18 on the sugar GRNs, 6 on bitter) | Connectome (E9, C1) | Yes as anatomy; the brake on the sugar GRNs is consistent with Chu 2014 (GABA_B expands the dynamic range) |
| 0.25 mV per event | Calibrated by us (C1) | Reasonably: it is the regime where the effects of inhibition no longer depend on the weight (0.5 mV gives the same effects to within 10%) |
| Baseline curve with the soft stimulus | Measured by us (B0m) | Yes as a measurement; it shifts the threshold about 11 Hz to the right of Shiu's, same maximum |
| GRN frequency ∝ concentration^0.305 | Assumed (L2) | Weak: it makes the slope of the behavioural curve match, it is not a measurement of the GRNs (explained below the table) |

The bridge from concentration to frequency exists to translate the shifts measured in mM (Arntsen, Inagaki)
into GRN Hz.

**The problem.** Experiments on flies measure the PER threshold in sucrose concentration, that is how much
sugar is in the drop (in millimoles per litre, mM). For instance, fasting lowers the concentration needed for
the PER by 7.5 times (Arntsen). The model does not know the concentration: its input is the frequency of the
sugar GRNs in Hz. To know how far a knob has to shift the model's curve we need a rule that translates a factor
in mM into a factor in Hz.

**How we derived it (L2).** We have no recordings of how much the GRNs fire at each concentration, so we
compared two dose-response curves, that is two curves saying how much response you get for each dose of
stimulus:

- in the fly the PER goes from 10% to 90% over about 1.5 decades of concentration, that is a factor of 30
  (Arntsen, fed flies);
- in the model MN9 goes from 10% to 90% of its maximum between about 42 and 120 Hz of GRN, that is a factor of
  2.9 (B0m).

If the two curves are the same curve seen in two different units, a factor of 30 in concentration is worth a
factor of 2.9 in frequency. The exponent that links them is about 0.3; the value used in the model and in the
app is 0.305 (30^0.305 ≈ 2.8), and in the text we often write 0.3 for brevity.

**How it is used.** A shift F in concentration becomes F^0.305 in frequency. Fasting (7.5× in mM) becomes
1.85× in Hz, Inagaki (4.6×) 1.59×, the blocked InR (2.8×) 1.37×, bitter (4.8×) 1.61×. These are the targets
against which we calibrated the knobs g and gb.

**Why it is weak.** It assumes that all of the slope of the behavioural curve comes from the GRNs, and that
the network downstream does not change it.

## Layer 2: the haemolymph bath and the state-to-knob laws

The fly's blood, and the rules by which it moves the few parameters on which the state of the body acts.

This is the floor where the body speaks to the brain. The clamp fixes four quantities of the haemolymph
(glucose, insulin, AKH, trehalose) and the laws that follow turn them into knobs, that is into a few
parameters that change the response of specific groups of neurons. The sugar threshold is the exception: it
does not pass through the bath, the clinical state sets it directly (days of sugar diet, floor 4). All
quantities are multiples of the baseline of the fed fly (1 = fed).

- **Inputs.**
  - *From the clinical state (Layer 3):* the hours of fasting fix glucose, insulin and AKH, if the box
    "haemolymph follows the clinical state" is ticked. Days of sugar diet do not enter the bath: they go
    straight to the threshold of the sugar GRNs.
  - *From the clamp:* the four sliders of the bath, in multiples of the fed fly (1 = fed): glucose G
    (0.25-6), insulin DILP (0.1-6), AKH (0.25-6), trehalose T (0.1-4). Moving a slider detaches the bath from
    the clinical state. Beside them is a fifth slider that is not a hormone: K, the secretory capacity of the
    IPCs, from 1 (normal fly) to 0 (cells switched off). Seven buttons preset the standard clamps of human
    medicine, from baseline to the hyperinsulinaemic pancreatic clamp (notebook M3b).
  - *From the connectome:* the firing of the IPCs, which becomes the fly's own insulin in the bath.
- **Actors.** They are of two kinds. The substances of the bath are not neurons: they diffuse and change the
  response of whole groups of neurons at once, acting by diffusion in the fluid that bathes the brain rather
  than point to point like a synapse, so the model treats them as equations. The modulatory neurons, by
  contrast, are real connectome neurons, which fire and also act through their synapses.
  - *Glucose (G):* the sugar in the blood. It touches no neuron directly: it acts by making the IPCs secrete
    insulin, by lowering AKH and by fixing trehalose. And yet the connectome does contain neurons that sense
    glucose: the corazonin cells, the DH44s and the Hugins. We switched them on one by one and all together,
    over their whole range, and MN9 does not move, within the resolution of the runs (about 2.7 Hz, 7.6% of the
    baseline response). Their synapses simply do not reach the reflex: that is why glucose, in the model, acts
    only through the hormones (Circuit D; notebook H5, H7).
  - *Insulin (DILP, the fly's insulin-like peptides):* in the bath it is the sum of what the IPCs secrete and
    what is infused from outside in the clamp. Low means hunger (hypothesis H-insulin, below). It acts on the
    sugar GRNs through its receptor InR.
  - *AKH (adipokinetic hormone):* secreted by the corpora cardiaca, a gland outside the brain and outside the
    connectome. It rises with fasting and is the signal of energy shortage. It acts on the bitter brake through
    the neuropeptide sNPF.
  - *Trehalose (T):* the storage sugar that circulates in haemolymph. In the whole brain it enters the glucose
    sensors a little, but they do not move MN9; in the app it acts on no neuron.
  - *IPCs (18 insulin-producing cells, in the connectome):* they fire according to glucose (or to the clinical
    state), with a glucose sensitivity assumed by us, and they are braked by the total insulin of the bath
    through InR (McKim 2026: InR on all neurosecretory cells). Their rate divided by 5 is the fly's own
    insulin; infused insulin adds to the bath and, by braking the IPCs, reduces their secretion. The IPCs could
    act on the reflex in two ways, and we tried both. Synaptically, through the few synapses that in the
    connectome go to the taste circuit: we made them fire up to 400 Hz, far more than in a real fly, and no
    neuron of the circuit changes, neither in the subcircuit nor in the whole brain (notebook I1). Hormonally,
    through the DILP they release into the blood: this one does have a measured effect, because insulin brakes
    the sugar GRNs through InR (Arntsen 2026). The conclusion is that the IPCs count only as a source of
    insulin, not as neurons wired to the reflex. The model is built accordingly: the IPCs stay in the network
    with the synapses they receive and fire according to glucose, but their output synapses are removed, and
    all of their effect passes through the DILP in the bath.
  - *CB4202, the hunger neuron (1 dopamine neuron, in the connectome).* In the real fly, besides insulin, there
    is a second way in which hunger makes the sugar taste neurons more sensitive: dopamine. When the fly fasts,
    a dopamine neuron switches on (Marella 2012 calls it TH-VUM): fed it fires about once a second, after 24
    hours of fasting about 25 times. In the FlyWire map the neuron that resembles it most is CB4202. This is how
    we connect it to the rest, step by step. The clinical state says how many hours the fly has fasted; fasting
    lowers glucose and insulin in the blood; from the low insulin the model computes a number, h, that runs from
    0 (fed) to 1 (fully hungry); h makes CB4202 fire, from about 1.5 Hz to 25 Hz, like the real neuron; the
    dopamine it releases makes the sugar GRNs more sensitive, that is it raises the knob g. The sugar the fly
    tastes on the labellum, by contrast, does not reach CB4202: hunger depends on the state of the blood, not on
    what is being tasted. Two points of detail. CB4202's synapses on their own change almost nothing on MN9:
    dopamine acts mostly by diffusion on a receptor of the GRNs, which the map does not contain, so in the model
    that effect is an equation that reads h (or, with a switch, the firing of CB4202: the result is the same).
- **Outputs.** The laws produce three knobs, that is three parameters that change the response of specific
  groups of connectome neurons:
  - *Sugar gain (in the formulas: g).* It increases how much the sugar taste neurons (sugar GRNs) respond to
    the same stimulus. It rises with hunger by two routes: low insulin removes the insulin brake on the GRNs,
    and dopamine makes them more sensitive. It is 0 in the fed fly and about 0.9 at full hunger, that is an
    almost doubled response.
  - *Bitter brake gain (gb).* It increases the response of the 6 GABA neurons (GABA6) that brake the bitter
    taste neurons. Adipokinetic hormone (AKH), the signal of energy shortage, raises it through the
    neuropeptide sNPF: more brake on bitter means the hungry fly accepts more bitter food. It runs from 0 (AKH
    at or below baseline) to 1 (AKH quadrupled).
  - *Sugar threshold (dv).* By how many millivolts the firing threshold of the sugar GRNs rises. It does not
    come from the bath but from the clinical state: it grows with the days of sugar diet (through the enzyme
    OGT, May 2019), from 0 to about 2.6 mV after a week. At equal sugar the GRNs fire less.

**The two hypotheses about hunger: H-insulin and H-glucose.** The H stands for hypothesis, and this is the open
question of the project: what, in the blood, tells the taste neurons that the fly is hungry? The model holds two
possible answers and lets them be compared.

- *H-insulin (the default hypothesis).* The hunger signal is insulin (DILP): little insulin means hunger. Both
  the insulin brake and dopamine read the DILP. Glucose acts only indirectly, by making the IPCs secrete
  insulin.
- *H-glucose.* The hunger signal is glucose itself (G), which the brain would read by other routes: little
  glucose means hunger even if insulin is normal. In this hypothesis dopamine reads G instead of DILP. The
  insulin brake still reads the DILP, because the insulin receptor on the sugar GRNs is measured (Arntsen
  2026): that is data, not a hypothesis.
- *Why both are needed.* In the intact fly glucose and insulin move together: on fasting both fall. Fasting
  data therefore cannot tell them apart. They separate only when a clamp, that is our in silico experiment,
  detaches one from the other.
- *The clamps that tell them apart.* To find out which of the two hypotheses is right, glucose and insulin have
  to be separated, which in a normal fly they never are. There are two possible experiments, mirror images of
  each other. First: low insulin, normal glucose (in the app, switch the IPCs off). If H-insulin is right, the
  fly behaves as hungry: the low insulin removes the brake on the sugar GRNs and switches dopamine on, and
  sensitivity almost doubles (g ≈ 0.9). If H-glucose is right, the fly is only half hungry: the insulin brake is
  removed all the same, because that depends on insulin either way, but dopamine stays off because glucose is
  normal (g ≈ 0.4). Second: low glucose, normal insulin. Here the predictions invert: H-glucose predicts a
  hungry fly, through dopamine; H-insulin predicts a fed fly, because insulin has not changed. Measuring the PER
  in either of these two clamps would say which hypothesis holds.
- *In the app.* It is the box "dopamine follows G instead of DILP": unticked means H-insulin, ticked H-glucose.
- *Not to be confused with the sugar diet.* That too is an effect of glucose, but a different one: it acts
  inside the sugar GRNs, through the enzyme OGT, over days, and raises their threshold. It is present under both
  hypotheses, which concern acute hunger, over hours.

The laws, in the order in which the signal crosses them.

1. Glucose → insulin secretion by the IPCs, with a glucose sensitivity assumed by us. The IPCs always follow it,
   braked by the total insulin of the bath (point 4).

```latex
\mathrm{DILP} = \frac{5\,G^2}{G^2 + 4}
```

2. Glucose → AKH, on by default: AKH = 1 / G.
3. Glucose, insulin and AKH → trehalose, on by default: T = 0.7 · G · √DILP + 0.3 · AKH · e^(−hours/12)
   (revised law, notebook T1).
4. Own and infused insulin. The insulin of the bath is the sum of two parts. Own: the IPCs secrete S, given by
   the clinical state (the fasting law) or, in the clamp, by the secretion of point 1; the insulin in haemolymph
   is their firing rate divided by 5, smoothed with a time constant of 1 second, because a hormone does not
   appear in the blood instantly. Infused: the slider "insulin infused from outside" adds insulin from outside,
   as in the human clamp; the DILP slider shows the total. The IPCs are braked by the total insulin through InR
   (McKim 2026): the own part De solves De = S · S/(De + X), so with no infusion nothing changes, and with an
   infusion X = 3 own secretion falls by 70%. The exponent 1 of the brake is an assumption. Insulin acts only
   through the bath: the synapses of the IPCs onto the circuit are null (notebook I1).
5. DILP → hunger and the sugar knob:

```latex
h = \mathrm{clip}\!\left(\frac{-\ln \mathrm{DILP}}{\ln 4},\,0,\,1\right),\quad g_{InR} = 0{.}4\,h,\quad g_{DA} = 0{.}36\,h,\quad g = (1+g_{InR})(1+g_{DA}) - 1
```

The variables.

- *DILP:* the insulin in the haemolymph bath, in multiples of the fed fly (1 = fed, 0.5 = half).
- *h:* hunger, a number between 0 (fed) and 1 (fully hungry). ln is the natural logarithm; clip(x, 0, 1) cuts x
  to 0 if it is negative and to 1 if it exceeds 1.
- *g_InR:* how much of the brake that insulin, through its receptor InR, puts on the sugar GRNs is removed.
- *g_DA:* how much dopamine, through the receptor DopEcR, makes the sugar GRNs more sensitive.
- *g:* the total gain of the sugar GRNs, that is the knob the model actually applies. g = 0 is the fed fly.

The implications.

- *Logarithmic scale.* Every halving of insulin adds the same hunger: DILP 0.5 gives h = 0.5, DILP 0.25 gives
  h = 1. Below a quarter of baseline hunger is already full and grows no further.
- *Flat on the fed side.* With DILP at or above 1, h = 0 and g = 0: more insulin than the fed fly does not lower
  the PER. This is deliberate, because in Arntsen 2026 a hyperactive InR does not change the PER (explained
  below, with the asymmetry of the laws).
- *Two pathways that multiply.* At full hunger g_InR = 0.4 and g_DA = 0.36, so g = 1.4 × 1.36 − 1 ≈ 0.9: the
  sugar GRNs respond about 1.9 times more strongly. The numbers come from Arntsen: blocking InR in fed flies
  makes them 2.8 times more sensitive in concentration (1.37× in frequency, hence 0.4), and 24 h of fasting 7.5
  times (1.85× in frequency, hence the total 0.9). Dopamine covers the difference.
- *One cause for two effects.* Hunger and the insulin brake read the same insulin: when it falls, the fly is
  hungrier and at the same time loses the brake. With the box "dopamine follows G" (hypothesis H-glucose)
  dopamine reads glucose instead of insulin, and the two pathways separate.
- *In the clamp.* The infused-insulin slider raises the insulin of the bath and brakes the IPCs: this is the
  hyperinsulinaemic clamp, the same one performed in humans. The opposite case, little insulin at normal blood
  glucose, cannot be reached with a bath slider, because own insulin follows glucose and the brake defends it:
  the secretory capacity of the cells has to be reduced, which in the app is the slider K, from 1 (normal fly) to
  0 (cells off). It is not a clamp but a genetic manipulation, the equivalent of somatostatin in human pancreatic
  clamps. At K = 0 with normal blood glucose the insulin of the bath falls to 0.09× and the sugar threshold goes
  from 64 to 33 Hz, that is 1.89× more sensitive, almost as much as 24 hours of fasting (notebook M3b).

6. h → CB4202: driven to 1 + 28·h Hz (it fires about 1.5 Hz when fed and 25 Hz at full hunger).
   - *Who it is.* A single dopaminergic neuron, CB4202 in FlyWire's nomenclature, on the midline of the SEZ,
     added to the 620 of the taste circuit with all its connections to and from the circuit (43 out, 32 in). It
     is the best candidate for the hunger neuron TH-VUM of Marella 2012 (notebook V1 and V2). In the model it is
     a real neuron, which fires.
   - *What makes it fire.* A neuron fires if something excites it. CB4202 has two possible sources. The first is
     the neurons that send it synapses in the map: among them there is no sugar taste neuron, and indeed in
     simulation, even with sugar at maximum, CB4202 stays silent. That is what we expect of the real hunger
     neuron, which does not switch on with taste. The second source is put there by us: a drive that grows with
     the computed hunger h, chosen so that CB4202 fires about 1.5 times a second when fed and 25 at full hunger,
     like the neuron measured by Marella 2012. That drive is a hypothesis, because the map does not say which
     neurons the hunger signal comes from; and that CB4202 is that neuron is the best match on FlyWire, not a
     proven identity.
   - *What it does when it fires.* CB4202's synapses touch neither the taste neurons nor MN9, and if we make it
     fire from 0 to 25 Hz MN9 changes by a hertz or two, inside the noise (in the subcircuit as in the whole
     brain). So CB4202 does not act on the reflex through its synapses. It acts through the dopamine it
     releases, which diffuses through the tissue and reaches the sugar GRNs through a receptor, DopEcR, that
     makes them more sensitive. The map contains the synapses but neither the receptors nor the diffusion, so the
     model writes this effect as an equation: the g_DA part of the knob g. By default the equation reads the
     computed hunger h; with a switch it reads the firing of CB4202 instead, and since sugar does not switch it
     on the result is the same.
7. AKH → the bitter knob:

```latex
g_b = 1\cdot\mathrm{clip}\!\left(\frac{\ln \mathrm{AKH}}{\ln 4},\,0,\,1\right)
```

The two laws are asymmetric by construction: DILP above baseline does not brake further (Arntsen 2026), and AKH
below baseline does not remove brake from bitter. That is why hyperinsulinaemic and hyperglycaemic clamps change
the PER little.

- *The insulin side, the data.* Arntsen 2026 (Fig. 2, females) measures the sucrose concentration that gives
  half-maximal PER (S50). Normal fed fly: 638 mM. Fed with the insulin receptor blocked on the GRNs: 230 mM,
  that is 2.8 times more sensitive. After 24 h of fasting: 85 mM, 7.5 times. Fed with a hyperactive receptor:
  871 mM against 820 in the control, no difference (p 0.41).
- *The insulin side, the reading.* In the fed fly the insulin brake is already fully engaged: removing it
  explains about half of the fasting effect (on a logarithmic scale ln 2.8 / ln 7.5 ≈ 0.5), and adding more
  changes nothing. That is why the hunger law is flat above DILP = 1.
- *The AKH side, the data and the assumption.* Inagaki 2014: after 2 days of fasting 4.8 times more bitter is
  needed to switch the PER off (before 24 h bitter does not change), and the pathway runs AKH → sNPF → GABA
  neurons on bitter. Hence gb = 1 at quadrupled AKH, calibrated with the sugar gain on and with Inagaki's
  protocol (notebook M2d; with the brake alone it was 4). There is no datum for AKH below baseline, that is for a
  more-than-fed fly: we assumed that the brake on bitter does not fall below that of the fed fly, hence gb = 0
  for AKH ≤ 1.
- *The implications.* A hyperinsulinaemic clamp (high insulin at normal blood glucose) leaves the PER as in the
  fed fly: in the app a euglycaemic clamp with DILP 4× gives 0.99×, as expected from Arntsen 2026. A
  hyperglycaemic clamp drives AKH below baseline, where the law is flat, and raises insulin, where it is flat
  again: here too the PER changes little. The large shifts are all on the low side (fasting, low insulin, reduced
  secretion) and in the chronic sugar diet, which is the only route by which too much sugar reduces the PER. If
  an effect of hyperinsulinaemia on the PER were ever measured, it is this assumption that would have to change.

**What is calibrated and what is not.** Each knob has a single value fixed by the data: the value at the most
extreme condition measured in the literature (full hunger, quadrupled AKH, 7 days of diet). The procedure is
always the same, in three steps.

1. From the published work we take how far the PER threshold shifts, that is the concentration that gives half
   response (S50).
2. We translate the shift from concentration into GRN frequency with the L2 bridge of Layer 1 (frequency grows as
   concentration to the 0.305).
3. We simulate the PER curve for various values of the knob and keep the one that reproduces the shift.

| Knob | Literature datum | Shift in Hz | Value chosen | Check in the app |
| --- | --- | --- | --- | --- |
| Sugar gain (g) | Arntsen 2026: 24 h of fasting lowers the sucrose S50 from 638 to 85 mM, 7.5 times | 1.85× | g ≈ 0.9 (in simulation g 0.88 gives 1.94×) | 24 h of fasting: 2.01× (whole brain 1.95×) |
| … of which the insulin brake | Arntsen 2026: blocking the insulin receptor in the fed fly makes it 2.8 times more sensitive | about half of the fasting shift, on a logarithmic scale | 0.4; the rest is dopamine, 0.36 | — |
| Bitter brake (gb) | Inagaki 2014: after 2 days of fasting the fly tolerates 4.8 times more bitter, at equal sugar response | 1.61× | gb = 1, together with g 0.9 (1.62× in simulation, M2d) | — |
| Sugar threshold (dv) | May 2019: with the sugar diet the calcium of the sugar GRNs falls to 0.79 after 3 days and 0.69 after 7 | GRN response 0.79 and 0.69 | 1.7 and 2.6 mV (in simulation 1, 2, 3 mV give 0.86, 0.75, 0.65) | 7 days of diet: 0.71× (May 0.72) |

**What is assumed.** Everything between baseline and those end points: the logarithmic form of the laws (every
halving of a hormone counts the same), the threshold at 1 (above baseline the laws are flat), the saturation at
4×, laws 1-4 and 6, the fasting law, and the L2 bridge itself. The section on limits lists them one by one.

**What this implies.** The extreme conditions are as reliable as the data they come from and as the L2 bridge.
The intermediate conditions, for instance 6 h of fasting or insulin at half, depend on the assumed shapes: they
are predictions of the model, to be checked against intermediate data such as Inagaki's shift at 6 h.

**A role is not a homogeneous cell type.** In the model the drive is applied to a whole role, all the IPCs
together, all the DH44s, all the corazonin cells, and the readout comes out as the mean of the role. It is a unit
of convenience, not a biological fact, and it has to be declared as a choice. McKim et al. 2026 (eLife) show that
endocrine classes are heterogeneous within themselves. Endres et al. 2026 (bioRxiv, a preprint not yet peer
reviewed) show for NPF that distinct groups releasing the same peptide do not share even one first-order synaptic
partner, make partly opposite contributions, and that reducing the peptide across the whole population hides
precisely the source-specific effects. The consequence for anyone reading our numbers: a null aggregate effect
does not exclude that single nodes of the same role respond in opposite directions, because the mean of the role
cancels them.

**The six corazonin neurons are our own case.** In the connectome they do not form a homogeneous class: they fall
into two groups with near-disjoint partners, on inputs and outputs independently, and one of the two is a pair
with one cell per hemisphere. Four cells send 11 to 29 synapses to DNg27 and two send none; the two receive from
ascending neurons and far more input overall, 836 and 398 against 120-152. Driving all six together and reading
their mean, as the model does, is therefore a simplification that our own data contradict
([benchmarks/crz_identity.md](../benchmarks/crz_identity.md)). In the same check no corazonin neuron shares a
single synapse with any of the 18 IPCs, in either direction, nor with the DH44s: if the action on the IPCs is
neurohaemal or paracrine, it does not appear in a synapse table at all. That is one more reason to treat the
firing of the IPCs as a proxy for DILP, declared as such, and never as a peptide concentration.

## Layer 3: clinical state

Who the fly is before the test: how long since it last ate, and for how many days it has been eating sugar.

This is floor 4, the outermost: who the fly is before the test. It is the experimenter's first choice, distinct
from the hormones of the bath and from the sugar and bitter stimulus.

- **Inputs.** Only from the experimenter, with two independent sliders: the hours of fasting (0-24 h) and the
  days of sugar diet (0-10).
- **Actors.**
  - *Hunger or satiety (hours of fasting):* an assumed, not measured, law. The logarithm of glucose, insulin and
    AKH varies linearly with the hours, between three points at 0, 6 and 24 h (G 1 → 0.8 → 0.6; DILP 1 → 0.5 →
    0.25; AKH 1 → 1.5 → 4).
  - *Sugar diet (days):* a law calibrated on May 2019. Excess sugar over days acts inside the sugar GRNs through
    the enzyme OGT and raises their firing threshold: 0 up to 1 day, then up to 2.6 mV at 7 days (Circuit C).
- **Outputs.**
  - *To the bath (Layer 2):* glucose, insulin and AKH, but only if the box "haemolymph follows the clinical
    state" is ticked. Own insulin is always secreted by the IPCs; infused insulin is added with its own slider.
  - *To the neurons, skipping the bath:* the threshold of the sugar GRNs (dv), from the diet.

## Circuit A: dopamine and the insulin brake on the sugar GRNs

How hunger makes the neurons that sense sweetness more sensitive: two pathways, low insulin and dopamine.

This circuit explains almost all of the effect of fasting: at full hunger the gain of the sugar GRNs reaches
g ≈ 0.9 and the sugar dose-response curve shifts about 2× to the left. That is the curve giving the response of
the motor neuron MN9, that is the PER, as a function of the frequency of the sugar GRNs (the same one as in the
Layer 1 diagram). Shifting to the left means that less sugar is needed for the same response: the S50, the GRN
frequency that gives half response, falls from about 64 to 31 Hz (24 h of fasting in the app: 2.01×). Two
pathways add their effects on the same target.

A reminder: the equations of the circuit. They are the same as in Layer 2.

```latex
h = \mathrm{clip}\!\left(\frac{-\ln \mathrm{DILP}}{\ln 4},\,0,\,1\right),\quad g_{InR} = 0{.}4\,h,\quad g_{DA} = 0{.}36\,h,\quad g = (1+g_{InR})(1+g_{DA}) - 1
```

- *h, hunger.* It runs from 0 (fed) to 1 (fully hungry) and grows with the logarithm of how far the insulin in
  the bath (DILP) is below baseline: DILP 1 gives h = 0, DILP 0.5 gives h = 0.5, DILP 0.25 or less gives h = 1.
  Above baseline it stays 0.
- *InR and g_InR, the insulin brake.* InR is the insulin receptor. Arntsen 2026 found it on the sugar GRNs: in
  the fed fly insulin, by binding InR, brakes their response to sugar. When insulin falls the brake is removed
  and the GRNs respond more. g_InR measures how much brake is removed: 0 in the fed fly, 0.4 at full hunger (that
  is a response 1.4 times stronger). In the model it is an equation, because insulin reaches the GRNs as a
  hormone, not through synapses.
- *DopEcR and g_DA, dopamine.* DopEcR is a dopamine receptor on the sugar GRNs (Inagaki 2014): with hunger
  dopamine makes them more sensitive. g_DA runs from 0 to 0.36 at full hunger. This too is an equation, because
  the sugar GRNs receive very few dopaminergic synapses and dopamine reaches them mostly by diffusion.
- *g, the total gain.* The two effects multiply: at full hunger 1.4 × 1.36 ≈ 1.9, so g ≈ 0.9. It is the number
  the model applies to the sugar GRNs, and the one that shifts the dose-response curve.

- **Inputs.** Two, of very different weight.
  - *From the haemolymph bath:* insulin (DILP). This is the main input. The insulin brake and dopamine read the
    DILP of the bath, not the firing of the IPCs, because insulin reaches the sugar GRNs as a hormone. The DILP
    of the bath is the rate of the IPCs divided by 5 plus the infused insulin. This holds for the default
    hypothesis, H-insulin. Under H-glucose (defined in Layer 2) dopamine reads glucose G instead, while the
    insulin brake always reads the DILP, because the insulin receptor on the sugar GRNs is a measured fact
    (Arntsen 2026).
  - *From the connectome:* the synapses of the IPCs and of CB4202 in the network. The 18 IPCs receive synapses
    from the subcircuit, but their few outputs onto the circuit have been removed: even at 400 Hz they change no
    neuron, neither in the subcircuit nor in the whole brain (notebook I1). CB4202's synapses give only a small
    fast effect on MN9.
  - *From the clinical state:* the hours of fasting, but only through the DILP of the bath.
- **Actors.**
  - *IPCs (18 insulin-producing cells):* connectome neurons that fire according to glucose, braked by the total
    insulin, and fill the bath with the fly's own DILP.
  - *DILP:* the insulin in the bath. In the model it is a number, not a neuron.
  - *InR:* the insulin receptor on the sugar GRNs. In the fed fly it keeps a brake on their response; when
    insulin falls the brake is removed. In the model it is the equation g_InR.
  - *CB4202 (1 dopamine neuron):* the hunger neuron, the best candidate for TH-VUM, on the midline of the SEZ and
    with no inputs from sugar. It receives a drive of 1 + 28·h Hz, which grows with hunger. The CB0573s (2
    dopamine neurons with direct synapses onto the sugar GRNs) remain ordinary neurons of the network.
  - *DopEcR:* a dopamine receptor on the sugar GRNs, reached mostly by diffusion rather than by synapses. With
    hunger it makes the GRNs more sensitive. In the model it is the equation g_DA.
  - *Sugar GRNs:* the target. The gain g multiplies their synaptic outputs.
- **Outputs.** The gain g on the output synapses of the sugar GRNs, up to about 0.9 at full hunger. MN9 responds
  to less sugar (S50 from about 64 to 31 Hz of GRN); the response to bitter does not change.

**Pathway 1, release of the insulin brake.** This is the g_InR term of the equation recalled above. In the fed fly
the insulin of the bath (DILP), by binding its receptor InR on the sugar GRNs, keeps a brake on their response.

**Pathway 2, dopamine.** This is the g_DA term. In biology the chain is: hunger → dopamine neurons → the receptor
DopEcR on the sugar GRNs → more sensitive GRNs (Inagaki 2014).

**How dopamine knows how hungry the fly is.** The model can read it in two ways, which give the same curves.

- *Computed hunger, h (default).* The dopamine gain, g_DA, follows a number, h, computed from the insulin of the
  bath. It is stable and it is the one that was calibrated (g ≈ 0.9 at full hunger).
- *Firing of the hunger neuron (a switch in the app).* g_DA follows the firing of CB4202, rescaled onto the same
  range: 1 Hz when fed, 25 Hz at full hunger. It gives the same values (S50 64 Hz when fed, 33 Hz at 24 h against
  32) but is noisier, which is why it is off by default.

**Why CB4202.** In the real fly the hunger neuron is TH-VUM (Marella 2012): a single dopamine neuron with its soma
on the midline of the SEZ; it does not respond to sugar and fires about 1 Hz when fed and 25 Hz after 24 h of
fasting. On FlyWire, among the 174 neurons with a soma on the midline, CB4202 is the only one predicted to be
dopaminergic with a real arborisation, it comes from the lineage of the VUM neurons, and it receives no synapses
from the sugar GRNs.

The limits of the identification.

- It is a candidate, not an identification: the dopamine is predicted from the synapse images, not measured, and
  the comparison with TH-VUM rests on position, lineage, size and symmetry of the branches, not on shape.
- It touches neither the sugar GRNs nor MN9: making it fire from 1 to 23 Hz does not change MN9 beyond the noise.
  In the model its effect therefore passes through the gain g_DA, that is through the dopamine receptors (DopEcR
  on the GRNs, D2R further downstream), which the connectome does not contain.

| Element | Provenance | Defensible? |
| --- | --- | --- |
| Dopamine → DopEcR on the sugar GRNs raises sensitivity with fasting, over hours | In vivo literature: Inagaki 2014 | Yes |
| InR on the sugar GRNs; blocking it when fed makes them 2.8× more sensitive; activating it changes nothing | In vivo literature: Arntsen 2026, Fig. 2 (values read off the figure, ±3 points) | Yes, the most solid datum of the circuit |
| Law flat above DILP 1 | Deduced from Arntsen (active InR with no effect) | Yes |
| Split of about half InR, half dopamine | Computed by us: ln 2.8 / ln 7.5 ≈ 0.5 | Reasonable, but from two figures of one paper |
| Total g 0.9 at full hunger | Calibrated (M1c, M2, L2) on Arntsen's 7.5× translated into 1.85× of frequency | Depends on the concentration^0.305 bridge |
| CB4202 as the hunger dopamine neuron | Connectome: the only dopamine neuron on the midline with a real arborisation, from the VUM lineage, with no inputs from sugar | Best candidate for TH-VUM (Marella 2012), not a proven match (notebook V1 and V2) |
| Effect applied as a gain on the outputs | Assumed | Consistent with the rise in presynaptic calcium of the GRNs seen by Inagaki |
| Logarithmic form of h, saturation at DILP 0.25 | Assumed | No, it is a convenient form |
| IPCs at 5 Hz × DILP; CB4202 at 1 + 28·h Hz | Assumed | Weak for the IPCs (the order of 5 Hz matches the spontaneous activity of the IPCs in E10d, 5.3 Hz); for CB4202 these are the values measured for TH-VUM (1 and 25 Hz, Marella 2012) |

## Circuit B: AKH to sNPF to the bitter GABA brake

How hunger makes bitter food acceptable: a hormone brakes the neurons that sense bitter.

This circuit makes the fasted fly less sensitive to bitter without touching the response to sugar. At AKH 4× the
gain of the GABA6 reaches gb = 1; together with the sugar gain of hunger, the bitter threshold shifts by 1.62×.

- **Inputs.**
  - *From the haemolymph bath:* AKH. It is a slider, or it equals 1/G if "AKH follows glucose" is ticked
    (default). With the clinical state on, the hours of fasting fix it (1 → 1.5 → 4 between 0, 6 and 24 h).
  - *From the connectome:* the synapses the GABA6 receive from the network, 36% excitatory from the bitter GRNs
    and the rest from GNG interneurons (27% inhibitory, 25% excitatory). This is what switches them on when
    bitter arrives.
- **Actors.**
  - *AKH (adipokinetic hormone):* produced by the corpora cardiaca, a gland outside the brain. It rises with
    fasting. In the model it is a number in the bath.
  - *sNPF and the LNCs:* when AKH rises, the LNCs (lateral neurosecretory cells, which make corazonin and sNPF)
    release the neuropeptide sNPF (Inagaki 2014). In the connectome no sNPF neuron makes a synapse onto the
    GABA6, so sNPF acts as a hormone and in the model it is an equation.
  - *sNPFR, the sNPF receptor.* Inagaki 2014 shows that it is needed in GABA neurons: if it is knocked down in
    all GABA neurons, hunger removes less bitter sensitivity; in the bitter GRNs and in the IPCs it does not
    matter. It does not say which GABA neurons, though. In the model we assume they are the GABA6, the GABA
    neurons that in the connectome receive from the bitter GRNs and brake them; that they carry sNPFR is not
    measured. The effect is a multiplier: the outputs of the GABA6 weigh (1 + gb).
  - *GABA6 (6 GABA neurons, three pairs CB0159, CB0860, CB0211):* connectome neurons. The bitter GRNs switch them
    on and they brake the terminals of the bitter GRNs (feedback inhibition).
  - *Bitter GRNs (21):* the target of the brake.
- **Outputs.** The gain gb on the output synapses of the GABA6, up to 1 at quadrupled AKH (the maximum was 4
  before the M2d recalibration). The bitter GRNs are inhibited more at their terminals (at a target of 100 Hz they
  fall to 91 Hz with gb 1, and would fall to 77, 66 and 59 Hz with gb 2, 3 and 4), and MN9 resists bitter better.
  The response to sugar does not change.

Do we respect the connectome and the receptors?

- *The connectome: yes.* We add no synapses. No sNPF neuron makes a synapse onto the GABA6, and indeed in the
  model sNPF does not travel on synapses: it acts as a diffuse neuropeptide, as neuropeptides often do.
- *The receptor: in part.* That sNPFR is needed in GABA neurons is a fact (Inagaki 2014). That it is in the GABA6
  specifically is a hypothesis of the model.

| Element | Provenance | Defensible? |
| --- | --- | --- |
| AKH → sNPF from the LNCs → sNPFR on GABA neurons → less bitter, after about 24 h | In vivo literature: Inagaki 2014 | Yes |
| Bitter shift of 4.8× in concentration | Inagaki 2014 | Yes; translated into 1.61× of frequency with the bridge, which is assumed |
| Which GABA neurons: the 6 GABA6 | Connectome (E9): they receive from the bitter GRNs and inhibit them, 72% of the GABA inputs of the bitter GRNs | Yes as anatomy; that they express sNPFR is not verified. FlyWire and Codex do not contain receptor expression (checked on 14 December against the Codex tables). The three types (CB0159, CB0211, CB0860) are primary neurons with no hemilineage, so they cannot be linked directly to the transcriptomic atlas of the central brain (Cell Genomics 2025), which works by hemilineage |
| Specificity | Our own test (X2r, M1c): 5 random sets of GABA neurons do nothing; MN9 without bitter unchanged at every gb | Yes, the cleanest result of the project |
| sNPFR raises output strength, not excitability | Assumed; lowering the threshold of the GABA6 by 3 mV has no effect (X2r) | Consistent with the model, not with a direct datum |
| gb = 1 at AKH 4× (it was 4) | Calibrated (M1c, L2) | Depends on the bridge; the pathway has diminishing returns (2.28× at gb 10) |
| AKH = 1/G and the logarithmic form of gb | Assumed | No |

## Circuit C: sugar diet and the sugar GRN threshold

How a sugar-rich diet, over days, dulls the taste of sweetness. It does not pass through the hormones.

This circuit is the neuronal side of the second axis of the clinical state. There sits the experimenter's choice,
the days of diet, and the law that translates them into the threshold dv.

Excess sugar over days makes the sugar GRNs less excitable: in the app 7 days of diet bring sensitivity to 0.71×,
against 0.72 in May 2019. It is the only point at which glucose acts directly on a neuron of the model.

- **Inputs.** From the clinical state: the days of sugar diet (0-10). It is the only input. From the haemolymph
  bath: none. From the connectome: none.
- **Actors.**
  - *OGT (O-GlcNAc transferase):* an enzyme inside the sugar GRNs that senses glucose metabolism. With days of
    excess sugar it reduces their response (May 2019). In the model it is the equation that gives dv from the days
    of diet.
  - *Sugar GRNs (33):* the target. Their firing threshold rises by dv.
- **Outputs.** The threshold of the sugar GRNs rises.

| Element | Provenance | Defensible? |
| --- | --- | --- |
| A 30% sucrose diet reduces the PER and the presynaptic response of the GRNs from 1 to 7-10 days, through OGT | In vivo literature: May 2019 | Yes |
| GRN calcium 0.79 and 0.69 at 3 and 7 days | May 2019, Fig. 1 and 3, values read off the figure | Yes, with ±3 points |
| Effect as a threshold (dv), not as a gain | Assumed | Reasonable: a transduction deficit reduces excitability |
| dv 1.7 mV at 3 days, 2.6 mV at 7 | Calibrated by us (M2b) | Yes, on the calcium, not on the PER |
| Exponential form with a constant of 1.8 days | Interpolation of May's 4 points | Reasonable within 0-7 days; beyond that it is an extrapolation |

## Circuit D: glucose sensors and ascending pathways, tried and not used

The internal nutrient sensors: they are in the connectome and they do switch on, but their synapses do not reach
the proboscis.

The neurons that sense glucose exist in the connectome, but with their synapses they do not reach the PER: that is
why the app does not use them. This section records what we tried, because it is the reason why glucose in the app
acts only through the hormones.

- **Inputs tried.**
  - *From the haemolymph bath:* glucose G, applied to the sensors with saturating curves (Hill functions;
    `coupling.yaml`, layer B), up to 50 Hz of drive: DH44 (constant 7), CN (4), Hugin (7). These are assumptions,
    never calibrated.
  - *From the connectome:* the pathways that carry nutrients from the body to the peptide producers (oesophagus,
    aorta, ascending neurons), described below.
  - *From the stimulus:* sugar on the labellum switches none of these neurons on.
- **Actors.** All connectome neurons.
  - *DH44 (6 cells that produce diuretic hormone 44):* they switch on with nutritive sugars (Dus 2015).
  - *CN (6 corazonin neurons):* central nutrient sensors, not a homogeneous class (see Layer 2); in the model we
    drive them all together and read their mean.
  - *Hugin (neurons that produce the peptide pyrokinin):* they switch off with internal glucose (Oh 2021).
  - *IPCs (18 insulin-producing cells):* they sense glucose; tried here as a synaptic pathway, not as insulin.
- **Outputs found.** None on MN9. These neurons have very few output synapses (median: Hugin 3, IPC 8, DH44 10,
  CN 44, against 172 for the sugar GRNs; E8). Switched on at full hunger they shift MN9 by −2.4 Hz, inside the
  noise and in the wrong direction (X1), and they do not interact with neuromodulation (X1b, effects beyond about
  5 Hz excluded).

The pathways that carry nutrients to the peptide producers (E10, E11) exist and work in the model. Sugar on the
labellum, by contrast, switches on no producer.

| Element | Provenance | Status |
| --- | --- | --- |
| Nutrient sensors and their synapses | Connectome | Verified: they do not reach MN9, neither one by one nor all together (notebook H5, H7) |
| Hill laws G → DH44, CN, Hugin | Assumed (`coupling.yaml`) | Not calibrated, not used |
| DH44 switched on by sugars; Hugin by internal glucose; IPCs sense the crop | In vivo literature: Dus 2015, Oh 2021, Wang 2020 | Used only to choose what to try |
| Oesophageal, aortic and ascending pathways to the producers | FAFB and BANC connectomes (E10, E11) | They work in simulation; the physiological function of the ascending ones is not known |

## Circuit E: fructose and the Gr43a neurons

Fructose is the third sugar of the haemolymph: almost absent in the fasted fly, it rises after a meal. The fly
senses it inside the brain as well, not only on its tongue, with a receptor called Gr43a: these are neurons that
measure the circulating sugar instead of tasting the one that touches the proboscis.

**The cells.** In the connectome the candidates are four neurons of type CRZ01,CRZ02, two per side. They express
corazonin like the six neurosecretory cells of the corazonin role, but they are not those cells and share not a
single synapse with them, in either direction. The identification is probable, not certain: the literature
describes four cells per hemisphere while FlyWire annotates two per side, and the lateral horn criterion remains a
discrepancy of description, because the branches skirt it from 0.1 to 9 µm without entering it.

**The rule.** `Gr43a_fructose_sensor`, layer B: the frequency of these cells grows with fructose, half-effect at
10 mM, exponent 2 and a maximum of 50 Hz. Of the three numbers only the 10 mM comes from published data (Fujii
2015: a modest response at 5 mM and a strong one at 25 mM); the exponent and the maximum are our own assumptions.
In every existing configuration fructose is 0, so the rule contributes nothing and no earlier result moves. In the
app it is a slider in mM, not in multiples, because here we start from almost zero, and the four cells are drawn in
the 3D brain as a third modulatory group.

**The result, notebook H6: null.** Taking fructose from 0 to 19.2 mM, the four cells follow the curve, from 1.7 Hz
to 38.7 Hz, but MN9 does not move. It weighs more than the earlier nulls, because these cells have real outputs and
reach MN9 in three steps, but the pathway is extremely thin and does not shift the result.

| Element | Provenance | Defensible? |
| --- | --- | --- |
| The 4 Gr43a brain cells (type CRZ01,CRZ02) | Connectome, `ids/fafb783_gr43a.csv`, medium confidence | A probable candidate: the literature describes 4 cells per hemisphere, FlyWire annotates 2 per side |
| The rule `Gr43a_fructose_sensor`: half-effect at 10 mM, exponent 2, maximum 50 Hz | K from Fujii 2015; exponent and maximum assumed by us (`coupling.yaml`, layer B) | In part: only the 10 mM rests on a published datum |
| Fructose does not move MN9 | Our own test (notebook H6), 100 repetitions | Yes, within the resolution of the run (7% of the MN9 baseline) |

## Trehalose

Trehalose is the main sugar of the haemolymph (15-50 mM against 2-15 mM of glucose). In the model it is a computed
quantity of the bath, not a knob: it has no known receptor on the taste neurons, so in the app it acts on no
neuron. In the whole brain it enters the central glucose sensors (DH44 and CN) with a small weight, but those do
not move MN9 (notebook H5, H7).

**How it is computed.** The fat body produces it, from two sources:

T = 0.7 · G · √DILP + 0.3 · AKH · R, with R = e^(−hours of fasting / 12), the glycogen that is left.

- 70% comes from glucose, which the fat body takes up with the help of insulin (√DILP).
- 30% comes from glycogen, which AKH mobilises and which fasting consumes in about a day (R).
- In the fed fly T = 1; after 24 h of fasting it falls to 0.37; in a clamp with low glucose, AKH rises and defends
  it (0.95 at G 0.5).

**What it rests on.** The trend agrees with the literature: AKH raises trehalose (Isabel 2005; Lee and Park 2004;
Gáliková 2015), glycogen is consumed in the first 24 h of fasting (Gáliková 2015), and removing the IPCs lowers
trehalose by 15% (Broughton 2005). The numbers, by contrast, are ours: the 0.3 share of AKH, the exponent 0.5 of
insulin (chosen to reproduce Broughton's −15%) and the 12 h of glycogen. In the app it is the box "trehalose made
by the fat body".

## Limits of the protocol: what can be settled and what cannot

What remains open, and which in vivo experiments would be needed to close it.

The model is calibrated on three measured points (fasting, bitter when fasted, sugar diet) and stands on the
direction and the specificity of the effects. The rest rests on choices of ours that can only be checked with in
vivo experiments, which we do not have.

| What is missing | Why it matters | The experiment that would be needed |
| --- | --- | --- |
| The bridge between sugar concentration and GRN frequency (frequency ∝ concentration^0.305) | Every calibration in mM passes through it | Dose-response curves of the GRNs to sucrose and to bitter, recorded from the sensillum or with calcium |
| The shape of the laws between baseline and the calibrated points | It decides every intermediate state, for instance 6 h of fasting or insulin at half | PER and thresholds at intermediate states: 6 and 12 h of fasting, infused insulin at different doses |
| Bitter at 6 h | The model already shifts bitter tolerance at 6 h, while Inagaki sees it only after 24 h | Bitter tolerance over time, from the first hours to 24 h |
| The hunger neuron | CB4202 is a candidate for TH-VUM, not an identification | Labelling TH-VUM in the fly and comparing it with CB4202; measuring its firing with hunger |
| The receptors of the targets | That the GABA6 carry sNPFR and the sugar GRNs DopEcR is assumed: the bitter circuit rests on sNPFR | Receptor expression in these specific neurons, and silencing them one by one |
| Insulin secretion | The response of the IPCs to glucose and their firing are assumed: they decide the clamps with free secretion | Recordings of the IPCs and measurements of DILP in haemolymph at different glucose levels |
| Trehalose in fasting | The three constants of the law are ours | Haemolymph trehalose measured over time during fasting |

**Structural limits.** Some limits no computation can remove: the connectome contains neither peptides nor
hormones, the absolute values in Hz depend on the synaptic weight, the signs of the synapses are predicted, the
link between MN9 and the PER is not calibrated, and there is only one brain, with the right side of taste less
complete. All of them are declared in the discussion of the preprint.
