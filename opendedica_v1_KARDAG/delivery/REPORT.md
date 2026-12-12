# KARDAG Espresso · White 01 / D12

12 December 2026 · Local design review · [Interactive dossier](index.html) · [3D viewer](../assembly/viewer.html) · [KARDAG STEP](../assembly/KARDAG.step)

**The digital engineering package is complete for this revision. Physical release is on hold.** This revision keeps the white shell, rear tank, original plate holes, 17 mm rise and front-removable spill drawer. It adopts the sealed duct option as an interface study. The actual joint is open in CAD. No equipment has been fabricated, energised, pressure-tested or certified.

## What is delivered

- [119-entry BOM](bom.csv) in the donor column order. Use [coverage](coverage.csv) to identify represented parts, gauges, loose accessories and missing hardware. Original price estimates were omitted. Quantities marked approximate remain provisional. W26 is one two-piece set. W24 is one functional region with zero additional purchase count.
- 53 TC records with plans, local builds, parameters, feature logs and independent results. They cover 45 component models, seven assembly selections and one integral region. The 45 include 15 print candidates and 30 supplier studies. Subassemblies overlap by function. All 84 occurrences in the STEP are named. They include 22 retained and 62 developed bodies. W17 is supplied separately.
- 45 global inspection STLs, 16 single-bed STL and 16 matching Core 3MF geometry files. Only one C15 sample is needed for four identical feet. C19 includes both hands. Individual part records remain at [the library](index.html#parts). [Retained original files](retained/README.md) and [four fit trials](coupons/README.md) are separate. No multi-colour print is assigned. The raised mark uses the same white material as C28.
- [Dry build guide](BUILD_GUIDE.md), [candidate contributions](UPSTREAM.md), [risk register](../system/SAFETY.md), [measurement record](../record/MEASUREMENTS.md), [enclosure notes](../engineering/ENCLOSURE.md) and [wet-group notes](../engineering/WATER.md). Views use the read-back STEP tessellation. Materials and lighting illustrate the intended finish. The exposed view hides selected components and moves the drawer 142 forward.

## Measured digital checks

| Item | Result and interpretation |
|---|---|
| Envelope | X −128…128, Y −33…250, Z −350…100. Body 256 × 450 × 283 mm. Remaining depth 0 and height 2 before fixed services and tolerance. Locked handle brings depth to 532.083. Reserve 849 plus handling for W19 withdrawal and over 525 vertical for over-roof tank removal. |
| Geometry | [Independent checks](../engineering/VERIFY.md) reproduced 332 operation log entries and 45 selected single-parameter changes. Every inspected mesh was closed with consistent winding. Largest global STL bound error 0.0002185 mm. The 3MF exporter read back all triangle indices and coordinates with maximum coordinate change below 0.000001 mm. |
| Assembly | [Readback](../assembly/roundtrip.json) found 84 valid occurrences. The [independent pair table](../assembly/checks/pairs.csv) lists every unordered pair, all 3,486. No measured positive common volume. Of 101 zero-distance pairs, 53 meet on limiting planes and 48 required BRep common operations. The [lead screen](../assembly/lead-pairs.csv) uses conservative box bounds for separated bodies and defers inherited pairs to the exhaustive analysis. Source scan reliability limits still apply. |
| Handle | Locked clearance above Y 34 grid is 98.295552. [Detailed sweep](../assembly/motion.json) and [refined bounds](../assembly/clearance.json) use the actual pivot (0,0,32). The closest sampled frame separation is 2.511399 at +10°. Across −55…+10 the conservative lower bound is 2.031276 after angular subdivision. At −50°, lowering 15 and moving 150 forward retains at least 8.5 in the second screen. It caps reported sample distances at 11 to prune remote face pairs. No hands, tolerance or moving hoses included. |
| Vessel | W02 clear depth increased from 34 to 35 within 43. At fixed MAX 218.54 the clipped cavity holds 1,026.839 mL, or 1,016.839 with illustrative 10 mL intrusion. Two Ø11 pilots and the real valve geometry remain open. No higher fill line. |
| Spill receiver | W19 geometric capacity 1,137.363 mL at 4 freeboard only with a sealed inlet. Open at Y −10, the equivalent maximum is 966.455 mL. At 0.5° pitch the sealed margin is 42.902 mL before retained inventory. At 1° only 948.427 mL remains. W09 and C21 provide 36.859 and 199.743 mL geometric ceilings before intrusions. Neither is counted toward W19. |
| Interfaces | 46 cylindrical axes and diameters checked. Revised W26 to C05 0.50, slide gauge 1.50, wet boundary 0.50. C04 to H11 10.10 leaves 0.10 above the project minimum. C34 to E02 0.0001 is effectively seated. C28 to F17 0.05. C13 to C34 0.30. No tolerance allowance inferred. |

The refined sweep transforms individual face bounds at each pose. It checks remaining near faces with exact distance queries. Between adjacent poses it subtracts the maximum displacement to the nearer endpoint, using twice the bounding radius times the sine of one quarter of the angular increment. This is a rigid-body screen limited to the named neighbours. The [independent interface file](../assembly/checks/interfaces.json) stores ten separate angle samples, drain coverage, cavity cuts and all projected clearances.

## Weight and tipping sensitivity

The [lead model](../assembly/lead-screen.json) assigns 0.8 g/cm³ effective density to printed bodies, 1 to most supplier envelopes and 7.8 to F22, with explicit assumed donor masses in [the calculation](../engineering/screen.py). See [body assumptions](../assembly/assumed_masses.json). Coordinate order is X, Y, Z. Independent contacts are not counted as stabilising ballast.

| Supported group | Approximate g | Centre in mm | Smallest static tilt |
|---|---:|---|---:|
| Machine with handle | 5,223 | 4.86, 92.94, −90.63 | 39.85° |
| Dock empty | 344 | −32.05, 87.54, −328.29 | 7.46° |
| Dock plus 1 L | 1,344 | −34.99, 114.87, −328.45 | 6.16° |
| Drawer empty | 180 | −21.99, −27.71, −97.16 | 86.07° |
| Drawer plus 1 L | 1,180 | −22.00, −23.04, −106.34 | 82.63° |

The model totals 5.747 kg dry, 6.747 with one litre and 7.747 with two simultaneous litres. Unrepresented items and unknown densities could exceed the provisional 8 kg ceiling. Drawer tilt is a rigid-body estimate only. Spillage occurs earlier. With the assumed load point Y 160 and lock pose 0°, 20 N lateral leaves about 1,527 N·mm of restoring moment. A hypothetical 40 N reverses that margin to −2,333 N·mm. This adverse case fails. No operating force limit is established. The [independent proxy](../assembly/checks/placement.json) varies densities and handle pose. Actual mass, force direction, friction, restraint and tipping remain unverified.

## Corrections and release blockers

- **model_error, corrected** · Reinstated R0.8 dry edge rounds. Added 17 webs in each side, 1.2 thick at 12 pitch. C23 now ends at X 50.75 with 0.25 to the C24 return. C21 uses a 0.85 floor blend to clear C36. The initial 175-high W26 screen conflicted with the carrier. The final 164-high screen clears both ribs.
- **check_error, corrected** · The independent cavity test isolated the connected interior from the outside corner fragments. No volume threshold was relaxed.
- **package_conflict, open** · The 17-high seat proxy cannot verify a 31.412 scan extent in a 32 band. The 34-long axial gauges cannot verify routing. The 270 feed fails a 272.165 lower bound. W18 has 0.333 wall above its roof and 1 nominal fall. There is no validated flush seal, two-sided shutoff, outlet from W25 or comprehensive protection at W26. Drain coverage changes after 64 of travel. Float buoyancy, anti-tip restraint, actual fixation, level indication, cleaning and replacement paths require evidence.
- **package_conflict, open** · The switchgear, cable paths, unplaced H21, remaining tubing and much hardware are absent. Fastener engagement, insert volumes, seal compression, thermal stack, protective bonding or isolation, flame performance and splash containment cannot be accepted from a gap report. Permanent identification, warnings and attribution remain marking provisions. Printed surfaces are excluded from deliberate liquid contact. Preserve OEM safeguards. No production or powered release.
- **package_conflict, open** · C31 has only 5 remaining bed depth. Demonstrate adhesion, distortion, support removal, enclosed material capability and bridges. The [process coupons](coupons/measurements.json) passed digital checks only. Other dimensions beyond the 45 declared perturbations and simultaneous changes remain untested. Rebuild and re-verify after any edits.

## Reproduction and credit

Follow [build instructions](../engineering/PLAN.md) and [verification commands](../engineering/VERIFY.md). Then run engineering/screen.py, engineering/motion.py and engineering/clearance.py on the installed STEP. Run engineering/coupons.py and engineering/catalog.py for the process checks, print studies and index. The latter reads the pinned local donor checkout via KARDAG_SOURCE. The [visualisation](../assembly/viewer.html) uses a 0.01 mm quantised display mesh, with triangle coordinates from the STEP readback. Use STEP for design measurements.

Adapted from [Open Dedica at f53a5f2](https://github.com/mikbalarikan/open-dedica/tree/f53a5f2dee7cfb2fd996ad48598474f3026edea7). [Licence, reserved marks, credits and disclaimer](../LICENSE.md).
