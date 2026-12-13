# B1 İnce Sırt · Revision 06

[Three-quarter view](hero.png) · [Front](front.png) · [Left](side.png) · [Blender source](concept.py) · [Measurement record](checks.json)

The clear water cassette forms the left wall. Its two fluted grips frame a smooth strip for reading the water level. A single pine-green canopy curves from the rear spine to the circular group. A fine champagne line under the nose repeats the lid edge. The central key sits slightly higher than the two outer keys. The side of the cup bay stays open.

This is a dry, unpowered Blender form study for design review. The dimensions below describe targets and visual proxies. Product geometry, NX interfaces, materials, sourcing and cost remain open.

## Tray support correction

In r05 the removable drip well extended 1.2 mm into the base. Revision 06 raises its lower face from h20.8 to h22, leaving the upper rim at h47 and the nominal cup plane at h50. The base spans h10–22. The two visual envelopes now meet at h22 with zero nominal vertical gap. This intended contact leaves 25 mm of gross tray height. The script checks the two evaluated bounds and cup plane before rendering. Wall thickness, slide clearances, retention, drainage and usable volume remain open.

## Changes since r03

| Feature | r03 | r06 |
| --- | --- | --- |
| Body limit, width × depth × height | 188 × 356 × 280 | Unchanged, 669.28 cm² bounding footprint |
| Cassette shell, width × depth | 40 × 202 | 50 × 168 with R20 ends, 50.3 × 168.3 at lid trim |
| Clear opening and inside height | 31 × 193 R15.5, H196 | 42 × 160 R16, H190 |
| Seat and upper level | Seat h38, lid h252 | Seat h50, lid h254, pivot top h257.29 |
| Grip | Top inset | Folding bail with soft sleeve, removable full-length lid |
| Flutes | Raised bars across the gauge | Two banks of nine external grooves with a smooth interior |
| Group surround | Separate drum and bridge | Continuous rolled upper shell and inset lid |
| Usable water above a 12 mm residual depth | 986.0 mL | 1,071.4 mL calculated |

All dimensions are in millimetres. Blender uses x right from the centre, p back from the leading edge and h up from the counter. The prospective assembly mapping is (x, h, −p). The group axis stays at x0, p74. The r03 orthographic scale of 490 and all three camera directions are retained.

The cassette body spans x −93 to −43 and p168 to 336. A full-width lift-off lid opens the entire mouth. The 42 mm span adds 11 mm, or 35.5%, to the previous narrow dimension. A brush must still reach a 190 mm floor and the corners. Allow 4 mm nominal side walls before the 1.32 mm outer grooves. Local section through a groove is 2.68 mm in the sketch. Actual moulding draft, edge radii and strength need a supplier review.

The evaluated visual meshes span 188 × 356 × 279.955 mm with the removable handle excluded. The 280 mm height is a rounded target. The declared 490 mm square view covers 1080 pixels per side. The check reads the evaluated vertices directly, independently of image resolution.

## Water calculation

The cavity starts at h56. Its provisional MAX is 178 mm above the floor, leaving 12 mm below the rim at h246. MIN8 and MIN12 refer to depths above the same floor. The illustrated waterline at h181.2 is a styling aid. It does not mark MAX. Only the two endpoints of the tick strip represent nominal fill limits. Intermediate marks show height.

To keep the comparison with r03 consistent, retain two illustrative Ø22 × 22 valve intrusions and a flat bottom. The cavity area A equals 42 × 160 − (4 − π) × 16², or 6,500.2477 mm². At depth z the calculated liquid volume is V(z) = [A × z − 2π × 11² × min(z, 22)] / 1,000 mL. Subtracting V(MIN) from V(MAX) counts each valve displacement once.

| Quantity | mL |
| --- | ---: |
| Gross cavity | 1,235.05 |
| Cavity after both valve allowances | 1,218.32 |
| MAX at 178 | 1,140.32 |
| Residual at 8 / 12 | 45.92 / 68.88 |
| Usable above 8 | 1,094.40 |
| **Usable above 12** | **1,071.44** |
| Usable with MAX reduced to 172 and MIN raised to 16 | 1,009.48 |

