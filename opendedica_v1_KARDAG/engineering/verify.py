"""Independent development geometry verifier. No build output is modified.

python -B engineering/verify.py parts --family water
python -B engineering/verify.py parts TC-C15 TC-C38
python -B engineering/verify.py assembly --jobs 4
python -B engineering/verify.py report
"""
import os, sys, json, re, io, itertools, math, csv, hashlib, shutil, time
import argparse, traceback, tempfile, copy
from collections import Counter, defaultdict
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor, as_completed
sys.dont_write_bytecode = True
TOP=Path(__file__).resolve().parents[1]
E=TOP/'engineering'
R=TOP/'raised'
A=TOP/'assembly'
OUT=A/'checks'
TMP=Path(os.environ.get("KARDAG_TMP",tempfile.gettempdir()))
os.environ.update(TEMP=str(TMP),TMP=str(TMP),OPENBLAS_NUM_THREADS="1",OMP_NUM_THREADS="1",MKL_NUM_THREADS="1")
from OCP.Font import Font_FontMgr
from OCP.TCollection import TCollection_AsciiString as String
Font_FontMgr.GetInstance_s().AddFontAlias(String("singleline"),String("Relief SingleLine CAD"))
from OCP.BRepAdaptor import BRepAdaptor_Surface
from OCP.BRepBndLib import BRepBndLib
from OCP.BRepCheck import BRepCheck_Analyzer
from OCP.BRepExtrema import BRepExtrema_DistShapeShape
from OCP.BRepGProp import BRepGProp
from OCP.GProp import GProp_GProps
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common
from OCP.BRep import BRep_Builder
from OCP.BRepTools import BRepTools
from OCP.TopoDS import TopoDS,TopoDS_Compound,TopoDS_Shape
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_SOLID,TopAbs_FACE
from OCP.STEPControl import STEPControl_Reader
from OCP.Bnd import Bnd_Box
from OCP.IFSelect import IFSelect_RetDone
from OCP.gp import gp_Trsf,gp_Dir,gp_Ax1,gp_Pnt,gp_Vec
from OCP.TopLoc import TopLoc_Location

def read(f):
    return f.read_text(encoding="utf-8-sig")
def js(f):
    return json.loads(read(f))
def write(f, s):
    f.parent.mkdir(parents=True,exist_ok=True)
    tmp=f.with_suffix(f.suffix+".pending")
    tmp.write_text(s,encoding="utf-8")
    tmp.replace(f)
def dump(f,v):
    write(f,json.dumps(v,indent=2,ensure_ascii=False,allow_nan=False)+"\n")
def sha(f):
    return hashlib.sha256(f.read_bytes()).hexdigest()
def registry():
    with (R/"parts_delta.csv").open(encoding="utf-8-sig") as h:
        return {r["part_no"]:r for r in csv.DictReader(h) if r["scope"]=="active"}
def features(s,kind=TopAbs_FACE):
    it=TopExp_Explorer(s,kind)
    while it.More():
        yield it.Current()
        it.Next()
def bbox(s):
    b=Bnd_Box()
    BRepBndLib.AddOptimal_s(s,b,False,False)
    return list(map(float,b.Get()))
def joined(items):
    a=TopoDS_Compound()
    b=BRep_Builder()
    b.MakeCompound(a)
    for s in items:
        b.Add(a,s)
    return a
def roundv(v,n=7):
    return [round(x,n) for x in v]
def delta(a,b):
    return max(abs(x-y) for x,y in zip(a,b,strict=True))
def bounds_gap(a,b):
    return math.hypot(*(max(0,a[i]-b[i+3],b[i]-a[i+3]) for i in range(3)))
def readstep(f):
    step=STEPControl_Reader()
    if step.ReadFile(str(f))!=IFSelect_RetDone or not step.TransferRoots():
        raise ValueError("STEP read "+f.name)
    return step.OneShape()
def geometry(s,detail=True):
    p=GProp_GProps()
    BRepGProp.VolumeProperties_s(s,p)
    row=dict(box=roundv(bbox(s)),volume=round(p.Mass(),7),centre=roundv(p.CentreOfMass().Coord()),
        solids=sum(1 for _ in features(s,TopAbs_SOLID)),valid=BRepCheck_Analyzer(s).IsValid())
    if detail:
        prop=GProp_GProps()
        BRepGProp.SurfaceProperties_s(s,prop)
        row["area"]=round(prop.Mass(),7)
        row["faces"]=dict(Counter(BRepAdaptor_Surface(TopoDS.Face_s(f)).GetType().name.split("_")[-1] for f in features(s)))
    return row
def diffs(a,b):
    return dict(bounds_mm=round(delta(a["box"],b["box"]),8),volume_mm3=round(abs(a["volume"]-b["volume"]),8),
                centre_mm=round(delta(a["centre"],b["centre"]),8),solids=abs(a["solids"]-b["solids"]))
def check_transfer(a,b):
    q=diffs(a,b)
    return q["bounds_mm"]<=.1 and q["centre_mm"]<=.1 and q["volume_mm3"]<=max(.01,abs(a["volume"])*1e-5) and q["solids"]==0
def meshstats(f,b):
    import numpy as np
    import trimesh
    mesh=trimesh.load_mesh(f,process=False)
    coords=np.asarray(mesh.vertices)
    vertices,rev=np.unique(coords,axis=0,return_inverse=True)
    triangles=rev.reshape(-1)[mesh.faces]
    edges=triangles[:,[0,1,1,2,2,0]].reshape((-1,2))
    lo,hi=edges.min(1),edges.max(1)
    encoded=lo.astype(np.int64)*len(vertices)+hi
    _,direction,n=np.unique(encoded,return_inverse=True,return_counts=True)
    signs=np.bincount(direction.reshape(-1),weights=np.where(edges[:,0]<edges[:,1],1.,-1.))
    degenerate=(mesh.area_faces<=1e-14).sum()
    box=mesh.bounds.ravel().tolist()
    return dict(vertices=int(len(vertices)),facets=int(len(triangles)),bounds=roundv(box),bounds_error_mm=round(float(delta(box,b["box"])),7),
        open_edges=int((n==1).sum()),nonmanifold=int((n>2).sum()),winding_errors=int(((n==2)&(signs!=0)).sum()),
        degenerate=int(degenerate),volume=round(float(mesh.volume),7),
        volume_error_pct=round(float(100*abs(mesh.volume-b["volume"])/max(1e-12,b["volume"])),6))
def review_path(k):
    return R/k/"verify"/"independent.json"
def record_issue(row,kind,why):
    row["findings"].append(dict(category=kind,issue=why))
def part_instructions(k):
    text=read(R/k/"input"/"INPUT.md")
    return [re.sub(r"^\d+\. ","",t) for t in text.split("## Feature and verification sequence")[1].split("## Acceptance checks")[0].strip().splitlines() if t.strip()]
