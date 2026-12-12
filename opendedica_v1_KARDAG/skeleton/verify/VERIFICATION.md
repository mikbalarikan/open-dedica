# Independent stage 0 verification

2026-12-12 · OD-000 at f53a5f2 · dimensions in millimetres · limit 0.1 mm

**PASS for transfer of the functional reference and declared gauges.** Of 148 named STEP leaves, 148 match the independently measured geometry or the stated design constraints. The largest difference is below 0.000001 mm at the recorded precision. **The inherited control location fails the new zoning rule.** No safety, hardware fit or manufacturing release follows from the geometry result.

## Evidence and method

The verifier read both STEP files with OpenCascade XCAF, composed component locations, identified surfaces by type and measured their optimal bounds without triangulation or face tolerance expansion. The scripts use the build123d environment's OCP bindings directly. They do not run or import the skeleton builder. The manifest supplies labels and claims. Source part geometry and upstream design requirements independently supply comparison dimensions.

- Source SHA-256 equals 46e32f1bc93c7104065fd005781ef2bae75a9efd734d748954eb7ffcdb2180bf.
- Verified skeleton SHA-256 equals 7b6cf580a77c8ad2c9a1e0c0ac3c34648e2b48f2f093059e9c20202cc0df9e90.
- [comparison.json](comparison.json) records both six-coordinate boxes and the manifest claim for each label, six-place precision. It includes 98 cylinder gauge diameter and extent checks, 14 sampled motion boxes, C01–C16 cylindrical features, panel faces, control tips and the separate W03 seat. In the interface census each row gives diameter, principal axis, axis point at the middle of its axial span, then six bounds. Partial cylinders describe trimmed surfaces.
- [faces.json](faces.json) matches all 3,859 faces of the 33 source parts to the transferred faces by part, surface family and bounds, one to one. Maximum recorded coordinate difference 0.000000. This does not test manifold validity or prove equality of freeform interiors.
- [probes.json](probes.json) records 96 gauge intersections with their printed hosts at zero common volume to six decimals, critical gaps, the W03 lips, and additional off-grid samples. The gauges are intentional references excluded from physical assembly checks.
- [planes.txt](planes.txt) is a raw independent face and distance survey. The first twelve rows give angle in degrees and distance from G10 to C09. The next eight rows are paired clearances. The following sections give individual face boxes.

### Audit of the published dimensions

| Subject | Independent reading against OD-000 or source requirement | Finding |
|---|---|---|
| Placement and levels | 240 × 405 plan. Feet y −16, plate −6 to 0, seating level 215, lid top 250. Locked depth 487.083404. G01 mouth 176.760, rear 205.000, centred at x 0 and z 32. | Matches. Mount frame origins trace to OD-000 FRAMES and PLACEMENTS. |
| Plate | 38 × Ø4, four × Ø3.4, two × Ø8. Every through bore mapped individually. The 4 at x 65 take screws from below. C02 has their 4 × Ø4 blind sockets, depth 6. | Matches 34 plate inserts in BUILD_GUIDE. C01 §4 alone calls all 38 insert holes. |
| Rear tank and front tray | C02 base x 59…71, y 0…12. Wall x 63…67, y 12…207. Upper rail x 59.5…70.5 to 215. All z −240…−30. Nominal tank z −305…−250, tray −15…85. | No shared barrier length. Tank ends 10 before wall, tray begins 15 beyond wall. Water bypass risk at both ends. |
| Tank box | C11 inner wall z −299, ledge front −287. Nominal tank depth 55. Available internal depth to −250 below ledge 49 and through ledge height 37, before any clearance. | x 59…70 consumes 11 outside wet allocation. A tank occupying the full nominal rectangle is unacceptable. |
| Wiring and rear wall | Four Ø14 cores plus 7 extra on front of each gable. Three rear Ø12 ports and five 4 × 80 vents with R2 ends and x 78, 86, 94, 102, 110. C14 Ø20, 11.3, 10.3, 7 and split 0.8. | Markers match. The gable tips reach z −186, −116, −46 and −41. The nominal cord geometry does not establish strain relief. |
| Brew opening and tray | x −57.5…75, top 188. Tray opening ±75 to y 50. Returns reach z 84. Inspection slide x ±74.8, y 0…49.8 to z 120. | C09 REQ-07 slide and steam gauges each give 0.200 gap. Tray reservation ±75 and full slot have no lateral tolerance at maximum width. |
| Bosses and controls | Two Ø11 bosses with Ø4 × 6 insert holes and relief diameters 17.1796, 17.3814. B1, B2, B3 tips z 95.332586, 98.564736, 95.344917. Three matched Ø15 openings through z 94…97. | B1 and B3 recessed 1.667414 and 1.655083. B2 proud 1.564736. E02 x −115.1729…−61.5264 against required x ≥70. Owner decision required. |
| Access and lid | Four lid holes and Ø6.5 counterbores, four rear flange and four front flange positions, six panel axes and driver spaces match. C10 pads y 210.5 give 0.5 above C05. Skin y 247 gives 37 in loop region. | Front left drivers have zero gap to E02. Remove board before those screws. Side lips reach 218.810512 above the 215 seat. |
| Temperature and service | H11 to C04 10.100 vs rule ≥10. G01 to C09 8.775677, C07 to C12 0.900, E02 to C12 1.827100. | The 0.1 thermal margin is nominal only. KO_HEAT is an expanded bounding box. KO_VALVE stops at x −120 and does not prove full extraction. |
| W03 in its own frame | 84.796 × 29.432 × 31.412, nipple pitch 38.970, lips Ø6.878 and 6.838, lug bores Ø4.158 and 4.214, axis separation in XY 77.061025. | No OD-000 pose. The hose, seal and fixing geometry remain unverified. |

