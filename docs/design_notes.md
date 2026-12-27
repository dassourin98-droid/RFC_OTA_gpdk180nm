# Design notes

Sizing decisions, the reasons behind them, and the full-circuit checks. Tables and charts used for sizing are in [gmid/](../gmid/).

## Targets and budget

- Reproduce RFC1: GBW = 134.2 MHz into CL = 5.6 pF, K = 3, VDD = 1.8 V.
- Current budget 800 µA = (1 + K)·Ib, so Ib = 200 µA; tail = 2Ib = 400 µA, each folding branch 200 µA.
- Gm = 2π · GBW · CL = 4.72 mS, so each input half needs gm1a = Gm/(1 + K) = 1.18 mS.
- Ib was not taken from the paper's measured slew rate: 2K·Ib/CL is only an upper limit, and using it would have pushed the input pair to gm/ID ≈ 27 S/A.

## Sizing (gm/ID)

| Devices | ID | L | gm/ID | From the tables | Size | Why |
|---|---|---|---|---|---|---|
| Input halves M1a, M1b, M2a, M2b (PMOS) | 100 µA | 0.36 µm | 11.8 | ID/W 1.90 A/m, \|VGS\| 0.59 V, gm/gds 104, fT 1.18 GHz | 52.6 µm = 6 × 8.77 µm | gm/ID set by the Gm target; moderate inversion gives high gm per current and low noise |
| Folding cascodes M5, M6 (NMOS) | 200 µA | 0.36 µm | 10 | ID/W 14.3 A/m, gm/gds 94, fT 7.4 GHz, Cgg 43 fF | 14.0 µm = 2 × 7.0 µm | gm/ID 12–15 gives barely more gain (94 → 105) for nearly 3× the width and capacitance |
| K-mirrors M3a/M4a, M3b/M4b (NMOS) | 300 / 100 µA | 1 µm | 6 | ID/W 14.05 A/m, VGS 0.78 V, VDS* 0.33 V, gm/gds 190, fT 1.9 GHz | 3 × 7.12 µm / 7.12 µm | low gm/ID keeps their noise and offset contribution small (gm3/gm1 ≈ 0.5); mirror pole ≈ fT/(1+K) ≈ 470 MHz; gm/ID 5 rejected for headroom |
| Top mirror M9, M10 (PMOS) | 200 µA | 0.36 µm | 6 | ID/W 7.81 A/m, VDS* 0.33 V, gm/gds 66, fT 2.4 GHz | 25.6 µm = 3 × 8.54 µm | low gm/ID for noise and offset; mirror pole ≈ fT/2 ≈ 1.2 GHz |
| Top cascodes M7, M8 (PMOS) | 200 µA | 0.18 µm | 10 | fT 6.7 GHz, gm/gds 48 | 26.1 µm = 3 × 8.69 µm | minimum L because PMOS is slower; L = 0.36 µm is the knob for more gain |
| Diode cascodes M11, M12 (NMOS) | 100 µA | 0.36 µm | 10 | same as M5/M6 | 7.0 µm | same VGS as M5/M6, so the mirror diodes' drains match M3a/M4a's drains and K is exact |
| Tail M0 (PMOS) | 400 µA | 0.5 µm | 8 | VDS* 0.25 V | 14 × 9.9 µm | VDS* sets the top of the input range |

Every finger is ≤ 10 µm wide because of the NMOS model's bin edge at W = 10 µm.

Bias: Vbn2 = 1.1 V puts the folding nodes at ≈ 0.445 V; Vbp2 = 0.67 V puts M9/M10's drains at ≈ 1.36 V; M9/M10's gates are tied to M7's drain (self-biased); input common mode 0.9 V.

## Full-circuit DC operating point (inputs at 0.9 V)

| Quantity | Value |
|---|---|
| Tail current | 399.8 µA |
| Input halves | 101.9 / 98.0 µA, gm 1.197 / 1.160 mS |
| Mirror currents | M3a/M4a 294.4 µA, M3b/M4b 98.05 µA → K = 3.00 |
| Cascode branches | 192.5 µA |
| Folding nodes | 0.445 V |
| Mirror diode drains | 0.4385 V |
| Gm (hand) | 1.197 + 3 × 1.160 = 4.68 mS → GBW ≈ 133 MHz |
| Output at equal inputs (open loop) | ≈ 1.04 V (symmetric point) |

All devices are saturated with at least ~0.1 V of margin.

## Problems found and fixed

1. **Undersized diode cascodes.** M11/M12 first ran at gm/ID ≈ 4.5 (VGS 0.85 V): M3b's drain dropped to 0.25 V and K became 3.29. Resized to match M5/M6.
2. **Tail current off by 5%.** The tail (|VDS| 0.31 V) and its diode reference (|VDS| 0.64 V) carried different currents through channel-length modulation; widening M0's fingers from 9.34 to 9.9 µm restored 400 µA.
3. **Floating bulk on M8.** PM8's bulk pin was left unconnected. The floating n-well sat on near-zero-biased junctions (GΩ resistance with fF–pF capacitance), giving a time constant in the kHz range: a pole–zero pair at 1–2 kHz, gain stepping from 63.5 to 56 dB, and a DC gain that changed between runs. Wiring the bulk to the source removed it.
4. **pz with a huge DC feedback loop.** The 1 GH / 1 F loop made pz return only the L/C poles. pz is run on the open-loop testbench.
5. **dcmatch reporting zero.** Needs method=statistics for gpdk180.

All bulks are tied to their sources (VSB = 0) by design, consistent with the gm/ID characterization at VSB = 0. PMOS wells can be tied to source directly on silicon; NMOS would need deep n-well (triple-well) devices. Without them, only the NMOS cascodes M5/M6 and M11/M12 (sources at about 0.44 V) would see body effect: their VGS would rise by roughly 0.1 V, which a slightly higher Vbn2 absorbs.

## Knobs and trade-offs found

- **Phase margin**: the NMOS K-mirror gate node (382 MHz, ≈ 245 fF) costs 18°. A smaller M3/M4 gate area raises it, but costs matching and flicker noise.
- **Flicker noise**: dominated by the NMOS mirrors (95% at 1 kHz). Larger mirror area lowers it but lowers the mirror pole; lower mirror gm/ID helps both but costs headroom.
- **Output swing**: M10 and M4a each have ~0.11 V more VDS than they need. Raising Vbp2 and lowering Vbn2 by ~0.1 V would widen the swing towards 0.53–1.27 V.
- **DC gain**: M7/M8 at L = 0.18 µm have the lowest gm/gds in the output stack; L = 0.36 µm would raise Rout.
- **Bias reference**: the 400 µA 1:1 reference adds 0.72 mW; a scaled reference (e.g. 1:10) would make it negligible.
