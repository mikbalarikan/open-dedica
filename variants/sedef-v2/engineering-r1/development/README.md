# Sedef 02 · provisional developments

**HOLD — digital fit review only.** The two DXFs are independent 1:1 millimetre blanks. Each layout includes an A4 reference sheet. Both bends use 3.00 mm stock, a 90° included angle and an assumed neutral-axis factor K = 0.40. The dimensions describe the current NX solids. Confirm the actual stainless grade, grain direction, minimum radius, die opening, short-flange support, bend deduction and springback on trial stock. The V06 inside radius of 1.2 mm is particularly tight. No tool compensation or kerf is included.

| Blank | Width × length | Outside legs | Inside radius | Bend allowance | Tangent V limits | Centre V |
|---|---:|---:|---:|---:|---:|---:|
| [T01 backstay](T01_Backstay.dxf) | 94 × 185.3069 | 14.995 / 175.500 | 2.5 | 5.8119 | 9.4950–15.3069 | 12.4010 |
| [V06 shelf](V06_Shelf.dxf) | 50 × 95.6299 | 40.265 / 59.995 | 1.2 | 3.7699 | 36.0650–39.8349 | 37.9500 |

## Reading the layers

- Only `CUT_PROFILE` contains blank outlines. The T01 contour includes two R8 corners and two closed 70 × 48 mm openings with R7 corners. V06 is rectangular.
- `BEND_EXTENTS` gives both tangencies. `BEND_CENTER` crosses the full width halfway between them. Positive U is machine +X. Viewed in the drawing plane, the higher-V leg folds toward the reader.
- `POST_DRILL` locates holes after forming. `POST_THREAD_ENVELOPE` locates reference cylinders for four V06 M3 joints. Their Ø3.1 model diameter describes clearance in the CAD study. The actual threads and tap sizes are unresolved.
- `POST_POCKET` indicates a Ø28.8 recess, 0.85 deep on the **upper shelf face**, opposite the developed view. The two Ø4.8 and Ø3.8 pin reliefs pass through the remaining floor. Inspect their angular registration against OD-H24.
- `HOLD_NOTES` and `VIEW_FRAME` are paper-space annotations. Exclude bend references and all post-form layers from the blank perimeter.

## Verification

The first straight leg starts at V = 0. T01 starts at the free edge of the foot and runs toward the upright. V06 starts at the bottom of the return and runs toward the free shelf edge. Each straight length is its outside leg minus the inside radius and stock thickness. Add the bend allowance π(R + Kt)/2 between the two straight lengths.

The checker reads both generated files back with ezdxf 1.4.5. It verifies layer geometry, contour closure, developed extents, circle locations, reconstructed leg lengths and both NX bounding boxes. The formed-volume check uses the geometric mid-thickness radius of the quarter annulus and deducts all openings, bores and the partial-depth pocket. The assumed K factor applies to the blank length only. [The recorded checks](development.json) agree with the NX body volumes to within 0.01 mm³. This arithmetic does not establish physical formability.
