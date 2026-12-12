# TC-C28 · Removable identity badge

**HOLD · Stage 4 input.** No fabrication approval. Parent TC-C32. Target quantity 1. New.

Carry the removable KARDAG optical symbol over a closed dry wall.

## Interfaces and datums
- TC-C32 recessed dry seat, two TC-F17 retainers. Use concept/kardag/symbol-emboss-14mm.svg and REVISIONS.md.

## Provision and orientation
K1C · Single-colour ASA, coupon required · Snow #F7F8F6 target. BLOCKED until dry isolation proven.

K1C single-colour Snow ASA. Dry back down, relief up, +Z build. 108 × 28 × 2.8 trial.

Oriented planning box [108.0, 28.0, 2.8] against usable [210, 210, 245]. Remaining X, Y and height [102.0, 182.0, 242.2]. This is a bounding screen. Supports, brim and material behaviour remain to be checked.

## Feature and verification sequence
1. Sketch centred removable blank. Extrude body in +Z from backing at 97.
2. Register two lateral retention regions without breaching backing. Import all three owner optical-cut islands preserving arcs and horizontal base.
3. Scale uniformly by 23/14 on original viewBox. Raise same-colour relief by 0.8, maintaining original negative spaces.

## Acceptance checks
- Body extents x ±54, y 218.5…246.5, tip z ≤99.8 nominal. Verify gap ≥0.5 to roof in +Y and ≥0.2 to front limit along +Z.
- Measure actual symbol outlines against owner master after scaling. Test minimum printable stroke and separation against 1.2 trial, including arcs and tapered ends. No automatic simplification.

## Designed overlaps
- No interference fit specified. Seated contacts and all other pairs target 0 mm³. Back face seats at z 97. TC-F17 retention volumes unknown. Require geometry before permitting compression or press.

Every unlisted pair has an interference target of zero. Unknown engagement and seal volumes remain open. [Rules](../../../system/BUILD_RULES.md) · [Safety](../../../system/SAFETY.md) · [Parameters](params.json) · [Assumptions and blockers](DESIGN_DECISIONS.md) · [References](ref/README.md)

See the [D12 checks](../../../engineering/VERIFY.md) and the [component review](../verify/REVIEW.md).
