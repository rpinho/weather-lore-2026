import sys,json,numpy as np
sys.path.insert(0,'_referee_audit/scripts')
from reimpl import *
T={'HadCET':metoffice(R+'HadCET_meantemp_daily_totals.txt'),'Praha':eca(R+'eca_tg/TG_STAID000027.txt'),
   'Stockholm':eca(R+'eca_tg/TG_STAID000010.txt'),'Milan':eca(R+'eca_tg/TG_STAID000173.txt')}
B=[((2,7),8,-1),((4,11),4,-1),((5,9),6,-1),((6,29),6,-1),((8,6),6,-1),((11,6),8,-1),((7,12),4,1),((8,12),4,1),((12,3),12,1)]
def buchan(sub):
    comps=[]
    for (m,d),w,s in B:
        st={k:contrast_all(anom(M),w,s) for k,M in sub.items()}
        comps.append((doy(m,d),np.nanmean([v[0] for v in st.values()],0),[ (k,v[0][doy(m,d)]) for k,v in st.items()]))
    stat=np.array([np.mean([Z[(d0+k)%365] for d0,Z,_ in comps]) for k in range(365)])
    return stat,comps
for lab,(a,b) in {'pre1900':(0,1899),'all':(0,2025),'post1900':(1900,2025)}.items():
    sub={}
    for k,(y0,M) in T.items():
        ys=np.arange(y0,y0+len(M)); sel=(ys>=a)&(ys<=b); sub[k]=M[sel]
    stat,comps=buchan(sub)
    print(lab,'Z',round(stat[0],3),'rank,gauss p',pvals(stat,0),'naive z (9 indep spells, sd 1/3)',round(stat[0]*3,2))
    if lab=='pre1900':
        for (mm,_,_),(d0,Z,per) in zip(B,comps): print('  spell',mm,'pooledZ',round(Z[d0],2),[ (k,round(float(z),2)) for k,z in per])
# Seven Sleepers
A={k:anom(M) for k,(y0,M) in T.items()}
ps={k:persist_all(a) for k,a in A.items()}
r=np.nanmean([v[1] for v in ps.values()],0); h=np.nanmean([v[2] for v in ps.values()],0)
j=doy(7,7); dd=cd(np.arange(365),j)
print('dates with higher r',(r>r[j]).sum(),' outside +-15:',((r>r[j])&(dd>=16)).sum(),' higher hit',(h>h[j]).sum(),' outside +-15:',((h>h[j])&(dd>=16)).sum(), 'mean hit',h.mean(), 'r J',r[j],'hit J',h[j])
