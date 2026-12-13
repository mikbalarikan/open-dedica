"""Dry routing layout, open endpoints. No electrical netlist. Dimensions in mm."""
from review import *
from pathlib import Path
import pickle
import numpy as np
j=ROOT/'engineering'
M=json.loads((j/'service.json').read_text())
s={k:import_brep(CACHE/('service-'+k+'.brep')) for k in M}
# Nominal modelling diameters and bend radii only. No supplier rating inferred.
R={
'L01-01':('W11','tank seat','flowmeter',6,13,[(-58,184,34.5),(-58,84,34.5),(-25,84,96),(61,84,123)]),
'L01-02':('H25','flowmeter','pump',5,9,[(51,85,107),(51,85,76),(71,85,59),(71,120,59),(64,120,59)]),
'L01-03':('Tube 1','pump','H22',4,10,[(-63,120,59),(-79,120,59),(-79,91,59),(-79,91,161),(60,91,161),(60,91,130),(60,104,136)]),
'L01-04':('Tube 2','H22','heater',4,9,[(60,136,136),(60,151,128),(25,151,128),(31,105,200),(20,105,198)]),
'L01-05':('Tube 3','H22','tank return',5,7,[(60,120,183),(60,120,189),(60,152,189),(-35,152,189),(-35,152,34.5),(-35,190,34.5)]),
'L01-06':('Tube 4','heater','H23 A',4,12,[(-46,142,219),(-46,142,247),(-46,65,260),(-10,65,260)]),
'L01-07':('Tube 7','H23 C','G00',4,12,[(0,56,260),(0,10,260),(0,10,238)]),
'L02-01':('Tube 5 phase 2','H23 B','S01',4,14,[(10,65,260),(41,65,272),(41,-16,272)]),
'L02-02':('Tube 6 phase 2','S01 reserve','S02',4,7,[(41,-37,297.5),(41,-37,304),(76,-37,304),(76,-10,304),(76,-10,244)]),
'L03-01':('Control bundle','E01 zone','E02 zone',5,13,[(31,196,204),(31,196,285),(31,39,285),(-55,39,285),(-55,-41,285)]),
'L03-02':('Meter signal','E01 zone','H24 zone',3,9,[(70,200,204),(70,200,247),(75,88,247),(75,88,144),(75,120,142),(68,120,142)]),
'L03-03':('NTC reserve','E01 zone','H16 zone',3,10,[(46,198,204),(46,198,272),(46,138,272),(-18,138,272),(-18,123,215)]),
'L04-01':('Inlet tail study','C14 reserve','E03-05 bay',6,10,[(51,206,44),(51,189,44),(51,189,91)]),
'L04-02':('Pump loom','lower board bay','H01 zone',4,9,[(27,188,93),(27,188,73),(27,149,73),(15,149,94),(15,130,94)]),
'L04-03':('Heater loom','board bay','H11 and H18 zone',5,12,[(18,194,197),(18,194,236),(18,118,236),(-8,118,220)])}

# Liner and sleeve pass-throughs. Coordinates of intersection with plate mid-plane.
holes=[
 ('F06-01',31,164,285,'y',5),('F06-01',70+5*36/112,164,247,'y',3),
 ('F06-01',46,164,272,'y',3),('F06-09',-55,-1,285,'y',5),
 ('F06-03',51,189,65.5,'z',6),('F06-01',27,164,73,'y',4),('F06-01',18,164,236,'y',5)]
sleeves={}
for i,(k,x,y,z,a,d) in enumerate(holes):
    h=3 if a=='z' else 2
    org=(x,y,z-h/2) if a=='z' else (x,y-h/2,z)
    s[k]=s[k]-cyl(*org,d/2+2.4,h,a)
    sleeve=ring(*org,d/2+2.4,d/2+.75,h,a)
    for side in (-1,1):
        delta=-.75 if side<0 else h
        p=(org[0],org[1]+(delta if a=='y' else 0),org[2]+(delta if a=='z' else 0))
        sleeve+=ring(*p,d/2+3.4,d/2+.75,.75,a)
    sleeves[f'L05-{i+1:02d}']=sleeve
def centreline(points,r):
    path=[]
    bends=[]
    start=np.array(points[0],float)
    def line(a,b):
        if np.linalg.norm(b-a)>.0001:path.append(Edge.make_line(tuple(a),tuple(b)))
    for aa,bb,cc in zip(points,points[1:],points[2:]):
        a,b,c=[np.array(t,float) for t in (aa,bb,cc)]
        u,v=b-a,c-b
        l,n=np.linalg.norm(u),np.linalg.norm(v)
        u/=l;v/=n
        theta=math.acos(np.clip(np.dot(u,v),-1,1))
        trim=min(l*.48 if tuple(aa)!=tuple(points[0]) else l*.95,n*.48 if tuple(cc)!=tuple(points[-1]) else n*.95,r*math.tan(theta/2))
        q=b-u*trim
        line(start,q)
        start=b+v*trim
        path.append(Edge.make_tangent_arc(tuple(q),tuple(u),tuple(start)))
        bends.append(trim/math.tan(theta/2))
    line(start,np.array(points[-1]))
    return Wire(path),min(bends)
paths={}
rows=[]
for k,(name,src,dst,d,r,points) in R.items():
    w,bend=centreline(points,r)
    paths[k]=w
    rows.append([k,name,src,dst,d,round(w.length,3),round(bend,3),'open ends - coupon only'])
    print(k,name,round(w.length,2),round(bend,1),flush=True)
