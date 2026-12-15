import pandas as pd, numpy as np, json
a=pd.read_csv('/tmp/fw/ann.tsv',sep='\t',low_memory=False).set_index('root_id')
c=pd.read_parquet('/home/user/clamp-gt-fly/data/Connectivity_783.parquet')[['Presynaptic_ID','Postsynaptic_ID','Connectivity']]
c.columns=['pre','post','w']
g=pd.read_csv('/home/user/clamp-gt-fly/ids/fafb783_gustatory.csv')
sug=set(g[g.role=='GRN_sugar_annot'].root_id); bit=set(g[g.role=='GRN_bitter_annot'].root_id)
core=pd.read_csv('/home/user/clamp-gt-fly/ids/fafb783_core_high.csv'); print(core.head(8).to_string())
mn9=set(core[core.role.str.contains('MN9',case=False,na=False)].root_id) if 'role' in core else set()
print('MN9 ids',mn9)
I=720575940621875821
def lab(i): 
    r=a.loc[i] if i in a.index else None
    return f"{r.cell_type}|{r.super_class}|{r.top_nt}|{r.side}" if r is not None else '?'
# V.2 census of the midline primary lineages
for h in ['MX0__prim','MD0__prim','LB0__prim','MN0__prim']:
    s=a[a.ito_lee_hemilineage==h]
    print(h,len(s),'sides',s.side.value_counts().to_dict(),'dopamine',int((s.top_nt=='dopamine').sum()))
cen=a[(a.side=='center')]
print('center neurons',len(cen),'dopamine-predicted',int((cen.top_nt=='dopamine').sum()))
print(cen[cen.top_nt=='dopamine'][['cell_type','ito_lee_hemilineage','top_nt_conf']].to_string())
# V.3: two-step reach of CB4202 to MN9 and to sugar GRNs
out=c[c.pre==I]; tg=dict(zip(out.post,out.w))
c2=c[c.pre.isin(tg)]
tomn=c2[c2.post.isin(mn9)]
rows=[(lab(p),tg[p],int(gr.w.sum())) for p,gr in tomn.groupby('pre')]
print('\nCB4202 -> X -> MN9 :', sorted(rows,key=lambda r:-r[1])[:15])
tosug=c2[c2.post.isin(sug)]
rows=[(lab(p),tg[p],int(gr.w.sum())) for p,gr in tosug.groupby('pre')]
print('CB4202 -> X -> sugarGRN :', sorted(rows,key=lambda r:-r[1])[:15])
# how many of CB4202 targets are in the live sub-circuit
try:
    d=json.load(open('/home/user/clamp-gt-fly/app/clamp_live/data.json'))
    ids=set(int(x) for x in (d.get('ids') or d.get('root_ids') or []))
    print('\nsub-circuit size',len(ids),'| CB4202 targets in it',len(set(tg)&ids),'of',len(tg),
          '| synapses', int(out[out.post.isin(ids)].w.sum()),'of',int(out.w.sum()))
except Exception as e: print('subcircuit check failed',e, list(d.keys())[:10] if 'd' in dir() else '')
