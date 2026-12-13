"""Per-occurrence review. No part is released by this script."""
import csv,json
from pathlib import Path
root=Path(__file__).resolve().parents[2]
m=json.loads((root/'engineering/service.json').read_text())
notes={}
def note(names,method,check):
    for n in names.split():notes[n]=(method,check)
note('port_cheek starboard_cheek','mill inside profiles before finish, reference deck edge','R9 and R10 access, 1.15 edge break, hand, post-finish bow and equal gap to liner')
note('lower_deck','machine both faces and drill ends in fixture','8 stock needs blind depth, bottom spotface, thread breakout and flatness check')
note('group_bridge','machine from 12 plate and ream in one setup','group axis, end bolt net section, centre hole, bending and local preload')
note('cheek_anchor','fixture common blocks before finish','edge tap versus crown tap clearance and remaining wall, brace free anchors')
note('group_ferrule ferrule_reveal','turn ring in soft jaws','wall concentricity, attachment clip and thermal clearance still open')
note('forked_saddle','profile flat yoke then edge drill','6 wide leaves 1.45 ligament beside 3.10 gauge, inspect top and bottom runout')
note('cradle_bushing pump_pad','cut compliant stock to coupon','compression, creep, temperature and pump lateral slip under cycling')
note('pump_toe_clamp','cut strip, finish bearing and radii','check M3 head edge support on narrow tongue, stiffness and electrical lead clearance')
note('heater_spine heater_standoff','cut and fixture spine, turn pillars','confirm original boss depths, protection stack and temperature isolation')
note('wet_rail rail_lug','laser cut and fixture weld','finish mounting pads after welding and check distortion, quarter-turn access')
note('anti_drip_shelf meter_shelf bypass_shelf','cut, finish holes and locate before joining to rail','3 plate needs qualified thread or captive backup, verify fit before welding')
note('meter_pillar anti_drip_pillar','turn opposed ends','match as pairs and check height including compression')
note('meter_yoke meter_pad removable_fork','cut split strap or pad','test escape path, barb relief, local crushing and vibration')
note('tank_plinth dock seat_post','machine dry dock and reference both seat axes','support posts fixed from below, donor retention and seal stack still unqualified')
note('reservoir_sample lid_gasket','clear dry coupon and perimeter sample','verify lift stroke, spill containment and food contact separately')
note('lift_cap handle_inset','pocket from underside and back','confirm pull load path and grip purchase with actual tank')
note('split_journal','split bearing coupon','fit taper from physical donor and verify axial capture and rotational friction')
note('ui_load_washer','insulating washer coupon','verify flange seats clear of keys and adhesion under thermal cycling')
note('steam_boss','turn collar and trial pivot','actual retention and safe hot reach need a real joint and hose')
note('valve_window valve_foot valve_cheek','laser window, jig weld foot, tap cheeks','measure two bearing lands, reaction torque and flange distortion')
note('dial_bezel dial_hub spin_face key_bezel','turn and deburr before finish','verify concentricity, adhesive thickness, positive shaft key and pull-off resistance')
note('fluted_key fluted_grip','index form-cut axial flutes on supported turning','verify groove root, deburr and measure final diameter after finish')
note('plunger_coupler','trial compliant pad trimmed to plunger face','curved end is a contact envelope. Match sample then test return and hot creep')
note('wet_partition tank_partition dry_floor board_carrier','machine insulating laminate, seal cut edges','verify material grade, cable penetrations, dielectric properties and spill bypass')
note('pcb_pillar upper_pcb_support ui_post','turn standoff or cut flexible stop','check bare bearing zone, flatness, creep and actual copper clearance')
note('dry_standoff dry_upright shelf_tie','drill and tap isolated columns','thread pullout, creep and fit around shelf, avoid metal substitution')
note('ui_floor ui_wall ui_back ui_guide ui_support ui_splash_roof','jig insulating pieces against donor mockup','verify bonding or clips, actuation, connector clearance and splash paths')
note('Eli_Belinde_C14_study','original fit envelope only, no electrical connection','check actual mating plug, cutout, termination space and access barrier')
note('lower_service_post upper_service_post service_stud upper_anchor_short service_anchor','machine post and join anchor in fixture','check datum from deck, joining process and anchor torque under repeated service')
note('collector','roll perimeter, join base and seal bosses','avoid sharp internal seams, leak and cleaning validation')
note('cup_grid','laser slots then edge finish both faces','inspect burrs, distortion, cup support and lift for cleaning')
note('nose_wrap','matched form then trim, brush and mark','R18 inside, flat width 158, inspect finish, mark contrast and adhesive mounts')
note('brew_soffit splashback recess_liner dry_side liner_return','laser profiles, deburr and gauge assembled returns','check joint restraint, drainage and liner apron to moving tray')
note('vented_crown service_cap','contour mill and edge finish after cutting','liquid protection and attachment, no unguarded access to internals')
note('rear_frame carrier_2mm lid_new_countersinks','laser then pilot and countersink in a matched jig','measure head seating, upset envelope and hinge-free removal after forming')
note('radiused_hook','profile radiused end, mill rebate, chamfer, fixture spot weld','inspect 0.40 rebate clearance after welding and trial removal')
note('finger_cup identity_plate','machine or form and bond outside live region','pull and cleanability, keep dry barriers continuous')
note('M3_insert_with_upset_allowance','set on loose carrier, photograph section','check grip, spin-out, thread length and pull resistance on actual stock')
note('foot_shoe stud isolator','turn shoe and capture stud before fitting pad','verify dry and wet friction, compression, flatness, stud retention and roll margin')
def load(path):return list(csv.DictReader((root/path).open(encoding='utf8')))
bom={x['ID']:x for x in load('bom/service_occurrences.csv')}
tools={x['drive']:x['obstacles_as_assembled'] for x in load('validation/service_tools.csv')} if (root/'validation/service_tools.csv').exists() else {}
connected={k:set() for k in m}
if (root/'validation/service_static.csv').exists():
    for row in load('validation/service_static.csv'):
        if float(row['distance_mm'])<.001:
            a,b=row['A'],row['B']
            connected[a].add(b)
            connected[b].add(a)
rows=[]
for k,v in sorted(m.items()):
    n=v['name']
    if k.startswith('OD'):
        method,check='unmodified reference','verify physical envelope, restraints and orientation against interfaces.csv'
    elif n.startswith(('socket_', 'nut_', 'csk_', 'CSK_', 'captive_nut_', 'dielectric_')):
        method='buy after confirming size and material'
        check='verify grip, pilot, full engagement, pitch, head, preload and access before closure'
        if 'dielectric' in n or 'captive' in n:check+=' and insulating grade, creep and bearing pressure'
    else:method,check=notes[n]
    rows.append([k,n,bom[k]['candidate'],method,check,tools.get(k,'n/a'),' '.join(sorted(connected[k])) or 'review retention','HOLD'])
with (root/'manufacturing/review_all.csv').open('w',newline='',encoding='utf8') as f:
    w=csv.writer(f)
    w.writerow('id name stock process review shaft_obstructions contacts_below_1um status'.split())
    w.writerows(rows)
print(len(rows),'records',len(tools),'drives')
print('No zero-distance partner',[(k,m[k]['name']) for k,t in connected.items() if not t and not k.startswith('OD')][:20])