The last case leaves 9.48 mL before any additional losses. Actual seals, corner fillets, tilt, pickup, displacement and carry losses remain unknown. No physical draw test has established one litre of usable water. The valves enter the calculation only.

## Interaction and unresolved interfaces

- **Removal.** The lid trim's right edge is at x−42.85. Moving it beyond the left body edge at x−94 takes 51.15 mm. Add 20 mm for fingers and round up to a 72 mm left reserve. The inherited 57.177 mm right-side allowance for the OD-G10 sweep and hand gives a provisional 317.177 mm work width before steaming. Confirm movement with a dry mock-up.
- **Overhead.** A 14 mm lift plus 35 mm hand allowance gives 306.29 mm over the counter at the folded pivot. The crown with the same hand allowance reaches 315 mm. A vertical bail would need approximately 328.23 mm during lift, using h254.35 + 22.5 reach + 2.38 sleeve radius + 14 lift + 35 hand. The bail is a styling proxy. Confirm pivot travel, finger clearance and an independent load path to the vessel before lifting a filled cassette. The lid retention and load capacity remain unknown.
- **Cup and steam.** The 144 × 136 removable tray carries a 138.5 × 130.5 inset grate. Its surface at h49.945 has decorative inserts reaching the nominal h50 cup plane. The donor OD-G10 lower envelope at h150.295552 leaves 100.296 mm above the grate, a 5.296 mm margin above the 95 mm goal. Remove the cup before lowering the handle. The illustrative slots are dark inserts with no drainage function. The design target for the right wand joint is x77 p153 h184. The grip and swivel remain visual substitutes. Check the real OD-S02 and OD-S04, the pitcher, hand clearance, valve and handle sweep.
- **Packaging.** The canopy starts at x−40 beside the tank, leaving 2.85 mm nominal lateral separation at the lid trim before tolerances. Confirm the longitudinal OD-H01 position and the OD-H11 body, thermal clearances, the upper OD-E02 board, cables and vents. The 240 × 405 OD-C01 plate exceeds this envelope. Design a separate structural support and verify lock loads independently of the cover.
- **Containment.** Check the seat, connector withdrawal, shutoff, drainage and a separate receiver against the measured MAX inventory. The tray has no demonstrated containment capacity. Preserve wet and electrical separation, original protective functions and the thermal cutoff. Check empty and full stability on the counter and at the sink. Keep water-contact materials subject to supplier documentation.

The donor OD-G10 projection on this layout estimates 432.1 mm locked depth, 448.3 mm at the sampled turning maximum and 591.4 mm during extraction. The inherited path samples −55° to +10° in 1° steps and lowers the handle 15 mm at −50° before translating 150 mm forward. The front drawer needs a nominal 501 mm depth at 145 mm pull. These are packaging allowances from the donor study. This sketch has no collision-checked joint assembly.

**Next check.** Fit a full-height dry dummy to guides, raise it 14 mm and move it 72 mm left while recording the smallest gap to the canopy at the seal, grip and hinge. Recheck at realistic tilt and worst-case moulding variation before assigning a usable clearance. The meniscus line is a decorative overlay and has no wall thickness in that calculation.

## Reproduce

Use Python 3.12 for the capacity check. Use Blender 5.3.1 to evaluate the scene without writing images. The last command renders all three views and replaces the named PNGs beside the script, so use a fresh copy of the script to retain the reference files.

```sh
python concept.py --water
blender --background --factory-startup --threads 3 --python-exit-code 1 --python concept.py -- --check
blender --background --factory-startup --threads 3 --python-exit-code 1 --python concept.py
```

The render produces three transparent 1080 × 1080 PNG files. The check prints the fields in [checks.json](checks.json). The scene contains intentional overlaps and decorative surface inserts. It provides no collision or fabrication evidence.

Derived from the Open Dedica contributors' OD-000 reference and the KARDAG D12 donor placement study at revision `cf4c49fb33109c960031a1ae4739a8ddfbbf87fb`. Design and documentation under CC BY 4.0. B1 revises the shell, tank, tray and control layout. Existing marks remain reserved. No manufacturer endorsement is implied.
