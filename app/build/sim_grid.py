import sys, time, json, numpy as np, pickle
from pathlib import Path; ROOT = Path(__file__).resolve().parents[2]; OUT = ROOT / 'app' / 'build' / 'out'; OUT.mkdir(exist_ok=True); sys.path.insert(0, str(ROOT))
from flystate import data, neurons, state
from flystate.engine import Network, Stimulus
con = data.load()
net = Network(con)
sug = con.index_of(neurons.ids('GRN_sugar_annot', side='left'))
bit = con.index_of(neurons.ids('GRN_bitter_annot', side='left'))
rules = state.load_rules(layers={'H'})
conds = [(s,b,h) for h in (0,1) for s in (0,25,50,100,150,200) for b in (0,50,100,200)]
conds = [c for c in conds if not (c[0]==0 and c[1]==0)]
reps = 2
allc = [c for c in conds for _ in range(reps)]
out = []
t0=time.time()
for k in range(0, len(allc), 16):
    cc = allc[k:k+16]
    st = state.apply([state.MetabolicState(levels={'hunger':h}) for _,_,h in cc], con, rules)
    stims=[Stimulus(sug, np.array([c[0] for c in cc],float)), Stimulus(bit, np.array([c[1] for c in cc],float))]
    r = net.run(len(cc), 1000.0, stims, state=st)
    out.append((cc, r.t, r.trial, r.idx))
    print(k, time.time()-t0, len(r.t), flush=True)
pickle.dump(out, open(OUT / 'grid.pkl','wb'))
