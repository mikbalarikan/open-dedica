# TC-C00 · Chassis and portal

**HOLD · Stage 4 input.** No fabrication approval. Parent TC-000. Target quantity 1. Redesigned.

Carry the dry chassis and removable enclosure without altering the plate or loading the rear module through hoses.

## Interfaces and datums
- OD-C01, C02 and retained mounts. Use skeleton/manifest.json HP_BASE axes and KO gauges.
- TC-C09, TC-C10, TC-C11 and TC-C12/13 retain the established plate and lid datums. Four TC-C38 rigid standoffs take TC-C15 feet below OD-C01. TC-C06 and TC-W19 bear independently.
- Four TC-F22 M3×30 screws from y 0 replace former foot screws. Retain exactly four OD-F10 M3×12 only at OD-C02, x 65 and z −45, −105, −165, −225. OD-F12 nuts remain captive in the feet.

## Provision and orientation
Assembly · Component-specific · See component rows. Unverified.

Assembly only. Machine +Y up and +Z toward operator. No print orientation.

## Feature and verification sequence
1. Import the plate as one unchanged body. Match all insert, foot and drain axes.
2. Register the four Ø18 standoffs and four unchanged Ø18 × 10 feet at the plate foot axes. Capture OD-F12 and check TC-F22 engagement before installing obstructing panels.
3. Seat retained mounts and bulkhead before dry closures. Preserve access from left for OD-H22.
4. Fit pier assembly and rear panel, six C16 brackets and side panels. Add roof last.
5. Locate tray, independent rear dock and receiver. Rework the old TC-W24 box as a removable or clear interface to TC-W19. Reverse every service path including the +401 drawer stroke.

## Acceptance checks
- Measure all 44 axes in XZ against HP_BASE within 0.1, retaining 38 Ø4 with 34 inserts, four Ø3.4 feet and two open Ø8 drains.
- Keep every spill path at x <59, mains x ≥70. Maintain ≥10 true distance to H11 for every print.
- Check each +Y rail contact at 215 and all six outward side drives Ø8 for 20 travel. Keep 0 mm³ obstruction in both drains.
- Along −Y from y 0 require a 6 plate, 17 rigid spacer and 10 foot to y −33. Confirm coaxiality within 0.10 in XZ and positive net radial clearance through the stack.
- Maintain nominal X clearance of 2 from receiver left wall x −99 to support tangent x −101, and 46 from x 55 to x 101 on right. Confirm ≥0.0 signed gaps and strictly positive operating clearance after load, deflection, rocking and tolerance for both support rows.
- Check 1 nominal in Y from drawer rim y −7 to plate underside y −6. Include all underside screw heads. The OD-F10 axes lie at x 65, only 10 from x 55. Confirm actual heads, no protruding inserts and no interference anywhere along +401.
- The drawer rear begins 7 ahead in +Z of the rear module front z −307. At full withdrawal z 101 is 1 beyond the plate front. Verify the real pull stays in the protected wet-side envelope and no fixed drain, tube or stop catches the moving rim.

## Designed overlaps
- Unintended common volume 0 mm³. Host pocket totals are not additive across assemblies. For the 34 OD-C01 Ø4 seats the nominal Ø4.6 × 5.7 OD-F01 annulus estimate is 34 × 23.10013 = 785.4044 mm³ before installation. Other inherited sockets, OD-F16 forming threads, compressed cord and seal volumes need measured profiles and per-host accounting.
- New TC-C38 and TC-C15 contacts are seated at zero volume. TC-F22 passes through clearance bores to a matched OD-F12 thread. No press fit or permitted intersection with TC-W19. Actual thread and deflection evidence remains open.

Every unlisted pair has an interference target of zero. Unknown engagement and seal volumes remain open. [Rules](../../../system/BUILD_RULES.md) · [Safety](../../../system/SAFETY.md) · [Parameters](params.json) · [Assumptions and blockers](DESIGN_DECISIONS.md) · [References](ref/README.md)

See the [D12 checks](../../../engineering/VERIFY.md) and the [component review](../verify/REVIEW.md).
