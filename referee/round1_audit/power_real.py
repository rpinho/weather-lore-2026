import sys,json,numpy as np
sys.path.insert(0,'_referee_audit/scripts')
from reimpl import *
from scipy import stats
T={'HadCET':metoffice(R+'HadCET_meantemp_daily_totals.txt'),'Praha':eca(R+'eca_tg/TG_STAID000027.txt'),
   'Stockholm':eca(R+'eca_tg/TG_STAID000010.txt'),'Milan':eca(R+'eca_tg/TG_STAID000173.txt')}
prim=json.load(open('results/primary.json'))['rows']
others=[r['p'] for r in prim if r['test'] not in ('A1_IceSaints_G','C_Buchan_J')]
def bhq(p):
    p=np.asarray(p); m=len(p); o=np.argsort(p); q=np.empty(m); prev=1
    for i in range(m-1,-1,-1): prev=min(prev,p[o[i]]*m/(i+1)); q[o[i]]=prev
    return q
d0=doy(5,11); rng=np.random.default_rng(5)
out=[]
for mode in ('all','half'):
  for amp in (0.1,0.2,0.3,0.5,0.75,1.0,1.5,2.0):
    st={}
    for k,(y0,M) in T.items():
        M2=M.copy()
        if mode=='all': M2[:,d0:d0+5]-=amp
        else:
            sel=rng.random(len(M2))<0.5; M2[sel,d0:d0+5]-=amp
        st[k]=contrast_all(anom(M2),5,-1)
    Z=np.nanmean([v[0] for v in st.values()],0); H=np.nanmean([v[1] for v in st.values()],0)
    rk,g=pvals(Z,d0); q=bhq([g]+others)[0]
    verdict='HOLDS' if q<0.05 and H[d0]>=0.6 else 'REAL BUT WEAK' if q<0.05 else 'NOT SUPPORTED'
    row=dict(mode=mode,amp=amp,Z=round(float(Z[d0]),2),hit=round(float(H[d0]),3),p=float(g),q=round(float(q),4),verdict=verdict)
    print(row); out.append(row)
json.dump(out,open('_referee_audit/power_real.json','w'),indent=1)
