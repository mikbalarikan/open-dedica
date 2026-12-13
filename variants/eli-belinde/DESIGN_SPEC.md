# Eli Belinde  /  Geometry and assembly intent

Local coordinates begin at the projection of the brew axis on the counter. X points right from the operator's view, Y to the rear, Z up. STEP is mapped to the installed reference frame by (X, Z − 16, 32 − Y). The transform preserves scale and handedness. Local and exchange bounds of the mechanical components are in [service.json](engineering/service.json). Use the [routed inventory](bom/routed.csv) for current volumes.

| Envelope | Width × depth × height, mm |
|---|---|
| Chassis including feet and screws, excluding controls, inlet, wand and handle | 224 × 315 × 318.74 |
| Rest position without portafilter | 224.92 × 345 × 318.74 |
| Rest position with locked handle | 224.92 × 405.95 × 318.74 |

Extents include the parked wand at X +112.92, handle tip Y −165.95 and rear inlet Y +240. No external cable, hot clearance, finger space or dynamic clearance is in this envelope. Tray top Z49 to the lowest locked G10 surface Z159.30 gives 110.30 free height on the model. A cup with a scale must also clear the insertion sweep. The lift study reaches Z581 and the tray travels to Y −240. The full rear panel study reaches Y360.

## Module map

| ID | Count | Construction and access | Open interface |
|---|---:|---|---|
| M01 | 24 | 12 mm open cheeks flank the 8 mm deck. Bridge ends enter the cheek planes through local liner windows. Four side drivers. | Bolt preload, joint stiffness and blind hole depths |
| M02 | 9 | G01, G04 and G10 are taken together from OD-000. Turned split-finish surround outside the bayonet. | Gasket, lock load, ferrule retention, physical stop |
| M03 | 55 | Transverse EP5 above two elastomer-lined saddles. H11 on rear spine. H24, H22 and H21 in the right rack. | Clamp preload, heater pin fit, heat protection, fittings |
| M04 | 11 | Left rear lift-out sample, removable top and W03 over two posts. | W01 valve, seal engagement, lift grip and spill control |
| M05 | 19 | S01 axis behind right dial. S02 in its own underside opening. | Valve key, journal capture, hoses and hot reach |
| M06 | 56 | E01 behind service cover on a separate shelf. E02 in a three-sided guide with splash roof. C14 study on rear panel. | Upper stop loads, insulation, entry sealing and separation |
| M07 | 9 | Three turned caps, three actuator pads and three dark trims over existing switch axes. | Retention and full stroke including return |
| M08 | 6 | 197 × 150 pan with removable 3 mm bridge grid. Whole pan slides forward. | Leak test, pull purchase, cleaning and rail wear |
| M09 | 33 | Rolled skin, liners, soffit, splashback, slotted top and separate rear hatch. | Skin attachment, seals, burrs, cover fit and fastening coupons |
| M10 | 12 | Four turned feet on replaceable elastomer pads. Centres X ±84, Y −55 and +211. | Stud retention, pad friction, compression set and tipping |
| M11 | 7 | Water circuit from W03 through the flow, heating and return zones. | Missing H23, hose ends and fittings |
| M12 | 2 | Branch from H23 toward valve and wand. | Phase two only, retain donor blank |
| M13 | 3 | Control, temperature and meter routes. | OEM net list, mating connectors and slack |
| M14 | 3 | Power bay, pump and heater bundle spaces. | Protection, insulation, routing and strain relief |
| M15 | 7 | Two-lip samples at three panels. | Actual grip, ratings, seating and abrasion |

[Mechanical interfaces](engineering/SERVICE.md) · [Route assumptions](engineering/ROUTING.md)

## Front plane

The flat between the R20 tangencies is 158 wide. The outer control edges are X ±63.30675. Both free margins are **15.69325**. The row was raised 4 relative to the first study. The donor has staggered plunger heights. Moving each key to one horizontal line would require an intermediate mechanism.

| Mark at Z301 | X | Z | Trim OD | Grip OD |
|---|---:|---:|---:|---:|
| SINGLE | −53.20675 | 273.7522 | 20.2 | 16.6 |
| DOUBLE | −26.69325 | 269 | 20.2 | 16.6 |
| STEAM | −0.11955 | 274.2348 | 20.2 | 16.6 |
| STEAM FLOW | 41.30675 | 272 | 44 | 35.6 |

![Control bank](media/renders/controls.png)

The emblem centre is X0, Z241.55. The circle OD is 18.90 and ID is 17.96. The face, elbows and letter group share the centreline. The tail curls inward to keep the full silhouette centred. The monkey and the tracked Georgia Bold capitals have 0.10 deep pockets. The four Arial Bold captions have 0.08 deep pockets. The [vector master](manufacturing/signature.svg) includes the complete graphic. The [monkey source](manufacturing/eli_belinde.svg) alone is an unscaled sketch. Mark only from the reviewed final outlines.

![Centred signature](media/renders/brand.png)
