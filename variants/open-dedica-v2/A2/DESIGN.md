# A2 · Twin · r05

[Three-quarter study](hero.png) · [Front](front.png) · [Left side](side.png) · [Blender source](concept.py) · [Scene checks](checks.json) · [Independent checks](verify.py)

A clear round bottle balances the cherry-brown tower. The tower carries one diagonal wing, leaving the front and both sides of the cup open. The bright edge under the wing turns around the group. It follows the proposed load path and gives the user a visual reference when inserting the handle. The coffee-brown plinth draws the eye toward the removable tray.

This dry, unpowered appearance study uses simplified visual masses. No product CAD, physical measurements or fit validation are claimed. The shape, interfaces and finish remain provisional. The intended envelope is **238 × 352 × 280 mm** before the portafilter. Its 837.76 cm² bounding rectangle is 27.28% smaller than the 256 × 450 mm comparison footprint. Coordinates below use x to the right of the centreline, p rearward from the front of the body and h upward from the counter, in mm. Assembly coordinates are (X, Y, Z) = (x, h, −p).

## Why the rear corners changed

A straight lift in r04 left only 2 mm between the Ø114 moving bottle and the pump bridge. The nearest fixed part, the Ø116 dock, had 1 mm. The bottle axis stays at (−60, 293). The bridge now ends 5 mm farther forward. Reducing its rear corner radii preserves the room beside the pump where a simple translation would pinch the rear corner.

| Layout | r04 | r05 |
|---|---:|---:|
| Bridge front p and radius | 146 / 34 | 146 / 34 |
| Bridge rear p and radius | 234 / 34 | 229 / 24 |
| Outer width, bottom and top | 222 / 20 / 99 | 222 / 20 / 99 |
| Bottle front p minus bridge rear p | 236 − 234 = 2 | 236 − 229 = **7** |
| Dock front p minus bridge rear p | 235 − 234 = 1 | 235 − 229 = **6** |

The moving bottle occupies h52–233. Lifting 22 mm gives h74–255, which still overlaps the bridge in height. The proposed path then translates 125 mm left. The bridge never extends beyond p229. A straight, upright movement cannot reduce the 7 mm gap in this model. The script checks the bottle centre against each edge of the bridge at 1 mm increments from 0 through 125 mm. These numbers exclude tilt, latches, seals, fingers, vibration and production allowances.

**Pump allowance.** The proposed OD-H01 box still occupies x −94.975 to 26.975 and p162.975 to 217.025. Using ideal arcs, the minimum from its front-left corner is 34 − hypot(17.975, 17.025) = 9.242 mm. The rear-left corner provides 24 − hypot(7.975, 12.025) = 9.571 mm. The minimum is 9.241 mm on the unrounded plan polygon with 64 chords per quarter circle. These are gross plan allowances. Spring, sleeve, walls and hose bends still need to fit.

## Five points of contact

- **Water.** Lift the broad fold-flat bow, release the bottle, then pull left. The darker lid gives a visible edge for the fingers. The level marks face front-left and the graphic limits sit at h68 and h210. From directly in front the pump bridge hides the lower graduations. The calculated nominal volume above an 8 mm minimum is 1,104.6 mL. Rounded bottom, real valves, spill losses and the fill line require measurement. The bow needs a positive connection to the vessel before carrying a filled bottle. Its parked top stays at h233. A fully upright 46 mm radius bow may reach about h277 before lifting and h299 after lifting, before fingers. A 35 mm hand allowance would suggest **334 mm** overall when lifting by the bow. The earlier 290 mm estimate assumes a side grip with the bow stowed. Check both grips under a cabinet.
- **Controls.** OD-E02 remains over the right shoulder in a separate V2-C34 cassette. High centre and low outer caps give tactile indexing. The dark recesses, paired dots and short steam strokes indicate a possible treatment of the existing three indicators. The outer symbols are hard to read from the front. The shallow graphic inserts share visible surfaces with the caps. Check real light paths, seal travel and wet-finger reach. The centre cap has zero nominal height reserve.
- **Brewing.** The group axis remains (−18, 69). The tapered grip and narrow warm-metal collar are styling cues for OD-G10. The donor geometry governs clearance. Its lowest locked point at h150.296 leaves 100.296 mm above the h50 grate. The inherited 1° sweep estimates 433.1 mm locked depth, 449.3 mm turning depth and 592.4 mm removal depth. The drawing does not verify these movements.
- **Milk.** The steam joint remains at (87, 157, 182). The curved wand, insulated grip and nozzle indicate a parked pose. Test the real valve body, the swivel arc and jug access beside the handle. The six-box calculation omits this hardware.
- **Cleaning.** The 148 × 136 tray has a recessed front grip, a separate 17-slot grate and a contrasting float at the left. A 145 mm forward pull gives a 497 mm working depth. Check a full tray for slosh, grate retention, access to the underside and a controlled pour corner. The small tray cannot provide full reservoir containment.

