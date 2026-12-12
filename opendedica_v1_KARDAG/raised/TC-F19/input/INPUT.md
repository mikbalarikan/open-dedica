# TC-F19 · Dry panel seal set

**HOLD · Stage 4 input.** No fabrication approval. Parent TC-C13. Target quantity 1 set. New.

Seal the dry right-side control perimeter without exposing live parts.

## Interfaces and datums
- TC-C13, TC-C34 and TC-C35. Three original cap openings remain distinct from the perimeter seal.
- Use control study rectangle y 110…195 and z −99…−35 only as a planning envelope.

## Provision and orientation
Purchased · Insulating elastomer, grade open · Snow #F7F8F6 target. Contact documentation required.

Purchased nonprinted insulating seal set. Interface normal X, perimeter in YZ. No print assignment.

## Feature and verification sequence
1. Obtain supplier grade, cross-section and permitted compression range. Define a continuous removable seal land around the actual opening.
2. Check opposing faces normal to X with the board installed. Keep control apertures outside the seal path.
3. Assess contact continuity, corner compression, service withdrawal and spill migration.

## Acceptance checks
- Keep 3 × Ø15 clear bores and x ≤128 including all seals. No new top entry. Verify a continuous closed perimeter and zero liquid at board under a defined spill test.
- Check positive room along X for the installed seal without changing cap depth. Verify compression across the entire tolerance stack against measured supplier limits.

## Designed overlaps
- Seal compression is a potential designed overlap. Undeformed intrusion estimate for uniform section equals compressed intrusion area in mm² × actual path length in mm. Integrate corners separately. Both inputs unknown, no approved volume. Other pairs target 0 mm³.

Every unlisted pair has an interference target of zero. Unknown engagement and seal volumes remain open. [Rules](../../../system/BUILD_RULES.md) · [Safety](../../../system/SAFETY.md) · [Parameters](params.json) · [Assumptions and blockers](DESIGN_DECISIONS.md) · [References](ref/README.md)

See the [D12 checks](../../../engineering/VERIFY.md) and the [component review](../verify/REVIEW.md).
