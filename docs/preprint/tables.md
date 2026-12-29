<!-- Tables of the preprint. Each row is quoted from a committed file: the
     notebook entry docs/QUADERNO.md, the parameter table docs/parameters.md,
     or a report in benchmarks/. Nothing here is recomputed by hand. -->

# Tables

## Table 1. The rules that act outside the synapses

Every non-synaptic effect in the model is one of these rules, written in `coupling.yaml` or, for the three that only the interactive model uses, in the live state layer. A **drive** rule makes a group fire at a rate given by a Hill function of a haemolymph variable; a **gain** rule multiplies the output of a group. No Hill midpoint or exponent below is a published fit.

| Rule | Acts on | Kind | What the cited work gives | What we assumed |
| --- | --- | --- | --- | --- |
| `DH44_glucose_sensor` | 6 DH44 neurons of the pars intercerebralis | drive | DH44 neurons are excited by glucose (Dus 2015) | K = 7 mM, n = 2, trehalose weight 0.5, maximum 50 Hz |
| `CN_glucose_sensor` | the corazonin sensing pair, 1 per hemisphere | drive | corazonin cells respond to glucose from 1 to 20 mM (Oh 2019), measured as calcium in isolated brains and not monotonic above 10 mM | K = 4 mM, n = 2, trehalose weight 0.3, maximum 50 Hz; that a calcium amplitude stands for a firing rate |
| `Hugin_glucose` | 4 Hugin neurons of the ring gland | drive | no dose-response curve cited | the whole curve: K = 7 mM, n = 2, maximum 50 Hz |
| `Gr43a_fructose_sensor` | the 4 Gr43a candidates | drive | Gr43a neurons answer fructose from 1 to 5 mM and strongly at 25 to 100 mM (Miyamoto 2012; Fujii 2015) | K = 10 mM, n = 2, maximum 50 Hz; and the identification of the cells |
| `IPC_beta_cell_like` *(off)* | 18 insulin-producing cells | drive | adult insulin cells sense glucose | K = 7.5 mM, n = 2. Disabled: these cells have no synaptic effect on the circuit (run I1), so this layer has to be humoral |
| `X1_sweet_GRN_gain` | sugar neurons of the mouthparts | gain | starvation raises their sensitivity through dopamine (Inagaki 2014; Marella 2012) | gain 0.5, K = 0.3, n = 4 |
| `X1_bitter_GRN_gain` | bitter neurons of the mouthparts | gain | starvation lowers bitter sensitivity after about 24 h (Inagaki 2014) | gain -0.5, K = 0.7, n = 4 |
| `X1_satiety_sensors` | Hugin, DH44, corazonin, insulin cells | drive | nutrient sensors are active with satiety | defines the synaptic route tested in run X1; not a model of hormone action |
| dopamine gain *(live model)* | sugar neurons of the mouthparts | gain | dopamine raises the response to sugar (Inagaki 2014) | gain 0.36 x hunger |
| insulin receptor brake *(live model)* | sugar neurons of the mouthparts | gain | blocking the receptor raises the response in fed flies only (Arntsen 2026) | brake 0.4 x the log of insulin, and that hunger overrides it |
| GABA brake *(live model)* | 6 GABAergic neurons upstream of the bitter pathway | gain | adipokinetic hormone acts through short neuropeptide F on these neurons (Inagaki 2014) | the size of the brake, calibrated on run M2d |
| chronic diet *(live model)* | sugar neurons of the mouthparts | threshold | seven days of sugar diet lower their calcium response (May 2019) | the map from days to millivolts, set on that decline |

## Table 2. The runs behind each statement