def compare_intent(row,k,logs):
    plan=part_instructions(k)
    ops=" ".join(w["operation"]+" "+str(w["detail"]) for w in logs).lower()
    cues={"extrusion":r"extrud|prism|sweep","revolution":r"revol|\bturn(ed)?\b|lathe",
        "fillet":r"fillet|round|radius|radi[iu]|blend|\br\d","chamfer":r"chamfer|bevel",
        "bore":r"bore|drill|hole|aperture|socket|clearance|cut|port|slot|counter",
        "hollow":r"shell|hollow|cavity|pocket|inner|inside|well|tube|wall|liner|subtract",
        "pattern":r"pattern|replic|array|mirror|repeat|instances|occurrences|copies|paired|series"}
    row["plan_comparison"]=[]
    for phrase in plan:
        planned=[k for k,v in cues.items() if re.search(v,phrase,re.I)]
        absent=[name for name in planned if not re.search(cues[name],ops)]
        row["plan_comparison"].append(dict(step=phrase,indicators=planned,no_text_evidence=absent))
    if not logs:
        record_issue(row,"model_error","Empty operation log")
    if len(logs)>0 and all(re.fullmatch(r"box|boolean|add|subtract|union|cut",v["operation"].strip(),re.I) for v in logs):
        record_issue(row,"model_error","Only primitives and Boolean operations logged")
def perturb(p,key):
    changed=copy.deepcopy(p)
    if "[" in key:
        field,key_index=key.split("[",1)
        idx=int(key_index.rstrip("]"))
    else:
        field,idx=key,-1
    old=changed[field]
    a=old[idx] if isinstance(old,list) else old
    inc=1 if re.search(r"qty|count|number|segments|copies",field,re.I) else .125
    if isinstance(old,list):
        old[idx]=a+inc
    else:
        changed[field]=a+inc
    return changed,a,a+inc
def generate(module,k,p):
    logs=[]
    def logger(operation,detail):
        logs.append(dict(operation=str(operation),detail=str(detail)))
    occurrences=module.build(k,copy.deepcopy(p),logger)
    solids=[shape.wrapped for _,shape in occurrences]
    merged=joined(solids)
    return merged,logs,{str(suffix):shape.wrapped for suffix,shape in occurrences}
def onepart(k,family,module,keys,temp):
    row={"id":k,"family":family,"findings":[],"changes":[]}
    src=R/k/"cad"
    path=temp/k
    try:
        shutil.copytree(src,path)
        files=[path/(k+ext) for ext in [".step",".stl"]]+[path/i for i in ["features.json","params.json","build.py"]]
        row["hashes"]={f.name:sha(f) for f in files}
        row["generator_sha256"]=sha(Path(module.__file__))
        p=js(path/"params.json")["parameters"]
        baseline=js(R/k/"input"/"params.json")["parameters"]
        row["different_inputs"]={q:[baseline.get(q),p.get(q)] for q in sorted(set(baseline)|set(p)) if baseline.get(q)!=p.get(q)}
        logs=js(path/"features.json")
        row["features"]=logs
        compare_intent(row,k,logs)
        nominal,replayed,units=generate(module,k,p)
        row["occurrences"]={suffix:geometry(shape,False) for suffix,shape in units.items()}
        check_beds(row,k,units,path)
        row["nominal"]=x=geometry(nominal)
        row["log_replay"]=json.loads(json.dumps(replayed))==logs
        if not row["log_replay"]:
            record_issue(row,"model_error","Replay operation log differs from saved features")
            row["replayed_features"]=replayed
        if not x["valid"] or x["solids"]<1 or x["volume"]<=0:
            record_issue(row,"model_error","Invalid nominal shape or mass")
        row["step"]=y=geometry(readstep(path/(k+".step")))
        row["step_vs_replay"]=diffs(x,y)
        if not check_transfer(x,y) or not y["valid"]:
            record_issue(row,"model_error","STEP transfer comparison or BRep validity failed")
        row["stl"]=z=meshstats(path/(k+".stl"),x)
        if max(z[q] for q in ["open_edges","nonmanifold","winding_errors","degenerate"]) or z["bounds_error_mm"]>.1 or z["volume"]<=0:
            record_issue(row,"model_error","STL topology, winding, bounds or signed volume failed")
        for key in keys:
            c={"key":key}
            row["changes"].append(c)
            try:
                edited,c["from"],c["to"]=perturb(p,key)
                alt,_,_=generate(module,k,edited)
                c["observed"]=obj=geometry(alt)
                c["delta"]=diffs(x,obj)
                c["different"]=any(v>1e-6 for v in c["delta"].values()) or abs(obj["area"]-x["area"])>1e-6 or obj["faces"]!=x["faces"]
                if not c["different"] or not obj["valid"] or obj["volume"]<=0 or obj["solids"]!=x["solids"]:
                    record_issue(row,"model_error","Invalid, unchanged or topology-changing trial "+key)
            except Exception as ex:
                c["error"]=traceback.format_exc()
                record_issue(row,"model_error","Cannot regenerate "+key+" "+str(ex)[:130])
        if not keys:
            record_issue(row,"check_error","No key parameter supplied")
    except Exception as ex:
        row["error"]=traceback.format_exc()
        record_issue(row,"check_error","Unfinished test "+str(ex)[:180])
    dump(review_path(k),row)
    print(k, "FAIL" if row["findings"] else "measured",*[a["issue"] for a in row["findings"]],flush=True)
    return row
def parts(args):
    with tempfile.TemporaryDirectory(prefix="independent_",dir=TMP) as td:
        t=Path(td)
        shutil.copytree(E,t/"engineering",ignore=shutil.ignore_patterns("__pycache__","*.bak"))
        (t/"concept"/"kardag").mkdir(parents=True,exist_ok=True)
        for asset in (TOP/"concept"/"kardag").glob("*.svg"):
            shutil.copy2(asset,t/"concept"/"kardag"/asset.name)
        sys.path[:0]=[str(t/"engineering"),str(t)]
        for family in ([args.family] if args.family else ["enclosure","water"]):
            f=t/"engineering"/(family+".json")
            if not f.is_file():
                print("Waiting for",f.name)
                continue
            family_keys=js(f)
            module=__import__(family)
            for k,keys in family_keys.items():
                if args.ids and k not in args.ids:
                    continue
                if not (R/k/"cad"/(k+".stl")).exists():
                    print("Pending",k)
                    continue
                if args.resume and review_path(k).exists():
                    prior=js(review_path(k))
                    if prior.get("generator_sha256")==sha(Path(module.__file__)) and prior.get("hashes") and all(sha(R/k/"cad"/n)==v for n,v in prior["hashes"].items()) and not prior["findings"]:
                        print("Unchanged",k)
                        continue
                onepart(k,family,module,[keys] if isinstance(keys,str) else keys,t)
