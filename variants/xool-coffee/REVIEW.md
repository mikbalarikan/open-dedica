# XOOL Coffee · XC-01 — Digital Mechanical & Safety Review

13 December 2026 · **Dry, disconnected digital review only.** No fabrication, powered test, pressure test, food-contact qualification, or electrical certification has taken place.

## Reference & coordinate frame

- **Source assembly:** [`chassis/OD-000_open_dedica_assembly.step`](../../chassis/OD-000_open_dedica_assembly.step) at commit `f0308971cfb78026133d71d9a21847f16a210cb2`
- **Source SHA-256:** `46e32f1bc93c7104065fd005781ef2bae75a9efd734d748954eb7ffcdb2180bf`
- **Published STEP:** [`cad/XOOL-Coffee-XC01.step`](cad/XOOL-Coffee-XC01.step)
- **Published SHA-256:** `728aa3c65c2fcc5d4e15dd2da237f8f4fff9d41f460e4df92e63636135d87791`
- **Units & datum:** Millimetres (`mm`). `+X` points right, `+Y` points up, `+Z` points forward toward the operator. Counter surface is `Y = -14.0 mm`. Brew group axis is parallel to `Y` through `(X = 0.0, Z = 32.0 mm)`.

## Donor preservation & relocation ledger

`OD-G01` (group head housing), `OD-G04` (shower screen / brew gasket support), and `OD-G10` (51 mm portafilter) remain at their **exact installed `OD-000` world transforms**. The six internal hydraulic and electronic donor modules are rigidly relocated into the compact `176 × 318 mm` machinery bay and upper brow:

| Donor ID | Description | Proposed World BB Center (X, Y, Z mm) | Proposed World Bounds (mm) | Transform vs `OD-000` |
| --- | --- | --- | --- | --- |
| `OD-G01` | Group head housing | `0.0, 190.9, 32.0` | `X[-50.0, 50.0] Y[176.8, 205.0] Z[-18.0, 82.0]` | Preserved (identity) |
| `OD-G04` | Brew gasket support | `1.7, 194.4, 32.2` | `X[-34.6, 38.0] Y[185.8, 203.0] Z[-5.6, 70.0]` | Preserved (identity) |
| `OD-G10` | 51 mm portafilter (locked) | `32.4, 161.8, 88.5` | `X[-48.2, 112.9] Y[132.3, 191.3] Z[-16.5, 193.5]` | Preserved (identity) |
| `OD-H01` | ULKA EP5 vibratory pump | `-10.0, 44.0, -113.0` | `X[-71.0, 51.0] Y[16.4, 71.6] Z[-140.0, -86.0]` | Rigid translation |
| `OD-H11` | 1300 W thermoblock | `-16.0, 150.0, -104.0` | `X[-59.1, 27.1] Y[96.6, 203.4] Z[-129.4, -78.6]` | Rigid translation |
| `OD-H22` | 3-way bypass valve | `-34.0, 40.0, -61.0` | `X[-53.9, -14.1] Y[17.7, 62.3] Z[-81.9, -40.1]` | Rigid translation |
| `OD-H24` | Flowmeter | `-22.0, 238.0, -110.0` | `X[-50.5, 6.5] Y[216.2, 259.8] Z[-130.4, -89.6]` | Rigid translation |
| `OD-E01` | Mains power PCB | `59.0, 145.0, -90.0` | `X[45.6, 72.4] Y[115.1, 174.9] Z[-140.1, -39.9]` | Rigid translation into sealed dry bay |
| `OD-E02` | Control UI PCB | `0.0, 245.0, 52.0` | `X[-38.4, 38.4] Y[218.2, 271.8] Z[27.9, 76.1]` | 90° rotation about Z + translation into brow |

## Structural load path & mating interfaces

- **Group torque load path:** `OD-G01` bolts upward via `4 × M4` fasteners on the exact measured `88.0 × 88.0 mm` hole pattern `(±44.0, 205.0, -12.0)` and `(±44.0, 205.0, +76.0)` into `XC-03` (`10 mm` cantilever bridge, central `Ø32 mm` water-inlet clearance bore at `X=0, Z=32`). `XC-03` transfers vertical and torsional loads into twin spine columns `XC-02L` (`X[-74, -64]`) and `XC-02R` (`X[24, 34]`), anchored to the `6 mm` `XC-01` structural base deck (`Y[-6, 0]`) and four `XC-08` vibration-damping feet (`Y[-14, -6]`).
- **Cosmetic enclosure decoupling:** `XC-10` (XOOL Orange C-spine) and `XC-11` (side armor panels) carry no assigned portafilter torque load.

