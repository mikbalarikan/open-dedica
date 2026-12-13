# Mechanical installation revision

This document supersedes the support and closure study in the 139-body package. See [service assembly](../cad/assembly/Eli_Belinde_service.step) for the 234 occurrences before line studies and [routed assembly](../cad/assembly/Eli_Belinde_routed.step) for the complete dry configuration. [Review every occurrence](../manufacturing/review_all.csv) before requesting fabrication.

## Front and side changes

The former low opening exposed the tray screw and a vertical step between sheet and air. The new lower window spans Z60 to 126, R9. The liner apron runs forward to Y44 at Z52. It follows the sloping limb and ends behind the frame. The [withdrawal test](../validation/service_withdraw.csv) gives 3 mm to the grid and 6 mm to the pan across a 160 mm forward slide. The profile changes are mirrored. Keep all F01-01 and liner sections with the **service_section** suffix together. Do not combine an earlier side DXF with a revised liner.

[Previous side](../presentation/initial_left.png) · [Current side](../media/renders/left.png) · [Detail](../media/renders/lower.png)

[Current five-piece hatch STEP](Hatch.step) · [Hook gaps after reimport](../validation/hatch_hooks.csv) · [Back of the removable door](../media/renders/hooks.png) · [Hook and rebated edge](../media/renders/toe.png) · [Open hatch](../media/renders/hatch.png)

## Hardware and restraint

| Module | Revision | Hold before physical release |
|---|---|---|
| M01 and M02 | Original group, ferrule, bridge and anchor pattern retained. Add underside and bridge bores for the new racks. | Verify bridge net section, blind depth and actual group attachment in the loaded direction. Ferrule still needs a qualified retainer. |
| M03 pump | Two forked saddles bolted through the base and four short toes over 2 mm elastomer pads. Lower cradle liners register on the Ø47.3 scan. | Zero compression at nominal contact. Establish pad load, axial restraint, lateral stop clearance and free connector motion. |
| M03 heater | Two standoffs on a 3 mm spine with two feet. Small proof pins fit the imported holes. One M3 gauge conflicted, so an M2.5 gauge is shown at that station. | Minimum clearance near the smaller pin is about 0.05. Neither thread size nor engagement is verified. Do not modify or tap the donor. Obtain actual retention data and protect H16 and H18. |
| M03 rack | H24 shelf at Z102 with pad and yoke. H22 supported below both ears, clamped from above. H21 lower seat at Z207.963 with an open-sided keeper. Upper shoulder gap about 0.36. | Gauge valve rotation, available axial float, hose tails and removal around the other shelves. Verify all thin thread lands or fit qualified inserts. |
| M04 | Two narrower threaded post gauges secure the dock supports from beneath. The grip trim now bears on the opening. | W03 actual restraint and valve travel, watertight W01 replacement, handle strength and spill protection remain open. |
| M05 | S01 flange held between window and two retaining plates on bolted foot. The S02 tapered shaft carries a split journal, moving as one body inside the collar. | The journal has 0.20 nominal radial play and about 0.10 end play at its internal shoulder. Verify collar attachment, axial capture, seals, flow and dial drive key. |
| M06 power | H1 and H2 receive two M3 × 14 insulating screw envelopes, two nuts and 5.938 standoffs. Rear carrier has four fasteners, two posts and two compliant upper board contacts. The floor sits on four supports with tie studs. | H5 and H6 remain unused. Verify contact lands, no component or solder loading, polymer creep, fastener availability and creepage. Loose nuts require a retaining feature or controlled access before fitting the wall. |
| M06 front | Two existing channels through the E02 body carry M3 × 45 polymer gauges, Ø8 insulating washers and Ø8.8 × 23 supports to an insulating yoke. The floor bolts to the bridge. | Verify that the two channels may carry mechanical load. Confirm insert or tap pull-out in the yoke, bearing pressure, actuator travel and roof retention. |
| M07 | Three compliant pads follow the actual tilted plunger faces and contact the key pockets. | The boolean end face describes a fit target. Trial-trim or mould from measured surfaces. No retention, force, return, eccentric stroke or adhesive life test. |
| M08 | Pan and grid withdraw without moving the liners. | Qualify seams, cleaning, wear and lift purchase. |
| M09 | [R09 carrier](RIVNUT.md) adopted for this digital study. The two rebated lower hooks now have R1.8 toes and 0.45 lead-ins. Rear posts reach the deck. Separate liner returns back the splash panel. | Weld distortion, return strength, carrier spin resistance, bonded seams and service cycles require coupons. R09-40/41 retain assumed upset volumes. |
| M10 | Feet retained. Two conflicting underside heads moved into counterbores before fitting the rear feet. | Inspect remaining stock below threads and stud capture. Stability sensitivity remains open. |

F06-34/35 and F06-57/58 are headless, double-ended stud gauges. The review matrix flags them for retention because the smooth gauges have 0.05 radial clearance in the simulated tapped sections and 0.20 in the shelf. Nominal axial overlap with the posts is 8 and 7 for each shelf tie, 7 and 8 for each service stud. No helical thread or bond is modelled. Define engagement and assembly order on a sectioned sample before relying on these joints.

The electrical panel is a physical separation concept. No conductor is terminated and no protective earth, dielectric, grounding, thermal, ingress, fault or pressure behaviour has been validated. No change to an original operating appliance is authorised.

## Dry sequence and access

1. Build the support skeleton in a fixture. Install studs, deck bolts, dock supports and upright bases before the feet. Leave the second cheek and both isolating walls accessible.
2. Install the group and lock the bridge fasteners from above. Mount the valve foot before the valve. Fit the control floor before the E02 cassette. Fit the two front screws and valve flange screws before the wrap and dial.
3. Preassemble H11 and both spacer pins before closing the rear partition. Fasten the rail from the base. The rear rack foot uses an underside screw. Assemble lower to upper, with a compact drive at H24 and H22 before fitting the upper valve. Check tie-in lengths on a dry mock-up.
4. Fit the E01 carrier on its uprights off the machine. The screws facing the wet partition must be inserted before the modules come together. Present the board, fit both lower fasteners, inspect the two bump stops and isolate the carrier. Fit the grommets and dry line samples before the panels. Do not attach power.
5. Fit rails, liner returns and shell. Trial-fit the rear panel, hook the door under the stationary opening and seat its upper screws. Fit tray, empty tank and feet. Inspect for fouling at every stage.
6. To inspect E01 on a dry sample, remove only the two upper M3 hatch screws. Tip the top toward the rear by 12°, lift 10 and draw back 80. The two hooks leave with the cover. To extract the whole frame disconnect and remove all interfering mock harnesses first. Removal of a wired inlet is outside the test.

[Driver table](../validation/service_tools.csv) records access in the fully closed model, including deliberate obstructions. Each row is an 80 mm axial Ø6 cylinder. A short-shaft study at the rack and inlet is independent of ratchet or finger clearance. A blocked driver in a closed assembly is a sequencing constraint. It does not establish that a complete tool can operate after opening.
