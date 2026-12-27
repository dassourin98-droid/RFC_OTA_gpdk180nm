# Recycling Folded Cascode (RFC) in gpdk180 — results vs. paper

Reproduction of RFC1 from R. S. Assaad and J. Silva-Martinez, "The Recycling Folded Cascode: A General Enhancement of the Folded Cascode Amplifier," IEEE JSSC, vol. 44, no. 9, Sept. 2009.

Design: Cadence Virtuoso, Spectre, gpdk180 (section "stat"), VDD = 1.8 V, CL = 5.6 pF, K = 3, sized with the gm/ID method.

## Performance summary

| Parameter | This work (gpdk180, simulated) | Paper RFC1 (TSMC 0.18 µm) | Notes |
|---|---|---|---|
| Supply / load | 1.8 V / 5.6 pF | 1.8 V / 5.6 pF | |
| Amplifier current | 785 µA | 800 µA | tail 399.8 µA + 2 × 192.5 µA; bias reference excluded |
| Amplifier power | 1.41 mW | 1.44 mW | 2.13 mW including the 400 µA 1:1 bias reference |
| DC gain (open loop) | 63.5 dB | 60.9 dB (sim, Fig. 6) | paper's simulation includes the 560 kΩ feedback load |
| Dominant pole | 85.5 kHz | – | Rout ≈ 320 kΩ |
| Unity-gain frequency | 123.2 MHz | 134.2 MHz | paper value derived from measured settling (β = 0.5) |
| GBW from \|A(10 MHz)\| | 131 MHz | – | ≈ Gm/(2πC), Gm = 4.68 mS |
| Phase margin | 70.0° | 70.6° | |
| Slew rate (rise / fall) | +98.4 / −101 V/µs | 94.1 V/µs (measured) | unity-gain buffer, 0.65 → 0.95 V step |
| Input-referred thermal noise | 4.58 nV/√Hz | – | hand estimate 4.45 nV/√Hz |
| Integrated noise, 1 Hz–100 MHz | 68.9 µV rms | 48.5 µV rms | excess is flicker (corner ≈ 10 MHz in gpdk180) |
| Systematic offset | 80 µV | – | unity-gain buffer, nominal |
| Random offset, 3σ | 17.7 mV | 7.6 mV | gpdk180 applies a flat σ(V_T) = 4 mV per device, not area-scaled |
| Input common-mode range | 0.355–0.959 V | – | |
| Output swing (high gain) | ≈ 0.6–1.2 V | – | limited by M6 / M8 saturation |
| Total gate area (W·L) | 245 µm² | 284 µm² | gate area only, bias reference excluded |
| FoM_SS = GBW·CL/I | 879 MHz·pF/mA | 939 MHz·pF/mA | |
| FoM_LS = SR·CL/I | 711 (V/µs)·pF/mA | 659 (V/µs)·pF/mA | |

## Device sizes and gate area

| Devices | This work (W/L, µm) | Area (µm²) | Paper (W/L, µm) | Area (µm²) |
|---|---|---|---|---|
| M1a, M1b, M2a, M2b (PMOS) | 4 × 52.6/0.36 (6 × 8.77) | 75.8 | 4 × 64/0.36 | 92.2 |
| M3a, M4a (NMOS) | 2 × 21.4/1.0 (3 × 7.12) | 42.7 | 2 × 24/0.5 | 24.0 |
| M3b, M4b (NMOS) | 2 × 7.12/1.0 | 14.2 | 2 × 8/0.5 | 8.0 |
| M5, M6 (NMOS) | 2 × 14.0/0.36 (2 × 7.0) | 10.1 | 2 × 16/0.18 | 5.8 |
| M11, M12 (NMOS) | 2 × 7.0/0.36 | 5.0 | 2 × 8/0.18 | 2.9 |
| M7, M8 (PMOS) | 2 × 26.1/0.18 (3 × 8.69) | 9.4 | 2 × 64/0.18 | 23.0 |
| M9, M10 (PMOS) | 2 × 25.6/0.36 (3 × 8.54) | 18.4 | 2 × 64/0.5 | 64.0 |
| M0 tail (PMOS) | 138.6/0.5 (14 × 9.9) | 69.3 | 128/0.5 | 64.0 |
| Total | | 245.0 | | 283.8 |

Bias: Vbn2 = 1.1 V, Vbp2 = 0.67 V (ideal sources), M0 mirrored from a 14 × 9.34/0.5 µm reference fed by an ideal 400 µA source. All bulks are tied to their sources (VSB = 0) by design, consistent with the gm/ID characterization at VSB = 0. PMOS wells can be tied to source directly on silicon; NMOS would need deep n-well (triple-well) devices. Without them, only the NMOS cascodes M5/M6 and M11/M12 (sources at about 0.44 V) would see body effect: their VGS would rise by roughly 0.1 V, which a slightly higher Vbn2 absorbs. Fingers kept at or below 10 µm because the gpdk180 NMOS model is binned at W = 10 µm.

## Notes on the differences

- Noise: the thermal floor matches the hand formula within 3%. The integrated noise is higher than the paper's because gpdk180's flicker noise is stronger (95% of the 1 kHz noise comes from the NMOS mirrors M3/M4).
- Offset: Monte Carlo (200 points, mismatch only, σ = 5.71 mV) and dcmatch (method=statistics, σ = 5.89 mV) agree. The per-device sensitivities match the hand factors α·gm/Gm within about 8%, but gpdk180 gives every transistor σ(V_T) = 4.0 mV regardless of W·L, so the 3σ value reflects the PDK's mismatch model rather than the sizing.
- Phase margin: the NMOS K-mirror gate nodes (pole at 382 MHz, C ≈ 245 fF, R = 1/gm3b) cost about 18° at crossover; the remaining poles and zeros roughly cancel.

## Figures

| File | What it shows |
|---|---|
| [ac_openloop_gain_phase.png](figures/ac_openloop_gain_phase.png) | Open-loop gain and phase; markers at the dominant pole (85.5 kHz, −44.4°, 60.5 dB) |
| [pz_summary_openloop.png](figures/pz_summary_openloop.png) | Pole–zero summary of the open-loop amplifier |
| [dc_transfer_sweep.png](figures/dc_transfer_sweep.png) | Open-loop DC transfer, non-inverting input swept 895–905 mV |
| [noise_input_referred.png](figures/noise_input_referred.png) | Input-referred noise density, 1 Hz–1 GHz, log–log |
| [noise_summary_1kHz.png](figures/noise_summary_1kHz.png) | Noise contributions at 1 kHz (flicker) |
| [noise_summary_100MHz.png](figures/noise_summary_100MHz.png) | Noise contributions at 100 MHz (thermal) |
| [offset_montecarlo_histogram.png](figures/offset_montecarlo_histogram.png) | Offset, 200 Monte Carlo runs, mismatch only |
| [offset_dcmatch_summary_1.png](figures/offset_dcmatch_summary_1.png), [\_2](figures/offset_dcmatch_summary_2.png) | dcmatch per-parameter contributions and sensitivities |
| [slew_transient_buffer.png](figures/slew_transient_buffer.png) | Unity-gain buffer, 0.65 → 0.95 V steps at 5 MHz |
| [pitfall_floating_bulk_PM8.png](figures/pitfall_floating_bulk_PM8.png) | PM7 (bulk wired to source) next to PM8 (bulk left open) |
