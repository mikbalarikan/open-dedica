# TC-C13 · Right dry control side

**HOLD · Stage 4 input.** No fabrication approval. Parent TC-C00. Target quantity 1. Redesigned.

Provide a removable dry right side with a recessed control interface.

## Interfaces and datums
- OD-C01 y 0, OD-C16 brackets at three axes and TC-C31 lip. Use side panel §4, U-03, REQ-07.
- TC-C34, TC-C35 and TC-F19 around OD-E02, TC-C18 and TC-C19 returns.

## Provision and orientation
Kobra Max 3 · PETG, fire evidence pending · Snow #F7F8F6 target. BLOCKED until dry isolation proven.

Kobra Max 3 PETG candidate, outer face down, build −X. 385 × 218.811 planning footprint. Separate projected trim or recheck support on the visible face.

Oriented planning box [385.0, 218.811, 22.0] against usable [410, 410, 495]. Remaining X, Y and height [25.0, 191.189, 473.0]. This is a bounding screen. Supports, brim and material behaviour remain to be checked.

## Feature and verification sequence
1. Extrude 3 wall at inherited bracket seats. Add top rail and wedge between |x| 110 and 116.6 over the 360 rail span.
2. Drill Ø3.4 X holes at y 10, retain straight access from outside. Separate outboard returns from service seats.
3. Remove old wall locally where it intersects the board. Locate a removable cartridge within the study band and define the sealed interface after confirming actual connector and switch geometry. No speculative switch holes.
4. End the dry side at z 86, retaining the original C16 bearing planes and fastener seats at |x| 120. Provide removable backed edging within the 8 outer allowance.

## Acceptance checks
- Maintain 0.40 ±0.05 lip gap along X to inner lid face |x| 117. Bracket offsets in YZ ≤0.20. Verify seated contacts y 0 and 215.
- Clear Ø8 drivers for 20 outward from |x| 120. Verify outward travel 20 in ≤2 steps after roof, disconnected fittings and removable returns are clear.
- No residual intersection with E02 across y 114.106…190.894 and z −93.823…−40.177. Protect dry region x ≥70 and keep x ≤128 including caps.
- Clear both front members along +Z before lateral wall withdrawal. No collision in the full 20 outward sweep. Preserve access to original side fasteners.

## Designed overlaps
- No interference fit specified. Seated contacts and all other pairs target 0 mm³. TC-F19 seal compression volume is unresolved and requires supplier profile.

Every unlisted pair has an interference target of zero. Unknown engagement and seal volumes remain open. [Rules](../../../system/BUILD_RULES.md) · [Safety](../../../system/SAFETY.md) · [Parameters](params.json) · [Assumptions and blockers](DESIGN_DECISIONS.md) · [References](ref/README.md)

See the [D12 checks](../../../engineering/VERIFY.md) and the [component review](../verify/REVIEW.md).
