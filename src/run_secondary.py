"""Secondary, descriptive checks (FREEZE §8). Never used for verdicts."""
import json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(__file__))
import load, lore
from lore import doy, ND, persistence_station, rain_station, shift_p, typeA_station
from family import compute, TYPE_A, B1, RAIN

OUT = os.path.join(os.path.dirname(__file__), "..", "results")
T = load.temps(); R = load.rains()
T5 = load.temps(False)[4]; P5 = load.rains(False)[4]
res = {}

def brief(rows):
    return {r["test"]: dict(Z=round(r["Z"], 3), hit=round(r["hit"], 3), p=round(r["p"], 4),
                            q=None if r["q_BH"] != r["q_BH"] else round(r["q_BH"], 4),
                            verdict=r["verdict"]) for r in rows}

# 1. periods
for lab, a, b in (("pre1900", None, 1899), ("1900_1960", 1900, 1960), ("1961_2025", 1961, 2025)):
    Tp = [s.restrict(a, b) for s in T if s.y0 <= (b or 9999) and s.y0 + s.ny - 1 >= (a or 0)]
    Rp = [s.restrict(a, b) for s in R if s.y0 <= (b or 9999) and s.y0 + s.ny - 1 >= (a or 0)]
    if not Rp:
        Rp = R  # EWP starts 1931; rain period split only where data exist
    res[f"period_{lab}"] = dict(temp_series=[s.name for s in Tp], rain_series=[s.name for s in Rp],
                                rows=brief(compute(Tp, Rp)[0]))
# 2. Uppsala replacing Stockholm
res["uppsala_for_stockholm"] = brief(compute([T[0], T[1], T5, T[3]], [R[0], R[1], P5, R[3]])[0])
# 3. shifts +8..+13 for all J tests
for k in range(8, 14):
    sh = {n: k for n in list(TYPE_A) + [B1[0]] + list(RAIN)}
    rows = compute(T, R, shifts=sh)[0]
    res[f"shift_{k}"] = {r["test"]: dict(Z=round(r["Z"], 3), p=round(r["p"], 4), verdict=r["verdict"])
                         for r in rows if r["cal"] == "J"}
# 4. flanks
for f in (7, 15):
    res[f"flank_{f}"] = brief(compute(T, R, flank=f)[0])
# 5. wet threshold 0.1 mm
res["wet_0p1mm"] = brief(compute(T, R, thresh=0.1)[0])
# 6. same-season null for B1-B3
rows, curves = compute(T, R)
ss = {}
for r in rows:
    if r["saying"].startswith("B"):
        ss[r["test"]] = round(shift_p(np.array(curves[r["saying"]]), r["doy"], lo=16, hi=75), 4)
res["same_season_null_B"] = ss
# 7. persistence over the whole year: is late June/early July special?
out = [persistence_station(s) for s in T]
r_all = np.nanmean(np.vstack([o[1] for o in out]), 0)
h_all = np.nanmean(np.vstack([o[2] for o in out]), 0)
months = {m: [doy(m, 1), doy(m, 28)] for m in range(1, 13)}
res["persistence_year"] = dict(
    r_mean_all_dates=float(np.nanmean(r_all)), hit_mean_all_dates=float(np.nanmean(h_all)),
    r_G=float(r_all[doy(6, 27)]), r_J=float(r_all[doy(7, 7)]),
    hit_G=float(h_all[doy(6, 27)]), hit_J=float(h_all[doy(7, 7)]),
    rank_of_J_r_among_365=int((r_all > r_all[doy(7, 7)]).sum() + 1),
    hit_by_month={m: float(np.nanmean(h_all[a:b])) for m, (a, b) in months.items()},
    r_by_month={m: float(np.nanmean(r_all[a:b])) for m, (a, b) in months.items()})
# 8. literal St Swithin: wet on >= 36 of the 40 days after a wet 15 Jul (and Medardus)
lit = {}
for s in R + [P5]:
    wet = np.where(np.isfinite(s.v), (s.v >= 1.0).astype(float), np.nan).reshape(s.ny, ND)
    nxt = np.vstack([wet[:, 1:], np.full((1, ND - 1), np.nan)])  # unused guard
    full = np.concatenate([wet.ravel(), np.full(ND, np.nan)])
    for name, ((m, d), js) in RAIN.items():
        for cal, d0 in (("G", doy(m, d)), ("J", doy(m, d) + js)):
            yrs_wet = 0; hits = 0; counts = []
            for y in range(s.ny):
                p = y * ND + d0
                if full[p] == 1:
                    seg = full[p + 1:p + 41]
                    if np.isfinite(seg).sum() >= 32:
                        yrs_wet += 1
                        c = np.nansum(seg); counts.append(c)
                        hits += c >= 36
            lit[f"{name}_{cal}|{s.name}"] = dict(wet_on_day_years=yrs_wet, years_ge36_wet=int(hits),
                                                 max_wet_days=float(max(counts)) if counts else None,
                                                 mean_wet_days=float(np.mean(counts)) if counts else None)
res["literal_40_days"] = lit
# 9. per-series Ice Saints contrast in °C for every series incl. Uppsala
ice = {}
for s in T + [T5]:
    z, hit, n, mc = typeA_station(s, 5, -1)
    ice[s.name] = dict(G_cold_contrast_C=float(mc[doy(5, 11)]), J_cold_contrast_C=float(mc[doy(5, 21)]),
                       hit_G=float(hit[doy(5, 11)]), n=int(n[doy(5, 11)]))
res["ice_saints_per_series"] = ice
json.dump(res, open(os.path.join(OUT, "secondary.json"), "w"), indent=1)

# compact print
for k, v in res.items():
    if isinstance(v, dict) and "rows" in v:
        v = v["rows"]
    if isinstance(v, dict) and all(isinstance(x, dict) and "verdict" in x for x in v.values()):
        nz = {t: x for t, x in v.items() if x["verdict"] not in ("NOT SUPPORTED", "NEGATIVE CONTROL")}
        lowp = {t: x["p"] for t, x in v.items() if x["p"] < 0.05}
        print(k, "non-null verdicts:", nz or "none", "| p<0.05:", lowp)
    else:
        print(k, json.dumps(v)[:900])
