import io,json,numpy as np,pandas as pd
def rd(f):
    L=[l for l in open(f,encoding='latin-1') if l.count(',')==4 and l.split(',')[2].strip().isdigit()]
    d=pd.read_csv(io.StringIO(''.join(L)),header=None,names=['st','sou','date','val','q']); d['y']=d.date//10000; return d
d=rd('data/raw/eca_tg/TG_STAID000010.txt')
t=d[(d.y>=1855)&(d.y<=1905)].groupby(['y','sou']).size().unstack(fill_value=0); print(t.head(12)); print(t.tail(4))
m=rd('data/raw/eca_tg/TG_STAID000173.txt'); print(m[(m.y>=2000)&(m.q==0)].groupby(['y','sou']).size().unstack(fill_value=0))
p=rd('data/raw/eca_tg/TG_STAID000027.txt'); print('Prague nonvalid by year',p[p.q!=0].groupby('y').size().to_dict())
for f in ['data/raw/HadCET_meantemp_daily_totals.txt','data/raw/HadEWP_daily_totals.txt']:
    x=pd.read_csv(f,sep=r'\s+',skiprows=lambda i:False,comment=None,header=None,names=['d','v'],on_bad_lines='skip',engine='python')
    x=x[x.d.str.match(r'^\d{4}-')]; x['v']=x.v.astype(float); x['y']=x.d.str[:4].astype(int)
    x=x[x.y<=2025]; print(f,'min',x.v.min(),'max',x.v.max(),'n<-90',(x.v<-90).sum(),'years',x.y.min(),x.y.max(), 'n per yr min',x.groupby('y').size().min())
s=json.load(open('results/secondary.json'))
for k,v in s['literal_40_days'].items():
    if 'StSwithin_G' in k: print(k,v)
print(s['period_pre1900']['rows']['C_Buchan_G'], s['period_pre1900']['temp_series'])
print({k:s[k]['rows']['C_Buchan_G'] for k in ('period_1900_1960','period_1961_2025')})
