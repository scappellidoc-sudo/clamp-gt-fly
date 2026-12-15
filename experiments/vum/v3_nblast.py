# Notebook entry V3, check V.2 (uniqueness across datasets).
# NBLAST FlyWire <-> hemibrain scores from Schlegel et al. 2024, Zenodo 10.5281/zenodo.10877326,
# file nblast_flywire_hemibrain_min_comp.feather (212 MB). Columns are "<flywire_id>,<other_id>"
# candidate pairs; rows are hemibrain bodyIds in the `query` column.
# Read one column at a time: reading the whole table (56,425 columns) exhausts memory.
import pyarrow as pa, pyarrow.feather as f

CB4202 = "720575940621875821"
PATH = "nb_hb.feather"

with pa.memory_map(PATH, "rb") as src:
    names = pa.ipc.open_file(src).schema.names
hit = [n for n in names if n.startswith(CB4202 + ",")]
print("candidate pair columns for CB4202:", hit)
if hit:
    d = f.read_table(PATH, columns=["query"] + hit, memory_map=True).to_pandas()
    print(d.sort_values(hit[0], ascending=False).head(5).to_string())
    print("best NBLAST score:", d[hit[0]].max())
