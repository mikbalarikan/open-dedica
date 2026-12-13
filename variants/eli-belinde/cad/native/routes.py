"""Service space gauges, not hoses or cable definitions."""
from review import *
# Volumes deliberately stop before unmeasured connectors.
G={
'feed_window':(-46,154,30,40,29,9),
'rear_utility':(-85,105,42,16,46,160),
'mixing_header':(-10,111,255,101,26,24),
'valve_drop':(65,69,260,14,90,14),
'control_bus':(-26,73,283,14,134,9),
'board_drop':(52,218,86,38,12,121)}
gauges=[]
if "service" in sys.argv:
    M=json.loads((ROOT/'engineering/service.json').read_text())
    s={k:import_brep(CACHE/('service-'+k+'.brep')) for k in M}
else:s=load()
rows=[]
for name,(x,y,z,w,d,h) in G.items():
    q=box(x,y,z,w,d,h)
    a=bounds(q)
    nearest=float('inf')
    for g,k in sorted((gap(a,M[k]['bounds']),k) for k in s):
        if g>max(2,nearest):break
        p=s[k]
        dist=q.distance_to(p)
        nearest=min(nearest,dist)
        rows.append([name,k,dist,common(q,p) if g<1e-6 else 0])
    part=Pos(0,-16,32)*Rot(-90,0,0)*q
    part.label=name
    part.color=Color('#c49a59')
    gauges.append(part)
export_step(Compound(label='Service gauges only',children=gauges),ROOT/'engineering/service_gauges.step')
table(V/('service_gauges.csv' if 'service' in sys.argv else 'gauges.csv'),['gauge','part','gap_mm','interference_mm3'],rows)
table(ROOT/'engineering/gauges.csv',['name','Xmid','Ymid','Zstart','W','D','H'],[[k,*v] for k,v in G.items()])
print(rows)
