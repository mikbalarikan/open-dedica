"""Extract the removable door from the current service bodies in assembly coordinates."""
from review import *
meta=json.loads((ROOT/'engineering/service.json').read_text())
items=[]
for k in ['R09-10','F09-11','F09-13','F09-44','F09-45']:
    m=meta[k]
    p=Pos(0,-16,32)*Rot(-90,0,0)*import_brep(CACHE/('service-'+k+'.brep'))
    p.label=k+' '+m['name']
    p.color=Color('#'+palette[m['finish']])
    items.append(p)
out=ROOT/'engineering/Hatch.step'
export_step(Compound(label='Removable door and lower hooks',children=items),out)
parts={t.label[:6]:t for t in import_step(out).children}
assert len(parts)==5
rows=[]
for k,t in parts.items():
    assert len(t.solids())==1 and t.is_valid
    assert max(abs(i-j) for i,j in zip(bounds(t),meta[k]['OD_bounds']))<.01
    assert abs(t.volume/meta[k]['volume']-1)<1e-4
    if k not in ('F09-44','F09-45'):continue
    door=parts['R09-10']
    frame=Pos(0,-16,32)*Rot(-90,0,0)*import_brep(CACHE/'service-F09-09.brep')
    contact=t.distance_to(door)
    relief=t.distance_to(frame)
    assert contact<1e-6 and abs(relief-.4)<1e-5 and common(t,door)<1e-5 and common(t,frame)<1e-5
    rows.append([k,contact,relief,t.volume])
table(V/'hatch_hooks.csv',['id','to_door_mm','to_fixed_frame_mm','volume_mm3'],rows)
print(rows)
