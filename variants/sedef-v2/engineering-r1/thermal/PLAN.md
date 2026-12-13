# Sedef 02 · wet-side supports

Class C concept, new native parts in the common machine frame. Millimetres. X right, Y up, Z forward. The upper deck face at Y 1.5 carries both feet. The independent supports retain the OD-H11 and OD-H01 locations in Sedef. This is a dry packaging review. No production or powered release.

## References

The OD-C04 axes from chassis/src/OD-C04_thermoblock_mount/build_od_c04_mount.py translate by (−17.784423, 140.063502, −117.395). S1 and S2 face the rear. Their seat planes are Z −117.395 and −89.795. OD-C03 provides saddle bands at local Z −3…3 and 25…31. OD-H01 local axes become +Z, −Y, +X. The pump shaft starts at (5.475, 43.175, −83.825). The measured coil offset (−0.2,+0.1) in step/reports/OD-H01_ulka_ep5_pump/params.json puts its axis at (X,43.075,−84.025). The matched 47.3 mm seat is nominal. Physical coil size, elastomer preload, screw threads, fitting access, mount loads, protection and thermal clearances remain unverified.

## Build and checks

1. T01, formed-equivalent 3 mm stainless support. Extrude constrained XY web and XZ foot, join and blend the heel, cut two rounded access windows. Drill three Ø3.4 foot holes on Z −121.5 and two Ø4 rear holes. Verify positive foot addition and each cut by volume. Eight to fourteen features plus sketches.
2. T02–T05, revolved Ø7/4 metal sleeves with 10.10 and 37.70 axial lengths and simplified screw envelopes at the original S1 and S2 axes. Check concentricity to the source and the locked front face Z −127.495. OD-F16 threads are not established. The 2.5 mm S1 and 3 mm S2 envelopes are fit gauges only. S1 has an asymmetric throat. The valve shelf uses two Ø3.4 holes at X −55 and −20, Y 169.5.
3. T06, milled cradle. Extrude the 52 mm base, add two 6 mm saddle ribs on 28 mm pitch and paired clamp towers, bore concentric seats, drill deck and clamp holes. T07 and T08 are moulded elastomer segments, revolved then clipped clear of the frame rails. T09 upper yoke has a concentric barrel relief and two counterbores. T10 and T11 close it on the towers. Check rib and seat volumes before and after each cut. About 15 features in the cradle and 4–8 per other component.
4. Inspect constrained sketch status, feature health, final boundaries, pairwise distances and common volumes. Check a reversible access-window height edit. Confirm H11 to support gap excluding dedicated metal interfaces, pump contact to elastomer and clamping alignment. The OD-C03 printed cradle and OD-H02 full sleeve are replaced. Do not infer spring response, life or heating performance.
