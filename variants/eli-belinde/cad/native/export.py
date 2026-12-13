"""Generate in-memory components, inspect interfaces, and write the named exchange."""
from parts import *
import sys,itertools
def bounds(s):
    b=s.bounding_box()
    return [*b.min,*b.max]
def gap(a,b):
    return math.sqrt(sum(max(0,a[j]-b[j+3],b[j]-a[j+3])**2 for j in range(3)))
def common(a,b):
    from OCP.BRepAlgoAPI import BRepAlgoAPI_Common
    op=BRepAlgoAPI_Common(a.wrapped,b.wrapped)
    if not op.IsDone():raise RuntimeError("Boolean failure")
    return sum(abs(s.volume) for s in Compound(op.Shape()).solids())
def inspect_pairs(parts,filename):
    bb={k:bounds(s) for k,s in parts.items()}
    rows=[]
    for a,b in itertools.combinations(parts,2):
        g=gap(bb[a],bb[b])
        if g>2:continue
        if len(rows)%30==0:print('Pair',len(rows),a,b,flush=True)
        u,v=parts[a],parts[b]
        d=u.distance_to(v)
        vol=common(u,v) if all(min(bb[a][i+3],bb[b][i+3])-max(bb[a][i],bb[b][i])>1e-7 for i in range(3)) else 0
        rows.append((a,b,g,d,vol))
        if vol>1e-5:print("CLASH",a,b,round(vol,5),flush=True)
    with open(ROOT/"validation"/filename,"w",newline="") as f:
        w=csv.writer(f)
        w.writerow(["A","B","AABB_gap","distance_mm","common_mm3"])
        w.writerows(rows)
    print(len(parts),len(rows),sum(c[-1]>1e-5 for c in rows))
if __name__=="__main__":
    build()
    for k,(m,name,s,*_) in items.items():
        if not s.is_valid:print("INVALID",k,name)
    if "check" in sys.argv:inspect_pairs({k:v[2] for k,v in items.items()},"design.csv")
    if "publish" in sys.argv or "mesh" in sys.argv:
        import pickle
        meshes=[]
        manifest={}
        assembly=[]
        for m,n in enumerate(modules,1):
            group=[]
            for k,(mo,name,s,mat,process) in items.items():
                if mo!=m:continue
                vs,fs=s.tessellate(.045,.13)
                meshes.append((k,m,name,mat,[tuple(v) for v in vs],list(fs)))
                part=Pos(0,-16,32)*Rot(-90,0,0)*s
                part.label=s.label
                part.color=s.color
                group.append(part)
                manifest[k]=dict(module=m,name=name,finish=mat,process=process,volume=s.volume,centre=list(s.center(CenterOf.MASS)),OD_bounds=bounds(part),bounds=bounds(s),triangles=len(fs))
            sub=Compound(label=f"M{m:02d} {n}",children=group)
            assembly.append(sub)
            if "publish" in sys.argv:export_step(sub,ROOT/f"cad/step/M{m:02d}_{n}.step")
            print("Mesh",m,len(group),flush=True)
        with open(CACHE/"studio.bin","wb") as f:pickle.dump(meshes,f)
        (ROOT/"engineering/parts.json").write_text(json.dumps(manifest,indent=2))
        (ROOT/"engineering/drives.json").write_text(json.dumps(drives,indent=2))
        if "publish" in sys.argv:
            export_step(Compound(label="Eli Belinde",children=assembly),ROOT/"cad/assembly/Eli_Belinde_master.step")
            for k,pose in [("G09",Pos(0,0,207.06)*Rot(0,0,CLOCK)*Rot(180,0,0)),("S03",Pos(DIAL,-106.5,DZ)*Rot(-90,0,0))]:
                a=Pos(0,-16,32)*Rot(-90,0,0)*pose*ref(k)
                a.label="OD-"+k+" comparison only"
                export_step(a,ROOT/f"cad/step/OD-{k}_comparison.step")
            print("Export done")
