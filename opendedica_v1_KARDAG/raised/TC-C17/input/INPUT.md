# TC-C17 · Blind left pier and front return

**HOLD · Stage 4 input.** No fabrication approval. Parent TC-C09. Target quantity 1. New.

Form the sealed left front pier and stepped tray reveal without OEM control openings.

## Interfaces and datums
- TC-C09 opening edge, TC-C33 butt seam, TC-C32 seat, OD-C01 anchors and TC-C12 return. Reference C09 §4 and REQ-06/07.

## Provision and orientation
K1C · ASA · Snow #F7F8F6 target. BLOCKED until dry isolation proven.

K1C enclosed ASA. Stand on foot flange, +Y build, 70.5 × 28 × 215 allowance. Qualify tall stability and local horizontal returns before accepting this orientation.

Oriented planning box [70.5, 28.0, 215.0] against usable [210, 210, 245]. Remaining X, Y and height [139.5, 182.0, 30.0]. This is a bounding screen. Supports, brim and material behaviour remain to be checked.

## Feature and verification sequence
1. Extrude the original 3 local front web to seat y 215. Shape the outer dry shoulder from |x| 116 to 128 with a 60° direction change in plan.
2. Form Y step at 50 and return ribs at x −78…−75 below and −60.5…−57.5 above. Bridge step with rib at y 50…53. Delete all original button bores and bosses.
3. Add 4 flange and two 4 gussets at |x| 76…80 and 100…104 with 16 run and 30 rise. Drill two M3 clearances from above.
4. Register header end, round exposed dry edges after preserving aperture and anchor lands. Keep detachable side closure clear of driver sweep.
5. Beyond the local 94…97 interface web, transition to a shoulder starting at |x| 116 and z 100. Offset inward by 3 perpendicular to the sloped face. Close the side seam with a removable dry return and preserve tool access.

## Acceptance checks
- Measure |x| ≤128, z ≤100, flat web 3 through Z and shoulder 3 normal, no flange below y 0. Retain original bore axes within 0.1 in XZ.
- Keep Ø6 driver access from y 4 to 260 above flange and y 2…260 at foot (x -110, z 90). No intrusion in slide gauge x ±74.8.
- Aperture begins at −75 below 50 and −57.5 above. Verify edges within ±0.1 in front section, no remaining control penetration.
- Check the shoulder rear plane z = 94 − (|x| − 116) tan 60° against side front z 86 over |x| 117…120. Detach the front in +Z before removing the side.

## Designed overlaps
- No interference fit specified. Seated contacts and all other pairs target 0 mm³. OD-C01 contains both inserts. Ø3.4 through M3 gives 0.2 nominal radial clearance. No insert in this flange.

Every unlisted pair has an interference target of zero. Unknown engagement and seal volumes remain open. [Rules](../../../system/BUILD_RULES.md) · [Safety](../../../system/SAFETY.md) · [Parameters](params.json) · [Assumptions and blockers](DESIGN_DECISIONS.md) · [References](ref/README.md)

See the [D12 checks](../../../engineering/VERIFY.md) and the [component review](../verify/REVIEW.md).
