"""Adds the modulatory neurons of the single model (M3) to data.json.

- IPC (18, role endocrine_IPC): insulin cells of the pars intercerebralis; inputs only (their outputs onto the circuit
  are left out, notebook I1).
- CB4202 (1, dopaminergic, role DA): the single midline dopamine neuron of the MX0 lineage, best FlyWire candidate
  for the hunger neuron TH-VUM (Marella et al. 2012; notebook V1). It gets no input from the sugar GRNs.
- CB0573 (2, already among the 620) stays an ordinary network neuron: it is driven by the sugar GRNs, so it is not
  the hunger neuron (V1, L3).
The synapses between the added neurons and the rest come from the connectome (Shiu et al. 2024, sign from Excitatory).
Usage: python app/clamp_live/build_mod.py /path/to/Supplemental_file1_neuron_annotations.tsv
then:  python app/clamp_live/build_gr43a.py   (this script removes the Gr43a group; that one adds it back)
"""
import os, sys, json, pandas as pd
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(ROOT))
from flystate import neurons
# CLAMP_DATA_JSON lets tests/test_app_data.py rebuild on a copy instead of the published file.
P = Path(os.environ.get('CLAMP_DATA_JSON') or Path(__file__).with_name('data.json'))
D = json.load(open(P))
# Every modulatory neuron is stripped and re-added, so the script is idempotent. The Gr43a
# candidates (mod GR) go too: build_gr43a.py puts them back, and must run after this script.
base = [u for u in D['neurons'] if u.get('mod') not in ('IPC', 'GR') and u['t'] != 'CB4202']
nb = len(base); assert nb == 620
ann = pd.read_csv(sys.argv[1], sep='\t', low_memory=False).drop_duplicates('root_id').set_index('root_id')
ipc = [int(r) for r in neurons.ids('endocrine_IPC')]
DA = [int(r) for r in ann.index[ann.cell_type == 'CB4202']]
for u in base:
    if u['t'] == 'CB0573': u['g'] = 'inter'; u.pop('mod', None)
new = []
for r in ipc + DA:
    a = ann.loc[r]
    x, y, z = [(a[f'soma_{k}'] if a[f'soma_{k}'] > 0 else a[f'pos_{k}']) for k in 'xyz']
    new.append(dict(id=str(r), x=int(x * 4 / 1000), y=int(y * 4 / 1000), z=int(z * 40 / 1000), g='mod', t='IPC' if r in ipc else 'CB4202',
                    nt='DILP2/3/5' if r in ipc else 'dopamine', s=str(a.side), st='', m='', mod='IPC' if r in ipc else 'DA'))
N = base + new
idx = {int(u['id']): i for i, u in enumerate(N)}
c = pd.read_parquet(ROOT / 'data' / 'Connectivity_783.parquet', columns=['Presynaptic_ID', 'Postsynaptic_ID', 'Excitatory x Connectivity'])
ipcs = set(ipc + DA)
c = c[(c.Presynaptic_ID.isin(ipcs) & c.Postsynaptic_ID.isin(idx)) | (c.Postsynaptic_ID.isin(ipcs) & c.Presynaptic_ID.isin(idx))]
c = c.groupby(['Presynaptic_ID', 'Postsynaptic_ID'])['Excitatory x Connectivity'].sum().reset_index()
E = D['edges']
keep = [k for k in range(len(E['pre'])) if E['pre'][k] < nb and E['post'][k] < nb]
E = dict(pre=[E['pre'][k] for k in keep], post=[E['post'][k] for k in keep], w=[E['w'][k] for k in keep])
# IPC outputs onto the rest of the circuit are left out: driven at 100-400 Hz they change no neuron of the whole brain
# beyond noise (notebook I1), so insulin acts only through the haemolymph. Their inputs and IPC -> IPC edges stay.
ipc_set = set(ipc)
c = c[~(c.Presynaptic_ID.isin(ipc_set) & ~c.Postsynaptic_ID.isin(ipc_set))]
for r in c.itertuples(index=False):
    E['pre'].append(idx[r[0]]); E['post'].append(idx[r[1]]); E['w'].append(int(r[2]))
print('IPC + CB4202', len(new), 'added<->rest synapses:', len(c), 'total weight', int(c['Excitatory x Connectivity'].abs().sum()))
D['neurons'], D['edges'] = N, E
D['meta'].update(n=len(N), e=len(E['w']), mod='M3: IPC (18, inputs only) and CB4202 (1, hunger dopamine, candidate TH-VUM) as modulatory neurons')
json.dump(D, open(P, 'w'), separators=(',', ':'))
