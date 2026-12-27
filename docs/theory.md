# Theory, step by step

This file builds the RFC's behaviour from simple circuits upwards. Every equation is followed by what it says in words. Numbers in brackets are from this design (gpdk180, K = 3, CL = 5.6 pF).

Contents

1. Single-stage OTA: Gm, Rout, gain and GBW
2. From a common-source stage to the folded cascode
3. From the folded cascode to the recycling folded cascode
4. Slew rate
5. Mirror poles and pole–zero pairs
6. Phase margin from the poles and zeros
7. Input common-mode range and output swing
8. Noise
9. Offset

---

## 1. Single-stage OTA: Gm, Rout, gain and GBW

Any single-stage OTA can be described by two numbers.

- **Gm**: short the output to AC ground, apply a small differential input v_id and measure the output current. $G_m = i_{out,sc}/v_{id}$, the current the amplifier pushes out per volt of input.
- **Rout**: set the inputs to AC ground and look into the output node.

With a load capacitance CL at the output:

$$A_0 = G_m R_{out}$$

The DC gain is the output current times the resistance it flows into.

$$f_{p1} = \frac{1}{2\pi R_{out} C_L}$$

The dominant pole is where the load capacitor's impedance falls to Rout, so above it the capacitor takes the current instead.

$$GBW = A_0 \, f_{p1} = \frac{G_m}{2\pi C_L}$$

Multiplying the two, Rout cancels: the gain-bandwidth product depends only on Gm and CL. Rout sets the DC gain but not the speed. That is why the RFC's main goal is a larger Gm for the same current.

Design target: GBW = 134 MHz into 5.6 pF needs Gm = 2π · 134 MHz · 5.6 pF = 4.72 mS.

## 2. From a common-source stage to the folded cascode

**5-transistor OTA.** The input pair M1/M2 splits the tail current; a mirror M3/M4 copies M1's current to the output. Each input device carries ±gm1·v_id/2, and because the mirror brings M1's half across to the output, both halves add: Gm = gm1. The mirror "recycles" the half that would otherwise be lost.

**Cascode rule.** Looking into the drain of a cascode transistor whose source sees a resistance Rs:

$$R_{up} \approx g_m r_o R_s$$

The cascode multiplies the resistance below it by its own intrinsic gain gm·ro. Rs is the parallel combination of everything connected at the cascode's source node.

**Telescopic cascode.** For differential signals the tail node does not move (one side's increase is the other side's decrease, like a see-saw), so it acts as AC ground. Then Rout ≈ (gm·ro·ro) of the lower stack in parallel with (gm·ro·ro) of the upper stack.

**Folded cascode (paper eq. 5).** The input pair drives "folding" nodes, and NMOS cascodes M5/M6 carry the signal up to the output:

$$R_{o,FC} \approx \left[g_{m6} r_{ds6} \,(r_{ds2} \parallel r_{ds4})\right] \parallel \left[g_{m8} r_{ds8} r_{ds10}\right]$$

The lower half is M6 boosting the parallel resistance of the input device M2 and the folding current source M4; the upper half is M8 boosting M10. Gm is still just gm1, while M3/M4 carry large bias currents that add nothing to Gm.

## 3. From the folded cascode to the recycling folded cascode

### 3.1 What the folded cascode wastes

