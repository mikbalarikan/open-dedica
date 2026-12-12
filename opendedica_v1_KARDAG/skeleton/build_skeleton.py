"""Build the KARDAG Stage 0 reference. No writes in the source checkout."""
from pathlib import Path
import os, json, hashlib
from itertools import product
# No text geometry. Avoid the Windows host font crawl in build123d 0.11.1.
from OCP.Font import Font_FontMgr
from OCP.TCollection import TCollection_AsciiString as A
Font_FontMgr.GetInstance_s().AddFontAlias(A("singleline"), A("Relief SingleLine CAD"))
from build123d import Color, Compound, Plane, Solid, GeomType, export_step, import_step, Axis

root=Path(__file__).resolve().parent
repo=Path(os.environ.get("KARDAG_SOURCE",root.parent.parent))
original="chassis/OD-000_open_dedica_assembly.step"
src=repo/original
def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
assert sha(src)=="46e32f1bc93c7104065fd005781ef2bae75a9efd734d748954eb7ffcdb2180bf"
def bbox(shape):
    t=shape.bounding_box(optimal=True)
    return [round(v,6) for p in (t.min,t.max) for v in p]
def leaves(s):
    if not s.children:
        yield s
    for c in s.children:
        yield from leaves(c)
ref=import_step(src)
ref.label="OD-000"
od={s.label:s for s in leaves(ref)}
assert len(od)==33, list(od)
data={k:dict(bbox=bbox(s),kind="reference",source=original+" / "+k,description="As placed, inherited CAD") for k,s in od.items()}
print("OD-000 loaded",flush=True)
groups={"HP":[],"KO":[],"ZONE":[]}
def add(label,s,source,desc,kind):
    assert label not in data
    g=label.split("_")[0]
    s.label=label
    s.color=Color({"HP":"dodgerblue","KO":"crimson","ZONE":"seagreen"}[g])
    data[label]=dict(bbox=bbox(s),source=source,description=desc,kind=kind)
    groups[g].append(s)
def box(label,b,source,desc,kind="reservation"):
    add(label,Solid.make_box(*(b[i+3]-b[i] for i in range(3)),plane=Plane(origin=b[:3])),source,desc,kind)
def pin(label,pt,axis,d,length,source,desc,kind="datum"):
    add(label,Solid.make_cylinder(d/2,length,plane=Plane(origin=pt,z_dir=axis)),source,desc,kind)
    data[label].update(diameter=d,axis=axis,origin=pt,length=length)
X,Y,Z=(1,0,0),(0,1,0),(0,0,1)
def bores(key,r):
    return sorted([bbox(f) for f in od[key].faces() if f.geom_type==GeomType.CYLINDER and abs(f.radius-r)<0.00001])
plate="chassis/README.md / Insert pattern as built + C01 RV02"
pattern={"C05":([-35,35],[-40,-60]),"C04":([-40,40],[-148,-114]),"C03":([-4,37],[-239,-171]),
         "C02":([65],[-45,-105,-165,-225]),"C07":([-113,-71],[-42,-148.5]),"C08":([88,106],[-222,-78]),
         "C11":([-95,-81,81,95],[-282]),"C16":([-104.5,104.5],[-262,-15,62]),"C09":([-95,-85,85,95],[77]),
         "C15":([-110,110],[-295,90]),"DRAIN":([-80],[-120,-230])}
for part,(xs,zs) in pattern.items():
    for i,(x,z) in enumerate(product(xs,zs),1):
        d={"C15":3.4,"DRAIN":8}.get(part,4)
        desc={"C02":"Unfilled M3 clearance from below","C15":"Foot M3 from top","DRAIN":"Open drain to counter"}.get(part,"M3 insert from top")
        pin(f"HP_BASE_{part}_{i}",(x,-6,z),Y,d,6,plate,desc)
        if part=="C15":
            pin(f"KO_FOOT_{i}",(x,0,z),Y,8,2,"C15 A-09","Foot screw head","service")
            if z==90:
                pin(f"KO_DRIVER_C15_{i}",(x,2,z),Y,6,258,"C09 REQ-06","Front foot access with board out","service")
        if part in ("C09","C11","C16"):
            r=4 if part=="C16" else 3
            y=16 if part=="C16" else 4
            end=215 if part=="C16" else 260
            pin(f"KO_DRIVER_{part}_{i}",(x,y,z),Y,2*r,end-y,part+" REQ-"+{"C09":"06","C11":"08","C16":"07"}[part],"Vertical access after disassembly","service")
for d in (4,8,3.4):
    actual=bores("OD-C01",d/2)
    expected=sorted(v["bbox"] for k,v in data.items() if k.startswith("HP_BASE_") and v["diameter"]==d)
    assert len(actual)==len(expected) and all(abs(a-b)<.001 for u,v in zip(actual,expected) for a,b in zip(u,v)), (actual,expected)
for i,(x,y) in enumerate(((-94.2478,166.5135),(-98.9908,139.9014),(-93.7652,113.4263)),1):
    pin(f"HP_BUTTON_{i}",(x,y,94),Z,15,3,"C09 RV01 F10 + C09 build button_axes","Front wall aperture")
