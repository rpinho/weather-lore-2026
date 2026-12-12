"""Controls C1–C3 (FREEZE.txt §7). Run before any primary result."""
import json, os, sys, time
import numpy as np
from scipy import stats
sys.path.insert(0, os.path.dirname(__file__))
import load
from lore import doy, persistence_xy, perm_test_r, contrast_matrix, anomalies, typeA_station, shift_p, bh
from family import compute, typeA_pooled
from synth import FastTempModel, RainModel

OUT = os.path.join(os.path.dirname(__file__), "..", "results")
os.makedirs(OUT, exist_ok=True)
NSIM = int(os.environ.get("NSIM", 200))
rng = np.random.default_rng(20261212)
T = load.temps(); R = load.rains()
res = {"series": {s.name: [int(s.y0), int(s.y0 + s.ny - 1)] for s in T + R}}

# ---- C1
c1 = {}
for cal, centre in (("J", doy(6, 27) + 10), ("G", doy(6, 27))):
    per = {}
    for s in T:
        x, y = persistence_xy(s, centre)
        r, p, n = perm_test_r(x, y, 10000, np.random.default_rng(1))
        hit = float(np.mean(np.sign(x[np.isfinite(x) & np.isfinite(y)]) == np.sign(y[np.isfinite(x) & np.isfinite(y)])))
        per[s.name] = dict(r=float(r), p_perm=float(p), n=n, hit=hit)
    zs = [stats.norm.isf(v["p_perm"]) for v in per.values()]
    pst = float(stats.norm.sf(np.sum(zs) / np.sqrt(len(zs))))
    npos = sum(v["r"] > 0 for v in per.values())
    c1[cal] = dict(per_station=per, stouffer_p=pst, n_positive=npos)
c1["PASS"] = bool(c1["J"]["n_positive"] >= 3 and c1["J"]["stouffer_p"] < 0.01)
res["C1"] = c1
print("C1", json.dumps(c1, indent=1))

# ---- C2 / C3
tm = FastTempModel(T)
rms = [RainModel(s) for s in R]
t0 = time.time()
rain_sets = [m.draw_batch(rng, NSIM) for m in rms]
print("rain synth", time.time() - t0)
tail = []; P = []; naive = {s.name: [] for s in T}; anyBH = []
inj5 = []; inj10 = []
ice = doy(5, 11)
for k in range(NSIM):
    ts = tm.draw(rng)
    rs = [rain_sets[i][k] for i in range(len(R))]
    rows, _ = compute(ts, rs)
    P.append({r["test"]: r["p"] for r in rows})
    tail.append({r["test"]: r["p"] < 0.005 for r in rows})
    anyBH.append(any(r["q_BH"] < 0.05 for r in rows if r["test"] != "C_Buchan_J"))
    # C2a naive: most extreme 5-day contrast in the multi-year mean, plain t-test
    for s in ts:
        C = contrast_matrix(anomalies(s), s.ny, 5)
        mc = np.nanmean(C, 0)
        dstar = int(np.nanargmax(np.abs(mc)))
        c = C[:, dstar]; c = c[np.isfinite(c)]
        naive[s.name[:-4]].append(float(stats.ttest_1samp(c, 0).pvalue))
    # C3 injection
    def inj_all(v, ny, r):
        V = v.reshape(ny, 365).copy(); V[:, ice:ice + 5] -= 0.5; return V.ravel()
    def inj_half(v, ny, r):
        V = v.reshape(ny, 365).copy(); m = r.random(ny) < 0.5; V[m, ice:ice + 5] -= 1.0; return V.ravel()
    for inj, store in ((inj_all, inj5), (inj_half, inj10)):
        ts2 = tm.draw(rng, inject=inj)
        Z, *_ = typeA_pooled(ts2, 5, -1)
        store.append(shift_p(Z, ice))
    if k % 20 == 0:
        print(k, time.time() - t0, flush=True)

tests = list(P[0])
fp = {t: float(np.mean([p[t] < 0.05 for p in P])) for t in tests}
c2b_ok = all(0.02 <= v <= 0.09 for v in fp.values())
res["C2"] = dict(nsim=NSIM, fp_rate=fp, any_BH_share=float(np.mean(anyBH)),
                 tail_rate_p_lt_0p005={t: float(np.mean([x[t] for x in tail])) for t in tests},
                 shift_method=__import__("lore").SHIFT_METHOD,
                 naive_rate={k: float(np.mean(np.array(v) < 0.05)) for k, v in naive.items()},
                 PASS=bool(c2b_ok and np.mean(anyBH) <= 0.08),
                 ar1_phi={s.name: float(p) for s, p in zip(T, tm.phi)})
res["C3"] = dict(power_minus0p5_all_years=float(np.mean(np.array(inj5) < 0.05)),
                 power_minus1p0_half_years=float(np.mean(np.array(inj10) < 0.05)))
res["C3"]["PASS"] = res["C3"]["power_minus0p5_all_years"] >= 0.80
json.dump(res, open(os.path.join(OUT, os.environ.get("CTRL_OUT", "controls.json")), "w"), indent=1)
print(json.dumps({k: res[k] for k in ("C2", "C3")}, indent=1))
