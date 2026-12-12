# TC-000 · KARDAG Espresso · White 01 · D11

**HOLD · Stage 4 input.** No fabrication approval. Parent root. Target quantity 1. Redesigned.

Integrate the KARDAG espresso machine and separately supported rear water module on a shared counter.

## Interfaces and datums
- TC-C00, TC-E00, TC-W00, OD-G00 and OD-H00 on the OD-C01 datum.
- Pinned OD-000 joints and concept/kardag/VERIFICATION.md. Preserve OD-H18 thermal cutoff and the OEM hydraulic interfaces.
- Raised study per raised/REVIEW.md. Plate frame unchanged. TC-C38 and TC-C15 support the machine, TC-C06 supports the rear vessel and TC-W19 rides separately on the counter.

## Provision and orientation
Assembly · Component-specific · See component rows. Unverified.

Assembly only. Machine +Y up and +Z toward operator. No print orientation.

## Feature and verification sequence
1. Ground OD-C01, recover placements from OD-000 and suppress superseded bodies.
2. Place the retained group, pump, heater and controls and register replacement interfaces.
3. Locate TC-W00 on independent supports. Include every fitting, fastener, hose and service loop in the installed check.
4. Locate the independent TC-W19 drawer at y −33, reconcile TC-W24 and the rear overflow interface, and sweep the entire assembly including the pull 401 toward +Z.
5. Evaluate full and empty vessel, receiver and machine states independently and through water transfer. Recheck operating, cleaning and service poses before STEP return.

## Acceptance checks
- Measure installed widths along X, depths along Z and heights along Y. Target 256 × 450 × 283 excluding movable handle and temporary service travel, including every permanent projection. Reject exceeding 360 × 450 × 285.
- At z −350 rear, reserve 532.0834 locked, at least 548.2643 swept and 691.4462 extraction depth. Verify continuous motion and hands.
- Minimum Euclidean H11 to every printed surface ≥10. No conductive path across the wet boundary. Retain one OD-H18 at 192 °C.
- Measure total full mass ≤8 kg pending confirmation. Calculate independent centres of gravity and tipping about each support edge under measured locking forces, no negative reactions.
- Receiver service stroke +401 moves rear z −300 to +101 and pull front z 98 to 499. Preserve a collision-free 849 overall depth from rear z −350 during extraction, plus operating hand space. Confirm positive clearance through the full stroke.
- Check delivered net capacity ≥1,000 mL plus measured residual and required margin. Deduct all intrusions from the ideal 1,140 mL bound. Do not count the same displaced water twice. Require verified containment throughout disconnection and transfer.
- For over-roof transfer, a lowest moving point at y −2 needs more than 252 lift and a top above 525 from counter. Verify actual constrained lift and wet-side removal including tilt.

## Designed overlaps
- Non-fit pairs target 0 mm³. Aggregate OD-F01 pockets once at their host IDs, including TC-C11 and TC-C34. C14, F17, F19, wetted seals and retained screw/thread/press volumes remain unquantified until mating profiles are measured. No blanket volume exemption.

Every unlisted pair has an interference target of zero. Unknown engagement and seal volumes remain open. [Rules](../../../system/BUILD_RULES.md) · [Safety](../../../system/SAFETY.md) · [Parameters](params.json) · [Assumptions and blockers](DESIGN_DECISIONS.md) · [References](ref/README.md)

See the [D12 checks](../../../engineering/VERIFY.md) and the [component review](../verify/REVIEW.md).
