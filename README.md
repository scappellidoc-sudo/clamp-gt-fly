# clamp-gt-fly

Metabolic state (glucose, trehalose, fructose, DILP) on the *Drosophila* connectome, with the long-term aim of running patient data (CGM, clamps, pumps, meals) on the fly brain.

The full plan is in the document "Plan: from the connectome to metabolic state to behaviour" (8 December 2026). Protocol v0.3 remains the biological reference.

The log of methods, experiments and results is [docs/QUADERNO.md](docs/QUADERNO.md) (the lab notebook; file names are kept from earlier versions so that links from runs and documents stay valid).

## Where the project stands

The state-to-behaviour question has an answer in this model, and it is a negative one, bounded by what the runs can resolve.

Every sensor that reads a haemolymph sugar here has now been driven over its full range, alone and together, with MN9 (the proboscis motor neuron) read along its whole sugar dose-response and 100 trials per condition:

| Run | What was driven | Result |
| --- | --- | --- |
| H5 | the glucose rule moved across all three corazonin targets | MN9 unmoved, largest \|t\| 1.05 of 9 comparisons |
| H6 | fructose on the four brain Gr43a candidates | MN9 unmoved, largest \|t\| 0.72 of 3 |
| H7 | DH44, Hugin, then all three glucose sensors at once | MN9 unmoved, largest \|t\| 2.41 of 9 |

In every case the driven cells go from about 1-13 Hz to about 45-57 Hz (Welch t between 45 and 69 per neuron) while MN9 stays where it was. **So in this model a haemolymph sugar reaches behaviour only through a rule written in `coupling.yaml`, not through the connectome, to within the resolution of these runs**: 2.7 Hz at the calibration point, 7.6% of MN9's baseline, and 4.3% at the highest sugar level. That is a statement about this architecture, not about the fly, and it is the reason the peptidergic routes are declared as rules rather than read off the graph.

`benchmarks/h7_reach.csv` gives the structural counterpart, with positive controls: the share of MN9's 11,465 incoming synapses that a group can reach in up to three steps is 3.4e-03 for the sugar GRNs and 2.2e-03 for the bitter ones, both of which do move MN9, against 9.2e-07 to 1.7e-04 for every sensor above, none of which does.


## Architecture

Four modules, each with a single interface:

| Module | What it does | Where | Status |
| --- | --- | --- | --- |
| M1 Slow physiology | meals and insulin become G, T, F, DILP, AKH over time | `flystate/physiology.py` | to do (milestone 3) |
| M2 Coupling | which neurons see the state and how: drive, threshold, gain | `coupling.yaml`, `flystate/state.py` | v0.3 rules ported |
| M3 LIF network | the Shiu et al. 2024 model on FAFB v783, vectorised over trials | `flystate/engine.py` | validated against Brian2 |
| M4 Readout | latency, rate, peak, P(response) per effector | `flystate/readout.py` | done |

The clamp of protocol v0.3 skips M1 and sets the state by hand.

## Usage

```bash
pip install -e .[dev]
python -m flystate.data                       # downloads FAFB v783 into data/ (about 100 MB)
python experiments/b0_per.py --seeds 10       # benchmark B0, PER without state
pytest                                         # tests, including the spike-for-spike comparison with Brian2
```

### Sweeps on GitHub Actions

`configs/*.yaml` describes a sweep (variants x input intensities x seeds). The `sweep` workflow splits it into one job per variant and intensity, plus the Brian2 reference jobs, and at the end writes the report to the run summary and to the `report` artifact. It starts on its own when a file in `configs/` changes on a working branch, or by hand from Actions > sweep > Run workflow. The repository is public, so Actions minutes are free.

```bash
python experiments/sweep.py matrix configs/t0_hardening.yaml            # list of jobs
python experiments/sweep.py run configs/t0_hardening.yaml base 100      # one job locally
```

## The engine

`flystate/engine.py` rewrites the Shiu LIF in numpy, with the same equations and constants. Compared with Brian2:

- it runs many trials together (conditions x seeds in a single batch);
- it updates only the neurons away from rest (`run`): same spikes as the full version (`run_dense`, checked in the tests), about 3 times faster, 6 s per 1 s trial on CPU;
- stimuli have an onset and an offset, for the 200 ms of state before the stimulus;
- the state enters each neuron in three ways: tonic drive in Hz, threshold shift in mV, gain on the outgoing synapses.