def moved(s,axis,angle,origin=(0,0,0)):
    t=gp_Trsf()
    t.SetRotation(gp_Ax1(gp_Pnt(*origin),gp_Dir(*axis)),math.radians(angle))
    return s.Moved(TopLoc_Location(t))
def shifted(s,offset):
    t=gp_Trsf()
    t.SetTranslation(gp_Vec(*offset))
    return s.Moved(TopLoc_Location(t))
def check_beds(row,k,units,path):
    process=registry()[k]["printer_or_source"]
    if process not in ("K1C","Kobra Max 3"):
        return
    limits=[210,210,245] if process=="K1C" else [410,410,495]
    rot={"C11":("x",0),"C12":("y",-90),"C13":("y",90),"C15":("x",-90),"C27":("x",0),
         "C28":("x",0),"C31":("x",-90),"C33":("x",180),"C34":("y",90)}
    axis,angle=rot.get(k[3:],("x",90))
    row["bed"]={}
    for label,shape in units.items():
        if k=="TC-C15" and row["bed"]:
            break
        f=path/f"{k}_{label}_bed.stl"
        if not f.exists():
            record_issue(row,"model_error","Missing bed mesh "+f.name)
            continue
        q=moved(shape,(1,0,0) if axis=="x" else (0,1,0),angle)
        if k=="TC-C32":
            q=moved(q,(0,0,1),45)
        orig=bbox(q)
        dims=[orig[i+3]-orig[i] for i in range(3)]
        data=meshstats(f,dict(box=[0,0,0]+dims,volume=row["occurrences"][label]["volume"]))
        spare=roundv([a-b for a,b in zip(limits,dims)])
        row["bed"][label]=dict(mesh=data,sha256=sha(f),dimensions=roundv(dims),spare=spare)
        if min(spare)<0:
            record_issue(row,"package_conflict",f"Bed {dims} exceeds {limits}")
        if max(data[q] for q in ["open_edges","nonmanifold","winding_errors","degenerate"]) or data["bounds_error_mm"]>.1 or data["volume"]<=0:
            record_issue(row,"model_error","Bed mesh "+label+" mounting or topology")
def xcaf(path):
    from OCP.TDocStd import TDocStd_Document
    from OCP.TCollection import TCollection_ExtendedString
    from OCP.TDF import TDF_Label,TDF_LabelSequence
    from OCP.TDataStd import TDataStd_Name
    from OCP.XCAFDoc import XCAFDoc_DocumentTool
    from OCP.STEPCAFControl import STEPCAFControl_Reader
    doc=TDocStd_Document(TCollection_ExtendedString("XCAF"))
    st=XCAFDoc_DocumentTool.ShapeTool_s(doc.Main())
    rdr=STEPCAFControl_Reader()
    rdr.SetNameMode(True)
    rdr.SetColorMode(False)
    if rdr.ReadFile(str(path))!=IFSelect_RetDone or not rdr.Transfer(doc):
        raise ValueError(path)
    out={}
    def visit(parent=None,pose=TopLoc_Location()):
        seq=TDF_LabelSequence()
        if parent is None:
            st.GetFreeShapes(seq)
        else:
            st.GetComponents_s(parent,seq)
        for i in range(1,seq.Length()+1):
            label=seq.Value(i)
            if st.IsReference_s(label):
                ref=TDF_Label()
                st.GetReferredShape_s(label,ref)
                tr=pose*st.GetLocation_s(label)
            else:
                ref,tr=label,pose
            if st.IsAssembly_s(ref):
                visit(ref,tr)
            else:
                name=TDataStd_Name()
                if not ref.FindAttribute(TDataStd_Name.GetID_s(),name):
                    raise ValueError("missing label")
                key=String(name.Get()).ToCString()
                if key in out:
                    raise ValueError("duplicate leaf "+key)
                out[key]=st.GetShape_s(ref).Moved(tr)
    visit()
    return out
def main():
    parser=argparse.ArgumentParser(description=__doc__)
    cmd=parser.add_subparsers(dest="mode",required=True)
    sub=cmd.add_parser("parts")
    sub.add_argument("ids",nargs="*")
    sub.add_argument("--family",choices=["enclosure","water"])
    sub.add_argument("--resume",action="store_true")
    sub=cmd.add_parser("assembly")
    sub.add_argument("--jobs",type=int,default=4)
    sub.add_argument("--reuse",action="store_true")
    sub.add_argument("--all-gaps",action="store_true")
    cmd.add_parser("interfaces")
    cmd.add_parser("capacity")
    cmd.add_parser("report")
    args=parser.parse_args()
    if args.mode=="parts":
        parts(args)
    elif args.mode=="assembly":
        assembly(args)
    elif args.mode=="interfaces":
        interfaces()
    elif args.mode=="capacity":
        refresh_capacity()
    elif args.mode=="report":
        report()
# Workers read BRep copies of individually located STEP occurrences. No use of
# exporter placement lists or clash results. Every pair gets a lower bound.
from functools import lru_cache
@lru_cache(None)
def loadbrep(path):
    shape=TopoDS_Shape()
    BRepTools.Read_s(shape,io.BytesIO(Path(path).read_bytes()),BRep_Builder())
    return shape
def pair_test(args):
    a,b,folder,broad,penetration=args
    t=time.monotonic()
    out=dict(a=a,b=b,bound=round(broad,7),distance=None,common=None,check="exact")
    try:
        files=[str(folder/(n+".brep")) for n in (a,b)]
        sa,sb=narrowed(*files) if broad>1e-5 else tuple(map(loadbrep,files))
        gap=BRepExtrema_DistShapeShape(sa,sb)
        if not gap.IsDone() or gap.Value()<broad-1e-5:
            raise ValueError('distance failed')
        out['distance']=round(gap.Value(),8)
        if gap.Value()>1e-7:
            out.update(common=0.,check="separated")
        elif penetration<=0:
            out.update(common=0.,check="tangent bounding planes")
        else:
            calc=BRepAlgoAPI_Common(sa,sb)
            if not calc.IsDone():
                raise ValueError("Boolean common failed")
            common=calc.Shape()
            prop=GProp_GProps()
            BRepGProp.VolumeProperties_s(common,prop)
            v=prop.Mass()
            if not m_finite(v) or v<0 or not BRepCheck_Analyzer(common).IsValid():
                out['raw_volume']=v if m_finite(v) else None
                raise ValueError("invalid common")
            out.update(common=round(v,10),check="BRep intersection")
    except Exception as ex:
        out.update(check="check_error",reason=str(ex)[:200])
    out["seconds"]=round(time.monotonic()-t,3)
    return out
def m_finite(value):
    return math.isfinite(value)
