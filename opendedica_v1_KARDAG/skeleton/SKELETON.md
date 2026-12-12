# KARDAG · Functional skeleton
Stage 0 · 2026-12-12 · mm · CAD reference only

## Use and traceability

Open [skeleton.step](skeleton.step) with the HP, KO and ZONE groups hidden to see OD-000. Toggle individual markers as needed. The model contains 33 unchanged placed reference solids plus 115 new tools and guides. Blue HP marks interfaces. Red KO marks reservations or tool space. Green ZONE marks policy or planning extents. These overlap intentionally. Exclude all three groups from the physical assembly, mass and clash checks.

[manifest.json](manifest.json) gives every named object, source, purpose and global bounding box in xmin, ymin, zmin, xmax, ymax, zmax order. Cylinders also carry axis, origin, length and diameter. The builder checked all 44 plate holes against cylindrical faces, then re-imported 148 uniquely named solids with 0.000000 mm maximum change of recorded bounds. This checks file transfer only. See [independent verification](verify/) separately. The 0.1 mm comparison limit is for agreement with source CAD. Hardware fits require calipers.

Rebuild with python build_skeleton.py from this folder using build123d 0.11.1 and OCCT 7.9.3. Set KARDAG_SOURCE to the read-only source root if relocated. The script checks the source STEP hash. The export header contains the build time, so a new file hash is normal.

Source key for both files

