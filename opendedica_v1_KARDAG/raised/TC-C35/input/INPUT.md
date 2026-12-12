# TC-C35 · Dry switch guard

**HOLD · Stage 4 input.** No fabrication approval. Parent TC-C13. Target quantity 1. New.

Keep the right control region isolated behind a serviceable insulating guard.

## Interfaces and datums
- TC-C13, TC-C34 and TC-F19 around OD-E02 plus OD-E03, OD-E04 and OD-E05 reserve. OD-C02 extends only over z −240…−30.
- Reference system/SAFETY.md S02–04 and concept/kardag/VERIFICATION.md.

## Provision and orientation
Purchased · Flame-rated insulating polymer, grade open · Snow #F7F8F6 target. Unverified.

Purchased insulating enclosure component, grade open. Fit on inner side of right panel. No print assignment.

## Feature and verification sequence
1. Capture actual donor bodies, terminals and disconnect envelopes before specifying guard surfaces.
2. Obtain vendor section for a removable insulating shroud. Locate its top return below the rail without an overhead opening.
3. Check installation and removal on a de-energised assembly model. Verify that splash paths terminate outside the dry bay.

## Acceptance checks
- Entire control and mains path remains x ≥70. Available X from dry boundary to board is 9.834187 before connectors, guard and clearance.
- No opening from above into the dry bay. In Y the switch limit 205 reaches the top rail start at 205. Confirm positive clearance in 3D at every installed and removal position.

## Designed overlaps
- No interference assigned. Target 0 mm³ to all conductive parts and passages. Any guard clips or seal compression require vendor profiles and individual volumes before acceptance.

Every unlisted pair has an interference target of zero. Unknown engagement and seal volumes remain open. [Rules](../../../system/BUILD_RULES.md) · [Safety](../../../system/SAFETY.md) · [Parameters](params.json) · [Assumptions and blockers](DESIGN_DECISIONS.md) · [References](ref/README.md)

See the [D12 checks](../../../engineering/VERIFY.md) and the [component review](../verify/REVIEW.md).
