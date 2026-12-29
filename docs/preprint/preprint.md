<!-- Draft of the bioRxiv preprint. English, title chosen by Simone on 29
     December 2026, not submitted.
     Figures live in docs/figures/ and are built by experiments/figures/*.py.
     Every number here is quoted from a committed table or report; the source
     is named in the text or in docs/preprint/tables.md. -->

# Synapses, peptides and the feeding reflex: a whole-brain simulation of metabolic state in *Drosophila*

## Abstract

Internal metabolic state changes what an animal eats, and in *Drosophila* the proboscis extension reflex has long served as the readout: a starved fly extends its proboscis to sugar concentrations a fed fly ignores. Connectomics now offers a complete synaptic wiring diagram of the fly brain, and whole-brain simulation of that diagram reproduces the reflex. Metabolic signalling, however, runs largely through peptides and hormones that leave no synapse, and a wiring diagram does not record them. We asked how much of the link between metabolism and feeding behaviour a connectome can carry on its own.

We built a whole-brain leaky integrate-and-fire model on the FlyWire FAFB v783 connectome (138,639 neurons), added a haemolymph layer with glucose, trehalose, fructose and a hunger variable, and made every non-synaptic effect an explicit rule with its evidence and its assumed parameters recorded beside it. The model reproduces the published sensitivity shifts at four control points, including one where the fly shows no effect and neither does the model. We then separated the two routes. When hunger acts only through the synapses of the reconstructed network, the motor neuron does not move (-2.4 Hz, from 32.0 to 29.6 Hz). When it acts through the modulatory rules, the same neuron moves by +21.6 Hz, and opening both routes together adds nothing to the rules alone. Driving each modelled haemolymph sugar sensor from low to high concentration - corazonin cells, DH44, Hugin, the brain fructose sensor Gr43a, and all of them together - never moves the motor neuron by more than 1.25 Hz, against a resolution of 4.3% to 18.4% of its baseline, while positive controls in the same measurement move it readily.

Within this model, a haemolymph sugar reaches the feeding motor neuron only through a rule we wrote.

## Introduction

An animal's internal state decides what it eats. In *Drosophila melanogaster* this is visible in one reflex: a fly extends its proboscis to a drop of sugar, and the concentration at which it does so depends on how long it has gone without food. Starvation shifts the half-response concentration by about sevenfold, and the shift is carried by a handful of identified signals: dopamine raising the gain of the sugar-sensing neurons of the mouthparts within hours of food deprivation [@inagaki2014; @marella2012], insulin acting on a receptor expressed by those same neurons in fed flies [@arntsen2026], adipokinetic hormone acting through short neuropeptide F on the GABAergic neurons that gate the bitter pathway [@inagaki2014], and a set of central nutrient sensors - DH44 neurons of the pars intercerebralis [@dus2015], corazonin cells [@oh2019], Hugin cells, and the brain fructose receptor Gr43a [@miyamoto2012] - that read the sugars circulating in the haemolymph.

Connectomics has changed what can be asked of this circuit. The FlyWire reconstruction of a whole adult female brain gives the identity and the synaptic partners of 138,639 neurons [@dorkenwald2024; @schlegel2024], and simulating that graph as a network of leaky integrate-and-fire units reproduces the proboscis extension reflex from sugar stimulation to the motor neuron [@shiu2024]. The temptation is to treat such a model as a complete account of the behaviour, and to read a state effect off the wiring.

Whole-brain simulation of a connectome is young, and what it has achieved so far is of one kind: given a sensory input, it predicts which neurons fire and which behaviour follows, and the predictions have held for taste and for a handful of other circuits [@shiu2024]. That success is a statement about fast chemical synapses, because that is what the reconstruction records and what the simulation implements. Neuromodulators and peptides are not absent from such models; they are usually added as a parameter, a gain or a threshold, which is also what we do. The question is what happens when that added parameter is removed and the wiring is asked to do the work alone.

The signals above do not fit in a wiring diagram. Peptides and hormones are released into the haemolymph or diffuse locally, act on receptors wherever those receptors are expressed, and leave no synapse to be reconstructed. The gap is not hypothetical in this circuit. Corazonin cells are functionally coupled to the insulin-producing cells and the coupling is attributed to short neuropeptide F rather than to synapses [@oh2019]; in the FlyWire reconstruction no corazonin neuron shares a single synapse with any of the 18 insulin-producing cells, in either direction. The insulin cells themselves have almost no synaptic output [@mckim2026], and silencing one of these neurons and removing its peptide can give opposite effects [@endres2026].

This suggests a question that a whole-brain model is well suited to answer, and that is sharper than asking what the model can reproduce: **how much of the link between metabolism and feeding behaviour passes through synapses, and how much requires signals the connectome does not record?** The question is answerable because the two routes can be opened and closed independently in a simulation, which they cannot be in a fly.

The design that answers it is borrowed from clinical physiology. To find out what a hormone does in a patient, one holds the blood at values the experimenter chooses and watches what changes: this is a clamp, as in the euglycaemic hyperinsulinaemic clamp. Performed on a simulated fly, the same manoeuvre is free of what makes it hard in an animal. Glucose, insulin, adipokinetic hormone, trehalose and fructose can be held at any combination, including combinations no fly would reach; who the fly is before the test - hours without food, days on a sugar-rich diet - is set separately from the haemolymph it is then given; and the readout, the firing of the motor neuron that opens the proboscis, is recorded in every condition rather than scored as a yes or no. Every condition in this paper is specified in those terms.

We therefore built the model with the two routes separate and labelled. The synaptic route is the reconstructed graph, simulated as published. The non-synaptic route is a set of explicit rules, each written in a configuration file with the paper it rests on and the parameters we had to assume. We then asked the model three things. Does it reproduce what the fly does, where the fly has been measured? When hunger is delivered through one route at a time, which route carries it? And when a haemolymph sugar is applied to the sensors that are supposed to read it, does anything reach the motor neuron through their synapses?

The answers are, in order: yes at four control points, only the rules, and no. The third is a null result, and most of the work reported here is the work of making a null result mean something: establishing what size of effect the measurement could have seen, showing that the same measurement sees positive controls, and bounding how far the conclusion generalises.

## Methods

### The network

The network is the FlyWire FAFB v783 connectome: 138,639 neurons and 15,091,983 connections, with the synapse counts and the excitatory or inhibitory sign of the published annotation [@dorkenwald2024; @schlegel2024]. Each neuron is a leaky integrate-and-fire unit with the parameters of Shiu et al. [-@shiu2024], reimplemented here (`flystate/`): resting and reset potential -52 mV, threshold -45 mV, membrane time constant 20 ms, synaptic time constant 5 ms, refractory period 2.2 ms, synaptic delay 1.8 ms, integration step 0.1 ms, and a weight of 0.275 mV per synapse.

No synapse-count threshold is applied in the simulation. The choice matters: 82% of the connections of FAFB v783 carry fewer than five synapses, and discarding them moves the motor neuron by about a third at the calibration point, which would void every calibration. A threshold of five synapses is used in this paper only where partner counts and graph distances are described, and is named wherever it is used.

Our engine reproduces the published Brian2 implementation. Across six stimulus intensities and both sides of the motor neuron there is no significant difference (12 comparisons, lowest p = 0.05), whole-brain firing rates correlate at r = 0.9995 to 0.9998, and the same neurons are active (Figure 2a).

### Stimulus and readout

Gustatory receptor neurons are driven by a Poisson process at a stated rate. Each event adds a fixed depolarisation: Shiu et al. use a weight large enough to fire the target neuron at every event, which makes the stimulated neurons impossible to inhibit and therefore unusable for state experiments. We use a soft stimulus of 0.25 mV per event, chosen by a rule fixed before the data as the largest weight at which the effects of inhibition no longer depend on the weight.

Each trial runs 200 ms of state alone, then 1000 ms of stimulus, and the readout is the mean firing rate of the two MN9 motor neurons over that window. The 200 ms pre-stimulus introduces no artefact (p 0.26 to 0.87 against the no-state control at every intensity). Thirty trials per condition detect a difference of about 4 Hz on MN9 at alpha 0.05 and 80% power.

Two summary measures are used throughout. S50 is the sugar neuron firing rate at which MN9 reaches half of the fed control's maximum (36.2 Hz), and B50 is the bitter neuron firing rate at which MN9 falls to half of its value without bitter in the same state. Sensitivity is reported as the ratio of the fed S50 to the state's own S50, so that a hungrier fly has a sensitivity above 1.

The map from MN9 firing rate to the probability of proboscis extension is not calibrated. We use a threshold of 20 Hz when a binary response is needed, and state it as a gap in the model rather than a result.

### The haemolymph layer and the rules

The model has four layers, named here from the inside out. The first is the connectome and its simulation, described above. The second is three neuronal knobs that act on named cells: the gain of the sugar neurons of the mouthparts, the gain of the GABAergic brake on the bitter pathway, and the firing threshold of the sugar neurons. The third is the haemolymph bath, holding glucose, insulin, adipokinetic hormone, trehalose and fructose. The fourth is the clinical state, who the fly is before the test. The signal runs downward: the clinical state fixes the bath, or a clamp imposes the bath directly; laws we assumed turn the bath into the three knobs; the knobs act on neurons of the connectome; and from there the published network alone decides what reaches MN9. Provenance differs from layer to layer and is weakest at the top: the connectome is measured, the knobs' endpoints are calibrated on published figures, and the laws that join them are ours.

Two axes set the clinical state, and they are independent of each other. Hours without food fix the bath by an assumed law, in which the logarithm of each hormone varies linearly with hours between three anchor points at 0, 6 and 24 h: glucose 1, 0.8, 0.6; insulin 1, 0.5, 0.25; adipokinetic hormone 1, 1.5, 4, in multiples of the fed fly. Any haemolymph value set independently of that law makes the condition a clamp, which is how the control points of the next section are reached. Days on a sugar-rich diet do not touch the bath at all: they raise the firing threshold of the sugar neurons, by a law that is flat up to one day and saturates towards 2.6 mV at seven with a time constant of 1.8 days, calibrated on the decline of presynaptic calcium in those neurons [@may2019]. The hunger variable used in the experiments below, which runs from 0 to 1, stands for the first axis alone.

Everything the bath does to the network is written in one configuration file (`coupling.yaml`) as a rule of one of two kinds. A **drive** rule makes a group of neurons fire at a rate given by a Hill function of a haemolymph variable: this is how a nutrient sensor reads its sugar. A **gain** rule multiplies the output of a group of neurons: this is how dopamine and insulin act on the sugar neurons of the mouthparts, and how adipokinetic hormone acts through the GABAergic brake on the bitter pathway.

Each rule carries, in the same file, the paper it rests on and a statement of which of its parameters are assumed. None of the Hill parameters is a published fit. The literature gives the direction of each effect and, in four cases, the size of a shift in concentration; it does not give the midpoint or the steepness of a drive curve, and we say so rather than presenting a fitted-looking number. Of the 45 parameters of the model, 14 are published, 4 derived, 4 calibrated on a cited data point, and 23 assumed; the full table with provenance is in the repository (`docs/parameters.md`).

Because the literature measures behaviour against sugar concentration and the model takes a firing rate, one bridge is needed. Matching the shape of the psychometric curve - the fly's response climbs from 10% to 90% over about 1.5 decades of concentration, the model's over a corresponding span of gustatory firing rate - gives firing rate proportional to concentration to the power 0.305. This exponent converts a published fold change in concentration into the fold change in sensitivity the model should show: a sevenfold-and-a-half starvation shift becomes 1.85, a 4.6-fold shift 1.59, a 2.8-fold shift 1.37, a 4.8-fold bitter shift 1.61. The value 0.3 appears in some of our own earlier notes as a rounding of 0.305; every computation uses 0.305.

### The interactive model

A reduced version of the same model runs in a browser, so that the states reported here can be set and re-read by anyone. It holds 620 neurons and 33,742 synapses - the reflex arc and the cells the rules act on - and it was checked against the whole brain on the 166 conditions of three sweeps: with the soft stimulus the correlation is r = 0.996 to 0.999 and the mean error on MN9 is 0.7 to 1.2 Hz, with a largest error of 4.3 Hz. With the original stimulus the two disagree, for the reason given above: neurons driven that way cannot be inhibited. The reduced model is therefore a faithful emulator of the whole brain on every knob tested here, and not an independent result.

The network the browser loads is a file built from the connectome by two scripts in this repository. Because the connectome and the FlyWire annotation file cannot be redistributed here, that file's provenance is checked at two levels. Everywhere, including continuous integration, a test (`tests/test_app_data.py`) checks the published file's SHA-256 hash and its structural invariants: that the counts it declares are the counts it holds, that every edge index points at a neuron that exists, that the modulatory groups are the 18 insulin-producing cells, the candidate dopamine neuron and the four Gr43a candidates within the 620, that the gustatory group is exactly the role it names, and that no edge out of the insulin cells touches the reflex circuit, which is the result reported above. Where the connectome is present the same test rebuilds the Gr43a group from it and compares byte for byte; rebuilding the insulin and dopamine groups needs the FlyWire annotation table as well. A reader who clones the repository runs the first level; the rest needs the FlyWire files, obtained from their source.

### Statistics

Runs report the mean and standard deviation over trials, and differences between arms with Welch's t. The repository uses a standing cut-off of |t| > 4.1 to call a difference real, which is stricter than a nominal 95% interval and absorbs the multiplicity of the sweeps. Where a null result is reported we also give the smallest difference that would have cleared that cut-off, computed from the two arms' own spread, so that "nothing moved" is accompanied by "this much would have shown".

### Code, data and figures

The simulator, the configuration files, the result tables and the figure scripts are in the repository. Package versions are pinned exactly rather than as ranges - numpy 2.5.3, pandas 3.0.5, pyarrow 26.0.1, pyyaml 6.0.3, scipy 1.18.1, with pytest 9.1.1 and Brian2 2.11.0 for the tests - and every workflow runs on Python 3.13, because every number reported here was produced with that set and a reader rerunning a sweep should be able to obtain the same ones. Every figure in this paper is produced by a script in `experiments/figures/` that reads a committed table and runs no simulation, so each number in a caption can be traced to the run that produced it. The connectome itself is not redistributed: it is downloaded from its own source under its own licence. The committed tables hold each condition's mean, its spread and its trial count, which is what every number in this paper is computed from; the per-trial output of each sweep is not kept, so a reader who wants to go behind a table re-runs that sweep from its configuration file rather than reading our raw output.

## Results

### The reflex arc behaves as published before any state is added

With no state applied, driving the sugar neurons of the mouthparts from 10 to 150 Hz takes MN9 from silence to 71 Hz, with the half-maximum at about 54 Hz of drive, and the fraction of trials that cross our 20 Hz response threshold goes from 0 to 1 between 35 and 60 Hz. The curve with the soft stimulus is shifted to the right of the one with the original stimulus and reaches the same maximum, which is what a weaker per-event depolarisation should do.

This is the arc on which everything else is measured, and it is worth being explicit about what it is not. It is not a prediction of proboscis extension probability, because the map from motor neuron rate to behaviour is uncalibrated. It is a dose-response curve of one motor neuron, whose shape - 10% to 90% of maximum over a defined span of drive - is what the concentration-to-frequency bridge is matched to.

### The model reproduces the published sensitivity, and only ratios are safe to read

Four states have been measured in the fly and can be compared with the model (Figure 3b). A fed fly is the reference. Raising insulin alone, which in the fly leaves the response unchanged (constitutively active insulin receptor, p = 0.411), leaves the model unchanged too: sensitivity 0.99 against an expected 1.00. Twenty-four hours of starvation give 2.01 in the model against 1.85 expected from the published sevenfold-and-a-half shift in concentration. Seven days on a sugar-rich diet give 0.71 against 0.72, with the diet's effect set from the decline of presynaptic calcium in the sugar neurons rather than from the behaviour it is being compared with.

The one point that overshoots is starvation, by 9%. We report it as a miss rather than tuning it away: the shift is produced by two rules with assumed steepness, and a 9% error in the size of a twofold effect is within what those assumptions can move.

The absolute thresholds are not safe to read. Scaling every synaptic weight in the network by 0.8 to 1.2 moves the fed threshold from 106.6 to 48.4 Hz of gustatory drive, a factor of two, which is more than seven days of sugar diet do (Figure 3c). Over that same range the fed-to-starved ratio stays near 2 (1.97, 1.98, 2.09, and two values that are lower bounds because the starved threshold falls below the lowest rate tested). The model's sensitivity ratios survive a calibration error that its firing rates do not, and we report ratios throughout.

Which neurons are stimulated matters as much as the weight (Figure 2c). The 20 neurons of the original published list and the 33 annotated sweet neurons of the left side both drive MN9; the 24 annotated sweet neurons of the right side barely do, even at 200 Hz, and have about half the output synapses per neuron of their left counterparts, which we read as a less complete reconstruction of that side rather than as biology.

### Hunger reaches the motor neuron through the rules, and not through the synapses

The two routes can be opened separately (Figure 4). In one arm, hunger acts only on the nutrient sensors and endocrine cells of the reconstructed network, which then act on everything else through their own synapses. In another, hunger acts only through the modulatory rules. In a third, both are open.

With sugar alone at 50 Hz, the synaptic arm takes MN9 from 32.0 Hz to 29.6 Hz across the whole range of hunger, a change of -2.4 Hz. The modulatory arm takes the same neuron from 30.4 Hz to 52.0 Hz, +21.6 Hz. With both routes open the curve lies on the modulatory one: +21.7 Hz, within 0.3 Hz of the rules alone at every level except hunger 0.25, where it is 2.7 Hz lower (t = -2.22, under our cut-off). The effect of the rules is by construction, since they were written to produce it; the result is the other half, that the reconstructed graph carries none of it and adds nothing to it.

The asymmetry is larger where the fly is near its threshold. With bitter at 50 Hz the fed model is nearly silent at 2.4 Hz, and the modulatory route lifts it to 35.6 Hz while the synaptic route moves it from 1.9 Hz to 1.6 Hz.

The two modulatory knobs that act on the mouthpart neurons are close to independent (Figure 4c). The sweet gain alone shifts the bitter threshold by 1.98-fold, the GABAergic brake alone by up to 1.56-fold, and the two together reach 3.36-fold, which covers the published 4.8-fold shift in bitter sensitivity with room to spare.

### No modelled haemolymph sugar sensor reaches the motor neuron

The sensors in the model are not inert: driving each of them from the low to the high end of its concentration range takes the cells themselves from about 1 to 13 Hz up to 44 to 57 Hz. The question is what their synapses then do.

Four runs tested this (Figure 5a). The corazonin cells were driven as the sensing pair, as the pair plus the branch to the descending neuron DNg27, and as all six; the four Gr43a candidates were driven with fructose; DH44 and Hugin were driven alone; and DH44, Hugin and the corazonin pair were driven together. Each arm was run at three levels of gustatory drive, 100 trials per arm.

No arm moved MN9 by more than 1.25 Hz, and no arm cleared the cut-off. The largest effect, the three sensors driven together at the highest sugar level, is -1.25 Hz with a 95% interval of -2.27 to -0.23 and |t| = 2.41: an interval that excludes zero and a change that the repository's standing cut-off does not call real. The smallest difference that would have cleared it is 2.7, 2.7 and 2.2 Hz at the three levels, which is 18.4%, 7.6% and 4.3% of the motor neuron's baseline there.

A null result from a measurement that sees nothing is worth nothing, so the same measurement was applied to groups known to reach MN9 (Figure 5b). Counting the share of MN9's total synaptic input that a group reaches in up to three steps, the sweet gustatory neurons reach 4.6 x 10^-3 and the bitter ones 2.2 x 10^-3, and both move MN9 readily. Every driven sensor group reaches 1.7 x 10^-4 or less. Between the two regimes there is a 13-fold window that we did not test, and the claim is bounded by it.

### The fructose sensor exists in the graph, and is not special in it

Gr43a is the one haemolymph sugar sensor in the model whose cells had to be identified before they could be driven. The brain Gr43a neurons co-express corazonin [@musso2021; @frances2026] and are distinct from the neurosecretory corazonin cells [@mckim2026]; in FlyWire the annotation that separates them is the neurotransmitter field, which gives four central cells of type CRZ01,CRZ02, two per side, alongside the six neurosecretory ones. The identification is probable and not certain: the literature describes four cells per hemisphere, of which two or three carry Gr43a, and FlyWire annotates two per side.

These four cells are not leaves of the graph. Each has 15 to 19 downstream partners above five synapses, and they reach MN9, the insulin cells, DH44 and the neurosecretory corazonin cells in three steps. Against 300 random groups of four neurons with the same number of partners, that is unremarkable: 52% of the random groups are as close to MN9, and 24% reach at least as much of its input (Figure 6). Their weighted influence on MN9 is 7.3 x 10^-7 on the graph above five synapses, and 4.5 x 10^-5 on the whole graph. A path exists; nothing about it marks these cells out.

Their anatomy carries one open discrepancy (Figure 7). Light microscopy describes these cells as arborising in the lateral horn. In the FlyWire skeletons they come within a micrometre of it and overlap it in frontal projection, which is the view a confocal image gives, but in three dimensions at most 2.7% of a cell's cable lies inside the lateral horn and none lies in its core. We report this as a disagreement between two kinds of description, not as a refutation of either.

### What the connectome does say about the peptidergic route

Three findings from the reconstruction bear on the question, and none of them is a simulation result.

No corazonin neuron shares a synapse with any of the 18 insulin-producing cells, in either direction, nor with any DH44 neuron. The functional coupling reported between them [@oh2019] is therefore either peptidergic or indirect, and any insulin coupling in our model is an assumption written in the configuration file, never a connection read off the graph.

Driving the insulin cells has no synaptic effect on the circuit even at 400 Hz, which is far above anything physiological. Their influence on behaviour, whatever it is, does not travel through their synapses in this model.

The labellar sugar neurons switch on none of the peptide-producing groups, with or without background activity. The route from tasting sugar to releasing a peptide, if it exists, is not a short synaptic one.

What does switch those groups on is informative. Driving each of 39 input groups in turn, the ascending neurons that carry signals from the body through the ventral nerve cord activate the corazonin cells, Hugin, the NPF-like cells and the lateral neurosecretory cells together; unclassified mechanosensory and unknown sensory neurons activate others. Between a third and two thirds of the synaptic input of several peptide-producing groups comes from ascending neurons. In this reconstruction the peptide producers are driven from the body, not from the mouthparts, which is consistent with their reading an internal state rather than a taste, and which is exactly the input that a brain-only connectome truncates.

### The claim, stated with its bounds

Within this model, a haemolymph sugar reaches the feeding motor neuron only through a rule we wrote, within a resolution of 4.3% to 18.4% of the motor neuron's baseline firing rate, for the sensors we modelled.

## Discussion

A connectome is a map of one kind of communication. This model takes the map seriously, simulates it as published, and then asks it to carry a signal that physiology says travels another way. It does not carry it. The result is not that the wiring is wrong, nor that the sensors are inert; it is that the step from a nutrient sensor to a feeding decision, in this reconstruction, has no short synaptic path that a whole-brain simulation can find.

The result is easy to overstate in two directions, and both are worth naming.

It does not say that every metabolic route in the fly must be peptidergic. We tested the sensors we could identify and model: corazonin cells, DH44, Hugin, and the Gr43a candidates. A sensor we did not model, or a cell type the reconstruction annotates differently, could carry the signal synaptically and we would not have seen it. The untested window between our largest driven group and our weakest positive control is 13-fold, and that is the honest size of the gap.

Nor does it say that the modulatory rules are a finding. They are inputs. The sweet gain was written to raise sensitivity because dopamine does, and it does. What is informative is the comparison: the same hunger variable, delivered down the reconstructed wiring, moves the motor neuron by -2.4 Hz, and delivered as a gain moves it by +21.6 Hz, and opening both changes nothing. A model in which the wiring could substitute for the peptides would not behave that way.

Three independent observations in the same reconstruction point the same way. Corazonin cells and insulin cells are functionally coupled and share no synapse. Insulin cells have essentially no synaptic output, here and in the published anatomy [@mckim2026]. Silencing a peptidergic neuron and removing its peptide can give opposite effects [@endres2026], which is what one expects when a cell's synaptic and humoral outputs do different jobs. Our simulation adds a fourth observation of the same kind, from the other end of the circuit.

This has a practical consequence for whole-brain modelling. A simulation built on a connectome will reproduce a state-dependent behaviour as soon as a state-dependent rule is added to it, and the fit will look like an explanation. Ours fits four published control points, and one of those is a case where the fly shows no effect. That agreement says the rules are reasonable; it says nothing about whether the route they describe is the route the fly uses. Separating the two routes, and reporting what each carries, is the part that distinguishes a model that explains from a model that merely reproduces.

A second comparison is worth making, between this result and the way neuromodulation is usually represented in network models. The standard move is to let a modulator act on a parameter of the units - a gain, a threshold, a time constant - and to justify it by the receptor that the modulator binds. That is what our rules do, and it is a good approximation of volume transmission precisely because it does not travel along edges. The result here is that the approximation is not optional in this circuit: there is no edge-based substitute for it that the reconstruction can supply. A model that left the rules out and expected the wiring to carry the state would be not merely less accurate but qualitatively wrong, and it would look fine as long as nobody drove the sensors and watched the motor neuron.

The interactive version of the model makes that check cheap. Anyone can set the haemolymph values, watch the dose-response curves recompute in the same network, and see for themselves that moving a sugar concentration with the rules switched off does nothing to the motor neuron. We mention it not as a result but as the form a result of this kind should take: a null claim is worth more when the reader can try to break it.

The model's own weak points are worth listing plainly.

The map from motor neuron firing to proboscis extension is not calibrated, so every behavioural comparison is a comparison of thresholds and ratios, never of response probabilities.

Twenty-three of the 45 parameters are assumed. None of the Hill midpoints or exponents in the coupling rules is a published fit, and the concentration-to-frequency bridge is a shape match, not a measurement.

Absolute firing rates are not robust. A 20% change in synaptic weight moves the fed threshold by a factor of two. Ratios are robust over that range, which is why they are what we report.

The reconstruction is one female brain, and its two sides are not equally complete: the annotated sweet neurons of the right side barely drive the motor neuron.

A role in our model is not a homogeneous cell type. The corazonin role contains two groups with nearly disjoint partners, and driving it as one and reading its mean is a simplification that our own data contradict.

The three sugars carry information on different timescales, and the model treats them alike. Haemolymph glucose is defended within minutes, trehalose is the buffered circulating store, and fructose starts near zero and rises severalfold after a carbohydrate meal, which is what makes it informative as a meal signal rather than as a fuel [@miyamoto2012]. In the model each is a number set by the experimenter and read by a Hill function of the same form, so a sensor that in the fly reports "a meal has just happened" and one that reports "fuel is low" are given the same kind of input. Any conclusion about which sugar a circuit could be reading is therefore weaker than the null result itself, which does not depend on telling them apart.

Peptide release is represented by firing rate. We use the firing rate of the insulin cells as a proxy for insulin, and we say throughout that it is a proxy and not a concentration.

What would settle the question is not a bigger simulation. It is a model of volume transmission, with receptor expression maps for the peptides involved, applied to the same reconstruction; and a cross-check of the identifications against another dataset, which is now possible as further connectomes appear. Both are outside this paper. What this paper offers is the measurement that makes those worth doing: an explicit, bounded statement of how much of a metabolic state effect the synaptic wiring alone can carry, which is, within our resolution, none of it.

## Declarations

*(Authorship, affiliations and the two interest statements are to be completed before submission; see the submission checklist.)*

**Authors.** Simone Cappelli. *Provisional: the author list is not final, and co-authors are added once each has confirmed.*

**Affiliations.** To be completed.

**Corresponding author.** To be completed.

**Author contributions.** To be completed.

**Funding.** To be completed; if there is none, this will say so explicitly.

**Competing interests.** To be completed; if there are none, this will say so explicitly.

**Use of AI.** The code, the simulations, the figures and the first draft of this text were produced with Claude (Anthropic) under the direction of the corresponding author, who is responsible for the scientific content.

**Data and code availability.** All code, configuration files, result tables and figure scripts are at https://github.com/scappellidoc-sudo/clamp-gt-fly. The interactive model runs in a browser at the address given there. The FlyWire connectome is not redistributed and is available from its own source under CC BY-NC 4.0.

**Licence.** This text is released under CC BY 4.0. Figures that display FlyWire data carry the licence of that data, CC BY-NC 4.0, as noted in their captions.

## Figures

**Figure 1.** **The model, and which of its arrows come from the connectome.** Solid arrows are synapses of the reconstructed brain (FlyWire FAFB v783, 138,639 neurons, simulated as leaky integrate-and-fire units after Shiu et al. 2024). Dashed arrows are rules we wrote in `coupling.yaml`, each with its evidence and its assumed parameters recorded beside it. The haemolymph variables are set by hand: they drive the nutrient sensors, which then act on the rest of the brain only through their own synapses, and they set the gain of the sugar and bitter neurons of the mouthparts, which is how hunger enters. The readout is MN9, the motor neuron of proboscis extension, read as the sugar rate that half-maximises it (S50) and the bitter rate that halves it (B50). Counts are the sizes of the roles in `ids/`; the stimulus in the sweeps goes to the 33 annotated sugar neurons of the left side, not to all 57. `docs/figures/fig_model.png`

**Figure 2.** **The engine reproduces Brian2; the absolute firing rates do not survive a change of synaptic weight or of which neurons are driven.** MN9's firing rate against the drive applied to the stimulated sugar neurons, 30 trials per point. Each line is the mean of MN9's two sides and the band its 95% interval (1.96 standard errors of that mean, from the two sides' own trial-to-trial spread). (a) This engine against Shiu et al.'s original Brian2 code with the same stimulus: 11.6 against 12.3 Hz at 50 Hz of drive and 54.7 against 55.9 Hz at 100 Hz, with no significant difference on MN9 at any of the six intensities. (b) The synaptic weight at 0.8, 1.0 and 1.2 of its calibrated value. At 100 Hz of drive MN9 goes from 18.4 Hz to 54.7 to 62.5, and at 50 Hz the -20% network is silent while the +20% one fires at 38.1 Hz: a 20% change of gain shifts the threshold of the reflex arc by more than most state effects we test for. (c) Which sweet gustatory neurons are driven. The 20 neurons of Shiu's list and the 33 annotated sweet neurons on the left both drive MN9; the 24 annotated sweet neurons on the right barely do, even at 200 Hz (0.4 Hz at 100 Hz of drive), and driving both sides gives a lower response at 100 Hz than the left side alone, so the right side recruits inhibition. Connectome data: FlyWire FAFB v783, CC BY-NC 4.0. `docs/figures/fig_validation.png`

**Figure 3.** **The model matches the published sensitivity at four control points, and the state effect survives a calibration error that the absolute thresholds do not.** (a) The dose-response curves the concentration-to-frequency bridge rests on (Arntsen et al. 2026, Fig. 2A; values read off the published figure, about +/-3 percentage points). The grey line marks half the flies, the short ticks each curve's half-point: 638 mM fed, 230 mM with the insulin receptor blocked, 85 mM after 24 h of starvation. The curves climb from 10% to 90% over about 1.5 decades of concentration, which is what fixes the exponent 0.305 between concentration and gustatory firing rate. (b) The model's sensitivity to sugar, taken as the fed threshold divided by the state's own threshold, against the published value for the same state. Fed 0.99 against 1.00; insulin raised alone (euglycaemic clamp, DILP x4) 0.99 against 1.00, matching the published finding that constitutively active InR changes the response in fed flies not at all (p = 0.411); 24 h starvation 2.01 against 1.85; seven days of sugar diet 0.71 against 0.72. The starvation point is the one that overshoots, by 9%. (c) The same thresholds with every synaptic weight in the network scaled from 0.8 to 1.2. The fed threshold runs from 106.6 to 48.4 Hz, so a 20% error in the synaptic weight moves it further than seven days of sugar diet do; the fed-to-starved ratio stays near 2 across the whole range (a `+` marks a ratio that is a lower bound, the starved threshold having fallen below the lowest rate tested). Published values: Arntsen et al. 2026 (doi:10.1016/j.isci.2026.117524) and May et al. 2019 (doi:10.1016/j.celrep.2019.04.027). `docs/figures/fig_calibration.png`

**Figure 4.** **Hunger reaches the motor neuron through the rules we wrote, and not through the synapses of the connectome.** (a) MN9's firing rate against hunger with sugar alone at 50 Hz, 30 trials per point; bands are 95% intervals of the mean. When hunger is allowed to act only through the synapses of the reconstructed network, MN9 goes from 32.0 to 29.6 Hz, that is nowhere (-2.4 Hz). When it acts through the modulatory rules written into `coupling.yaml`, MN9 goes from 30.4 to 52.0 Hz (+21.6). With both routes open the curve lies on the modulatory one (+21.7); at hunger 0.25 it is 2.7 Hz lower (t = -2.22, under the repository's 4.1 cut-off) and elsewhere within 0.3 Hz, so the synaptic route adds nothing to it that the model can resolve. The dotted line is the control arm. (b) The same with bitter at 50 Hz, where the fed fly is nearly silent: the modulatory route lifts MN9 from 2.4 to 35.6 Hz, the synaptic route from 1.9 to 1.6. (c) The bitter threshold B50, as a multiple of the fed fly's, under the sweet gain g and the GABA brake gb. The two knobs are close to independent and multiply out to 3.36x, which covers the published 4.8x shift in concentration (1.61x in frequency) with room to spare. `docs/figures/fig_routes.png`

**Figure 5.** **No modelled sugar sensor reaches MN9 through the graph.** (a) The change in MN9's firing rate when each sensor group is driven from the low to the high concentration, at three levels of gustatory drive, 100 trials per arm. Dots are the measured change, bars its 95% confidence interval (1.96 standard errors of the difference, from the two arms' own spread), and the grey band is the smallest change that would have cleared this repository's standing cut-off of |t| > 4.1, averaged over arms: 2.7, 2.7 and 2.2 Hz. That cut-off is stricter than the 1.96 behind the intervals, so a point can have an interval clear of zero and still not count as a change. One does: DH44, Hugin and the corazonin pair driven together at high sugar give −1.25 Hz, interval −2.27 to −0.23, |t| = 2.41 — the largest effect in the four runs. Every dot lies inside the band. (b) The same groups by the share of MN9's total synaptic input they reach in up to three steps on the whole graph, with the sugar and bitter gustatory receptor neurons as positive controls: the controls reach 2.2 × 10⁻³ to 4.6 × 10⁻³ and do move MN9, every driven group reaches 1.7 × 10⁻⁴ or less and does not. The 13-fold window between the two regimes was not tested. Connectome data: FlyWire FAFB v783, CC BY-NC 4.0. `docs/figures/fig_nulls.png`

**Figure 6.** **The Gr43a candidates do reach the model's nodes, no better than any four neurons of the same size.** (a) The share of each target's synaptic input that the group reaches in up to three steps: grey dots are the 300 matched random groups, blue diamonds the four candidates. Groups that reach the target not at all sit on the floor line and are counted there (144 of 300 for MN9, 206 for the insulin cells, 214 for DH44, 197 for the corazonin l-NSC). Both panels use the graph with edges of at least 5 synapses, as their axes say; figure 5 measures the same quantity on the whole graph, where these cells reach 4.5 x 10⁻⁵ of MN9's input instead of 7.3 x 10⁻⁷. The candidates lie above the median of the null everywhere, but 24% of random groups reach MN9 as strongly, and 16%, 16% and 13% the other three; the absolute values are tiny, 7.3 x 10⁻⁷ on MN9. (b) On the same graph the candidates are three steps from every target, and so are 52%, 31%, 29% and 34% of the matched random groups. A path exists; it is weak and diffuse, and nothing about it marks these four cells out. The identification itself is probable and not certain: FlyWire annotates two cells per side, the literature four per hemisphere, of which two or three carry Gr43a. Connectome data: FlyWire FAFB v783, CC BY-NC 4.0. `docs/figures/fig_gr43a.png`

**Figure 7.** **The Gr43a candidates and the lateral horn.** Skeletons of the four candidate cells against the lateral horn of the same brain, with the neuropil's 80% core and 95% envelope. No candidate has any cable inside the 80% core, and at most 2.7% of one cell's branches fall inside the 95% envelope (0, 0.12, 0.43 and 1.08% for the others); the apparent overlap in published confocal projections is a projection effect, visible frontally and absent in the other two orientations. The candidates skirt the neuropil at 0.1 to 9 um without entering it. This is a discrepancy of description, not of identification, and is reported as such. Connectome data: FlyWire FAFB v783, CC BY-NC 4.0. `docs/figures/fig_lateral_horn.png`

Figure 7 and its underlying tables arrive with pull request 22; its caption above quotes the numbers as verified on 22 December and is confirmed against that request's final tables before submission.

## References

*(Every entry below was resolved at Crossref or PubMed on 23 December 2026: title, first author and year agree, and none is marked retracted.)*

- **arntsen2026** — Arntsen C, Earle E, Ingersoll M, et al. Insulin receptor signaling in gustatory cells suppresses sugar taste sensitivity and feeding. *iScience* 2026. doi:[10.1016/j.isci.2026.117524](https://doi.org/10.1016/j.isci.2026.117524)
- **dorkenwald2024** — Dorkenwald S, Matsliah A, Sterling AR, et al. Neuronal wiring diagram of an adult brain. *Nature* 2024;634:124–138. doi:[10.1038/s41586-024-07558-y](https://doi.org/10.1038/s41586-024-07558-y)
- **dus2015** — Dus M, Lai JS, Gunapala KM, et al. Nutrient sensor in the brain directs the action of the brain-gut axis in Drosophila. *Neuron* 2015;87:139–151. doi:[10.1016/j.neuron.2015.05.032](https://doi.org/10.1016/j.neuron.2015.05.032)
- **endres2026** — Endres T, Dadyala E, Christie K, et al. Cellular source and circuit context organize functional specificity in the Drosophila neuropeptide system. *bioRxiv* 2026. doi:[10.64898/2026.09.08.750118](https://doi.org/10.64898/2026.09.08.750118)
- **frances2026** — Francés R, Comyn S, Desnous C, et al. Aversive learning hijacks a brain sugar sensor to consolidate memory. *Nature* 2026. doi:[10.1038/s41586-026-10306-z](https://doi.org/10.1038/s41586-026-10306-z)
- **fujii2015** — Fujii S, Yavuz A, Slone J, et al. Drosophila sugar receptors in sweet taste perception, olfaction, and internal nutrient sensing. *Current Biology* 2015. doi:[10.1016/j.cub.2014.12.058](https://doi.org/10.1016/j.cub.2014.12.058)
- **inagaki2014** — Inagaki HK, Panse KM, Anderson DJ. Independent, reciprocal neuromodulatory control of sweet and bitter taste sensitivity during starvation in Drosophila. *Neuron* 2014. doi:[10.1016/j.neuron.2014.09.032](https://doi.org/10.1016/j.neuron.2014.09.032)
- **marella2012** — Marella S, Mann K, Scott K. Dopaminergic modulation of sucrose acceptance behavior in Drosophila. *Neuron* 2012. doi:[10.1016/j.neuron.2011.12.032](https://doi.org/10.1016/j.neuron.2011.12.032)
- **may2019** — May CE, Vaziri A, Lin YQ, et al. High dietary sugar reshapes sweet taste to promote feeding behavior in Drosophila melanogaster. *Cell Reports* 2019. doi:[10.1016/j.celrep.2019.04.027](https://doi.org/10.1016/j.celrep.2019.04.027)
- **mckim2026** — McKim TH, Gera J, Gayban AJB, et al. Synaptic connectome of a neurosecretory network in the Drosophila brain. *eLife* 2026. doi:[10.7554/eLife.102684](https://doi.org/10.7554/eLife.102684)
- **miyamoto2012** — Miyamoto T, Slone J, Song X, Amrein H. A fructose receptor functions as a nutrient sensor in the Drosophila brain. *Cell* 2012. doi:[10.1016/j.cell.2012.10.024](https://doi.org/10.1016/j.cell.2012.10.024)
- **musso2021** — Musso PY, Junca P, Gordon MD. A neural circuit linking two sugar sensors regulates satiety-dependent fructose drive in Drosophila. *Science Advances* 2021. doi:[10.1126/sciadv.abj0186](https://doi.org/10.1126/sciadv.abj0186)
- **oh2019** — Oh Y, Lai JS, Min S, et al. A glucose-sensing neuron pair regulates insulin and glucagon in Drosophila. *Nature* 2019. doi:[10.1038/s41586-019-1675-4](https://doi.org/10.1038/s41586-019-1675-4)
- **schlegel2024** — Schlegel P, Yin Y, Bates AS, et al. Whole-brain annotation and multi-connectome cell typing of Drosophila. *Nature* 2024;634:139–152. doi:[10.1038/s41586-024-07686-5](https://doi.org/10.1038/s41586-024-07686-5)
- **shiu2024** — Shiu PK, Sterne GR, Spiller N, et al. A Drosophila computational brain model reveals sensorimotor processing. *Nature* 2024;634:210–219. doi:[10.1038/s41586-024-07763-9](https://doi.org/10.1038/s41586-024-07763-9)

Bibliographic records for dorkenwald2024, schlegel2024, shiu2024, dus2015, miyamoto2012, musso2021 and oh2019 come from PubMed (https://pubmed.ncbi.nlm.nih.gov); the rest from Crossref. Retraction notices were read in Crossref's own records for the DOIs it returned, and from PubMed's publication types for the four it did not; a notice held only by a registry not consulted would not appear.
