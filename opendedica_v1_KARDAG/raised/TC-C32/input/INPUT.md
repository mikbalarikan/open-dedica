# TC-C32 · Continuous raised front lintel

**HOLD · Stage 4 input.** No fabrication approval. Parent TC-C10. Target quantity 1. New.

Bridge front piers below the roof and provide unbroken symbol backing.

## Interfaces and datums
- TC-C31 above. TC-C17, TC-C18 and TC-C33 seat at y 215. TC-C28 and TC-F17 in front.

## Provision and orientation
K1C · ASA · Snow #F7F8F6 target. BLOCKED until dry isolation proven.

K1C enclosed ASA. Upright with +Y build, rotate 45° on bed. Gross 198.697 square by 35 before roof deduction.

Oriented planning box [198.697, 198.697, 35.0] against usable [210, 210, 245]. Remaining X, Y and height [11.303, 11.303, 210.0]. This is a bounding screen. Supports, brim and material behaviour remain to be checked.

## Feature and verification sequence
1. Develop beam profile across the two side shoulders. Remove the space occupied by the continuous roof skin.
2. Form protected lap at z 75 and a 3 continuous backing behind the central field.
3. Recess the badge seat to z 97 with lateral retention access. Maintain clear edges and no cuts through to the chamber.
4. Continue the inner skirt limit at |x| 117. Reserve the side wedge to z 80.5 beneath the lintel at both ends, without opening the outer shell.

## Acceptance checks
- Check 256 across X, gross 25 along Z and ≤32 under skin along Y. No common volume with roof. No vertical seam across x ±54 identity area.
- Measure backing ≥3 normal to front in badge zone and clear 0.5 above badge to underside. Test diagonal bed bound ≤210 each direction.
- Preserve a free band |x| 110…117, y 215…219.31, z 75…80.5. Check inward edge at |x| 117 to lip 116.6 along X for 0.40 ±0.05 and recheck roof removal in +Y.

## Designed overlaps
- No interference fit specified. Seated contacts and all other pairs target 0 mm³. Lap and badge contacts require clearance at all other surfaces. TC-F17 interface and any seam compression remain unknown.

Every unlisted pair has an interference target of zero. Unknown engagement and seal volumes remain open. [Rules](../../../system/BUILD_RULES.md) · [Safety](../../../system/SAFETY.md) · [Parameters](params.json) · [Assumptions and blockers](DESIGN_DECISIONS.md) · [References](ref/README.md)

See the [D12 checks](../../../engineering/VERIFY.md) and the [component review](../verify/REVIEW.md).
