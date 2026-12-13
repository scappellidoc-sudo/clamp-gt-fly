"""Aggiunge a data.json i neuroni modulatori del modello unico (M3).

- IPC (18, ruolo endocrine_IPC): cellule dell'insulina della pars intercerebralis.
- CB0573 (2, dopaminergici, già nei 620): unici neuroni a dopamina con sinapsi dirette sui GRN zucchero.
Le sinapsi fra IPC e i 620 vengono dal connettoma (Shiu et al. 2024, segno da Excitatory).
Uso: python app/clamp_live/build_mod.py /percorso/Supplemental_file1_neuron_annotations.tsv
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
print('IPC', len(new), 'sinapsi IPC<->620:', len(c), 'peso tot', int(c['Excitatory x Connectivity'].abs().sum()))
D['neurons'], D['edges'] = N, E
D['meta'].update(n=len(N), e=len(E['w']), mod='M3: IPC (18) e CB0573 (2, dopamina) come neuroni modulatori')
json.dump(D, open(P, 'w'), separators=(',', ':'))
