# Open Dedica v2 · Sedef 02

**[R1 mechanical review](engineering-r1/README.md)** · [Assembly and BOM](engineering-r1/R1-Review.pdf) · [55 A3 drawings](engineering-r1/drawings/Sedef-02-drawings.pdf) · [Grouped AP214](engineering-r1/CAD/Sedef-02-R1-assembly.step) · [Rebuild](engineering-r1/REBUILD.md). The R1 issue adds internal mounts and remains on fabrication hold. The film and concept files below show the earlier styling study.

A compact, espresso-only study for a narrow counter. The continuous shell curves under the brew head. A smoked reservoir lifts out at the back, a shallow tray slides forward, and the portafilter locks at the existing OD-000 datum.

[![Sedef 02 in warm ivory with a graphite liner and walnut grip](media/hero.png)](media/Sedef-02.mp4)

[Watch the six-second film](media/Sedef-02.mp4) · [Orbit the animated model](media/Sedef-02.glb) · [Open the Blender scene](media/Sedef-02.blend) · [Download the STEP](cad/Sedef-02.step) · [Review measurements](REVIEW.md)

**Dry, unpowered design study.** The digital work covers styling, nominal packaging and selected motions. Physical fit, structural performance and safe operation remain open.

## A smaller footprint

| Counter space | Width | Depth | Height |
| --- | ---: | ---: | ---: |
| [v1 body](../../opendedica_v1_KARDAG/delivery/REPORT.md) | 256 mm | 450 mm | 283 mm |
| Sedef 02 housing and deck | 168 mm | 300 mm | 265 mm |
| Including projecting keys | 168 mm | 302.2 mm | 265 mm |
| Including locked portafilter | 176.04 mm | 377.08 mm | 265 mm |

The 168 × 300 mm base uses **56.25% less rectangular counter area** than the v1 body. The tray leaves 112.8 mm below the lowest point of the locked portafilter. The table excludes service travel and hand clearance.

## Shape and finish

The 35 mm nose radius carries through the head and tray. A 26 mm inner return connects the front overhang to the rear column. Three short-travel key concepts sit on a shallow arc. Their symbols and the amber light let the satin front remain clear of a display. The walnut finish is a rendering study on the existing OD-G10 grip.

The material direction draws on [La Marzocco’s warm finishes and brushed steel](https://www.lamarzocco.com/it/en/introducing-creme-blue-brushed-steel/), [Fellow’s compact espresso design](https://ifdesign.com/en/winner-ranking/project/fellow-espresso-machine-series-1/768612) and [Dedica Duo’s narrow footprint](https://www.delonghi.com/en-gb/p/dedica-duo-dedica-duo-manual-coffee-maker-ec890.m/EC890.M.html). A Higgsfield concept image informed the silhouette and finish. Siemens NX defines the geometry. Blender Cycles renders the actual STEP solids.

[![Exploded Sedef 02 assembly](media/exploded.png)](media/exploded.png)

## Files

- [Geometry and motion review](REVIEW.md) covers donor placement, exclusions, the group stop and the next dry checks.
- [NX modelling plan](PLAN.md), [editable journal](src/sedef.py) and [rebuild instructions](REBUILD.md) describe the 35-body master. The [flowmeter](cad/OD-H24-reference.step) is a separate reference in the same coordinates.
- [Local parts list](bom.csv) and [mockup budget](COST.md) cover one appearance model. Keep variant IDs separate from the base inventory.
- [Animation preview](media/assembly.gif) and [MP4 with original sound](media/Sedef-02.mp4) show an illustrative assembly sequence. The GLB has simplified finishes and a fixed indicator.

Derived from [Open Dedica OD-000, revision cf4c49f](https://github.com/mikbalarikan/open-dedica/tree/cf4c49fb33109c960031a1ae4739a8ddfbbf87fb) under [CC BY 4.0](../../LICENSE). This variant changes the enclosure, support geometry and rear equipment layout. Donor validation remains with [#10](https://github.com/mikbalarikan/open-dedica/issues/10). See [#57](https://github.com/mikbalarikan/open-dedica/issues/57) for the separate DIY comparison.
