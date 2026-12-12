# TC-C15 · Non-slip support foot

**HOLD · Stage 4 input.** No fabrication approval. Parent TC-C00. Target quantity 4. Redesigned.

Support the raised chassis on four unextended TPU feet under the rigid insulating standoffs.

## Interfaces and datums
- TC-C38 seats at y −23 on each TPU top, coaxial with OD-C01 Ø3.4 holes. TC-F22 M3×30 screws terminate through four captive OD-F12 nuts. OD-F10 is reserved for the bulkhead.
- Retain OD-C15 §4 local puck geometry and A-09 head keep-out. The new fastener stack supersedes A-02 for the foot. Keep TC-W19 and rear support structurally independent.

## Provision and orientation
K1C · TPU 95A · Snow #F7F8F6 target. BLOCKED until dry isolation proven.

K1C, standoff face down, pocket opening up. Build toward machine −Y, Ø18 × 10, TPU 95A subject to grip and exposure evidence.

Oriented planning box [18.0, 18.0, 10.0] against usable [210, 210, 245]. Remaining X, Y and height [192.0, 192.0, 235.0]. This is a bounding screen. Supports, brim and material behaviour remain to be checked.

## Feature and verification sequence
1. Revolve Ø18 puck with standoff-side edge chamfer 0.50 axial × 0.29 radial and contact edge chamfer 1 × 45°.
2. Bore through lid. Cut open hex pocket with flats parallel to X from 2.5 down to 10 and entry chamfer 0.5 × 45°.
3. Replicate four service occurrences from one dry TPU 95A candidate.
4. Translate the occurrences down by 17 relative to the reference without scaling. Match the original XZ pattern, then verify the independent drawer sweep.

## Acceptance checks
- Contact planes y −33 and −23 before compression. Keep each Ø8 head zone y 0…2 open above plate, measure coaxiality ≤0.10 in XZ.
- Verify positive insertion clearance across hex flats, nominal tip clearance 3 along Y and 2.1 beyond the nut along −Y. Recheck minimum values with nut, screw, preload and support tolerances.
- At left support centres x −110, maintain nominal 2 X clearance to drawer x −99 throughout +401 travel and under the full load. Confirm no rocking, slip or contact with the receiver.

## Designed overlaps
- No interference fit specified. Seated contacts and all other pairs target 0 mm³. Hex pocket has nominal 0.10 across-flat clearance. No designed printed thread or pocket press. TPU preload deformation and actual mating thread forms need confirmation.

Every unlisted pair has an interference target of zero. Unknown engagement and seal volumes remain open. [Rules](../../../system/BUILD_RULES.md) · [Safety](../../../system/SAFETY.md) · [Parameters](params.json) · [Assumptions and blockers](DESIGN_DECISIONS.md) · [References](ref/README.md)

See the [D12 checks](../../../engineering/VERIFY.md) and the [component review](../verify/REVIEW.md).
