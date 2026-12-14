[![Open Dedica • KUMPAS and an illustrated espresso machine with a side reservoir](docs/img/kumpas-dedica.svg)](variants/open-dedica-v2/README.md "Explore the three V2 layouts")

# Open Dedica — open-source DIY espresso machine

Open Dedica is an open hardware project for DIY espresso machines built around De'Longhi Dedica EC685 components. The [donor CAD library](step/) and [printed chassis](chassis/) provide a reference for builders exploring different enclosures.

[V2 gallery](#open-dedica-v2-gallery) · [Compare DIY designs](variants/README.md) · [Find an open task](https://github.com/mikbalarikan/open-dedica/issues) · [Contribute](CONTRIBUTING.md) · [Agent guide](AGENTS.md)

![Real part → 3D scan → open STEP](docs/img/scan_to_step_showcase.png)

> ⚠️ **Safety:** this machine runs on mains voltage (230 V / 120 V), heats water to ~125 °C and pressurizes it to 15 bar. Keep the wet side separated from the electric side, keep the 192 °C thermal cutoff (TCO) in circuit, test behind an RCD/GFCI, and never print load-bearing or heat-adjacent parts in PLA.

## Open Dedica V2 gallery

Three compact layouts share the EC685 brew group. Select a render to enlarge it or an animation to open the 10-second 4K film with sound.

| B1 · Narrow spine | A2 · Twin | A3 · Elbow |
|:---:|:---:|:---:|
| [![Green B1 with a removable side reservoir](variants/open-dedica-v2/nx/B1/hero.png)](variants/open-dedica-v2/nx/B1/hero.png) | [![Red A2 with a round tank beside the low bridge](variants/open-dedica-v2/nx/A2/hero.png)](variants/open-dedica-v2/nx/A2/hero.png) | [![Plum A3 with the controls on the right column](variants/open-dedica-v2/nx/A3/hero.png)](variants/open-dedica-v2/nx/A3/hero.png) |
| 188 × 356 × 279.74 mm | 238 × 352 × 280 mm | 232 × 365 × 272 mm |
| [![B1 assembly sequence](variants/open-dedica-v2/media/B1/assembly.gif)](variants/open-dedica-v2/media/B1/Open-Dedica-B1.mp4) | [![A2 assembly sequence](variants/open-dedica-v2/media/A2/assembly.gif)](variants/open-dedica-v2/media/A2/Open-Dedica-A2.mp4) | [![A3 assembly sequence](variants/open-dedica-v2/media/A3/assembly.gif)](variants/open-dedica-v2/media/A3/Open-Dedica-A3.mp4) |
| [4K film](variants/open-dedica-v2/media/B1/Open-Dedica-B1.mp4) · [Blender](variants/open-dedica-v2/media/B1/Open-Dedica-B1.blend) · [STEP](variants/open-dedica-v2/nx/B1/B1_MASTER.step) | [4K film](variants/open-dedica-v2/media/A2/Open-Dedica-A2.mp4) · [Blender](variants/open-dedica-v2/media/A2/Open-Dedica-A2.blend) · [STEP](variants/open-dedica-v2/nx/A2/A2_MASTER.step) | [4K film](variants/open-dedica-v2/media/A3/Open-Dedica-A3.mp4) · [Blender](variants/open-dedica-v2/media/A3/Open-Dedica-A3.blend) · [STEP](variants/open-dedica-v2/nx/A3/A3_MASTER.step) |
| [Exploded view](variants/open-dedica-v2/nx/B1/exploded.png) · [Parts](variants/open-dedica-v2/nx/B1/parts.csv) | [Exploded view](variants/open-dedica-v2/nx/A2/exploded.png) · [Parts](variants/open-dedica-v2/nx/A2/parts.csv) | [Exploded view](variants/open-dedica-v2/nx/A3/exploded.png) · [Parts](variants/open-dedica-v2/nx/A3/parts.csv) |

Dimensions are width × depth × height with the portafilter removed and the steam wand parked. **Dry, unpowered studies only.** Physical fit and safety tests remain open.

[Compare the three layouts](variants/open-dedica-v2/README.md) · [NX assemblies and clearances](variants/open-dedica-v2/nx/README.md) · [Films and motion checks](variants/open-dedica-v2/media/README.md)

## Open Dedica v2 · Sedef 02

[Sedef 02](variants/sedef-v2/) fits the original brew group into a warm ivory shell on a **168 × 300 mm** base. Its removable tray leaves 112.8 mm under the locked portafilter. This is a dry, unpowered design study.

| Assembled view | Assembly film · 6 s |
|---|---|
| [![Sedef 02 in ivory and walnut](variants/sedef-v2/media/hero.png)](variants/sedef-v2/media/hero.png) | [![Sedef 02 exploded assembly](variants/sedef-v2/media/assembly.gif)](variants/sedef-v2/media/Sedef-02.mp4) |

[1080p film with sound](variants/sedef-v2/media/Sedef-02.mp4) · [Blender scene](variants/sedef-v2/media/Sedef-02.blend) · [Animated GLB](variants/sedef-v2/media/Sedef-02.glb) · [STEP](variants/sedef-v2/cad/Sedef-02.step) · [Geometry and motion checks](variants/sedef-v2/REVIEW.md)

## XOOL Coffee · XC-01

[XOOL Coffee · XC-01](variants/xool-coffee/) packages the genuine EC685 internals inside a **176 × 318 × 296 mm** XOOL Orange (`#FF7900`) monolithic C-spine exoskeleton with an independent load-bearing frame, an elevated wet/dry dielectric bulkhead and 3D extruded vector branding. Its removable tray leaves 104.3 mm under the locked portafilter. This is a dry, unpowered design study.

| Assembled view | Launch & exploded film · 16.5 s |
|---|---|
| [![XOOL Coffee XC-01 in XOOL Orange and Satin Graphite](variants/xool-coffee/media/hero.png)](variants/xool-coffee/media/hero.png) | [![XOOL Coffee XC-01 launch and exploded animation](variants/xool-coffee/media/XOOL-Coffee-XC01-Preview.gif)](variants/xool-coffee/media/XOOL-Coffee-XC01-Launch.mp4) |

[1080p film with sound](variants/xool-coffee/media/XOOL-Coffee-XC01-Launch.mp4) · [STEP](variants/xool-coffee/cad/XOOL-Coffee-XC01.step) · [Fusion 360 source](variants/xool-coffee/src/build_xool_coffee.py) · [BOM](variants/xool-coffee/bom.csv) · [Geometry & safety review](variants/xool-coffee/REVIEW.md)

## Eli Belinde

[Eli Belinde](variants/eli-belinde/) supports the EC685 brew group on two machined aluminium side plates behind a brushed stainless steel shell. The rear service hatch lifts off two hooks after you remove two screws. The locked portafilter leaves **110.3 mm** above the drip tray. This is a dry, unpowered design study.

| Assembled view | Mechanical assembly film · 10 s |
|---|---|
| [<img src="variants/eli-belinde/media/renders/hero.png" alt="Eli Belinde with graphite side plates and a brushed steel front" width="302">](variants/eli-belinde/media/renders/hero.png) | [![Eli Belinde frame, internal components and shell coming together](variants/eli-belinde/media/animation/assembly.gif)](variants/eli-belinde/media/animation/Eli_Belinde.mp4) |

[720p film](variants/eli-belinde/media/animation/Eli_Belinde.mp4) · [256-body STEP](variants/eli-belinde/cad/assembly/Eli_Belinde_routed.step) · [build123d source](variants/eli-belinde/cad/native/) · [Blender scene](variants/eli-belinde/media/blender/Routed.blend) · [BOM](variants/eli-belinde/bom/routed.csv) · [Fit and safety review](variants/eli-belinde/REVIEW.md)

## KARDAG Espresso · White 01

[Open Dedica v1 · KARDAG](opendedica_v1_KARDAG/) pairs a compact white enclosure with a removable rear tank and a front-access spill drawer. The body measures **256 × 450 × 283 mm** before the portafilter.

| Assembled view | Exploded assembly · 16 s |
|---|---|
| [![White KARDAG Espresso](opendedica_v1_KARDAG/delivery/hero.png)](opendedica_v1_KARDAG/delivery/hero.png) | [![KARDAG assembly animation](opendedica_v1_KARDAG/animation/assembly.gif)](opendedica_v1_KARDAG/animation/KARDAG-D12-Assembly.mp4) |

[1080p film](opendedica_v1_KARDAG/animation/KARDAG-D12-Assembly.mp4) · [Silent film](opendedica_v1_KARDAG/animation/KARDAG-D12-Assembly-Silent.mp4) · [Internal view](opendedica_v1_KARDAG/delivery/inside.png) · [Assembly STEP](opendedica_v1_KARDAG/assembly/KARDAG.step) · [BOM](opendedica_v1_KARDAG/delivery/bom.csv)

**Design review only.** Fabrication and powered operation remain on hold. See the [D12 report and open tests](opendedica_v1_KARDAG/delivery/REPORT.md).

## How it works

[![Water path schematic](docs/img/water_flow.svg)](docs/WATER_FLOW.md)

Tank → flowmeter → ULKA pump → 3-way valve (bypass back to tank) → thermoblock → 3-way connector → group head. The steam branch is phase 2. Details: [docs/WATER_FLOW.md](docs/WATER_FLOW.md).

## Roadmap

| Workstream | Available now | What comes next |
|---|---|---|
| Donor geometry | [14 STEP models](docs/STEP_PROGRESS.md) and deviation reports | Add measured interfaces, photos and real-part fixture checks in [#10](https://github.com/mikbalarikan/open-dedica/issues/10). |
| Printed chassis | [OD-000 assembly](chassis/OD-000_open_dedica_assembly.step) and [part reviews](chassis/README.md) | Resolve fit assumptions and record physical evidence before release. |
| DIY sheet metal | [Folded frame brief](variants/sheet-metal/README.md) | Compare a locally bent frame with removable plastic covers in [#55](https://github.com/mikbalarikan/open-dedica/issues/55). |
| DIY plastic panels | [Panel brief](variants/plastic-panels/README.md) | Design a replaceable cover on an independent metal support in [#56](https://github.com/mikbalarikan/open-dedica/issues/56). |
| KARDAG White 01 | [D12 digital review](opendedica_v1_KARDAG/delivery/REPORT.md) | Resolve tank interfaces and the open receiver's capacity shortfall in [#58](https://github.com/mikbalarikan/open-dedica/issues/58). |

**Next decision** · Compare the two DIY concepts under [M2](https://github.com/mikbalarikan/open-dedica/milestone/2) in [#57](https://github.com/mikbalarikan/open-dedica/issues/57). Both are proposals. Geometry work can proceed while donor validation remains open. Electronics, physical testing and release require separate reviews.

[![Scan to STEP progress](docs/img/step_progress.svg)](docs/STEP_PROGRESS.md)

## How to help

[![Choose an OD part, measure its interfaces, export the STEP model and share evidence for review](docs/img/kumpas-contribute.svg)](CONTRIBUTING.md "Read the contribution guide")

Have a donor machine? Start with [drip tray and float measurements](https://github.com/mikbalarikan/open-dedica/issues/9). Have fabrication experience? Review a [DIY brief](variants/README.md) and share tooling limits or an itemised estimate. Check [CONTRIBUTING.md](CONTRIBUTING.md) before opening a PR.

## Repository layout

| Path | Purpose |
|---|---|
| [docs](docs/) · [tools](tools/) | Base BOM, progress board, build notes and generators |
| [scans](scans/) · [step](step/) | Donor evidence, CAD and inspection records |
| [chassis](chassis/) · [electronics](electronics/) | Reference hardware and electronics work |
| [variants](variants/) | Independent DIY concept briefs and comparison criteria |
| [opendedica_v1_KARDAG](opendedica_v1_KARDAG/) | White 01 design, TC parts, variant BOM and assembly film |

## Credits & references

- Zack Moss, *Open Source Espresso Machine for Makers*, MEng thesis, University of Sheffield, 2019 — reverse-engineered the EC685.M and proved the concept.
- [CaiJonas Dedica EC685/EC885 mod](https://github.com/CaiJonas/DeLonghi-Dedica-EC885-EC685-modification) — pressure/temperature sensor mod.
- Part codes: De'Longhi EC885.M exploded view (not redistributed here).

This project is not affiliated with or endorsed by De'Longhi. "De'Longhi" and "Dedica" are trademarks of their owners.

## License

Designs and documentation: [CC BY 4.0](LICENSE). See [KARDAG attribution and reserved marks](opendedica_v1_KARDAG/LICENSE.md) for the White 01 package.
