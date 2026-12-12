# TC-C11 · Rear service panel

**HOLD · Stage 4 input.** No fabrication approval. Parent TC-C00. Target quantity 1. Redesigned.

Close and ventilate the rear while isolating the two tank lines from mains entry.

## Interfaces and datums
- OD-C01 at x ±81 and ±95, z −282. TC-C10 rear columns on two sockets. TC-C14 and TC-W27 occupy separate holes.
- C11 §4, REQ-08 and KO_DRIVER_C11. TC-C19 returns at both ends.

## Provision and orientation
Kobra Max 3 · PETG, fire evidence pending · Snow #F7F8F6 target. BLOCKED until dry isolation proven.

Kobra Max 3 PETG candidate. Rear face flat down, build +Z, 232 × 215 footprint. Verify bore crowns and live-parts fire rating.

Oriented planning box [232.0, 215.0, 25.0] against usable [410, 410, 495]. Remaining X, Y and height [178.0, 195.0, 470.0]. This is a bounding screen. Supports, brim and material behaviour remain to be checked.

## Feature and verification sequence
1. Extrude 3 PETG dry shell from rear outer plane. Form paired 4 flanges with 4 gussets, 16 deep and heights 30 inner and 18 outer.
2. Add top ledge and two underside blocks x ±(84…96), y 203…211. Drill Ø4 down 6 from y 215. Drill four flange clearances through Y.
3. Cut three round ports and pattern five round-ended electric slots along Z. Reserve dry label rectangles and closure seams.

## Acceptance checks
- Measure 232 × 215 × 25 along XYZ. Four Ø6 driver cylinders y 4…260 clear after roof removal, flange axes within 0.10 of plate in XZ.
- Slots 4 × 80 through wall, nearest edge x 76. Tube centre pitch 16 and cord axis (95,30). Rear vessel remains ≥5 behind z −302 nominal. No wet vents.
- Check socket length 6 along −Y and rear lid alignment within 0.1 in XZ.

## Designed overlaps
- OD-F01 cylindrical pre-installation allowance only, assuming the C02 spec Ø4.6 × 5.7 blank in Ø4 bores. π(4.6² − 4²) × 5.7 / 4 = 23.1001 mm³ per insert, 46.2003 for two. Confirm knurl, lead and post-set displacement with actual hardware before authorising overlap. Mask no other volume. TC-C14 and TC-W27 compression at passages remains unspecified.

Every unlisted pair has an interference target of zero. Unknown engagement and seal volumes remain open. [Rules](../../../system/BUILD_RULES.md) · [Safety](../../../system/SAFETY.md) · [Parameters](params.json) · [Assumptions and blockers](DESIGN_DECISIONS.md) · [References](ref/README.md)

See the [D12 checks](../../../engineering/VERIFY.md) and the [component review](../verify/REVIEW.md).
