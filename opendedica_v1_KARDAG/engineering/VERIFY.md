# KARDAG D12 · Independent CAD review

12 December 2026 · Original C01 coordinates in mm · [Build decisions](PLAN.md) · [Input audit](../raised/AUDIT.md)

**PASS for the recorded development geometry checks. HOLD for fabrication and operation.** The independent measurements found no positive common volume among the 84 installed occurrences. Purchased items include envelopes and gauges. There is no demonstrated hydraulic containment, electrical protection, loaded stability or print-process qualification. The [summary](../assembly/checks/summary.json) counts unresolved test failures in the delivered geometry. It does not clear a physical requirement.

## Evidence and reproduction

Use python from the project root with TEMP and TMP on a writable temporary directory. The [reviewer](verify.py) stages disposable copies there. The assembly is read through XCAF with accumulated transforms. The verifier does not call the exporter's assembly or collision scripts.

1. Run `python -B engineering/verify.py parts`. Optional arguments are `--family water`, `--family enclosure` or a list of TC IDs. This copies the generator, local artwork and CAD files, reruns the part constructor, compares logs and changes each declared key separately by +0.125 mm. Array keys use the named or last element. It tests shape validity, solid count and response to the change. No parameter edit is saved to CAD.
2. Run `python -B engineering/verify.py assembly --jobs 2 --all-gaps --reuse`. Omit `--reuse` for a fresh calculation of every pair. The cache keys both placed BReps by SHA-256. The final revision reused the unchanged 3,403 results and measured 83 new pairs. The [pair table](../assembly/checks/pairs.csv) records bounds, actual distances, common volume in mm³ and test method.
3. Run `python -B engineering/verify.py interfaces` for axis, volume, sweep and angle measurements. Run `python -B engineering/verify.py report` last for the [part comparison](../assembly/checks/parts.csv), stale-file checks and 53 per-package records. Each raised/TC-*/verify/ folder contains independent.json and REVIEW.md.

### Parts and process

| Test | Independent result |
|---|---|
| 45 part builds | All 332 logged operation entries reproduced. All 45 declared key perturbations changed geometry and returned valid solids without changing solid count. This tests one declared key per part. Other numeric references, embedded trial sizes and simultaneous changes are unqualified. |
| STEP readback | Each copied constructor result compared to the separately imported part. Bound differences measured zero to seven decimal places. Largest absolute volume difference 0.0000108 mm³. The transfer checks require matching solid counts, bounds and centroids within 0.1 mm, volume within the greater of 0.01 mm³ and 0.001%. |
| STL inspection | 45 global and 16 bed meshes. Exact-coordinate vertex welding, undirected edge incidence and directed-edge balance. Zero open edges, non-manifold edges, winding conflicts or degenerate facets. Largest absolute bound errors 0.0002185 global and 0.0002195 bed vs 0.1. Mesh checks do not establish slice quality or absence of all self-intersections. |
| Bed screen | Oriented occurrences fit the reserved dimensions. C31 measures 256 × 405 × 39.5 with only 5 spare in bed depth. C32 placed at 45° occupies 190.212 square by 33. C15 has one representative mesh for four identical locations. C19 has both hands. Global multi-body files are inspection exports. |
| Seven assembly views and W24 | Re-read member counts of 84 overall, 57 C00, 3 C09, 5 C10, 5 E00, 31 W00 and 5 W01. Compared labelled placement logs and installed body properties. W24 is an integral functional region of W19, with zero independent volume. W17 is an off-machine accessory. |

Feature intent was compared manually against the operation classes, STEP faces and [raised inputs](../raised/REVIEW.md). Keyword prompts in the raw records are only an aid to that review. C15 uses turned profiles and lofted nut pockets. C17, C18 and C33 now have added R0.8 curved surfaces. C28 uses three optical contours. C12 and C13 include internal bridge arrays at pitch 12 and width 1.2. C23 stops at x 50.75, preserving 0.25 at the C24 return. W02 has the D12 depth override. W26 combines two distinct bodies. The working models retain fixed trial features alongside the adjustable inputs. The feature logs group operations and do not prove every feature configurable.

## Installed assembly

[Readback and stability](../assembly/checks/placement.json) · [Body measurements](../assembly/checks/occurrences.json) · [Independent probes](../assembly/checks/interfaces.json)

