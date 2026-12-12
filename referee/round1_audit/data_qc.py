import pandas as pd, numpy as np, sys
R='data/raw/'
def eca(p):
    d=pd.read_csv(p,skiprows=lambda i: False, header=None, comment=None, engine='python', on_bad_lines='skip', sep=',')
    return d
import io
for v in ['tg','rr']:
    for st in ['27','10','173','426']:
        f=f'{R}eca_{v}/{v.upper()}_STAID{int(st):06d}.txt'
        lines=[l for l in open(f,encoding='latin-1') if l.strip()[:1].isdigit() and l.count(',')==4]
        d=pd.read_csv(io.StringIO(''.join(lines)),header=None,names=['st','sou','date','val','q'])
        d['y']=d.date//10000
        print(f, d.y.min(), d.y.max())
        print(' Q counts', d.q.value_counts().to_dict())
        g=d.groupby('sou').agg(y0=('y','min'),y1=('y','max'),n=('y','size'))
        print(g.to_string())
        # nonvalid per year spans
        bad=d[d.q!=0].groupby('y').size()
        big=bad[bad>30]
        print(' years with >30 nonvalid:', list(big.index)[:40], '... total', len(big))
        if v=='rr':
            dd=d[(d.q==0)]
            # fraction of trace/ precision: values reported resolution
            for per in [(1700,1850),(1850,1900),(1900,1960),(1961,2030)]:
                x=dd[(dd.y>=per[0])&(dd.y<per[1])].val
                if len(x): print(' ',per,'wet>=1mm frac',round((x>=10).mean(),3),'zero frac',round((x==0).mean(),3), 'n',len(x))
