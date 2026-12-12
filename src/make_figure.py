"""Small multiples: how special is each saying's date vs every other date of the year."""
import json, os, sys
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
plt.rcParams["svg.fonttype"] = "none"
sys.path.insert(0, os.path.dirname(__file__))
from lore import doy, ND, circ_dist

HERE = os.path.dirname(__file__)
P = json.load(open(os.path.join(HERE, "..", "results", "primary.json")))
rows = {r["test"]: r for r in P["rows"]}
TITLE = {"A1_IceSaints": "Ice Saints (cold)", "A2_Schafskaelte": "Sheep Cold (cold)",
         "A3_Altweibersommer": "Old wives' summer (warm)", "A4_Weihnachtstauwetter": "Christmas thaw (warm)",
         "B1_Siebenschlaefer": "Seven Sleepers (persistence)", "B2_StSwithin": "St Swithin (rain → 40 days)",
         "B3_Medardus": "Medardus (rain → 40 days)", "C_Buchan": "Buchan's 9 spells (shifted together)"}
BLUE, ORANGE, INK, INK2, GRID = "#257de0", "#f47230", "#191919", "#666666", "#e6e6e6"
mlab = ["J", "F", "M", "A", "M", "J", "J", "A", "S", "O", "N", "D"]
mstart = [doy(m, 1) for m in range(1, 13)]
fig, axes = plt.subplots(4, 2, figsize=(11, 11), sharex=False)
for ax, (name, title) in zip(axes.ravel(), TITLE.items()):
    Z = np.array(P["curves"][name])
    g, j = rows[f"{name}_G"], rows[f"{name}_J"]
    x = np.arange(ND)
    if name == "C_Buchan":
        # index is offset k: show offset as days from Buchan's dates, centred
        k = (x + 182) % ND - 182; o = np.argsort(k); xx, zz = k[o], Z[o]
        gx, jx = 0, 11
    else:
        xx, zz = x, Z; gx, jx = g["doy"], j["doy"]
    dd = circ_dist(np.arange(ND), g["doy"] if name != "C_Buchan" else 0)
    null = Z[(dd >= 16) & (dd <= 182)]
    mu, sd = null.mean(), null.std(ddof=1)
    ax.axhspan(mu - 1.96 * sd, mu + 1.96 * sd, color=GRID, lw=0, zorder=0)
    ax.plot(xx, zz, color=BLUE, lw=1.5, zorder=2)
    ax.axvline(gx, color=INK, lw=1.2, zorder=3); ax.axvline(jx, color=ORANGE, lw=1.6, ls="--", zorder=3)
    top = ax.get_ylim()[1]
    ax.text(gx, top, " told", color=INK, fontsize=8, va="top", ha="right" if name not in ("C_Buchan",) and gx > 20 and gx < 350 else ("right" if gx >= 350 else "left"))
    if name != "C_Buchan":
        ax.text(jx, top, " Julian", color=INK, fontsize=8, va="top", ha="left")
    ax.set_title(f"{title}\np = {g['p']:.2f} told, {j['p']:.2f} Julian" if name != "C_Buchan"
                 else f"{title}\np = {g['p']:.3f} (q = {g['q_BH']:.2f}); +11 d: {j['p']:.2f}",
                 fontsize=9.5, color=INK, loc="left")
    for s in ax.spines.values(): s.set_visible(False)
    ax.tick_params(colors=INK2, labelsize=8, length=0); ax.grid(axis="y", color=GRID, lw=0.6)
    if name == "C_Buchan":
        ax.set_xlim(-182, 182); ax.set_xticks([-180, -90, 0, 90, 180])
        ax.set_xlabel("days moved from Buchan's dates", fontsize=8, color=INK2)
for ax in axes.ravel()[:-1]:
    ax.set_xticks(mstart); ax.set_xticklabels(mlab); ax.set_xlim(0, ND - 1)
fig.supylabel("how saying-like each start date is (pooled Z)", fontsize=9, color=INK2)
fig.suptitle("Weather sayings vs every other day of the year: the saying's date (solid) and its old-calendar\n"
             "date (dashed) sit inside the grey band of ordinary days. None passes after multiple-testing control.",
             fontsize=10.5, color=INK, x=0.02, ha="left")
fig.tight_layout(rect=[0.01, 0, 1, 0.95])
for ext in ("png", "svg"):
    fig.savefig(os.path.join(HERE, "..", "figures", f"lore_calendar.{ext}"), dpi=160)
