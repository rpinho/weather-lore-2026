"""Core statistics for weather_lore_1212, written from FREEZE.txt.

Every series is put on a 365-day calendar (29 Feb dropped) as one long array
indexed by absolute day = (year - y0) * 365 + doy, NaN where missing.
"""
import datetime as dt
import numpy as np

ND = 365
FLANK = 10


def doy(month, day):
    """0-based day of year on a 365-day (non-leap) calendar."""
    return dt.date(2001, month, day).timetuple().tm_yday - 1


class Series:
    def __init__(self, name, y0, values):
        self.name = name
        self.y0 = y0
        self.v = np.asarray(values, float)
        assert len(self.v) % ND == 0
        self.ny = len(self.v) // ND

    @classmethod
    def from_dict(cls, name, d):
        """d: {(y, m, dd): value}; years spanning min..max year."""
        ys = [k[0] for k in d]
        y0, y1 = min(ys), max(ys)
        v = np.full((y1 - y0 + 1) * ND, np.nan)
        for (y, m, dd), x in d.items():
            if m == 2 and dd == 29:
                continue
            v[(y - y0) * ND + doy(m, dd)] = x
        return cls(name, y0, v)

    def restrict(self, ymin=None, ymax=None):
        ymin = self.y0 if ymin is None else max(ymin, self.y0)
        ymax = self.y0 + self.ny - 1 if ymax is None else min(ymax, self.y0 + self.ny - 1)
        a = (ymin - self.y0) * ND
        b = (ymax - self.y0 + 1) * ND
        return Series(self.name, ymin, self.v[a:b].copy())

    @property
    def years(self):
        return np.arange(self.y0, self.y0 + self.ny)


# ---------------------------------------------------------------- anomalies
def harmonic_design(n, nh=3):
    t = np.arange(n) % ND
    cols = [np.ones(n)]
    for k in range(1, nh + 1):
        cols += [np.cos(2 * np.pi * k * t / ND), np.sin(2 * np.pi * k * t / ND)]
    return np.column_stack(cols)


def harmonic_clim(v, nh=3):
    """Fitted mean + nh annual harmonics, evaluated for every element of v."""
    X = harmonic_design(len(v), nh)
    ok = np.isfinite(v)
    beta, *_ = np.linalg.lstsq(X[ok], v[ok], rcond=None)
    return X @ beta


def anomalies(s: Series):
    return s.v - harmonic_clim(s.v)


def detrended_anomalies(s: Series, run=31, min_days=300):
    """Anomalies minus the 31-yr centred running mean of annual-mean anomalies."""
    a = anomalies(s)
    A = a.reshape(s.ny, ND)
    cnt = np.isfinite(A).sum(1)
    am = np.where(cnt >= min_days, np.nanmean(np.where(np.isfinite(A), A, np.nan), 1), np.nan)
    h = run // 2
    rm = np.full(s.ny, np.nan)
    for i in range(s.ny):
        seg = am[max(0, i - h): i + h + 1]
        if np.isfinite(seg).any():
            rm[i] = np.nanmean(seg)
    rm = np.where(np.isfinite(rm), rm, 0.0)
    return (A - rm[:, None]).ravel()


# ---------------------------------------------------------------- window sums
def _cum(v):
    ok = np.isfinite(v)
    cs = np.concatenate([[0.0], np.cumsum(np.where(ok, v, 0.0))])
    cc = np.concatenate([[0], np.cumsum(ok)])
    return cs, cc


def window_mean(cs, cc, start, length, n):
    """Mean and count over [start, start+length) for an int array of starts; NaN out of range."""
    a = start
    b = start + length
    inr = (a >= 0) & (b <= n)
    a_ = np.clip(a, 0, n)
    b_ = np.clip(b, 0, n)
    s = cs[b_] - cs[a_]
    c = (cc[b_] - cc[a_]).astype(float)
    c = np.where(inr, c, 0.0)
    with np.errstate(invalid="ignore", divide="ignore"):
        m = np.where(c > 0, s / c, np.nan)
    return m, c


