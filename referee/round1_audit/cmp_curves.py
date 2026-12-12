import json,numpy as np,sys
sys.path.insert(0,'_referee_audit/scripts')
from reimpl import *
P=json.load(open('results/primary.json'))
A=np.load('_referee_audit/anoms.npy',allow_pickle=True).item()
st={k:contrast_all(a,5,-1) for k,a in A.items()}
Z=np.nanmean([v[0] for v in st.values()],0)
c=np.array(P['curves']['A2_Schafskaelte'])
d=np.abs(Z-c); print('A2 max diff',d.max(), np.where(d>1e-6)[0])
for k,v in st.items(): print(k, np.isnan(v[0]).sum())
b=np.load('_referee_audit/B1curve.npy'); print('B1 maxdiff',np.nanmax(np.abs(b-np.array(P['curves']['B1_Siebenschlaefer']))))
s=np.load('_referee_audit/buchan_stat.npy'); print('Buchan maxdiff',np.nanmax(np.abs(s-np.array(P['curves']['C_Buchan']))))
