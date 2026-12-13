# DIY enclosure studies

Which enclosure can a home builder make, service and repair with the tools available locally? [M2](https://github.com/mikbalarikan/open-dedica/milestone/2) compares two approaches. Both start from the same EC685 hardware. Neither inherits the KARDAG exterior, part numbers or brand.

| Concept | Main question | First contribution |
|---|---|---|
| [Folded metal frame](sheet-metal/README.md) · [#55](https://github.com/mikbalarikan/open-dedica/issues/55) | Can a local shop supply a folded frame that accepts replaceable covers without rework? | A dimensioned corner joint and a flat-to-formed comparison |
| [Plastic panel system](plastic-panels/README.md) · [#56](https://github.com/mikbalarikan/open-dedica/issues/56) | Can a builder replace a damaged panel without moving the donor components? | A removable cover joint and a comparison of two production methods |

**Status** · Design briefs only. Share the comparison and decision in [#57](https://github.com/mikbalarikan/open-dedica/issues/57). Disclose missing evidence. There is no build or powered-use approval.

## Independent styling study

[Open Dedica v2 · Sedef 02](sedef-v2/) explores a narrower deck and an independent internal frame. See its [CAD review](sedef-v2/REVIEW.md) and [assembly film](sedef-v2/media/Sedef-02.mp4). It remains separate from the two fabrication proposals above.

[Open Dedica V2 · Twin, Elbow and Narrow spine](open-dedica-v2/) compares three compact dry layouts, including water access, handle movement and unresolved donor interfaces.

[XOOL Coffee · XC-01](xool-coffee/) packages the EC685 internals inside a 176 × 318 mm XOOL Orange C-spine exoskeleton with an independent load-bearing frame, wet/dry dielectric bulkhead and 3D vector branding. See its [digital review](xool-coffee/REVIEW.md) and [verified 76-solid STEP](xool-coffee/cad/XOOL-Coffee-XC01.step).

## Common reference

1. Use the [OD-000 installed model](../chassis/OD-000_open_dedica_assembly.step), [part reports](../chassis/reports/) and [base BOM](../docs/bom.csv). Pin the same source revision for both studies. Record base-plate datums and any proposed change to the OD-C01 interface. Use mm and the assembly coordinate frame.
2. Overlay the pump, thermoblock, group, valve and board envelopes. Document the group load path separately from the cover. Show the locked handle, movement envelope, water access, tray withdrawal and access to service fasteners. Mark absent parts and hose or cable space explicitly.
3. Link assumptions to the [donor tracker](https://github.com/mikbalarikan/open-dedica/issues/10). Keep a missing value marked **unknown** until measured. Keep any physical trials to disconnected, dry samples. Review [project safety constraints](../docs/SOURCING_GUIDE.md) before advancing a proposal.

## Compare one complete set

Record the result and an evidence link in each concept directory. Use the same location, currency, quote date and quantity. Separate estimates from observations. Include supplier minimums and waste. List reused donor components once.

| Decision | Sheet metal | Plastic panels | Evidence required |
|---|---|---|---|
| Space | Open | Open | Width × depth × height, locked handle and maximum service sweep in mm |
| Build access | Open | Open | Equipment, outsourced steps, stock size, build hours and tool access |
| Cost | Open | Open | Stock, bought parts, cutting, forming, finishing and replacement cover |
| Fit | Open | Open | Datums, tolerance stack, measured sample and worst mismatch in mm |
| Repair | Open | Open | Tools, removal steps, time and parts disturbed in one cover swap |
| Open risks | Open | Open | Structure, heat, leaks, electrical separation, material evidence and unresolved tests |

Choose a dry prototype only when the evidence supports it. Record the trade-off and remaining blockers in #57. An unresolved safety concern cannot be offset by a lower cost.

## Submit a study

Keep editable source, exports, a local BOM and review notes together under one concept directory. Reference existing OD components by number and revision. Use a unique local identifier for an experimental part. The [base numbering process](../docs/PART_NUMBERING.md) applies when a part is promoted to the common library. The [KARDAG package](../opendedica_v1_KARDAG/) has a separate design history and licence for its marks.

[Propose another concept](https://github.com/mikbalarikan/open-dedica/issues/new?template=design.yml) · [Contribution rules](../CONTRIBUTING.md)
