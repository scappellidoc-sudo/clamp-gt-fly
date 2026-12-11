import sys, pickle, json, numpy as np, pandas as pd
from pathlib import Path; ROOT = Path(__file__).resolve().parents[2]; OUT = ROOT / 'app' / 'build' / 'out'; OUT.mkdir(exist_ok=True); sys.path.insert(0, str(ROOT))
from flystate import neurons
d = pickle.load(open(OUT / 'sub.pkl','rb')); sub=d['sub']; act_cnt=d['cnt']
ann = pd.read_csv(OUT / 'ann.tsv', sep='\t', low_memory=False)
ann = ann.drop_duplicates('root_id').set_index('root_id')
rid = sub.root_ids
miss = [r for r in rid if r not in ann.index]; print('missing ann', len(miss))
a = ann.reindex(rid)
def p(col_s, col_p):
    v = a[col_s].astype(float).where(a[col_s].astype(float)>0, a[col_p].astype(float))
    return v
X = p('soma_x','pos_x'); Y = p('soma_y','pos_y'); Z = p('soma_z','pos_z')
role = {}
for t in neurons.table().itertuples(): role.setdefault(int(t.root_id), t.role)
def grp(i):
    r = role.get(int(rid[i]), '')
    if r=='PER_output_MN9': return 'mn9'
    if 'sugar' in r: return 'sugar'
    if 'bitter' in r: return 'bitter'
    sc = str(a.super_class.iloc[i])
    if sc in ('sensory','ascending'): return 'sens'
    if sc in ('motor','descending','endocrine','efferent'): return 'out'
    return 'inter'
G = [grp(i) for i in range(sub.n)]
from collections import Counter; print(Counter(G))
print(a.super_class.value_counts())
lab = [ (str(a.cell_type.iloc[i]) if isinstance(a.cell_type.iloc[i],str) else (str(a.cell_class.iloc[i]) if isinstance(a.cell_class.iloc[i],str) else str(a.super_class.iloc[i]))) for i in range(sub.n)]
nt = [str(a.top_nt.iloc[i]) if isinstance(a.top_nt.iloc[i],str) else '' for i in range(sub.n)]
side = [str(a.side.iloc[i]) if isinstance(a.side.iloc[i],str) else '' for i in range(sub.n)]
sweetall = set(neurons.ids('GRN_sugar_annot')+neurons.ids('GRN_sugar_Shiu_example'))
bitall = set(neurons.ids('GRN_bitter_annot'))
sugL=set(neurons.ids('GRN_sugar_annot',side='left')); bitL=set(neurons.ids('GRN_bitter_annot',side='left'))
N = [dict(id=str(int(rid[i])), x=int(X.iloc[i]*4/1000), y=int(Y.iloc[i]*4/1000), z=int(Z.iloc[i]*40/1000), g=G[i], t=lab[i], nt=nt[i], s=side[i],
          st=('S' if int(rid[i]) in sugL else 'B' if int(rid[i]) in bitL else ''), m=('s' if int(rid[i]) in sweetall else 'b' if int(rid[i]) in bitall else '')) for i in range(sub.n)]
# brain silhouette from all somas
s = ann[(ann.soma_x>0)].sample(9000, random_state=1)
bg = np.stack([s.soma_x*4/1000, s.soma_y*4/1000, s.soma_z*40/1000],1).astype(int).ravel().tolist()
E = dict(pre=sub.pre.tolist(), post=sub.post.tolist(), w=[int(v) for v in sub.signed_count])
json.dump(dict(neurons=N, edges=E, bg=bg, meta=dict(source='FlyWire FAFB v783 (Shiu et al. 2024 connectivity, Schlegel et al. 2024 annotations)', n=sub.n, e=len(E['w']))), open(ROOT / 'app' / 'data.json','w'), separators=(',',':'))
