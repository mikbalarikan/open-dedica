# Open Dedica V2 · Three compact layouts

## [Watch the three 4K assembly films](media/README.md)

| [B1 · Narrow spine](media/B1/Open-Dedica-B1.mp4) | [A2 · Twin](media/A2/Open-Dedica-A2.mp4) | [A3 · Elbow](media/A3/Open-Dedica-A3.mp4) |
|---|---|---|
| [![Narrow spine assembly](media/B1/assembly.gif)](media/B1/Open-Dedica-B1.mp4) | [![Twin assembly](media/A2/assembly.gif)](media/A2/Open-Dedica-A2.mp4) | [![Elbow assembly](media/A3/assembly.gif)](media/A3/Open-Dedica-A3.mp4) |

Each Blender scene follows the v04 component placements. See the [films, packed scenes and sampled motion checks](media/README.md) for the sequence and its limits.

## Early form studies

[NX v04 design review](nx/README.md) includes named assemblies, source journals, measurements and known limitations. The pictures below are the earlier form studies.

This design study compares three ways of arranging the EC685 donor parts. The three [Blender](https://www.blender.org/) models share an orthographic camera and a 490 mm square field. The forms are provisional and the diagrams describe dry, unpowered models. Start with the [reference brief](../README.md), [installed OD-000 assembly](../../chassis/OD-000_open_dedica_assembly.step) and [donor inventory](../../docs/bom.csv).

| [A2 · Twin](A2/DESIGN.md) | [A3 · Elbow](A3/DESIGN.md) | [B1 · Narrow spine](B1/DESIGN.md) |
|---|---|---|
| ![Twin, a diagonal arm with a separate bottle](A2/hero.png) | ![Elbow, an open bay with side controls](A3/hero.png) | ![Narrow spine with a removable water flank](B1/hero.png) |
| **r05** · The round bottle can lift beside the pump bridge. Check the loaded handle and overhead clearance. | **r06** · The right support leaves the cup visible from either side. Check the wand swing with a pitcher. | **r06** · The reservoir forms the left wall. Check cleaning access through the narrow opening. |

## Space on the counter

Use mm. Body dimensions are width × depth × height, excluding the handle. Area is the enclosing rectangle relative to 256 × 450. Place X to the right from the midplane, Y up from the worktop and Z towards the user from the front of the housing. Local study coordinates (x, p, h) convert to (X, Y, Z) = (x, h, −p).

| Study | Body | Area, cm² | Reduction | Group X / Z | Locked depth | Turning depth | Removal depth | Left tank access |
|---|---|---:|---:|---|---:|---:|---:|---:|
| A2 | 238 × 352 × 280 | 837.76 | 27.28% | −18 / −69 | 433.1 | 449.3 | 592.4 | 125 |
| A3 | 232 × 365 × 272 | 846.80 | 26.49% | −21 / −74 | 441.1 | 457.3 | 600.4 | 112 |
| B1 | 188 × 356 × 280 | 669.28 | 41.90% | 0 / −74 | 432.1 | 448.3 | 591.4 | 72 |

The [D12 reference](../../opendedica_v1_KARDAG/delivery/REPORT.md) is 17 mm taller than the initial 266 mm height. All three studies require a new internal carrier and a smaller base than OD-C01. The cup plane target is 50 mm above the counter. The locked OD-G10 low point leaves 100.296 mm above that plane. The depth estimates sample the donor grip at 1° steps from −55° to +10°. Removal uses −50°, 15 mm down and 150 mm forward. These estimates exclude hand and service allowances.

## What changed during review

- **A2** · Moving the rear edge of the pump bridge forward by 5 mm gives 7 mm to the moving bottle and 6 mm to its seat. Check the pump mounts, hose turns and finger clearance with the actual vessel.
- **A3** · A revised rear tray corner clears the right support by 5.29 mm in plan. The tank shoulder clears the heel by 3 mm. A 60° wand sweep falls short of the assumed hand allowance. A 75° sweep still needs verification. Check the OD-E02 enclosure section and removal path.
- **B1** · The removable well now sits at the 22 mm plinth plane, eliminating a 1.2 mm overlap. The 42 mm inner width gives an estimated 1,071 mL drawable with 12 mm of residual water. Verify displacement, full-load retention, tilt and cleaning.

Each design note identifies proposed finishes and provides reproduction commands. Grades, stock, suppliers, build hours and costs are unquoted. Existing OD numbers identify retained hardware. V2 labels are local to each layout. No base inventory or source CAD was changed. Check the [sourcing guide](../../docs/SOURCING_GUIDE.md) before work near water, heat or mains. Preserve protective functions. Physical fit, group loading, electrical and wet-path separation, stability, overflow, thermal performance and pressure tests remain open. No fabrication or powered use is approved.

## Provenance

Started from [cf4c49f](https://github.com/mikbalarikan/open-dedica/tree/cf4c49fb33109c960031a1ae4739a8ddfbbf87fb) and integrated with [4c5387b](https://github.com/mikbalarikan/open-dedica/tree/4c5387b4090d93cafc208a41b2c9c3402073bd59), preserving [Sedef 02](../sedef-v2/). Adapted from Open Dedica by mikbalarikan and contributors, including the KARDAG measurement work, under [CC BY 4.0](../../LICENSE). The changes cover envelope, load path proposal, water access, controls and tray. [Reserved marks](../../opendedica_v1_KARDAG/LICENSE.md) remain with their owners. No manufacturer endorsement. Refs #10, #57, #58.
