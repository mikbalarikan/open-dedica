# TC-W00 · Supply, return and collection

**HOLD · Stage 4 input.** No fabrication approval. Parent TC-000. Target quantity 1. Redesigned.

Assembly definition for water supply, bypass return and separate leak collection.

## Interfaces and datums
- TC-W01 to TC-W11 to OD-H24, then OD-H25 to OD-H01. OD-H22 TUBE 3 to TC-W16 to rear tank.
- TC-W09 discharges via TC-W18 to TC-W19. TC-W24 identifies the two inlet regions of that same drawer. TC-W25 and TC-W26 remain unproven upstream catch paths. OD-H21 has no confirmed joint.

## Provision and orientation
Assembly · Component-specific · See component rows. Unverified.

Assembly only. Rear module vertical +Y. Disconnect before rear service. No printed manifold.

## Feature and verification sequence
1. Map upstream docs/WATER_FLOW.md functions to the actual donor and verify TUBE 1–7 identities, keeping steam deferred.
2. Place the raised counter supports without shifting OD-C01 or any internal pose. Verify feed and return independently. Size the sole full-loss receiver and its separately sealed inlet path.
3. Check every leak, disconnect, carry and cleaning state against barriers, electrical zones and service paths.

## Acceptance checks
- Require 0 wet surfaces or spill trajectories at x ≥59 and 0 printed liquid contact. Preserve both Ø8 drains.
- Collect ≥1000 mL plus residual line water independently of the brew tray, with no escape onto the counter or either board.
- Keep z ≥−350, preserve ≥10 mm shortest printed clearance to OD-H11 and all existing safety devices.
- Verify TC-W19 alone at ≥1000 mL plus line water, retained inventory and slosh allowance. Do not add TC-W09, TC-W24 or the brew tray to its available volume. During drawer removal require 0 ongoing releases from any path.

## Designed overlaps
- No intentional rigid interference. Use 0 mm³ for each rigid pair, including contacts.
- Seal, valve, hose and protector contact volumes belong to TC-W03, TC-W05–07, TC-W11, TC-W16, TC-W18 and TC-W27. Their fits are unresolved and cannot be treated as zero-volume approved joints.

Every unlisted pair has an interference target of zero. Unknown engagement and seal volumes remain open. [Rules](../../../system/BUILD_RULES.md) · [Safety](../../../system/SAFETY.md) · [Parameters](params.json) · [Assumptions and blockers](DESIGN_DECISIONS.md) · [References](ref/README.md)

See the [D12 checks](../../../engineering/VERIFY.md) and the [component review](../verify/REVIEW.md).
