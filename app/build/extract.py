import sys, pickle, numpy as np, pandas as pd
from pathlib import Path; ROOT = Path(__file__).resolve().parents[2]; OUT = ROOT / 'app' / 'build' / 'out'; OUT.mkdir(exist_ok=True); sys.path.insert(0, str(ROOT))
from flystate import data, neurons
con = data.load()
out = pickle.load(open(OUT / 'grid.pkl','rb'))
cnt = np.zeros(con.n, np.int64); ntr=0
for cc,t,tr,idx in out:
    np.add.at(cnt, idx, 1); ntr+=len(cc)
for th in (1,2,5,10,30): print(th, (cnt>=th).sum())
mn9 = con.index_of(neurons.ids('PER_output_MN9'))
print('mn9 counts', cnt[mn9])
import json
act = np.where(cnt>=1)[0]
sug = con.index_of(neurons.ids('GRN_sugar_annot', side='left'))
bit = con.index_of(neurons.ids('GRN_bitter_annot', side='left'))
act = np.union1d(act, np.union1d(sug,bit))
pos = {int(a):k for k,a in enumerate(act)}
m = np.isin(con.pre, act) & np.isin(con.post, act)
pre = np.array([pos[int(i)] for i in con.pre[m]],np.int32); post=np.array([pos[int(i)] for i in con.post[m]],np.int32)
w = con.signed_count[m]
print('neurons', len(act), 'edges', m.sum())
sub = data.Connectome(root_ids=con.root_ids[act], pre=pre, post=post, signed_count=w)
pickle.dump(dict(act=act, sub=sub, cnt=cnt[act], ntr=ntr), open(OUT / 'sub.pkl','wb'))