Validation: on a neuron that receives the same presynaptic spikes, spike times match Brian2 (test `test_matches_brian2_spike_for_spike`). On the whole brain, sugar GRNs at 100 Hz, 8 trials each, the correlation of rates across the 380 active neurons is 0.9986, and the active neurons are the same 380.

One detail that matters: Brian2 discards synaptic input that reaches a refractory neuron (the variables are `unless refractory`). Without this rule downstream activity comes out about 20% higher.

## Benchmarks

| # | What | Status |
| --- | --- | --- |
| B0 | PER to sugar without state, sweep 0-200 Hz | passed and hardened: `benchmarks/t0_report.md` |
| B1 | starvation increases the PER to sugar | to do (milestone 1) |
| B2 | starvation reduces the bitter veto | to do |
| B3 | Giant Fiber insensitive to state (negative control) | to do |
| B4 | glucose excites CN and DH44 | done: they answer glucose on their Hill curves and MN9 does not follow (H2, H5, H7) |

### B0, 8 December 2026

Sugar GRNs (20 neurons) stimulated from t = 0, 10 seeds per intensity, readout over 1 s. MN9 rate in Hz, mean ± standard deviation.

| Input (Hz) | MN9 left | MN9 right | P(response ≥ 20 Hz) | Median latency (ms) |
| --- | --- | --- | --- | --- |
| 0, 10, 25 | 0 | 0 | 0 | no spikes |
| 50 | 11.3 ± 3.0 | 14.0 ± 5.1 | 0 / 0.1 | 150-154 |
| 100 | 48.3 ± 4.7 | 60.6 ± 4.2 | 1 | 44-45 |
| 200 | 64.9 ± 2.8 | 89.4 ± 7.3 | 1 | 28-31 |

At 100 Hz the legacy notebook gave 44.7 ± 4.5 and 60.7 ± 2.5 Hz (3 trials), Brian2 here 49.9 and 61.1 Hz (8 trials). The threshold of the arc lies between 25 and 50 Hz: this is the zone where a state modulation has the most room to show. File: `benchmarks/b0_per_summary.csv`. Time: about 20 minutes for 60 trials on 4 CPUs.

## Folders

- `flystate/` the package
- `coupling.yaml` the state-to-neuron table, with source and level of evidence for each rule
- `ids/` FAFB v783 root IDs by role (CB0701 = MN9, DNp01 = Giant Fiber)
- `experiments/` one script per experiment
- `benchmarks/` small benchmark summaries, versioned
- `app/` interactive pages; `app/clamp_live/` is the live clamp model (M3), `app/frozen/` the frozen copies that papers cite
- `legacy/` the Colab notebooks of protocol v0.3, untouched
- `data/`, `runs/` not versioned

## Dataset

FAFB / FlyWire v783 for now. BANC v888 when the output is a motor neuron of the nerve cord: IDs are never mixed.

## Reproducibility

Library versions are pinned exactly in `pyproject.toml` and every workflow runs the same Python, so a sweep rerun later gives the same numbers; relax a pin only together with rerunning the sweep you rely on. `app/clamp_live/data.json`, the only published file derived from the FlyWire data, is guarded by `tests/test_app_data.py`: its SHA-256 and its internal invariants are checked everywhere, and where the connectome files are present it is rebuilt from them and compared byte for byte. Those files are not redistributed here, so a fresh clone can run the first check and not the second.

A page that a paper cites must not move: `python app/freeze.py <name>` cuts a copy into `app/frozen/<name>/` with a manifest recording the commit, the date and the checksum of every file, and `tests/test_frozen_app.py` fails if a frozen copy is ever edited.

## Licences and citation

The code is MIT (`LICENSE`). The connectome data is not ours and carries its own terms, CC BY-NC 4.0 for FlyWire: `DATA_LICENSE.md` says what may be redistributed and how to cite the connectome and model papers. `CITATION.cff` is the citation for this repository.

## Language

Everything in this repository is written in English. Two exceptions, both deliberate: `docs/QUADERNO.md` keeps its Italian file name so that links from earlier runs and documents stay valid, and the arms of a sweep carry Italian names in the configs and in the generated reports (`coppia`, `quattro`, `nessuna_regola`, `fruttosio`, `tutti_i_sensori`), because they are identifiers agreed in conversation and renaming them would break the comparison with the runs already recorded. Their meaning is given in English in each config's docstring and in the notebook.