for i,(x,y) in enumerate(((-91.0555,153.2349),(-90.9987,127.2515)),1):
    pin(f"HP_BOSS_{i}",(x,y,85.485),Z,4,6,"C09 RV01 F07-F09 + C09 build boss_axis","E02 boss insert bore")
pin("KO_STEAM",(95.5,140,60),Z,32,33.8,"C09 REQ-07","Uncut steam reserve","reservation")
box("KO_BREW",[-57.5,0,94,75,188,97],"C09 REQ-03","Brew window")
box("KO_SLOT",[-75,0,94,75,50,97],"C09 REQ-03","Front tray slot")
box("KO_TRAY",[-75,0,-15,75,36.9,85],"C01 A-06","Tray footprint and cup rest limit")
box("KO_SLIDE",[-74.8,0,-15,74.8,49.8,120],"C09 REQ-07","Slide inspection gauge")
pin("HP_MOUTH",(0,176.76,32),Y,1,28.24,"C01 A-01","Mouth to nominal rear datum, symbolic 1 mm axis","marker")
for i,x in enumerate((-100,-84,95),1):
    pin(f"HP_REAR_{i}",(x,30,-302),Z,12,3,"C11 section 4","Tube" if x<0 else "Cord")
for i,x in enumerate((78,86,94,102,110),1):
    v=Solid.make_box(4,76,3,Plane(origin=(x-2,102,-302)))
    for y in (102,178):
        v=v.fuse(Solid.make_cylinder(2,3,Plane(origin=(x,y,-302))))
    add(f"HP_VENT_{i}",v,"C11 section 4","Round ended electric vent","datum")
for i,(x,z) in enumerate(((-90,-293),(90,-293),(65,-60),(65,-210)),1):
    pin(f"HP_LID_{i}",(x,215,z),Y,3.4,3,"C10 section 4","M3 through hole")
    pin(f"KO_LID_{i}",(x,218,z),Y,6.5,32,"C10 REQ-07","Counterbore open from top","service")
for i,(y,z) in enumerate(((150,-200),(150,-130),(150,-60),(60,-55)),1):
    pin(f"HP_WIRE_{i}",(63,y,z),X,14,4,"C02 section 4","Nominal window gauge excluding gable","datum")
for side,sign in (("L",-1),("R",1)):
    for i,z in enumerate((-262,-15,62),1):
        pin(f"HP_SIDE_{side}{i}",(117*sign,10,z),(sign,0,0),3.4,3,"C12 section 4","M3 from exterior")
        pin(f"KO_SIDE_{side}{i}",(120*sign,10,z),(sign,0,0),8,20,"C12 REQ-07","Side driver access","service")
box("KO_LOOP",[-42,210,-70,42,247,70],"C10 REQ-06","Tube headroom above carrier")
box("ZONE_TANK",[-70,0,-305,70,247,-250],"C01 A-07 + C10 REQ-01","Reserved footprint projected to skin, occupied in part","zone")
box("ZONE_ELECTRIC",[70,0,-305,120,247,100],"C01 + KARDAG section 2","Electric allocation projected to skin","zone")
box("ZONE_WET",[-120,0,-305,59,247,100],"C02 REQ-05 + KARDAG section 2","Wet allocation to open boundary x=59","zone")
h22=data["OD-H22"]["bbox"]
box("KO_VALVE",[-120,*h22[1:]],"docs/BUILD_GUIDE.md 6.7","Valve envelope to left wall, screen only","screen")
h11=data["OD-H11"]["bbox"]
box("KO_HEAT",[round(t+(-10 if i<3 else 10),6) for i,t in enumerate(h11)],"docs/SOURCING_GUIDE.md section 6","H11 box expanded 10 in all directions, screen only","screen")
poses=[]
for phi in range(-55,11,5):
    b=bbox(od["OD-G10"].rotate(Axis((0,0,32),Y),phi))
    poses.append(dict(angle_deg=phi,bbox=b))
screen=[min(p["bbox"][i] for p in poses) if i<3 else max(p["bbox"][i] for p in poses) for i in range(6)]
box("KO_SWING",screen,"C09 REQ-05a","Union bounds of 5 degree samples, screen only","screen")
carry=poses[1]["bbox"].copy()
carry[1]-=15
carry[5]+=150
box("KO_REMOVAL",carry,"C09 REQ-05b","Removal bounds at -50 degrees, screen only","screen")
model=Compound(label="KARDAG_Skeleton",children=[ref]+[Compound(label=k,children=v) for k,v in groups.items()])
step=root/"skeleton.step"
export_step(model,step)
print("STEP exported",flush=True)
report=dict(source_sha256=sha(src),commit="f53a5f2dee7cfb2fd996ad48598474f3026edea7",step_sha256=sha(step),unit="mm",geometry=data,swing_samples=poses)
(root/"manifest.json").write_text(json.dumps(report,indent=2),encoding="utf8")
back=import_step(step)
parts=list(leaves(back))
assert len(parts)==len(data) and {s.label for s in parts}==set(data)
err=max(abs(a-b) for s in parts for a,b in zip(bbox(s),data[s.label]["bbox"]))
assert err<=0.1 and len(back.solids())==len(data)
report["roundtrip"]=dict(solids=len(parts),unique_labels=len(data),max_bbox_delta_mm=err)
(root/"manifest.json").write_text(json.dumps(report,indent=2),encoding="utf8")
print(report["roundtrip"])