In the FC (the paper's Fig. 1), the tail carries 2Ib, each input device M1, M2 carries Ib, and each cascode branch (M5–M10) carries Ib. The folding devices M3 and M4 must sink both, so each carries **2Ib**: the largest currents in the circuit, in wide devices with the largest gm.

Yet their gates sit at a fixed bias voltage. They are plain current sources: they carry no signal and add nothing to Gm = gm1. All they contribute is noise (proportional to their large gm), offset and capacitance at the folding nodes. The RFC's idea is to make these devices, which already carry current, carry signal as well: to **recycle** their current.

### 3.2 Making the folding devices carry signal: turn them into mirrors

For M3 to carry signal, its gate must move with the input. A current mirror does exactly that: push a signal current into a diode-connected transistor, and a second transistor sharing its gate copies the current.

So M3 is split into a diode M3b and an output device M3a that is K times wider (K = 3). Together they are as wide as the FC's M3 and carry the same total current, so the change costs no extra current. M4 is split the same way into M4b and M4a.

The mirror now needs a **signal current at its input**. The only signal currents in the circuit come from the input transistors, and in the FC each input transistor's entire drain current is already committed to its folding node.

### 3.3 Why the input transistors are split

Each input transistor is split into two identical halves, M1 → M1a + M1b and M2 → M2a + M2b. Each half has half the width, the same gate, the same source, and carries half the current at the same gm/ID, so

$$g_{m1a} = g_{m1b} = \frac{g_{m1}}{2}, \qquad g_{m1a} + g_{m1b} = g_{m1}$$

The two halves together have exactly the transconductance, current, area and input capacitance of the original transistor, so nothing is lost by splitting.

What splitting gains is a **second, separate drain carrying the same signal**. One half (a) keeps feeding its folding node directly, as in the FC. The other half (b) is now free to drive a mirror's diode. Splitting creates a second copy of the input signal current without any extra current.

### 3.4 Why the halves are cross-coupled

Which mirror should M1b drive: the one on its own side (M3, whose output M3a sinks current from M1a's folding node A), or the one on the other side (M4)? Check the signs.

Apply +v_id/2 to the gates of M1a/M1b and −v_id/2 to M2a/M2b. These are PMOS devices, so a higher gate means less current:

- M1a and M1b each source **less** current: −gm1a·v_id/2.
- M2a and M2b each source **more** current: +gm1a·v_id/2.

At folding node A, M1a sources current in, M3a sinks current out, and the cascode M5 carries the difference to the output path:

$$\Delta I_{M5} = \Delta I_{M3a} - \Delta I_{M1a}$$

The cascode's current change is what M3a sinks minus what M1a supplies.

**Option A, same side (M1b drives M3b).** M3a copies M1b, so it sinks K × (−gm1a·v_id/2), i.e. less:

$$\Delta I_{M5} = -K\frac{g_{m1a} v_{id}}{2} + \frac{g_{m1a} v_{id}}{2} = -(K-1)\frac{g_{m1a} v_{id}}{2}$$

M1a supplies less and M3a sinks less: the two changes work against each other, and only the difference survives.

**Option B, crossed (M2b drives M3b).** M3a copies M2b, so it sinks K × (+gm1a·v_id/2), i.e. more:

$$\Delta I_{M5} = +K\frac{g_{m1a} v_{id}}{2} + \frac{g_{m1a} v_{id}}{2} = (1+K)\frac{g_{m1a} v_{id}}{2}$$

M1a supplies less and M3a sinks more: both changes push the cascode's current the same way, so they add.

The reason is that the mirror reverses direction: the input half **sources** current into the node (PMOS), while the mirror output **sinks** it (NMOS). For the mirrored current to reinforce the direct half instead of fighting it, the mirror must be driven by the half with the **opposite** signal, the one on the other input. Hence M2b drives M3b (into node A, M1a's node) and M1b drives M4b (into node B, M2a's node).

The result:

$$G_{m,crossed} = (1+K)\,g_{m1a}, \qquad G_{m,same\ side} = (K-1)\,g_{m1a}$$

For K = 3 that is four units against two; for K = 1 the same-side connection would cancel completely.

The other folding node (B, the source of M6) is the mirror image. M2a supplies i more, so M6 must supply i less; M4a copies M1b (−i) and sinks K·i less, so M6 must supply K·i less again. Both changes point the same way: ΔI_M6 = −(1 + K)·i, with i = gm1a·v_id/2.

At the output, M5's change (+(1 + K)·i) travels up through M7 into M9, and M10 copies it into Vout; M6 takes (1 + K)·i less out of Vout. Pushing more in and pulling less out both raise the output current:

$$i_{out} = \Delta I_{M10} - \Delta I_{M6} = (1+K)\,i + (1+K)\,i = (1+K)\,g_{m1a} v_{id}$$

The top mirror M9/M10 plays the same trick once more: it turns the left side's current around so that both sides add at the output.

### 3.5 The RFC in four steps

1. **Split the input pair**: M1 → M1a + M1b, M2 → M2a + M2b (same total width and current).
2. **Split the folding sources into K:1 mirrors**: M3 → M3b (diode) + M3a (K× wider), M4 → M4b + M4a (same total width and current).
3. **Cross-couple**: M2b feeds the diode M3b, M1b feeds the diode M4b; M1a and M2a stay on the folding nodes.
4. **Add cascodes M11/M12 on the diodes**, biased like M5/M6, so the diodes' drains sit at the same voltage as M3a/M4a's drains and the copy ratio is exactly K. The output stage (M5–M10) is unchanged.

DC currents, FC versus RFC (K = 3, per side):

| Device | FC | RFC |
|---|---|---|
| Tail | 2Ib | 2Ib |
| Input | M1: Ib | M1a: Ib/2, M1b: Ib/2 |
| Folding source | M3: 2Ib | M3a: 3Ib/2, M3b: Ib/2 |
| Cascode branch | Ib | Ib |

The total current is unchanged. M3a's DC current checks out both ways: it sinks M1a's Ib/2 plus the branch's Ib, which is 3Ib/2, and it copies K × M3b's Ib/2 = 3Ib/2.

### 3.6 What the RFC gains, and what it costs

**Gm (paper eq. 2).** Both folding nodes deliver (1 + K)·gm1a·v_id/2, and the top mirror M9/M10 carries the left side across so the two add at the output:

$$G_m = g_{m1a} + K\,g_{m1b} = (1+K)\,g_{m1a} = \frac{1+K}{2}\,g_{m1}$$

With K = 3 this is twice the FC's Gm (= gm1) for the same current, which is why the paper's RFC1 reaches 134.2 MHz against 70.7 MHz for the FC. [1.197 + 3 × 1.160 = 4.68 mS → GBW ≈ 133 MHz with 5.6 pF; simulated 131 MHz extrapolated, 123 MHz unity-gain crossing.]

**Output resistance (paper eq. 4).**

$$R_{o,RFC} \approx \left[g_{m6} r_{ds6}\,(r_{ds2a} \parallel r_{ds4a})\right] \parallel \left[g_{m8} r_{ds8} r_{ds10}\right]$$

Same structure as the FC, but M2a and M4a carry less current than the FC's M2 and M4, so their rds is larger and Rout goes up. With both Gm and Rout higher, the DC gain rises too. [Simulated: A0 = 1499 → Rout = 1499 / 4.68 mS ≈ 320 kΩ.]

**Costs.**

- A new non-dominant pole at each mirror's gate node, about ωT/(1 + K), with its pole–zero pair (sections 5–6). [382 MHz here, costing 18° of phase margin.]
- The mirror diodes now carry signal, so their noise and mismatch reach the output multiplied by K (sections 8–9). Running the mirrors at low gm/ID keeps this small.
- The choice of K is a trade-off: a larger K raises Gm towards (1 + K)·gm1a, but the mirror pole falls as ωT/(1 + K) and M3a/M4a grow wider. The paper uses K = 3.

### 3.7 Where these steps come from: the 2007 letter

The RFC was first proposed in a short letter by the same authors, two years before the JSSC paper:

> R. Assaad and J. Silva-Martinez, "Enhancing general performance of folded cascode amplifier by recycling current," *Electronics Letters*, vol. 43, no. 23, Nov. 2007. doi: [10.1049/el:20072031](https://doi.org/10.1049/el:20072031)

The letter states the two design steps of sections 3.3 and 3.4 directly:

- **Splitting.** The input drivers are split in half, and each pair of halves is driven by the same input, so the input capacitance stays the same as in the FC. Splitting only creates a second signal current; it changes nothing at the input.
- **Cross-over.** The diode-connected mirror inputs are driven crosswise, chosen so that the small-signal currents added at the sources of the folding cascodes are in phase. This is exactly the sign check of section 3.4.
- **DC ratio.** The FC's folding sink and the RFC's mirror output are in the ratio 4 : 3, so the DC currents still sum correctly; that fixes K = 3. (In section 3.5's table, M3a carries 3Ib/2, three quarters of the FC's 2Ib.)
- **Diode cascodes.** The extra cascodes on the diodes are needed for accurate mirroring, as in step 4 of section 3.5.

The letter's circuit is **fully differential**: it has two outputs, and its top PMOS current sources are controlled by common-mode feedback (CMFB) instead of the self-biased mirror M9/M10 used here (the single-ended version of the JSSC paper). Its names map onto this repo as follows:

| Letter (Fig. 2) | This repo | Role |
|---|---|---|
| P7 | M0 | tail current source (2Ib) |
| P1a, P1b / P2a, P2b | M1a, M1b / M2a, M2b | split input pair |
| N5, N6 | M3b, M4b | mirror diodes |
| N1*, N2* | M3a, M4a | mirror outputs (K = 3) |
| N7, N8 | M11, M12 | cascodes on the diodes |
| N3, N4 | M5, M6 | folding cascodes |
| P5, P6 | M7, M8 | PMOS cascodes |
| P3, P4 (gates from the CMFB) | M9, M10 (self-biased mirror) | top current sources |
| N1, N2 (FC only) | M3, M4 before splitting | FC folding sinks |

The letter compares an FC and an RFC designed for the same GBW in 0.18 µm CMOS at 1.2 V, used as a unity-gain capacitive buffer driving 1 pF:

| Parameter | FC | RFC |
|---|---|---|
| GBW | 467.7 MHz | 489.8 MHz |
| Supply current | 1185 µA | 551 µA |
| DC gain | 41.1 dB | 50.9 dB |
| Phase margin | 85.1° | 77.2° |
| 0.1% settling time | 5.7 ns | 5.1 ns |
| Static error | 2.04% | 0.61% |

The same speed for less than half the current, with more gain; the small loss of phase margin comes from the pole–zero pair of the NMOS mirror (section 5). Building this fully differential version with CMFB is described as future work in [future_work_fully_differential.md](future_work_fully_differential.md).

## 4. Slew rate

For a large input step, the input pair switches completely and the amplifier delivers its maximum current into CL; the output then moves at a constant rate:

$$SR = \frac{I_{max}}{C_L}$$

The slope is limited by current, not by the small-signal bandwidth.

- FC: $SR_{FC} = 2I_b/C_L$, the tail current.
- RFC: the switched current is multiplied by the K mirrors, and the extra current is drawn from VDD through the self-biased M9/M10, ideally giving $SR_{RFC} = 2K I_b / C_L$ [= 214 V/µs for Ib = 200 µA]. In practice it is lower, because the mirrors need time to build up the current and the folding-node devices hit their limits during the fast swing.

In the fully differential version of the 2007 letter, the same reasoning gives an FC slew rate of Ib/CL per output and an RFC maximum of 3Ib/CL: when one input pair turns off, one output is charged by Ib while the other is discharged by 5Ib (the 2Ib tail current mirrored ×3, minus the top source's Ib), and the CMFB turns this imbalance into a symmetric 3Ib/CL. The letter also notes that the folding cascodes' size and bias limit the slew rate in practice, especially at low supply voltage.

[Simulated in a unity-gain buffer with a 0.65 → 0.95 V step: +98.4 / −101 V/µs, i.e. about 560 µA into the load, 1.4× the tail current. Paper: 94.1 V/µs. The step is slew-limited: a linear 130 MHz buffer would start at 0.3 V / 1.2 ns ≈ 240 V/µs.]

## 5. Mirror poles and pole–zero pairs

### The mirror pole

At the mirror's input node G, the incoming current i_in sees two paths to ground: the diode M3b, which behaves like a resistor 1/gm3b, and the gate capacitance C_G of M3b and M3a (plus the drain capacitance of whatever feeds the node). Current balance at G:

$$i_{in} = g_{m3b}\, v_g + s C_G\, v_g$$

The input current splits between the diode, which takes current in proportion to the voltage, and the capacitor, which takes more current the higher the frequency (s = jω).

$$v_g = \frac{i_{in}}{g_{m3b}} \cdot \frac{1}{1 + s/\omega_p}, \qquad \omega_p = \frac{g_{m3b}}{C_G}$$

At low frequency all the current goes into the diode; above ωp the capacitor takes most of it and the gate voltage falls. The output transistor turns the gate voltage back into current, with gm3a = K·gm3b:

$$i_{out} = g_{m3a} v_g = \frac{K\, i_{in}}{1 + s/\omega_p}$$

The mirror copies K times the input at low frequency and less above its pole. Since C_G is dominated by the two gates, C_G ≈ (1 + K)·Cgs3b, so

$$\omega_p \approx \frac{\omega_T}{1+K}$$

A larger copy ratio makes a slower mirror. [Measured with a capacitor nudge test: R = 1/gm3b = 1.72 kΩ, C_G ≈ 245 fF → fp ≈ 380 MHz; pz shows 382 MHz.]

### Why a mirror pole comes with a zero

Only part of the output current passes through the mirror. Write the transconductance as a direct share a_d and a mirrored share a_m (a_d + a_m = 1):

$$G_m(s) = G\left[a_d + \frac{a_m}{1 + s/\omega_p}\right] = G\,\frac{1 + s/\omega_z}{1 + s/\omega_p}, \qquad \omega_z = \frac{\omega_p}{a_d}$$

Putting both terms over one denominator produces a zero. It exists because the direct part never passes through the pole, and it sits at the pole frequency divided by the share that bypasses the mirror. Since a_d < 1, the zero is always above the pole: a pole–zero pair (doublet).

How the pair shapes the response:

- below ωp: flat;
- between ωp and ωz: the gain falls (the mirrored part is fading) and the phase lags;
- above ωz: flat again at a_d times the low-frequency value (only the direct part is left), and the phase comes back to 0.

The closer the zero is to the pole, the smaller the step and the less phase the pair costs. Limits: a_d → 0 gives a lone pole; a_d → 1 puts the zero on the pole and they cancel.

Examples:

- 5-transistor OTA: half the signal goes through the mirror, a_d = 1/2, so the zero is at 2ωp (the textbook result).
- RFC: the output current is 1/4 direct (M1a, M2a), 3/8 through the M3 mirror and 3/8 through the M4 mirror. An accidental 50 pF on the M3 gate node disabled only that mirror's 3/8 above a few MHz: pole 1.857 MHz, zero 2.905 MHz (ratio 1.56 ≈ 1/(5/8) = 1.6), and the GBW dropped to 5/8 of its value (131 → 82 MHz).

### Twin mirrors and the hidden pole

The M3 and M4 mirrors are identical, so both gate nodes have a pole at the same frequency. With both mirror paths,

$$G_m(s) \propto \frac{1}{4} + \frac{3/8}{1 + s/p_L} + \frac{3/8}{1 + s/p_R}$$

When p_L = p_R, the numerator contains a factor that cancels one of the two equal poles exactly, so pz lists only one pole at 382 MHz. Adding 50 fF to one gate node split the twins (317 and 382.6 MHz) and revealed the hidden zero between them (357 MHz; this model predicts 346 MHz).

## 6. Phase margin from the poles and zeros

Each pole and zero adds phase at the unity-gain frequency f_u:

$$PM = 180^\circ - \sum_{poles} \arctan\frac{f_u}{f_{p,i}} + \sum_{LHP\ zeros} \arctan\frac{f_u}{f_{z,j}}$$

A pole at fp takes away arctan(f_u/fp); a left-half-plane zero gives back arctan(f_u/fz). The dominant pole alone takes 90°.

Phase budget at f_u = 123 MHz from the open-loop pz analysis:

| Poles / zeros | Location | Phase |
|---|---|---|
| Dominant pole | 85.7 kHz | −90.0° |
| NMOS mirror gate nodes | 382 MHz | −17.9° |
| Pole 638 MHz with zero 693 MHz | doublet | −0.9° |
| Pole | 1.13 GHz | −6.2° |
| Complex poles | 1.68 ± j0.53 GHz | −7.6° |
| Complex zeros | 0.97 ± j0.31 GHz | +13.2° |
| Everything above 2.7 GHz | mostly cancelling pairs | −0.8° |
| **Phase margin** | | **69.8°** (AC: 70.0°) |

The NMOS K-mirror pole alone costs 18°. Raising it means a smaller gate area for M3/M4 (they use L = 1 µm), which trades against headroom, matching and flicker noise.

**Finding which node a pole belongs to (nudge test).** Add a small capacitor (≈ 20% of the node's capacitance, e.g. 50 fF) to one suspected node and rerun pz. Only that node's pole moves down noticeably; since a pole goes as 1/C, the shift also gives the node capacitance.

## 7. Input common-mode range and output swing

**Input range.** The tail node follows the input: V_tail = V_in + |VGS1|, with |VGS1| fixed by the fixed current.

- Top: the tail device needs VDD − V_tail ≥ VDS*₀ → V_in ≤ VDD − VDS*₀ − |VGS1| [= 1.8 − 0.25 − 0.591 = 0.959 V].
- Bottom: each input device needs V_tail − V_drain ≥ VDS*₁. M1b/M2b drain into the mirror gate nodes (≈ VGS3b = 0.776 V), higher than the folding nodes, so they limit first: V_in ≥ 0.776 + 0.17 − 0.591 = 0.355 V.

VDS* ≈ 2/(gm/ID) is used as the saturation voltage. [Checked at 0.355 V: M1b |VDS| = 0.177 V vs VDS* = 0.188 V.]

**Output range.** The cascode sources are fixed by their gate bias, V_S8 = Vbp2 + |VGS8| and V_S6 = Vbn2 − VGS6, so only the cascodes' VDS changes with Vout:

$$V_{out,max} = V_{S8} - V_{DS8}^* , \qquad V_{out,min} = V_{S6} + V_{DS6}^*$$

[1.362 − 0.2 = 1.16 V and 0.445 + 0.2 = 0.645 V; the DC transfer sweep shows the high-gain region from about 0.6 to 1.2 V.] The best possible range, with the bias set so the lower devices sit exactly at their edge, is VDD − Vov10 − Vov8 down to Vov4a + Vov6 [1.27 V to 0.53 V].

## 8. Noise

### One transistor

Thermal noise of the channel, as a current between drain and source:

$$\overline{i_n^2} = 4kT\gamma\, g_m$$

The noise power per hertz grows with gm; γ ≈ 2/3 for long channels. Referred to the gate (divide by gm²):

$$\overline{v_n^2} = \frac{4kT\gamma}{g_m}$$

To make a transistor quieter, increase its gm. [1.18 mS → 3.06 nV/√Hz.]

Flicker noise, as a gate voltage:

$$\overline{v_n^2} = \frac{K_f}{C_{ox} W L\, f}$$

Larger gate area means less noise; it rises at low frequency. As a drain current it is gm² times this.

### Referring an amplifier's noise to its input

1. For each transistor, find the fraction α of its noise current that reaches the output short-circuit current.
2. Independent noise sources add as powers: $\overline{i_{out}^2} = \sum_k \alpha_k^2\, \overline{i_{n,k}^2}$.
3. Divide by Gm²: $\overline{v_{in}^2} = \overline{i_{out}^2}/G_m^2$.

5-transistor OTA (all α = 1, Gm = gm1):

$$\overline{v_{in}^2} = \frac{8kT\gamma}{g_{m1}}\left(1 + \frac{g_{m3}}{g_{m1}}\right)$$

The load adds noise in proportion to gm3/gm1, so loads should run at a lower gm than the inputs (low gm/ID).

### RFC thermal noise

α per side: M1a 1, M1b K, M3b K, M3a 1, M9/M10 1. The tail cancels (common mode) and the cascodes contribute almost nothing (their source nodes are high-impedance). With gm3a = K·gm3b and Gm = (1 + K)·gm1:

$$\overline{v_{in}^2} = \frac{8kT\gamma}{g_{m1}}\left[\frac{1+K^2}{(1+K)^2} + \frac{K}{1+K}\frac{g_{m3b}}{g_{m1}} + \frac{1}{(1+K)^2}\frac{g_{m9}}{g_{m1}}\right]$$

The three terms are the input devices, the NMOS mirrors and the top mirror. [0.625 + 0.369 + 0.060 → 4.45 nV/√Hz; simulated floor 4.58 nV/√Hz.]

Why the input term is below 1: the signals of M1a and M1b come from the same input, so they add as amplitudes and the signal power grows as (1 + K)² = 16; their noises are independent, so only their powers add, 1 + K² = 10. Recycling strengthens the signal more than the noise it copies.

### RFC flicker noise

Same α values, but each device starts from a gate voltage K_f/(Cox·W·L·f):

$$\overline{v_{in}^2} = \frac{2}{C_{ox} f}\left[\frac{1+K^2}{(1+K)^2}\frac{K_{fp}}{W_1 L_1} + \frac{K}{1+K}\left(\frac{g_{m3b}}{g_{m1}}\right)^2\frac{K_{fn}}{W_{3b} L_3} + \frac{1}{(1+K)^2}\left(\frac{g_{m9}}{g_{m1}}\right)^2\frac{K_{fp}}{W_9 L_9}\right]$$

Same K factors as thermal noise, but the gm ratios are squared and each term is divided by that device's own gate area. [Simulated at 1 kHz: the NMOS mirrors produce 95% of the flicker noise (smallest gate area, NMOS); corner frequency ≈ 10 MHz.]

## 9. Offset

**Definition.** With the inputs shorted, the input voltage needed to bring the amplifier back to its intended output. Systematic offset comes from the design and is the same on every chip [80 µV, from the output's natural rest point of ≈ 1.04 V]; random offset comes from manufacturing mismatch and is described by its standard deviation.

**Threshold mismatch (Pelgrom).** For each transistor,

$$\sigma(V_T) = \frac{A_{VT}}{\sqrt{W L}}$$

Larger gate area averages over more random dopant atoms, so it matches better. (If A_VT is quoted for the difference of a pair, a single device has 1/√2 of it.)

**From a threshold error to an input offset.** A threshold error ΔV_T acts like a voltage in series with the gate, so the drain current changes by gm·ΔV_T. A share α reaches the output, and the input pair must cancel it with Gm·V_os:

$$V_{os} = \frac{\alpha\, g_m}{G_m}\,\Delta V_T$$

An input device's error appears one-for-one; a load's error is scaled down by its gm relative to the input's.

**Adding the errors.** The errors are independent, so variances add. For the RFC:

$$\sigma^2(V_{os}) = 2\left[\frac{1+K^2}{(1+K)^2}\frac{A_{VTp}^2}{W_1 L_1} + \frac{K}{1+K}\left(\frac{g_{m3b}}{g_{m1}}\right)^2\frac{A_{VTn}^2}{W_{3b} L_3} + \frac{1}{(1+K)^2}\left(\frac{g_{m9}}{g_{m1}}\right)^2\frac{A_{VTp}^2}{W_9 L_9}\right]$$

This is the flicker-noise formula with K_f/(Cox·f) replaced by A_VT². Offset behaves like noise at very low frequency, and the same devices dominate. Each device uses the A_VT of its own type. The current-factor (β) mismatch is left out: referred to the gate it is (ID/gm)·Δβ/β, which is small at high gm/ID. (Razavi, Design of Analog CMOS Integrated Circuits, eqs. 14.78–14.82, keeps it; dropping it gives the same result.)

**In gpdk180.** Monte Carlo (σ = 5.71 mV) and dcmatch (σ = 5.89 mV) agree. dcmatch's sensitivities match the factors α·gm/Gm within about 8%. But gpdk180 gives every transistor σ(V_T) = 4.0 mV regardless of W·L, so the simulated offset does not follow Pelgrom's area scaling; with a realistic A_VT of about 5 mV·µm the formula predicts σ ≈ 1.3–1.8 mV.