def subpairs(shapes,m,folder,args):
    signatures={}
    cache=OUT/"pair_history.jsonl"
    prior={}
    if args.reuse and cache.is_file():
        for line in read(cache).splitlines():
            try:
                v=json.loads(line)
                if v["check"]!="check_error":
                    prior[v["fingerprint"]]=v
            except (json.JSONDecodeError,KeyError):
                pass
    for label,shape in shapes.items():
        stream=io.BytesIO()
        BRepTools.Write_s(shape,stream)
        raw=stream.getvalue()
        signatures[label]=hashlib.sha256(raw).hexdigest()
        (folder/(label+".brep")).write_bytes(raw)
    pairs=[]
    todo=[]
    reg=registry()
    for a,b in itertools.combinations(sorted(shapes),2):
        x,y=m[a]["box"],m[b]["box"]
        g=bounds_gap(x,y)
        pen=min(min(x[i+3],y[i+3])-max(x[i],y[i]) for i in range(3))
        key=f"{a} {b} {signatures[a]} {signatures[b]}"
        if key in prior:
            pairs.append(prior[key])
            continue
        priority=0 if pen>0 else 1 if g<=.001 else 2 if g<10 else 3
        hot=any(n=="OD-H11" for n in (a,b)) and any(reg.get(n[:6],{}).get("printer_or_source") in ("K1C","Kobra Max 3") for n in (a,b))
        if not args.all_gaps and g>10 and not hot:
            pairs.append(dict(a=a,b=b,bound=round(g,7),distance=None,common=0.,check="box separation",seconds=0.))
        else:
            todo.append((priority,g,key,(a,b,folder,g,pen)))
    print("Occurrences",len(shapes),"pairs",len(pairs)+len(todo),"exact queue",len(todo),flush=True)
    with ProcessPoolExecutor(max_workers=args.jobs) as pool,cache.open("a",encoding="utf-8",buffering=1) as journal:
        pending={pool.submit(pair_test,params):key for _,_,key,params in sorted(todo)}
        for i,f in enumerate(as_completed(pending),1):
            v=f.result()
            v["fingerprint"]=pending[f]
            journal.write(json.dumps(v)+"\n")
            pairs.append(v)
            if v["check"]=="check_error" or v["common"] or i%200==0:
                print(i,v["a"],v["b"],v["common"],v["check"],flush=True)
    for row in pairs:
        row.pop("fingerprint",None)
        if row["check"]=="check_error":
            row["status"]="check_error"
        elif row["common"]>0:
            row["status"]="package_conflict" if row["a"].startswith("OD-") and row["b"].startswith("OD-") else "model_error"
        else:
            row["status"]="no positive common measured"
    pairs.sort(key=lambda r:(r["a"],r["b"]))
    with (OUT/"pairs.csv").open("w",encoding="utf-8",newline="") as file:
        w=csv.DictWriter(file,fieldnames="a b bound distance common check status seconds reason raw_volume".split())
        w.writeheader()
        w.writerows(pairs)
    return pairs
def weighted(entries):
    weight=sum(w for w,p in entries)
    return weight,[sum(w*p[i] for w,p in entries)/weight for i in range(3)]
def tip_screen(parts):
    # Geometry-weight proxies only. Independent tank and drawer do not brace machine.
    dock={"TC-C06","TC-C29","TC-C37","TC-F18","TC-W02","TC-W03","TC-W04","TC-W05","TC-W06","TC-W07","TC-W08","TC-W09"}
    groups={"machine":[],"dock":[],"drawer":[]}
    for n,p in parts.items():
        if p["volume"]<=0:
            continue
        kind="dock" if n[:6] in dock else "drawer" if n[:6]=="TC-W19" else "machine"
        groups[kind].append((n,p["volume"]/1e6,p["centre"]))
    scenarios=[]
    for angle in range(-55,11,5):
        translated=[]
        for n,w,p in groups["machine"]:
            x,y,z=p
            if n[:6]=="OD-G10":
                c,s=math.cos(math.radians(angle)),math.sin(math.radians(angle))
                x,z=c*x+s*(z-32),32+c*(z-32)-s*x
            translated.append((w,[x,y,z]))
        wt,cen=weighted(translated)
        lever=min(110-abs(cen[0]),cen[2]+295,90-cen[2])
        h=parts["OD-G10"]["box"][4]+33 if "OD-G10" in parts else 224.311029
        scenarios.append(dict(rotation_deg=angle,machine_proxy_kg=round(wt,5),centre=roundv(cen),
          arm_mm=round(lever,4),tip_deg=round(math.degrees(math.atan2(lever,cen[1]+33)),5),
          horizontal_force_per_machine_kg_N=round(9.81*lever/h,6)))
    results={"assumption":"Solid geometric volume weighted at uniform 1 g/cm3 for a sensitivity screen. No donor masses or actual locking forces. Separate contact sets.",
        "machine_lock":scenarios,"modules":{}}
    for key,water,span_x,span_z in [
        ("dock",[-36,124.27,-328.5],[-114,42],[-344.5,-312.5]),
        ("drawer",[-22,-22.2,-108],[-99,55],[-300,84])]:
        local=groups[key]
        if not local:continue
        entries=[]
        for fill in (0,1):
            wt,c=weighted([(w,p) for _,w,p in local]+[(fill,water)])
            lever=min(c[0]-span_x[0],span_x[1]-c[0],c[2]-span_z[0],span_z[1]-c[2])
            entries.append(dict(litres=fill,proxy_kg=round(wt,5),centre=roundv(c),arm_mm=round(lever,5),
               tip_deg=round(math.degrees(math.atan2(lever,c[1]+33)),5)))
        results["modules"][key]=entries
    results["mass_proxy_groups"]={k:[n for n,w,p in rows] for k,rows in groups.items()}
    return results

