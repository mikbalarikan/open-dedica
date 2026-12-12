# TC-C34 · Removable E02 carrier

**HOLD · Stage 4 input.** No fabrication approval. Parent TC-C13. Target quantity 1. New.

Locate the intact donor board and three caps in a removable right-side fascia.

## Interfaces and datums
- TC-C13 and TC-F19 support this dry ASA carrier. TC-C35 protects OD-E02 with two OD-F13 fasteners.
- Use concept/kardag/REVISIONS.md and VERIFICATION.md, C09 RV01 F07–F10 and REQ-04. Preserve the stepped cap relationship.

## Provision and orientation
K1C · ASA, fire evidence pending · Snow #F7F8F6 target. BLOCKED until dry isolation proven.

K1C enclosed ASA. Visible wall face down and build −X toward inner bosses. Reserve 85 × 64 × 52. Verify mask texture, aperture roundness and bed support of the chosen peripheral lip.

Oriented planning box [85.0, 64.0, 52.0] against usable [210, 210, 245]. Remaining X, Y and height [125.0, 146.0, 193.0]. This is a bounding screen. Supports, brim and material behaviour remain to be checked.

## Feature and verification sequence
1. Establish the C13 carrier rim in the 64 × 85 YZ zone. Extrude the 3 local wall with closed perimeter land.
2. Drill 3 apertures normal to +X. Form the two Ø11 interior bosses to the board seat x 114.920264.
3. Cut collar reliefs on their own axes from boss ends to x 118.392164. Drill Ø4 × 6 blind sockets toward +X. Retain access along +X from inside.
4. Register nonprinted seal and guard without blocking screws, cap travel or OEM light.

## Acceptance checks
- Check cap axis to aperture axis in YZ at x 124.935264 within 0.25. Minimum true cap-to-hole and collar clearance 0.5. Ensure top and bottom recess ≤2, centre projection ≥0.5 relative to x 126.435264.
- Align both boss axes to measured fixing bores within 0.10 in YZ. Check minimum material ≥3 around insert bores including relieved faces. Socket ends at x 120.920264.
- Verify no cap past x 128, zero obstruction of light paths and measured service extraction before approving the C13 split.

## Designed overlaps
- OD-F01 cylindrical pre-installation allowance only, assuming the C02 spec Ø4.6 × 5.7 blank in Ø4 bores. π(4.6² − 4²) × 5.7 / 4 = 23.1001 mm³ per insert, 46.2003 for two. Confirm knurl, lead and post-set displacement with actual hardware before authorising overlap. Mask no other volume. Board seats against bosses. Mounting screws through donor clearance holes target 0 mm³ intrusion into board material. TC-F19 compression unknown.

Every unlisted pair has an interference target of zero. Unknown engagement and seal volumes remain open. [Rules](../../../system/BUILD_RULES.md) · [Safety](../../../system/SAFETY.md) · [Parameters](params.json) · [Assumptions and blockers](DESIGN_DECISIONS.md) · [References](ref/README.md)

See the [D12 checks](../../../engineering/VERIFY.md) and the [component review](../verify/REVIEW.md).
