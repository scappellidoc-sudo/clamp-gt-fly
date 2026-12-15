# I1: do the IPC act on the taste circuit through synapses? (whole brain)

30 trials of 1.2 s per condition. All 18 IPC driven with the hard stimulus; positive control: CB0573 pair at 200 Hz. In the controls the driven column shows the IPC (silent). Sweet GRNs (left) at 0 Hz or 65 Hz (soft stimulus). Noise floor: largest change of any neuron between the two independent controls. Driven neurons and stimulated GRNs are excluded from the counts.

| sweet GRN | condition | driven neurons, mean (Hz) | brain neurons firing at sugar 0 | brain neurons above floor | brain max change (Hz) | circuit neurons above floor | circuit max change (Hz) | MN9 control | MN9 | MN9 difference, 95% |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | control_B | 0.0 | 0 | 0 | 0.0 | 0 | 0.0 | 0.0 | 0.0 | 0.0 to 0.0 |
| 0 | ipc_100 | 98.6 | 0 | 0 | 0.0 | 0 | 0.0 | 0.0 | 0.0 | 0.0 to 0.0 |
| 0 | ipc_200 | 197.0 | 0 | 0 | 0.0 | 0 | 0.0 | 0.0 | 0.0 | 0.0 to 0.0 |
| 0 | ipc_400 | 384.5 | 0 | 0 | 0.0 | 0 | 0.0 | 0.0 | 0.0 | 0.0 to 0.0 |
| 0 | positive_CB0573_200 | 198.4 | 32 | 32 | 31.8 | 14 | 31.8 | 0.0 | 0.0 | 0.0 to 0.0 |
| 65 Hz | control_B | 0.0 |  | 0 | 1.93 | 0 | 1.93 | 38.17 | 39.0 | -1.46 to 3.12 |
| 65 Hz | ipc_100 | 98.7 |  | 3 | 2.37 | 3 | 2.37 | 38.17 | 39.52 | -1.11 to 3.81 |
| 65 Hz | ipc_200 | 196.0 |  | 0 | 1.0 | 0 | 1.0 | 38.17 | 37.5 | -3.03 to 1.7 |
| 65 Hz | ipc_400 | 385.4 |  | 0 | 1.57 | 0 | 1.57 | 38.17 | 38.33 | -2.06 to 2.4 |
| 65 Hz | positive_CB0573_200 | 201.4 |  | 135 | 30.7 | 132 | 30.7 | 38.17 | 44.42 | 3.88 to 8.62 |

## Run

Run locally with the same code as the GitHub Actions sweep: `python experiments/make_i1_config.py`, then
`python experiments/sweep.py run configs/i1_ipc_output.yaml <variant> <rate> --out <dir>` for each job of
`python experiments/sweep.py matrix configs/i1_ipc_output.yaml`, then `report_i1.report`.

## Live sub-circuit (640 neurons, app/clamp_live)

`node experiments/ipc_output/sub_test.js 30` (`benchmarks/i1_subcircuit.json`): IPC at 45-212 Hz change no neuron of the
620-neuron circuit (Welch t, |t| > 4.1 and at least 0.5 Hz), at sweet GRN 0 or 65 Hz; positive control CB0573 at 200 Hz
changes 6 neurons at sugar 0 and 128 at 65 Hz (MN9 +6.3 Hz). With the same random stream, removing the 7 IPC → circuit
edges (9 synapses, 1-2 per pair) changes 0 of 53,726 circuit spikes over 10 trials at IPC 400 Hz. Of the 28 outgoing IPC
edges in the app data, 21 are IPC → IPC.
