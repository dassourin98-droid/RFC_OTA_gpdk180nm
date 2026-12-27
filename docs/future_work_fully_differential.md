# Future work: fully differential RFC with common-mode feedback

This repo implements the **single-ended** RFC of the 2009 JSSC paper: one output, with the self-biased mirror M9/M10 turning the left side's signal around. The RFC was first proposed as a **fully differential** amplifier, in

> R. Assaad and J. Silva-Martinez, "Enhancing general performance of folded cascode amplifier by recycling current," *Electronics Letters*, vol. 43, no. 23, Nov. 2007. doi: [10.1049/el:20072031](https://doi.org/10.1049/el:20072031)

and tested there in closed loop as a capacitive unity-gain buffer. This file is a plan for building that version on top of the present design.

## 1. What changes in the core

| Single-ended (this repo) | Fully differential (letter) |
|---|---|
| One output, at the M6/M8 drains | Two outputs: Vout+ at the M6/M8 drains, Vout− at the M5/M7 drains |
| M9/M10: self-biased mirror, gates tied to M7's drain | M9/M10 (letter: P3/P4): two separate current sources, gates driven by the CMFB |
| Output DC level set by the mirror (≈ 1.04 V here) | Output common mode set by the CMFB loop to a chosen reference, e.g. VDD/2 |

Everything below M7/M8 (the split input pair, the cross-coupled K mirrors, the diode cascodes M11/M12, the folding cascodes M5/M6) stays as it is, so the gm/ID sizing carries over directly. The differential transconductance is still Gm = (1 + K)·gm1a.

## 2. Why the CMFB is needed

Each output node is a high-impedance node (hundreds of kΩ here). Its DC voltage is set by the difference between the current pushed down by the top PMOS source and the current pulled by the folding side. Any small mismatch between these two currents, times the large output resistance, moves the output by volts, so the outputs drift to a rail.

The differential feedback around the amplifier only controls Vout+ − Vout−, never their average. A common-mode feedback loop does that:

1. **Sense** the output common mode, (Vout+ + Vout−)/2.
2. **Compare** it with a reference V_CM.
3. **Correct** the gate voltage of the top sources M9/M10 until the two match.

The CMFB is a second feedback loop, so it has its own loop gain, bandwidth and phase margin, and it must be stable on its own.

## 3. Choosing the CMFB

The letter does not say which CMFB it used, only that the FC and the RFC shared the same one. Common choices:

| CMFB type | How it senses | Pros | Cons |
|---|---|---|---|
| Resistive averaging + error amplifier | two equal resistors between the outputs, midpoint into a small amplifier | simple, continuous-time | the resistors load the outputs and lower the DC gain unless they are very large |
| Differential-difference pair | two input pairs compare each output with V_CM | no resistive load, continuous-time | limited linear range, extra current |
| Switched-capacitor CMFB | capacitors sample and average the outputs, refreshed by clocks | no static load, large swing, low power | needs clock phases; natural only in switched-capacitor circuits |

For a first build, a continuous-time CMFB (resistive averaging with large resistors, or a differential-difference pair) is the easiest to simulate with ordinary AC, stb and transient analyses.

## 4. Slew rate in the fully differential RFC

The letter's argument (Ib = current of one cascode branch, tail = 2Ib):

- In the FC, each output can be charged or discharged by at most Ib, so SR_FC = Ib/CL.
- In the RFC, a large input turns one input pair (both halves) off. One output is then charged only by its top source, Ib. On the other side the whole tail current 2Ib flows through the active "b" half and is mirrored ×3, so the mirror output sinks 6Ib while the top source supplies Ib, and that output is discharged by 5Ib.
- The CMFB converts this Ib / 5Ib imbalance into a common-mode error and corrects it, leaving a symmetric differential slew rate of up to (Ib + 5Ib)/2 per output, i.e. **3Ib/CL, three times the FC's**.
- In practice the folding cascodes (M5/M6) limit it, through their size and bias, especially at low supply voltage.

The CMFB therefore has to be fast enough to follow the large common-mode error during slewing.

## 5. Closed-loop test: capacitive unity-gain buffer

The letter tests both amplifiers in this configuration (its Fig. 3):

- Each input signal (Vin+ and Vin−) is coupled through a capacitor C1 to one amplifier input.
- A second capacitor C1 feeds each output back to the amplifier input of the opposite sign (Vout+ to the inverting input, Vout− to the non-inverting input).
- A load capacitor C2 sits at each output.
- Values: C1 = 1 pF, C2 = 0.5 pF.

What the circuit does:

$$\beta = \frac{C_1}{2C_1 + C_{in}} \approx \frac{1}{2}$$

The feedback factor β: the output reaches the amplifier input through a divider made of the feedback C1, the input C1 and the amplifier's own input capacitance C_in, so about half of the output is fed back.

$$\frac{V_{out}}{V_{in}} = -\frac{C_1}{C_1} = -1$$

The closed-loop gain is set by the capacitor ratio: equal capacitors give a gain of magnitude 1 (an inverting unity-gain buffer).

$$C_{L,eff} \approx C_2 + (1-\beta)\,C_1 \approx 0.5 + 0.5 = 1\ \text{pF}$$

The load each output effectively drives: its own C2, plus the feedback capacitor seen in series with the input side. That is the letter's "total capacitive load of 1 pF".

$$\varepsilon_{static} \approx \frac{1}{A_0\,\beta}$$

The static error: the fraction by which the settled output misses its ideal value, because the loop gain A0·β is finite. With the letter's numbers it is about 1/(113 × 0.5) ≈ 1.8% for the FC (41.1 dB) and 1/(350 × 0.5) ≈ 0.6% for the RFC (50.9 dB), close to the reported 2.04% and 0.61%. Higher DC gain gives a more accurate buffer.

**Setting the DC level of the amplifier inputs.** The amplifier inputs connect only to capacitors, so nothing defines their DC voltage. In a switched-capacitor circuit, reset switches do this. In simulation, either add reset switches, or place a very large resistor across each feedback capacitor, as the JSSC paper's test setup does with 560 kΩ in parallel with 2.2 pF.

## 6. Measurements to make

| Measurement | Analysis | Notes |
|---|---|---|
| Differential loop gain and phase margin | stb with a differential probe in the feedback path | same idea as this repo's open-loop AC, but inside the closed loop |
| CMFB loop gain and phase margin | stb with a common-mode probe in the CMFB loop | aim for ≥ 60°; the CM loop is often the harder one to stabilize |
| Output common-mode accuracy | dc | (Vout+ + Vout−)/2 against V_CM |
| Settling time (0.1%) and static error | tran, differential 500 mVpp step at 50 MHz (as in the letter) | compare with the letter's 5.1 ns and 0.61% |
| Differential slew rate | tran | compare with Ib/CL (FC) and 3Ib/CL (RFC ideal) |
| CMRR and PSRR | ac | new metrics that only make sense for the differential version |
| Noise and offset | noise, Monte Carlo, dcmatch | the CMFB adds its own contribution |

## 7. Suggested order of work

1. Convert the present core to fully differential: split M9/M10 into two independent sources and take both outputs out.
2. Design a continuous-time CMFB and check its loop with stb on its own (differential loop held closed).
3. Check the open-loop differential gain, GBW and phase margin against the single-ended results in [results/results_summary.md](../results/results_summary.md).
4. Build the capacitive unity-gain buffer and measure settling, static error and slew rate.
5. Build a conventional FC with the same supply current and the same CMFB, and repeat steps 3 and 4. That reproduces the letter's comparison: about the same GBW for about half the current, or twice the GBW for the same current.
6. Optionally move to 1.2 V and minimum channel length, as in the letter, to see how the RFC holds up at low supply voltage.