- 22 inherited occurrences and 62 developed occurrences. Checked the labelled inherited bounds against the skeleton and independently applied the approved E02 transform. Compared new placements with copied builds. All 84 matched. Installed envelope excluding handle is 256 × 450 × 283. Locked front reaches z 182.083404. There is no permanent depth reserve.
- All 3,486 distinct pairs received a shape-distance measurement. Where global boxes are disjoint, a distance witnessed between actual faces bounds a conservative face search. Overlapping boxes use the complete shapes. There are 3,385 positive gaps, 53 contacts on limiting box planes and 48 intersecting-box contacts requiring exact BRep common operations. No positive material intersection was measured. This is limited to the exported solids. Inherited E02, G10 and H11 scans retain the source Boolean reliability warnings. No missing threads, seals, conductors or liquid paths received clearance credit.
- All 46 cylinder diameter and axis queries agree within 0.1. Nearest printed part to H11 is OD-C04 at 10.1 against a minimum of 10. E02 to C34 is 0.0001, effectively a seat. C28 to F17 is 0.05 each side. C13 to C34 and W08 to W09 are 0.3. These small gaps need physical tolerance checks.
- The initial [175-high screen probe](../assembly/checks/splash_screen_boxes.json) is superseded. It hit two OD-C05 ribs by 96 mm³ each at x ±(51…55), y 165.5…175. The revised 164-high screen clears C05 by 0.5, C02 by 4.161721, both tray gauges by 1.5, the actual C21 and C24 by 3.5, swing envelope by 12.726644 and removal envelope by 12.75447. X 58.5 leaves 0.5 to the wet boundary. Verify edge shielding, run-off and fastening.
- G10 was measured independently at ten angular poses against front and control parts. At −55° the minimum was 10.256405 to C17. At +10° it was 2.511399 to C18 against the 2 limit. Locked minimum to the revised header was 14.032024. This sample does not certify continuous travel, wear or hands.
- The union of W19 body and pull bounding sweeps over +401 clears every installed bounding box except its mating W18. At +0, +0.01, +64, +174, +400 and +401 the measured duct separation equals that advance. Drawer rear reaches 101, pull reaches 499. Allow 849 overall plus hand space. Full drain coverage starts to disappear at +64. The sealed release and physical counter support are unresolved.

## Capacity and stability limits

Independent Boolean cuts of the liquid boxes against the CAD walls give the largest connected interior below each nominal mark. They omit fittings and separate removable components.

| Interior | Geometric volume | Restriction |
|---|---:|---|
| W02 | 1,026.838894 mL | 156 × 35 clear with R4. Subtracting an example 10 mL leaves 1,016.838894. Two open pilots require valves and proof of sealing. |
| W19 | 1,137.362673 mL | Sealed level case only. An open port at y −10 permits just 966.455 mL with 4 freeboard. At 1° pitch the sealed nominal receiver falls to 948.427. |
| W09 | 36.859317 mL | Geometric upper screen to y −6. Overflow starts earlier. |
| C21 | 199.743299 mL | Before float, guide and service margins at y 23. No W19 credit. |

**Mass sensitivity only.** Assume uniform solid 1 g/cm³ across all represented material and 1 kg per litre, with the dock and drawer independently supported. The proxy machine centre at lock is (6.436, 101.320, −89.619). At the foot-centre rectangle the limiting tilt estimate is 37.633°, varying from 37.562° to 38.090° over 5° handle samples. An illustrative force applied horizontally at the highest handle point would balance the limiting moment at 4.529 N per kg of machine mass. This calculation has no measured locking force, torque or friction. The separate dock estimate changes from 7.764° empty to 6.229° with 1 L. Filled drawer slosh can occur far before rigid-body tipping. Actual component masses, support reactions, ballast, loaded deflection and the 8 kg planning target are unverified.

## Failure classification

- **model_error, corrected.** Missing pier/header rounds, truncated C24 slope and the overheight splashback were returned for correction. The local 2-wide fall now spans x 51…53. Replayed final geometry gives no unresolved errors in the listed numerical checks.
- **check_error, corrected.** Initial rectangular clipping counted exterior fragments at the tank and drawer corners, adding 0.018735 and 0.019239 mL respectively. Restricting the result to connected interior material removes the excess. No threshold changed. The individual rejected fragments are retained in the interface evidence.
- **package_conflict, open.** The [earlier authority limits](../raised/AUDIT.md), [measurements](../record/MEASUREMENTS.md), [safety record](../system/SAFETY.md) and every per-part open row remain applicable. W03 proxy height 17 vs scan 31.412, 34-long W11/W16 passage gauges vs an unresolved full route, 270 vs 272.165 feed screen, 0.333 of wall at the release and only 0.1 thermal margin are important constraints. No leak-tight coupling, potable-water qualification, verified pressure hardware, electric isolation, flame rating, support testing or controlled print process is demonstrated. These interfaces prevent a fabrication or powered-use release.
