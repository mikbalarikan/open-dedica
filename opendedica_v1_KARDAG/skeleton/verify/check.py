"""Independent OpenCascade/XCAF survey. Reads real STEP locations, dimensions in mm."""
from OCP.TDocStd import TDocStd_Document
from OCP.TCollection import TCollection_ExtendedString,TCollection_AsciiString
from OCP.TDF import TDF_Label,TDF_LabelSequence
from OCP.TDataStd import TDataStd_Name
from OCP.XCAFDoc import XCAFDoc_DocumentTool
from OCP.STEPCAFControl import STEPCAFControl_Reader
from OCP.TopLoc import TopLoc_Location
from OCP.TopAbs import TopAbs_FACE,TopAbs_SOLID,TopAbs_VERTEX
from OCP.TopExp import TopExp_Explorer
from OCP.TopoDS import TopoDS
from OCP.BRepAdaptor import BRepAdaptor_Surface
from OCP.BRepBndLib import BRepBndLib
from OCP.Bnd import Bnd_Box
from OCP.GeomAbs import GeomAbs_Cylinder,GeomAbs_Plane
from OCP.BRepExtrema import BRepExtrema_DistShapeShape
from OCP.gp import gp_Ax1,gp_Pnt,gp_Dir,gp_Trsf
from OCP.BRepPrimAPI import BRepPrimAPI_MakeBox
from pathlib import Path
import math,json,hashlib,sys
here=Path(__file__).parent.resolve()
upstream=Path(sys.argv[1]) if len(sys.argv)>1 else here.parents[2]
baseline=upstream/"chassis/OD-000_open_dedica_assembly.step"
def step(path):
    doc=TDocStd_Document(TCollection_ExtendedString("XCAF"))
    st=XCAFDoc_DocumentTool.ShapeTool_s(doc.Main())
    reader=STEPCAFControl_Reader()
    reader.SetNameMode(True)
    reader.SetColorMode(False)
    reader.ReadFile(str(path))
    assert reader.Transfer(doc)
    shapes={}
    def recurse(parent=None,pose=TopLoc_Location()):
        seq=TDF_LabelSequence()
        if parent is None: st.GetFreeShapes(seq)
        else: st.GetComponents_s(parent,seq)
        for i in range(1,seq.Length()+1):
            label=seq.Value(i)
            ref=TDF_Label()
            if st.IsReference_s(label):
                st.GetReferredShape_s(label,ref)
                tr=pose*st.GetLocation_s(label)
            else: ref,tr=label,pose
            if st.IsAssembly_s(ref): recurse(ref,tr)
            else:
                name=TDataStd_Name()
                assert ref.FindAttribute(TDataStd_Name.GetID_s(),name)
                key=TCollection_AsciiString(name.Get()).ToCString()
                assert key not in shapes,key
                shapes[key]=st.GetShape_s(ref).Moved(tr)
    recurse()
    return shapes
def features(sh,kind=TopAbs_FACE):
    e=TopExp_Explorer(sh,kind)
    while e.More():
        yield e.Current()
        e.Next()
def vec(v):return [round(x,6) for x in v]
def box(sh):
    b=Bnd_Box()
    BRepBndLib.AddOptimal_s(sh,b,False,False)
    return vec(b.Get())
def cyl(sh):
    rows=[]
    for f in features(sh):
        s=BRepAdaptor_Surface(TopoDS.Face_s(f))
        if s.GetType()!=GeomAbs_Cylinder:continue
        c=s.Cylinder()
        axis=c.Axis()
        d=axis.Direction().Coord()
        b=box(f)
        v=axis.Location().Coord()
        i=max(range(3),key=lambda i:abs(d[i]))
        center=vec([v[j]+d[j]*(.5*(b[i]+b[i+3])-v[i])/d[i] for j in range(3)])
        rows.append([round(2*c.Radius(),6),'XYZ'[i],*center,*b])
    return sorted(rows)
def dist(a,b):
    gap=BRepExtrema_DistShapeShape(a,b)
    assert gap.IsDone()
    return round(gap.Value(),6)
def swing(sh,deg):
    t=gp_Trsf()
    t.SetRotation(gp_Ax1(gp_Pnt(0,180.06,32),gp_Dir(0,1,0)),math.radians(deg))
    return sh.Moved(TopLoc_Location(t))

def envelope(rows):
    return [f(r[i] for r in rows) for i,f in enumerate([min]*3+[max]*3)]
def delta(a,b):
    return max(abs(x-y) for x,y in zip(a,b,strict=True))
def faces(sh):
    return [box(f) for f in features(sh) if BRepAdaptor_Surface(TopoDS.Face_s(f)).GetType()==GeomAbs_Plane]
