# TC-C09 · Closed left front and brew opening

**HOLD · Stage 4 input.** No fabrication approval. Parent TC-C00. Target quantity 1. Redesigned.

Frame the front with a clear brew opening and tray slot. Retire the old left control apertures.

## Interfaces and datums
- TC-C17 and TC-C18 on OD-C01. TC-C33 spans between inner returns and TC-C10 seats above.
- OD-G01, OD-G10, TC-C21 through TC-C24 and KO_STEAM. Retain OD-C09 REQ-03, REQ-05 and REQ-07.

## Provision and orientation
Assembly · Component-specific · See component rows. Unverified.

Assembly only. Machine +Y up and +Z toward operator. No print orientation.

## Feature and verification sequence
1. Locate piers and top header on y 0 and 215 datums. Register joints at the two inner X edges.
2. Union the opening and low slot as negative gauges across the skin. Keep front closed elsewhere.
3. Apply installed and extraction motion tests to the complete frame.

## Acceptance checks
- Section at z 95.5. Window 132.5 × 188, slot 150 × 50, edges within ±0.1. No E02 holes left.
- Rotate G10 about +Y from −55 to +10 in ≤5° increments plus intermediate limiting poses. Minimum true distance ≥2 to frame and E02. At −50 lower 15 along −Y then +150 along Z in ≤5 steps, require positive clearance throughout.
- Tray gauge x ±74.8, y 0…49.8, z −15…120 clear. Cup rest ≤36.9 and ≥95 along +Y to lowest locked spout.

## Designed overlaps
- No interference fit specified. Seated contacts and all other pairs target 0 mm³. Header registration and flange seats are butt contacts, no crush or snap assigned.

Every unlisted pair has an interference target of zero. Unknown engagement and seal volumes remain open. [Rules](../../../system/BUILD_RULES.md) · [Safety](../../../system/SAFETY.md) · [Parameters](params.json) · [Assumptions and blockers](DESIGN_DECISIONS.md) · [References](ref/README.md)

See the [D12 checks](../../../engineering/VERIFY.md) and the [component review](../verify/REVIEW.md).
