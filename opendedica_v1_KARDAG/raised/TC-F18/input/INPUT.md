# TC-F18 · Module support pads

**HOLD · Stage 4 input.** No fabrication approval. Parent TC-C06. Target quantity 4. New.

Four purchased non-slip pads defining the rear module contact polygon.

## Interfaces and datums
- TC-C06 support rails on the counter at y −33. Keep TC-W09 above the pads and remove it independently. No load through TC-W18.

## Provision and orientation
Purchased · Non-slip elastomer · Snow #F7F8F6 target. Unverified.

Purchased elastomer, flat contact faces −Y. Loaded thickness 2 mm is a trial only.

## Feature and verification sequence
1. Locate four pad landings at the Cartesian combinations of both centre pairs.
2. Measure loaded height, contact area and friction on the intended counter.
3. Measure all reactions while filling, emptying, releasing and locking the handle.

## Acceptance checks
- Require 4 loaded contacts at y −33, no slip or tipping in either horizontal direction and a loaded top plane at y −31. Keep contact patches within x −118…46 and z −348.5…−308.5.
- Check dry and full mass, +Z and −Z moment margins, positive restraint independent of hoses and 0 obstruction of pan removal.

## Designed overlaps
- No intentional rigid interference. Use 0 mm³ for each rigid pair, including contacts.
- Elastomer deflection and fastening are unresolved. Four cylindrical pads would displace 201.06 × compression_mm mm³ by a geometric compression model before bulging. No squeeze assigned.

Every unlisted pair has an interference target of zero. Unknown engagement and seal volumes remain open. [Rules](../../../system/BUILD_RULES.md) · [Safety](../../../system/SAFETY.md) · [Parameters](params.json) · [Assumptions and blockers](DESIGN_DECISIONS.md) · [References](ref/README.md)

See the [D12 checks](../../../engineering/VERIFY.md) and the [component review](../verify/REVIEW.md).
