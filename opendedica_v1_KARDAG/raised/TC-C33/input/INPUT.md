# TC-C33 · Brew window header

**HOLD · Stage 4 input.** No fabrication approval. Parent TC-C09. Target quantity 1. New.

Bridge the brew opening below the lintel and carry the hot-surface warning.

## Interfaces and datums
- TC-C17 at x −57.5, TC-C18 at x 75, TC-C32 above. Match OD-C09 R1 along reveal between piers.

## Provision and orientation
K1C · ASA · Snow #F7F8F6 target. BLOCKED until dry isolation proven.

K1C ASA, front face down, build −Z. 132.5 × 27 × 25 gross allowance.

Oriented planning box [132.5, 27.0, 25.0] against usable [210, 210, 245]. Remaining X, Y and height [77.5, 183.0, 220.0]. This is a bounding screen. Supports, brim and material behaviour remain to be checked.

## Feature and verification sequence
1. Sketch 132.5 × 27 bridge and extrude 3 web. Return the lower 3 rim toward z 84.
2. Register ends on the two dry pier shoulders without extending into their ribs. Blend the wipe surface outside the aperture.
3. Reserve a flush warning field with no relief or hole.

## Acceptance checks
- Measure bottom y 188 ±0.1, seat y 215. Keep z ≥84 near C05, verify ≥2 true gap to its front at 82. Keep ≥10 true distance to H11.
- Check y 193…210 for the provisional warning. Maintain unobstructed handle gap ≥2 over −55…+10 around +Y.

## Designed overlaps
- No interference fit specified. Seated contacts and all other pairs target 0 mm³. R1 ends butt to the pier ribs. Do not count the inherited full-width rib twice.

Every unlisted pair has an interference target of zero. Unknown engagement and seal volumes remain open. [Rules](../../../system/BUILD_RULES.md) · [Safety](../../../system/SAFETY.md) · [Parameters](params.json) · [Assumptions and blockers](DESIGN_DECISIONS.md) · [References](ref/README.md)

See the [D12 checks](../../../engineering/VERIFY.md) and the [component review](../verify/REVIEW.md).
