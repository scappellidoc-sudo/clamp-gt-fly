# Notebook entry V1. Annotations: flyconnectome/flywire_annotations (supplemental_files/Supplemental_file1_neuron_annotations.tsv,
# downloaded to /tmp/fw/ann.tsv); connectivity: data/Connectivity_783.parquet (python -m flystate.data).
import pandas as pd, numpy as np
a=pd.read_csv('/tmp/fw/ann.tsv',sep='\t',low_memory=False).set_index('root_id')
c=pd.read_parquet('/home/user/clamp-gt-fly/data/Connectivity_783.parquet')[['Presynaptic_ID','Postsynaptic_ID','Connectivity']]
c.columns=['pre','post','w']
g=pd.read_csv('/home/user/clamp-gt-fly/ids/fafb783_gustatory.csv')
print(g.role.value_counts().head(12))
sug=set(g[g.role=='GRN_sugar_annot'].root_id); bit=set(g[g.role=='GRN_bitter_annot'].root_id)
def lab(i):
    if i in a.index: r=a.loc[i]; return f"{r.cell_type}|{r.super_class}|{r.top_nt}|{r.side}"
    return '?'
da=set(a.index[a.top_nt=='dopamine']); print('dopamine-predicted neurons',len(da))
# 1. DA neurons -> sugar GRNs
x=c[c.pre.isin(da)&c.post.isin(sug)].groupby('pre').w.agg(['sum','count']).sort_values('sum',ascending=False)
print('\nDA -> sugar GRNs'); 
for i,r in x.iterrows(): print(i,lab(i),r['sum'],r['count'])
x=c[c.pre.isin(da)&c.post.isin(bit)].groupby('pre').w.sum().sort_values(ascending=False)
print('\nDA -> bitter GRNs'); print([(i,lab(i),v) for i,v in x.items()])
# 2. midline (center) neurons
cen=a[a.side=='center']
print('\ncenter neurons by top_nt', cen.top_nt.value_counts().to_dict())
cd=cen[cen.top_nt=='dopamine']; print(cd[['cell_type','super_class','ito_lee_hemilineage','top_nt_conf','soma_y']].to_string())
for i in cd.index:
    o=c[c.pre==i]; s=o[o.post.isin(sug)].w.sum(); tot=o.w.sum()
    inp=c[c.post==i]; si=inp[inp.pre.isin(sug)].w.sum()
    # 2-hop to sugar GRNs via partners
    print(i, 'out',tot,'->sugarGRN',s,'in from sugarGRN',si)
# 3. CB0573 partners
cb=list(a.index[a.cell_type=='CB0573'])
for i in cb:
    inp=c[c.post==i].copy(); inp['lab']=inp.pre.map(lab); inp['grp']=np.where(inp.pre.isin(sug),'sugarGRN',np.where(inp.pre.isin(bit),'bitterGRN','other'))
    out=c[c.pre==i].copy(); out['lab']=out.post.map(lab); out['grp']=np.where(out.post.isin(sug),'sugarGRN',np.where(out.post.isin(bit),'bitterGRN','other'))
    print('\nCB0573',i,lab(i),'in',inp.w.sum(),'out',out.w.sum())
    print(' inputs by group', inp.groupby('grp').w.sum().to_dict(), ' outputs by group', out.groupby('grp').w.sum().to_dict())
    print(' top inputs', inp.sort_values('w',ascending=False).head(12)[['lab','w']].values.tolist())
    print(' top outputs', out.sort_values('w',ascending=False).head(12)[['lab','w']].values.tolist())
    print(' input super_class', inp.assign(sc=inp.pre.map(lambda j:a.loc[j].super_class if j in a.index else '?')).groupby('sc').w.sum().sort_values(ascending=False).to_dict())
    print(' input class', inp.assign(sc=inp.pre.map(lambda j:str(a.loc[j].cell_class) if j in a.index else '?')).groupby('sc').w.sum().sort_values(ascending=False).head(8).to_dict())
