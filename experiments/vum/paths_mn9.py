# Notebook entry V1. Annotations: flyconnectome/flywire_annotations (supplemental_files/Supplemental_file1_neuron_annotations.tsv,
# downloaded to /tmp/fw/ann.tsv); connectivity: data/Connectivity_783.parquet (python -m flystate.data).
import pandas as pd, numpy as np
a=pd.read_csv('/tmp/fw/ann.tsv',sep='\t',low_memory=False).set_index('root_id')
c=pd.read_parquet('/home/user/clamp-gt-fly/data/Connectivity_783.parquet')[['Presynaptic_ID','Postsynaptic_ID','Connectivity']]; c.columns=['pre','post','w']
g=pd.read_csv('/home/user/clamp-gt-fly/ids/fafb783_gustatory.csv'); sug=set(g[g.role=='GRN_sugar_annot'].root_id)
mn9={720575940618238523,720575940660219265}; print('MN9',[(i,a.loc[i].cell_type) for i in mn9])
lab=lambda i: (f"{a.loc[i].cell_type}|{a.loc[i].top_nt}|{a.loc[i].side}" if i in a.index else '?')
for name,i in [('CB4202',720575940621875821),('CB0573L',720575940625867056),('CB0573R',720575940631349335)]:
    r=a.loc[i]; print('\n',name,'soma',r.soma_x,r.soma_y,r.soma_z,'pos',r.pos_x,r.pos_y)
    o=c[c.pre==i]; tot=o.w.sum()
    print(' 1-hop to MN9', o[o.post.isin(mn9)].w.sum())
    m=o.merge(c[c.post.isin(mn9)],left_on='post',right_on='pre',suffixes=('','2'))
    m['path']=m.w*m.w2
    print(' 2-hop to MN9 via', [(lab(k),int(v)) for k,v in m.groupby('post').path.sum().sort_values(ascending=False).head(6).items()], 'sum', m.path.sum())
    m=o.merge(c[c.post.isin(sug)],left_on='post',right_on='pre',suffixes=('','2'))
    print(' 2-hop to sugar GRN via', [(lab(k),int(v)) for k,v in m.assign(p=m.w*m.w2).groupby('post').p.sum().sort_values(ascending=False).head(6).items()])
    # GRN -> X -> i
    inp=c[c.post==i]; m=c[c.pre.isin(sug)].merge(inp,left_on='post',right_on='pre',suffixes=('','2'))
    print(' sugar GRN -> X -> it, total w*w', int((m.w*m.w2).sum()))
print('midline x of all center neurons median', a[a.side=='center'].soma_x.median())
