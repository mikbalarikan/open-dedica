"""Discrete lock and swing tests plus conservative withdrawal and drive envelopes."""
from review import *
service_mode='service' in sys.argv
if service_mode:
    M=json.loads((ROOT/"engineering/service.json").read_text())
    s={k:import_brep(CACHE/("service-"+k+".brep")) for k in M}
else:s=load()
def dest(filename):
    return V/(('service_' if service_mode else '')+filename)
bb={k:v["bounds"] for k,v in M.items()}
change_set=set(json.loads((ROOT/'engineering/changed.json').read_text())) if service_mode else set()
def check_move(task,key,pose,t):
    p=pose*s[key]
    a=bounds(p)
    for k,q in s.items():
        if k==key:continue
        if service_mode and k not in change_set:continue
        if key=='OD-S02' and k in ('F05-19','F05-20'):continue
        if gap(a,bb[k])>2:continue
        d=p.distance_to(q)
        v=common(p,q) if d<1e-5 else 0
        if v>1e-5:print("Motion conflict",task,t,k,v,flush=True)
        yield task,t,k,d,v
def combine(rows,source):
    if not service_mode:return rows
    with (V/source).open() as f:
        old=list(csv.reader(f))[1:]
    return rows+[v for v in old if v[2] not in change_set]
def lock():
    rows=[]
    rim=M['OD-G10']['bounds'][5]
    start=180.06+LIFT+5-rim
    for z in (-35,-20,-12,start,-4,-2,0,.45):
        rows.extend(check_move("insert","OD-G10",Pos(0,0,z)*Rot(0,0,-62.24),z))
    for j in range(17):
        angle=-62.24*(1-j/16)
        rows.extend(check_move("rotate","OD-G10",Pos(0,0,.45)*Rot(0,0,angle),angle))
        print("Lock",j,flush=True)
    for z in (.3,.15,0):
        rows.extend(check_move("seat","OD-G10",Pos(0,0,z),z))
    table(dest("lock.csv"),["phase","offset_mm_or_deg","other","distance_mm","common_mm3"],combine(rows,'lock.csv'))
def wand():
    rows=[]
    for angle in range(-25,51,5):
        t=Pos(SX,SY,0)*Rot(0,0,angle)*Pos(-SX,-SY,0)
        rows.extend(check_move("swing","OD-S02",t,angle))
        print("swing",angle,flush=True)
    table(dest("swing.csv"),["phase","offset_deg","other","distance_mm","common_mm3"],combine(rows,'swing.csv'))
def pull():
    rows=[]
    groups=[("tank",["F04-05","F04-06","F04-07","F04-08"],2,265),("tray",[k for k in s if k.startswith("F08")],1,-160),
            ("rear",["F09-09","F09-10","F09-11","F09-13",*[f"F09-{n}" for n in range(40,46)],"F06-20","F06-21","F06-22","F06-23","F06-24"],1,120),("roof",["F09-06"],2,90)]
    for task,keys,axis,step in groups:
      if service_mode and task=='rear':
        keys=[k for k in keys if k in s]+['R09-10','R09-01','R09-40','R09-41','R09-42','R09-43']
      for member in keys:
        a=list(bb[member])
        a[axis+(3 if step>0 else 0)]+=step
        env=Pos(*a[:3])*Box(*(a[j+3]-a[j] for j in range(3)),align=(Align.MIN,)*3)
        for k,v in s.items():
            if k in keys or (task=="rear" and k in [f"F09-{i}" for i in range(24,28)]) or (task=="roof" and k in [f"F09-{i}" for i in range(20,24)]):continue
            g=gap(a,bb[k])
            if g>4:continue
            d=env.distance_to(v)
            vol=common(env,v) if g<1e-5 else 0
            rows.append((task,member,step,k,g,d,vol))
    table(dest("withdraw.csv"),["module","member","travel","other","box_gap","distance","box_intersection"],rows)
def driver():
    rows=[]
    drives=ROOT/("engineering/service_drives.json" if service_mode else "engineering/drives.json")
    for key,pt,ax,d,l in json.loads(drives.read_text()):
        rot={"-z":Rot(180,0,0),"-y":Rot(90,0,0),"z":Rot(),"y":Rot(-90,0,0),"x":Rot(0,90,0),"-x":Rot(0,-90,0)}[ax]
        q=Pos(*pt)*rot*cyl(0,0,d*.58+.05,3,80)
        a=bounds(q)
        hit=[]
        for k,p in s.items():
            if key==k or gap(a,bb[k])>1e-6:continue
            vol=common(p,q)
            if vol>1e-5:hit.append(k)
        rows.append((key,ax,l," ".join(hit) or "clear"))
    table(dest("tools.csv"),["drive","approach","nominal_length","obstacles_as_assembled"],rows)
def hatch():
    # Pull at the top of the panel, lift clear of the clips and withdraw.
    keys=["F09-10","F09-11","F09-13","F09-44","F09-45"]
    if service_mode:keys[0]="R09-10"
    ignore=set(keys+["F09-42","F09-43","R09-42","R09-43"])
    poses=[(a,0,0) for a in range(13)]+[(12,h,0) for h in range(1,11)]+[(12,10,d) for d in (1,2,3,4,6,8,12,20,40,80)]
    rows=[]
    for a,h,d in poses:
        t=Pos(0,235+d,96+h)*Rot(-a,0,0)*Pos(0,-235,-96)
        volume=0
        nearest=999
        hits=[]
        for member in keys:
            part=t*s[member]
            ext=bounds(part)
            for k,other in s.items():
                if k in ignore or gap(ext,bb[k])>2:continue
                dist=part.distance_to(other)
                nearest=min(dist,nearest)
                if dist>1e-6:continue
                overlap=common(part,other)
                if overlap>1e-5:hits.append(member+"/"+k)
                volume+=overlap
        rows.append([a,h,d,volume," ".join(hits),nearest if nearest<999 else ">2"])
        if hits:print(rows[-1],flush=True)
    table(dest("hatch.csv"),["tilt_deg","lift","pull","interference_mm3","pairs","nearest"],rows)
for test in sys.argv[1:]:
    if test=='service':continue
    print(test,flush=True)
    dict(lock=lock,wand=wand,pull=pull,driver=driver,hatch=hatch)[test]()
