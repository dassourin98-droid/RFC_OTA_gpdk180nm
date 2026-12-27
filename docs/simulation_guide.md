# Simulation guide

How each result in this repo was obtained in Virtuoso ADE Explorer with Spectre and gpdk180 (model file gpdk.scs, section **stat**, which contains the mismatch statistics). Each section lists the testbench, the analysis settings, the output expressions and the pitfalls met along the way.

## 1. DC operating point

- Supplies: VDD = 1.8 V, Vbn2 = 1.1 V, Vbp2 = 0.67 V (ideal sources), a 400 µA ideal source into the diode-connected tail reference.
- Both inputs at 0.9 V.
- Run **dc** with "Save DC operating point", then Results → Annotate → DC Operating Points on the schematic.
- Check: tail ≈ 400 µA, mirror ratio K = I(M3a)/I(M3b) ≈ 3.00, every device in saturation with |VDS| ≥ VDS* + ~0.1 V.

Pitfalls found:

- **Every bulk must be connected.** An unconnected bulk (here PM8) floats on its junction leakage. It produced a 1–2 kHz pole–zero pair in the AC response (gain 63.5 dB at low frequency stepping down to 56 dB) and a DC gain that changed from run to run. See `results/figures/pitfall_floating_bulk_PM8.png`.
- **Cascoded diodes need correctly sized cascodes.** With M11/M12 undersized, M3b's drain sat at 0.25 V and K came out 3.29; sized like M5/M6, both drains sit at ≈ 0.445 V and K = 3.00.
- **A mirror copies VDS too.** The tail M0 (|VDS| 0.31 V) and its reference (|VDS| 0.64 V) differed, so the tail was 378 µA; widening M0's fingers to 9.9 µm brought it to 399.8 µA.

## 2. Open-loop AC (gain, GBW, phase margin)

Testbench: V1 on Vin1 (non-inverting input) with DC 0.9 V and **AC magnitude 1**, V2 on Vin2 at DC 0.9 V, CL = 5.6 pF from Vout to ground. No feedback: with equal inputs the output rests at its symmetric point (≈ 1.04 V), inside the output range.

Analysis: **ac**, 1 Hz to 10 GHz, logarithmic, 20 points per decade.

```
value(dB20(VF("/Vout")) 1)              DC gain (dB)
unityGainFreq(VF("/Vout"))              unity-gain frequency
phaseMargin(VF("/Vout"))                phase margin
value(mag(VF("/Vout")) 1e+07)           |A| at 10 MHz; multiply by 10 MHz for the GBW
```

Notes:

- The source's **AC magnitude** field is what the AC analysis uses. A "sine" amplitude only applies to transient analysis; with only a sine set, the AC result is a flat −6000 dB.
- |A| at 10 MHz multiplied by 10 MHz gives Gm/(2πC) without the effect of the poles near crossover (131 MHz here, vs 123 MHz unity-gain crossing).
- `gainBwProd()` gave a meaningless 1.78 MHz on this curve; use the expression above instead.
- An alternative testbench closes the loop for DC only (1 GH from Vout to Vin2, 1 F from Vin2 to ground). It works for AC, but not for pz (see below).

## 3. Pole–zero analysis

Same open-loop testbench. Analysis **pz**: output voltage /Vout to /gnd!, input source V1. Print with Results → Print → Pole Zero Summary (no filtering).

- Do **not** run pz with the 1 GH / 1 F DC loop. Its poles span about 16 decades (µHz to GHz), beyond double precision, and pz returns only the two L/C poles.
- In a symmetric circuit, two identical nodes (here the M3 and M4 mirror gates) give equal poles, and one of them is cancelled by a coincident zero, so pz lists only one.
- To find which node a pole belongs to, add ~50 fF from that node to ground and rerun: only its pole moves (pole ∝ 1/C). Check the capacitor's value: 50 pF instead of 50 fF moves the pole to MHz and changes everything.

## 4. Input and output range

- Input range: by hand (see theory.md, section 7), checked by setting both inputs to the limit (0.355 V) and reading the input devices' |VDS| against VDS*.
- Output range: **dc** sweep of the non-inverting input's DC variable from 0.895 to 0.905 V in 1 µV steps, other input at 0.9 V. Plot `VS("/Vout")`; the steep part is the high-gain region, and `waveVsWave(?x VS("/Vout") ?y deriv(VS("/Vout")))` shows the gain against Vout.
- The other input must stay at 0.9 V during the sweep; leaving it at another level moves the transition there.

## 5. Noise

Open-loop testbench. Analysis **noise**: 1 Hz to 1 GHz, logarithmic; output /Vout to /gnd!, input source V1.

```
VNIN()                                    input-referred noise density (V/√Hz); plot on log-log axes
value(VNIN() 1.5e+08)                     thermal floor
sqrt(integ((VNIN() * VNIN()) 1 1e+08))    integrated input noise, 1 Hz to 100 MHz
```

`VN2()` is the squared **output** noise; on a linear axis it hides the thermal floor completely.

Per-device contributions: Results → Print → Noise Summary, spot noise at 1 kHz (flicker) and at 100 MHz (thermal), unit V²/Hz, include all types, top 10, sorted by contribution. Parameter **fn** = flicker, **id** = channel thermal noise.

## 6. Offset

Testbench: **unity-gain buffer**. Delete V2 and wire Vout to Vin2 (the inverting input); V1 = 0.9 V DC on Vin1. Analysis: **dc** only.

```
VDC("/Vout") - VDC("/Vin1")              offset (includes the systematic part)
```

An offset of exactly 0 means Vout is tied to a source (V2 still connected, or the feedback wire on the wrong input).

**Monte Carlo.** Tick Monte Carlo Sampling; fixed number of points 200; **Variation: Mismatch** (process variation moves both sides together and hardly changes the offset); Standard Monte Carlo; low-discrepancy sampling. The results show mean and standard deviation; right-click for a histogram. With 200 points σ is known to about ±5%.

**dcmatch** (one run, per-device breakdown). Monte Carlo off; Analyses → dcmatch, output /Vout to /gnd!, with **method=statistics** and **variations=mismatch** (newer versions have a Method field; otherwise put them in the additional parameters). The default "standard" method looks for dcmatch parameters in the model cards, which gpdk180 does not have, and reports ±0 V. Print with Results → Print → Mismatch Summary, filter mismatch. The total is a 3σ value; each row lists a parameter (dvth = threshold, tox = oxide, dxl = length) with its 3σ contribution and its sensitivity dVout/dparameter. Contribution / (3 × sensitivity) gives that parameter's σ (4.0 mV for every device in gpdk180).

## 7. Slew rate

Unity-gain buffer as for offset. V1 becomes a pulse: 650 mV → 950 mV, delay 10 ns, rise/fall 100 ps, width 95 ns, period 200 ns (5 MHz). The step must stay inside both the input range (0.355–0.959 V) and the output range (≈ 0.6–1.2 V), because in a buffer the input follows the output.

Analysis: **tran**, 0 to 400 ns, maximum step 10 ps.

```
ymax(deriv(VT("/Vout")))                 rising slew rate (V/s)
ymin(deriv(VT("/Vout")))                 falling slew rate (V/s)
```

## 8. gm/ID characterization

See [gmid/README.md](../gmid/README.md).
