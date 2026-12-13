# Sedef 02 · NX modelling plan

Class A exterior and class C packaging study in one millimetre master. OD-000 fixes X right, Y up and Z front. The group turns on Y through (0, 0, 32). The counter sits at Y −14. Set case_w 168, nose_r 35, skin_t 2.4, crown_y 245, throat_r 26, tank_t 2.5, key_d 19 and grille_n 13. Work from the moulded tray and turned bush examples in nx-modeling-strategy §8. The master contains separate solids to preserve assembly motion and colour.

1. Extrude a centred constrained XZ sketch. Round nose and rear independently. Remove the cup bay, blend the throat and rim, shell through top and bottom. Bore the head window and drill controls. See nx-curves-and-sketches §3–4 and nx-solid-features §2–3. Check wall volume, opening and control centres.
2. Extrude and blend plinth, deck, rear support, return arms and drilled crosshead. Extrude the splash panel, crown gasket and lid with edge breaks. See nx-solid-features §3. Check bounds, top clearance and fit of OD-G01.
3. Draft and shell the collector, cut one grille slot with rounded ends, then linear Pattern Feature. Extrude and shell the reservoir, add a separate cover. See nx-patterns-and-body-ops §4–5. Check the repeated cut volume and edit the tank wall and return it to nominal.
4. Revolve constrained radial profiles for group trim, button bezels, keys, lens and feet. See nx-solid-features §3. Check radii by volume and all sketches for zero DOF.
5. Bring in OD-000 donor solids at the published group datum and repack the back bay. See nx-assemblies §3,5 and nx-journal-core §5. Check donor correspondence and volume, feature census, body health, AP214 export, tessellation per solid from STEP and independent readback with pairwise common volumes.

Budget ~120 visible features across the multibody master. This is a dry industrial design study. Manufacturing details, seals, power and pressure systems remain open.

Required features: SKETCH, EXTRUDE, BLEND, SHELL, HOLE PACKAGE, DRAFT, Pattern Feature, SWP104, MOVE_OBJECT, BREP

NX 2206 records the thirteen revolved profiles as SWP104. Block and Cylinder serve only as subtractive tools.
