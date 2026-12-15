# Notebook entry V1. Annotations: flyconnectome/flywire_annotations (supplemental_files/Supplemental_file1_neuron_annotations.tsv,
# downloaded to /tmp/fw/ann.tsv); connectivity: data/Connectivity_783.parquet (python -m flystate.data).
import pandas as pd, numpy as np
a=pd.read_csv('/tmp/fw/ann.tsv',sep='\t',low_memory=False).set_index('root_id')
c=pd.read_parquet('/home/user/clamp-gt-fly/data/Connectivity_783.parquet')[['Presynaptic_ID','Postsynaptic_ID','Connectivity']]; c.columns=['pre','post','w']
g=pd.read_csv('/home/user/clamp-gt-fly/ids/fafb783_gustatory.csv'); sug=set(g[g.role=='GRN_sugar_annot'].root_id)
lab=lambda i: (f"{a.loc[i].cell_type}|{a.loc[i].top_nt}|{a.loc[i].side}" if i in a.index else '?')
mid=a[a.ito_lee_hemilineage.astype(str).str.match(r'^(MX0|MD0|LB0|MN0)')]
print(mid.groupby(['ito_lee_hemilineage','top_nt']).size().to_string())
cand=mid[mid.top_nt=='dopamine']
print(cand[['cell_type','side','top_nt_conf','ito_lee_hemilineage','super_class']].to_string())
for i in list(cand.index)+[720575940615828573]:
    o=c[c.pre==i]; inp=c[c.post==i]
    print('\n',i,lab(i),a.loc[i].ito_lee_hemilineage,'out',o.w.sum(),'in',inp.w.sum(),'in from sugarGRN',inp[inp.pre.isin(sug)].w.sum(),'-> sugarGRN',o[o.post.isin(sug)].w.sum())
    print(' top out',[(lab(j),w) for j,w in o.sort_values('w',ascending=False).head(8)[['post','w']].values])
    print(' top in',[(lab(j),w) for j,w in inp.sort_values('w',ascending=False).head(8)[['pre','w']].values])
    print(' input class',inp.assign(k=inp.pre.map(lambda j:str(a.loc[j].cell_class) if j in a.index else '?')).groupby('k').w.sum().sort_values(ascending=False).head(6).to_dict())