def structure(shapes,info):
    refs=js(TOP/"skeleton"/"manifest.json")
    if refs["step_sha256"]!=sha(TOP/"skeleton"/"skeleton.step"):
        raise ValueError("reference changed")
    reg=registry()
    live={k:r for k,r in refs["geometry"].items() if k.startswith("OD-") and k[:6] in reg}
    expected={k:r["bbox"] for k,r in live.items()}
    raw=live["OD-E02"]["bbox"]
    expected["OD-E02"]=[raw[2]+29.435264,raw[1]+12.265750,-raw[3]-155.349650,
                        raw[5]+29.435264,raw[4]+12.265750,-raw[0]-155.349650]
    r={"findings":[],"placement":[],"skipped":[]}
    for k,v in reg.items():
        if not k.startswith("TC-") or v["printer_or_source"] in ["Assembly","Integrated"] or k=="TC-W17":
            continue
        f=review_path(k)
        if not f.is_file() or "occurrences" not in js(f):
            r["skipped"].append(k)
            continue
        check=js(f)
        if check["hashes"][k+".step"]!=sha(R/k/"cad"/(k+".step")):
            record_issue(r,"check_error","Stale occurrence survey "+k)
        for suffix,d in check["occurrences"].items():
            name=k+"_"+suffix
            expected[name]=d["box"]
            if name in info and not check_transfer(d,info[name]):
                record_issue(r,"model_error","Imported assembly transfer "+name)
    for n in sorted(set(expected)^set(info)):
        record_issue(r,"model_error" if n[:6] not in r["skipped"] else "check_error",
            "Missing assembly leaf "+n if n not in info else "Unaccounted leaf "+n)
    for n in sorted(set(expected)&set(info)):
        d=delta(info[n]["box"],expected[n])
        r["placement"].append(dict(name=n,expected=expected[n],max_error_mm=round(d,7)))
        if d>.1:record_issue(r,"model_error","Placement "+n+" "+str(d))
        if not info[n]["valid"] or info[n]["volume"]<=0:
            record_issue(r,"package_conflict" if n.startswith("OD-") else "model_error","Non-valid occurrence "+n)
    r["envelope"]=env=[f(v["box"][i] for v in info.values()) for i,f in enumerate([min]*3+[max]*3)]
    r["static_no_handle"]=[f(v["box"][i] for n,v in info.items() if not n.startswith("OD-G10")) for i,f in enumerate([min]*3+[max]*3)]
    r["independent_cg"]=tip_screen(info)
    for n,v in info.items():
        if n[:6] in ["OD-E01","OD-E02"] and v["box"][0]<70:
            record_issue(r,"package_conflict",n+" outside electrical zone")
        if n.startswith("TC-W") and v["box"][3]>=59:
            record_issue(r,"package_conflict",n+" crosses x=59 wet boundary")
    return r

def verify_subsets(info):
    # These named selections are design views. Re-compare each occurrence
    # against the installed assembly, with a separate read for each subset.
    reg=registry()
    for k,v in reg.items():
        if not k.startswith("TC-") or v["printer_or_source"]!="Assembly":
            continue
        base=R/k/"cad"
        path=base/(k+".step")
        row=dict(id=k,findings=[])
        if not path.exists():
            record_issue(row,"model_error","No subset STEP")
        else:
            row["sha256"]=sha(path)
            expected={t["detail"] for t in js(base/"features.json") if t["operation"]=="place"}
            if k=="TC-000" and sha(A/"KARDAG.step")==row["sha256"]:
                data=info
            else:
                data={n:geometry(s,False) for n,s in xcaf(path).items()}
            row["members"]=sorted(data)
            if set(data)!=expected:
                record_issue(row,"model_error","Placement labels differ "+str(sorted(set(data)^expected)))
            for n,p in data.items():
                if n not in info or not check_transfer(p,info[n]):
                    record_issue(row,"model_error","Subset pose mismatch "+n)
        dump(review_path(k),row)
    k="TC-W24"
    p=js(R/k/"cad"/"params.json")["parameters"]
    g=js(TOP/"skeleton"/"manifest.json")["geometry"]
    drains=[g[f"HP_BASE_DRAIN_{i}"]["bbox"] for i in (1,2)]
    margins=[min(b[i]-p[key][0],p[key][1]-b[3+i]) for b in drains for i,key in [(0,"clear_inside_x_mm"),(2,"clear_inside_z_mm")]]
    row=dict(id=k,margins=margins,findings=[],note="Integral datum, no separate material or mesh")
    if min(margins)<0 or p["added_volume_ml"] or any(k in n for n in info):
        record_issue(row,"model_error","W24 coverage or duplicate body")
    dump(review_path(k),row)
def assembly(args):
    OUT.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="placed_",dir=TMP) as td:
        t=Path(td)
        path=t/"KARDAG.step"
        shutil.copy2(A/path.name,path)
        shapes=xcaf(path)
        print("STEP read",len(shapes),flush=True)
        info={n:geometry(s,False) for n,s in shapes.items()}
        dump(OUT/"occurrences.json",info)
        review=structure(shapes,info)
        review["sha256"]=sha(path)
        dump(OUT/"placement.json",review)
        pairs=subpairs(shapes,info,t,args)
        review=structure(shapes,info)
        review['sha256']=sha(path)
        review["pair_count"]=len(pairs)
        review["pair_classes"]=dict(Counter(q["status"] for q in pairs))
        review["positive"]=[q for q in pairs if q["common"]]
        review["errors"]=[q for q in pairs if q["check"]=="check_error"]
        reg=registry()
        heat=[q for q in pairs if "OD-H11" in [q["a"],q["b"]] and any(reg[n[:6]]["printer_or_source"] in ("K1C","Kobra Max 3") for n in (q["a"],q["b"]))]
        review["hot_check"]=heat
        for q in heat:
            if q["distance"] is None or q["distance"]<10:
                record_issue(review,"package_conflict","Heater gap "+str(q))
        dump(OUT/"placement.json",review)
        verify_subsets(info)
        print("Assembly",review["pair_classes"],"findings",review["findings"])
# For disjoint AABBs only, prune face pairs conservatively using a witnessed
# upper bound from actual CAD faces. No pair with overlapping bounds is pruned.
@lru_cache(None)
def byface(path):
    import numpy as np
    seq=list(features(loadbrep(path)))
    ranges=[]
    for f in seq:
        b=Bnd_Box()
        BRepBndLib.Add_s(f,b,False)
        ranges.append(list(b.Get()))
    return seq,np.asarray(ranges,dtype=float)
def narrowed(path1,path2):
    import numpy as np
    f,x=byface(path1)
    g,y=byface(path2)
    if max(len(f),len(g))<24:
        return loadbrep(path1),loadbrep(path2)
    def distance(a,b):
        d=np.maximum(a[:,None,:3]-b[None,:,3:],b[None,:,:3]-a[:,None,3:])
        return np.sum(np.maximum(d,0)**2,axis=-1)
    best=float("inf")
    for i in range(0,len(f),96):
        mat=distance(x[i:i+96],y)
        u,v=map(int,np.unravel_index(int(np.argmin(mat)),mat.shape))
        if mat[u,v]<best:
            best=float(mat[u,v])
            pick=(f[i+u],g[v])
    sample=BRepExtrema_DistShapeShape(*pick)
    if not sample.IsDone():
        return loadbrep(path1),loadbrep(path2)
    upper=sample.Value()+1e-5
    keep1=np.zeros(len(f),bool)
    keep2=np.zeros(len(g),bool)
    for i in range(0,len(f),96):
        keep=distance(x[i:i+96],y)<=upper*upper
        keep1[i:i+96]=np.any(keep,axis=1)
        keep2|=np.any(keep,axis=0)
    return joined([s for s,ok in zip(f,keep1) if ok]),joined([s for s,ok in zip(g,keep2) if ok])

def precision_mass(s):
    pr=GProp_GProps()
    BRepGProp.VolumeProperties_s(s,pr,1e-8)
    return pr.Mass()
