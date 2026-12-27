# Cadence files

Put the design files from Virtuoso here. Suggested contents:

```
cadence/
  RFC_lib/                 the Virtuoso library (schematic, symbol and testbench cellviews)
  netlists/
    rfc_openloop.scs       open-loop AC / pz / noise testbench netlist
    rfc_buffer.scs         unity-gain buffer: offset (dc, Monte Carlo, dcmatch) and slew (tran)
  schematics/
    rfc_core.png           schematic screenshot with the DC operating point annotated
    tb_openloop.png
    tb_buffer.png
```

How to export:

- **Library**: copy the library folder from your Virtuoso work area. It is plain files (OpenAccess); leave out lock files (`*.cdslck`).
- **Netlist**: in ADE, Simulation → Netlist → Display, then save the text. The netlist includes the model file path; that path points into your PDK installation and is not part of this repo.
- **Schematic images**: in the schematic window, File → Export Image, or a screenshot with the DC operating point annotated.

Do not commit the gpdk180 model files or any other PDK files: they are licensed by Cadence.
