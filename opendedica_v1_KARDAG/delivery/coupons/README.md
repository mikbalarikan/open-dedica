# KARDAG · Dry process trials

Four separate solids in [build.py](build.py). Rebuild locally with Python 3.12 and build123d 0.11.1 using `python build.py`. Each STL uses mm with Z up, the underside at Z 0. Each STEP is the same body. No physical test has run. Use only to explore dry, noncritical fits under the [shared rules](../../system/BUILD_RULES.md).

| Body | File pair | Nominal geometry in mm |
|---|---|---|
| Tongue | [STEP](tongue.step) · [STL](tongue.stl) | 10.00 across X × 18 × 6. Engage the short end. |
| Pin | [STEP](pin.step) · [STL](pin.stl) | Plain Ø4.00 × 14. |
| Comb | [STEP](comb.step) · [STL](comb.stl) | 54 × 25 × 6. View from above with slots opening upward and clipped corner lower left. From left to right at X 9, 27, 45 the 10-deep slots are 10.30, 10.50, 10.70. Through bores on Y 7 are Ø4.20, 4.40, 4.60. |
| Bridge | [STEP](bridge.step) · [STL](bridge.stl) | 24 × 13.2 × 11.8. Open ends expose 10.8 span along Y × 5 air height, between 1.2 webs and 3 skins. Front upper edge R0.8. With rounded edge nearest, each pair has equal stroke and gap, 0.8, 1.0, 1.2, 1.4 from left to right. Strokes are 8 long and 0.8 high. |

For a future trial, compare at least three sets per material, profile and orientation. Start with the file poses. Repeat the comb upright on its long unslotted edge, slots opening up, and stand the tongue on its 10 × 6 end. Compare vertical and horizontal pin axes separately. Record support contact or distortion on a horizontal pin. Keep raw dimensions before any finishing. For the bridge use the supplied pose, bridge along Y without internal supports and trial 0.2 layers for four raised layers. Check both open ends, midspan sag, edge contour and line separation. The 1.2 stroke and gap are an initial target only.

## Measurement sheet

Copy per specimen, orientation and condition. Record date, machine, nozzle, layer, profile, material and lot, drying, supports, orientation, sample ID, instrument resolution and actual temperature. Report cold and applicable service-condition data separately. Leave untested results blank.

| Trial | Nominal mm | Measured male max / female min or feature range | Effort, cycle count, wear or defects |
|---|---|---|---|
| Slot A / B / C, per side | 0.15 / 0.25 / 0.35 | | |
| Bore A / B / C, radial | 0.10 / 0.20 / 0.30 | | |
| Roof opening and sag | 5 clear over 10.8 | | |
| Wipe radius | 0.8 | | |
| Stroke / gap pairs | 0.8 / 1.0 / 1.2 / 1.4 | | |
| Relief | 0.8 | | |

For each pairing compute half the difference between the minimum opening and maximum mating width or diameter. Measure at multiple positions and across both bore axes. Record binding without forcing. Confirm the worst measured margin on the intended part before selecting any fit. These trials cannot qualify seals, inserts, structural or electrical interfaces, nor establish product readiness.
