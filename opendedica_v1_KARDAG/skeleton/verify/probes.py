"""Cross-check explicit distances and service probes. All gaps are mm."""
from check import *
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common
from OCP.BRepGProp import BRepGProp
from OCP.GProp import GProp_GProps
def overlap(a,b):
    common=BRepAlgoAPI_Common(a,b)
    assert common.IsDone()
    prop=GProp_GProps()
    BRepGProp.VolumeProperties_s(common.Shape(),prop)
    return round(prop.Mass(),6)
sp=here.parent/'skeleton.step'
sk=step(sp)
od=step(baseline)
r={'source':hashfile(baseline),'skeleton':hashfile(sp)}
r['physical_gaps_mm']={a+' vs '+b:dist(od['OD-'+a],od['OD-'+b]) for a,b in [('C09','G01'),('C04','H11'),('C10','C05'),('C12','E02'),('C09','C12'),('C11','C12'),('C09','C13'),('C11','C13'),('C07','C12')]}
r['gauge_gaps_mm']={k:dist(sk[k],od['OD-C09']) for k in ('KO_SLIDE','KO_STEAM')}
r['E02_flange_driver_gaps_mm']={k:dist(v,od['OD-E02']) for k,v in sk.items() if k.startswith('KO_DRIVER_C09')}
r['gauge_in_printed_host_mm3']={}
for k,v in sk.items():
    host=None
    if k in ['KO_BREW','KO_SLOT','KO_STEAM','KO_SLIDE'] or k.startswith(('KO_DRIVER_C09','KO_DRIVER_C15','HP_BUTTON','HP_BOSS')):host='OD-C09'
    if k=='KO_LOOP' or k.startswith(('HP_LID_','KO_LID_')):host='OD-C10'
    if k.startswith(('HP_VENT','HP_REAR','KO_DRIVER_C11')):host='OD-C11'
    if k.startswith('HP_BASE'):host='OD-C01'
    if k.startswith('HP_WIRE'):host='OD-C02'
    if k.startswith(('KO_SIDE_L','HP_SIDE_L')):host='OD-C12'
    if k.startswith(('KO_SIDE_R','HP_SIDE_R')):host='OD-C13'
    if host:r['gauge_in_printed_host_mm3'][k+' in '+host]=overlap(v,od[host])
r['off_grid_deg_Zmax']={str(a):box(swing(od['OD-G10'],a))[5] for a in range(-36,-24)}
r['W03_lip_widths_mm']=[]
w=next(iter(step(upstream/'step/OD-W03_tank_seat.step').values()))
for sign in [-1,1]:
    bs=[box(f) for f in features(w)]
    r['W03_lip_widths_mm'].append(max(b[3]-b[0] for b in bs if b[2]>=20 and b[5]>24 and b[5]<29 and sign*b[0]>0))
(here/'probes.json').write_text(json.dumps(r,indent=1)+'\n')
print(r['physical_gaps_mm'],r['gauge_gaps_mm'],r['off_grid_deg_Zmax'],r['W03_lip_widths_mm'])
print('nonzero',[(k,v) for k,v in r['gauge_in_printed_host_mm3'].items() if v!=0])
