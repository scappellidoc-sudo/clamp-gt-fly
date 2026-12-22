# What a reach claim depends on: the synaptic threshold

Supporting numbers for the threshold decision recorded in the decisions table (threshold 5 for
descriptive statements about the graph, no threshold inside the simulated network, verified by
H3). Computed from the FAFB v783 connectivity table; no simulation.

Seeds are the six corazonin neurons of `endocrine_CRZ_pars_lateralis`, split into the glucose
sensing pair (`CN_glucose_pair`) and the four of the DNg27 branch. Targets are the two MN9
motor neurons of `PER_output_MN9`. "Reach" counts the neurons newly met at each hop along
edges of at least the stated weight.

| threshold | seeds | hop 1 | hop 2 | hop 3 | reaches MN9 |
|---|---|---|---|---|---|
| ≥ 1 synapse | pair | 18 | 3,115 | 57,042 | yes, at hop 3 |
| ≥ 1 synapse | four | 79 | 7,154 | 88,509 | yes, at hop 2 |
| ≥ 1 synapse | all six | 88 | 7,810 | 88,176 | yes, at hop 2 |
| ≥ 5 synapses | pair | 0 | — | — | **no, the pair has no edge at all** |
| ≥ 5 synapses | four | 3 | 108 | 5,088 | yes, at hop 3 |
| ≥ 5 synapses | all six | 3 | 106 | 5,088 | yes, at hop 3 |

The brain has 138,639 neurons. At a threshold of one synapse the three-hop reach is 57,000 to
88,500 of them, between 41% and 64% of the brain, so "X reaches Y in three hops" carries almost
no information at that threshold: nearly everything reaches nearly everything. At a threshold of
five it is 5,088, about 3.7%.

**Any reach claim in the paper is therefore a statement about the threshold as much as about the
circuit, and must name it.**

## Outgoing edges of the six corazonin cells

| root_id | group | partners | total output synapses | heaviest edge | edges ≥ 5 |
|---|---|---|---|---|---|
| 720575940609268316 | pair | 4 | 4 | 1 | 0 |
| 720575940620332141 | pair | 14 | 18 | 3 | 0 |
| 720575940610895474 | four | 31 | 64 | 15 | 2 |
| 720575940614254534 | four | 30 | 52 | 9 | 3 |
| 720575940619845552 | four | 20 | 46 | 15 | 2 |
| 720575940642666440 | four | 29 | 42 | 6 | 2 |

The glucose-sensing pair has no outgoing edge above one and three synapses respectively, so at
the declared threshold of 5 it is a leaf: it drives nothing in the graph. This is the structural
reason behind the H4 result, where a fructose drive on that pair moved the two cells and nothing
else. The four of the DNg27 branch are not leaves, each having two or three edges of five or
more.