## Automated verification results

| Check | Result | Evidence |
| --- | --- | --- |
| Native Fusion B-Rep solidity | **76 / 76 valid watertight solids** (`all_solid = true`) | [`checks/interference_report.json`](checks/interference_report.json) |
| Full assembly static interference | **0 interferences (`0.0000 mm³`)** across all 76 bodies (2,850 pairs) | [`checks/interference_report.json`](checks/interference_report.json) |
| Portafilter bayonet sweep (`-55°` to `0°`) | **0.0 mm³ interference** at every sampled angle; **5.915 mm** minimum clearance to `XC-14` collar / `XC-15` splashback / `XC-10` housing | [`checks/portafilter_sweep.json`](checks/portafilter_sweep.json) |
| STEP AP214 round-trip reimport | **76 / 76 valid solids** reimported; **0.00 mm** bounding-box drift (`X[-88.23, 112.89]`, `Y[-14.03, 297.03]`, `Z[-228.53, 193.48]`); total volume `4,106,736.58 mm³` | [`checks/step_roundtrip.json`](checks/step_roundtrip.json) |
| Cup clearance (locked `OD-G10` to `XC-25` grate) | **104.3 mm** (`Y = 132.3 mm` spout bottom minus `Y = 28.0 mm` grate top) | CAD bounds |
| Drip tray & reservoir nominal geometry | Tray basin `XC-23` ~`320 mL` internal volume; reservoir `XC-12` ~`1.72 L` gross (`~1.45 L` usable), straight vertical `+Y` withdrawal | CAD bounds |

## Safety & thermal separation review

1. **Wet / dry electrical barrier:** `XC-04` forms a solid 4 mm L-shaped dielectric barrier (`X = 36..40 mm`, floor `Y = 84..88 mm`, roof `Y = 200.5..204.5 mm`) isolating `OD-E01` mains electronics above and laterally separated from `OD-H01`, `OD-H22`, and `OD-H11`. Gravity directs any hydraulic weep downward to the base deck, away from mains circuitry.
2. **Rear thermal & tank isolation:** `XC-05` (`Z = -147.5..-143.5 mm`) separates the removable smoked reservoir from the machinery bay; `XC-10`'s sealed tank shelf (`Y = 32..36 mm`) separates the water tank above from the lower-rear IEC C14 mains plinth (`XC-30`, `Y = 0..32 mm`).
3. **Thermoblock heat management:** `OD-H11` maintains `>= 13.6 mm` rear gap to `XC-05` (mounted via four `XC-07` stainless standoffs), `>= 25.0 mm` vertical gap above `OD-H01`, `>= 8.9 mm` gap to `XC-04`, and vents naturally through both the left-side functional louvers (open on `-X` only; right `+X` dry electronics side remains sealed behind louvers) and the upper convection chimney beneath `XC-20` cup warmer. **No PLA is permitted** anywhere in the chassis or near `OD-H11`.
4. **Protective functions:** The original 192 °C thermal cutoff (TCO), earthing of exposed stainless steel panels (`XC-15`, `XC-20`, `XC-25`), RCD/GFCI bench protection, and strain-relieved high-temp silicone/PTFE tubing remain mandatory before any powered test.

## Open items before dry prototyping

- Measure actual `OD-H01`, `OD-H11`, `OD-H22`, `OD-H24`, `OD-E01`, and `OD-E02` physical brackets, hose barbs, and cable bend radii against the digital packaging envelope (tracked upstream in [#10](https://github.com/mikbalarikan/open-dedica/issues/10)).
- Detail captive M4/M3 fasteners, heat-set inserts, magnetic drip-tray detents, removable service-panel clips, and button actuator travel between `XC-18` caps and `OD-E02` tactile switches.
- Verify dry portafilter lock entry/stop angles and straight tray/tank withdrawal clearances on a physical bench mockup before freezing tooling.
- Confirm water-tank outlet check-valve seal geometry and drip-tray overflow drainage path.
- Note: External OGUZ Atölye `tools/jobstate.py` checks do not apply to this independent community variant and were not run.
