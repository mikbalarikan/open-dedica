# Fabrication and service notes

**Review profiles only.** All DXFs are millimetre geometry at 1:1. Stock, fits and processes are study choices. Do not send directly to a cutting machine. No production drawing, thread, weld procedure, electrode setting, laser power or torque is released.

Use the [current review matrix](review_routed.csv), [mount sequence](../engineering/SERVICE.md) and [panel bores](../engineering/penetrations.csv) alongside these notes. The service_section profiles supersede earlier midsections of the same parts. The current door uses R09, two M3 × 12 gauges and two R1.8 toes with 0.45 lead-ins. The original block design is preserved below for comparison.

## Fabrication sequence

1. **M01.** Nest the two 12 mm 6082-T6 cheeks as opposite hands on oversize blanks about 310 × 310 each. Rough both windows, leave workholding bridges until finishing, face evenly, finish the R9/R10 inside corners and break the visible rims 1.15. A Ø12 end mill fits these plan radii. Prove tool length and access on the actual fixture. Index the side holes from the deck plane before anodising. Mask fits and check distortion, front tangent locations and cheek parallelism after finishing. The four blind holes at the deck edge and the foot studs need a drill-point and thread-runout review.
2. **M02 and M03.** Face the bridge and locate its two end pairs from one datum. Fit the donor group on the underside before the UI shelf closes driver access. Turn the two ferrule components and establish retention after measuring the housing. Laser-cut the steel spine and support plates. Machine cradle bores on a shared centreline. The service model adds four pump retainers, accessory seats, heater pin gauges and deck fasteners. Verify restraint loads, clip access, the smaller heater pin and heat shielding.
3. **M04 and M06.** Use a non-wetted transparent mock-up to check removal. Avoid treating a clear polymer visual as food-contact evidence. Measure both W03 support heights on the same part. Fit electrical partitions, carrier and guide samples after routing mock connectors. Polymer grades need heat, flame, creep, insulation and cleaning validation. Use a separate rear-panel coupon to check the [SCHURTER mounting drawing](https://www.schurter.com/en/datasheet/typ_6100-3.pdf), page 3. The C14 study uses a 28.1 × 20.1 aperture, R1.5, centred at X50 Z43, two Ø3.5 on 40 pitch and a 48 × 23 flange on an independently modelled packaging gauge. Verify terminals, mating plug and service loop. A removable rear panel carrying that inlet is a service risk until separation and restraint are proven.
4. **M05 and M07.** Turn the keys and dial from corrosion-resistant finished stock. The mass ledger assumes aluminium. Straight flutes are cut geometry. Keys have 52 grooves, 0.23 depth and R0.38 root. Dial has 88 grooves, 0.36 depth and R0.50 root. Circumferential pitches are about 1.00 and 1.27. Prefer a supported indexing fixture and a radiused form cutter. Check burrs, edge relief, finger feel and the key's 0.92 nominal minimum wall. A rolled knurl changes the diameter and requires a new fit trial.
5. **M08.** The pan has 2 floor and 2.5 nominal side thickness. A constant-gauge draw cannot be deduced from this solid. Quote a separate bottom and rolled perimeter with continuous finished seams and four sealed bosses for the first coupon. Compare a constant-gauge drawn redesign only after draw and springback trials. Deburr the removable grid on both sides. Check full drainage, soil traps and cleaning with the four screws removed.
6. **M09.** Form the front around a matched radius tool, restrike and trim, then locate the control bores from the two tangent lines. Brush in the flat direction across the face. Laser the legends and emblem from [fascia_marking.dxf](fascia_marking.dxf) after forming. Coupon-test contrast and corrosion after marking and cleaning. The depth in CAD is a visual and registration target. A black anneal and a cut pocket are different processes. Verify the chosen treatment on the same finish. Deburr the slotted 5 mm crown and qualify liquid shielding under openings.
7. **M10.** Turn the shoes, gauge the pad contact plane and trial four-pad contact under mass. Establish stud capture before bonding any pads. Qualify pad creep, vibration and slip on wet and dry counters in separate testing.

## Blank and interfaces

The [front development](nose_development.dxf) uses nominal 2 sheet, R18 inside, R20 outside and an assumed K of 0.42. One 90° allowance is π × (18 + 0.42 × 2) / 2 = 29.594. The 158 flat plus two 24 returns and two allowances gives **265.188 × 90**. Each side runs from Y −54 to −30 after forming. K from 0.35 to 0.50 changes the total length by −0.440 to +0.503. Verify with the actual die, grain and stock. BLANK is the trial outline. ROLL_LIMITS_REFERENCE are tangent guides. AFTER_FORM_ONLY circles locate a later operation. Inspect the 158 flat and 198 outside width after forming.

The F01-01, F08-02, F09-06, F09-09 and F09-10 midsections represent one section each. Counterbores, partial-depth lateral holes, edge breaks, seats, blind holes and welds require separate views. Mirror the cheek only with correct handed tooling. R09-01 belongs to the service revision. Its through section omits the countersinks. Reopen and audit every DXF after editing.

## Assembly logic

Use a dry jig to hold the frame. Pre-fit feet and deck, first cheek and anchors, bridge and G01 stack, second cheek and shelf partitions. Check all four group drives from above. Trial M03 cassettes and W03 from the rear, then the UI, valve and control trims. Fit liners before closing the final cheek if their anchor slots cannot pass. Check mechanical restraint before removing the jig. Fit soffit, skin and crown last. Fit the rear carrier and hatch independently. Insert the empty tray and tank last. Sequence is conditional on unresolved brackets and driver-body studies.

In the master, two F09-44/45 tabs are intended to be spot welded to the **door**. The lower rebates overlap the fixed opening by 5.5 and leave 0.4 nominal depth clearance. Two F09-40/41 blocks behind the **frame** are intended to receive M3 × 0.5 threads and two M3 × 8 screws through the door. A 3.10 smooth hole in the blocks is only a digital allowance. Never drill it as a tap pilot. Specify a real thread process and evaluate weld access and distortion. The nominal head has 0.27 axial take-up before seating in this first version. The [rivnut option](../engineering/RIVNUT.md) corrects the head seat and avoids the two upper block welds.

For a dry hatch swap remove the two independent upper screws, tip the top outward 12°, lift 10 and withdraw 80. Leave the inlet and four frame screws in place. No live access. Check captive handling, contacts, finger room and swap time with a mock board. For the whole rear panel remove its four perimeter screws only after electrical disconnection and safe isolation by a qualified person.

## Tolerance candidates for a fixture trial

| Chain | Nominal | Example worst case, mm | Decision |
|---|---:|---|---|
| Door to opening | 1 per edge | If each overall size varies ±0.20 and location ±0.25, minimum = 1 − 0.20 − 0.25 = 0.55 | Gauge all edges after welding |
| Lower hook recess | 0.40 depth | ±0.10 forming plus ±0.15 weld distortion leaves 0.15 | Check pull and rattle |
| Cap to trim | 0.40 radial | ±0.05 each diameter plus 0.20 eccentricity leaves 0.15 | Check tilt and return as well |
| Cap to fascia if pressed through | 0.30 radial | Same example leaves 0.05 | Too sensitive to release before stroke measurement |
| Tray to cheek | 1.5 per side | ±0.30 each overall width and 0.35 lateral error leaves 0.85 | Check pan squareness |
| UI roof | 1.5264 | Unknown donor scatter and clamping bow | Verify on physical assembly |

The example tolerances are sensitivity inputs. They have no supplier capability evidence. Choose stainless finishes and passivation on cleaning coupons. Require documented contact materials, actual fluid compatibility and retained donor protection for every wetted or heated part. Do not use the illustrated clear tank, fittings or control system in operation.
