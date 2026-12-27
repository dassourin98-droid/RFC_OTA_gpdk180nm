# Recycling Folded Cascode OTA in gpdk180

A from-scratch reproduction of the **Recycling Folded Cascode (RFC)** amplifier (RFC1) from

> R. S. Assaad and J. Silva-Martinez, "The Recycling Folded Cascode: A General Enhancement of the Folded Cascode Amplifier," *IEEE Journal of Solid-State Circuits*, vol. 44, no. 9, Sept. 2009.

building on the authors' first, fully differential version of the idea in *Electronics Letters* (2007; see [References](#references)),

designed in Cadence Virtuoso with the generic **gpdk180** process, sized with the **gm/ID method**, and checked against hand analysis at every step: transconductance, gain, poles and zeros, phase margin, input and output ranges, noise, offset and slew rate.

## What the RFC does

A conventional folded cascode (FC) wastes the current in its folding branches: those transistors only supply bias current and do not contribute to the transconductance. The RFC splits each input transistor into two halves (M1a/M1b, M2a/M2b) and turns the folding current sources into K:1 current mirrors (M3a/M3b, M4a/M4b, K = 3). The current of one half is mirrored, multiplied by K, into the opposite side, so the same supply current gives

- **Gm = gm1a · (1 + K)**: about 2× the FC's Gm for K = 3 at the same power,
- **higher output resistance**: the transistors at the folding nodes carry less DC current, so their rds is larger,
- **faster, symmetric slewing**: ideally 2K·Ib/CL instead of 2Ib/CL.

## Results

VDD = 1.8 V, CL = 5.6 pF, K = 3. Simulated with Spectre (gpdk180, typical, 27 °C).

| Parameter | This work (gpdk180) | Paper RFC1 (TSMC 0.18 µm) |
|---|---|---|
| Amplifier current / power | 785 µA / 1.41 mW | 800 µA / 1.44 mW |
| DC gain (open loop) | 63.5 dB | 60.9 dB (sim) |
| Unity-gain frequency | 123.2 MHz | 134.2 MHz |
| Phase margin | 70.0° | 70.6° |
| Slew rate (rise / fall) | +98.4 / −101 V/µs | 94.1 V/µs |
| Integrated input noise, 1 Hz–100 MHz | 68.9 µV rms | 48.5 µV rms |
| Random offset (3σ) | 17.7 mV | 7.6 mV |
| Input common-mode range | 0.355–0.959 V | – |
| Output swing (high-gain region) | ≈ 0.6–1.2 V | – |
| Gate area (Σ W·L) | 245 µm² | 284 µm² |
| FoM_SS = GBW·CL/I | 879 MHz·pF/mA | 939 MHz·pF/mA |
| FoM_LS = SR·CL/I | 711 (V/µs)·pF/mA | 659 (V/µs)·pF/mA |

The small-signal and slew results match the paper closely. Noise and offset are higher only because of gpdk180's models: its flicker noise is stronger, and it gives every transistor the same threshold mismatch (σ = 4 mV) regardless of size. See [results/results_summary.md](results/results_summary.md) for the full table and notes.

## Device sizes

| Devices | W/L (µm) | ID (µA) | gm/ID (S/A) | Role |
|---|---|---|---|---|
| M1a, M1b, M2a, M2b (PMOS) | 52.6/0.36 (6 × 8.77) | 100 | 11.8 | split input pair |
| M3a, M4a (NMOS) | 21.4/1.0 (3 × 7.12) | 300 | 6 | K-mirror outputs |
| M3b, M4b (NMOS) | 7.12/1.0 | 100 | 6 | K-mirror diodes |
| M11, M12 (NMOS) | 7.0/0.36 | 100 | 10 | cascodes on the diodes |
| M5, M6 (NMOS) | 14.0/0.36 (2 × 7.0) | 200 | 10 | folding cascodes |
| M7, M8 (PMOS) | 26.1/0.18 (3 × 8.69) | 200 | 10 | top cascodes |
| M9, M10 (PMOS) | 25.6/0.36 (3 × 8.54) | 200 | 6 | self-biased top mirror |
| M0 (PMOS) | 138.6/0.5 (14 × 9.9) | 400 | 8 | tail current source |