def assert_face(sh,expected):
    got=min(faces(sh),key=lambda b:delta(b,expected))
    assert delta(got,expected)<=.1,(got,expected)
    return got
def boxcyl(x,y,z,r,length,i):
    b=[x-r,y-r,z-r,x+r,y+r,z+r]
    b[i]+=r
    b[i+3]=b[i]+length
    return vec(b)
def hashfile(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
def survey(od,sk,g,ms):
    measured={k:box(v) for k,v in od.items()}
    assert len(measured)==33
    details={}
    cyls={k:cyl(v) for k,v in od.items() if k.startswith('OD-C')}
    # Each set of through holes is extracted by cylinder type and axis.
    # Combine the two half-rounds of each rear slot before testing its envelope.
    def match(prefix,k,d,axis,n):
        rows=[r[5:] for r in cyls[k] if r[:2]==[d,axis]]
        if prefix=='HP_BASE_':rows=[r[5:] for r in cyls[k] if r[0] in [3.4,4,8]]
        if prefix=='HP_VENT_':rows=[envelope(rows[i:i+2]) for i in range(0,len(rows),2)]
        if prefix=='HP_WIRE_':
            # The gauge occupies the inscribed round core of the gabled cutout.
            for r in rows:
                r[-1]+=7
                assert_face(od[k],[63,r[1],r[-1],67,r[4]-7,r[-1]+7])
        keys=[label for label in sk if label.startswith(prefix)]
        assert len(keys)==len(rows)==n,(prefix,len(keys),len(rows))
        for key in keys:
            b=box(sk[key])
            r=min(rows,key=lambda h:delta(h,b))
            measured[key]=r
            rows.remove(r)
    match('HP_BASE_','OD-C01',None,None,44)
    match('HP_BUTTON_','OD-C09',15,'Z',3)
    match('HP_BOSS_','OD-C09',4,'Z',2)
    match('HP_REAR_','OD-C11',12,'Z',3)
    match('HP_VENT_','OD-C11',4,'Z',5)
    match('HP_WIRE_','OD-C02',14,'X',4)
    match('HP_SIDE_L','OD-C12',3.4,'X',3)
    match('HP_SIDE_R','OD-C13',3.4,'X',3)
    match('HP_LID_','OD-C10',3.4,'Y',4)
    match('KO_LID_','OD-C10',6.5,'Y',4)
    # Prove actual panel faces, dam rails, wall, ledge, guide lips, seat and skin.
    planes={
    'OD-C09':[[-75,0,84,-75,50,97],[-57.5,50,84,-57.5,188,97],[-57.5,188,84,75,188,97],[75,0,84,75,188,97],[-116,0,94,116,215,94],[-116,0,97,116,215,97]],
    'OD-C02':[[59,0,-240,59,12,-30],[71,0,-240,71,12,-30],[63,12,-240,63,207,-30],[67,12,-240,67,207,-30],[59.5,207,-240,59.5,215,-30],[70.5,207,-240,70.5,215,-30]],
    'OD-C10':[[-117,247,-302,117,247,97],[-120,215,-305,120,215,100]],
    'OD-C11':[[-116,0,-302,116,215,-302],[-114,211,-299,-96,211,-287],[-84,211,-299,84,211,-287],[96,211,-299,114,211,-287]],
    'OD-C12':[[-117,0,-295,-117,215,90]],
    'OD-C13':[[117,0,-295,117,215,90]]}
    details['planes']={k:[assert_face(od[k],b) for b in rows] for k,rows in planes.items()}
    for k,b in list(measured.items()):
        i=k.split('_')[-1]
        x,y,z=[(b[j]+b[j+3])/2 for j in range(3)]
        if k.startswith('HP_BASE_C15_'):
            measured['KO_FOOT_'+i]=boxcyl(x,0,z,4,2,1)
            if z>0: measured['KO_DRIVER_C15_'+i]=boxcyl(x,2,z,3,258,1)
        if k.startswith(('HP_BASE_C09_','HP_BASE_C11_','HP_BASE_C16_')):
            bracket='C16' in k
            measured[k.replace('HP_BASE','KO_DRIVER')]=boxcyl(x,16 if bracket else 4,z,4 if bracket else 3,199 if bracket else 256,1)
        if k.startswith('HP_SIDE_'):
            measured['KO_SIDE_'+i]=boxcyl(-140 if x<0 else 120,y,z,4,20,0)
    h=measured['OD-H11']
    valve=measured['OD-H22']
    m=measured['OD-G01']
    measured.update({
        'KO_HEAT':[a+b for a,b in zip(h,[-10]*3+[10]*3)],
        'KO_VALVE':[-120,*valve[1:]],
        'KO_LOOP':[-42,210,-70,42,247,70],
        'ZONE_TANK':[-70,0,-305,70,247,-250],
        'ZONE_WET':[-120,0,-305,59,247,100],
        'ZONE_ELECTRIC':[70,0,-305,120,247,100],
        'KO_STEAM':[79.5,124,60,111.5,156,93.8],
        'KO_BREW':[-57.5,0,94,75,188,97],
        'KO_SLOT':[-75,0,94,75,50,97],
        'KO_TRAY':[-75,0,-15,75,36.9,85],
        'KO_SLIDE':[-74.8,0,-15,74.8,49.8,120],
        'HP_MOUTH':[-.5,m[1],31.5,.5,m[4],32.5]})
    swings={deg:box(swing(od['OD-G10'],deg)) for deg in range(-55,11,5)}
    details['motion_samples']={a:dict(remeasured=swings[a],manifest=q['bbox'],delta=delta(swings[a],q['bbox'])) for q in ms for a in [q['angle_deg']]}
    assert set(details['motion_samples'])==set(swings)
    measured['KO_SWING']=envelope(list(swings.values()))
    rm=swings[-50].copy()
    rm[1]-=15
    rm[5]+=150
    measured['KO_REMOVAL']=rm
    details['cap_z_max']=[]
    caps=[box(f) for f in features(od['OD-E02'])]
    for y in [166.5135,139.9014,113.4263]:
        details['cap_z_max'].append(max(b[5] for b in caps if b[1]<y<b[4]))
    w=next(iter(step(upstream/'step/OD-W03_tank_seat.step').values()))
    c=cyl(w)
    lugs=[a for a in c if abs(a[2])>35 and 4<a[0]<5]
    ports=[a for a in c if 2<a[0]<3]
    details['W03_local']={'bounds':box(w),'lug_diameters':[a[0] for a in lugs],'lug_pitch':math.dist(lugs[0][2:4],lugs[1][2:4]),'barb_pitch':math.dist(ports[0][2:4],ports[1][2:4])}
    details['interfaces']=cyls
    return measured,details
def run():
    path=here.parent/'skeleton.step'
    manifest=json.loads((here.parent/'manifest.json').read_text(encoding='utf-8-sig'))
    g=manifest['geometry']
    assert hashfile(baseline)==manifest['source_sha256']
    assert hashfile(path)==manifest['step_sha256']
    od=step(baseline)
    sk=step(path)
    assert set(sk)==set(g)
    expected,details=survey(od,sk,g,manifest['swing_samples'])
    rows={}
    for k,v in sk.items():
        b=box(v)
        actual=expected.get(k)
        if actual is None:print("Unmapped",k)
        d=delta(actual,b) if actual is not None else None
        md=delta(g[k]['bbox'],b)
        result={'independent':actual,'step':b,'manifest':g[k]['bbox'],'delta':d,'manifest_delta':md}
        if 'diameter' in g[k]:
            diameters=[r[0] for r in cyl(v)]
            assert len(diameters)==1,(k,diameters)
            result['actual_diameter']=diameters[0]
            result['diameter_delta']=abs(g[k]['diameter']-diameters[0])
            result['shape_delta']=delta(b,boxcyl(*g[k]['origin'],g[k]['diameter']/2,g[k]['length'],next(i for i,a in enumerate(g[k]['axis']) if a))) if min(g[k]['axis'])>=0 else delta(b,boxcyl(g[k]['origin'][0]-g[k]['length'],*g[k]['origin'][1:],g[k]['diameter']/2,g[k]['length'],0))
        count=sum(1 for _ in features(v,TopAbs_SOLID))
        result['status']='PASS' if count==1 and d!=None and max(d,md,result.get('diameter_delta',0),result.get('shape_delta',0))<=.1 else 'FAIL'
        if result['status']!='PASS':print(k,result)
        rows[k]=result
    assert not set(expected)-set(sk),set(expected)-set(sk)
    report=dict(source_hash=hashfile(baseline),skeleton_hash=hashfile(path),tolerance_mm=.1,bounds_order='xmin ymin zmin xmax ymax zmax',rows=rows,details=details)
    (here/'comparison.json').write_text(json.dumps(report,indent=1)+'\n')
    print(len(rows),'leaves. max delta',max(x['delta'] or 0 for x in rows.values()),details['cap_z_max'])
    if any(r['status']!='PASS' for r in rows.values()) or any(x['delta']>.1 for x in details['motion_samples'].values()):raise SystemExit(1)
if __name__=='__main__':run()
