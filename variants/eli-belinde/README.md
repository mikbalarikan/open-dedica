# Eli Belinde

**Disconnected, dry design study · 13 December 2026 · Dimensions in mm.**
No build, pressure, food-contact, thermal or electrical release. Keep the original donor complete and disconnected.

![Brushed wrap and graphite frame](media/renders/hero.png)

**[Open the 256-body assembly](cad/assembly/Eli_Belinde_routed.step)** · [Route map](engineering/ROUTING.md) · [Routed scene](media/blender/Routed.blend) · [Mechanical film](media/animation/Eli_Belinde.mp4) · [Gallery](presentation/README.md)

The two open side plates carry the brew bridge independently of the front skin. The three push caps follow the donor controls. The steam dial closes the row on the right. The combined outer edges of all four surrounds have equal clearance to the two corner bends. The graphic is a shallow solid cut. The tray slides out below the two stainless-backed apertures. The rear hatch lifts off the two radiused toes once its two screws are removed.

![Line study with selected housings hidden](media/renders/routing.png)

Seven water paths, two phase-two steam paths, six bundle spaces and seven panel boots are included. All paths end in provisional zones. There is no OEM pin map in the pinned electronics folder. No conductor termination, hose-end fit or pressure connection is assumed.

| Review | Start here |
|---|---|
| Geometry | [Specification](DESIGN_SPEC.md), [editable build123d source](cad/native/parts.py), [mechanical modules before routing](cad/step/service/), [line set](engineering/line_set.step) |
| Donors and variant changes | [Decisions](DESIGN_DECISIONS.md), [file hashes](engineering/provenance.csv), [original interface ledger](engineering/interfaces.csv) |
| Inventory | [256 occurrences](bom/routed.csv), [line schedule](bom/routes.csv), [base reconciliation](bom/reconciliation.csv), [cost assumptions](bom/README.md) |
| Making and servicing | [Fabrication study](manufacturing/DFM.md), [mounts and service](engineering/SERVICE.md), [all 256 reviews](manufacturing/review_routed.csv), [removable door STEP](engineering/Hatch.step), [rear inserts](engineering/RIVNUT.md), [marking outlines](manufacturing/fascia_marking.dxf) |
| Verification | [Review and open tests](REVIEW.md), [read-only review](validation/INDEPENDENT_REVIEW.md), [mechanics](analysis/fea/README.md), [thermal screening](analysis/cfd/README.md) |
| Rebuilding | [Reproduction instructions](cad/native/README.md) |

The [reference assembly](../../chassis/OD-000_open_dedica_assembly.step) and the [base BOM](../../docs/bom.csv) remain unchanged. M01 replaces the C01 interface. Choose one complete assembly. [Eli_Belinde_service](cad/assembly/Eli_Belinde_service.step) has 234 mechanical occurrences and no line bores. [Eli_Belinde_master](cad/assembly/Eli_Belinde_master.step) is the earlier 139-body styling baseline. The R09 insert carrier is installed in both later assemblies. Comparison parts and separate studies are not extra purchases. The film depicts the preceding mechanical iteration before final hidden restraints and line routing.

## Attribution

Derived from [Open Dedica by mikbalarikan and contributors](https://github.com/mikbalarikan/open-dedica/tree/a6e2f185f98f7751eb418827471b1afe74dde76d), revision `a6e2f185f98f7751eb418827471b1afe74dde76d`, under [CC BY 4.0](../../LICENSE). Changes include rigid donor relocation, new frame, packaging, controls, markings, cover geometry, scripts and review evidence. No KARDAG marks or shell geometry are reused. See the [donor tracker](https://github.com/mikbalarikan/open-dedica/issues/10) and [variant brief](../README.md).

The rear inlet is an [original build123d fit study](cad/native/inlet.py) at F06-20. Its overall size and screw pattern use the [6100-3 dimensional reference](https://www.schurter.com/en/datasheet/typ_6100-3.pdf). No supplier CAD file is required or included. The socket cavity and contact shapes are illustrative. No mating, electrical, safety or supplier approval is implied. The film and some contextual images document earlier iterations. Use the current [inlet close-up](media/renders/inlet.png) and [exchange verification](validation/exchange_revision.csv) for this revision.
