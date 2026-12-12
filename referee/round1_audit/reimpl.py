"""Independent re-implementation from FREEZE.txt only (referee)."""
import numpy as np, datetime as dt, json, sys
from scipy import stats
R='data/raw/'
YMAX=2025
def doy(m,d): return (dt.date(2001,m,d)-dt.date(2001,1,1)).days

def to_mat(recs):
    # recs: list of (y,m,d,val)
    ys=[r[0] for r in recs]; y0,y1=min(ys),max(ys)
    M=np.full((y1-y0+1,365),np.nan)
    for y,m,d,v in recs:
        if m==2 and d==29: continue
        M[y-y0,doy(m,d)]=v
    return y0,M

def metoffice(f):
    recs=[]
    for l in open(f,encoding='latin-1'):
        p=l.split()
        if len(p)==2 and len(p[0])==10 and p[0][4]=='-':
            y,m,d=map(int,p[0].split('-'))
            if y>YMAX: continue
            v=float(p[1]); recs.append((y,m,d,np.nan if v<-90 else v))
    return trim(*to_mat(recs))

def eca(f):
    recs=[]
    for l in open(f,encoding='latin-1'):
        p=l.split(',')
        if len(p)==5 and p[2].strip().isdigit():
            s=p[2].strip(); y,m,d=int(s[:4]),int(s[4:6]),int(s[6:])
            if y>YMAX: continue
            v=int(p[3]); q=int(p[4])
            recs.append((y,m,d,v/10 if (q==0 and v!=-9999) else np.nan))
    return trim(*to_mat(recs))

def trim(y0,M):
    ok=np.where(np.isfinite(M).any(1))[0]
    return y0+ok[0], M[ok[0]:ok[-1]+1]

def anom(M):
    ny=M.shape[0]; t=np.tile(np.arange(365),ny); v=M.ravel()
    X=[np.ones_like(t,float)]
    for k in (1,2,3): X+= [np.cos(2*np.pi*k*t/365),np.sin(2*np.pi*k*t/365)]
    X=np.array(X).T; ok=np.isfinite(v)
    b=np.linalg.lstsq(X[ok],v[ok],rcond=None)[0]
    return (v-X@b).reshape(M.shape)

def detrend(A):
    am=np.array([np.nanmean(r) if np.isfinite(r).sum()>=300 else np.nan for r in A])
    ny=len(am); rm=np.zeros(ny)
    for i in range(ny):
        s=am[max(0,i-15):i+16]
        rm[i]=np.nanmean(s) if np.isfinite(s).any() else 0.0
    return A-rm[:,None]

def seg(flat, start, L):
    """values flat[start:start+L] per row-start array -> (ny,L) with NaN out of range"""
    n=len(flat); idx=start[:,None]+np.arange(L)[None,:]
    out=np.full(idx.shape,np.nan); ok=(idx>=0)&(idx<n)
    out[ok]=flat[idx[ok]]; return out

def contrast_all(A,w,sign,flank=10):
    ny=A.shape[0]; f=A.ravel(); Z=np.zeros(365); H=np.zeros(365); E=np.zeros(365); N=np.zeros(365)
    base=np.arange(ny)*365
    C=np.full((ny,365),np.nan)
    for d in range(365):
        st=base+d
        W=seg(f,st,w); L=seg(f,st-flank,flank); Rr=seg(f,st+w,flank)
        F=np.concatenate([L,Rr],1)
        ok=np.isfinite(W).all(1)&(np.isfinite(F).sum(1)>=0.8*2*flank)
        c=np.where(ok, W.mean(1)-np.nanmean(np.where(np.isfinite(F),F,np.nan),1), np.nan)
        C[:,d]=sign*c
    n=np.isfinite(C).sum(0); m=np.nanmean(C,0); sd=np.nanstd(C,0,ddof=1)
    return m/(sd/np.sqrt(n)), np.nansum(C>0,0)/n, m, n

def persist_all(A):
    D=detrend(A); f=D.ravel(); ny=D.shape[0]; base=np.arange(ny)*365
    Z=np.full(365,np.nan); r_=Z.copy(); h=Z.copy(); N=Z.copy()
    for d in range(365):
        P=seg(f,base+d-3,7); O=seg(f,base+d+4,49)
        ok=np.isfinite(P).all(1)&(np.isfinite(O).sum(1)>=0.8*49)
        x=P[ok].mean(1); y=np.nanmean(O[ok],1)
        r=np.corrcoef(x,y)[0,1]; n=ok.sum()
        Z[d]=np.arctanh(r)*np.sqrt(n-3); r_[d]=r; h[d]=np.mean(np.sign(x)==np.sign(y)); N[d]=n
    return Z,r_,h,N

def rain_all(M,thr=1.0):
    W=np.where(np.isfinite(M),(M>=thr).astype(float),np.nan); f=W.ravel(); ny=W.shape[0]; base=np.arange(ny)*365
    T=np.full(365,np.nan); diff=T.copy(); h=T.copy(); N=T.copy()
    for d in range(365):
        p=seg(f,base+d,1)[:,0]; O=seg(f,base+d+1,40)
        ok=np.isfinite(p)&(np.isfinite(O).sum(1)>=32)
        cnt=np.nanmean(O[ok],1)*40; pp=p[ok]
        a=cnt[pp==1]; b=cnt[pp==0]
        T[d]=stats.ttest_ind(a,b,equal_var=False).statistic; diff[d]=a.mean()-b.mean()
        h[d]=np.mean(a>np.median(cnt)); N[d]=ok.sum()
    return T,diff,h,N

