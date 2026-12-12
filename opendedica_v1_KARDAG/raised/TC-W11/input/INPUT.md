# TC-W11 · Replacement tank feed

**HOLD · Stage 4 input.** No fabrication approval. Parent TC-W00. Target quantity 1. Redesigned.

Purchased replacement cold supply hose to the flowmeter.

## Interfaces and datums
- From confirmed TC-W03 outlet through one TC-W27 at TC-C11 to OD-H24. Keep isolated from TC-W16 and the collector.

## Provision and orientation
Purchased · Documented food-contact silicone · Carry source finish. Contact documentation required.

Bought documented food-contact silicone candidate. Fixed dock side to flowmeter. No print, no structural duty.

## Feature and verification sequence
1. Identify outlet and actual flowmeter connector centre and direction.
2. Route to a dedicated protected hole, allowing the real fittings, straight insertion, bends and service loop.
3. Establish hose cut length from the installed centreline and supplier engagement, then check disconnect without stretching.

## Acceptance checks
- At the assumed centred ports, reject 270 mm. Require installed free run at least the applicable geometric lower bound plus actual bend and connector allowances.
- Verify ≥0 excess length against the fully articulated route without tension or kinks. Hold x <59 throughout, with 5 mm axial approach in +Z to the panel.

## Designed overlaps
- No intentional rigid interference. Use 0 mm³ for each rigid pair, including contacts.
- Hose stretch over each nipple is unresolved. For cylindrical contact, sum π × max(barb_OD²−free_hose_ID²,0) × inserted_length /4 mm³ over both ends. Integrate varying lip profiles and assess any clamp compression separately. No measured values assigned.

Every unlisted pair has an interference target of zero. Unknown engagement and seal volumes remain open. [Rules](../../../system/BUILD_RULES.md) · [Safety](../../../system/SAFETY.md) · [Parameters](params.json) · [Assumptions and blockers](DESIGN_DECISIONS.md) · [References](ref/README.md)

See the [D12 checks](../../../engineering/VERIFY.md) and the [component review](../verify/REVIEW.md).
