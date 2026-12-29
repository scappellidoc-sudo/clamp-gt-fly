# What to archive, and what not to

This file says what a reader needs in order to redo the work in this paper, where each
piece is now, and what has a deadline. It is the plan for the Zenodo deposit whose DOI
the paper cites. Nothing here is deposited yet: the deposit is made once Simone decides
to make it.

## Deposit

| Piece | Where it is now | Size |
| --- | --- | --- |
| Code: the engine, the experiment scripts and the figure scripts | `flystate/`, `experiments/`, `tests/` | 0.8 MB |
| Configurations of every sweep | `configs/` | 0.2 MB |
| Result tables and reports | `benchmarks/` | 0.5 MB |
| The rules and the parameters, with their provenance | `coupling.yaml`, `params.yaml`, `docs/parameters.md` | small |
| Neuron identity lists | `ids/` | 1.1 MB |
| The manuscript, its tables and its figures | `docs/preprint/`, `docs/figures/` | 2.5 MB |
| The interactive model, frozen at the version the paper describes (live at https://scappellidoc-sudo.github.io/clamp-gt-fly/app/clamp_live/) | `app/frozen/<name>/`, cut by `python app/freeze.py <name>`, with a manifest recording the commit, the date and a hash per file | 0.6 MB |

Together about 6 MB, which is one archive of a repository tag. The simplest deposit is
therefore the tag itself: connect Zenodo to the repository, publish a release, and cite
the DOI that Zenodo mints for it.

## Not in the deposit

**The connectome.** FlyWire FAFB v783 (`data/Connectivity_783.parquet`, 97 MB) is
redistributed under CC BY-NC 4.0 and stays at its source, which is also where any
correction to it will appear. The paper cites it and the code downloads it; we archive
the identity lists derived from it, not the reconstruction.

**Per-trial firing rates of the whole brain.** Every sweep writes one row per neuron and
trial. Keeping all of them would be tens of gigabytes for results that the committed
summaries already carry at the level the paper reports.

## The raw output of the sweeps is not kept

Each sweep's raw output is a GitHub Actions artifact, and these expire ninety days after
the run. There are 1,678 of them, 186 MB in all; the oldest, from the first runs of 8
December 2026, expires on 8 March 2027, and the rest follow through the spring.

**Decided on 29 December 2026: they are left to expire.** They are not needed for the
paper. Every number in the manuscript is computed from the committed tables, which hold
each condition's mean, its spread and its trial count, and every sweep can be run again
from the configuration file beside it. What is lost is the ability to recompute a
committed summary from the trials behind it without paying for the compute again. The
manuscript says so in its code and data section rather than promising raw output that
will not be there.

Two things follow for the record. The committed tables are the archived result, so they
must stay complete: a summary dropped from `benchmarks/` after March cannot be rebuilt
except by re-running. And a reader who disputes a number can only re-run, which makes the
next point the load-bearing one.

## Pinned

Package versions are pinned exactly, not as ranges: numpy 2.5.3, pandas 3.0.5, pyarrow
26.0.1, pyyaml 6.0.3 and scipy 1.18.1, with pytest 9.1.1, Brian2 2.11.0 and joblib 1.6.0
for the tests, on Python 3.13, which is what every workflow runs. This is what makes the
decision above defensible: a reader who reruns a sweep instead of reading our raw output
gets the same numbers, which they could not have done against a moving set of libraries.
