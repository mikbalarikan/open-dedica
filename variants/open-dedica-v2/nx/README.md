# Three dry assemblies · NX 2206 · v04

View the [4K assembly films and component motion evidence](../media/README.md) for these three layouts.

[Open Dedica V2](../README.md) · [Shared hardware](../../../docs/bom.csv) · [Safety notes](../../../docs/SOURCING_GUIDE.md)

| [B1 · Narrow spine](B1/B1_MASTER.step) | [A2 · Twin](A2/A2_MASTER.step) | [A3 · Elbow](A3/A3_MASTER.step) |
|---|---|---|
| ![Green side reservoir](B1/hero.png) | ![Red diagonal arm](A2/hero.png) | ![Plum right column](A3/hero.png) |
| [Exploded study](B1/exploded.png) · [Bounds](B1/drawing.png) | [Exploded study](A2/exploded.png) · [Bounds](A2/drawing.png) | [Exploded study](A3/exploded.png) · [Bounds](A3/drawing.png) |
| [Parts](B1/parts.csv) · [Review](B1/review.json) · [Gaps](B1/clearance.csv) | [Parts](A2/parts.csv) · [Review](A2/review.json) · [Gaps](A2/clearance.csv) | [Parts](A3/parts.csv) · [Review](A3/review.json) · [Gaps](A3/clearance.csv) |

These dry studies replace the supporting frame and retain nine reference solids per machine. The layouts describe proposed clearances and require physical verification. B1 uses a side reservoir, A2 carries the pump in a low bridge and A3 keeps the cup area open with controls on the right. Keep an empty 72, 125 or 112 mm respectively on the left for the tank. All three need room for the pitcher on the right. Costs and suppliers are unknown. Do not fabricate or energise these studies.

Use X right, Y up and Z toward the user. The worktop is Y0, the front datum Z0 and the midplane X0. Input (x, p, h) maps to (X, Y, Z) = (x, h, −p). All geometry is in mm. The [native journal](source/build.py) builds editable part histories from sections, arcs, spline guides and features, then positions the hardware. The archived A3 flowmeter used its own AP203 translation. A clean rebuild uses a rigid copy of the A2 OD-H24 for both B1 and A3. Original transforms and volumes were checked for equivalence. The nine OD solids have no claimed fit validation. V2-W06 occupies valve space only. V2-S02 is a tube placeholder. Panel pilots, supports and retainers are preliminary. Assembly poses use common coordinates. The reference datum is external to the physical bill.

## Review

| Study | Width × depth × height, parked | Locked depth | Components | Static pairs | Designed contacts | Usable mL at MIN12 |
|---|---|---:|---:|---:|---:|---:|
| B1 | 188 × 356 × 279.74 | 432.08 | 29 | 406 | 20 | 1071 |
| A2 | 238 × 352 × 280 | 433.08 | 30 | 435 | 20 | 1076 |
| A3 | 232 × 365 × 272 | 441.08 | 31 | 465 | 22 | 1033 |

NX reopened each assembly in a separate session and evaluated all component pairs by minimum distance and an interference check for gaps up to 0.01 mm. Independent OCCT common volumes were checked on the candidate pairs in the assembly STEP. No unintended positive static volumes remained. The per-layout interfaces.json lists the intended contacts. The edit.json files record changing deck_y by 0.5 mm in a separate copy and returning to nominal. They include actual volume and occurrence changes. STL reload thresholds are 1% relative volume error and 0.1 mm bounds error. STEP relative volume limit is 0.01%. Those thresholds concern exchange accuracy only. No manufacturing tolerance has been assumed.

Dry kinematic samples cover the locked portafilter to −55° in 1° steps, 15 mm down at −50° in 1 mm steps and 150 mm forward in 5 mm steps. The tray moves 145 mm in 5 mm steps. The reservoirs lift in 1 mm steps and translate left in 2 mm steps. A 95 mm cup has 5.296 mm of vertical clearance. The normal path clears at the sampled poses. All three retain a failed overtravel test from +1° through +10°. Do not force the handle past the lock. At 75 degrees, a centred jug with a 35 mm hand margin fails on B1 and A2. A3 also fails at 60 degrees. A trial second rotation clears the sampled jug poses. Joint travel and actual hand access remain unverified.

Level water estimates use the modeled internal section minus two provisional valve volumes. Fill and residual levels both have 12 mm allowances. At 17 mm residual A3 falls below one litre. Heater clearance to the A2 support is 8.156 mm. A printed support would miss the project’s 10 mm preliminary screen. Validate support material, thermal cutouts, portafilter torque, seals, retention, drainage, overflow, cable and hose paths, pressure, electrical separation, stability, food contact and brewing before any release. Service gauges assume the preliminary fastener axes. No bend, build orientation or bed fit has been established.

Each review.json uses parked for width, depth and height, area in cm², reduction in percent against 256 × 450, and use and stress for usable mL at 12 and 17 mm residual. The deviation.csv files report two-way distances to independent shape references, with 60,000 surface samples per region in each direction. Incomplete transparent parts and inconsistent hidden faces make those references unsuitable for dimensions.

## Reproduction

Use the external Siemens NX 2206 installation and the owner's version 2 journal harness. Supply local paths through the parameters of [rebuild.ps1](source/rebuild.ps1). Choose a new directory outside this checkout and run one design at a time. The local NX installations and the harness are separate dependencies. Native files with machine metadata stay in the private delivery. The repository contains the generating source and named assembly STEP files.

```powershell
& .\source\rebuild.ps1 -Code B1 -Harness $HarnessRoot -NxBin $NxBin -Output $OutputRoot
python -B source/exchange_check.py (Join-Path $OutputRoot B1)
```

The exchange check uses OCP 7.9, NumPy and trimesh to split the assembly AP214 and tessellate each component. Keep the assembly, datum and sibling parts in one folder. Open V2-DATUM first, followed by the matching master. Use a clean session when switching layouts. File hashes can differ between builds.

Adapted from Open Dedica by mikbalarikan and contributors under [CC BY 4.0](../../../LICENSE). The new supports, shells and access studies change the D12 layout. Existing marks and attribution remain with their owners. See [source history](../README.md). Refs #10, #57, #58.
