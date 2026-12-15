# Notebook entry M2d. Where does bitter meet the sugar pathway? FlyWire v783 (annotations in /tmp/fw/ann.tsv,
# connectivity data/Connectivity_783.parquet). Bitter GRNs -> inhibitory neurons presynaptic to the sugar GRNs
# (presynaptic gating, before the dopamine gain on the GRN output) versus bitter GRNs -> neurons downstream.
import sys
import pandas as pd
sys.path.insert(0, 'experiments')
from make_calib_config import GABA6, INH_SUGAR
a = pd.read_csv('/tmp/fw/ann.tsv', sep='\t', low_memory=False).set_index('root_id')
c = pd.read_parquet('data/Connectivity_783.parquet')[['Presynaptic_ID', 'Postsynaptic_ID', 'Connectivity', 'Excitatory']]
c.columns = ['pre', 'post', 'w', 'exc']
g = pd.read_csv('ids/fafb783_gustatory.csv')
sugL = set(g[(g.role == 'GRN_sugar_annot') & (g.side == 'left')].root_id)
bitL = set(g[(g.role == 'GRN_bitter_annot') & (g.side == 'left')].root_id)
lab = lambda i: f"{a.loc[i].cell_type}|{a.loc[i].top_nt}" if i in a.index else '?'
print('INH_SUGAR in GABA6:', [i for i in INH_SUGAR if i in GABA6])
inh = c[c.post.isin(sugL) & (c.exc < 0)]
print('inhibitory synapses onto left sugar GRNs:', inh.w.sum())
rows = []
for i, w_out in inh.groupby('pre').w.sum().sort_values(ascending=False).items():
    inp = c[c.post == i]
    rows.append(dict(neuron=lab(i), root_id=i, to_sugar=w_out, from_bitter=inp[inp.pre.isin(bitL)].w.sum(),
                     from_sugar=inp[inp.pre.isin(sugL)].w.sum(), total_in=inp.w.sum(), gaba6=i in GABA6))
t = pd.DataFrame(rows)
print(t.head(20).to_string())
tot = t.to_sugar.sum()
print('share of inhibition on sugar GRNs from neurons with >= 5 bitter-GRN synapses:',
      round(t[t.from_bitter >= 5].to_sugar.sum() / tot, 3))
# bitter GRN outputs: to what classes
o = c[c.pre.isin(bitL)]
print('bitter GRN output synapses', o.w.sum(), '; onto sugar GRNs directly', o[o.post.isin(sugL)].w.sum(),
      '; onto neurons inhibitory to sugar GRNs', o[o.post.isin(set(t.root_id))].w.sum())
