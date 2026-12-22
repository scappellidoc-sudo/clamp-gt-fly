# Parameters of the model, with their provenance

Generated from `params.yaml` by `experiments/params_table.py`; every entry that can be
checked against the code is checked on each run, and `tests/test_params.py` runs that check
in CI, together with a completeness check that no numeric constant of the live app is missing here.

**Status of a value**

- **published** — measured or fitted in a cited paper, used as published
- **derived** — computed from published values or from our own tables, no freedom left
- **calibrated** — fitted by us on a cited data point, so agreement with that point is not independent evidence
- **assumed** — chosen by us, no published fit; to be swept, not trusted

Of the 45 parameters below: 14 published, 4 derived, 4 calibrated, 23 assumed.

## Network model (M3)

Taken unchanged from Shiu et al. 2024 (Nature, PMID 39358519), whose own values were fitted there on hemibrain data. Our engine reproduces that model spike for spike (E1, E3).

| Parameter | Value | Status | Swept over | Provenance | Where |
| --- | --- | --- | --- | --- | --- |
| dt | 0.1 ms | published | — | Shiu et al. 2024 (Brian2 default) | `flystate/engine.py` |
| v_0 | -52.0 mV | published | — | Shiu et al. 2024 | `flystate/engine.py` |
| v_rst | -52.0 mV | published | — | Shiu et al. 2024 | `flystate/engine.py` |
| v_th | -45.0 mV | published | — | Shiu et al. 2024 | `flystate/engine.py` |
| t_mbr | 20.0 ms | published | — | Shiu et al. 2024 (membrane time constant) | `flystate/engine.py` |
| tau | 5.0 ms | published | — | Shiu et al. 2024 (synaptic time constant) | `flystate/engine.py` |
| t_rfc | 2.2 ms | published | — | Shiu et al. 2024 (refractory period) | `flystate/engine.py` |
| t_dly | 1.8 ms | published | — | Shiu et al. 2024 (synaptic delay) | `flystate/engine.py` |
| w_syn | 0.275 mV per synapse | published | ±20% (E3, X1, X1m) | Shiu et al. 2024. The critical parameter of the whole platform: ±20% moves MN9 at 100 Hz from 49 to 16 Hz (E3), so effects are reported relative to control, never as absolute rates. | `flystate/engine.py` |
| synapse-count threshold | none synapses | published | — | Shiu et al. 2024 use every connection of the table; 82% of the 15,091,983 connections of FAFB v783 have fewer than 5 synapses, so a threshold of 5 would be another model and would void every calibration. A threshold of 5 is our convention for descriptive partner counts only (Simone's choice, 2026-12-21). | `flystate/data.py` |
| f_poi | 250.0 × w_syn | published | — | Shiu et al. 2024 (weight of the Poisson stimulus) | `flystate/engine.py` |

## Stimulus and readout protocol

| Parameter | Value | Status | Swept over | Provenance | Where |
| --- | --- | --- | --- | --- | --- |
| soft stimulus weight | 0.25 mV per event | derived | 0.25 to 8 mV plus Shiu's standard (C1) | C1, by a rule fixed before the data: the largest weight at which the effects of inhibition no longer depend on the weight. Shiu's standard stimulus fires the GRNs at every Poisson event and so cannot be inhibited, which makes it unusable for state experiments. | `configs/*.yaml` |
| pre-stimulus | 200 ms | assumed | — | Protocol v0.3; shown to be neutral (E3, p 0.26-0.87). |  |
| readout window | 1000 ms | assumed | — | Protocol v0.3; 1.2 s trials with the last 1000 ms read from B0m onwards. |  |
| trials per condition | 30 trials | derived | — | E3: 30 trials detect a 4 Hz difference on MN9 (alpha 0.05, power 80%); 18-23 would be needed for 5 Hz. |  |
| PER threshold on MN9 | 20 Hz | assumed | — | Chosen by us. The map from MN9 rate to PER probability is not calibrated: this is the readout gap of the model. |  |
| half-maximum reference (S50) | 36.2 Hz | derived | — | Half of the control maximum of the fed curve (B0m); used to read S50 off every curve. | `app/clamp_live/index.html` |
| background activity | 200 Hz × 1 mV | assumed | — | E10: gives a median of about 3 Hz and 72% of neurons active. Not calibrated on recordings; used only in the exploratory sweep. |  |

## State-to-neuron coupling (coupling.yaml)

Hill functions h = x^n / (K^n + x^n). No K or n here is a published fit; they set where a curve bends, and the direction of each effect, not its size, is what the literature gives.

| Parameter | Value | Status | Swept over | Provenance | Where |
| --- | --- | --- | --- | --- | --- |
| DH44 glucose | K 7.0 mM, n 2, w 1.0, rmax 50 Hz | assumed | — | Dus et al. 2015: DH44 PI neurons are excited by glucose. K is the midpoint of the published curve, not a fit. | `coupling.yaml` |
| DH44 trehalose | K 20.0 mM, n 2, w 0.5 | assumed | — | Carried over from the v0.3 notebooks. | `coupling.yaml` |
| CN glucose | K 4.0 mM, n 2, w 1.0, rmax 50 Hz | assumed | — | Oh et al. 2019: CN respond to glucose over 1-20 mM via Glut1, Hex-C and KATP. Restricted to the sensor pair after L4 and McKim et al. 2026. | `coupling.yaml` |
| fructose (F) | K 10.0 mM, n 2, w 1.0, rmax 50 Hz, on the 4 Gr43a candidates | assumed | to sweep: K 5 to 25 mM (Miyamoto et al. 2012) | Rule Gr43a_fructose_sensor, added 2026-12-22 on Simone's go. The cells are a probable identification (ids/fafb783_gr43a.csv): FlyWire CRZ01,CRZ02, corazonin+, not the six l-NSC-CRZ. K = 10 mM is ours, between the modest response at 5 mM and the strong one at 25 and 100, nothing at 1 (Miyamoto et al. 2012, doi:10.1016/j.cell.2012.10.024; Fujii et al. 2015, doi:10.1016/j.cub.2014.12.058). n, w and rmax are assumptions. Until 2026-12-21 no rule read F. | `coupling.yaml` |
| Hugin glucose | K 7.0 mM, n 2, w 1.0, rmax 50 Hz | assumed | — | Carried over from the v0.3 notebooks; no dose-response curve cited. | `coupling.yaml` |
| IPC glucose (disabled) | K 7.5 mM, n 2 | assumed | — | Adult IPC glucose sensing via KATP (Nassel reviews); K is the adult glucose band 5-10 mM. Rule disabled: I1 shows the IPC have no synaptic effect, so layer C must be humoral. | `coupling.yaml` |
| X1 sweet GRN gain | gmax 0.5, K 0.3, n 4 | assumed | h from 0 to 1 in 5 steps (X1, X1b, X1m) | Inagaki et al. 2014 and Marella et al. 2012 give the direction (dopamine raises the PER to sugar) but not gmax or K. Defines the X1 experiment, not the calibrated model. | `coupling.yaml` |
| X1 bitter GRN gain | gmax -0.5, K 0.7, n 4 | assumed | — | Inagaki et al. 2014: starvation lowers bitter sensitivity after about 24 h. Simplified here as a reduced gain of the bitter GRNs; superseded in the live model by the GABA brake. | `coupling.yaml` |
| X1 satiety sensors | rmax 50 Hz, K 0.5, n 2 | assumed | — | Defines the synaptic route tested in X1, which carries nothing to the PER. Not a model of hormone action. | `coupling.yaml` |

## Live model, state and hormones (app/clamp_live)

These rules are not in coupling.yaml: they live in the app's own code. Three of them are calibrated on a single data point each, which is stated in the source column.

| Parameter | Value | Status | Swept over | Provenance | Where |
| --- | --- | --- | --- | --- | --- |
| fasting law | 0 h (G 1, DILP 1, AKH 1); 6 h (0.8, 0.5, 1.5); 24 h (0.6, 0.25, 4), log-linear between | assumed | — | Our own assumption, from the earlier presets. The clinical state is a layer of its own, outside the haemolymph. | `app/clamp_live/index.html` |
| IPC glucose sensitivity | S = 5·G²/(G²+4) Hz | assumed | — | Assumed Hill sensitivity of insulin secretion to glucose; 5 Hz at baseline glucose. | `app/clamp_live/index.html` |
| Gr43a fructose sensor (app) | K 10 mM, n 2, rmax 50 Hz | assumed | — | The app's copy of the rule Gr43a_fructose_sensor of coupling.yaml, shown as a readout: the four cells are a probable identification and sit outside the 639 neurons of this subcircuit, so the slider drives nothing in the app. K between the modest fructose response at 5 mM and the strong one at 25 (Miyamoto et al. 2012, Fujii et al. 2015); n and rmax are assumptions. | `app/clamp_live/index.html` |
| InR feedback exponent (IFB) | 1 | assumed | — | InR is expressed in every neurosecretory class (McKim et al. 2026, Fig. 9), so the IPC are braked by total DILP; the exponent is ours and leaves the fly unchanged without infusion. | `app/clamp_live/index.html` |
| hunger dopamine drive (CB4202) | 1 + 28·h Hz, firing 1 to 25 Hz | published | — | Marella et al. 2012: TH-VUM fires tonically at about 1 Hz fed and 25 Hz after 24 h of deprivation. The neuron's identity is a candidate, not an identification (V1, V3). | `app/clamp_live/index.html` |
| dopamine gain on sweet GRNs | 0.36·h | calibrated | g 0 to 4 (M1c), 12 values of g_s (M2) | L2: of the 7.5× starvation shift of Arntsen et al. 2026, about half on a log scale is left to dopamine once the insulin brake is released, which the M2 table turns into g ≈ 0.36 at full signal. | `app/clamp_live/index.html` |
| insulin brake on sweet GRNs | 0.4 · lowIns(DILP) | calibrated | — | L2, Arntsen et al. 2026: blocking InR in fed flies makes them 2.8× more sensitive, i.e. ln 2.8 / ln 7.5 ≈ 0.5 of the starvation shift. More insulin than normal does not lower the PER further, so the satiety side is flat. | `app/clamp_live/index.html` |
| GABA brake at full AKH (GBMAX) | 1 | calibrated | gb 0, 1, 2, 4 (M2c, M2d); 0 to 10 (M1c) | M2d: with the sugar gain on and Inagaki's own protocol (sugar matched to each state) gb = 1 gives 1.62× against the 1.61× target of Inagaki et al. 2014. The earlier value of 4 came from M1c, calibrated with the sugar gain off. The agreement with the bitter target is therefore a fit, not evidence. | `app/clamp_live/index.html` |
| low-insulin signal | clip(−ln(DILP)/ln 4, 0, 1) | assumed | — | Our own scale: 0 at baseline DILP, 1 at a quarter of it or less. | `app/clamp_live/index.html` |
| trehalose law | T = 0.7·G·√DILP + 0.3·AKH·e^(−h/12); alpha 0.3, c 0.5, tauR 12 h | assumed | — | T1: AKH raises haemolymph sugars by mobilising fat-body glycogen, which runs out within about a day. c = 0.5 is set so that IPC ablation gives T 0.84, about the −15% of Broughton et al. 2005; alpha and tauR are not measured. | `app/clamp_live/index.html` |
| chronic sugar diet | dv up to 2.6 mV at 7 days mV | calibrated | dv 1 to 4 mV (M2b) | M2b with L2: the presynaptic GRN calcium of May et al. 2019 (0.79 at 3 days, 0.69 at 7) corresponds to dv ≈ 1.7 and ≈ 2.6 mV. | `app/clamp_live/index.html` |
| low-energy hypothesis (H-energy) | weights × (1 − 0.2·clip((1 − G − T)/0.5)) | assumed | weights × 0.9 and × 0.8 (M2b) | Our own option: trehalose shortage weakens every synapse. Not calibrated; off by default. |  |
| lambda transfer table | GRN target Hz to Poisson lambda, 800 to 9000 Hz | derived | — | C1: measured input-output curve of the sweet and bitter GRNs at 0.25 mV per event (benchmarks/calib/transfer.csv). Lets a stimulus be commanded in GRN Hz, as Shiu defines it. | `app/clamp_live/index.html` |
| hunger-neuron firing scale | 1 Hz to 25 Hz maps to h 0 to 1 | published | — | Marella et al. 2012: TH-VUM fires at about 1 Hz fed and 25 Hz after 24 h. Used to read the gain off the neuron's own measured rate (the optional switch), which agrees with the proxy h (V2). | `app/clamp_live/index.html` |
| haemolymph DILP filter | 1 s | assumed | — | M3: the haemolymph insulin follows the IPC rate with a first-order filter; the time constant is ours, chosen so the live state settles within a few seconds of a slider move. | `app/clamp_live/index.html` |
| trials per point in the live app | 4 trials | assumed | 8 per point when checking against the whole brain (V2) | Chosen for interactivity; the whole-brain sweeps use 30. Points near threshold are therefore noisy in the app, which is why the calibration points are read off the sweeps, not the app. | `app/clamp_live/index.html` |

## Concentration to GRN frequency bridge

Every comparison with data expressed in concentration passes through this one exponent, which is the largest single assumption of the quantitative part of the model.

| Parameter | Value | Status | Swept over | Provenance | Where |
| --- | --- | --- | --- | --- | --- |
| frequency-concentration exponent | 0.305 | assumed | — | L2: obtained by matching the shape of two psychometric curves (PER over about 1.5 decades of concentration in Arntsen et al. 2026; MN9 from 10% to 90% between about 42 and 120 Hz of GRN in B0m), not measured. A shift F in concentration is worth F^0.305 in frequency: starvation 7.5× → 1.85×, Inagaki 4.6× → 1.59×, bitter 4.8× → 1.61×. The rounded form 0.3 is used in prose; code and targets use 0.305 (7.5^0.305 = 1.849, 4.6^0.305 = 1.593, 4.8^0.305 = 1.614, all as stated above), so 0.3 is a rounding and not a second value. To be replaced with measured GRN dose-response curves. | `app/clamp_live/index.html` |
| fed reference sensitivity | 638 mM sucrose | published | — | Arntsen et al. 2026, Fig. 2A: S50 of fed wild-type females, read from the figure (±3 percentage points on the bars). Anchors the mM scale shown in the app. | `app/clamp_live/index.html` |
