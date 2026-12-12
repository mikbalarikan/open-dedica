# TC-W16 · Dedicated bypass return

**HOLD · Stage 4 input.** No fabrication approval. Parent TC-W00. Target quantity 1. New.

Purchased dedicated return line for the independent bypass circuit.

## Interfaces and datums
- Trace TUBE 3 from OD-H22 to TC-W06 through a separate TC-W27 and TC-W03 cup. Reconcile donor OD-W12 through OD-W15 first.

## Provision and orientation
Purchased · Documented compatible tubing, grade open · Carry source finish. Contact documentation required.

Purchased compatible nonprinted tubing. Select actual temperature, chemistry and pressure class after donor verification.

## Feature and verification sequence
1. Trace and label the donor return separately from the inlet.
2. Verify connector orientations, route to the remaining passage and reserve uncoupling and strain-relief space.
3. Check simultaneous fit of both hoses, return flow and cleaning access without an unintended shutoff.

## Acceptance checks
- Use 1 return with no cross-connection. Keep x <59 throughout. Require permissible bend radius and positive running clearance while maintaining the 4 mm web between holes.
- Check both the 5 mm external approach along Z and freedom of the moving unit in +Y without loading the hoses.

## Designed overlaps
- No intentional rigid interference. Use 0 mm³ for each rigid pair, including contacts.
- Hose stretch over each nipple is unresolved. For cylindrical contact, sum π × max(barb_OD²−free_hose_ID²,0) × inserted_length /4 mm³ over both ends. Integrate varying lip profiles and assess any clamp compression separately. No measured values assigned.

Every unlisted pair has an interference target of zero. Unknown engagement and seal volumes remain open. [Rules](../../../system/BUILD_RULES.md) · [Safety](../../../system/SAFETY.md) · [Parameters](params.json) · [Assumptions and blockers](DESIGN_DECISIONS.md) · [References](ref/README.md)

See the [D12 checks](../../../engineering/VERIFY.md) and the [component review](../verify/REVIEW.md).
