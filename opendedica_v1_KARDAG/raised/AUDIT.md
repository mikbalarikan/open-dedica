# Independent audit · KARDAG raised study

12 December 2026 · D11 · mm and mL · inherited C01 frame, Y up, Z forward

**PASS for input consistency. HOLD all 53 packages.** The approved 17 rise permits a nominal 1,137.363 mL receiver on a level counter with a sealed inlet. An open inlet fails the 1 L requirement with 4 freeboard. No closure, overflow rate, installed capacity or safe extraction has been demonstrated. Approval covers the study only. See the [D12 design decisions](../engineering/PLAN.md) for the subsequent changes.

## What was checked

The input audit checked the frozen reference, numerical constraints and package consistency. For the installed models see the [D12 verification procedure](../engineering/VERIFY.md).

- The [register](parts_delta.csv) contains 119 active IDs including 66 retained OD IDs. The [enclosure](enclosure.json) and [water](water.json) inputs account for 53 TC IDs comprising 7 assemblies, 15 printed candidates, 30 purchases and 1 integral region. W24 has zero extra mass, purchase count and volume.
- All 624 numeric fields, 919 scalar entries, match. Of these fields, 121 are explicit overrides or additions in the new audit. Four earlier fields were retired. All 53 exports agree on names, parameters, text, provision, HOLD and skeleton digest. All 15 print boxes fit the nominal bed screens. C06 is 63 tall with pads and 61 for the dry frame alone.
- New field comparisons allow 0.000001 for rounding. Other arithmetic allows 0.001 unless specified. These are numerical reproduction limits. A zero exit means the data checks ran successfully. The script also reports adverse designs and unresolved approval gates.

## Datum, supports and withdrawal

| Check | Independent finding |
|---|---|
| 000, C00 | Counter −33 to roof 250 gives 283 high, 2 spare. Installed 256 × 450 footprint leaves no depth tolerance. Raising the fixed assembly leaves internal poses unchanged. |
| C15, C38, F22 | 6 plate + 17 sleeve + 10 foot. Sleeves −23…−6, feet −33…−23. Four M3×30 ends at −30 leave 3 to counter, 7 penetration and 2.1 past the 2.4 nut. Ø3 in Ø3.4 leaves 0.2 radial. Ø18 annulus offers at most 245.390 mm² and 0.080 MPa nominal compression at 19.62 N before preload or edge breaks. Four OD-F10 remain on C02 only. |
| W19 movement | The rectangular sweep for +401 occupies x −99…55, y −33…−7, z −300…485. Pull travels to 499. Overall service depth 849 before hand space. Rear ends at 101, just 1 beyond the plate. A rotation, extra fitting or stop has no accounted allowance. |
| Fixed items | Left and right Ø18 support tangents stay 2 and 46 away across X. Nominal gaps to plate, rear dock and x 59 wet limit are 1, 7 and 4. Pull ends 2 behind the installed front. C02 screw axes are 10 away by X before subtracting head radius. Straight travel preserves the lateral gaps. No evidence for counter planarity, compressed feet, fastener profiles, guide, grip or loaded deflection. |
| W24 | Both Ø8 projections land 13 inside the left edge and 5 above full level. Rear coverage first reaches tangency at +64 travel, front at +174. No discharge can be presumed contained throughout withdrawal. W25 and W26 still lack a proven route protecting printed surfaces. |
| C06, F18, W01 | 273 module height, moving shell 242, over-roof lift >252 and required height >525 above counter before hand and bail. A 40 support span gives a water-only tilt estimate 7.247°. Independent supports give the machine no ballast. Concurrent litres in both vessels leave 6 kg of an assumed 8 for everything else, less with further retained water. |

## Receiver capacity and tilt

The 154 × 384 × 26 exterior accommodates a nominal 150 × 380 interior. Floor y −31 to maximum y −11 gives 20 usable below the 4 freeboard. R6 plan corners remove 0.618053 mL from 1,140. Area A is 56,969.097336 mm² and perimeter P is 1,049.699112 mm. With R3 lower fillet radius r, the inward offset at height h is s = r − √(r² − (r−h)²). Area loss is Ps − πs². Integrating gives another 2.019274 mL loss. A second calculation integrating 2,048 horizontal slice intervals agrees within 0.00000001 mL. One litre reaches y −13.411179 before fittings.