def interfaces():
    from OCP.BRepPrimAPI import BRepPrimAPI_MakeBox
    from OCP.BRepAlgoAPI import BRepAlgoAPI_Cut
    from OCP.GeomAbs import GeomAbs_Cylinder
    stage=OUT/"interfaces.json"
    f=A/"KARDAG.step"
    out=dict(sha256=sha(f),findings=[],fill={},angular=[],gauge=[],drawer=[])
    with tempfile.TemporaryDirectory(prefix="interfaces_",dir=TMP) as temp:
        path=Path(temp)/f.name
        shutil.copy2(f,path)
        scene=xcaf(path)
        shapes=defaultdict(list)
        for n,o in scene.items():shapes[n[:6]].append(o)
        def get(code):return joined(shapes[code])
        fill_volumes(out,get)
        print("Measured cavity sections",out["fill"],flush=True)
        # Cylindrical face axes are located separately from the sketch locations.
        def candidates(code,axis):
            points=[]
            for face in features(get(code)):
                env=BRepAdaptor_Surface(TopoDS.Face_s(face))
                if env.GetType()!=GeomAbs_Cylinder:continue
                cyl=env.Cylinder()
                d=cyl.Axis().Direction().Coord()
                loc=cyl.Location().Coord()
                if abs(d[axis])>.9999999:
                    points.append([2*cyl.Radius(),*[v for j,v in enumerate(loc) if j!=axis]])
            return points
        def check(code,axis,nominal):
            points=candidates(code,axis)
            for want in nominal:
                measured=min(points,key=lambda v:delta(v,want),default=None)
                error=delta(want,measured) if measured else None
                out["gauge"].append(dict(part=code,axis="XYZ"[axis],nominal=want,measured=roundv(measured) if measured else None,max_error=error))
                if error is None or error>.1:record_issue(out,"model_error",f"{code} {want} vs {measured}")
        for code in ["OD-C01","TC-C15","TC-C38"]:
            check(code,1,[[3.4,x,z] for x,z in itertools.product([-110,110],[-295,90])])
        check("OD-C01",1,[[8,-80,z] for z in [-120,-230]])
        check("TC-C11",1,[[3.4,x,-282] for x in [-95,-81,81,95]])
        check("TC-C11",2,[[12,x,30] for x in [-100,-84,95]])
        for code,sign in [("TC-C17",-1),("TC-C18",1)]:
            check(code,1,[[3.4,x*sign,77] for x in [85,95]])
        for code in ["TC-C12","TC-C13"]:
            check(code,0,[[3.4,10,z] for z in [-262,-15,62]])
        check("TC-C31",1,[[diam,x,z] for x,z in [(-90,-293),(90,-293),(65,-60),(65,-210)] for diam in (3.4,6.5)])
        check("TC-C34",0,[[15,178.77925,-61.10185],[15,152.16715,-56.35885],[15,125.69205,-61.58445],
            [4,165.50065,-64.29415],[4,139.51725,-64.35095]])
        check("TC-W26",1,[[8,-80,z] for z in [-120,-230]])
        # Complete linear sweep of conservative body and pull rectangles.
        # All occurrences are compared, including plate, feet, dry frame and W18.
        drawer=get("TC-W19")
        out["drawer_positions"]={str(d):roundv(bbox(shifted(drawer,(0,0,d)))) for d in [0,.01,64,174,400,401]}
        for n,s in scene.items():
            if n.startswith("TC-W19"):continue
            b=bbox(s)
            # Test the Cartesian corridor of the two rectangles. Their union
            # over the translation covers all intermediate rigid poses.
            bound=min(bounds_gap(b,[-99,-33,-300,55,-7,485]),bounds_gap(b,[-62,-29,84,18,-11,499]))
            test=dict(label=n,sweep_bound=round(bound,7))
            if bound<=1e-6:
                test["sample_distances"]={}
                for dz in [0,.01,64,174,400,401]:
                    ds=BRepExtrema_DistShapeShape(shifted(drawer,(0,0,dz)),s)
                    test["sample_distances"][str(dz)]=round(ds.Value(),7) if ds.IsDone() else None
                if not n.startswith("TC-W18"):
                    record_issue(out,"package_conflict","Unproved drawer sweep against "+n)
            out["drawer"].append(test)
        print("Gauges",len(out["gauge"]),out["findings"],flush=True)
        dump(stage,out)
        if "TC-W26_02" in scene:
            screen=scene["TC-W26_02"]
            blockers=xcaf(TOP/"skeleton"/"skeleton.step")
            out["screen_bounds"]=roundv(bbox(screen))
            out["screen_clearances_mm"]={}
            for label in ["OD-C05","OD-C02","KO_TRAY","KO_SLIDE","KO_SWING","KO_REMOVAL","OD-C07","OD-H24"]:
                gap=BRepExtrema_DistShapeShape(screen,blockers[label])
                if not gap.IsDone():
                    record_issue(out,"check_error","Missing W26 gap "+label)
                    continue
                out["screen_clearances_mm"][label]=round(gap.Value(),7)
                if gap.Value()<=1e-7:
                    record_issue(out,"model_error","W26 meeting "+label)
            print("Revised W26",out["screen_clearances_mm"],flush=True)
            dump(stage,out)
            del blockers
        # Locked transfer and each angular boundary. AABB culling is used only
        # to avoid shape-distance calls once a better witness already exists.
        for angle in [10,-55,0,-33,-50,-40,-30,-20,-10,5]:
            handle=moved(scene["OD-G10"],(0,1,0),angle,(0,0,32))
            bounds=bbox(handle)
            tests=sorted((bounds_gap(bounds,bbox(scene[n])),n) for n in scene if n[:6] in
                         {"TC-C17","TC-C18","TC-C33","TC-C34","TC-C13","TC-C35","OD-E02"})
            witness=math.inf
            measured={}
            for d,n in tests:
                if d>witness:continue
                g=BRepExtrema_DistShapeShape(handle,scene[n])
                if not g.IsDone():
                    record_issue(out,"check_error","unresolved moving gap "+n)
                    continue
                measured[n]=round(g.Value(),7)
                witness=min(witness,g.Value())
            out["angular"].append(dict(rotation=angle,bounds=roundv(bounds),minimum_mm=round(witness,7),distances=measured))
            if witness<2:record_issue(out,"package_conflict",f"G10 gap {witness} at {angle}")
            print("G10",angle,measured,flush=True)
            dump(stage,out)

