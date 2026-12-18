# Licences: code, and data that is not ours

**The code in this repository is MIT licensed** (`LICENSE`). That covers the `flystate`
package, the experiment scripts, the configs, the tests and the live app's own code.

**The connectome data is not ours and carries its own terms.** FlyWire's public release,
including version 783 used here, is published under **CC BY-NC 4.0**
(Attribution-NonCommercial): see the [FlyWire citing guidelines](https://flywire.ai/guidelines).
Anything in this repository that is derived from it inherits those terms, in particular:

- `ids/fafb783_*.csv` — root IDs and roles taken from the FlyWire annotations
- `app/clamp_live/data.json` — the 639-neuron sub-circuit with its edges, built from the v783 graph
- the summary tables in `benchmarks/` to the extent that they reproduce connectivity

So this repository is MIT for the code and CC BY-NC 4.0 for the connectome-derived data.
A commercial reuse of the data needs permission from FlyWire, not from us.

The connectome files themselves are **not committed here**: `python -m flystate.data`
downloads `Completeness_783.csv` and `Connectivity_783.parquet` from the repository published
with Shiu et al. 2024 ([philshiu/Drosophila_brain_model](https://github.com/philshiu/Drosophila_brain_model),
MIT for its code), which in turn carry the FlyWire terms above.

## What to cite when using this repository

- **FlyWire / FAFB v783 connectome**: Dorkenwald et al. 2024 and Schlegel et al. 2024 (Nature),
  plus the FlyWire citation guidelines, which also ask that the proofreading and annotation
  community be credited.
- **The LIF network model** this engine reproduces: Shiu et al. 2024, Nature (PMID 39358519).
- **Skeletons and NBLAST scores** used for the CB4202 checks: Schlegel et al. 2024 supplemental
  files, Zenodo [10.5281/zenodo.10877326](https://doi.org/10.5281/zenodo.10877326).
- **BANC v888** (anatomical checks only): Harvard Dataverse, doi:10.7910/DVN/7WTH1N.
