import sys, os, json, time, numpy as np
sys.path.insert(0, '_referee_audit/src_copy')
import load, lore
from family import compute
from synth import FastTempModel, RainModel
NSIM=int(os.environ.get('NSIM',300))
rng=np.random.default_rng(777)
T=load.temps(); R=load.rains()
tm=FastTempModel(T); rms=[RainModel(s) for s in R]
rain_sets=[m.draw_batch(rng,NSIM) for m in rms]
out={'gauss':[], 'rank':[], 'sdnull':[]}
t0=time.time()
for k in range(NSIM):
    ts=tm.draw(rng); rs=[rain_sets[i][k] for i in range(len(R))]
    for meth in ('gauss','rank'):
        lore.SHIFT_METHOD=meth
        rows,curves=compute(ts,rs)
        out[meth].append({r['test']:(r['p'],r.get('q_BH',np.nan)) for r in rows})
    out['sdnull'].append({k2:float(np.std(v)) for k2,v in curves.items()})
    if k%25==0: print(k,time.time()-t0,flush=True)
res={}
for meth in ('gauss','rank'):
    tests=list(out[meth][0])
    res[meth]=dict(fp05={t:float(np.mean([o[t][0]<0.05 for o in out[meth]])) for t in tests},
                   fp01={t:float(np.mean([o[t][0]<0.01 for o in out[meth]])) for t in tests},
                   anyBH=float(np.mean([any(o[t][1]<0.05 for t in tests if t!='C_Buchan_J') for o in out[meth]])))
res['sdnull_mean']={k2:float(np.mean([o[k2] for o in out['sdnull']])) for k2 in out['sdnull'][0]}
res['nsim']=NSIM
json.dump(res,open('_referee_audit/c2_both.json','w'),indent=1)
print(json.dumps(res,indent=1))
