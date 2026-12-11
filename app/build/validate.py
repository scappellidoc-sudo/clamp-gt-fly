import sys, pickle, numpy as np
from pathlib import Path; ROOT = Path(__file__).resolve().parents[2]; OUT = ROOT / 'app' / 'build' / 'out'; OUT.mkdir(exist_ok=True); sys.path.insert(0, str(ROOT))
from flystate import neurons, state
from flystate.engine import Network, Stimulus
d = pickle.load(open(OUT / 'sub.pkl','rb')); sub=d['sub']
full = pickle.load(open(OUT / 'grid.pkl','rb'))
from flystate import data
fcon = data.load(); fmn9 = fcon.index_of(neurons.ids('PER_output_MN9'))
mn9 = sub.index_of(neurons.ids('PER_output_MN9'))
sug = sub.index_of(neurons.ids('GRN_sugar_annot', side='left')); bit = sub.index_of(neurons.ids('GRN_bitter_annot', side='left'))
sweet = sub.index_of(neurons.ids('GRN_sugar_annot')+neurons.ids('GRN_sugar_Shiu_example')); bitall=sub.index_of(neurons.ids('GRN_bitter_annot'))
net = Network(sub)
fullr={}
for cc,t,tr,idx in full:
    for b,c in enumerate(cc):
        fullr.setdefault(c,[]).append(((tr==b)&np.isin(idx,fmn9)).sum()/2)
conds = sorted(fullr)
R=6
allc=[c for c in conds for _ in range(R)]
g=np.ones((len(allc),sub.n),np.float32)
for k,(s,b,h) in enumerate(allc):
    g[k,sweet]*=1+0.5*state.hill(h,0.3,4); g[k,bitall]*=1-0.5*state.hill(h,0.7,4)
st=state.StateArrays(out_gain=g)
r=net.run(len(allc),1000.0,[Stimulus(sug,np.array([c[0] for c in allc],float)),Stimulus(bit,np.array([c[1] for c in allc],float))],state=st)
rates=r.rates(mn9).mean(1)
print('cond  full  sub')
fa=[];sa=[]
for i,c in enumerate(conds):
    s=rates[i*R:(i+1)*R].mean(); f=np.mean(fullr[c]); fa.append(f); sa.append(s)
    print(c, round(f,1), round(s,1))
print('corr', np.corrcoef(fa,sa)[0,1], 'mean abs diff', np.mean(np.abs(np.array(fa)-sa)))
