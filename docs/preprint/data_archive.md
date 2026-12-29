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
| The interactive model, frozen at the version the paper describes | `app/` | 0.6 MB |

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

## What has a deadline

The raw output of each sweep is a GitHub Actions artifact, and these expire. There are
1,678 of them, 186 MB in all, and none has expired yet; the oldest, from the first runs of
8 December 2026, **expires on 8 March 2027**. After that date the per-condition raw
output behind the committed summaries is gone, and a reader who wants to recompute a
summary rather than trust it would have to re-run the sweep.

They are small enough to keep, but they cannot be pulled from this environment: GitHub
serves an artifact by redirecting to `productionresultssa*.blob.core.windows.net`, which
this project's cloud environment does not allow, so every download is refused before it
starts. Either that host is allowed, or the pull is run on a machine with the `gh`
command and a GitHub login:

```sh
gh api repos/scappellidoc-sudo/clamp-gt-fly/actions/artifacts --paginate \
  --jq '.artifacts[] | select(.expired==false) | "\(.id) \(.name)"' > artifacts.txt
while read -r id name; do
  gh api "repos/scappellidoc-sudo/clamp-gt-fly/actions/artifacts/$id/zip" > "raw/$name.zip"
done < artifacts.txt
```

Our recommendation is to do this and deposit `raw/` beside the code, as a second file of
the same Zenodo record. The zips are already compressed, so 186 MB is what the deposit
costs; Zenodo's limit is 50 GB a record. It is the one part of the record that cannot be recreated later
without spending the compute again.

## Still to pin

`pyproject.toml` fixes no package version. Two readers installing today and in a year get
different versions of numpy, pandas and scipy, and nothing in the record says which ones
produced the numbers in the paper. A lock file, or pinned versions with the Python
version beside them, belongs in the deposit and in the repository.