def fill_volumes(out,get):
    from OCP.BRepPrimAPI import BRepPrimAPI_MakeBox
    from OCP.BRepAlgoAPI import BRepAlgoAPI_Cut
    # Outside a curved R6 / R8 corner the rectangular clipping prism can touch
    # free exterior space. Exclude the small disconnected external solids.
    for code,ext in [
        ("TC-W02",[-114,30,-346,42,218.54,-311]),
        ("TC-W19",[-97,-31,-298,53,-11,82]),
        ("TC-W09",[-106,-14,-345,34,-6,-312]),
        ("TC-C21",[-69,3,-9,53,23,73])]:
        prism=BRepPrimAPI_MakeBox(gp_Pnt(*ext[:3]),gp_Pnt(*ext[3:])).Shape()
        removed=BRepAlgoAPI_Cut(prism,get(code))
        if not removed.IsDone() or not BRepCheck_Analyzer(removed.Shape()).IsValid():
            record_issue(out,"check_error","Invalid liquid cut "+code)
            continue
        components=sorted([precision_mass(c)/1000 for c in features(removed.Shape(),TopAbs_SOLID)],reverse=True)
        volume=components[0]
        out["fill"][code]=dict(box=ext,clipped_ml=round(volume,7),exterior_fragments_ml=roundv(components[1:],9))
        if code in ("TC-W02","TC-W19") and volume<1000:
            record_issue(out,"package_conflict","Less than 1000 mL "+code)

def refresh_capacity():
    result=js(OUT/"interfaces.json")
    if result["sha256"]!=sha(A/"KARDAG.step"):
        raise ValueError("stale motion file")
    with tempfile.TemporaryDirectory(prefix="volume_",dir=TMP) as td:
        f=Path(td)/"KARDAG.step"
        shutil.copy2(A/"KARDAG.step",f)
        groups=defaultdict(list)
        for n,o in xcaf(f).items():
            groups[n[:6]].append(o)
        fill_volumes(result,lambda code:joined(groups[code]))
    dump(OUT/"interfaces.json",result)
    print(result["fill"])
