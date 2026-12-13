# Decisions and evidence

## Reference transfer

The baseline is the [pinned project](README.md), including its 33-solid OD-000 assembly. The installed G01/G04/G10 poses preserve the group stack. Apply translation (0,0,−32), rotation +90° about X, rotation −29.74° about Z and translation +27 in local Z in that order. The rest of the installed references use the library objects and rigid transformations in [parts.py](cad/native/parts.py). No scaling or scan repair. Two assembly source pairs (G01/G10 and C09/E02) had inconclusive Boolean evidence. A clean re-export cannot resolve the underlying metrology.

The [library ledger](engineering/provenance.csv) contains 14 donor STEP hashes and the source assembly hash. Ten delivery verdicts read BAND_NOT_MET and the G09 report says HALT. The remaining entries require their own reports. No library body is treated as a measured surface. Keep G09 and S03 in separate comparison files. Installing a second bayonet at the G01 location would double-count the interface. The metal dial has its own hub study and still needs the original shaft verified.

| Observed input | Consequence in this design |
|---|---|
| [KARDAG delivery review](../../opendedica_v1_KARDAG/delivery/REPORT.md) identifies a receiver mismatch, failed stability case, omitted anti-drip hardware and a feed longer than the reference tube. | Package the full W03 body in a 39 high plinth, retain H21 and H24, screen stability over mass variation and withhold any hose fit claim. The old 17 high proxy cannot bound a 31.41 tall installed seat. A reported 272.165 minimum versus L270 belongs to that layout only. |
| [Sedef review](../sedef-v2/REVIEW.md) and [electrical revision](../sedef-v2/engineering-r1/electrical/FIT.md) record portafilter overtravel and E02 packaging conflicts. | Limit the dry sweep to the specified entry and seat, test the actual E02 solid and leave its switch elevations staggered. Use only the two identified E01 mounting centres in the carrier study. Include H24 explicitly. |
| Reference front corners show uninterrupted steel radii and side rails with no projecting horns. | Stop the upper cheeks at Y −54 and lower cheeks at Y −66, the respective tangent stations. Narrow the bridge to 193 with R18 corners and side tabs. Preserve sheet cover clearance without exposing the beam. |
| A two-button aesthetic conflicts with the installed three-axis control. | Retain three push caps and the rotary dial. Centre the combined external span, raise by 4 and engrave four legends. The tail is tucked inside the elbow span for optical alignment. |
| The inlet and hatch need different retention. | Keep the inlet flange and its two rear nuts on the outer frame. Use two independent hatch screws and two lower hooks. The [riveted carrier](engineering/RIVNUT.md) was adopted for the mechanical revision. |

## Iteration log

The [first pass](validation/first_pass.csv) found 13 intersections including the pump saddle, UI caps, rack, liner ends and rear plate. The original design.csv preserves the same first-run evidence. The [next pass](validation/second_pass.csv) found five including bridge-to-wrap contact. Recut the saddles normal to the pump axis, open the wet rail for the side anchor and use an interrupted bridge outline. [Hydraulic trial](validation/hydro_trial.csv) records the intermediate check. An additional [UI floor conflict](validation/pre_brand.csv) of 184.37 mm³ required reducing the floor to 86. The [first service-space study](validation/gauges_trial.csv) overlapped F01-08. Moving the vertical volume between the splashback and the anchor and reducing the feed window restored space. These files describe different configurations. Use [REVIEW.md](REVIEW.md) for current results.

## Deliberate limits

A full folded stainless frame would need different corners and fixturing. The two machined cheeks preserve the load path and visible apertures at a higher machining cost. An injection-moulded tank requires tooling and material qualification. The transparent dry sample reserves the lift path only. Neither the inlet nor the steam layout changes the approved donor configuration. The steam path remains a phase-two study.
