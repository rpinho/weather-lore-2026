"""The frozen primary family (FREEZE.txt §3–§6), computed for any set of series."""
import itertools
import numpy as np
from lore import (doy, ND, typeA_station, persistence_station, rain_station,
                  shift_p, bh, holm)

# Type A: name -> (G start (m,d), length, sign, J shift)
TYPE_A = {
    "A1_IceSaints": ((5, 11), 5, -1, 10),
    "A2_Schafskaelte": ((6, 9), 5, -1, 10),
    "A3_Altweibersommer": ((9, 22), 10, +1, 10),
    "A4_Weihnachtstauwetter": ((12, 24), 6, +1, 10),
}
# Type B1 persistence: centre date
B1 = ("B1_Siebenschlaefer", (6, 27), 10)
# Type B2/B3 rain: saying day
RAIN = {"B2_StSwithin": ((7, 15), 11), "B3_Medardus": ((6, 8), 10)}
# Type C Buchan: (start, length, sign)
BUCHAN = [((2, 7), 8, -1), ((4, 11), 4, -1), ((5, 9), 6, -1), ((6, 29), 6, -1),
          ((8, 6), 6, -1), ((11, 6), 8, -1), ((7, 12), 4, +1), ((8, 12), 4, +1),
          ((12, 3), 12, +1)]
BUCHAN_J = 11
FEAST = ["A1_IceSaints", "A4_Weihnachtstauwetter", "B1_Siebenschlaefer",
         "B2_StSwithin", "B3_Medardus"]


def pooled(arrs):
    return np.nanmean(np.vstack(arrs), 0)


def typeA_pooled(temps, w, sign, flank=10):
    out = [typeA_station(s, w, sign, flank) for s in temps]
    return pooled([o[0] for o in out]), pooled([o[1] for o in out]), pooled([o[3] for o in out]), out


def compute(temps, rains, flank=10, shifts=None, thresh=1.0):
    """temps: 4 primary temperature Series; rains: 4 primary rain Series.
    shifts: optional override {name: J shift}. Returns list of result dicts and curves."""
    shifts = shifts or {}
    rows, curves = [], {}
    cacheA = {}

    def A(w, sign):
        k = (w, sign)
        if k not in cacheA:
            cacheA[k] = typeA_pooled(temps, w, sign, flank)
        return cacheA[k]

    for name, ((m, d), w, sign, js) in TYPE_A.items():
        Z, hit, mc, _ = A(w, sign)
        curves[name] = Z
        g = doy(m, d)
        for cal, d0 in (("G", g), ("J", (g + shifts.get(name, js)) % ND)):
            rows.append(dict(test=f"{name}_{cal}", saying=name, cal=cal, doy=int(d0),
                             Z=float(Z[d0]), hit=float(hit[d0]), effect=float(mc[d0]),
                             p=shift_p(Z, d0)))
    # B1
    name, (m, d), js = B1
    out = [persistence_station(s) for s in temps]
    Z = pooled([o[0] for o in out]); hit = pooled([o[2] for o in out]); r = pooled([o[1] for o in out])
    curves[name] = Z
    g = doy(m, d)
    for cal, d0 in (("G", g), ("J", (g + shifts.get(name, js)) % ND)):
        rows.append(dict(test=f"{name}_{cal}", saying=name, cal=cal, doy=int(d0), Z=float(Z[d0]),
                         hit=float(hit[d0]), effect=float(r[d0]), p=shift_p(Z, d0)))
    # B2/B3
    rout = [rain_station(s, thresh) for s in rains]
    Zr = pooled([o[0] for o in rout]); hr = pooled([o[2] for o in rout]); er = pooled([o[1] for o in rout])
    for name, ((m, d), js) in RAIN.items():
        curves[name] = Zr
        g = doy(m, d)
        for cal, d0 in (("G", g), ("J", (g + shifts.get(name, js)) % ND)):
            rows.append(dict(test=f"{name}_{cal}", saying=name, cal=cal, doy=int(d0), Z=float(Zr[d0]),
                             hit=float(hr[d0]), effect=float(er[d0]), p=shift_p(Zr, d0)))
    # C Buchan
    comps = []
    for (m, d), w, sign in BUCHAN:
        Z, hit, mc, _ = A(w, sign)
        comps.append((doy(m, d), Z, hit))
    def bstat(k):
        return np.mean([Z[(d0 + k) % ND] for d0, Z, _ in comps])
    stat = np.array([bstat(k) for k in range(ND)])  # index = offset k mod 365
    curves["C_Buchan"] = stat
    bhit = lambda k: float(np.mean([h[(d0 + k) % ND] for d0, _, h in comps]))
    for cal, k in (("G", 0), ("J", shifts.get("C_Buchan", BUCHAN_J))):
        rows.append(dict(test=f"C_Buchan_{cal}", saying="C_Buchan", cal=cal, doy=int(k),
                         Z=float(stat[k]), hit=bhit(k), effect=np.nan, p=shift_p(stat, k)))
    fam = [r for r in rows if r["test"] != "C_Buchan_J"]
    q = bh([r["p"] for r in fam]); hq = holm([r["p"] for r in fam])
    for r, qq, hh in zip(fam, q, hq):
        r["q_BH"] = float(qq); r["p_holm"] = float(hh)
        r["verdict"] = ("HOLDS" if qq < 0.05 and r["hit"] >= 0.60 else
                        "REAL BUT WEAK" if qq < 0.05 else "NOT SUPPORTED")
    for r in rows:
        if r["test"] == "C_Buchan_J":
            r["q_BH"] = np.nan; r["p_holm"] = np.nan; r["verdict"] = "NEGATIVE CONTROL"
    return rows, curves


def twist(rows):
    by = {r["test"]: r for r in rows}
    D = np.array([by[f"{s}_J"]["Z"] - by[f"{s}_G"]["Z"] for s in FEAST])
    obs = D.mean()
    pats = [np.mean(np.array(sg) * np.abs(D)) for sg in itertools.product([1, -1], repeat=len(D))]
    p = sum(x >= obs - 1e-12 for x in pats) / len(pats)
    j_only = [s for s in FEAST if by[f"{s}_J"]["q_BH"] < 0.05 and by[f"{s}_G"]["q_BH"] >= 0.05]
    c1, c2 = p < 0.05, len(j_only) >= 1
    verdict = "CONFIRMED" if c1 and c2 else "SUGGESTIVE" if (c1 or c2) else "NOT SUPPORTED"
    return dict(D={s: float(x) for s, x in zip(FEAST, D)}, mean_D=float(obs), p_signflip=p,
                J_only=j_only, verdict=verdict)