def screen():
    # The solid round envelope is the union of normal discs bounded by radius d/2.
    allrows=[]
    for k,w in paths.items():
        if 'partial' in sys.argv and k not in sys.argv:continue
        rad=R[k][3]/2
        tests={**s,**sleeves,**{l:p for l,p in paths.items() if l<k}}
        ext=[(bounds(e),e) for e in w.edges()]
        for t,p in tests.items():
            a=bounds(p)
            total=rad+(R[t][3]/2 if t in paths else 0)
            relevant=[e for b,e in ext if gap(b,a)<total+1.5]
            if not relevant:continue
            ds=min(e.distance_to(p) for e in relevant)-total
            allrows.append([k,t,ds])
            if ds<.39:print('Review',k,t,round(ds,4),flush=True)
        print('done',k,flush=True)
    table(V/('route_partial.csv' if 'partial' in sys.argv else 'route_gaps.csv'),['route','other','clearance_bound_mm'],allrows)
if __name__=='__main__' and 'screen' in sys.argv:screen()
outpath=ROOT/'cad/assembly/Eli_Belinde_routed.step'
colours=['#2385c9','#28a69d','#d57224','#e28b26','#009fc1','#cc5230','#dd5333','#aa7251','#a4795e','#7148a3','#266d68','#709342','#3d4049','#545054','#923d47']
route_modules=['Hydraulic envelopes','Phase two reserves','Instrument looms','Unwired load zones','Panel boots']
def deliver():
    models={}
    for k,w in paths.items():
        profile=Plane(origin=w.position_at(0),z_dir=w.tangent_at(0))*Circle(R[k][3]/2)
        q=sweep(profile,path=w,is_frenet=False)
        assert q.is_valid and len(q.solids())==1,k
        assert abs(q.volume/(math.pi*(R[k][3]/2)**2*w.length)-1)<1e-5,k
        models[k]=q.solids()[0]
    models.update(sleeves)
    mods=[]
    mesh=[]
    names={k:v['name'] for k,v in M.items()}
    names.update({k:v[0] for k,v in R.items()})
    names.update({k:'panel grommet' for k in sleeves})
    out={**s,**models}
    colour={k:'#'+palette[v['finish']] for k,v in M.items()}
    colour.update(dict(zip(paths,colours)))
    colour.update({k:'#222025' for k in sleeves})
    for i,title in enumerate(modules+route_modules,1):
        batch=[]
        for k,p in out.items():
            group=M[k]['module'] if k in M else 10+int(k[1:3])
            if group!=i:continue
            q=Pos(0,-16,32)*Rot(-90,0,0)*p
            q.label=k+' '+names[k]
            q.color=Color(colour[k])
            batch.append(q)
            if k not in M or k in [h[0] for h in holes]:
                vs,fs=p.tessellate(.045,.13)
                mesh.append((k,group,names[k],M[k]['finish'] if k in M else colour[k],[tuple(v) for v in vs],list(fs)))
        mods.append(Compound(label=f'M{i:02d} {title}',children=batch))
    addenda=[*mods[10:]]
    export_step(Compound(label='Route gauges',children=addenda),ROOT/'engineering/line_set.step')
    export_step(Compound(label='Routed dry configuration',children=mods),outpath)
    print('Exported',len(out),flush=True)
    with (CACHE/'studio-service.bin').open('rb') as f:base=pickle.load(f)
    with (CACHE/'routed.bin').open('wb') as f:pickle.dump([v for v in base if v[0] not in [h[0] for h in holes]]+mesh,f)
    table(ROOT/'bom/routes.csv',['id','scope','from_zone','to_zone','trial_OD','centreline_mm','min_trial_R','state'],rows)
    table(j/'penetrations.csv',['id','part','x','y','z','normal','trial_line_OD','bore'],[[k,*record,round(record[-1]+4.8,2)] for k,record in zip(sleeves,holes)])
    (j/'path_control_points.json').write_text(json.dumps(R,indent=2))
    read=import_step(outpath)
    evidence=[]
    for g in read.children:
        for part in g.children:
            k=part.label[:6]
            shape=Rot(90,0,0)*Pos(0,16,-32)*part
            err=max(abs(i-j) for i,j in zip(bounds(out[k]),bounds(shape)))
            vol=abs(part.volume/out[k].volume-1)
            evidence.append([k,part.is_valid,len(part.solids()),err,vol,part.volume])
            if err>.01 or vol>1e-4 or not part.is_valid:print('Issue',k,err,vol)
    assert sorted(r[0] for r in evidence)==sorted(out)
    table(V/'routed_readback.csv',['id','valid','bodies','bound_error_mm','relative_vol_error','volume_mm3'],evidence)
    (V/'routed_sha256.txt').write_text(hashlib.sha256(outpath.read_bytes()).hexdigest()+'  Eli_Belinde_routed.step\n')
    print('Reopened',len(evidence),flush=True)
    nearby=[]
    for k,q in sleeves.items():
        a=bounds(q)
        for t,p in {**s,**sleeves}.items():
            if k==t or gap(a,bounds(p))>2:continue
            v=common(q,p) if gap(a,bounds(p))<1e-6 else 0
            if v>1e-5:print("Boot",k,t,v)
            nearby.append([k,t,q.distance_to(p),v])
    table(V/'boot_gaps.csv',['boot','other','distance','common_mm3'],nearby)
if __name__=='__main__' and 'deliver' in sys.argv:deliver()
