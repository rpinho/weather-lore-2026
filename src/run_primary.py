"""Primary family, twist test, lag scans, per-series detail (FREEZE §3–§6, D1)."""
import json, os, sys
import numpy as np
import pandas as pd
sys.path.insert(0, os.path.dirname(__file__))
import load, lore
from lore import doy, ND, typeA_station, persistence_station, rain_station, shift_p
from family import compute, twist, TYPE_A, B1, RAIN, FEAST

OUT = os.path.join(os.path.dirname(__file__), "..", "results")
T = load.temps(); R = load.rains()
rows, curves = compute(T, R)
tw = twist(rows)

# frozen rank p as secondary
lore.SHIFT_METHOD = "rank"
rows_rank, _ = compute(T, R)
lore.SHIFT_METHOD = "gauss"
for r, rr in zip(rows, rows_rank):
    r["p_rank_secondary"] = rr["p"]

df = pd.DataFrame(rows)
df.to_csv(os.path.join(OUT, "primary.csv"), index=False)

# lag scans (pooled Z at G + k), feast sayings + Buchan
lag = {}
for name in FEAST:
    if name in TYPE_A:
        g = doy(*TYPE_A[name][0])
    elif name == B1[0]:
        g = doy(*B1[1])
    else:
        g = doy(*RAIN[name][0])
    lag[name] = {int(k): float(curves[name][(g + k) % ND]) for k in range(-10, 21)}
lag["C_Buchan"] = {int(k): float(curves["C_Buchan"][k % ND]) for k in range(-10, 21)}
argmax = {k: int(max(v, key=v.get)) for k, v in lag.items()}

# per-series detail at G and J dates
detail = {}
for name, ((m, d), w, sign, js) in TYPE_A.items():
    g = doy(m, d)
    for s in T:
        z, hit, n, mc = typeA_station(s, w, sign)
        for cal, d0 in (("G", g), ("J", (g + js) % ND)):
            detail[f"{name}_{cal}|{s.name}"] = dict(Z=float(z[d0]), hit=float(hit[d0]), n=int(n[d0]),
                                                   contrast_C=float(mc[d0]), p_series=shift_p(z, d0))
name, (m, d), js = B1
for s in T:
    z, r, hit, n = persistence_station(s)
    for cal, d0 in (("G", doy(m, d)), ("J", doy(m, d) + js)):
        detail[f"{name}_{cal}|{s.name}"] = dict(Z=float(z[d0]), r=float(r[d0]), hit=float(hit[d0]),
                                               n=int(n[d0]), p_series=shift_p(z, d0))
for s in R:
    t, diff, hit, n = rain_station(s)
    for name, ((m, d), js) in RAIN.items():
        for cal, d0 in (("G", doy(m, d)), ("J", doy(m, d) + js)):
            detail[f"{name}_{cal}|{s.name}"] = dict(t=float(t[d0]), wetdays_diff=float(diff[d0]),
                                                   hit=float(hit[d0]), n=int(n[d0]), p_series=shift_p(t, d0))

holds = sorted({r["saying"] for r in rows if r["verdict"] == "HOLDS"})
real = sorted({r["saying"] for r in rows if r["verdict"] in ("HOLDS", "REAL BUT WEAK")})
out = dict(rows=rows, twist=tw, lag_scan=lag, lag_argmax=argmax, per_series=detail,
           headline=dict(n_sayings=8, n_hold=len(holds), hold=holds, real_any=real),
           curves={k: [float(x) for x in v] for k, v in curves.items()})
json.dump(out, open(os.path.join(OUT, "primary.json"), "w"), indent=1)
pd.set_option("display.width", 200)
print(df[["test", "doy", "Z", "hit", "effect", "p", "q_BH", "p_holm", "p_rank_secondary", "verdict"]].to_string())
print(json.dumps(dict(twist=tw, argmax=argmax, headline=out["headline"]), indent=1))
