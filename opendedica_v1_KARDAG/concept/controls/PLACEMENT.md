# B · Right-side E02 placement study
12 December 2026 · Stage 1 · Machine coordinates in mm · Study only

**The rotated board fits the proposed dry-side rectangle. It intersects the original OD-C13 panel.** The owner authorised a relocation study. The reference assembly still has its original front-left E02 and its open zoning failure. No mounting change, cutout, splash protection or production CAD has been released.

## Candidate pose

Use [screen.py](screen.py) with the project environment to reproduce [placement.json](placement.json). From this directory run python -B screen.py. The script reads the hash-checked [Stage 0 STEP](../../skeleton/skeleton.step), uses the project's XCAF reader in skeleton/verify/check.py and moves imported shapes only in memory. It extracts the transferred hole, boss, relief and fixing cylinders from CAD faces and checks the transformed gauges. Source dimensions come from [SKELETON.md](../../skeleton/SKELETON.md), [B engineering study](../ROUTE_ENGINEERING.md), pinned chassis/src/OD-C09_front_panel/build_od_c09_front.py and chassis/reports/OD-C09_front_panel/00_Spec/DESIGN_SPEC.md, with the adjacent RV01 review.

Rotate the placed OD-E02 by +90° about machine Y. Match the cap maximum to x 132, centre the board in the study rectangle and use the same transform on the local C09 button details only. The resulting coordinates are X′ = Z + 33.435264, Y′ = Y + 12.265750, Z′ = −X − 155.349650. When seen from the right, +Z is left and +Y is up. Decimal places support reproduction on scan CAD. Hardware tolerance remains unconfirmed.

| Direction | Proposed band | E02 remeasured | Remaining at low / high ends |
|---|---:|---:|---:|
| X | 70…132 | 83.834187…132 | 13.834187 / 0 |
| Y | 110…195 | 114.105750…190.894250 | 4.105750 / 4.105750 |
| Z | −99…−35 | −93.823250…−40.176750 | 5.176750 / 5.176750 |

The original electrical guide ends at the old x 120 skin. Route B extends the dry-side envelope by 12 to x 132. All E02 geometry lies beyond x 70 and within the bulkhead's Y and Z span. The x 132 cap has zero outward allowance to that nominal envelope. Confirm manufacturing stack-up and room for finger access.

## Interface transfer

TC-C13 needs a local **3 mm wall from x 127.435264 to 130.435264**, normal +X. Set this face 1.564736 inboard of the portal's maximum width. Extending the wall to x 132 would obscure the outer caps. All three Ø15 apertures fit the YZ rectangle with at least 8.192 edge margin. Signed projection is relative to the local wall. The depth margin uses C09 REQ-04, at least 0.5 proud on B2 and no more than 2 recessed on B1 and B3.

| Function | Centre Y | Centre Z | Cap max X | Signed projection | Depth margin |
|---|---:|---:|---:|---:|---:|
| B1 single | 178.77925 | −61.10185 | 128.767850 | −1.667414 | 0.332586 |
| B2 double | 152.16715 | −56.35885 | 132.000000 | +1.564736 | 1.064736 |
| B3 steam | 125.69205 | −61.58445 | 128.780181 | −1.655083 | 0.344917 |

| Boss | Bore Y, Z | Board hole Ø | Collar relief axis Y, Z | Relief radius |
|---|---|---:|---|---:|
| Upper | 165.50065, −64.29415 | 3.5376 | 178.77885, −61.17765 | 8.5898 |
| Lower | 139.51725, −64.35095 | 3.4412 | 125.80895, −61.61875 | 8.6907 |

Both Ø11 boss blanks span x 118.920264…127.435264. Ø4 blind bores run from the inner ends along +X to x 124.920264. Preserve collar reliefs through x 122.392164. Both mounting offsets read 0.000000 against the C09 E-05 limit of 0.10. The original local interface was reviewed with 0.5 relief clearance and 1.136 board-to-wall clearance excluding bosses. Preserve the original relief axes, which differ from the cap-hole centres. Confirm these clearances, press travel, coaxiality, insert walls and access on the redesigned panel.

## Separation and service

The JSON records axis-aligned box gaps to every other OD leaf and every KO gauge for the board and candidate wall patch. A positive box gap bounds the true separation from below. Selected OpenCascade surface distances are also reported. The scan-derived E02, G10 and H11 prevent trusted common-volume claims.

| Against E02 | Box lower bound | Surface distance or qualification |
|---|---:|---|
| OD-C13 original panel | 0 | 0.000, incompatible. The x 117…120 wall cuts across the proposed board space. |
| OD-C02 bulkhead | 12.834 | 16.834, closest retained box |
| OD-C01 plate / OD-C10 lid | 114.106 / 19.606 | 114.106 / 25.413 |
| OD-C08 / OD-E01 | 22.106 / 30.254 | 31.444 / 41.044 |
| OD-H11 thermoblock | 40.995 | 56.188, with 30.995 to KO_HEAT |
| KO_DRIVER_C16_5 | 21.177 | Closest tool gauge, at x 104.5 and z −15 |
| KO_STEAM | 100.177 | 100.503 to uncut Ø32 reserve |
| KO_SLIDE / KO_REMOVAL | 69.647 / 64.530 | Tray and portafilter extraction boxes |
| E03–05 reserve | 11.177 | 6 between full study rectangles. Switch band y 155…205 and z −185…−105 assumed across x 70…132. |

Locked G10 box clearance is 37.152. KO_SWING bounds five-degree samples with gap 36.403. The maximum radial bound about (x,z) = (0,32) is 176.058. A point moves at most 2 × 176.058 × sin(1.25°) = 7.6814 to the nearest sample across −55°…+10°. This gives at least 28.722 clearance over the entire angular range against E02, above the inherited 2 mm target. It excludes the user's hand, hoses, wiring, wear outside that range and any new structure.

## Required before release

1. Replace OD-C13 locally with TC-C13, preserving the three side driver paths, lip and lid seat. Retire the left button openings and bosses on TC-C09 while keeping the brew window and steam reserve. Verify all new seams, ribs and supports. The wall-patch screen covers only the stated rectangle.
2. Evaluate board attachment while the side panel is off. The transferred two M3×18 screws approach from inside toward +X. Check connector orientation, cable bend and strain relief, disconnect access and full side-panel withdrawal. No screw, wiring or hand envelope is modelled.
3. Verify splash height and migration at all three apertures, with spill and leak tests including cleaning and tank handling. The zoning screen proves location only. Confirm enclosure flammability, switch ratings, insulation, electrical clearances, touch temperatures, material and service life using the [safety register](../../system/SAFETY.md). Do not energise the study.
4. Measure the donor board and E03–05. Independently verify the complete part input and regenerated assembly before accepting any changed interface. The switch reserve contains no proven switch bodies or operating space.
