import pandas as pd, numpy as np, json
a=pd.read_csv('/tmp/fw/ann.tsv',sep='\t',low_memory=False).set_index('root_id')
c=pd.read_parquet('/home/user/clamp-gt-fly/data/Connectivity_783.parquet')[['Presynaptic_ID','Postsynaptic_ID','Connectivity']]
c.columns=['pre','post','w']
I=720575940621875821
mx=a[a.ito_lee_hemilineage=='MX0__prim']
print(mx[['cell_type','super_class','top_nt','top_nt_conf','side','soma_y']].sort_values('top_nt').to_string())
d=json.load(open('/home/user/clamp-gt-fly/app/clamp_live/data.json'))
print('\ndata.json keys',list(d.keys())[:15])
for k,v in d.items():
    if isinstance(v,list): print(k,len(v), str(v[:2])[:160])
    elif isinstance(v,dict): print(k,'dict',list(v.keys())[:8])
