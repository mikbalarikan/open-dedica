# TC-E00 · OEM controls and power integration

**HOLD · Stage 4 input.** No fabrication approval. Parent TC-000. Target quantity 1. Redesigned.

Integrate intact OEM controls and power boards with the new dry-side placement. No wiring design.

## Interfaces and datums
- Retain OD-E01 on OD-C08. Move only the candidate OD-E02 pose into TC-C13 and TC-C34. Guard with TC-C35 and TC-F19.
- OD-E03 through OD-E09 donor identification and region-specific data required. Reference concept/kardag/VERIFICATION.md.

## Provision and orientation
Assembly · Component-specific · See component rows. Unverified.

Assembly only. Machine +Y up and +Z toward operator. No print orientation.

## Feature and verification sequence
1. Fix the original machine-coordinate transform of OD-E01. Rotate the placed donor E02 about machine +Y then apply the specified XYZ shift.
2. Register three button axes and two fixing axes against TC-C34. Capture original indicator behaviour before finalising legends.
3. Map measured switch and connector envelopes to the reserve. Assess access from right and lid service positions without routing new conductors.

## Acceptance checks
- Check E02 remeasured bounds against the listed XYZ values within 0.10 for reference transfer, with hard x ≥70 and x ≤128 maintained.
- Minimum distance to retained C02 was 12.834 in the placement screen. Repeat after design changes. Preserve ≥2 from moving G10, no cap interference and no opening exposing a board from above.
- Retain one mandatory 192 °C thermal cutoff. Require zero unprotected conductive or liquid paths between zones.

## Designed overlaps
- No intentional overlap between boards, guards, plate or moving parts. Target 0 mm³. Two TC-C34 sockets belong to that package. Connector and seal press volumes remain open to vendor evidence.

Every unlisted pair has an interference target of zero. Unknown engagement and seal volumes remain open. [Rules](../../../system/BUILD_RULES.md) · [Safety](../../../system/SAFETY.md) · [Parameters](params.json) · [Assumptions and blockers](DESIGN_DECISIONS.md) · [References](ref/README.md)

See the [D12 checks](../../../engineering/VERIFY.md) and the [component review](../verify/REVIEW.md).
