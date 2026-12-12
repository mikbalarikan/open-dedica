# TC-C29 · Dry vessel cradle

**HOLD · Stage 4 input.** No fabrication approval. Parent TC-C06. Target quantity 1. New.

Printed dry open frame for independent rear liner support.

## Interfaces and datums
- TC-C06 underframe. TC-W02, TC-W04 and TC-C37 move vertically. Keep TC-W08 and TC-W17 between spills and printed sections.

## Provision and orientation
K1C · PETG · Snow #F7F8F6 target. BLOCKED until dry isolation proven.

K1C PETG, base down, +Y upright. Validate slender uprights and bed adhesion on the enclosed printer.

Oriented planning box [168, 43, 200] against usable [210, 210, 245]. Remaining X, Y and height [42, 167, 45]. This is a bounding screen. Supports, brim and material behaviour remain to be checked.

## Feature and verification sequence
1. Place open dry uprights only where the liner and shielding leave room.
2. Leave an uninterrupted left viewing corridor across both marks. Provide a keyed lower bearing to the dock.
3. Prove a releasable anti-tip restraint and free upward withdrawal before selecting any joint.

## Acceptance checks
- Limit upright box to 168 X × 43 Z × 200 Y. Keep y 40…218.54 visible from −X, and require 0 hose load or direct wet contact.
- Keep shortest distance to OD-H11 ≥10 mm. Check vertical lift with only 2 mm toward +Z to the plate and roof.

## Designed overlaps
- No intentional rigid interference. Use 0 mm³ for each rigid pair, including contacts.
- No designed interference. Quantify future keyed retention or latch compression after selecting its hardware.

Every unlisted pair has an interference target of zero. Unknown engagement and seal volumes remain open. [Rules](../../../system/BUILD_RULES.md) · [Safety](../../../system/SAFETY.md) · [Parameters](params.json) · [Assumptions and blockers](DESIGN_DECISIONS.md) · [References](ref/README.md)

See the [D12 checks](../../../engineering/VERIFY.md) and the [component review](../verify/REVIEW.md).
