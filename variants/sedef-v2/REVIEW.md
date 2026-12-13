# Sedef 02 · Digital review

13 December 2026 · **Dry, disconnected review only.** No fabrication, powered trial, pressure test or certification has taken place.

## Reference and design changes

The source is [OD-000](../../chassis/OD-000_open_dedica_assembly.step) at [cf4c49f](https://github.com/mikbalarikan/open-dedica/commit/cf4c49fb33109c960031a1ae4739a8ddfbbf87fb). Its SHA-256 is pinned in [prepare.py](src/prepare.py). Distances are in millimetres. X points right, Y up and Z toward the operator. The counter is at Y −14. The head axis is parallel to Y through (0, 0, 32).

OD-G01, OD-G04 and OD-G10 keep their installed transforms. The narrower deck replaces OD-C01 and its hole pattern. It requires new supports. The nominal load path runs from the group to S13, across S12 and down S11 to S05. The cosmetic S01 shell carries no assigned group load. Contact in the model says nothing about joint strength. Fasteners, support joints, cap retention and key mechanisms are unresolved.

| Item | Proposed centre of bounding box (X, Y, Z) | Change from OD-000 |
| --- | --- | --- |
| OD-H01 pump | 0, 47, −84 | Translation |
| OD-H11 thermoblock | −18, 140, −92 | Translation |
| OD-H22 valve | 51, 122, −85 | Translation |
| OD-E01 power board | 0, 211, −44 | 90° rotation about Y and translation |
| OD-H24 flowmeter | −28, 219, −96 | Separate placement reference |

The NX 2206 AP214 translator skipped OD-H24. Load [its separate STEP](cad/OD-H24-reference.step) at the common origin to inspect the proposed location. The [independent check](checks/flowmeter.json) screened all 35 solids. The nearest surface was S02 at 4.235 mm. The master, film and GLB omit this reference. S17 follows the button centres in [OD-C09](../../chassis/src/OD-C09_front_panel/build_od_c09_front.py) after a quarter turn and translation. Its 19 mm caps and seats are custom. OD-E02 placement and actuation remain unproven.

## What was measured

| Check | Evidence |
| --- | --- |
| NX rebuild | [135 top-level features](checks/result.json), including 29 fully constrained sketches, three shells, 13 revolutions and one linear pattern. The reservoir wall changed from 2.5 to 2.8 mm and returned to its nominal volume. NX reimported 35 healthy solids. |
| Published STEP | [35 named valid solids](checks/review.json), 28 local and seven OD references. The largest relative volume difference versus NX was 0.003574%. The independent reader uses 0.000001 mm computational precision to rebuild surface curves. Acceptance limits remain 0.01 mm for optimal bounds and 0.01% for volume. These limits measure translation fidelity only. |
| Static interference | [595 pairs](checks/review.json), 540 separated by bounding boxes and 55 Boolean checks. No common volume exceeded 0.00001 mm³. The 22 reported contacts include the deck and feet stack, tray, post and bridge interfaces, group, liner and trim. The lid, keys and decorative rings still need attachments. |
| Portafilter | [Samples every 5°](checks/motion.json) from −55° to the installed 0° lock at constant height. No overlap at these poses. Locked clearance to S15 is 1.583 mm. The +5° and +10° overtravel probes intersect OD-G01 by 111.43 and 206.66 mm³ respectively. The animation stops at 0°. |
| Access | [Straight removal studies](checks/motion.json) screen a 145 mm tray pull along +Z and 255 mm lift along +Y for the tank. The combined service box measures 176.04 × 445 × 519.5 mm, excluding hands and flexible connections. |
| Render | [STEP tessellation](checks/tessellation.json) produced 686,367 triangles before Blender cleanup. OD-G10 and OD-H22 have open edges in their display meshes. Use the checked B-reps for measurement. No print meshes are released. |

The presentation separates parts for visibility. Its trajectories are illustrative. The service study does not test every intermediate angle, axial insertion, retention, hose motion, thermal distortion or tolerances.

## Before a physical trial

Keep the [project safety review](../../docs/SOURCING_GUIDE.md) open. Water containment, spill capacity, pressure boundaries, wiring, separation of wet and electrical spaces, grounding, heat clearances and protective devices require independent design work. No steam circuit is included. The control symbols illustrate a possible interface.

For the next **unpowered** review, measure a loose OD-G10 against OD-G01 and OD-G04 on a supported bench fixture. Record the entry and stop angles, closest distance to the proposed S15 trim and minimum spout height through the turn. Reject the trim if it contacts the handle or prevents the original lock. Check the proposed tray pull and reservoir lift with inert samples, including hand clearance. Record actual mismatches before freezing the cover or mount design.

This is an independent variant. The external OGUZ Atölye playbook and job-state tool were unavailable to the public lookup. No Atölye job-state checks were run or existing OD job state changed.
