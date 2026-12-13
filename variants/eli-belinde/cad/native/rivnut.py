"""Option R. Rear carrier study. Dimensions in mm. All insert shapes are gauges."""
from review import *
from fabrication import dxf
s=load()
changed={}
for n in [31,33,40,41,42,43,10]:
    del s[f'F09-{n}']
def new(k,desc,p,colour):
    assert len(p.solids())==1 and p.is_valid
    q=p.solids()[0]
    q.label=k+" "+desc
    q.color=Color(colour)
    changed[k]=q
    s[k]=q
plate=box(50,232,284,92,2,14)
hatch=box(50,234,96,76,2,143)-box(50,234,227,24,4,15)
for i,x in enumerate([19,81]):
    a=10 if not i else 90
    leg=10 if not i else 90
    plate+=box(leg,232,222,12,2,65)
    plate+=box(16 if not i else 84,232,222,24,2,22)
plate=fillet(plate.edges().filter_by(Axis.Y),2)
for i,x in enumerate([19,81]):
    a=10 if not i else 90
    plate-=cyl(a,230,291,1.75,4,'y')
    anchor=box(a,226,285,16,10,12,1)-cyl(a,219,291,1.55,15,"y")
    new('R09-3'+str(i),'upper_anchor_short',anchor,'#474e54')
    # ORMC 03100. Reserve an assumed 10 x 3 mm upset space behind the sheet.
    basis=Pos(x,233,231)*Rot(-90,0,0)
    plate-=basis*cyl(0,0,-3,2.55,5)
    plate-=basis*Pos(0,0,-.45)*Cone(2.55,3.10,.55,align=(C,C,Align.MIN))
    body=cyl(0,0,-10,2.5,9.5)+Pos(0,0,-.5)*Cone(2.5,3,.5,align=(C,C,Align.MIN))
    body+=cyl(0,0,-5,5,3)
    body-=cyl(0,0,-11,1.55,13)
    new('R09-4'+str(i),'M3_insert_with_upset_allowance',basis*body,'#ac8050')
    # M3x12 nominal head gauge. Match conical seat at outer plane.
    face=Pos(x,235,231)*Rot(-90,0,0)
    hatch-=face*cyl(0,0,-3,1.7,5)
    hatch-=face*Pos(0,0,-1.18)*Cone(1.7,2.98,1.28,align=(C,C,Align.MIN))
    screw_body=cyl(0,0,-12,1.5,10.62)+Pos(0,0,-1.38)*Cone(1.5,2.88,1.38,align=(C,C,Align.MIN))
    screw_body-=Pos(0,0,-1.14)*extrude(RegularPolygon(1.15,6),1.4)
    new('R09-4'+str(i+2),'CSK_M3x12_gauge',face*screw_body,'#bcbab8')
new('R09-01','carrier_2mm',plate,'#687785')
new('R09-10','lid_new_countersinks',hatch,'#bcbab8')
plane=Plane.XZ.offset(-231.25)
dxf(plane.to_local_coords(section(plate,section_by=plane)), 'R09-01_carrier_through_profile.dxf')
context=['F09-09','F09-11','F09-13','F09-44','F09-45']+[f'F09-{i}' for i in [24,25,26,27,30,32]]+[f'F06-{i}' for i in range(20,25)]
out=[]
for k in [*changed,*context]:
    p=Pos(0,-16,32)*Rot(-90,0,0)*s[k]
    p.label=s[k].label or k
    if k not in changed:p.color=Color('#bcbab8' if k!='F06-20' else '#212121')
    out.append(p)
path=ROOT/'engineering/R09_rivnut_option.step'
export_step(Compound(label='Rear service option R',children=out),path)
r=import_step(path)
assert r.is_valid and len(r.solids())==len(out)
for p in r.children:
    k=p.label[:6]
    assert max(abs(i-j) for i,j in zip(bounds(p),bounds(out[[*changed,*context].index(k)])))<.01
    s[k]=Rot(90,0,0)*Pos(0,16,-32)*p
bb={k:bounds(p) for k,p in s.items()}
rows=[]
for a,b in itertools.combinations(s,2):
    if a not in changed and b not in changed:continue
    g=gap(bb[a],bb[b])
    if g>2:continue
    d=s[a].distance_to(s[b])
    v=common(s[a],s[b]) if g<1e-5 else 0
    rows.append([a,b,d,v])
    if v>1e-5:print('Overlap',a,b,v)
table(V/'rivnut_fit.csv',['first','second','gap_mm','overlap_mm3'],rows)
# Additional checks of the changed joint at identical poses to the master.
members=['R09-10','F09-11','F09-13','F09-44','F09-45']
ign=set(members+['R09-42','R09-43'])
poses=[(a,0,0) for a in range(13)]+[(12,h,0) for h in range(1,11)]+[(12,10,d) for d in (1,2,3,4,6,8,12,20,40,80)]
test=[]
for a,h,d in poses:
    t=Pos(0,235+d,96+h)*Rot(-a,0,0)*Pos(0,-235,-96)
    v=0
    for k in members:
        p=t*s[k]
        boxp=bounds(p)
        for j,q in s.items():
            if j in ign or gap(boxp,bb[j])>1e-6:continue
            if j not in changed and k!='R09-10':continue
            if p.distance_to(q)<1e-5:v+=common(p,q)
    test.append([a,h,d,v])
table(V/'rivnut_motion.csv',['tilt_deg','lift_mm','pull_mm','changed_pairs_mm3'],test)
print(len(r.solids()),len(rows),max(v[-1] for v in rows),len(test),max(v[-1] for v in test))
