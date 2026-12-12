# TC-C38 · Rigid foot spacer

**HOLD · Stage 4 input.** No fabrication approval. Parent TC-C00. Target quantity 4. New.

Space the unchanged feet below the plate using four purchased rigid insulating standoffs without moving any plate axis.

## Interfaces and datums
- Between OD-C01 underside y −6 and TC-C15 top y −23 on HP_BASE_C15_1…4. Through-bolt TC-F22 to OD-F12. Keep dry with no loading of TC-W19.
- Raised concept per raised/REVIEW.md. No existing supplier part or demonstrated rating is assumed.

## Provision and orientation
Purchased · Insulating structural grade, evidence pending · Snow #F7F8F6 target. Unverified.

Purchased rigid insulating component. No printing. Face normal along Y, upper bearing against plate. Use same nominal size at all four positions.

## Feature and verification sequence
1. Specify a purchased rigid insulating sleeve with two flat parallel bearing faces and a concentric through bore. Obtain actual tolerances, environmental rating and load data.
2. Register one sleeve to each unmodified plate foot axis, then seat the TPU puck, captive nut and screw. Model actual edge breaks and bearing area after selection.
3. Check installed alignment, static compression, side loading, support stiffness, tipping and hard contact against the full drawer path.

## Acceptance checks
- Require four nominal Ø18 outside, Ø3.4 through along Y and 17 between faces. Confirm offsets ≤0.10 radially in XZ to the plate holes. Recheck positive radial screw clearance at worst stack.
- Confirm top and bottom face contact at y −6 and −23 with zero common volume before preload. Verify positive screw-tip gap to counter after compression.
- Nominal clearance to left drawer wall is 2 along X and to rear module front is 3 along Z at the rear supports. Check motion over +401 with both loaded and empty modules.

## Designed overlaps
- No intentional interference. Contacts TC-C38 to OD-C01 and TC-C15 target 0 mm³. A nominal Ø3 shank in Ø3.4 leaves 0.2 radial clearance, hence 0 mm³ intentional shank overlap. Any compliant face compression requires a measured deformation model.

Every unlisted pair has an interference target of zero. Unknown engagement and seal volumes remain open. [Rules](../../../system/BUILD_RULES.md) · [Safety](../../../system/SAFETY.md) · [Parameters](params.json) · [Assumptions and blockers](DESIGN_DECISIONS.md) · [References](ref/README.md)

See the [D12 checks](../../../engineering/VERIFY.md) and the [component review](../verify/REVIEW.md).