# Specific plan reconciliation by feature family. These are engineering
# observations, separate from counts of model / mesh regeneration tests.
INTENT={
"C06":"Filleted bridge, side rails and through-window mapped. The 51 × 5.5 window surrounds a 49 × 3 duct. Dry isolation, restraint and lift release lack selected interfaces.",
"C11":"Flanges, gussets, slots and two socket families mapped. Three Ø12 entries and four Ø3.4 axes measured. No actual cable or transfer fittings qualified.",
"C12":"Left handed wall, rail, lip, control relief and driver bores mapped. Internal bridge array added at pitch 12, width 1.2. Confirm enclosed voids and printing access.",
"C13":"Carrier aperture and seal shoulder supplement the right wall and bridge pattern. Three driver bores measured. Verify switch reserve and service.",
"C14":"Turned stepped clearance envelope for a nominal Ø7 cord only. Clamp, strain and polymer behaviour absent.",
"C15":"Four revolved pucks with lofted nut mouths, seating chamfers and through bores. No compression or creep model.",
"C17":"Mirrored stepped reveal, ribs, 60° return, bores and revised R0.8 edge. Verify attachment and deflection.",
"C18":"Shoulder and flange bores, revised R0.8 edge. Steam opening intentionally absent. Preserve 0.2 web margin to the reserve.",
"C19":"Two reflected corner extrusions record seam shape. Dry backing and retention lack hardware.",
"C21":"R4 well, floor blend, grid landings and blind grip pocket. Capacity strip excludes the float. Slosh is unmeasured.",
"C22":"Body, stem and radiused crown at rest. A 1.810 g target against the solid volume needs about 0.771 g/cm³ effective density. Flotation is unresolved.",
"C23":"16-rib drain field, rounded slot ends, annular flag reinforcement and opening. Right edge revised to x 50.75 for clearance.",
"C24":"Rounded perimeter, rest aperture and return ramp. In the revision the aperture ends at 51 and the ramp reaches 53. Verify drainage.",
"C27":"Tapered grip with corner rounds. Fit projection alone does not establish finger purchase or splash separation.",
"C28":"Arc-based optical relief and carrier mapped. The nominal front ends at 99.8. Validate stroke, gap and wear on coupons.",
"C29":"Pocket, sightline, rear opening and side slot mapped. No proof of captive restraint or cleaning clearance.",
"C31":"Clipped outline, inner support, ribbed columns and wells with two underside locators. Confirm pad load and sealed driver access.",
"C32":"Folded lintel, wedge reliefs and dry identity seat. The two locating pegs extend 1 above the main y 247 bearing into mating seats. Verify retention.",
"C33":"L-return with revised R0.8 wipe round. Warning area reserved flat, marking outstanding.",
"C34":"Three aperture axes, two insert axes and boss reliefs. Verify switch travel and light paths with actual controls.",
"C35":"Open insulating shroud and harness throat study only. No certified separation, ingress or connector proof.",
"C36":"Wash-through cage, upper travel stop and stem guide. Fouling, stiffness and release need testing.",
"C37":"Stowed finger opening and two pivots only. Moving joints, carry loads and tilt clearance unresolved.",
"C38":"Four turned Ø18 standoffs with through bores. Actual bearing and thermal evidence missing.",
"F17":"Paired mirrored retainer envelopes. No locking or retention force validated.",
"F18":"Four circular pad envelopes. No compliance, friction or loaded reaction data.",
"F19":"Closed perimeter frame depicts the dry seal land without working squeeze or cap boots.",
"F21":"Two film areas only. Label content, materials and evidence remain open.",
"F22":"Four revolved heads and shanks with drive pockets. No mating threads or nut preload simulation.",
"W02":"R4 clear cavity, 35 deep in D12 and two open Ø11 pilots. Geometric capacity requires sealed ports. MAX, marking and hygiene evidence pending.",
"W03":"Asymmetric keyed seat proxy 17 high instead of the 31.412 scan bounding height. The 14.412 difference precludes a fit claim. Scan width is the perturbed parameter.",
"W04":"Stepped lid with vent and bail clearance. Vent, retention and slosh are unverified.",
"W05":"Hollow shouldered supply gauge. No working valve, spring or shutoff model.",
"W06":"Hollow shouldered return gauge. Pressure, unrestricted bypass and disconnect are unresolved.",
"W07":"Two nominal annular lands only. The actual double seal section, bridge and interference remain unknown.",
"W08":"Sloped basin, interrupted drain and bearing pads. The available 2 drop cannot prove emptying.",
"W09":"Filleted pan and sloping outlet. Onset below the nominal high point must be measured under flow.",
"W11":"Length 34 passage envelope only. The 270 supply misses the centred route by ≥2.165. No hose route or cut length.",
"W16":"Length 34 return passage envelope only. No hose centreline, source determination or flow evidence.",
"W17":"Loose catch shoe. No installed occurrence intended. Transfer and capture depend on measured drips.",
"W18":"Hollow sloping profile to the docking plane. No geometry for leak-tight release. The inlet requires positive isolation.",
"W19":"Rounded interior, filleted floor, front grip recess and rear opening. Unsealed at y −10 the volume at 4 freeboard is only 966.455 mL.",
"W25":"Local trough with blended inner floor. No complete discharge connection to W24.",
"W26":"Partial deflector with two measured open drains plus the revised 164-high formed splashback. No proven continuous protective barrier or lined drain bore.",
"W27":"Paired flanged passage proxies. Ø8.6 ID vs Ø8 gauge gives 0.3 radial spare. The old R6 envelope still fails."
}
def report():
    active=registry()
    findings=[]
    summary=[]
    stats=[]
    for k,r in active.items():
        if not k.startswith("TC-"):continue
        path=review_path(k)
        if not path.is_file():
            findings.append((k,"check_error","Missing independent evidence"))
            continue
        d=js(path)
        findings.extend((k,item["category"],item["issue"]) for item in d["findings"])
        if "family" not in d:
            if k=="TC-W24":
                reason="Functional region integrated into W19. Drain edge margins in X and Z for both Ø8 holes are "+str(d["margins"])+" mm. There is no additional receiver, mass or print."
            else:
                reason="Independent STEP comparison against the installed occurrence set and the placement log. Members read "+str(len(d.get("members",[])))+"."
                if d.get("sha256")!=sha(R/k/"cad"/(k+".step")):
                    findings.append((k,"check_error","Changed group STEP"))
            write(path.parent/"REVIEW.md",f"# {k} · Independent geometry review\n\n**HOLD** · Development only. [Measurements](independent.json)\n\n{reason}\n\n[Open interface requirements](../input/DESIGN_DECISIONS.md) remain package_conflict.\n")
            summary.append((k,"selection" if k!="TC-W24" else "integral region",len(d.get("members",[])),None,None,None,None,None))
            continue
        cad=R/k/"cad"
        if any(not (cad/name).is_file() or sha(cad/name)!=h for name,h in d["hashes"].items()):
            findings.append((k,"check_error","Stale export evidence"))
        if d["generator_sha256"]!=sha(E/(d["family"]+".py")):
            findings.append((k,"check_error","Generator changed after test"))
        for suffix,w in d.get("bed",{}).items():
            if sha(cad/f"{k}_{suffix}_bed.stl")!=w["sha256"]:
                findings.append((k,"check_error","Stale bed mesh"))
        if not all(field in d for field in ("occurrences","step_vs_replay","stl","changes")):
            continue
        st=d["stl"]
        stats.append(d)
        changes=', '.join(str(v["key"]) for v in d["changes"])
        summary.append((k,d["family"],len(d["occurrences"]),len(d["features"]),changes,
            d["step_vs_replay"]["bounds_mm"],st["bounds_error_mm"],st["open_edges"]+st["nonmanifold"]))
        lines=[f'# {k} · Independent geometry review','',
            '**HOLD** · Development geometry only. [Measured evidence](independent.json) · [Input plan](../input/INPUT.md)','',
            '## Intent and scope','',INTENT[k[3:]],'',
            f'The copied build recorded {len(d["features"])} operations for {len(d["occurrences"])} occurrence(s). Log equality is {d["log_replay"]}. The detailed record retains each planned step and the realised log. Unmatched terms are prompts for manual review.','',
            '## Reproduction','',
            f'STEP vs copy gives maximum bound difference {d["step_vs_replay"]["bounds_mm"]} mm and volume difference {d["step_vs_replay"]["volume_mm3"]} mm³.',
            f'The global inspection STL has {st["facets"]} facets, {st["open_edges"]} open edges, {st["nonmanifold"]} non-manifold edges, {st["winding_errors"]} winding errors and {st["degenerate"]} degenerate facets. Maximum bound difference {st["bounds_error_mm"]} mm.','']
        for c in d["changes"]:
            lines.append(f'- {c["key"]} changed from {c.get("from")} to {c.get("to")}. Geometry changed {c.get("different")}. Regenerated validity {c.get("observed",{}).get("valid")}.')
        for s,w in d.get("bed",{}).items():
            lines.append(f'- Oriented {s} dimensions {w["dimensions"]} mm, spare {w["spare"]} mm. Mesh bound error {w["mesh"]["bounds_error_mm"]} mm.')
        if d["findings"]:
            lines.extend(["",*[x["category"]+" · "+x["issue"] for x in d["findings"]]])
        lines.extend(["","All unresolved manufacturing and interface requirements remain package_conflict. [Open conditions](../input/DESIGN_DECISIONS.md)."])
        write(path.parent/"REVIEW.md","\n".join(lines)+"\n")
    for name in ("placement.json","interfaces.json","pairs.csv"):
        if not (OUT/name).is_file():
            findings.append(("TC-000","check_error","Missing "+name))
    if (OUT/"placement.json").is_file():
        v=js(OUT/"placement.json")
        if "placement" not in v or v.get("skipped") or v.get("pair_count")!=len(v["placement"])*(len(v["placement"])-1)//2:
            findings.append(("TC-000","check_error","Incomplete placement or pair evidence"))
        if (OUT/"pairs.csv").is_file():
            pair_rows=list(csv.DictReader(read(OUT/"pairs.csv").splitlines()))
            if any(not w["distance"] for w in pair_rows) or len(pair_rows)!=v.get("pair_count"):
                findings.append(("TC-000","check_error","Run assembly with --all-gaps"))
        if v["sha256"]!=sha(A/"KARDAG.step"):
            findings.append(("TC-000","check_error","Stale placement record"))
        findings.extend(("TC-000",d["category"],d["issue"]) for d in v["findings"])
        findings.extend(("TC-000",q["status"],q["a"]+" to "+q["b"]+" "+str(q["common"])) for q in v.get("positive",[])+v.get("errors",[]))
    if (OUT/"interfaces.json").is_file():
        v=js(OUT/"interfaces.json")
        if len(v.get("angular",[]))!=10 or len(v.get("gauge",[]))!=46 or len(v.get("screen_clearances_mm",{}))<8:
            findings.append(("TC-000","check_error","Incomplete interface survey"))
        if v["sha256"]!=sha(A/"KARDAG.step"):
            findings.append(("TC-000","check_error","Stale interface record"))
        findings.extend(("TC-000",d["category"],d["issue"]) for d in v["findings"])
    with (OUT/"parts.csv").open("w",encoding="utf-8",newline="") as file:
        w=csv.writer(file)
        w.writerow("id group occurrences_or_members operations perturbation step_max_box_mm mesh_max_box_mm open_plus_nonmanifold".split())
        w.writerows(sorted(summary))
    meta=dict(parts=len(stats),all_rows=len(summary),operations=sum(len(d["features"]) for d in stats),
      perturbations=sum(len(d["changes"]) for d in stats),bed_meshes=sum(len(d.get("bed",{})) for d in stats),
      inspection_meshes=len(stats),max_bounds_error_mm=max((d["stl"]["bounds_error_mm"] for d in stats),default=None),
      max_step_volume_error_mm3=max((d["step_vs_replay"]["volume_mm3"] for d in stats),default=None),findings=findings)
    print(meta)
    dump(OUT/"summary.json",meta)
    if findings: raise SystemExit(1)

if __name__=="__main__":
    main()
