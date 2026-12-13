"""Turn the remaining OD obligations into an engineering signoff register."""
from pathlib import Path
import csv
path=Path(__file__).resolve().parent/'register'
items=list(csv.DictReader((path/'06_OD_reconciliation.csv').open(encoding='utf-8-sig')))
pending={r['OD_id'] for r in items if r['R1_disposition'].startswith('OPEN')}
rows=[]
def add(code,owner,refs,area,needed,decision):
    rows.append((code,owner,refs,area,needed,decision,'HOLD','',''))
add('G01','Supplier quality','H12 H13 H14 H15 F16','Heater interfaces','Physical S1 and S2 fasteners, pilot gauges, connector planes, gasket and spacer samples, revisioned vendor drawing','Re-model actual heads, spigots and usable threads. Reject an unresolved gauge substitution.')
add('G02','Thermal engineering','H16 H17 H18 H19','Heater protection','Mounting arrangements for NTC, independent cutoff, brackets, terminal cover, heat shield, wiring and service access','Approve protection design, actual materials, fault assessment and witnessed test record.')
add('G03','Fluid engineering','H21 H23 H25 W03 W11 W12 W13 W14 W15','Water and drain','Connector drawing set and pressure rating, tank pickup, return, air break, relief, overflow and drain routing, hose sweeps and clamps','Release a numbered hose list with endpoints, bore, length, bend radius and physical service trial.')
add('G04','Fluid engineering','W21 W22 W23 F04 F05','Fluid retention','Joint-by-joint groove and seal sections, retainers, blanking scheme and traceable food-contact materials','Sign pressure, leak, chemical, temperature, cleaning and service validation. Do not assume the legacy adhesive or tube.')
add('G05','Mechanical engineering','G02 G03 G05 G06 G07 G11 G12','Brew group','Insert pattern, lug loads, OD-G01 strength, seal crush, diffuser, basket clearance and stop geometry','Accept dedicated bench qualification and cycle evidence before any operation. Verify handle insertion and overtravel limits.')
add('G06','Electrical engineering','E03 E04 E05 E06','Controls and power entry','Target market, supply architecture, isolator, protective devices, cord retention and splash barriers','Resolve OEM E01 control protocol versus E05. Release controlled circuit, PCB source, fabrication, assembly, test and firmware files.')
add('G07','Electrical engineering','E07 E08 E09 F06 F09 F15','Harness','Actual connector pin maps, wire rating, routing and clamp model, drainage and electrical protection strategy','Approve space, isolation, bonding strategy, thermal exposure, ingress and service checks with a competent laboratory.')
add('G08','Production engineering','','Frame and fasteners','Tap-depth coupon, approved insert family, axial tool access checks, drive/washer envelopes, bolt and post stack-up','Record strip, pull-out, loosening, torque window and clamp-force evidence. Inspect all 59 entries including two heater gauges.')
add('G09','Production engineering','','Supplier process capability','Finish thickness, geometry tolerances, datum system, bend coupons, root reliefs, gland and locating fits','Supplier returns DFM deviations and a dimensioned first-article report. Update CAD and drawings under a new revision.')
add('G10','Industrial design','','Mantle and controls','Skin warpage, local tool access, positive retention for rings, plunger return and guide durability','Inspect assembled controls, service access and foreseeable misuse on physical samples.')
add('G11','Materials engineering','','Water-contact qualification','Traceability, actual resins, seals, weld, stain and migration assessment for the chosen markets','Sign off material declarations, cleaning, weld collapse and leak tests for the finished system.')
add('G12','Test engineering','','Pump and metering','Measured donor revisions, axial pump restraint, travel, preload, compound, vibration spectrum, shelf load and meter reading','Approve transport retention, fatigue, isolation, noise, tubing motion and meter accuracy.')
add('G13','Compliance lead','','Market and use','Intended use, region, rating, applicable standards and certification route, risk assessment and test plan','Obtain release evidence for the complete assembly, electrical safety, thermal faults, wet environment, EMC and labelling.')
add('G14','Release authority','','Final review','Physical fit evidence, closed deviations, controlled BOM with approved suppliers, revisioned drawings and QC acceptance limits','Sign the complete released configuration with manufacturer and engineering owner. Keep review data segregated.')
seen=['OD-'+t for row in rows for t in row[2].split()]
assert set(seen)==pending and len(seen)==len(pending)==40
with (path/'09_Release_gates.csv').open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f);w.writerow('gate|responsible_role|OD_suffixes|scope|evidence_needed|acceptance_review|state|evidence_id|signoff'.split('|'));w.writerows(rows)
print(len(rows),'gates.',len(seen),'unique open lines mapped.')
