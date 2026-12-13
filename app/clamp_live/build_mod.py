"""Adds the modulatory neurons of the single model (M3) to data.json.

- IPC (18, role endocrine_IPC): insulin cells of the pars intercerebralis.
- CB0573 (2, dopaminergic, already among the 620): the only dopamine neurons with direct synapses on the sugar GRNs.
The synapses between the IPCs and the 620 come from the connectome (Shiu et al. 2024, sign from Excitatory).
Usage: python app/clamp_live/build_mod.py /path/to/Supplemental_file1_neuron_annotations.tsv
"""
import sys, json, pandas as pd
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(ROOT))
from flystate import neurons
P = Path(__file__).with_name('data.json')
D = json.load(open(P))
base = [u for u in D['neurons'] if u.get('mod') != 'IPC']
nb = len(base); assert nb == 620
ann = pd.read_csv(sys.argv[1], sep='\t', low_memory=False).drop_duplicates('root_id').set_index('root_id')
ipc = [int(r) for r in neurons.ids('endocrine_IPC')]
for u in base:
    if u['t'] == 'CB0573' and u['nt'] == 'dopamine': u['g'] = 'mod'; u['mod'] = 'DA'
new = []
for r in ipc:
    a = ann.loc[r]
    x, y, z = [(a[f'soma_{k}'] if a[f'soma_{k}'] > 0 else a[f'pos_{k}']) for k in 'xyz']
    new.append(dict(id=str(r), x=int(x * 4 / 1000), y=int(y * 4 / 1000), z=int(z * 40 / 1000), g='mod', t='IPC', nt='DILP2/3/5',
                    s=str(a.side), st='', m='', mod='IPC'))
N = base + new
idx = {int(u['id']): i for i, u in enumerate(N)}
c = pd.read_parquet(ROOT / 'data' / 'Connectivity_783.parquet', columns=['Presynaptic_ID', 'Postsynaptic_ID', 'Excitatory x Connectivity'])
ipcs = set(ipc)
c = c[(c.Presynaptic_ID.isin(ipcs) & c.Postsynaptic_ID.isin(idx)) | (c.Postsynaptic_ID.isin(ipcs) & c.Presynaptic_ID.isin(idx))]
c = c.groupby(['Presynaptic_ID', 'Postsynaptic_ID'])['Excitatory x Connectivity'].sum().reset_index()
E = D['edges']
keep = [k for k in range(len(E['pre'])) if E['pre'][k] < nb and E['post'][k] < nb]
E = dict(pre=[E['pre'][k] for k in keep], post=[E['post'][k] for k in keep], w=[E['w'][k] for k in keep])
for r in c.itertuples(index=False):
    E['pre'].append(idx[r[0]]); E['post'].append(idx[r[1]]); E['w'].append(int(r[2]))
print('IPC', len(new), 'IPC<->620 synapses:', len(c), 'total weight', int(c['Excitatory x Connectivity'].abs().sum()))
D['neurons'], D['edges'] = N, E
D['meta'].update(n=len(N), e=len(E['w']), mod='M3: IPC (18) and CB0573 (2, dopamine) as modulatory neurons')
json.dump(D, open(P, 'w'), separators=(',', ':'))