def starts_grid(ny):
    """(ny, 365) absolute start positions: year y, start doy d."""
    return np.arange(ny)[:, None] * ND + np.arange(ND)[None, :]


def contrast_matrix(a, ny, w, flank=FLANK, min_frac=0.8):
    """C[y, d] = window mean - mean of both flanks; NaN if window incomplete or flanks < 80%."""
    n = len(a)
    cs, cc = _cum(a)
    P = starts_grid(ny)
    wm, wc = window_mean(cs, cc, P, w, n)
    lm, lc = window_mean(cs, cc, P - flank, flank, n)
    rm, rc = window_mean(cs, cc, P + w, flank, n)
    fc = lc + rc
    with np.errstate(invalid="ignore"):
        fm = (np.where(lc > 0, lm * lc, 0) + np.where(rc > 0, rm * rc, 0)) / np.where(fc > 0, fc, np.nan)
    ok = (wc == w) & (fc >= min_frac * 2 * flank)
    return np.where(ok, wm - fm, np.nan)


def zstat_cols(C):
    """Per column: mean/(sd/sqrt n), hit share >0, n."""
    n = np.isfinite(C).sum(0).astype(float)
    with np.errstate(invalid="ignore", divide="ignore"):
        m = np.nanmean(C, 0)
        sd = np.nanstd(C, 0, ddof=1)
        z = m / (sd / np.sqrt(n))
        hit = np.nansum(C > 0, 0) / n
    return z, hit, n, m


def typeA_station(s: Series, w, sign, flank=FLANK):
    """Arrays over start doy: Z, hit, n, mean contrast (all signed so + = saying)."""
    a = anomalies(s)
    C = sign * contrast_matrix(a, s.ny, w, flank)
    return zstat_cols(C)


# ---------------------------------------------------------------- persistence
def persistence_station(s: Series, pred_len=7, out_len=49, min_frac=0.8):
    """Index = centre doy of the 7-day predictor window. Returns Z, r, hit, n."""
    a = detrended_anomalies(s)
    n = len(a)
    cs, cc = _cum(a)
    half = pred_len // 2
    P = starts_grid(s.ny) - half
    pm, pc = window_mean(cs, cc, P, pred_len, n)
    om, oc = window_mean(cs, cc, P + pred_len, out_len, n)
    ok = (pc == pred_len) & (oc >= min_frac * out_len)
    X = np.where(ok, pm, np.nan)
    Y = np.where(ok, om, np.nan)
    return corr_z(X, Y)


def corr_z(X, Y):
    ok = np.isfinite(X) & np.isfinite(Y)
    nn = ok.sum(0).astype(float)
    Xc = np.where(ok, X, 0.0)
    Yc = np.where(ok, Y, 0.0)
    with np.errstate(invalid="ignore", divide="ignore"):
        mx = Xc.sum(0) / nn
        my = Yc.sum(0) / nn
        dx = np.where(ok, X - mx, 0.0)
        dy = np.where(ok, Y - my, 0.0)
        r = (dx * dy).sum(0) / np.sqrt((dx ** 2).sum(0) * (dy ** 2).sum(0))
        z = np.arctanh(r) * np.sqrt(nn - 3)
        hit = ((np.sign(X) == np.sign(Y)) & ok).sum(0) / nn
    return z, r, hit, nn


def perm_test_r(x, y, nperm=10000, rng=None):
    """One-sided permutation p for r > 0 (years permuted)."""
    rng = np.random.default_rng(0) if rng is None else rng
    ok = np.isfinite(x) & np.isfinite(y)
    x = x[ok] - x[ok].mean()
    y = y[ok] - y[ok].mean()
    r0 = (x @ y) / np.sqrt((x @ x) * (y @ y))
    Yp = np.array([rng.permutation(y) for _ in range(nperm)])
    rp = (Yp @ x) / np.sqrt((x @ x) * (y @ y))
    return r0, (1 + (rp >= r0).sum()) / (1 + nperm), int(ok.sum())