- OD-000 = [Open Dedica at f53a5f2](https://github.com/mikbalarikan/open-dedica/tree/f53a5f2dee7cfb2fd996ad48598474f3026edea7), chassis/OD-000_open_dedica_assembly.step. Each OD label identifies one measured leaf. Source transforms are in chassis/src/OD-000_assembly/build_od000.py, FRAMES and PLACEMENTS. The adjacent clash_report.md supplies reported pair distances.
- Part codes omit OD- in prose. For Cnn, numbered requirements, assumptions and sections refer to chassis/reports/OD-Cnn_*/00_Spec/DESIGN_SPEC.md. C12 covers C13 and C16 in OD-C12_C13_C16_side_panels. RVnn means the corresponding reviews/RVnn_*.md. All cited paths are relative to that pinned repository.
- Only the source solids and their bounds represent measured CAD. Zones, access gauges and movement limits come from cited specifications or from the KARDAG brief §2. Review findings are attributed below. Scan scale, layout, performance and materials remain open. No print, pressure or powered test is represented.

## Frame, base and attachment map

X right, +Y up, +Z front. Plate upper surface y 0. OD-000 C01 and C10 give a 240 × 405 plan, x ±120, z −305 to +100, R10 corners. C01 is 6 thick down to −6. Feet touch at −16. Lid upper surface +250. Overall height 266. Locked G10 reaches z 182.0834, making depth 487.0834 including the handle. Exclude service and travel volumes when quoting the counter footprint.

For each row take every combination of x and z. All HP_BASE cylinders run upward from y −6 to 0. Source for all rows is chassis/README.md, “Insert pattern as built”, C01 §4 and C01 RV02. Keep axes and opening diameters unchanged.

| Target | x | z | Count | Hole and use |
|---|---|---|---:|---|
| C05 | ±35 | −40, −60 | 4 | Ø4 insert |
| C04 | ±40 | −148, −114 | 4 | Ø4 insert |
| C03 | −4, 37 | −239, −171 | 4 | Ø4 insert |
| C02 | 65 | −45, −105, −165, −225 | 4 | Ø4 empty, M3×12 from below into rail |
| C07 | −113, −71 | −42, −148.5 | 4 | Ø4 insert |
| C08 | 88, 106 | −222, −78 | 4 | Ø4 insert |
| C11 | ±81, ±95 | −282 | 4 | Ø4 insert |
| C16 | ±104.5 | −262, −15, +62 | 6 | Ø4 insert |
| C09 | ±85, ±95 | +77 | 4 | Ø4 insert |
| C15 | ±110 | −295, +90 | 4 | Ø3.4 foot through |
| DRAIN | −80 | −120, −230 | 2 | Ø8 open |

The 38 Ø4 holes receive 34 inserts from above. The C02 base rail has its own four Ø4 × 6 blind sockets. C15 A-02, A-05 and A-09 supersede C01 A-12. Four Ø18 × 10 feet take top-down M3×12 screws into captive nuts. Reserve Ø8 × 2 over each foot hole. Full mass ≤8 kg is an assumption. Confirm scale readings, per-foot loads, friction, full and empty centres of gravity and tipping under handle torque.

## Placement and operating space

| Interface | Fixed baseline or limit | Evidence |
|---|---|---|
| Group | Vertical axis at x 0, z 32. G01 mouth y 176.76, rear y 205. HP_MOUTH is a symbolic Ø1 line between them. Housing origin (0,180.06,32), local +Y maps to +Z and +Z to −Y. | OD-000 G01, FRAMES, C01 A-01, C05 A-03 |
| Pump | Origin (0,40,−205), axis X. H01 x −66.45…55.50, y 16.25…71.40, z −232.20…−178.15. | OD-000 H01, FRAMES c03 |
| Thermoblock | Origin (0,70,−140). H11 x −43.270…42.839, y 16.492…123.381, z −140…−89.21. | OD-000 H11, FRAMES c04 |
| Valve and flowmeter | C07 origin (−92,0,−60). Mount x −117…−67, z −154…−35. Flowmeter H24 itself x −112.360…−55.291, y 2.970…46.500, z −80.360…−39.640. Use H24 geometry for tube routing. | OD-000 C07, H24, FRAMES c07. The brief quotes the mount bounds for H24. |
| Brew window | x −57.5…75, y 0…188, through z 94…97. Union with tray slot below. Front assembly z ≥72. | C09 REQ-03, REQ-07 |
| Tray | Planned x ±75, z −15…85. Cup rest top ≤36.9. Front opening x ±75, y 0…50. Keep the full slot open. C09 inspection gauge x ±74.8, y 0…49.8, z −15…120 accounts for the 0.2 edge allowance. Verify full removal beyond this gauge once the tray exists. | C01 A-06, C09 REQ-03, REQ-07 |
| Mug | Locked G10 lowest y 132.295552. Subtracting 36.9 leaves 95.395552 against the ≥95 rule. C05 A-03 assumes ~135.2 and 98.3 clearance, 2.904 mm more than the CAD lower bound. Reserve extra margin in the tray. | OD-000 G10, C05 A-03, C01 A-06 |

C09 REQ-05 and RV01 F2 measure handle travel about +Y through (0,0,32) from the locked CAD pose. Use −55° through +10°. At +10° panel clearance is 2.511, at +11° 0.796 and at +12° contact. The latter two are outside the allowed range. Removal at −50° lowers the part 15, then translates +150 in Z. RV01 reports 11.689 minimum to the panel on removal. KO_SWING encloses sampled boxes every 5° and KO_REMOVAL bounds that removal path. They are screening tools. A candidate needs actual moving-shape checks, including intermediate angles and wear. G10 is an unsound scan solid.

## Controls, front panel and steam reserve

C09 3 mm skin spans z 94…97. Coordinates below are from chassis/src/OD-C09_front_panel/build_od_c09_front.py, button_axes, also present in OD-000 C09 cylindrical faces. Cap readings are from C09 RV01 REQ-04 and hole checks from F10.

| Ø15 hole | x | y | cap z | relative to z 97 |
|---|---:|---:|---:|---:|
| B1 single | −94.2478 | 166.5135 | 95.333 | −1.667 |
| B2 double | −98.9908 | 139.9014 | 98.565 | +1.565 |
| B3 steam | −93.7652 | 113.4263 | 95.345 | −1.655 |

The same script's boss_axis_upper and boss_axis_lower and C09 RV01 F07–F09 give two Ø11 bosses at (−91.0555,153.2349) and (−90.9987,127.2515), z 85.485…94. Each has a Ø4 insert bore extending 6 from its rear end. Keep collar reliefs R8.5898 and R8.6907 through z 88.9569. The two rear M3×18 board screws are internal. Avoid extra skin over these caps. Reserve Ø32 centred (95.5,140), z 60…93.8 behind the right pillar, uncut for future steam (C09 REQ-07).

**Owner fork.** E02 occupies x −115.173…−61.526, y 101.840…178.629, z 50.399…98.565. C02 ends at z −30. E02 is wholly outside x ≥70 and beyond the protected bay. The original placement conflicts with the KARDAG controls rule even though the panel fits. Freeze this inherited interface pending an owner decision. E03, E04 and E05 have no placement or confirmed dimensions (docs/bom.csv, docs/BUILD_GUIDE.md §8). E01 is at x 82.438…109.262, y 24…83.869, z −195.002…−94.838. Keep all liquid and fill routes away from both boards.

## Wet boundary, reserved tank and drainage

- OD-000 C02 measures x 59…71, y 0…215, z −240…−30. The base rail is x 59…71, y 0…12. The 4 mm wall is x 63…67 between rails and the upper rail x 59.5…70.5 at y 207…215. Wet allocation x <59. Electrical allocation x ≥70. The foot extends 1 into that allocation. C01 A-04 and A-08 define the electronics bay over z −240…−30. ZONE_ELECTRIC extends the x policy across the entire shell as required by the brief. See C02 §4 and RV01 REQ-01 through REQ-04.
- C02 wire windows along X have (y,z) centres (150,−200), (150,−130), (150,−60), (60,−55). HP_WIRE marks each Ø14 round gauge only. Actual 45° gable tips extend +14 in Z from centre, 7 beyond the round gauge. A continuous sealed barrier cannot be assumed. KARDAG forbids mains conductors on the wet side. The upstream wire-window descriptions are no proof of compliant routing.
- C01 A-07 reserves x ±70, z −305…−250 for a lift-out tank facing the pump. C02 has **zero Z overlap** with this footprint, with 10 between −250 and −240. It ends 65 short of the plate rear and 130 short of its front. The last 11 of tank width, x 59…70, lie outside the wet allocation. No positive-width overlap with x >70 is present. The line x = 70 itself belongs to the electrical allocation.
- ZONE_TANK projects the nominal 140 × 55 rectangle to y 247. It is partly occupied. C11 wall spans z −302…−299. Ledge x ±114, y 211…215, z −299…−287. This leaves at most 49 internal depth to z −250 below the ledge and 37 at the ledge, before clearances. The unbroken lid covers the zone. Internal lift-out needs lid redesign. C11 §4, C10 REQ-01.
- C01 is flat. A leak can bypass either end of C02. The two drains discharge below the plate to the counter, with no proven gravity path to them or to the tray. C05 foot trough has no drain. Each proposal needs a contained path to an open drain wholly in the wet zone, including fill and removal drips. C01 A-13, C02 A-12 and chassis/README.md C05.
- W03 has no installed pose. Its local scan envelope is 84.796 × 29.432 × 31.412. Cup pitch 38.97, lip diameters 6.878 and 6.838, lug IDs 4.158 and 4.214, X pitch 77.061. The double gasket is absent, interior and underside uncertain. Never dimension a seal, fitting or fastener from these numbers. Source step/reports/OD-W03_tank_seat/deliver/README.md and limitations.json. W11 is listed as 270 to H24. Confirm outlet vs return cup, bypass tube identity, tube sizes and bends. C06 deferred, W00 and H21 unplaced. See docs/WATER_FLOW.md and docs/bom.csv.

## Exterior, access and service

Service gauges describe different disassembly states. Consult docs/BUILD_GUIDE.md §§6.7 and 6.11–6.14 for order. Fasteners and hoses are absent from OD-000.

| Interface | Baseline and access | Source |
|---|---|---|
| Lid | Main seat y 215. Skin y 247…250. Lowest pads y 210.5 at (x,z) = (±48,30), 0.5 above C05. Keep clear the full 37 above y 210 for x ±42, z ±70. | OD-000 C10 and C05, C10 §4, REQ-06 |
| Lid screws | Four exposed top recesses at (x,z) = (65,−60), (65,−210), (±90,−293). Ø3.4 holes y 215…218 and Ø6.5 access y 218…250. M3×8 down into C02 and C11. Provide vertical driver and lift-off access. | C10 REQ-07, C12 RV01 U-03 (+40 lift checked) |
| Rear | C11 x ±116, 3 thick at z −302…−299. Three Ø12 through holes y 30. Tubes x −100 and −84, cord x 95. Retain five 4 × 80 slots with R2 ends, centres x 78,86,94,102,110 at y 140. No wet-side ventilation. | C11 §4, RV01 F09 |
| Cord | Two C14 halves, Ø20 flange, Ø11.3 neck, groove Ø10.3, nominal Ø7 cord bore, 0.8 open split. Preserve interior tie access. Suitability for strain relief, insulation and flammability unverified. | C14 RV01 REQ-01, REQ-02 and F2. Combined tolerance wall 1.575 vs 1.6 target is open. |
| Rear removal | Remove lid, allow access to tubes and cord, then four internal M3×8 at C11 base positions. Ø6 driver space y 4…260. | C11 REQ-08, docs/BUILD_GUIDE.md §6.11 |
| Front removal | Remove lid and E02 before four internal flange screws. Keep Ø6 driver space y 4…260 above C09 positions and y 2…260 at front feet. | C09 REQ-06 and A-14, docs/BUILD_GUIDE.md §6.12 |
| Sides | x ±117…±120 by side, z −295…90. Lip peak 218.8105 differs from seat 215. Lip clearance 0.4 per side, left relief 0.9 over C07. Side-to-front shortest gap 4.1231 each and side-to-back 3.000 each. Close corners without obstructing service. | OD-000 C12/C13, C12 RV01 U-03, clash_report.md |
| Side screws | Three exposed M3×8 per side, Ø3.4 axes y 10, z −262,−15,62. Ø8 driver 20 outward per screw. Side panels pull outward with lid off. C16 bracket screws need Ø8 driver y 16…215 with panels and lid off. | C12 §4 and REQ-07, docs/BUILD_GUIDE.md §6.13 |
| Valve | Left panel off, H22 slides toward −X. KO_VALVE projects the seated H22 bounds to x −120 only. Preserve external withdrawal space and top access to OPV. | C07 A-22, docs/BUILD_GUIDE.md §6.7 |

## Limits on reuse

OD-000 clash_report.md gives 10.1 between H11 and C04 by distance only, 8.7757 between warm G01 and C09. KO_HEAT is the H11 bounding box expanded by 10 each way. Resolve box overlaps by true surface distance. Require ≥10 from H11 to every printed surface. Keep the 192 °C cutoff in circuit. No PLA structural or hot service. Pending temperature, material and flammability evidence, carry the service-material candidates in docs/bom.csv and heat rules in docs/SOURCING_GUIDE.md §6. Do not interpret upstream fit-check materials as service approval.

The source review identifies H11, E02 and G10 as unsound for boolean volume. C09/E02 and G01/G10 remain inconclusive. C04/H11, C05/G10, C09/G10, C12/E02 and G04/G10 have positive distance but unchecked volume. The G01 strength deviation and C07 seat deviations remain open. See chassis/README.md and chassis/src/OD-000_assembly/clash_report.md. A new shell still requires splash, cleaning, thermal, stability, service, electrical and assembly verification.

Adapted from Open Dedica under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). This derivative adds interface geometry, zones, gauges and analysis. The original project and its contributors retain attribution at the pinned source above. This project is not affiliated with or endorsed by De'Longhi. "De'Longhi" and "Dedica" are trademarks of their owners.

## Reference identifier

The public STEP file uses KARDAG_Skeleton for the file and root product names. These three label substitutions leave every geometry entity unchanged. The previous file digest was e1401eef4595b57fb28341039143d19c7d77775da2bbd88d250e4357728d3401. The current SHA-256 is 7b6cf580a77c8ad2c9a1e0c0ac3c34648e2b48f2f093059e9c20202cc0df9e90. The input records point to the renamed copy.
