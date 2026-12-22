# Which corazonin neurons are the glucose sensors of Oh et al. 2019?

All six FlyWire neurons annotated `cell_type == CRZ` carry `confidence = check` in
`ids/fafb783_core_high.csv`, with the note "CN candidate; verify Oh 2019 pair". This is that
verification, as far as the connectome can take it. Source: FAFB v783 connectivity and the
Schlegel et al. 2024 annotation table. No simulation.

## What Oh et al. 2019 give as criteria

Oh Y et al., *A glucose-sensing neuron pair regulates insulin and glucagon in Drosophila*,
Nature 574(7779):559-564, 2019, doi:10.1038/s41586-019-1675-4 (PMC6857815). The CN pair is one
cell per hemisphere with a dorsolateral soma; it co-expresses corazonin and sNPF, which is said
to separate it from the other corazonin cells; its axon bifurcates, one branch ascending to the
pars intercerebralis to contact the insulin-producing cells, the other descending through the
subesophageal zone to the corpora cardiaca. Oh also report that CN and DH44 are not functionally
coupled. Two cautions for anyone citing it: Oh work on adult males and FAFB is a female brain,
and their measurements are calcium imaging in isolated brains, not firing rates, so Oh give no
firing-rate curve.

## Three of Oh's criteria cannot separate the six cells here

**Co-expression of corazonin and sNPF does not discriminate.** All six carry
`known_nt = "corazonin, sNPF"`. That field is a class-level annotation rather than a per-cell
measurement, so it neither confirms nor refutes the molecular criterion; it simply cannot be
used to split them.

**The descending branch to the corpora cardiaca does not discriminate.** All six are annotated
`nerve = NCC`, the nervi corporis cardiaci, and `flow = efferent`. All six leave the brain by
that route, so a truncated descending axon is not a property of a subset.

