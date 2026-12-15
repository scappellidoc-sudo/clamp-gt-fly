import pandas as pd, numpy as np
a=pd.read_csv('/tmp/fw/ann.tsv',sep='\t',low_memory=False).set_index('root_id')
c=pd.read_parquet('/home/user/clamp-gt-fly/data/Connectivity_783.parquet')[['Presynaptic_ID','Postsynaptic_ID','Connectivity']]
c.columns=['pre','post','w']
g=pd.read_csv('/home/user/clamp-gt-fly/ids/fafb783_gustatory.csv')
sug=set(g[g.role=='GRN_sugar_annot'].root_id); bit=set(g[g.role=='GRN_bitter_annot'].root_id)
def lab(i):
    if i in a.index:
        r=a.loc[i]; return f"{r.cell_type}|{r.hemibrain_type}|{r.super_class}|{r.cell_class}|{r.top_nt}|{r.side}"
    return '?'
cb=list(a.index[a.cell_type=='CB4202'])
print('CB4202 rows:',cb)
print(a.loc[cb][['cell_type','hemibrain_type','super_class','cell_class','ito_lee_hemilineage','hartenstein_hemilineage','top_nt','top_nt_conf','known_nt','side','soma_x','soma_y','soma_z','status','synonyms']].to_string())
# V.2 uniqueness: any other FlyWire neuron with same hemibrain_type / same hemilineage+nt
hb=a.loc[cb[0]].hemibrain_type
print('\nhemibrain_type =',repr(hb))
if isinstance(hb,str):
    same=a[a.hemibrain_type==hb]; print('FlyWire neurons with that hemibrain_type:',len(same)); print(same[['cell_type','side','top_nt']].to_string())
mx0=a[(a.ito_lee_hemilineage=='MX0')]
print('\nMX0 hemilineage neurons:',len(mx0),'| by side',mx0.side.value_counts().to_dict(),'| by nt',mx0.top_nt.value_counts().to_dict())
print(mx0[['cell_type','hemibrain_type','top_nt','top_nt_conf','side']].to_string())
# V.3 partners
for i in cb:
    out=c[c.pre==i].copy(); inp=c[c.post==i].copy()
    out['lab']=out.post.map(lab); inp['lab']=inp.pre.map(lab)
    print('\n== CB4202',i,'total out syn',out.w.sum(),'in',inp.w.sum())
    print('out -> sugarGRN', out[out.post.isin(sug)].w.sum(), ' -> bitterGRN', out[out.post.isin(bit)].w.sum())
    print('in <- sugarGRN', inp[inp.pre.isin(sug)].w.sum(), ' <- bitterGRN', inp[inp.pre.isin(bit)].w.sum())
    for nm,d in (('OUT',out),('IN',inp)):
        d=d.copy()
        key='post' if nm=='OUT' else 'pre'
        d['sc']=d[key].map(lambda j:a.loc[j].super_class if j in a.index else '?')
        d['cc']=d[key].map(lambda j:str(a.loc[j].cell_class) if j in a.index else '?')
        print(f' {nm} by super_class', d.groupby('sc').w.sum().sort_values(ascending=False).to_dict())
        print(f' {nm} by cell_class', d.groupby('cc').w.sum().sort_values(ascending=False).head(8).to_dict())
        print(f' {nm} top', d.sort_values('w',ascending=False).head(15)[['lab','w']].values.tolist())
