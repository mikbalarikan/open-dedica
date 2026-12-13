# XOOL Coffee · XC-01

**Dry, unpowered design study · 13 December 2026 · Dimensions in mm.**
No fabrication, pressure, food-contact, thermal, or electrical certification has taken place. Keep all physical trials dry and disconnected until independent safety and fit reviews are complete.

| Assembled view | Launch & exploded film · 16.5 s |
|---|---|
| [![XOOL Coffee XC-01 in XOOL Signature Orange, Satin Graphite and Brushed Stainless](media/hero.png)](media/hero.png) | [![XOOL Coffee XC-01 animated launch preview](media/XOOL-Coffee-XC01-Preview.gif)](media/XOOL-Coffee-XC01-Launch.mp4) |

[Watch 1080p launch film with sound](media/XOOL-Coffee-XC01-Launch.mp4) · [Download 76-solid STEP AP214](cad/XOOL-Coffee-XC01.step) · [Geometry & safety review](REVIEW.md) · [Local BOM](bom.csv) · [Editable Fusion 360 source](src/build_xool_coffee.py) · [Logo SVG assets](assets/)

## Concept

**XOOL Coffee · XC-01** is an open-hardware compact espresso machine styling and packaging study built around the genuine **De'Longhi Dedica EC685** donor internals from `OD-000`. Its defining architectural gesture is a continuous **XOOL Signature Orange (`#FF7900`) monolithic C-spine exoskeleton** wrapping base, rear column, top deck, and cantilevered brew brow around recessed **Satin Graphite (`#212222`)** armor panels and **Brushed Stainless Steel** barista work surfaces.

Key architectural and mechanical highlights:

- **Independent structural load path:** Portafilter locking torque transfers directly from `OD-G01` (preserved at its exact `OD-000` installed datum) through the `XC-03` cantilever mounting bridge (`4 × M4` on the exact `88 × 88 mm` bolt pattern) and twin `XC-02` vertical spine columns into the `XC-01` structural base deck — carrying zero assigned group load through the cosmetic outer orange shell.
- **Strict wet / dry dielectric isolation:** `OD-E01` mains power board sits inside an elevated, sealed L-shaped dielectric compartment (`XC-04`, `X ≥ +40 mm`, `Y ≥ 88 mm`), isolated from the lower wet hydraulics (`OD-H01` pump, `OD-H22` 3-way valve) and the left-side thermal zone (`OD-H11` 1300 W thermoblock).
- **Real 3D vector brand integration:** Both the front `XOOL COFFEE` hero badge (`XC-29`) and the twin side chameleon medallions (`XC-28`) are extruded directly from vector SVG geometry (`assets/`) as separate multi-color solid bodies (`#FF7900` chameleon + `#F8F6F0` warm ivory strokes).
- **Barista ergonomics:** `104.3 mm` clear cup height below the lowest point of the locked `OD-G10` portafilter spouts, magnetic slide-out stainless-grate drip tray (`XC-23` / `XC-25`), passive slotted stainless cup-warmer tray with orange protective cup rail (`XC-20` / `XC-21`), under-brow warm shot light bar (`XC-17`), smoked lift-out rear water reservoir (`XC-12`, ~1.72 L gross) with rear sight window, and lower-rear IEC C14 mains inlet module (`XC-30`).

| Front elevation | Rear-left 3/4 view |
|---|---|
| [![Front architectural elevation](media/front.png)](media/front.png) | [![Rear-left view showing reservoir window, IEC inlet and louvers](media/rear_3q.png)](media/rear_3q.png) |

## Footprint comparison

| Counter space | Width (X) | Depth (Z) | Height above counter (Y) |
| --- | ---: | ---: | ---: |
| [Open Dedica v1 body](../../opendedica_v1_KARDAG/delivery/REPORT.md) | 256 mm | 450 mm | 283 mm |
| **XOOL Coffee XC-01 housing** | **176 mm** | **318 mm** | **296 mm** |
| Including top cup rail & rear IEC switch | 176.5 mm | 322.5 mm | 311 mm |
| Including locked `OD-G10` portafilter | 201.1 mm | 422.0 mm | 311 mm |

The `176 × 318 mm` housing base uses **51.4% less counter area** than the v1 body while maintaining `104.3 mm` vertical cup clearance under the locked `OD-G10` spouts and `5.915 mm` minimum clearance across the full `-55°` to `0°` portafilter locking sweep.

## Exploded internal architecture

[![Exploded XOOL Coffee XC-01 assembly](media/exploded.png)](media/exploded.png)

## Color & finish specification

| Role | Finish / Material Direction | Hex / Spec |
| --- | --- | --- |
| Outer C-spine exoskeleton, cup rail, button collars, emblem chameleon | Satin powder-coat / ASA / anodized aluminum | `#FF7900` (XOOL Orange) |
| Side armor panels, front fascia, drip tray basin, tank lid | Fine-textured matte / satin graphite (ASA / PETG-CF / painted Al) | `#212222` (XOOL Charcoal) |
| Front & side logo wordmark strokes | Satin ceramic warm ivory | `#F8F6F0` (XOOL Ivory) |
| Brew alcove splashback, drip grate, cup-warmer tray, button caps | Linear brushed 304 stainless steel | Brushed SS |
| Rear lift-out water reservoir | Food-contact smoked translucent SAN / Tritan | Smoked Grey |
| Structural base deck, spine columns, group bridge, thermoblock standoffs | Machined aluminum / 304 stainless / carbon-filled high-temp polymer (no PLA) | Structural |

## Files

- [cad/XOOL-Coffee-XC01.step](cad/XOOL-Coffee-XC01.step) — Verified 76-solid STEP AP214 assembly (0.000 mm³ interference across all 2,850 solid pairs).
- [REVIEW.md](REVIEW.md) — Digital verification ledger, donor relocation table, portafilter sweep check, safety review, and open physical checks.
- [bom.csv](bom.csv) — Local variant BOM (`XC-` identifiers kept strictly separate from base `docs/bom.csv`).
- [src/build_xool_coffee.py](src/build_xool_coffee.py) — Editable Autodesk Fusion 360 Python generator script.
- [src/render_xool_studio.py](src/render_xool_studio.py) — Blender 5.3 Cycles studio rendering script.
- [assets/](assets/) — Clean CAD-ready XOOL brand SVG vectors.
- [checks/](checks/) — Raw JSON evidence from Fusion 360 interference analysis, portafilter sweep, and STEP round-trip reimport.

## Safety notice

> **Mains voltage (230 V / 120 V), ~125 °C heat, and 15 bar water pressure.** Review [docs/SOURCING_GUIDE.md](../../docs/SOURCING_GUIDE.md) before any physical prototyping. Preserve the original 192 °C thermal cutoff (TCO), maintain wet/dry electrical separation and protective earthing, and never use PLA for structural or heat-adjacent components.

## Attribution

Derived from [Open Dedica `OD-000` (revision `f030897`)](https://github.com/mikbalarikan/open-dedica/tree/f0308971cfb78026133d71d9a21847f16a210cb2) under [CC BY 4.0](../../LICENSE). This is an independent styling and mechanical packaging variant; no KARDAG `TC-` marks or exterior geometry are reused, and base `docs/bom.csv` remains unchanged. Donor physical validation remains tracked in [#10](https://github.com/mikbalarikan/open-dedica/issues/10).
