"""Repeat mechanical motion checks against installed, stationary line gauges."""
from review import *
g=import_step(ROOT/'engineering/line_set.step')
fixed={p.label[:6]:Rot(90,0,0)*Pos(0,16,-32)*p for group in g.children for p in group.children}
assert len(fixed)==22
bb={k:bounds(p) for k,p in fixed.items()}
s={k:import_brep(CACHE/('service-'+k+'.brep')) for k in json.loads((ROOT/'engineering/service.json').read_text())}
rows=[]
def record(task,k,pose,obj):
    a=bounds(obj)
    lower=1e6
    hit=''
    v=0
    for j,p in fixed.items():
        d=gap(a,bb[j])
        if d>lower:continue
        if d<3:
            d=obj.distance_to(p)
            if d<1e-6:v+=common(obj,p)
        if d<lower:lower,hit=d,j
    rows.append([task,k,pose,hit,lower,v])
    if v>1e-5:print('Conflict',rows[-1],flush=True)
for name,keys,ax,travel in [('tank',[f'F04-0{i}' for i in range(5,9)],2,265),('tray',[k for k in s if k.startswith('F08')],1,-160),('roof',['F09-06'],2,90)]:
    for k in keys:
        b=list(bounds(s[k]))
        b[ax+3*(travel>0)]+=travel
        record(name,k,travel,Pos(*b[:3])*Box(*(b[i+3]-b[i] for i in range(3)),align=(Align.MIN,)*3))
for a in range(-25,51,5):
    record('wand','OD-S02',a,Pos(SX,SY,0)*Rot(0,0,a)*Pos(-SX,-SY,0)*s['OD-S02'])
with (V/'service_hatch.csv').open() as f:
    for r in csv.DictReader(f):
        a,h,d=[float(r[i]) for i in ['tilt_deg','lift','pull']]
        t=Pos(0,235+d,96+h)*Rot(-a,0,0)*Pos(0,-235,-96)
        for k in ['R09-10','F09-11','F09-13','F09-44','F09-45']:
            record('hatch',k,f'{a}/{h}/{d}',t*s[k])
with (V/'service_lock.csv').open() as f:
    for phase,z in dict.fromkeys((r['phase'],float(r['offset_mm_or_deg'])) for r in csv.DictReader(f)):
        height=.45 if phase=='rotate' else z
        spin=z if phase=='rotate' else (-62.24 if phase=='insert' else 0)
        record(phase,'OD-G10',z,Pos(0,0,height)*Rot(0,0,spin)*s['OD-G10'])
table(V/'route_motion.csv',['task','id','pose','limiting_bound','min_bound_mm','common_mm3'],rows)
for a in sorted({r[0] for r in rows}):
    subset=[r for r in rows if r[0]==a]
    print(len(subset),min(subset,key=lambda r:r[-2]))