def cd(a,b):
    x=abs(a-b)%365; return np.minimum(x,365-x)
def pvals(Z,d):
    dd=cd(np.arange(365),d); nl=Z[(dd>=16)&(dd<=182)]
    rank=(1+(nl>=Z[d]).sum())/(1+len(nl))
    g=stats.norm.sf((Z[d]-nl.mean())/nl.std(ddof=1))
    return rank,g

if __name__=='__main__':
    T={'HadCET':metoffice(R+'HadCET_meantemp_daily_totals.txt'),
       'Praha':eca(R+'eca_tg/TG_STAID000027.txt'),'Stockholm':eca(R+'eca_tg/TG_STAID000010.txt'),
       'Milan':eca(R+'eca_tg/TG_STAID000173.txt')}
    P={'EWP':metoffice(R+'HadEWP_daily_totals.txt'),'Praha':eca(R+'eca_rr/RR_STAID000027.txt'),
       'Stockholm':eca(R+'eca_rr/RR_STAID000010.txt'),'Milan':eca(R+'eca_rr/RR_STAID000173.txt')}
    for k,(y0,M) in list(T.items())+list(P.items()): print(k,y0,y0+len(M)-1)
    A={k:anom(M) for k,(y0,M) in T.items()}
    np.save('_referee_audit/anoms.npy',A,allow_pickle=True)
    out={}
    cache={}
    def typeA(w,s):
        if (w,s) not in cache: cache[(w,s)]={k:contrast_all(a,w,s) for k,a in A.items()}
        return cache[(w,s)]
    specs={'A1':((5,11),5,-1),'A2':((6,9),5,-1),'A3':((9,22),10,1),'A4':((12,24),6,1)}
    res={}
    for nm,((m,d),w,s) in specs.items():
        st=typeA(w,s); Zp=np.nanmean([v[0] for v in st.values()],0)
        Hp=np.nanmean([v[1] for v in st.values()],0); Ep=np.nanmean([v[2] for v in st.values()],0)
        for cal,d0 in (('G',doy(m,d)),('J',(doy(m,d)+10)%365)):
            res[f'{nm}_{cal}']=dict(Z=Zp[d0],hit=Hp[d0],eff=Ep[d0],p_rank_gauss=pvals(Zp,d0),
               per={k:(v[0][d0],v[2][d0],int(v[3][d0])) for k,v in st.items()})
        res[nm+'_sdZnull']=float(np.std(Zp))
    ps={k:persist_all(a) for k,a in A.items()}
    Zp=np.nanmean([v[0] for v in ps.values()],0); rp=np.nanmean([v[1] for v in ps.values()],0); hp=np.nanmean([v[2] for v in ps.values()],0)
    for cal,d0 in (('G',doy(6,27)),('J',doy(6,27)+10)):
        res[f'B1_{cal}']=dict(Z=Zp[d0],r=rp[d0],hit=hp[d0],p_rank_gauss=pvals(Zp,d0),per={k:(v[0][d0],v[1][d0],int(v[3][d0])) for k,v in ps.items()})
    np.save('_referee_audit/B1curve.npy',Zp)
    rs={k:rain_all(M) for k,(y0,M) in P.items()}
    Zr=np.nanmean([v[0] for v in rs.values()],0); dr=np.nanmean([v[1] for v in rs.values()],0); hr=np.nanmean([v[2] for v in rs.values()],0)
    for nm,(m,d),js in (('B2',(7,15),11),('B3',(6,8),10)):
        for cal,d0 in (('G',doy(m,d)),('J',doy(m,d)+js)):
            res[f'{nm}_{cal}']=dict(Z=Zr[d0],diff=dr[d0],hit=hr[d0],p_rank_gauss=pvals(Zr,d0),per={k:(v[0][d0],v[1][d0],int(v[3][d0])) for k,v in rs.items()})
    B=[((2,7),8,-1),((4,11),4,-1),((5,9),6,-1),((6,29),6,-1),((8,6),6,-1),((11,6),8,-1),((7,12),4,1),((8,12),4,1),((12,3),12,1)]
    comps=[]
    for (m,d),w,s in B:
        st=typeA(w,s); comps.append((doy(m,d),np.nanmean([v[0] for v in st.values()],0),np.nanmean([v[1] for v in st.values()],0)))
    stat=np.array([np.mean([Z[(d0+k)%365] for d0,Z,_ in comps]) for k in range(365)])
    for cal,k in (('G',0),('J',11)):
        res[f'C_{cal}']=dict(Z=stat[k],hit=np.mean([h[(d0+k)%365] for d0,_,h in comps]),p_rank_gauss=pvals(stat,k))
    np.save('_referee_audit/buchan_stat.npy',stat)
    def conv(o):
        if isinstance(o,dict): return {k:conv(v) for k,v in o.items()}
        if isinstance(o,(tuple,list)): return [conv(v) for v in o]
        return float(o)
    json.dump(conv(res),open('_referee_audit/reimpl.json','w'),indent=1)
    for k,v in res.items():
        if isinstance(v,dict): print(k, {kk:(np.round(vv,4) if not isinstance(vv,dict) else {a:np.round(b,3) for a,b in vv.items()}) for kk,vv in v.items()})
        else: print(k,v)
