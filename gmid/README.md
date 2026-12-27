# gm/ID characterization of gpdk180

Every transistor in the RFC was sized from these tables. The idea of the gm/ID method (Jespers and Murmann): characterize one reference transistor once, and use only **width-independent ratios** (gm/ID, ID/W, gm/gds, fT). For any device you then pick L and gm/ID from the design goals, read ID/W from the table, and get the width from the current: W = ID / (ID/W).

## Characterization testbench

| Setting | Value |
|---|---|
| Reference width | W = 10 µm (one finger) |
| Lengths | 0.18, 0.25, 0.36, 0.5, 1, 2 µm |
| Drain voltage | \|VDS\| = 0.9 V |
| Gate sweep | 0 → 1.8 V in 10 mV steps |
| Source and bulk | NMOS: both at 0 V. PMOS: both at VDD = 1.8 V, so \|VGS\| = 1.8 − vgg |
| Corner | typical, 27 °C |

The PMOS bulk must be tied to VDD. With the bulk left at 0 V the device sees a large reverse body bias and the curves are wrong.

Output expressions used in ADE (NMOS instance /NM0; use `abs()` on currents for PMOS):

```
OS("/NM0" "id")
OS("/NM0" "gm")
OS("/NM0" "gm") / OS("/NM0" "id")                  gm/ID
OS("/NM0" "id") / VAR("W")                         ID/W (A/m = µA/µm)
OS("/NM0" "gm") / OS("/NM0" "gds")                 intrinsic gain gm/gds
OS("/NM0" "gm") / (2*3.1416*OS("/NM0" "cgg"))      fT
OS("/NM0" "cgg")
```

Use `VAR("W")` rather than a hard-coded 1e-05 in the ID/W expression, otherwise a width check silently divides by the wrong width. `OS("/NM0" "ft")` does not evaluate in this setup, so fT is computed from gm and cgg.

## Files

```
data/raw/       Virtuoso .vcsv exports: id, gm, gm/gds, cgg, gm/ID, ID/W, fT for NMOS and PMOS
tables/         nch.csv, pch.csv: L, |VGS|, |VDS|, |id|, gm, gds, cgg for every bias point
plots/          design charts against gm/ID: |VGS|, ID/W, fT, gm/gds, gm/ID·fT, Cgg/W
scripts/        gmid_tables.py (builds the tables, lookup function), plot_gmid.py (charts)
```

Rebuild everything from the raw exports:

```
python3 scripts/gmid_tables.py data/raw tables
python3 scripts/plot_gmid.py tables plots
```

Look up a device (example: the input pair, PMOS, L = 0.36 µm, gm/ID = 11.8 S/A, 100 µA):

```python
import sys; sys.path.insert(0, "scripts")
import gmid_tables as g
rows = g.build_table("data/raw", "PMOS")
r = g.lookup_at_gmid(rows, 0.36e-6, 11.8)
print(r)                                  # VGS, ID/W, gm/gds, fT
print("W =", 100e-6 / r["ID/W"] * 1e6, "um")
```

## Width bin edge in the NMOS model

The NMOS model is binned with an edge at **W = 10 µm**. At L = 0.36 µm and VGS = 0.621 V, ID/W jumps by about 43% across it:

| W (µm) | 5 | 9 | 9.9 | 10 | 10.5 | 15 | 20 | 50 |
|---|---|---|---|---|---|---|---|---|
| ID/W (A/m) | 10.03 | 9.81 | 9.785 | 9.782 | 13.94 | 14.01 | 14.06 | 14.15 |

The tables (W = 10 µm) belong to the lower bin. A single 30 µm finger would carry far more current than the table predicts. Rule used throughout the design: **build every device from fingers between 5 and 10 µm wide**, m = ceil(W_total / 10 µm), finger width = W_total / m. The PMOS model showed no such jump (a 52.6 µm device matched the table within 2%).

## Checks against the full circuit

The input device (PMOS, 52.6/0.36 µm, 100 µA) simulated alone gave |id| = 101.8 µA, gm = 1.236 mS, gm/ID = 12.1, gm/gds = 97 and fT = 1.25 GHz, within 2–6% of the table.
