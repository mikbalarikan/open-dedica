"""Read the NX export and independent OD-H24. Build named, grouped AP214 and single-part STEPs."""
import sys, json, hashlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
import prepare as c
import review_step as r
from OCP.STEPCAFControl import STEPCAFControl_Writer
from OCP.STEPControl import STEPControl_Writer
from OCP.XCAFDoc import XCAFDoc_DocumentTool
from OCP.TDataStd import TDataStd_Name
from OCP.TCollection import TCollection_ExtendedString as Str
from OCP.TopLoc import TopLoc_Location
from OCP.TDocStd import TDocStd_Document
from OCP.Interface import Interface_Static as I
from OCP.BRepCheck import BRepCheck_Analyzer
from OCP.IFSelect import IFSelect_RetDone
from OCP.STEPControl import STEPControl_AsIs
from OCP.TopoDS import TopoDS_Compound
from OCP.BRep import BRep_Builder
from shutil import copyfile
def put(obj,t):TDataStd_Name.Set_s(obj,Str(t))
def group(k):
    if k.startswith('OD-'):return '90_Donor_references'
    if k[0]=='S':
        n=int(k[1:3])
        if n in (7,8,9,10,20,21):return '40_Tank_and_collector'
        if n in range(11,16):return '20_Brew_bridge'
        if n in (16,17,18):return '50_Controls'
        return '10_Skins_and_deck'
    return dict(M='15_Hardware',F='16_Fastenings',V='32_Valve_and_meter',T='31_Pump_and_thermal',E='50_Controls')[k[0]]
def namebody(b,master,k):
    b['name']=k
    assert BRepCheck_Analyzer(b['shape']).IsValid() and b['volume']>0,k
    if master:
        _,bb,v=r.delta(b,master)
        if bb>r.BOX or v>r.REL:print('Out of band',k,bb,v,flush=True)
    return b
def load(run):
    d=json.loads((run/'result.json').read_text('utf-8-sig')); master=d['bodies']
    step=(run/'Sedef-02.step').read_text('latin1')
    _,ss=r.read_step(step)
    match=r.match(ss,master)
    assert len(master)==len(ss)==len(match)
    data={master[j]['name']:namebody(ss[i],master[j],master[j]['name']) for i,j in match.items()}
    if 'OD-H24' not in data:
        f=run.parent.parent/'release'/'OD-H24-reference.step'
        data['OD-H24']=namebody(r.read_step(f.read_text('latin1'))[1][0],None,'OD-H24')
    return data
def validate(path,data):
    text=r.clean_metadata(path.read_text('latin1'),path.name).replace("'OD-000 donors'","'"+path.stem+"'")
    path.write_bytes(text.encode('ascii'))
    _,ss=r.read_step(text)
    names=list(data)
    assert len(ss)==len(data),path
    out=[]
    for i,j in r.match(ss,list(data.values())).items():
        b=ss[i]; k=names[j]
        assert BRepCheck_Analyzer(b['shape']).IsValid(),(k,path)
        _,db,dv=r.delta(b,data[k])
        assert db<=r.BOX and dv<=r.REL,(k,path,db,dv)
        out.append(dict(id=k,delta_mm=round(db,7),volume_fraction=round(dv,9)))
    return dict(file=path.name,sha256=hashlib.sha256(path.read_bytes()).hexdigest(),parts=out)
def grouped(data,path):
    doc=TDocStd_Document(Str('MDTV-XCAF'))
    tool=XCAFDoc_DocumentTool.ShapeTool_s(doc.Main())
    root=tool.NewShape()
    put(root,'Sedef 02 R1 DRY HOLD')
    for g in sorted(set(group(k) for k in data)):
        sub=tool.NewShape()
        put(sub,g)
        for k in sorted(data):
            if group(k)!=g:continue
            label=tool.AddShape(data[k]['shape'],False)
            put(label,k)
            put(tool.AddComponent(sub,label,TopLoc_Location()),k)
        put(tool.AddComponent(root,sub,TopLoc_Location()),g)
    tool.UpdateAssemblies()
    writer=STEPCAFControl_Writer()
    I.SetIVal_s('write.step.assembly',2)
    I.SetIVal_s('write.surfacecurve.mode',0)
    I.SetCVal_s('write.step.schema','AP214IS')
    writer.SetNameMode(True)
    assert writer.Transfer(doc,STEPControl_AsIs)
    assert writer.Write(str(path))==IFSelect_RetDone
    return validate(path,data)
def main(run,out,mode):
    data=load(run);out.mkdir(exist_ok=True)
    print('Read',len(data),flush=True)
    (out/'solid_names.json').write_text(json.dumps({n:{'bbox':v['bbox'],'volume':v['volume']} for n,v in data.items()},indent=2)+'\n')
    if mode in ('all','check'):
        report={'failures':[]}
        r.collisions(list(data.values()),report)
        (out/'collision.json').write_text(json.dumps(report,indent=2)+'\n')
        print(report['failures'],report['collision_check']['penetrations'],flush=True)
    if mode in ('all','step'):
        sub=out/'individual'
        sub.mkdir(exist_ok=True)
        meta=json.loads((run.parent/'parts.json').read_text('utf8'))
        assert set(meta)==set(k for k in data if not k.startswith('OD-')),(set(data)-set(meta),set(meta)-set(data))
        results=[]
        for k,row in sorted(meta.items()):
            if row.get('buy') or row.get('representative'):continue
            path=sub/(k+'.step')
            c.export({k:data[k]['shape']},path)
            results.append(validate(path,{k:data[k]}))
        (out/'individual.json').write_text(json.dumps(results,indent=2)+'\n')
        print('Individual',len(results),flush=True)
        result=grouped(data,out/'Sedef-02-R1-assembly.step')
        (out/'assembly.json').write_text(json.dumps(result,indent=2)+'\n')
        print('Grouped',len(result['parts']),flush=True)
if __name__=='__main__':main(Path(sys.argv[1]),Path(sys.argv[2]),sys.argv[3])
