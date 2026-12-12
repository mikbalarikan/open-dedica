# TC-C10 · Lift-off roof and structural lintel

**HOLD · Stage 4 input.** No fabrication approval. Parent TC-C00. Target quantity 1. Redesigned.

Close the removable roof and carry the reduced lintel while preserving the carrier loop.

## Interfaces and datums
- TC-C31 above TC-C32. Mate to OD-C02, TC-C11 ledge, TC-C09 and TC-C12/13 tops.
- C10 REQ-06 and REQ-07, KO_LOOP and HP_LID_1…4.

## Provision and orientation
Assembly · Component-specific · See component rows. Unverified.

Assembly only. Machine +Y up and +Z toward operator. No print orientation.

## Feature and verification sequence
1. Index the lintel under the roof, register a backed seam at z 75 and retain continuous top skin.
2. Bring roof down along −Y onto four columns and panel edges. Retain access to all four fasteners.
3. Remove in reverse with tank detached. Probe loop and lip interfaces during travel.

## Acceptance checks
- No roof intrusion in x ±42, z ±70 between y 210 and 247. Seat y 215, top y 250 ±0.10.
- Four Ø6.5 wells from y 250 to 218, accessible along −Y with Ø6 driver. Check +40 lift in ≤2 steps and side lip gap 0.40 ±0.05 across X.

## Designed overlaps
- No interference fit specified. Seated contacts and all other pairs target 0 mm³. Split and columns use seated contact. Two TC-C11 and two OD-C02 insert joints belong to their hosts. No seam compression model approved.

Every unlisted pair has an interference target of zero. Unknown engagement and seal volumes remain open. [Rules](../../../system/BUILD_RULES.md) · [Safety](../../../system/SAFETY.md) · [Parameters](params.json) · [Assumptions and blockers](DESIGN_DECISIONS.md) · [References](ref/README.md)

See the [D12 checks](../../../engineering/VERIFY.md) and the [component review](../verify/REVIEW.md).
