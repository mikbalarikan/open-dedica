# TC-C06 · Keyed dry dock support

**HOLD · Stage 4 input.** No fabrication approval. Parent TC-C00. Target quantity 1. Redesigned.

Printed dry support under the removable rear water module.

## Interfaces and datums
- TC-F18 pads support this dock. TC-C29 starts at y 30.
- TC-W03, TC-W08 and TC-W09 share this band. TC-C11 remains accessible after module removal.

## Provision and orientation
K1C · PETG · Snow #F7F8F6 target. BLOCKED until dry isolation proven.

K1C PETG dry trial, base on bed, +Y up. Bed X by Z. Show Snow outer faces vertically.

Oriented planning box [168.0, 43.0, 61.0] against usable [210, 210, 245]. Remaining X, Y and height [42.0, 167.0, 184.0]. This is a bounding screen. Supports, brim and material behaviour remain to be checked.

## Feature and verification sequence
1. Reference the raised counter at y −33 and keep four pad landings to y −31. Maintain the existing seat and liner levels.
2. Reserve side rails around the pan, a dry lift-out pan seat and a non-contact opening around TC-W18 toward +Z. Keep the full duct and its fittings off the printed supports.
3. Key to the carrier, provide a dry lift release and leave the collar continuous over the support.

## Acceptance checks
- Hold the entire dock including pads within 168 X × 43 Z × 63 Y. Clear the OD-C01 and TC-C11 reference boxes by 2 and 5 along +Z respectively.
- Require 0 printed contacts with leaked water and 0 structural hose reactions. Verify ≥10 mm shortest distance to OD-H11.
- Retain the TC-W09 pan between y −16 and −4 with 0 rigid overlap. Verify loaded Y drop and docking alignment of TC-W18 independently of both hoses.
- Check the open window across the front web at all sections. Require positive X and Y separation after tolerances, shields and loaded movement. No water exposure on the dry web.

## Designed overlaps
- No intentional rigid interference. Use 0 mm³ for each rigid pair, including contacts.
- Key and retainer fit undecided. Any latch or compression volume must be calculated before selection.

Every unlisted pair has an interference target of zero. Unknown engagement and seal volumes remain open. [Rules](../../../system/BUILD_RULES.md) · [Safety](../../../system/SAFETY.md) · [Parameters](params.json) · [Assumptions and blockers](DESIGN_DECISIONS.md) · [References](ref/README.md)

See the [D12 checks](../../../engineering/VERIFY.md) and the [component review](../verify/REVIEW.md).