### Differences retained in the record

| Earlier value | Measured or governing value | Decision |
|---|---|---|
| C05 A-03 assumes y 135.2, giving 98.3 with 36.9 rest | G10 minimum 132.295552, giving 95.395552, lower by 2.904448 | Use the lower CAD reading for planning. Margin over 95 is only 0.395552. |
| Brief gives H24 x −117…−67 and z −154…−35 | That is C07. H24 x −112.359959…−55.290684 and z −80.359959…−39.640041 | Route tubing only after confirming the actual port locations. |
| Four corner gaps described collectively as about 4 | Both front corners 4.123106, both rear corners 3.000000 | Use four individual gaps. |
| KO_SWING sampled z max 198.257373 | At −33° the handle reaches 198.264323, 0.006950 farther | Within tolerance as a sampled screen. Check actual moving geometry before release. |

Two front foot-driver spaces required by C09 REQ-06 were missing in the initial marker set. The revised package includes KO_DRIVER_C15_2 and KO_DRIVER_C15_4 at x ±110, z 90, diameter 6 from y 2 to 260. Both rechecked. One verifier assertion initially assumed a single continuous planar face at the underside of the rear ledge. The two insert bosses split it into three faces. The verifier now checks all three at y 211 with unchanged tolerance.

## Motion

C09 REQ-05 defines rotation from the locked pose about +Y through x 0 and z 32. Independent readings at +10°, +11° and +12° give 2.511399, 0.796139 and zero against C09. The two larger angles are outside the allowed range. The original solids G10, H11 and E02 are suspect for booleans. Only distances are cited for these contacts.

[Rotation samples](motion.json) span −55° through +10° every 5°, with +11° and +12° as diagnostics. The smallest in-range front gap is 2.511399 and the smallest E02 gap is 28.668558. Both exceed 2.0 at the sampled angles. [Removal samples](removal.json) track the −50° pose after lowering 15 and translating 0…150 along +Z. Across 31 steps against C09 the minimum is 11.688971, first reached at 20. The removal envelope reaches z 341.446138. E02 clearance throughout the translation was not independently repeated. C09 review RV01 remains the source for the combined extraction check.

## Limits and reproduction

Check scope is the reference package. The wet and electrical zone markers project the brief's policy to y 247. The slot, tray height, tank, steam reserve, driver spaces, valve access direction, 10 mm thermal rule and loop envelope incorporate requirements. OD-000 contains no actual tray, tank, wiring, tube loop, steam knob, tools or screws to measure. The symbolic mouth axis has no functional diameter. Physical compliance, leak containment, support loads, continuity of motion between samples, actual splash and heat exposure, C14 tolerance stacks and full service manoeuvres remain unverified. The project must resolve the inherited E02 and drainage issues before treating any enclosure as safe.

From this folder, use python with each command below. The optional first positional argument is a path to the pinned source checkout. The repository root is the default source.

```text
python check.py
python faces.py
python probes.py
python planes.py > planes.txt
python motion.py
python removal.py
python audit.py
```

Sources are Open Dedica at [f53a5f2](https://github.com/mikbalarikan/open-dedica/tree/f53a5f2dee7cfb2fd996ad48598474f3026edea7), chassis/OD-000_open_dedica_assembly.step, chassis/src/OD-000_assembly, chassis/reports/OD-C*/00_Spec and reviews, docs/BUILD_GUIDE.md, and step/OD-W03_tank_seat.step. Original design and documentation under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