def persistence_xy(s: Series, centre, pred_len=7, out_len=49, min_frac=0.8):
    a = detrended_anomalies(s)
    n = len(a)
    cs, cc = _cum(a)
    P = np.arange(s.ny) * ND + centre - pred_len // 2
    pm, pc = window_mean(cs, cc, P, pred_len, n)
    om, oc = window_mean(cs, cc, P + pred_len, out_len, n)
    ok = (pc == pred_len) & (oc >= min_frac * out_len)
    return np.where(ok, pm, np.nan), np.where(ok, om, np.nan)


# ---------------------------------------------------------------- rain
def rain_station(s: Series, thresh=1.0, out_len=40, min_frac=0.8):
    """Index = doy of the saying day. Welch t (wet-day years minus dry), hit, n."""
    wet = np.where(np.isfinite(s.v), (s.v >= thresh).astype(float), np.nan)
    n = len(wet)
    cs, cc = _cum(wet)
    P = starts_grid(s.ny)
    om, oc = window_mean(cs, cc, P + 1, out_len, n)
    ok = np.isfinite(wet[np.clip(P, 0, n - 1)]) & (oc >= min_frac * out_len) & (P + 1 + out_len <= n)
    pred = np.where(ok, wet[np.clip(P, 0, n - 1)], np.nan)
    out = np.where(ok, om * out_len, np.nan)
    return rain_t(pred, out)


def rain_t(pred, out):
    W = pred == 1
    D = pred == 0
    with np.errstate(invalid="ignore", divide="ignore"):
        nw = W.sum(0).astype(float)
        nd = D.sum(0).astype(float)
        mw = np.where(W, out, 0).sum(0) / nw
        md = np.where(D, out, 0).sum(0) / nd
        vw = np.where(W, (out - mw) ** 2, 0).sum(0) / (nw - 1)
        vd = np.where(D, (out - md) ** 2, 0).sum(0) / (nd - 1)
        t = (mw - md) / np.sqrt(vw / nw + vd / nd)
        med = np.nanmedian(out, 0)
        hit = (W & (out > med)).sum(0) / nw
    t = np.where((nw >= 2) & (nd >= 2), t, np.nan)
    return t, mw - md, hit, nw + nd


# ---------------------------------------------------------------- nulls
def circ_dist(a, b):
    d = np.abs(np.asarray(a) - np.asarray(b)) % ND
    return np.minimum(d, ND - d)


def shift_p(Z, d, lo=16, hi=182, method=None):
    """Calendar-shift p (one-sided, larger = more saying-like).
    method "gauss" (DEVIATIONS D1, the primary test): standardise Z(d) by the mean and
    sd of Z over the null dates, normal upper tail. method "rank": the frozen rank p,
    kept as a secondary because nearby dates are correlated and its tail is anti-conservative."""
    method = method or SHIFT_METHOD
    dd = circ_dist(np.arange(ND), d)
    null = Z[(dd >= lo) & (dd <= hi)]
    null = null[np.isfinite(null)]
    if method == "rank":
        return (1 + (null >= Z[d]).sum()) / (1 + len(null))
    from scipy.stats import norm
    return float(norm.sf((Z[d] - null.mean()) / null.std(ddof=1)))


SHIFT_METHOD = "gauss"


def bh(p):
    p = np.asarray(p, float)
    m = len(p)
    o = np.argsort(p)
    q = np.empty(m)
    prev = 1.0
    for i in range(m - 1, -1, -1):
        prev = min(prev, p[o[i]] * m / (i + 1))
        q[o[i]] = prev
    return q


def holm(p):
    p = np.asarray(p, float)
    m = len(p)
    o = np.argsort(p)
    adj = np.empty(m)
    run = 0.0
    for i, j in enumerate(o):
        run = max(run, min(1.0, (m - i) * p[j]))
        adj[j] = run
    return adj
