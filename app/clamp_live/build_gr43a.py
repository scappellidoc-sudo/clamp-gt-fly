"""Adds the four brain Gr43a candidates to data.json, as a third modulatory group (GR).

They are the FlyWire cells of type CRZ01,CRZ02 (role Gr43a_brain_candidate), a probable
identification and not a certain one. They are not leaves, but they barely touch this subcircuit:
in the published graph, with no synapse threshold, they make 4 outgoing edges of one synapse each
onto 3 of its neurons and receive 8. That is the point of showing them: the sensor fires and the
circuit does not notice.

Soma positions come from app/clamp_live/gr43a_soma.csv (FlyWire voxels, converted here to the
app's microns as build_mod.py does). The script is idempotent: it strips any GR neurons already
in the file, with their edges, and adds them again.

    python app/clamp_live/build_gr43a.py
"""
import json
import os
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from flystate import neurons  # noqa: E402

# CLAMP_DATA_JSON lets tests/test_app_data.py rebuild on a copy instead of the published file.
P = Path(os.environ.get('CLAMP_DATA_JSON') or Path(__file__).with_name('data.json'))
D = json.load(open(P))
soma = pd.read_csv(Path(__file__).with_name('gr43a_soma.csv'), comment='#')
want = {int(r) for r in neurons.ids('Gr43a_brain_candidate')}
assert set(soma.root_id) == want, 'gr43a_soma.csv and the role disagree'

# drop any GR cells already present, and reindex the edges onto what is left
keep_u = [u for u in D['neurons'] if u.get('mod') != 'GR']
old = {i: u['id'] for i, u in enumerate(D['neurons'])}
new_pos = {u['id']: i for i, u in enumerate(keep_u)}
E = D['edges']
pre, post, w = [], [], []
for k in range(len(E['pre'])):
    a, b = new_pos.get(old[E['pre'][k]]), new_pos.get(old[E['post'][k]])
    if a is not None and b is not None:
        pre.append(a); post.append(b); w.append(E['w'][k])

added = []
for r in soma.itertuples(index=False):
    added.append(dict(id=str(r.root_id), x=int(r.soma_x * 4 / 1000), y=int(r.soma_y * 4 / 1000),
                      z=int(r.soma_z * 40 / 1000), g='mod', t='Gr43a (candidate)',
                      nt='corazonin/sNPF', s=r.side, st='', m='', mod='GR'))
N = keep_u + added
idx = {int(u['id']): i for i, u in enumerate(N)}

c = pd.read_parquet(ROOT / 'data' / 'Connectivity_783.parquet',
                    columns=['Presynaptic_ID', 'Postsynaptic_ID', 'Excitatory x Connectivity'])
c = c[(c.Presynaptic_ID.isin(want) & c.Postsynaptic_ID.isin(idx))
      | (c.Postsynaptic_ID.isin(want) & c.Presynaptic_ID.isin(idx))]
c = c.groupby(['Presynaptic_ID', 'Postsynaptic_ID'])['Excitatory x Connectivity'].sum().reset_index()
for r in c.itertuples(index=False):
    pre.append(idx[r[0]]); post.append(idx[r[1]]); w.append(int(r[2]))
out = sum(1 for r in c.itertuples(index=False) if r[0] in want and r[1] not in want)
print(f'{len(added)} Gr43a cells added, {len(c)} edges with the rest '
      f'({out} outgoing), total weight {int(c["Excitatory x Connectivity"].abs().sum())}')
D['neurons'], D['edges'] = N, dict(pre=pre, post=post, w=w)
D['meta'].update(n=len(N), e=len(w),
                 mod='M3: IPC (18, inputs only), CB4202 (1, hunger dopamine, candidate TH-VUM) '
                     'and the 4 brain Gr43a candidates (fructose, probable identification) '
                     'as modulatory neurons')
json.dump(D, open(P, 'w'), separators=(',', ':'))