| Static case with 4 local freeboard | D11 sealed receiver | B2 base before tongue credit |
|---|---:|---:|
| Level | 1,137.363 | 1,051.909 |
| Pitch 0.5° | 1,042.902 | 957.448 |
| Pitch 1° | 948.427 | 862.973 |
| Pitch consuming the entire excess above 1 L | 0.727068° | 0.274770° |

Pitch reduces allowable central depth by 190 tan(angle). For simultaneous pitch and roll, the script takes the downslope extent of the rounded plan including the tangent arc. All [reported sensitivities](budget.json) agree. With 0.5° on each axis, 0.2 thicker walls and 0.2 extra floor, D11 falls to 992.459 mL. At nominal geometry, 100 mL of extra inventory limits pitch to 0.197773°. These examples exclude slosh and intrusion and provide no operating tilt specification.

## W09 to W18 to W19

- **W09 fails as a standalone collector.** With a −14 floor and 140 × 33 inside plan, onset at −9 gives 23.10 mL. Only 13.86 additional mL fits to y −6. The level difference to y −11 is 5. High level to the outlet invert is 4. Neither establishes available flow.
- **Duct passage fits the nominal section.** A 48 × 2 clear channel with 0.5 skin has a 49 × 3 outer section. The revised C06 window 51 × 5.5 gives 1 per side, 1 above and 1.25 below over z −310…−307. A 1 drop over 12 gives 8.33% fall. Crown gap below C01 is 0.916667 at z −305. At the −300 docking plane only 0.333333 separates the outside roof from the rim. A 3 over-rim path fails the 1 plate gap.
- **An unsealed inlet fails.** At the inner −10 opening, 4 freeboard limits water to −14 and capacity to 966.455 mL. Even crediting the higher outward sill at −9.833333 permits only 975.950 mL. Removing an insert down to −10.5 leaves 0.5 above the intended full level and a conservative 937.971 mL capacity with 4 clearance. Restore a sealed wall or revise the transfer architecture. Demonstrate positive isolation and residual control before opening. A flush joint at z −300 cannot tolerate an unaccounted rigid projection into the drawer.
- **Other failed trials persist.** The W02 R4 liner misses 1 L by 2.573 mL at MAX before valve losses. It needs clear Z 34.087492 at zero intrusion or 34.427487 with 10 mL. The centred W11 feed remains at least 2.165 mm short and W27 at hose radius 6 leaves zero protection space. Supplier interfaces, material evidence and the earlier thermal, mechanical and electrical holds remain open.

## Separate tongue alternatives · no input change

Both options move the rear edge of a central 84-wide W19 extension to z −309. With the old +401 stroke its back remains 8 inside the front plane. **Require +410 for a nominal 1 exit margin**, pull tip 508 and total service depth 858. This enters the C06 support envelope by 2 in Z and needs a new clear opening through the lower support. There is 1 in Z from the spout end to the plate. Neither alternative has a demonstrated shutoff, drip break, clip path, counter support or retention arrangement.

| Trial | Nominal geometry | Weak point |
|---|---|---|
| Original tongue | Spout width 72, crest −6 to −6.25 over 4. Discharge to high water 4.75. At 0.5 wall the underside clears the −7 rim by 0.25. | Inner tongue width 80 leaves 4 per side and 1 in Z. R6 corners reduce shortest plan gap to 6 − √29 = 0.615. After only 0.657 travel the outer stream edges reach the curved rear boundary. W09 has zero level rise available above the crest at its nominal high mark. |
| B2 | Full rim −8.5 and high −12.5. Spout width 60, crest −6.75 to −7. Underside clears rim by 1. Lip to high water 5.5. Nominal stream margins 10 per side and 1 in Z. | W09 has only 0.75 from crest to allowed high, 33.495 mL held before onset and 3.465 surge. Even granting the whole tongue plus removed rear wall, 84 × 11 × 18.5 adds at most 17.094 mL if the remainder stays unchanged. At 0.5° the optimistic total is 974.542 mL. |

The sealed D11 drawer has the largest demonstrated volume margin in the compared base sections. The joint remains unproved. The two tongue trials exchange that joint for a narrow discharge clearance and support changes. None demonstrates reliable full-loss collection. No fabrication or safety release follows.
