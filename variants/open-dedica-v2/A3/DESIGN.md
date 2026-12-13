# A3 Elbow · revision 06

[Three-quarter view](hero.png) · [Front](front.png) · [Left](side.png) · [Blender source](concept.py) · [Independent checks](verify.py)

**A satin champagne arm connects the dark plum spine to the exposed group.** Removing the full-height centre block opens the view of the cup. A curved return connects the smaller heel to the inner wall. A low control island follows the hand under the locked grip. The two-dot key stands proud so the operator can locate it by touch.

![A3 in three-quarter view with a suspended group, rear-left cartridge and right control spine](hero.png)

## Clearances corrected in r06

The right rear of the tray cut into the upright in r05. Widening the bend at this corner preserves the 152 × 136 tray envelope, its front grip, the cup datum, the 145 pull and the original column and key positions. The slot ends now follow the new curve. One slot splits around the float witness at x 29, p 44. Only the right rear radius changes in each layer.

| Interface, mm | r05 signed gap | r06 geometry | r06 signed gap |
|---|---:|---|---:|
| Pan to upright | −6.306 | R76 at (−21,60) | +5.290 |
| Rolled edge to upright | −6.163 | R75.5 at (−21,60.5) | +5.435 |
| Grate to upright | −4.306 | R74 at (−21,60) | +7.290 |
| Tank shoulder to service heel | −0.500 | Heel centre x 14.5, shifted 3.5 right | +3.000 |

The upright’s front-left arc is R17 at (48,130). Each nominal gap equals centre distance minus the two radii. The shoulder ends at x −11 and the heel begins at x −8. A positive number means separation. No allowance has been deducted for tolerance, guide play, a tilted tray, thermal movement or seals.

The Blender script also projects every evaluated tray vertex, including its lip, slots, rim and float marker, onto the unit vector parallel to (69,70). Comparing each maximum with the upright minimum gave approximately **5.293 mm** in the tessellated preview. Straight withdrawal in −p increases this separation by about 0.712 mm per mm of travel. The script separately checks the shoulder and heel in X. These checks cover the named interfaces only. The other assembly contacts still need review.

## What the dimensions mean

This dry, unpowered Blender study uses approximate exterior volumes for design review. It establishes no physical fit or production CAD geometry. Dimensions are in mm. X increases to the right from the body centre, p to the rear from the front edge and h up from the counter. A future assembly can map these to (X,Y,Z) = (x,h,−p). The shape, structure and interfaces remain open for CAD development.

| Check | Result |
|---|---|
| Evaluated exterior, including feet and parked wand, grip omitted | x −116…116, p 0…365, h 0…272. Body rectangle 846.8 cm². |
| Group axis and cup opening | x −21, p 74. OD-G10 low point h 150.296 above a nominal cup plane at h 50, leaving 100.296 nominal for a 95 mm cup. Remove the cup before the 15 mm unlocking drop. |
| Depth from rear plane using the donor grip | Locked 441.083, maximum sampled turn 457.264, removal 600.446. Turn sampled every degree from −55° to +10°. Allow another 1.537 between samples. Removal uses −50°, 15 down and 150 forward. |
| Worktop width | Allow 112 left for the tank. A 35 mm grip allowance plus angular margin requires 14.177 extra on the right. With steam parked this gives 358.177 in total. The pitcher study below governs active steam use. |
| Chassis | A new V2-C01 and independent V2-C05 carrier must replace the larger 240 × 405 OD-C01 footprint. The cosmetic skins cannot establish a load path. |

The D12 pivot lies on the vertical axis through X = 0, Z = 32. The locked OD-G10 mapping is x = X − 21, p = 106 − Z, h = Y + 18. The rendered grip is a styling proxy. Clearances below use D12 donor data.

## What changed at the controls

In the r04 three-quarter view the handle hid the upper key. Lowering the strip alone left the central key under the handle from a raised frontal viewpoint. Turning OD-E02 through 180° in its panel plane and shifting the strip outboard keeps the three optical paths in their original relationship. The order now reads steam, double, single from the top. The ring, cup dots and steam marks describe a possible fascia.

The board transform from D12 is x = 142 + Z, p = 235.49 − X, h = 234 − Y. Its bounding box spans x 48.177…101.823, p 107.490…155.656 and h 43.106…119.894. The bounding box includes the caps at their recorded positions. Physical stroke and seal compression remain unknown.

| Key | x | p at face | h | Hero gap | Front gap | Front +31° | Front +42° |
|---|---:|---:|---:|---:|---:|---:|---:|
| Steam | 80.416 | 110.710 | 108.308 | 21.43 | 58.25 | 22.96 | 45.44 |
| Double | 85.641 | 107.490 | 81.833 | 45.53 | 85.06 | 14.77 | 34.93 |
| Single | 80.898 | 110.722 | 55.221 | 71.73 | 109.80 | 14.63 | 19.71 |

The gaps are shortest image-plane distances from the key centre to any of the 44,210 projected triangles of locked OD-G10. Orthographic directions in local coordinates are (−715,−1000,352), (0,−1200,0), (0,−1000,600) and (0,−1000,900). The hero gap for the old top key was zero. The smallest of the twelve new gaps is 14.63, leaving 4.63 outside a radius 10 ring. These four views screen the portafilter alone. A moving hand, steam sleeve or filled cup may still conceal a key.

