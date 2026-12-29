"""Stream one FlyWire v783 skeleton out of the Zenodo parquet, writing as it goes.

Only the row groups whose `neuron` statistics bracket the id are scanned, and the HTTP
file is opened without a block cache, so memory stays flat over a 1.5 GB stream.
"""
import sys
import pandas as pd, pyarrow.parquet as pq, fsspec

URL = "https://zenodo.org/records/10877326/files/sk_lod1_783_healed_ds2.parquet?download=1"
COLS = ["node_id", "parent_id", "radius", "x", "y", "z", "neuron"]


def main(neuron: int, out: str, only_group: int | None = None) -> None:
    fs = fsspec.filesystem("http", client_kwargs={"headers": {"User-Agent": "clamp-gt-fly-research/0.1"}})
    f = fs.open(URL, cache_type="none")
    pf = pq.ParquetFile(f)
    groups = []
    for i in range(pf.metadata.num_row_groups):
        rg = pf.metadata.row_group(i)
        st = [rg.column(j).statistics for j in range(rg.num_columns)
              if rg.column(j).path_in_schema == "neuron"][0]
        if st and st.min <= neuron <= st.max:
            groups.append(i)
    if only_group is not None:
        groups = [only_group]
    print("scanning row groups", groups, flush=True)
    n = 0
    with open(out, "w") as fh:
        for k, batch in enumerate(pf.iter_batches(batch_size=1_000_000, columns=COLS, row_groups=groups)):
            d = batch.to_pandas()
            hit = d[d.neuron == neuron]
            if len(hit):
                hit = hit[["node_id", "x", "y", "z", "radius", "parent_id"]].copy()
                hit.insert(1, "type", 0)
                hit.to_csv(fh, sep=" ", header=False, index=False)
                fh.flush()
                n += len(hit)
            if k % 10 == 0:
                print(f"  {k}M rows, {n} nodes", flush=True)
    print("nodes:", n, "->", out, flush=True)


if __name__ == "__main__":
    main(int(sys.argv[1]), sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else None)
