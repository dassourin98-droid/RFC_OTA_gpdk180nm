"""Build gm/ID lookup tables for gpdk180 from Virtuoso .vcsv exports, and size a device.

Characterization conditions (both devices):
  W = 10 um, |VDS| = 0.9 V, VSB = 0, 27 C, typical corner,
  L = 0.18, 0.25, 0.36, 0.5, 1, 2 um, gate swept 0 -> 1.8 V in 10 mV steps.
  NMOS: source/bulk at 0 V, so VGS = vgg.
  PMOS: source/bulk at 1.8 V, so |VGS| = 1.8 - vgg; |id| is stored.

Usage:
  python3 gmid_tables.py <folder with .vcsv files> <output folder>
"""
import csv
import re
import sys
from pathlib import Path

import numpy as np

VDD = 1.8
W_REF = 10e-6
VDS_ABS = 0.9


def read_vcsv(path):
    """Return {L: (x, y)} from a Virtuoso .vcsv file with one X,Y pair per L."""
    lines = Path(path).read_text().splitlines()
    names = lines[1].lstrip(";").split(",;")
    lengths = [float(re.search(r"L=([0-9.eE+-]+)\)", n).group(1)) for n in names]
    rows = [list(map(float, ln.split(","))) for ln in lines if ln and not ln.startswith(";")]
    data = np.array(rows)
    out = {}
    for k, L in enumerate(lengths):
        out[L] = (data[:, 2 * k], data[:, 2 * k + 1])
    return out


def find(folder, device, key):
    """Locate one export by device prefix and quantity key, e.g. ('NMOS', 'gm_10u')."""
    hits = [p for p in Path(folder).glob(f"*{device}_{key}.vcsv")]
    if len(hits) != 1:
        raise FileNotFoundError(f"{device}_{key}: found {len(hits)} files")
    return hits[0]


def build_table(folder, device):
    """Raw table rows: L, VGS (magnitude), VDS (magnitude), id, gm, gds, cgg."""
    idd = read_vcsv(find(folder, device, "id_10u"))
    gm = read_vcsv(find(folder, device, "gm_10u"))
    gmgds = read_vcsv(find(folder, device, "gmovergds_10u"))
    cgg = read_vcsv(find(folder, device, "cgg_10u"))
    rows = []
    for L in sorted(idd):
        vgg, i = idd[L]
        g = gm[L][1]
        gds = g / gmgds[L][1]          # gm/gds was exported, so gds = gm / (gm/gds)
        c = cgg[L][1]
        vgs = vgg if device == "NMOS" else VDD - vgg
        for k in range(len(vgg)):
            rows.append((L, vgs[k], VDS_ABS, abs(i[k]), g[k], gds[k], c[k]))
    rows.sort(key=lambda r: (r[0], r[1]))
    return rows


def write_table(rows, path):
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["L_m", "VGS_V", "VDS_V", "id_A", "gm_S", "gds_S", "cgg_F"])
        for r in rows:
            w.writerow([f"{r[0]:.3e}", f"{r[1]:.4f}", f"{r[2]:.2f}"] + [f"{v:.6e}" for v in r[3:]])


def derived(rows, L):
    """For one L, return arrays VGS, gm/ID, ID/W, gm/gds, fT (all W-independent)."""
    sel = np.array([r for r in rows if abs(r[0] - L) < 1e-12])
    vgs, i, g, gds, c = sel[:, 1], sel[:, 3], sel[:, 4], sel[:, 5], sel[:, 6]
    return vgs, g / i, i / W_REF, g / gds, g / (2 * np.pi * c)


def lookup_at_gmid(rows, L, gmid_target):
    """Interpolate every ratio at a target gm/ID on the falling (moderate/strong) side."""
    vgs, gmid, idw, gain, ft = derived(rows, L)
    start = int(np.argmax(gmid))                      # past the weak-inversion peak
    seg = slice(start, len(gmid))
    x = gmid[seg][::-1]                               # np.interp needs increasing x
    pick = lambda y: float(np.interp(gmid_target, x, y[seg][::-1]))
    return {"VGS": pick(vgs), "ID/W": pick(idw), "gm/gds": pick(gain), "fT": pick(ft)}


if __name__ == "__main__":
    src, dst = Path(sys.argv[1]), Path(sys.argv[2])
    dst.mkdir(parents=True, exist_ok=True)
    for dev, name in (("NMOS", "nch.csv"), ("PMOS", "pch.csv")):
        write_table(build_table(src, dev), dst / name)
        print(f"wrote {dst / name}")
