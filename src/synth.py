"""Synthetic series with no planted features (FREEZE.txt §7 C2)."""
import numpy as np
from lore import Series, ND, harmonic_clim, harmonic_design


class TempModel:
    """Station: 3-harmonic clim, 3-harmonic seasonal sd, AR(1) phi; joint innovations."""

    def __init__(self, temps):
        self.temps = temps
        self.y0 = min(s.y0 for s in temps)
        self.y1 = max(s.y0 + s.ny - 1 for s in temps)
        self.n = (self.y1 - self.y0 + 1) * ND
        self.clim, self.sd, self.phi, self.mask = [], [], [], []
        E = np.full((len(temps), self.n), np.nan)
        for i, s in enumerate(temps):
            off = (s.y0 - self.y0) * ND
            v = np.full(self.n, np.nan)
            v[off:off + len(s.v)] = s.v
            c = harmonic_clim(v)
            a = v - c
            var = harmonic_clim(a ** 2)
            sd = np.sqrt(np.clip(var, 1e-3, None))
            z = a / sd
            ok = np.isfinite(z[1:]) & np.isfinite(z[:-1])
            phi = np.corrcoef(z[1:][ok], z[:-1][ok])[0, 1]
            e = np.full(self.n, np.nan)
            e[1:] = z[1:] - phi * z[:-1]
            E[i] = e / np.sqrt(1 - phi ** 2)
            self.clim.append(c); self.sd.append(sd); self.phi.append(phi)
            self.mask.append(np.isfinite(v))
        ok = np.isfinite(E).all(0)
        self.R = np.corrcoef(E[:, ok])
        self.L = np.linalg.cholesky(self.R)

    def draw(self, rng, inject=None):
        k = len(self.temps)
        eps = self.L @ rng.standard_normal((k, self.n))
        out = []
        for i, s in enumerate(self.temps):
            phi = self.phi[i]
            z = np.empty(self.n)
            z[0] = eps[i, 0]
            c = np.sqrt(1 - phi ** 2)
            e = eps[i]
            for t in range(1, self.n):
                z[t] = phi * z[t - 1] + c * e[t]
            v = self.clim[i] + self.sd[i] * z
            v[~self.mask[i]] = np.nan
            off = (s.y0 - self.y0) * ND
            v = v[off:off + len(s.v)]
            if inject is not None:
                v = inject(v, s.ny, rng)
            out.append(Series(s.name + "_syn", s.y0, v))
        return out


def _ar_fast(phi, e):
    from scipy.signal import lfilter
    return lfilter([np.sqrt(1 - phi ** 2)], [1, -phi], e)


class FastTempModel(TempModel):
    def draw(self, rng, inject=None):
        k = len(self.temps)
        eps = self.L @ rng.standard_normal((k, self.n))
        out = []
        for i, s in enumerate(self.temps):
            z = _ar_fast(self.phi[i], eps[i])
            v = self.clim[i] + self.sd[i] * z
            v[~self.mask[i]] = np.nan
            off = (s.y0 - self.y0) * ND
            v = v[off:off + len(s.v)].copy()
            if inject is not None:
                v = inject(v, s.ny, rng)
            out.append(Series(s.name + "_syn", s.y0, v))
        return out


class RainModel:
    """First-order two-state Markov chain, 3-harmonic seasonal p01, p11; amounts 0/2 mm."""

    def __init__(self, s: Series, thresh=1.0):
        self.s = s
        w = np.where(np.isfinite(s.v), (s.v >= thresh).astype(float), np.nan)
        prev, cur = w[:-1], w[1:]
        doy = np.arange(1, len(w)) % ND
        p01 = np.full(ND, np.nan); p11 = np.full(ND, np.nan)
        for d in range(ND):
            m = doy == d
            a = m & (prev == 0) & np.isfinite(cur)
            b = m & (prev == 1) & np.isfinite(cur)
            p01[d] = cur[a].mean() if a.any() else np.nan
            p11[d] = cur[b].mean() if b.any() else np.nan
        X = harmonic_design(ND)
        self.p01 = np.clip(X @ np.linalg.lstsq(X[np.isfinite(p01)], p01[np.isfinite(p01)], rcond=None)[0], .01, .99)
        self.p11 = np.clip(X @ np.linalg.lstsq(X[np.isfinite(p11)], p11[np.isfinite(p11)], rcond=None)[0], .01, .99)
        self.mask = np.isfinite(s.v)

    def draw_batch(self, rng, nsim):
        n = len(self.s.v)
        u = rng.random((n, nsim))
        w = np.zeros((n, nsim), bool)
        doy = np.arange(n) % ND
        for t in range(1, n):
            p = np.where(w[t - 1], self.p11[doy[t]], self.p01[doy[t]])
            w[t] = u[t] < p
        out = []
        for j in range(nsim):
            v = np.where(w[:, j], 2.0, 0.0)
            v[~self.mask] = np.nan
            out.append(Series(self.s.name + "_syn", self.s.y0, v))
        return out

    def draw(self, rng):
        n = len(self.s.v)
        u = rng.random(n)
        w = np.zeros(n)
        doy = np.arange(n) % ND
        for t in range(1, n):
            p = self.p11[doy[t]] if w[t - 1] else self.p01[doy[t]]
            w[t] = u[t] < p
        v = np.where(w > 0, 2.0, 0.0)
        v[~self.mask] = np.nan
        return Series(self.s.name + "_syn", self.s.y0, v)