All 31,925 donor board vertices were screened against the rounded 82 × 230, R17 spine in plan. At p below 113 the greatest radial offset from the nearest key axis is 6.38, inside a nominal radius 7.5 aperture. Other vertices lie within the outer plan. The closest is within 0.003 of the skin near a cap. Actual holes, a dry barrier, light transmission, fastener access, cable turns and thermal separation need sections. A radius 11 fingertip approaching along p clears the tray's right edge x 55 by at least 14.4. Its highest point at h 119.31 stays more than 30 below the locked outlet. Verify wet grip, knuckle clearance and accidental steam selection in a dry mock-up.

## Steam reach and its cost in counter space

Move the trial pivot from r04 at (101,166,174) to (105,130,177). Use a parked nozzle centre at (109,23.6,76.5) and assume a horizontal swing about the pivot. A Ø100 × 110 pitcher stands on the counter, centred under the deployed nozzle. Its rim is 33.5 above the nozzle centre. Swing the wand out before presenting the pitcher.

| Swing | Tip x / p | Pitcher gap to x 116 | Gap with 35 hand reserve | Extra width on right |
|---|---:|---:|---:|---:|
| 60° | 199.15 / 80.26 | 33.15 | −1.85 | 168.15 |
| 65° | 203.12 / 88.66 | 37.12 | 2.12 | 172.12 |
| 75° | 208.81 / 106.33 | 42.81 | 7.81 | 177.81 |

At 75° the combined station needs roughly **522 mm of width**, including the 112 left reserve. At 60° the hand allowance fails. The parked socket starts at x 95.6. The sampled donor grip reaches x 93.64, or 95.177 with angular margin. The 0.423 difference in X alone is too small to infer a working clearance. Check actual OD-S01, OD-S02 and OD-S04, valve control access, the socket cutout, the grip sweep in 3D, pitcher insertion, handle orientation and heat before selecting a pivot.

## Service, carrying and cleaning

- **Spine.** Keep the right V2-C13 service skin independent of the group load. A perimeter seam, two captive fixings and a visual vent study define the panel. The removable face is about 176 × 180. It starts around p 154. The board ends at p 155.7, so this side opening gives little direct access to OD-E02. Provide a removable front fascia around the 41-wide trim. The board is 53.65 wide and needs a wider withdrawal path. Verify that the fastener tool and cable loop clear the parked wand.
- **Tray.** V2-C21 occupies 152 × 136. The front lip gives fingers a dry edge. Pulling 145 forward clears the casing by 9 and requires 510 total depth. V2-C23 lifts separately. The proxy grate surface reaches h 49.91 and its marker h 50. Recesses and the amber float witness are visual stand-ins. Test grate retention, the pour corner and spill mass on a full carry to the sink.
- **Cartridge.** The clear 96 × 108 vessel has a full-width removable lid, a flush lift tab, external grip ribs and level ticks. Keep its inner wall smooth. Lift the lid and tank together by 16 from h 244, then slide left. The 35 mm hand allowance requires h 295 over the moving tank or h 307 over the highest part of the whole machine. Verify tab engagement, two-way shutoff, hose strain, tilt and stability with a full load. Independent sealed overflow capacity remains open.
- **Water budget.** An 82 × 94 clear section with R16 corners, height 163, MAX 151, MIN 8 and two Ø22 × 22 displacements gives about 1,060 mL drawable. Raising MIN to 12 gives 1,033 mL. Bottom radii, actual valves, tilt and residual water may reduce this. The illustrated fill line is indicative.

## Reproduction and evidence

The dimensional references are [OD-000](../../../chassis/OD-000_open_dedica_assembly.step) and the D12 donor placement at Open Dedica revision `cf4c49fb33109c960031a1ae4739a8ddfbbf87fb`. The [viewer mesh](../../../opendedica_v1_KARDAG/assembly/viewer-data.js) stores tessellated geometry in 0.01 mm increments. It provides a secondary comparison with the nominal STEP bounds in the tables. The numerical threshold in the comparison applies only to this file.

From this directory, run Python 3.12 and Blender 5.3.1 with the following commands. The first checks dimensions, calculated tank volumes, tray clearance, the three PNGs and donor projections. Standalone copies can supply the original viewer file as a positional argument to verify.py. The second checks evaluated geometry in memory without rendering. The last regenerates all three transparent 1080 pixel PNGs at an orthographic scale of 490 mm. It replaces the local PNGs and strips metadata that could include machine-specific paths.

    python -B verify.py
    blender --background --factory-startup --disable-autoexec -t 3 --python-exit-code 1 -P concept.py -- check
    blender --background --factory-startup --disable-autoexec -t 3 --python-exit-code 1 -P concept.py

For the next dry test, measure tray withdrawal at the right corner with actual guide play and a tilted tray. Record the closest distance to the spine, then check access to the controls while holding the donor grip.

Candidate finishes are satin champagne metal, plum enamel, stainless trim, a dark insulated grip and a bought clear vessel. Material grades, quantities and supplier costs are unquoted. The arm must still accommodate the actual hot line and carrier. No complete pump, power board, heater, earthing, steam or spill layout has been demonstrated. Preserve the donor protection system. Limit any trials to disconnected dry samples. Fabrication, powered use and certification remain open.

Adapted from Open Dedica and the KARDAG contributors under [CC BY 4.0](../../../LICENSE). This revision changes the support outline, control placement, service face, water cartridge, steam proxy and tray. [Reserved marks](../../../opendedica_v1_KARDAG/LICENSE.md) remain with their owners. No manufacturer endorsement. Refs #10, #57, #58.
