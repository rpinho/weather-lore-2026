"""Loaders for the frozen series (FREEZE.txt §1). Years after 2025 excluded."""
import os
import re
import numpy as np
from lore import Series

RAW = os.path.join(os.path.dirname(__file__), "..", "data", "raw")
YMAX = 2025


def _metoffice(path, name):
    d = {}
    with open(path, encoding="latin-1") as f:
        for line in f:
            m = re.match(r"\s*(\d{4})-(\d{2})-(\d{2})\s+(-?[\d.]+)", line)
            if m:
                y, mo, dd = int(m[1]), int(m[2]), int(m[3])
                v = float(m[4])
                if v <= -99:
                    v = np.nan
                d[(y, mo, dd)] = v
    return Series.from_dict(name, d).restrict(ymax=YMAX)


def _eca(path, name, col, scale=0.1, ymin=None):
    d = {}
    with open(path, encoding="latin-1") as f:
        for line in f:
            parts = [p.strip() for p in line.split(",")]
            if len(parts) != 5 or not parts[2].isdigit():
                continue
            date, val, q = parts[2], int(parts[3]), int(parts[4])
            y, mo, dd = int(date[:4]), int(date[4:6]), int(date[6:])
            d[(y, mo, dd)] = val * scale if q == 0 and val != -9999 else np.nan
    s = Series.from_dict(name, d).restrict(ymax=YMAX)
    # trim leading/trailing all-missing years
    A = np.isfinite(s.v.reshape(s.ny, 365)).any(1)
    ys = s.years[A]
    return s.restrict(ymin=max(ys.min(), ymin or 0), ymax=ys.max())


def temps(primary=True):
    t = [
        _metoffice(os.path.join(RAW, "HadCET_meantemp_daily_totals.txt"), "T1_HadCET"),
        _eca(os.path.join(RAW, "eca_tg", "TG_STAID000027.txt"), "T2_Klementinum", "TG"),
        _eca(os.path.join(RAW, "eca_tg", "TG_STAID000010.txt"), "T3_Stockholm", "TG"),
        _eca(os.path.join(RAW, "eca_tg", "TG_STAID000173.txt"), "T4_Milan", "TG"),
    ]
    if not primary:
        t.append(_eca(os.path.join(RAW, "eca_tg", "TG_STAID000426.txt"), "T5_Uppsala", "TG", ymin=1754))
    return t


def rains(primary=True):
    r = [
        _metoffice(os.path.join(RAW, "HadEWP_daily_totals.txt"), "P1_EWP"),
        _eca(os.path.join(RAW, "eca_rr", "RR_STAID000027.txt"), "P2_Klementinum", "RR"),
        _eca(os.path.join(RAW, "eca_rr", "RR_STAID000010.txt"), "P3_Stockholm", "RR"),
        _eca(os.path.join(RAW, "eca_rr", "RR_STAID000173.txt"), "P4_Milan", "RR"),
    ]
    if not primary:
        r.append(_eca(os.path.join(RAW, "eca_rr", "RR_STAID000426.txt"), "P5_Uppsala", "RR", ymin=1754))
    return r
