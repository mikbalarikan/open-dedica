# Open Dedica  /  Sedef 02 R1

**Engineering review hold · 13 December 2026 · 1–10 dry samples**

Use this issue to review feasibility, request quotations and plan dry fit checks. No part, procurement list or appliance has manufacturing approval. Do not power, pressurize, fill or use a prototype based on this package. The unverified control electronics, thermal protection, fluid circuit, brew group strength, actual fasteners and material selections are release blockers.

## Start here

1. [Illustrated guide and mechanical BOM](R1-Review.pdf) has six internal Blender views, critical stack dimensions, proposed fit sequence and 1/10 unit counts.
2. [Complete neutral assembly](CAD/Sedef-02-R1-assembly.step) contains 145 named solids in groups. [Individual AP214 files](CAD/individual/) cover the 42 unique detail sheets in their installed coordinates. E09 is a switch reference. E05 is a mechanical coupon only. Use the [occurrence index](register/02_Occurrences.csv) to place repeats.
3. [55 A3 drawings](drawings/Sedef-02-drawings.pdf) comprise one general arrangement, 42 details and 12 bore maps. [DXF sheets](drawings/sheets/), [13 section references](drawings/profiles/) and [two proposed developments](development/README.md) have different purposes. Read the [drawing key](drawings/DRAWINGS.md) and [process notes](DFM.md) first.
4. [Mechanical BOM](register/01_BOM.csv) covers 77 lines and all 145 occurrences. The 57 screw envelopes include the two conditional H5/H6 positions. The two OD-H11 gauges, three switch plungers, installed donor assemblies and unapproved inserts must be kept distinct from purchase demand.
5. [Release gates](register/09_Release_gates.csv) cover all 40 outstanding lines identified among [119 original OD records](register/06_OD_reconciliation.csv) and additional design issues. The replacement control card, wiring, thermal protection, hose and drain routes, connectors, seals, adhesives, coatings and market requirements do not have a released manufacturing definition.

## Fit sequence to evaluate

The assembly frame uses X right, Y up, Z forward. The body without its portafilter is 168 × 302.2 × 265 mm in width, overall depth and height, including controls. With the portafilter locked the envelope becomes approximately 176.04 × 377.08 × 265 mm. The centre of the brew group is X0 Z32.

1. Set the case on a fixture with open ends. Prepare the 20-member mantle set including the bezel, keys, stops and inserts. Use temporary retainers until bond or positive retention has been developed.
2. Prepare the 38-member deck set with the pump cradle, thermoblock support, meter shelf and verified donor mock-ups outside the mantle. Use inert clearance gauges for T04/T05. Offer the deck upward from below. Check the four lower fasteners and the underside tool path. Fit the foot pads after access checks.
3. Prepare the 57-member upper set including posts, arms, valve, group, electronics cradle and front interface. Use dummy electrical parts. Lower through the open crown. Check the two right post taps, button stops and guide while seating the posts. Secure the heel positions from below using the four access holes. Confirm tool room and repeat disassembly before locking joints.
4. Only after access and connection trials, offer the crown tubes, separator and cover. Check the tray by lifting 5 mm and withdrawing toward +Z. Lift the tank vertically with trial hoses disconnected. Check the handle stop and axial insertion separately.

The three sets describe the [insertion test](checks/insertion.json), including loose reference envelopes. The exact hardware order and the thirty subsequent items still need a physical build. [Electrical fit checks](electrical/FIT.md) list the specific H5/H6 and E05 restrictions.

## Drawing and QC registers

| File | Purpose |
|---|---|
| [03 First article](register/03_First_article.csv) | Candidate material and finish, route, features, trial targets and signoff fields |
| [04 Joints](register/04_Joints.csv) | 59 ordered positions with bearing planes, entry coordinates, stack, engagement and bottom margins |
| [05 Fasteners](register/05_Fasteners.csv) | Screw size totals for fit checks. Material, drive, length and torque approval remains open |
| [07 Tap map](register/07_Tap_map.csv) | 47 direct tap intentions matched to STEP cylindrical faces. Nominal diameters must not be treated as tapping drills |
| [08 Cylinders](register/08_Cylinders.csv) | 154 complete cylindrical regions with axis coordinates, local spans and receiver references |

## Digital evidence and limits

* NX 2206 generated a parametric master, 160 fully constrained sketches and 65 hole features. [NX results](checks/result.json) and [independent AP214 checks](checks/review.json) cover the 144 native solids. The local native assembly has 144 fixed, separately extracted parts. All reopened at the original coordinates, [recorded here](checks/native-review.json). Edit the master for history. The separate extracted parts are static.
* NX omitted OD-H24 when importing the donor STEP. Its independently extracted shape is present in the complete neutral assembly. [Assembly readback](checks/assembly.json) checks 145 solids. [Individual file checks](checks/individual.json) record bounds, volume and hashes. The [nominal interference report](checks/collision.json) screens 10,440 pairs, evaluates 399 Boolean candidates and finds zero penetrations above 0.00001 mm³ and zero solver errors. Contact can include an intended support or a fit that would bind at tolerance.
* Two insertion paths were checked at ten nonzero offsets each. [Service checks](checks/service.json) include a tray lift and pull, tank extraction and handle rotation at 5° increments from −55° to lock. The handle interferes with OD-G01 at +5° and +10° past lock. Samples leave the continuous path, bayonet capture, tool access, loading, tolerance variation, heat, hoses and conductors unproven.
* A chosen market and use category are still required. For household scope review, consult [IEC 60335-1](https://webstore.iec.ch/en/publication/61880), [its amendment](https://webstore.iec.ch/en/publication/85018) and [IEC 60335-2-15](https://webstore.iec.ch/en/publication/70372), which lists coffee makers. If the EU is in scope, the [European Commission food contact overview](https://food.ec.europa.eu/food-safety/chemical-safety/food-contact-materials/legislation_en) is a starting point for material and finished-product assessment. These references establish no conformity claim.

Based on [Open Dedica](https://github.com/mikbalarikan/open-dedica/tree/4c5387b4090d93cafc208a41b2c9c3402073bd59) and its OD-000 assembly. This variant changes the chassis, component placement and mountings. Attribution and licence are retained in [LICENSE](LICENSE). The earlier concept film illustrates the appearance of Sedef 02. Use R1 files for all internal layout discussions.