**Contact with the insulin-producing cells cannot be tested.** No CRZ neuron has a single
synapse with any of the 18 IPCs of our table, in either direction. If the CN influence on the
IPCs is neurohaemal or paracrine, as the NCC annotation and the peptidergic identity suggest,
it would not appear in a synapse table at all. This is evidence about the method, not against
the identification, and it is a second reason to treat the IPC firing rate as a proxy (issue #15).

Consistent with Oh: no CRZ neuron contacts any DH44 neuron either, in either direction.

## What does separate them, on two independent features

| root_id | side | inputs | outputs | to DNg27 | from CB4246 | from ascending | to IPC |
|---|---|---|---|---|---|---|---|
| 720575940609268316 | left | 836 | 4 | 0 | 2 | 365 | 0 |
| 720575940620332141 | right | 398 | 18 | 0 | 0 | 185 | 0 |
| 720575940642666440 | right | 152 | 42 | 11 | 56 | 30 | 0 |
| 720575940614254534 | left | 129 | 52 | 16 | 61 | 13 | 0 |
| 720575940619845552 | right | 120 | 46 | 21 | 52 | 17 | 0 |
| 720575940610895474 | left | 135 | 64 | 29 | 55 | 12 | 0 |

**Output side.** Four cells send 11 to 29 synapses to DNg27; two send none. That is McKim et al.
2026's criterion (doi:10.7554/eLife.102684), and it splits the six cleanly, leaving one cell per
hemisphere: 720575940609268316 (left) and 720575940620332141 (right).

**Input side, which is independent of the above.** The same two cells have almost disjoint input
partners from the other four. The four are driven by the sensory pair CB4246 (25 to 31 synapses
each) with DNg27 feeding back (6 to 11). The two are driven by ascending neurons
(AN_multi_32, AN_GNG_SAD_28, AN_multi_92, AN_multi_76) and receive far more input overall, 836
and 398 against 120 to 152. Only 0 to 4 synapses pass between CRZ cells, so the two groups are
not talking to each other either.

The two also make very few output synapses inside the brain, 4 and 18 against 42 to 64. For a
cell whose principal target is outside the imaged volume that is what one expects, though it does
not distinguish them from the other four, which are equally efferent.

## What this establishes, and what it does not

The six corazonin cells are **not one homogeneous class**: they fall into two groups of near
disjoint partners, on inputs and outputs independently, one group being a pair with one cell per
hemisphere. Treating all six as a single role, driving them together and reading their mean, is
therefore a simplification that our own data contradict. This is the same phenomenon Endres et
al. 2026 describe for the NPF cell types, found here in our own dataset, and it is direct support
for the statement drafted in issue #16.

**It does not establish that the pair is Oh's CN pair.** The identification rests on McKim's
DNg27 criterion and on the partner split, not on any criterion Oh themselves give, since all
three of those are untestable or non-discriminating here. The `check` flag in
`ids/fafb783_core_high.csv` should stay. What would settle it is the morphology: fetching the six
skeletons and looking for the ascending branch into the pars intercerebralis, which is the one
Oh criterion that a reconstruction could still show.

Reproduce with `experiments/crz_subgroups.py`; this file adds the input side and the IPC and DH44
tests.

## Addendum: the morphology, and why Oh's fourth criterion fails too

All six skeletons were pulled from the Zenodo supplement of Schlegel et al. 2024
(10.5281/zenodo.10877326) and measured. `benchmarks/crz_morphology.csv` holds the table.

| root_id | group | nodes | cable µm | branch points | min dist to IPC soma | cable within 30 µm | bp within 30 µm | % of own cable near | % of own bp near |
|---|---|---|---|---|---|---|---|---|---|
| 720575940609268316 | pair | 9570 | 6420.8 | 1470 | 17.7 µm | 112.6 | 18 | 1.75 | 1.22 |
| 720575940620332141 | pair | 5843 | 3501.1 | 747 | 21.7 µm | 58.2 | 11 | 1.66 | 1.47 |
| 720575940610895474 | four | 2831 | 1513.7 | 259 | 18.0 µm | 53.8 | 3 | 3.56 | 1.16 |
| 720575940614254534 | four | 2867 | 1531.3 | 263 | 19.6 µm | 48.6 | 0 | 3.17 | 0.00 |
| 720575940642666440 | four | 2789 | 1521.4 | 252 | 23.1 µm | 33.1 | 1 | 2.18 | 0.40 |
| 720575940619845552 | four | 2571 | 1422.2 | 220 | 22.3 µm | 42.1 | 1 | 2.96 | 0.45 |

### The ascending branch does not separate them either

The one criterion of Oh et al. still live was the ascending branch arborising in the pars
intercerebralis, as opposed to a fibre merely passing through on its way out by the nervi
corporis cardiaci. It does not separate these cells.

All six come within 18 to 23 µm of an IPC soma, so all six pass close by. The pair has more
absolute cable and more branch points near the IPCs, 112.6 and 58.2 µm against 33.1 to 53.8,
but it also has two to four times more cable everywhere. **As a fraction of each neuron's own
arbor the comparison runs the other way**: the pair has 1.7% of its cable within 30 µm of an
IPC soma, the four have 2.2% to 3.6%. On branch points the fractions overlap, 1.2% and 1.5% for
the pair against 0% to 1.2% for the four.

A first attempt used a box around the IPC somata instead. It is recorded here because the result
looked clean and was not: at 15 µm of padding the pair had 5 and 1 branch points inside and the
four had none, which reads as a textbook confirmation, but at 10 µm of padding no corazonin
neuron has a single node inside the box, and at 20 µm all but one of the four have branch points
inside as well. The separation existed only at the one padding value that was tried first. The
distance-based measure above is reported instead because it needs no such choice.

A box around somata is in any case the wrong region: IPC somata sit in the cortex, and the
arbors they make are elsewhere. Testing Oh's criterion properly needs either the IPC skeletons,
so that proximity can be measured to their arbors rather than their cell bodies, or registration
to JRC2018F and a neuropil mesh. Neither is done here.

### What the morphology does show

The pair is a much larger neuron than the four, and this is the third feature to separate the
same two groups, after the DNg27 output and the input split:

- cable: 6421 and 3501 µm for the pair, 1422 to 1531 µm for the four, with no overlap
- branch points: 1470 and 747 for the pair, 220 to 263 for the four, with no overlap

Caveat: skeleton size partly reflects how completely a neuron was reconstructed, so this is
weaker evidence than the partner split, which does not depend on completeness in the same way.

### Standing conclusion

Four of Oh et al. 2019's criteria have now been tried and none of them discriminates in FlyWire:
the corazonin and sNPF co-expression, the efferent projection by the NCC, the contact with the
insulin-producing cells, and the ascending arborisation. The two-group split is firm and now
rests on three independent features, but the identification of the pair as Oh's CN pair still
rests entirely on McKim's criterion and on our own reading of it. The `check` flag stays.

## Why all four criteria fail: they describe the class, not the pair

The bibliography thread found the explanation, from Kapan N, Lushchak OV, Luo J, Nässel DR,
*Cell Mol Life Sci* 69(23):4051-66, 2012, doi:10.1007/s00018-012-1097-z, and the review of
Nässel and colleagues, *Frontiers in Physiology* 4:252, 2013, doi:10.3389/fphys.2013.00252
(PMC3775311). Those two papers were read by that thread, not here.

The cells Oh et al. call CN belong to a group described before them: the DLP, dorsal lateral
peptidergic neurons, part of the lateral neurosecretory cells. **As a group**, and not as a
subset of it, the DLP co-express sNPF and corazonin, and their axons project to the dendritic
region of the insulin-producing cells in the pars intercerebralis, as well as to the
tritocerebrum and the corpora cardiaca.

So the molecular and morphological criteria of Oh et al. are properties of the whole class. They
could not have separated a pair out of it, and the four negative results above were predictable
rather than surprising. Oh's pair is defined by an intersection of genetic drivers — by what a
line happens to label — and not by any anatomical or molecular trait that a connectome carries.

That also explains the specific failure of the measurement attempted here: the literature says
the projection is to the *dendritic region* of the IPCs, and the distances measured above were
to IPC somata, which lie in the cortex. The region was wrong, independently of the result.

**Consequence for the paper.** The pair cannot be identified as Oh's CN pair from FlyWire by any
route we have found, and probably not by any route at all, because the defining criterion is not
of a kind that a connectome records. The two-group split is firm, on three independent features.
The identification is not. The `check` flag should be read as "not resolvable from connectivity
and morphology alone": settling it needs a registration onto a common template, so that a Gal4
intersection can be put against the volume. That is routine rather than remote, since FlyLight
images and FlyWire skeletons can be brought into the same space, but it is not something the
connectome answers by itself.

## An open question: fructose

From the bibliography thread, which read the papers. Miyamoto et al., *Cell* 151(5):1113-1125,
2012, doi:10.1016/j.cell.2012.10.024 (PMC3509419), report that Gr43a-Gal4 labels two to four
neurons per hemisphere, about six in the brain in all, in the **posterior superior lateral
protocerebrum**. They never mention corazonin, and never mention the pars lateralis. The
description of these as "four pairs in the region of the lateral neurosecretory cells" is a
later paraphrase and not what the authors state.

An earlier draft of this file took that paraphrase at face value and proposed the fourteen
FlyWire cells typed `lNSC_unknown` as the candidates. That proposal is withdrawn: the region the
authors give is not the region of the lateral neurosecretory cells, so the suggestion had
position in the graph going for it and nothing in the stated anatomy. The FlyWire facts behind
it stand on their own and are worth recording: the lateral neurosecretory cells comprise the
6 CRZ, 8 ITP, 5 to 6 DH31 and 14 cells typed only `lNSC_unknown`, in exactly seven left-right
pairs, all endocrine, all efferent by the NCC, none with a recorded transmitter; and those
fourteen have zero synapses with the corazonin cells and zero with the IPCs, in either
direction, which is the same neurohaemal picture found throughout this group.

There is no Gr43a annotation anywhere in the Schlegel et al. 2024 table, and no paper has been
found that counts the DLP and the Gr43a cells together or says whether they overlap. The only
link between fructose sensing and corazonin remains the conditional statement in the abstract of
Miyamoto and Amrein, *Fly* 8(1):19-25, 2014, doi:10.4161/fly.27241, whose full text PubMed
Central does not distribute. So the question stays open, and our corazonin role should carry a
note that it may or may not also be a fructose sensor.

## Fructose is not negligible after a meal

Separately, and more consequential for the model than the identity question. Oh et al. set
fructose aside on the grounds that haemolymph fructose is below 2 mM. That is the fasted value.
Miyamoto et al. measure 5.8 to 19.2 mM after a meal, against a response threshold between 1 and
5 mM. So fructose crosses its threshold in the fed state, and dismissing it on the fasted figure
is not safe. Raised with the model thread.
