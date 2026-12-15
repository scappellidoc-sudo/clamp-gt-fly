# X2, step 0: feasibility (11 December 2026)

Question: can the "peptidergic" version of the hypothesis be tested with the data we have? Three checks: what the literature says about the mechanism, what is in the connectome, and how much activity of the peptide producers comes from the network.

## 1. Literature: the mechanism is different from how I had described it

From the full text of Inagaki, Panse and Anderson 2014 ([doi:10.1016/j.neuron.2014.09.032](https://doi.org/10.1016/j.neuron.2014.09.032), via PubMed Central):

| Effect of hunger | When | Chain |
| --- | --- | --- |
| More response to sugar | mostly within the first 6 hours | dNPF neurons → dopamine → DopEcR receptor on the sugar GRNs (Gr5a) |
| Less response to bitter | only after about 24 hours | AKH from the corpora cardiaca (outside the brain, analogous to glucagon) → sNPF from the 11-12 lateral neurosecretory cells (LNC) → sNPFR receptor on GABAergic neurons → inhibition of the bitter GRNs |

The sNPFR receptor on the bitter GRNs is not needed: removing or increasing it there changes nothing. It is needed in the GABAergic neurons instead, so the effect on bitter is indirect.

**Correction.** In earlier messages and files I had attributed the increase in the response to sugar to sNPF and the reduction of bitter to tachykinin. That was wrong: sNPF acts on bitter (through GABA neurons) and tachykinin is not involved. I corrected `coupling.yaml` and the illustrated page. The results of X1 do not change: arm C imposed the right direction for both modalities, but for bitter with a simplified mechanism (gain of the GRN instead of the GABA neurons).

## 2. Connectome (FlyWire v783 with the annotations of Schlegel et al. 2024)

- **Sugar GRNs receive almost no dopaminergic synapses:** 0.3% of their input, about 20 synapses, mostly from one pair of CB0573 neurons. Dopamine therefore acts on the sugar GRNs outside the synapses, as expected for DopEcR.
- **Bitter GRNs receive 72% of their input from GABAergic neurons.** Three pairs dominate: CB0159 (1,098 synapses), CB0860 (451) and CB0211 (185). They are the natural candidates as sNPF targets, and their effect on the bitter GRNs is in the connectome.
- **The producer cells do not touch these targets with synapses.** The 6 CRZ cells of the pars lateralis (which in the literature co-express CRZ and sNPF), the 14 unidentified lNSC and the 2 NPFL1-I neurons have no synapses on the GABA neurons of the bitter GRNs, nor on the dopaminergic neurons of the sugar GRNs. The link, if there is one, is paracrine.

## 3. Simulation: how much activity comes from the network

5 trials of 1 s per condition, NumPy engine, FAFB v783.

| Group | Neurons | Driven directly | Satiety only | Bitter 100 Hz | Sugar 100 Hz |
| --- | --- | --- | --- | --- | --- |
| CRZ LNC (sNPF) | 6 | 6 | 39.8 Hz | 0 | 0 |
| IPC | 18 | 18 | 41.1 | 0 | 0 |
| DH44 | 6 | 6 | 40.3 | 0 | 0 |
| Hugin-RG | 4 | 4 | 39.4 | 0 | 0 |
| unidentified lNSC | 14 | 0 | 0 | 0 | 0 |
| NPFL1-I | 2 | 0 | 0 | 0 | 0 |
| other neurosecretory cells | 28 | 0 | 0 | 0 | 0 |
| DA onto the sugar GRNs (CB0573) | 2 | 0 | 0 | 0 | 51.9 |
| GABA onto the bitter GRNs (CB0159, CB0860, CB0211) | 6 | 0 | 0 | 47.5 | 0 |

- **Nothing comes from the network.** With the satiety sensors switched on at about 40 Hz only the 34 directly driven neurons are active: no other neuron of the brain goes above zero. In the Shiu model, which is silent without input, the activity of the peptide producers is exactly the one we impose.
- **The targets, on the other hand, are active, and in the right way.** The GABA neurons that brake the bitter GRNs switch on with the bitter stimulus itself (47.5 Hz): there is a feedback-inhibition loop in the connectome. The dopaminergic CB0573 neurons switch on with sugar (51.9 Hz).

## 4. Coverage of the receptor map

For the receptors that matter for the PER the literature already gives the level needed: DopEcR on the sugar GRNs, sNPFR on the GABAergic neurons. Three gaps remain, which transcriptomic atlases are unlikely to fill at the level of single cell types:
1. which GABAergic neurons carry sNPFR (hypothesis: those presynaptic to the bitter GRNs);
2. where AKH acts upstream of the LNCs;
3. which source of dopamine acts on the sugar GRNs (CB0573 is a candidate, not a certainty).

For this reason I did not download the atlases: they are not needed for the version of X2 below.

## Conclusion: X2 must be scaled down and becomes more precise

- **Phase 1 "from the network to the peptides" carries no information in the current model:** the activity of the producers is the one we impose. Pretending otherwise would be circular.
- **A non-trivial test remains:** impose the peptide levels (as today) but let sNPF act on the GABA neurons of the connectome instead of directly on the bitter GRNs. The question becomes: does increasing the gain of 6 specific GABA neurons, which switch on only with bitter, reproduce the loss of bitter sensitivity? With the shuffled-target control (as many GABA neurons at random) and the lesion (no sNPFR in the GABA neurons).
- **The "sensors → peptides" part requires a brain with background activity,** or a physiological model of the sensors (module M1). It is a later step.
