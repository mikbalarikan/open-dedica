# KARDAG White 01 · Independent layout audit
12 December 2026 · mm · Internal geometry screen

**PASS for the nominal arithmetic in [ENVELOPE.md](ENVELOPE.md). FAIL for full-loss collection, the centred 270 feed assumption and reuse of the original right side.** The first illustration also exceeds the depth ceiling. The [revision](revision.json) corrects its badge projection on paper. There is no tolerance allowance at either the depth ceiling or the outermost control. This review does not release any design, material or safety claim.

## Space and access

| Check | Independent result | Finding |
|---|---|---|
| Shell and rear module | 256 × 450 × 266 WDH vs 360 × 450 × 285. Margins 104 / 0 / 19. Plan 0.115200 m² vs 0.155572 m², reduction 25.950685%. | PASS nominal rectangles. OPEN cord, fittings, restraint and assembly variation. |
| Projection | Original studio.py front relief reaches z 100.8. With rear z −350, depth is 450.8 vs 450. Revised backing z 94…97 and carrier 97…99 bring relief tip to 99.8. This leaves 0.2 within the existing z 100 front limit and 0.5 below roof underside y 247. | FAIL original appearance if manufactured literally. PASS revised dimensional concept only. No assembled tolerances. |
| Operation | Locked 532.083404, rotation at −33° 548.264323, extraction 691.446138 overall. Rest y 34 leaves 98.295552 vs 95 minimum. | PASS at stated samples. −33° is one sample, not a guaranteed maximum. Include hand space. |
| Roof | 250 − 215 = 35 above seat. 250 − 3 − 210 = 37 above carrier within the loop. | PASS nominal. No intrusion allowed into the loop. The lower roof needs its own lintel, seam and driver checks. |
| Module | 168 × 43 × 256 WDH. Reference box gaps to C01 / C10 / left rear foot / C11 / H11 are 2 / 2 / 3 / 5 / 167. | PASS stationary clearance only. |
| Wet separation | X offsets to x 59, nearest vent and C14 are 11 / 28 / 37.008003. C02 is 67 forward in Z and 11 away in X. Diagonal box distance 67.896981. | OPEN containment. The 67 claim is an axial offset. No part of the bulkhead bounds this tank in Z. |
| Service | Nearest lid gauge 10.75, rear flange driver 22. Four top axes and six side axes agree. The 8 side extension occupies the inner 8 of each 20 outward tool path if a continuous skin is added. | OPEN. Keep tool windows or removable dry returns. Demonstrate disconnects before withdrawal. |

The nominal vertical lift prism misses the reference by only 2. Taking y −2 as the lowest moving point requires **more than 252 lift and more than 508 total height above counter** for over-roof transfer. For a 242-high rigid body pivoting about its lower front edge, 0.474° of forward tilt moves its top by 2. This is a sensitivity example. The restraint, actual pivot and constrained lift have no geometry. Verify a lateral wet-side escape path once the dock clears.

## Capacity, leakage and stability

- **PASS arithmetic, OPEN 1 L target.** The sharp rectangular prism holds 1,000.01616 mL. The nominal volume above MIN is 946.97616 mL. R4 corners in plan alone reduce MAX to 997.426654 mL. At 0 / 5 / 10 / 15 mL additional displacement, reaching 1 L requires y 219.026 / 219.972 / 220.917 / 221.862. Under a 10 lid the respective freeboards are 10.974 / 10.028 / 9.083 / 8.138. All match revision.json. Bottom radii, actual valve volume and carry slosh remain open. The 34 internal depth does not prove a usable 34-wide lid opening.
- **FAIL full-loss collection.** 168 × 43 × 12 gives only 86.688 mL gross. Shortfall is at least 913.312 mL against 1 L before supports and walls. Seat y −2 to rim y −4 leaves only 2. No proven overflow destination, isolation on disconnect, controlled path to the original drains or return seal.
- **OPEN support.** The ideal water centre is (−36,124.27,−328.5), 140.27 above the counter. Water-only fore/aft tip angle is 8.714° with full 43 support depth. This does not establish assembly stability. Verify restraint, contact locations, empty and full masses, handling and locking force. Approximately 7 kg remains under the 8 kg planning limit after water alone.
- **OPEN nesting.** Revision frame allowances leave 42 × 167 × 199 and 42 × 167 × 45 gross spare on a 210 × 210 × 245 build volume. These are print boxes. The collar, pan, release hardware and seat all compete for the same lower 46 height. The upper frame and liner share a 168 × 43 footprint with only 6 per end and 4.5 per long side outside the liquid rectangle. No nesting proof follows.

