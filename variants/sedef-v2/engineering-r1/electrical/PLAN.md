# Sedef electronics mock-up

Dry, unpowered geometry study in mm. A normal to the back of OD-E01 points towards +Z. The case axes follow the OD-000 coordinates. Class C from the PCB enclosure example in nx-modeling-strategy §8, with datums taken from the scan reconstructions. The separate solids represent installation and removal. Physical fit, temperature, material selection, fastening, service access, sealing and separation require review.

## Measured datums

The board transform is (44.92 − x, 237.0655 + y, −36.15 − z) after a 4 mm displacement to the rear of the original Sedef pose. The laminate lies between Z −36.150 and −34.588. H1 and H2 are the indicated mounting references. H5 and H6 are scanned openings only. Their use for secondary retention is an assumption requiring owner and donor confirmation.

| Reference | X | Y | Scan Ø | Screw envelope |
|---|---:|---:|---:|---|
| H1 | 44.917 | 237.0665 | 4.044 | M3 |
| H2 | 44.907 | 185.0565 | 4.012 | M3 |
| H5 | −12.599 | 239.0415 | 2.486 | M2 |
| H6 | −12.591 | 188.0575 | 2.460 | M2 |

See step/reports/OD-E01_power_pcb/measure/PARAM_TABLE.md, OD-E01_power_pcb.step and chassis/src/OD-C09_front_panel/build_od_c09_front.py in the base repository. The scan-derived points require caliper verification. All fastener interfaces show nominal envelopes and omit thread forms.

## Feature sequence

1. Constrained XY rectangle, Extrude, Edge Blend and pocket Extrude on E01_Cradle. Add four local united bosses at the measured centres with hole packages. Both side walls accept S11 frame hardware on X axes at Y 188 and 199, Z −52.5. See nx-curves-and-sketches §3, nx-solid-features §2–3 and nx-patterns-and-body-ops §4.
2. Constrained XY rectangle, Extrude, Edge Blend and Hole Package on the removable rear divider. The cradle has a top return and open bottom. This divider only reserves space for physical separation. No ingress or insulation rating is implied.
3. Revolve constrained profiles for the PCB and divider cap screws. Group points sharing diameter and depth into one Hole Package. See nx-solid-features §3.
4. Extrude a separate switch-card fit model on the bridge datum, blend the corners and add two holes. Revolve sleeves and screw envelopes, locate at X ±43 and Y 208. Extrude and blend three switch envelopes. Revolve plungers, button stops and the light guide on the S17 and S18 datums. Use nx-assemblies §5 and nx-journal-core §5 for common-volume and measurement checks.

The stock OD-E02 is a fused scan including caps and the tab. A rigid cap-aligned pose (x − 0.0986, 213.9908 − y, 72 − z) intersects the Sedef bridge, head and roof. The alternative is a mechanical surrogate with a custom footprint. It has no design for a circuit or switch interface.

## Sequence and holds

Install board screws from the rear before the divider. The frame screws approach from outside S11 before the skin. The switch card screws face the front and must be accessible before the skin is installed. Fit the key and guide caps from the front and join the larger stop disks from their back faces before closing. A dry assembly trial must check the closure path, stop bond, plunger preload, button travel and disassembly. There is no claim of electrical or operational compatibility.

Use the named-solid NX census, sketch DOF, measured fastener centres, bore volumes, STEP readback and pairwise common volumes as digital checks. Compare against the Sedef OD-E01, S01, S11, S12, S13 and key parts. Verify the head, crown and thermal keep-outs again when the neighbouring modules change.
