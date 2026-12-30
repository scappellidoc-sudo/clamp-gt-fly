# Milestone 0: B0 hardened

Sweep of 8 December 2026 on GitHub Actions ([run 48122317598](https://github.com/scappellidoc-sudo/clamp-gt-fly/actions/runs/48122317598), config `configs/t0_hardening.yaml`): 7 variants x 6 intensities x 30 trials, plus 6 x 30 trials with Shiu's original Brian2 code. 1,440 trials in total, FAFB v783.

## What it says

1. **The engine is equivalent to Brian2.** On MN9 there is no significant difference at any intensity (8 comparisons carry a test, the lowest p = 0.05 on right MN9 at 100 Hz: 60.6 versus 63.3 Hz, expected by chance over 8 tests; at 0 and 10 Hz MN9 is silent in both simulators, so the grid of 6 intensities × 2 sides yields 8 tests, not 12). Over the whole brain the rate correlation is 0.9995-0.9998 between 50 and 200 Hz, with the same active neurons (395 versus 395 at 100 Hz).
2. **30 trials are enough.** With n = 30 per group a difference of about 4 Hz on MN9 is detectable (alpha 0.05, power 80%). Detecting 5 Hz takes 18-23.
3. **The 200 ms pre-stimulus introduces no artefact.** With the state off the curve matches the base at every intensity (p from 0.16 to 0.87).
4. **The synaptic weight is the critical parameter.** With w_syn −20%, MN9 at 100 Hz drops from 49 to 16 Hz, and at 50 Hz it goes silent. With +20%, at 50 Hz it rises from 10 to 34 Hz. The weight shifts the threshold of the reflex arc. So only relative effects (state versus control, at equal weight) should be read, not absolute values, and a state effect as large as a 20% gain change cannot be told apart from a calibration error.
5. **The useful range is 50-100 Hz of input.** Below 25 Hz MN9 is silent, at 200 Hz it is close to the ceiling. That is where state effects should be looked for.
6. **Shiu's list and the two sides are not equivalent.**
    - The 20 GRNs in Shiu's list are all on the left and, in the current FlyWire annotations, only 11 are `sugar` or `sugar/low_salt` (4 `putative_attractive`, 5 `high_salt/heavy_metal`).
    - The 33 annotated sweet GRNs on the left give a larger response than Shiu's list at 50 Hz (22 / 36 Hz versus 10 / 13 Hz).
    - **The 24 annotated sweet GRNs on the right barely activate MN9**, not even at 200 Hz (4.6 / 2.4 Hz). In the graph they have on average 125 output synapses per neuron against 265 on the left: probably a less complete reconstruction of the right side, to be checked.
    - Stimulating both sides together gives a non-monotonic curve (at 100 Hz MN9 is lower than with the left side alone), so the right side recruits inhibition.

## Check of the right side in FAFB

Output synapses per neuron (median), left / right, from the FlyWire annotations and the v783 graph:

| Class | Neurons L / R | Output synapses L / R |
| --- | --- | --- |
| Sweet GRNs | 20 / 12 | 250 / 169 |
| Sweet / low-salt GRNs | 13 / 12 | 170 / 60 |
| Bitter GRNs | 21 / 21 | 158 / 86 |
| Water GRNs | 15 / 15 | 204 / 48 |
| taste peg | 37 / 36 | 149 / 74 |
| olfactory (all) | 1,118 / 1,134 | 122 / 121 |
| mechanosensory (all) | 1,367 / 1,300 | 51 / 54 |
| hygrosensory (all) | 39 / 35 | 333 / 299 |

The deficit affects all gustatory classes of the right labial nerve, and no other sensory modality. Three-synapse paths to MN9 exist on both sides with comparable weight; the right side does not bring the first interneurons to threshold. Most likely interpretation: incomplete reconstruction of the right gustatory axons in FAFB, not a biological asymmetry.

## Check on BANC v888

Metadata and edgelist from the Dataverse deposit (doi:10.7910/DVN/7WTH1N), analysed in GitHub Actions with `experiments/banc_side_check.py`. Medians per neuron, left / right:

| Labellar neurons (BANC) | n L / R | proofread L / R | cable (µm) L / R | output synapses L / R |
| --- | --- | --- | --- | --- |
| Taste bristle GRNs | 111 / 121 | 86% / 99% | 155 / 293 | 24 / 129 |
| Taste peg GRNs | 31 / 30 | 100% / 97% | 160 / 220 | 37 / 74 |
| Taste peg mechanosensory neurons | 40 / 37 | 90% / 100% | 197 / 334 | 35 / 131 |

In type LB3b, sugar-like in FAFB, the BANC neurons are 20 / 40 with 17 / 123 output synapses. Leg GRNs are instead symmetric (front leg 105 / 88, middle 128 / 128, hind 83 / 89), and so are the other modalities.

**Conclusion.** In both brains the labellar neurons of one side only are incompletely reconstructed. In BANC the truncated side is the left, with halved cable and both gustatory and tactile neurons affected; in FAFB it is the right. A deficit that switches side from one animal to the other and affects only the labial nerve is a limit of the reconstruction of that region, not biology. The good side is the left in FAFB and the right in BANC.

## Consequences for the next steps

- The reference stays Shiu's list, to compare with the paper. For the state experiments it is better to use the annotated GRNs of the left side, the more complete ones, and to say so.
- State curves should be run at 50 and 100 Hz, with 30 trials, reporting the difference from control and not the absolute value.
- State experiments on FAFB use the left-side GRNs; on BANC the right-side ones. This must be stated in the methods as a limit of the data.

## Full tables

Generated by `experiments/report_t0.py`. Each curve cell: left MN9 / right MN9, Hz, mean ± standard deviation. Per-trial and per-neuron data in the run artifacts; summary in `t0_summary.csv`.

30 trials per condition, trials of 1000 ms. MN9 rate in Hz, mean ± standard deviation.

### Curves per variant

| Variant | 0 Hz | 10 Hz | 25 Hz | 50 Hz | 100 Hz | 200 Hz |
| --- | --- | --- | --- | --- | --- | --- |
| base | 0.0 ± 0.0 / 0.0 ± 0.0 | 0.0 ± 0.0 / 0.0 ± 0.0 | 0.1 ± 0.4 / 0.1 ± 0.3 | 10.4 ± 4.9 / 12.7 ± 6.0 | 48.8 ± 5.3 / 60.6 ± 4.6 | 63.1 ± 5.4 / 88.8 ± 4.2 |
| w080 | 0.0 ± 0.0 / 0.0 ± 0.0 | 0.0 ± 0.0 / 0.0 ± 0.0 | 0.0 ± 0.0 / 0.0 ± 0.0 | 0.0 ± 0.2 / 0.0 ± 0.0 | 16.1 ± 4.6 / 20.8 ± 5.5 | 53.4 ± 4.0 / 77.6 ± 4.3 |
| w120 | 0.0 ± 0.0 / 0.0 ± 0.0 | 0.0 ± 0.0 / 0.0 ± 0.0 | 1.8 ± 2.2 / 2.5 ± 3.0 | 34.4 ± 3.3 / 41.9 ± 4.2 | 53.6 ± 4.5 / 71.4 ± 5.6 | 66.8 ± 6.0 / 96.9 ± 6.4 |
| tpre200 | 0.0 ± 0.0 / 0.0 ± 0.0 | 0.0 ± 0.0 / 0.0 ± 0.0 | 0.0 ± 0.0 / 0.0 ± 0.0 | 9.9 ± 4.3 / 12.5 ± 5.4 | 47.4 ± 5.5 / 61.8 ± 5.0 | 61.6 ± 5.2 / 89.1 ± 5.6 |
| annot_left | 0.0 ± 0.0 / 0.0 ± 0.0 | 0.0 ± 0.0 / 0.0 ± 0.0 | 0.2 ± 0.6 / 0.4 ± 0.9 | 22.1 ± 3.9 / 35.9 ± 5.0 | 49.2 ± 5.2 / 74.7 ± 4.7 | 58.5 ± 5.4 / 94.1 ± 6.2 |
| annot_right | 0.0 ± 0.0 / 0.0 ± 0.0 | 0.0 ± 0.0 / 0.0 ± 0.0 | 0.0 ± 0.0 / 0.0 ± 0.0 | 0.0 ± 0.0 / 0.0 ± 0.0 | 0.4 ± 1.1 / 0.4 ± 0.9 | 4.6 ± 2.5 / 2.4 ± 2.0 |
| annot_both | 0.0 ± 0.0 / 0.0 ± 0.0 | 0.0 ± 0.0 / 0.0 ± 0.0 | 0.5 ± 1.2 / 1.0 ± 1.6 | 24.8 ± 5.4 / 34.7 ± 7.4 | 26.5 ± 9.9 / 42.0 ± 11.3 | 48.8 ± 4.4 / 78.3 ± 6.1 |
| brian2 | 0.0 ± 0.0 / 0.0 ± 0.0 | 0.0 ± 0.0 / 0.0 ± 0.0 | 0.0 ± 0.0 / 0.0 ± 0.0 | 11.2 ± 4.3 / 13.4 ± 4.8 | 48.5 ± 5.9 / 63.3 ± 5.6 | 62.2 ± 4.9 / 89.3 ± 3.8 |

Each cell: left MN9 / right MN9.

### Agreement with Brian2 (Shiu's original code)

| Input | MN9_L flystate | MN9_L Brian2 | p (Welch) | MN9_R flystate | MN9_R Brian2 | p (Welch) | r over active neurons | active neurons flystate / Brian2 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0 Hz | 0.0 ± 0.0 | 0.0 ± 0.0 |  | 0.0 ± 0.0 | 0.0 ± 0.0 |  |  | 0 / 0 |
| 10 Hz | 0.0 ± 0.0 | 0.0 ± 0.0 |  | 0.0 ± 0.0 | 0.0 ± 0.0 |  | 0.9907 | 40 / 39 |
| 25 Hz | 0.1 ± 0.4 | 0.0 ± 0.0 | 0.33 | 0.1 ± 0.3 | 0.0 ± 0.0 | 0.16 | 0.9982 | 89 / 75 |
| 50 Hz | 10.4 ± 4.9 | 11.2 ± 4.3 | 0.47 | 12.7 ± 6.0 | 13.4 ± 4.8 | 0.63 | 0.9995 | 340 / 357 |
| 100 Hz | 48.8 ± 5.3 | 48.5 ± 5.9 | 0.84 | 60.6 ± 4.6 | 63.3 ± 5.6 | 0.05 | 0.9996 | 395 / 395 |
| 200 Hz | 63.1 ± 5.4 | 62.2 ± 4.9 | 0.49 | 88.8 ± 4.2 | 89.3 ± 3.8 | 0.63 | 0.9998 | 446 / 447 |

high p = no detectable difference between the two simulators with these trials.

### Statistical power (base variant)

Minimum detectable difference between two conditions with n trials per group, two-sided alpha 0.05, power 80%: 2.8 × sd × √(2/n).

| Input | sd MN9_L | sd MN9_R | minimum detectable with n = 30 (Hz) | n to detect 5 Hz |
| --- | --- | --- | --- | --- |
| 25 Hz | 0.4 | 0.3 | 0.3 | 1 |
| 50 Hz | 4.9 | 6.0 | 4.3 | 23 |
| 100 Hz | 5.3 | 4.6 | 3.8 | 18 |
| 200 Hz | 5.4 | 4.2 | 3.9 | 19 |

### Sensitivity: synaptic weight −20%

w_syn = 0.22 mV instead of 0.275.

| Input | MN9_L base | MN9_L w080 | p | MN9_R base | MN9_R w080 | p |
| --- | --- | --- | --- | --- | --- | --- |
| 0 Hz | 0.0 | 0.0 |  | 0.0 | 0.0 |  |
| 10 Hz | 0.0 | 0.0 |  | 0.0 | 0.0 |  |
| 25 Hz | 0.1 | 0.0 | 0.326 | 0.1 | 0.0 | 0.161 |
| 50 Hz | 10.4 | 0.0 | 0.000 | 12.7 | 0.0 | 0.000 |
| 100 Hz | 48.8 | 16.1 | 0.000 | 60.6 | 20.8 | 0.000 |
| 200 Hz | 63.1 | 53.4 | 0.000 | 88.8 | 77.6 | 0.000 |

### Sensitivity: synaptic weight +20%

w_syn = 0.33 mV instead of 0.275.

| Input | MN9_L base | MN9_L w120 | p | MN9_R base | MN9_R w120 | p |
| --- | --- | --- | --- | --- | --- | --- |
| 0 Hz | 0.0 | 0.0 |  | 0.0 | 0.0 |  |
| 10 Hz | 0.0 | 0.0 |  | 0.0 | 0.0 |  |
| 25 Hz | 0.1 | 1.8 | 0.000 | 0.1 | 2.5 | 0.000 |
| 50 Hz | 10.4 | 34.4 | 0.000 | 12.7 | 41.9 | 0.000 |
| 100 Hz | 48.8 | 53.6 | 0.000 | 60.6 | 71.4 | 0.000 |
| 200 Hz | 63.1 | 66.8 | 0.017 | 88.8 | 96.9 | 0.000 |

### 200 ms pre-stimulus with state off

Must match the base: otherwise the v0.3 design introduces an artefact. Readout 200-1000 ms, rate reported over the 800 ms.

| Input | MN9_L base | MN9_L tpre200 | p | MN9_R base | MN9_R tpre200 | p |
| --- | --- | --- | --- | --- | --- | --- |
| 0 Hz | 0.0 | 0.0 |  | 0.0 | 0.0 |  |
| 10 Hz | 0.0 | 0.0 |  | 0.0 | 0.0 |  |
| 25 Hz | 0.1 | 0.0 | 0.326 | 0.1 | 0.0 | 0.161 |
| 50 Hz | 10.4 | 9.9 | 0.682 | 12.7 | 12.5 | 0.874 |
| 100 Hz | 48.8 | 47.4 | 0.311 | 60.6 | 61.8 | 0.356 |
| 200 Hz | 63.1 | 61.6 | 0.263 | 88.8 | 89.1 | 0.780 |

### Annotated sweet GRNs, left side

Stimulus from the `sugar` and `sugar/low_salt` GRNs of the FlyWire annotations instead of Shiu's list.

| Input | MN9_L base | MN9_L annot_left | p | MN9_R base | MN9_R annot_left | p |
| --- | --- | --- | --- | --- | --- | --- |
| 0 Hz | 0.0 | 0.0 |  | 0.0 | 0.0 |  |
| 10 Hz | 0.0 | 0.0 |  | 0.0 | 0.0 |  |
| 25 Hz | 0.1 | 0.2 | 0.274 | 0.1 | 0.4 | 0.048 |
| 50 Hz | 10.4 | 22.1 | 0.000 | 12.7 | 35.9 | 0.000 |
| 100 Hz | 48.8 | 49.2 | 0.749 | 60.6 | 74.7 | 0.000 |
| 200 Hz | 63.1 | 58.5 | 0.002 | 88.8 | 94.1 | 0.000 |

### Annotated sweet GRNs, right side

Stimulus from the `sugar` and `sugar/low_salt` GRNs of the FlyWire annotations instead of Shiu's list.

| Input | MN9_L base | MN9_L annot_right | p | MN9_R base | MN9_R annot_right | p |
| --- | --- | --- | --- | --- | --- | --- |
| 0 Hz | 0.0 | 0.0 |  | 0.0 | 0.0 |  |
| 10 Hz | 0.0 | 0.0 |  | 0.0 | 0.0 |  |
| 25 Hz | 0.1 | 0.0 | 0.326 | 0.1 | 0.0 | 0.161 |
| 50 Hz | 10.4 | 0.0 | 0.000 | 12.7 | 0.0 | 0.000 |
| 100 Hz | 48.8 | 0.4 | 0.000 | 60.6 | 0.4 | 0.000 |
| 200 Hz | 63.1 | 4.6 | 0.000 | 88.8 | 2.4 | 0.000 |

### Annotated sweet GRNs, both sides

Stimulus from the `sugar` and `sugar/low_salt` GRNs of the FlyWire annotations instead of Shiu's list.

| Input | MN9_L base | MN9_L annot_both | p | MN9_R base | MN9_R annot_both | p |
| --- | --- | --- | --- | --- | --- | --- |
| 0 Hz | 0.0 | 0.0 |  | 0.0 | 0.0 |  |
| 10 Hz | 0.0 | 0.0 |  | 0.0 | 0.0 |  |
| 25 Hz | 0.1 | 0.5 | 0.053 | 0.1 | 1.0 | 0.005 |
| 50 Hz | 10.4 | 24.8 | 0.000 | 12.7 | 34.7 | 0.000 |
| 100 Hz | 48.8 | 26.5 | 0.000 | 60.6 | 42.0 | 0.000 |
| 200 Hz | 63.1 | 48.8 | 0.000 | 88.8 | 78.3 | 0.000 |