## Seat and tube screen

The unplaced W03 STEP independently measures 84.796 × 29.432 × 31.412, with 38.97 port spacing vs C11 pitch 16. The pitch mismatch is 22.97. If local Z is vertical, a 32 stack leaves **0.588** between the bare part and water bottom. No gasket compression, seal, barb turn, valve travel or liner floor is included. Fitting the scan box does not demonstrate a functioning seat.

| Assumed outlet X | Via x −100 to H24 box / nearest STEP surface | Via x −84 to H24 box / nearest STEP surface |
|---|---|---|
| −55.485 | 282.532 / 282.665 | 272.032 / 272.165 |
| −16.515 | 314.892 / 315.026 | 300.889 / 301.023 |

**FAIL for 270 with these assumed ports and centred passages.** Each route starts at y −2, z −328.5 and passes through y 30, z −302. The nearest H24 surface is 221.773338 from either hole centre vs 221.640041 to the box. The shortest surface-based estimate exceeds 270 by 2.165 before reaching the actual connector. These are optimistic distances, not usable hose lengths. Translating both assumed ports 4 left would lower the box estimate to 269.881. This sensitivity does not establish a fit or authorise a relocation. The hose endpoint, orientation, return and permitted centring matter.

Only 5 axial approach remains at C11. A 6 radial envelope consumes each Ø12 opening, with 4 web between holes. A vertical disconnect and fixed horizontal hose run need separate clearance and retention evidence. The assumed point y −2 is only 2 above the collector rim. A direct line from an abstract port centre cannot establish space for a downward barb or hose bend.

## E02 and the inherited wall

Applying +90° about Y to the original STEP board and then translating by (29.435264,12.265750,−155.349650) yields x 79.834187…128, y 114.105750…190.894250, z −93.823250…−40.176750. **PASS for x ≥70** by 9.834187. There is zero outward spare. The 3 wall must remain at x 123.435264…126.435264. Both bosses start at 114.920264 and bores end at 120.920264.

| Control | Y, Z | Proposed cap X | Signed projection |
|---|---|---:|---:|
| B1 | 178.77925, −61.10185 | 124.767850 | −1.667414 |
| B2 | 152.16715, −56.35885 | 128.000000 | +1.564736 |
| B3 | 125.69205, −61.58445 | 124.780181 | −1.655083 |

The original display uses a common cap face at x 128.465. The proposed stepped caps in revision.json match the transferred interfaces. **FAIL original C13.** Measured board-to-panel distance is zero. The wall at x 117…120 traverses both mounting envelopes. A replacement carrier, local wall, shielding and access checks remain necessary.

| Retained object | Board box lower bound | STEP surface distance |
|---|---:|---:|
| C02 | 8.834 | 12.834 |
| C10 | 19.606 | 26.895 |
| H11 | 36.995 | 53.336 |
| E01 | 30.254 | 39.839 |

Other board box gaps agree to 0.001. Sampled swing 36.403, removal 61.270, steam reserve 100.177, nearest driver C16_5 21.177, E03–05 proposed band 11.177. The source E02 and H11 are suspect for Boolean volume. Distance results do not establish electric safety, splash resistance, indicator visibility or service access.

## Repeat

The layout screen used the frozen skeleton and W03. See the [final CAD review](../../engineering/VERIFY.md) for the D12 checks.

Sources include [the claim set](ENVELOPE.md), [control study](../controls/placement.json), [skeleton manifest](../../skeleton/manifest.json), [prior survey](../../skeleton/verify/VERIFICATION.md), and the local White 01 illustration parameters. The pinned skeleton hash begins 7b6cf580a77c. No new solids, physical tests or network calls were used.
