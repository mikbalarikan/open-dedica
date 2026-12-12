# TC-C19 · Rear corner closure strip

**HOLD · Stage 4 input.** No fabrication approval. Parent TC-C11. Target quantity 2. New.

Close two rear corner gaps with one reversible dry return profile.

## Interfaces and datums
- TC-C11 at z −302…−299 and x ±116. TC-C12/13 begin z −295 at inner |x| 117.
- TC-C31 seats at y 215, TC-W01 nearest face z −307.

## Provision and orientation
K1C · ASA, fire evidence pending · Snow #F7F8F6 target. BLOCKED until dry isolation proven.

K1C enclosed ASA. Upright +Y in 20 × 20 × 215 planning allowance. Coupon and support review required.

Oriented planning box [20.0, 20.0, 215.0] against usable [210, 210, 245]. Remaining X, Y and height [190.0, 190.0, 30.0]. This is a bounding screen. Supports, brim and material behaviour remain to be checked.

## Feature and verification sequence
1. Derive the opposed corner sections from upright panel profiles. Define one reversible overlap inside the dry limits.
2. Extrude to the panel seat. Relieve tool and foot keep-outs. Return the seam over closed backing with no through vents.
3. Check handed installation and remove the strip before panel movement.

## Acceptance checks
- Keep z ≥−305 and |x| ≤128, y 0…215. Maintain ≥2 nominal Z clearance to the rear module and zero encroachment on vent and cord gauges.
- Check both mirrored sites against actual profiles. Preserve 20 outward X travel of side panels after strip removal.

## Designed overlaps
- No interference fit specified. Seated contacts and all other pairs target 0 mm³. No snap, crush rib or press fit approved. Attachment definition and any retention overlap require a new calculation.

Every unlisted pair has an interference target of zero. Unknown engagement and seal volumes remain open. [Rules](../../../system/BUILD_RULES.md) · [Safety](../../../system/SAFETY.md) · [Parameters](params.json) · [Assumptions and blockers](DESIGN_DECISIONS.md) · [References](ref/README.md)

See the [D12 checks](../../../engineering/VERIFY.md) and the [component review](../verify/REVIEW.md).
