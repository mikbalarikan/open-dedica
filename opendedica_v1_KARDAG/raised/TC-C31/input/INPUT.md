# TC-C31 · Continuous roof shell

**HOLD · Stage 4 input.** No fabrication approval. Parent TC-C10. Target quantity 1. New.

Provide the continuous lower white roof, retained columns and side locating lands.

## Interfaces and datums
- TC-C10, TC-C32 and side lips. OD-C02 rail and TC-C11 ledge receive the four screws. Preserve C10 §4 pads and KO_LOOP.

## Provision and orientation
Kobra Max 3 · PETG, fire evidence pending · Snow #F7F8F6 target. BLOCKED until dry isolation proven.

Kobra Max 3, PETG candidate, top face down. Build −Y. Validate counterbore bridges, flatness, heat and ignition performance.

Oriented planning box [256.0, 405.0, 39.5] against usable [410, 410, 495]. Remaining X, Y and height [154.0, 5.0, 455.5]. This is a bounding screen. Supports, brim and material behaviour remain to be checked.

## Feature and verification sequence
1. Extrude continuous 3 skin down from y 250. Preserve original side seating skirt at |x| 117…120 under exterior extensions.
2. Return skirt from rear to lintel split at z 75. Form two supported pads and four columns to y 215 with paired 3 ribs at each column.
3. Drill Ø3.4 through lands with Ø6.5 wells from above to y 218. Protect the wells and seam from ingress without blocking drivers.

## Acceptance checks
- Pad bottoms y 210.5 leave 0.5 above C05. Nothing below 247 above the loop footprint within x ±42 and z ±70.
- Measure 0.40 ±0.05 X gap to both lip edges. Align Ø3.4 axes within 0.1 in XZ. Clear Ø6 driver from top to each seat.
- Kobra flat 256 × 405 × 39.5 must remain inside 410 × 410 × 495 including allowances for brim and supports.

## Designed overlaps
- No interference fit specified. Seated contacts and all other pairs target 0 mm³. Columns seat at 215. Plate-to-lintel contact only. Screw sockets are in C02 and TC-C11.

Every unlisted pair has an interference target of zero. Unknown engagement and seal volumes remain open. [Rules](../../../system/BUILD_RULES.md) · [Safety](../../../system/SAFETY.md) · [Parameters](params.json) · [Assumptions and blockers](DESIGN_DECISIONS.md) · [References](ref/README.md)

See the [D12 checks](../../../engineering/VERIFY.md) and the [component review](../verify/REVIEW.md).
