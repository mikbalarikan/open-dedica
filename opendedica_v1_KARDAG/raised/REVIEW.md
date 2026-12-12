# KARDAG Espresso · Raised study D11

12 December 2026 · [Interactive review](../RAISED.html) · [Independent audit](AUDIT.md) · [Inputs](parts_delta.csv) · [Owner measurements](../record/MEASUREMENTS.md)

**Stage 4 / HOLD.** The owner approved the 17 mm rise and hidden drawer study. Preserve the full litre requirement, plate holes, donor poses, removable rear vessel and white finish. The revised active records are here. The earlier design was 266 mm high.

## Design decision at D11

**Prioritise A, the sealed joint, if front removal is practical at the intended counter.** Allocate 849 mm from the back to the end of the pull before hand space. With the machine flush against the rear limit the pull reaches 399 beyond the front. This is the length of the swept envelope. Continuous counter support throughout removal remains an assumption. If that space is unavailable, reconsider the removal direction or a separately supported receiver before committing to the coupling. Never pull a filled unrestrained drawer as a test.

| Alternative | Net geometric ceiling at level | At 0.5° front-to-back tilt | Decision |
|---|---:|---:|---|
| A · sealed W18 to W19, 401 travel | 1,137.36 mL | 1,042.90 mL | Request dimensional evidence for a flush sealed connection before committing. Only 0.333 mm of wall above the duct roof at the joint. |
| A without closure | 966.46 mL at the inner opening | No level margin | Reject. A 4 mm freeboard applies to every escape path. |
| B2 · open drop with a lower rim, 410 travel | 1,051.91 mL before extension credit | ≤974.55 mL even with generous extension credit | Reject for this tilt case. Requires a new support opening and 858 mm access. |

Tilt is a sensitivity example. No minimum operating angle has been adopted. Missing supplier dimensions or test results receive no credit. The [section drawing](section.svg) shows the two arrangements using a common scale. A is the planning input. B2 stays outside it. Neither has passed the full-loss gate.

## What changed

- The counter is at Y −33. The installed nominal 256 × 450 × 283 leaves 2 mm height and **zero** permanent depth allowance. Account for cords and fittings. A separate lift over the roof needs more than 525 above the counter plus handling room.
- [C38](TC-C38/input/INPUT.md) takes the rise. [C15](TC-C15/input/INPUT.md) retains its 10 mm TPU thickness. Four [F22](TC-F22/input/INPUT.md) M3×30 fasteners replace the foot screws. Four OD-F10 remain on C02. A 4 mm assumed head radius at X 65 leaves 6 to the drawer, pending the actual head and driver.
- The [154 × 384 × 26 drawer](TC-W19/input/INPUT.md) slides on the counter independently. The left support has 2 side clearance, the plate 1 overhead. Both base drains discharge over [one common open region](TC-W24/input/INPUT.md). Rear drain coverage starts to disappear after 64 travel. Isolation, emptying, release control, missing drawer response and retention are prerequisites.
- [C06](TC-C06/input/INPUT.md) reserves space around the fixed [W18 passage](TC-W18/input/INPUT.md). Its 51 × 5.5 window surrounds a 49 × 3 section. The channel transits the front web of the support. Shielding and sag can consume the nominal gaps. Verify actual peak inflow, restrictions, connector travel, the W25 and W26 paths and all wet surfaces.
- The new [closed](closed.png) and [open](open.png) views reuse the local white appearance scene with scaled hardware. The two grips, simplified panels, support, seat, water and fastener details are illustrative. No supplier item, contact surface or working joint can be inferred from these views.

## Evidence needed before fabrication CAD

1. Confirm M02 counter depth, unobstructed space in front, overhead clearance and slope in both directions. Check M07 weight, individual corner reactions and full/empty stability. The 7.247° water-only result is a screening number.
2. Check M03 and M04 at the real seat, gasket and tubes. Existing 270 feed fails the 272.165 lower bound. An assumed Ø12 tube leaves zero radial space in Ø12. New hose length and protection depend on measured ports and bends.
3. Select a documented nonprinted liner section. At MAX 218.54, R4 corners and an illustrative 10 mL displacement leave 987.43 mL. Clear 156 × 34.5 could give 1,002.13 mL before other losses. This leaves only 4.25 per depth face for wall, guide and clearance. No change to MAX, target or envelope has been applied.
4. Verify the two-sided closure within 10 axial space, coupler intrusion, wash access and tolerances. At 0.5° pitch only 42.90 mL remains before residuals and displacement. A 1° pitch leaves 948.43 mL. No allowance may be counted twice. Report failed conditions explicitly.
5. Keep every unresolved item in [the input audit](AUDIT.md), [safety record](../system/SAFETY.md) and the individual decisions. Actual interface and seal engagement volumes, coupons, materials and loaded geometry remain open. Package parity never grants fabrication clearance.

## Capacity model

[budget.py](budget.py) integrates the receiver floor in 20,000 slices and applies freeboard at the downslope edge. See the [sensitivity table](budget.json) and [D12 review](../delivery/REPORT.md).
