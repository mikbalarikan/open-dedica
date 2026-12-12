# KARDAG Espresso · White 01

**Open Dedica v1 · D12** &nbsp; / &nbsp; 256 mm wide × 450 mm deep × 283 mm high

![KARDAG Espresso in white, assembled from the D12 STEP geometry](delivery/hero.png)

A removable rear tank keeps the body narrow. The base rises 17 mm to make room for a spill drawer that slides out from the front. The original mounting plate and hole pattern stay in place. With the portafilter locked, total depth reaches 532 mm.

[Assembly STEP](assembly/KARDAG.step) · [119-entry BOM](delivery/bom.csv) · [Engineering report](delivery/REPORT.md) · [Dry build guide](delivery/BUILD_GUIDE.md)

> **Digital design review only.** Do not fabricate or energise this design. The open receiver inlet fails the one-litre requirement. Seals, leak containment, thermal and electrical protection, load stability and fit still require physical validation. See the [open measurements](record/MEASUREMENTS.md) and [safety review](system/SAFETY.md).

## Assembly film

[![Exploded view of the 84 bodies closing into the D12 assembly](animation/assembly.gif)](animation/KARDAG-D12-Assembly.mp4)

**16 seconds · 1080p · 60 fps** &nbsp; [MP4 with sound](animation/KARDAG-D12-Assembly.mp4) · [Silent MP4](animation/KARDAG-D12-Assembly-Silent.mp4) · [Animation source](animation/README.md)

The film uses the installed positions from the model. The exploded offsets illustrate the subassemblies. Physical insertion paths and tool access remain unverified.

| Internal layout and drawer | CAD overview |
|---|---|
| [![Internal layout](delivery/inside.png)](delivery/inside.png) | [![CAD render](delivery/cad.png)](delivery/cad.png) |

## Explore the design

Clone the repository or extract its ZIP, keeping the folders together. Open `delivery/index.html` in a browser for the searchable parts catalogue. Open `assembly/viewer.html` for the interactive 3D model. GitHub displays HTML as source.

| Files | Contents |
|---|---|
| [Part library](raised/) · [Index](delivery/coverage.csv) | 45 component models, seven assembly selections and one integral region. Each TC folder holds the input specification, CAD plan and review. |
| [Bed layouts](delivery/beds.csv) · [Fit samples](delivery/coupons/) | 16 bed-oriented STL files with matching geometry-only 3MF files. Global STL exports use the installed coordinate frame. |
| [Reference geometry](skeleton/SKELETON.md) · [Retained parts](delivery/retained/) | Frozen donor geometry and original print candidates. Reference guides are excluded from the installed assembly. |
| [Enclosure](engineering/ENCLOSURE.md) · [Water module](engineering/WATER.md) | Parameter choices, working assumptions and unresolved interfaces. |
| [Verification](engineering/VERIFY.md) · [3,486 pairs](assembly/checks/pairs.csv) | The installed STEP contains 84 named bodies. No positive common volume was measured. Several purchased items are simplified envelopes. |
| [Portafilter sweep](assembly/motion.json) · [Clearance](assembly/clearance.json) | Motion samples and conservative clearance bounds referenced to the original pivot. |

## Reproduce the checks

From this folder, use Python 3.12 with build123d 0.11.1, NumPy, SciPy and trimesh. The following command checks the saved evidence against the current files and writes the summary.

```sh
python -B engineering/verify.py report
```

For a full rebuild, work on a copy and follow the [build plan](engineering/PLAN.md) and [verification sequence](engineering/VERIFY.md). D12 uses the parameters in each `cad/` folder. The `input/` records retain the earlier D11 comparison. Rebuilding the frozen skeleton changes its digest.

## Appearance studies

These early views show the intended finish. Use the D12 STEP for measurements.

| Left | Front | Right |
|---|---|---|
| ![Left](concept/kardag/white_left.png) | ![Front](concept/kardag/white_front.png) | ![Right](concept/kardag/white_right.png) |

[Raised base study](raised/REVIEW.md) · [Drawer closed](raised/closed.png) · [Drawer open](raised/open.png) · [Receiver section](raised/section.svg)

[Open Dedica](../README.md) · [CC BY 4.0, credits and reserved KARDAG marks](LICENSE.md)
