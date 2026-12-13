# Eli Belinde · disconnected review

**13 December 2026 · CAD review only · fabrication and operating release withheld.** All dimensions in mm. [Current model](cad/assembly/Eli_Belinde_routed.step) · [Full inventory](bom/routed.csv) · [Review by part](manufacturing/review_routed.csv) · [Design changes](DESIGN_DECISIONS.md) · [Rebuild](cad/native/README.md).

## Evidence by configuration

| File | Occurrences | Use |
|---|---:|---|
| [Master](cad/assembly/Eli_Belinde_master.step) | 139 | Original skin, controls and reference placement. [Earlier interface notes](engineering/interfaces.csv) and [first independent review](validation/INDEPENDENT_REVIEW.md) apply to this family. |
| [Service](cad/assembly/Eli_Belinde_service.step) | 234 | Mechanical reference including supports, isolation parts, riveted thread carrier and the revised side apertures. [Hardware and mounting sequence](engineering/SERVICE.md). |
| [Routed](cad/assembly/Eli_Belinde_routed.step) | 256 | Three service panels with material removed, plus 15 swept line volumes and seven boots. [Flow and wiring evidence](engineering/ROUTING.md). |

The three assemblies are alternatives. The [source register](engineering/provenance.csv) pins the donor geometry. The separate comparison STEP files are not installed simultaneously. No additional bodies from the renders were used to close a CAD gap. The [230-body iteration](validation/iteration_230.csv) in the film predates the final hidden support and inlet adjustments. The routed STEP takes precedence over all illustrations.

## Public exchange revision

F06-20 is a one-piece [C14 clearance study](cad/native/inlet.py) in the six affected STEP files. It preserves the panel cutout, 40 mm pitch, fastener axes, depth and outside limits. Contact blades indicate occupied space only. The original dry reference was examined locally. The [revision table](validation/exchange_revision.csv) compares the new STEP exports against the original gauge for F06-20 and the previous export for every unchanged occurrence. It records six independent readbacks. The historical checks below describe the preceding mechanical fit study. The [current assembly](cad/assembly/Eli_Belinde_routed.step), inlet checks and file hashes take precedence for the new configuration.

## Export and static checks

* Reimported the [mechanical STEP](validation/service_sha256.txt) and [routed STEP](validation/routed_sha256.txt). The [mechanical](validation/service_translation.csv) and [routed](validation/routed_readback.csv) checks compare identifiers, validity, solid count, transformed extents and volume. All 256 routed occurrences reopened with one valid solid each. The largest bound difference was below 0.000001 mm and the largest relative volume error below 0.000000001. The test limits were 0.01 mm and 0.0001 relative. These measure translation fidelity only.
* Of 27,261 mechanical pairs, bounding boxes within 2 mm led to [651 close-pair records](validation/service_static.csv). Of those, [481 changed pairs](validation/service_changed.csv) were retested. The other 170 retained their earlier checks. No common volume exceeded 0.00001 mm³. Bearing contacts, thread surrogates, guides and the nominally uncompressed supports can have zero distance. The closest non-contact heater pin is about **0.050 mm** from H11. Stop for physical measurement before choosing a fastener.
* Cutting the boot holes only removes material. The [boot checks](validation/boot_gaps.csv) show no overlapping volume at the seats. [Line screening](validation/route_gaps.csv) uses conservative centreline distances and radii. [Cross-system checks](validation/separation.csv) include all pairs between different line modules and selected adjacent components. The smallest cold/hot water to instrument-bundle bound is 11.50, steam reserve to instruments 11.23 and instrument to power bundle 7.72. Neither this geometry nor a nominal polymer wall certifies electrical or thermal separation.
* Both lower apertures were tested against the liner solids by [section and Boolean coverage](cad/native/fit_tests.py). Uncovered area was zero on both sides at the nominal window profile. The grid and pan swept volumes have 3 and 6 clearance to the revised liners respectively. [Before](presentation/initial_left.png) · [After](media/renders/left.png) · [Close view](media/renders/lower.png).

## Motion and access

| Test | CAD result | Exclusions |
|---|---|---|
| [Portafilter](validation/service_lock.csv) | 8 insertion levels starting at −35, 17 rotation samples from −62.24° to 0 at +0.45 lift, 3 seating levels. No volume conflict. Contact with G01 at seat. | Rigid sample. Check gasket squeeze, stop, lock torque, hand clearance, real lugs and intermediate angles. |
| [Wand](validation/service_swing.csv) | 16 positions, −25° to +50° in 5° steps. No volume conflict in the sampled shaft motion. | Split journal halves travel with the shaft and are excluded from the shaft comparison. The cylindrical fit allows 0.20 radial play. Verify capture, hose flex, pitcher clearance and heat. |
| [Withdrawal](validation/service_withdraw.csv) | 70 nearby records for conservative swept boxes. Tray 160 forward, tank 265 up, crown 90 up and rear group 120 back. No positive intersection in the mechanical model. | Assumes specified screw removal. Rear group includes the inlet and cannot be treated as a free withdrawal with a connected harness. |
| [Hatch](validation/service_hatch.csv) | 33 rigid poses, tip 12°, lift 10 and withdraw 80. No positive intersection after removing both R09 upper screws. | Verify the two lower welded hooks and actual hand purchase. |
| [Motions against the 22 line and boot bodies](validation/route_motion.csv) | No overlap at the same portafilter, wand, hatch, tray, roof and tank tests. Bounds to fixed line gauges include ≥3.49 at the tank, ≥10.99 at the tray and ≥3.74 at the wand. | [Method](cad/native/route_motion.py) uses box lower bounds beyond 3 and distance within 3. The insertion entry computed from two equivalent STEP bounds occurs twice within rounding. No full rear withdrawal with lines. No connected hose or cable flex. |
| [Driver](validation/service_tools.csv) | 46 of 78 axial Ø6 × 80 gauges clear in the closed model. 32 encounter another part. [Short tooling](validation/short_tools.csv) clears five of six selected cases. | F03-49 still meets F01-09. Assemble before the second cheek and anchor. Validate actual tools and fingers on a staged fixture. |

## What still blocks fabrication

1. **Confirm donor interfaces.** Verify the heater pin and thread lands first. Measure all support surfaces, standoff lengths, pump compression, upper board bearing, hook overlap, switch stroke, shaft coupling, tank seal, collar capture and ferrule retention. Measure with components at both ends of their observed variation. [DFM and tolerance examples](manufacturing/DFM.md) cover machining, forming and assembly. DXFs are inspection profiles.
2. **Resolve the routing interfaces.** Preserve the OEM control path. Obtain the exact board revision, connector identification and authoritative pin map. Measure all hose ends, H23, tube fittings, bend limits, strain relief, clips and slack. Keep the two phase-two passages inactive. Select actual boots and verify cable abrasion, wet-to-dry separation and hot clearance with representative samples.
3. **Address stability before use.** The dry mechanical mass proxy is 14.464 kg. A lateral 60 N sensitivity load at 190 mm gives a negative moment margin even with nominal masses. The [balance, bridge and vibration studies](analysis/fea/README.md) use simplified assumptions. Check support reactions, overturning and sliding in a restrained fixture, then revise foot spacing or base geometry. No finite-element solution was run.
4. **Validate separately.** [Thermal and spill screening](analysis/cfd/README.md) uses arithmetic only. No CFD, hot-surface, electrical, protection, food-contact, leak, pressure, durability, fault, strain, drop or physical fit test was performed. The separate source review covered an earlier configuration. Later changes still require independent engineering review and physical qualification. No machine operation or production is approved.
