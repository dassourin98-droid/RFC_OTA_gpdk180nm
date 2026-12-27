"""Plot gm/ID design charts from nch.csv / pch.csv.

For each device, six panels against gm/ID, one line per L:
|VGS|, ID/W, fT, gm/gds, gm/ID x fT, Cgg/W.
Only the branch from the gm/ID peak towards strong inversion is used, so gm/ID is single-valued,
and points below 0.01 A/m (deep subthreshold, where gm/ID no longer changes) are left out.

Usage:
  python3 plot_gmid.py <folder with nch.csv and pch.csv> <output folder>
"""
import csv
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
import numpy as np

W_REF = 10e-6
SERIES = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17"]  # categorical slots 1-6
INK, INK2, GRID, AXIS = "#191919", "#666666", "#e7e7e7", "#c2c2c2"

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 9,
    "axes.edgecolor": AXIS, "axes.labelcolor": INK2, "axes.titlecolor": INK,
    "xtick.color": INK2, "ytick.color": INK2, "axes.grid": True, "grid.color": GRID,
    "grid.linewidth": 0.6, "axes.spines.top": False, "axes.spines.right": False,
})


def load(path):
    with open(path) as f:
        rows = list(csv.DictReader(f))
    data = {}
    for r in rows:
        data.setdefault(float(r["L_m"]), []).append([float(r[k]) for k in
                                                       ("VGS_V", "id_A", "gm_S", "gds_S", "cgg_F")])
    return {L: np.array(v) for L, v in sorted(data.items())}


def branch(a):
    """Columns for VGS at and above the gm/ID peak (moderate and strong inversion)."""
    vgs, i, g, gds, c = a.T
    gmid = g / i
    k = int(np.argmax(gmid))
    keep = np.arange(len(gmid)) >= k
    keep &= i / W_REF >= 1e-2          # drop deep subthreshold (< 0.01 A/m), where gm/ID is flat
    keep &= gmid >= 2                  # drop deep triode at |VDS| = 0.9 V
    s = keep
    return {
        "gmid": gmid[s],
        "vgs": vgs[s],
        "idw": i[s] / W_REF,
        "ft": g[s] / (2 * np.pi * c[s]) / 1e9,
        "gain": g[s] / gds[s],
        "fom": gmid[s] * g[s] / (2 * np.pi * c[s]) / 1e9,
        "cggw": c[s] / (W_REF * 1e6) * 1e15,
    }


PANELS = [
    ("vgs", "|VGS| (V)", "linear"),
    ("idw", "ID/W (A/m = µA/µm)", "log"),
    ("ft", "fT (GHz)", "log"),
    ("gain", "gm/gds", "linear"),
    ("fom", "gm/ID · fT (GHz/V)", "linear"),
    ("cggw", "Cgg/W (fF/µm)", "linear"),
]


def plot(device, data, subtitle, out):
    fig, axes = plt.subplots(3, 2, figsize=(10, 11), constrained_layout=True)
    for (key, label, scale), ax in zip(PANELS, axes.flat):
        for (L, a), color in zip(data.items(), SERIES):
            b = branch(a)
            ax.plot(b["gmid"], b[key], color=color, lw=1.6, label=f"L = {L*1e6:g} µm")
        ax.set_yscale(scale)
        if scale == "log":
            ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:g}"))
        ax.set_xlim(2, 30)
        ax.set_xlabel("gm/ID (S/A)")
        ax.set_ylabel(label)
        ax.set_title(f"{label.split(' (')[0]} vs gm/ID", loc="left", fontsize=10, fontweight="bold")
    handles, labels = axes.flat[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="outside lower center", ncol=6, frameon=False, labelcolor=INK)
    fig.suptitle(f"gpdk180 {device}: gm/ID design charts\n{subtitle}", color=INK, fontsize=12,
                 fontweight="bold")
    fig.savefig(out, dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    src, dst = Path(sys.argv[1]), Path(sys.argv[2])
    dst.mkdir(parents=True, exist_ok=True)
    common = "W = 10 µm, |VDS| = 0.9 V, VSB = 0, 27 °C, typical corner"
    plot("NMOS", load(src / "nch.csv"),
         common + " (lower width bin: use fingers ≤ 10 µm)", dst / "nch_vs_gmid.png")
    plot("PMOS", load(src / "pch.csv"), common, dst / "pch_vs_gmid.png")
    print("done")