| Run | Question | Design | Result |
| --- | --- | --- | --- |
| E1, E3 (T0) | Is our engine the published model? | 7 variants x 6 intensities x 30 trials, plus 6 x 30 with the original Brian2 code; 1,440 trials | No significant difference on MN9 at any intensity; whole-brain correlation 0.9995 to 0.9998 |
| E3 (T0) | How much does the synaptic weight matter? | weight at 0.8 and 1.2 | MN9 at 100 Hz goes from 54.7 to 18.4 Hz with -20% (mean of its two sides); absolute rates are not readable |
| E4 | Is the right side of the reconstruction complete? | output synapses per neuron, left against right | sweet neurons: 250 against 169; the right side drives MN9 barely |
| C1 | Which stimulus weight can be inhibited? | weights from 0.25 to 8 mV against the standard | 0.25 mV chosen by a rule fixed before the data |
| B0m | What is the baseline response curve? | 8 concentrations x 30 trials | maximum 71 Hz, half maximum at about 54 Hz of gustatory drive |
| X1 | Which route carries hunger? | 4 arms x 5 hunger levels x 3 stimuli x 30 trials | synapses -2.4 Hz, rules +21.6 Hz |
| X1b | Do the two routes interact? | the two arms plus both together | both together equals the rules alone (+21.7 Hz) |
| X1m, W1 | Does that survive a calibration error? | synaptic weight from 0.8 to 1.2 | fed threshold 106.6 to 48.4 Hz; the fed-to-starved ratio stays near 2 |
| M1c | How much gain do the two published routes need? | gain sweeps on the sugar and bitter pathways | sugar gain 1 gives a twofold shift; the GABA brake shifts bitter up to 2.3-fold |
| M2, M2b | What do the clamps do? | state grid and chronic diet | the satiety side is steep; the diet shifts the threshold gradually |
| M2c, M2d | Are the two knobs independent? | sugar gain x GABA brake, 72 jobs | close to independent; together 3.36-fold on the bitter threshold |
| M3 | Is the interactive model the same model? | the published 643-neuron sub-circuit against the whole brain, 166 conditions x 8 trials | r = 0.996 to 0.999, mean error 0.86 Hz, largest 4.3 Hz with the soft stimulus; with the original stimulus r = -0.72 and mean error 19.7 Hz on one sweep, 13.3 Hz over all 166 |
| L1, L2 | Does it match the literature? | four control points read off published figures | 0.99, 0.99, 2.01 and 0.71 against 1.00, 1.00, 1.85 and 0.72 |
| E10, E11 | Can the network switch on the peptide producers? | 39 input groups driven bilaterally, with and without background | ascending neurons do; the labellar sugar neurons do not |
| I1 | Do the insulin cells act through synapses? | driven up to 400 Hz | no effect on the circuit |
| H3 | Does a 5-synapse threshold change the results? | the whole sweep at threshold 5 | MN9 -32% at the calibration point; threshold kept out of the simulation |
| H5 | Do the corazonin cells carry glucose to MN9? | 3 arms x 3 levels x 100 trials, predictions registered first | no; largest change under the cut-off |
| H6 | Does meal-scale fructose reach MN9? | the Gr43a candidates driven, 3 levels | no |
| H7 | Do DH44, Hugin and all three together? | 4 arms x 3 levels | no; the largest effect of all four runs is -1.25 Hz, t = 2.41 |

## Table 3. The assumptions, and what each one would change

| Assumption | Where it bites | What it would change if wrong |
| --- | --- | --- |
| Firing rate stands for peptide release | the insulin proxy, every drive rule | the size of every state effect, not the comparison between the two routes |
| 23 of 45 parameters are chosen, not fitted | the Hill curves of all four sensor rules | where each curve bends, and so the concentration at which a sensor is called active |
| Concentration to frequency as a power of 0.305 | every comparison with a published shift | the four control points of Figure 3b, which are the only external test |
| MN9 firing rate stands for proboscis extension | every behavioural statement | thresholds and ratios stay, response probabilities would be wrong |
| A role is one homogeneous group | the corazonin role, which holds two groups with nearly disjoint partners | which cells a rule drives; H5 ran all three groupings for this reason |
| The Gr43a cells are the four CRZ01,CRZ02 | the fructose rule and Figure 6 | which cells are driven; the graph result would have to be redone |
| One female brain, two unequal sides | the right-side sweet neurons | which side a stimulus is applied to; stated wherever it matters |
| No synapse threshold in the simulation | every rate in the paper | a threshold of 5 moves MN9 by about a third, which is why it is not used |