| Preserved button | x | p | top h |
|---|---:|---:|---:|
| Single | 63.898 | 152.721 | 276.768 |
| Double | 68.641 | 179.333 | 280.000 |
| Steam | 63.416 | 205.808 | 276.780 |

## Nominal water capacity

Use an ideal Ø100 × 162 cylindrical cavity with its floor at h60 and rim at h222. The mark at h210 leaves 12 mm of headspace. At water depth z in mm, two assumed Ø22 × 22 valve intrusions give V(z) = [π × 50² × z − 2π × 11² × min(z,22)] / 1,000 mL. Usable volume is V(150) − V(MIN). The turquoise fill at h161.5 in the image illustrates a partial fill. The Blender mesh does not model the valve intrusions or the true heel geometry.

| Quantity | Calculated mL |
| --- | ---: |
| Gross empty cavity before intrusions | 1,272.3 |
| Net capacity at rim | 1,255.6 |
| MAX at 150 mm depth | 1,161.4 |
| Residual at 8 mm depth | 56.7 |
| Usable above 8 mm | 1,104.6 |
| Usable above 12 mm | 1,076.2 |

These are geometric estimates. The usable litre remains a target pending a real draw test.

## What the next prototype must establish

The proposed load path runs from OD-G00 through a metal V2-C05 carrier, into an independent right spine, then through V2-C01 to the feet. The V2-C10 and V2-C13 covers should come away without unloading the carrier. The spine, joint hardware, screw access and anti-tip restraint remain unmodelled. Check torque at the locked handle with a full and an empty tank. A different base replaces the 240 × 405 OD-C01.

An independent calculation reuses the six r04 box positions, with donor spans from the [D12 occurrence record](../../../opendedica_v1_KARDAG/assembly/checks/occurrences.json). The minimum over 15 box pairs is 12.011 mm between OD-H11 and OD-E01. The OD-E02 box clears the assumed upper hose reserve by 7.177 mm in plan. That reserve spans x −60 to 24, p31 to 171 and h228 to 265. These box distances exclude cover walls, mounts, insulation and actual hose bends. Heat shielding, wet separation, cable and hose paths, OD-H22 and OD-H24 connections and donor safety devices require a physical layout. A seat with independent retention, closed feed and return, and a separate wet-side collector remains necessary. Confirm usable spill volume against the actual maximum fill. Keep the prototype disconnected. Preserve the original protective functions and thermal cutoff per the [sourcing guide](../../../docs/SOURCING_GUIDE.md). No pressure, leakage, thermal, electrical, food-contact or stability tests have been run. No supplier, process, tooling or cost is approved.

**Next measurable check.** Gauge a full-size dummy on guides through the entire lift and withdrawal. Record the smallest rear gap, including the measured tilt, release clips and cumulative tolerances. Stop if the bottle snags or pulls on a hose. Measure the pump isolator envelope in the same fixture.

## Reproduction and credit

Run these commands in a working copy of this folder. Use Python 3.12 for the first command. The second evaluates the Blender geometry and logs the results without writing files. The third regenerates the three PNGs and `checks.json` beside `concept.py`, replacing those four files.

```sh
python -B verify.py
blender --background --factory-startup --disable-autoexec -t 3 --python-exit-code 1 -P concept.py
blender --background --factory-startup --disable-autoexec -t 3 --python-exit-code 1 -P concept.py -- --render
```

Blender 5.3.1 produced three transparent 1080 × 1080 renders using the same 490 mm orthographic scale as r04. Named appearance meshes, illustrative water, hidden cutting tools and deliberately overlapping cosmetic layers define the scene. The Blender script checks the evaluated body extents, button heights and bridge section. It removes time and path metadata from the generated PNGs. Small colour differences can arise when rerunning Cycles.

The independent Python script checks the nominal water volumes, six donor boxes, moving and fixed gaps, control locations, PNG dimensions and metadata. From a full repository checkout it also compares the six embedded spans with the D12 record. In a standalone copy it reports the omission and uses the embedded values. These scripts make no network requests.

Adapted from Open Dedica by mikbalarikan and contributors, OD-000 and the D12 donor record at revision `cf4c49fb33109c960031a1ae4739a8ddfbbf87fb`, under [CC BY 4.0](../../../LICENSE). Changes cover the enclosure, reservoir, carrier, controls and tray. [Reserved marks](../../../opendedica_v1_KARDAG/LICENSE.md) remain with their owners. No endorsement by De’Longhi.
