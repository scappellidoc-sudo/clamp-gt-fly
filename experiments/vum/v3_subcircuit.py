import pandas as pd, numpy as np, json
a=pd.read_csv('/tmp/fw/ann.tsv',sep='\t',low_memory=False).set_index('root_id')
c=pd.read_parquet('/home/user/clamp-gt-fly/data/Connectivity_783.parquet')[['Presynaptic_ID','Postsynaptic_ID','Connectivity']]
c.columns=['pre','post','w']
I=720575940621875821
d=json.load(open('/home/user/clamp-gt-fly/app/clamp_live/data.json'))
ids={int(n['id']) for n in d['neurons']}
grp={int(n['id']):n.get('g') for n in d['neurons']}
out=c[c.pre==I]; inp=c[c.post==I]
o=out[out.post.isin(ids)]; i2=inp[inp.pre.isin(ids)]
print('sub-circuit',len(ids))
print('CB4202 -> circuit: edges',len(o),'synapses',int(o.w.sum()),'of',int(out.w.sum()))
print('circuit -> CB4202: edges',len(i2),'synapses',int(i2.w.sum()),'of',int(inp.w.sum()))
print('targets by group', o.assign(g=o.post.map(grp)).groupby('g').w.sum().sort_values(ascending=False).to_dict())
print('top targets', [(a.loc[p].cell_type if p in a.index else p, grp.get(p), int(w)) for p,w in o.sort_values('w',ascending=False)[['post','w']].values][:12])