Bias: Vbn2 = 1.1 V, Vbp2 = 0.67 V, M0 mirrored from a diode fed by a 400 µA source, input common mode 0.9 V. All bulks are tied to their sources (VSB = 0) by design; see [docs/design_notes.md](docs/design_notes.md) for what this means on silicon. Every finger is ≤ 10 µm wide, because the gpdk180 NMOS model is binned at W = 10 µm (see [gmid/README.md](gmid/README.md)).

## Selected plots

| | |
|---|---|
| Open-loop gain and phase | ![AC](results/figures/ac_openloop_gain_phase.png) |
| Input-referred noise | ![Noise](results/figures/noise_input_referred.png) |
| Offset, Monte Carlo (200 runs) | ![Offset](results/figures/offset_montecarlo_histogram.png) |
| Slew test, unity-gain buffer | ![Slew](results/figures/slew_transient_buffer.png) |

## Repository layout

```
README.md                    this file
docs/theory.md               the theory, step by step: Gm, Rout, mirror poles, pole-zero pairs,
                             phase margin, ranges, noise, offset, slew rate
docs/design_notes.md         sizing decisions and everything learned while debugging
docs/simulation_guide.md     how each testbench was set up in Virtuoso/ADE, with expressions
docs/future_work_fully_differential.md
                             plan for the fully differential RFC with common-mode feedback,
                             tested as a capacitive unity-gain buffer (as in the 2007 letter)
results/results_summary.md   full comparison with the paper
results/figures/             simulation screenshots
gmid/                        gm/ID characterization of gpdk180: raw exports, lookup tables,
                             Python scripts and design charts
cadence/                     place for the Virtuoso library and netlist (see cadence/README.md)
```

## Design flow

1. Budget: Ib = 200 µA, total 800 µA; target GBW = 134 MHz into 5.6 pF gives Gm = 4.72 mS.
2. gm/ID characterization of gpdk180 NMOS and PMOS (W = 10 µm, six lengths) and lookup tables.
3. Sizing every device from its gm/ID, length and current (input pair for Gm and noise; mirrors at low gm/ID for matching, noise and a fast mirror pole).
4. Full-circuit DC operating-point check and fixes.
5. Open-loop AC: gain, GBW, phase margin; pz analysis and a capacitor "nudge test" to identify the poles.
6. Input common-mode range and output swing, by hand and by DC sweep.
7. Noise: thermal and flicker formulas derived, then checked with the noise analysis and noise summary.
8. Offset: formula derived, then checked with Monte Carlo and dcmatch.
9. Slew rate in a unity-gain buffer.

## Future work

The original RFC (2007 letter) is fully differential, with common-mode feedback setting the output level, and was tested in closed loop as a capacitive unity-gain buffer. [docs/future_work_fully_differential.md](docs/future_work_fully_differential.md) describes how to extend this design that way: what changes in the core, why the CMFB is needed and which kind to choose, the slew-rate argument, the closed-loop test bench, the measurements, and an order of work that also reproduces the letter's FC-versus-RFC comparison.

## Tools

Cadence Virtuoso IC6.1.8 with ADE Explorer and Spectre, gpdk180 v3.3 (Cadence generic PDK), Python 3 with NumPy and Matplotlib for the gm/ID tables (`pip install -r requirements.txt`).

The PDK model files are not included: gpdk180 is distributed by Cadence under its own licence.

## References

1. R. S. Assaad and J. Silva-Martinez, "The Recycling Folded Cascode: A General Enhancement of the Folded Cascode Amplifier," *IEEE Journal of Solid-State Circuits*, vol. 44, no. 9, Sept. 2009. The design reproduced here (RFC1).
2. R. Assaad and J. Silva-Martinez, "Enhancing general performance of folded cascode amplifier by recycling current," *Electronics Letters*, vol. 43, no. 23, Nov. 2007, doi: [10.1049/el:20072031](https://doi.org/10.1049/el:20072031). The first proposal of the RFC: why the input transistors are split, why the mirrors are driven crosswise, and the fully differential version with CMFB. Summarized in [docs/theory.md, section 3.7](docs/theory.md#37-where-these-steps-come-from-the-2007-letter).
3. P. G. A. Jespers and B. Murmann, *Systematic Design of Analog CMOS Circuits Using Pre-Computed Lookup Tables*, Cambridge University Press, 2017. The gm/ID sizing method.
4. B. Razavi, *Design of Analog CMOS Integrated Circuits*, 2nd ed., McGraw-Hill, 2017, ch. 14 (mismatch and offset).

The papers themselves are not included in this repo; they are copyrighted by their publishers.
