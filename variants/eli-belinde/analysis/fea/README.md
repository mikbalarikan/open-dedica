# Hand checks with traceable assumptions

No finite-element model was solved. The following are analytical sensitivity calculations for dry geometry. No stresses from a coloured plot are claimed.

## Mass and balance

[Current cases](../service_tip.csv) use the volume centroid of each occurrence. [Current BOM](../../bom/service_occurrences.csv) gives its mass assumption. Donor masses are estimates applied at the outer-solid centroid. Several stand-ins represent plastic parts or mixed assemblies. The calculation excludes wiring, hoses, water inside lines, adhesive, joint preload, the cup and a cable. The 900 g case is a sensitivity mass at (−51,201,150), not a fill rating.

At nominal scale the empty, locked assembly is approximately 14.464 kg with local centre (6.68,79.89,147.47). Support was conservatively reduced to a rectangle between pad centres. For a horizontal force at 190 height, use margin in N mm = 9.81 × kg × perpendicular distance to edge − 190 × force. At 40 N the minimum of the four nominal margins is +3371.6 N mm. At 60 N it becomes −428.4 N mm on the right. The nominal limiting force is approximately 57.7 N. Sliding, elastic rocking and force at handle extension require separate tests. The 20, 40 and 60 N values are study inputs only.

Donor mass factors 0.7, 1.0 and 1.3, handle in/out, water 0/900 g and four force directions give 144 cases. Do not rely on water ballast. [Support sensitivity](../support.csv) tests how far an ideal reaction must shift to recover positive static moment. At the least favourable mass setting the right margin is +2713.3 N mm at 40 N and −1086.7 N mm at 60 N. Even a hypothetical 9 mm outward reaction shift recovers only +117.9 N mm at 60 N. The contact pad has finite width. Its effective loaded radius is unknown. Verify on actual pads with a force gauge, load cells and a restraint that prevents a fall. Reassess footprint and mass after all missing items are weighed.

## Group path

Handle → housing → four bolts → 12 bridge → paired end fasteners → cheeks → deck → pads. The skin carries no assigned group load. [Beam study](../beam.csv) idealises two straight 22 wide by 12 deep ligaments, simply supported on a 200 span with a centre load. E = 69,000 N/mm² assumed. I = 6336 mm⁴, deflection = FL³/(48EI), peak stress = FL × 6/(4I). At 250 N, sag is 0.0953 mm and bending stress 11.84 MPa. The applied 100–500 N range is a trial envelope. It does not derive from pump pressure or establish an allowable load. Corner tabs, bolt slip, gasket compression, handle torque and local stresses are omitted. Obtain reaction loads and joint stiffness from an instrumented disconnected fixture before contact FEA and convergence testing.

## Isolation

[Transmissibility](../isolation.csv) uses one mass of 0.44 kg and equivalent pair stiffness of 2, 5, 10 or 30 N/mm, assumed damping ratio 0.15 and 50 Hz excitation. With r = excitation / natural frequency, T² = (1 + (2ζr)²) / ((1 − r²)² + (2ζr)²). A pair at 5 N/mm gives T ≈ 0.173 and static sag ≈ 0.86. At 30 N/mm T ≈ 1.85, an amplification. Test dynamic stiffness at actual precompression. The four new toe pads add parallel stiffness. The hard-limit geometry has no prescribed preload. Check for short-circuiting the suspension through fasteners, hoses and wiring.
