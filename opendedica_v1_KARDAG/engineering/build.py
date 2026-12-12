"""KARDAG engineering build D12. All dimensional data in mm. No hardware release."""
from pathlib import Path
import csv, hashlib, json, sys, importlib, traceback
sys.dont_write_bytecode=True
here=Path(__file__).resolve().parent
root=here.parent
raised=root/'raised'
ass=root/'assembly'
def read(f):return f.read_text(encoding='utf-8-sig')
def get(f):return json.loads(read(f))
def save(f,v):
    f.parent.mkdir(parents=True,exist_ok=True)
    f.write_text((v if isinstance(v,str) else json.dumps(v,indent=2,ensure_ascii=False)).rstrip()+'\n',encoding='utf8',newline='\n')
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
rows={r['part_no']:r for r in csv.DictReader(read(raised/'parts_delta.csv').splitlines()) if r['scope']=='active'}
source={k:f for f in ('enclosure','water') for k in get(raised/(f+'.json'))}
assemblies={k for k in source if rows[k]['printer_or_source']=='Assembly'}
parts=set(source)-assemblies-{'TC-W24'}
printable={k for k in parts if rows[k]['printer_or_source'] in ('K1C','Kobra Max 3')}
def folder(k):return raised/k/'cad'
def init(k):
    out=folder(k)
    record=get(out.parent/'input/params.json')
    record['revision']='D12 · dimensional development only'
    if k in ('TC-C12','TC-C13'):record['parameters'].update(bridge_pitch_y=12,bridge_width_y=1.2)
    if k in ('TC-C17','TC-C18','TC-C33'):record['parameters'].update(wipe_radius=.8)
    if k=='TC-C23':record['parameters']['grid_x_trial_mm']=[-69,50.75]
    if k=='TC-W26':record['parameters'].update(splash_x_mm=[-78,58.5],splash_y_mm=[0,164],splash_z_mm=[-19.5,-16.5],return_end_z_mm=-26)
    if k=='TC-W02':record['parameters']['clear_z_mm']=[-346,-311]
    save(out/'params.json',record)
    save(out/'build.py',"""from pathlib import Path
import sys
sys.dont_write_bytecode=True
parent=Path(__file__).resolve().parents
sys.path.insert(0,str(parent[3]/'engineering'))
from build import main
if __name__=='__main__':main([parent[1].name])
""")
    purpose='Assembly selection from the installed scene' if k in assemblies else 'Integral top-entry datum in W19' if k=='TC-W24' else 'Candidate for bed screening' if k in printable else 'Purchased interface study'
    save(out/'PLAN.md',f'# {k} · D12\n\n{purpose}. HOLD for fabrication.\n\n[Ordered design intent](../input/INPUT.md) · [Active dimensions](params.json) · [Decision record](../input/DESIGN_DECISIONS.md) · [Variant overrides and assumptions](../../../engineering/PLAN.md)\n\nUse build.py from this directory. Parameters in the sibling input folder retain the D11 comparison case. The D12 build reads the local CAD copy. Inspect features.json for realised operations. An open validation in the design plan remains open until evidence is recorded.')
    if k=='TC-W26':
        save(out/'PLAN.md',read(out/'PLAN.md')+'''
## Additional purchased splash screen

One W26 set contains two distinct pieces. After forming the base shield, form a continuous white front splash screen between the carrier and the tray. Form two rearward side returns. Round the wipe edges. Use no extra plate opening. Verify Z clearances of 0.5 to the carrier and 1.5 to the tray gauge, 1 in Y to the angled support start and 0.5 X to the wet boundary. Returns must remain outside the carrier. Screen has 0 designed rigid overlap volume. Mounting, end closure, dry exposure, wipe access and discharge at the bottom remain open.
''')
def modules():
    global b
    from OCP.Font import Font_FontMgr
    from OCP.TCollection import TCollection_AsciiString as A
    Font_FontMgr.GetInstance_s().AddFontAlias(A("singleline"),A("Relief SingleLine CAD"))
    import build123d as b
def bounds(s):
    box=s.bounding_box(optimal=True)
    return [round(x,6) for p in (box.min,box.max) for x in p]
def step(body,path):
    if not b.export_step(body,path):raise RuntimeError(str(path))
def stl(body,path):
    if not b.export_stl(body,path,tolerance=.025,angular_tolerance=.085):raise RuntimeError(str(path))
def paint(o,k):
    o.color=b.Color(*( (.78,.89,.94,.38) if k=='TC-W02' else (.64,.71,.74) if k.startswith('TC-F') or k in ('TC-C23','TC-C22') else (.93,.95,.94)))
def bed(k,shape,path):
    direction={'C11':'+Z','C12':'+X','C13':'-X','C15':'-Y','C27':'+Z','C28':'+Z','C31':'-Y','C33':'-Z','C34':'-X'}.get(k[3:],'+Y')
    rotations={'+X':(0,-90,0),'-X':(0,90,0),'+Y':(90,0,0),'-Y':(-90,0,0),'+Z':(0,0,0),'-Z':(180,0,0)}
    w=b.Rot(*rotations[direction])*shape
    if k=='TC-C32':w=b.Rot(0,0,45)*w
    p=bounds(w)
    dims=[round(p[i+3]-p[i],5) for i in range(3)]
    w=b.Pos(*[-t for t in p[:3]])*w
    stl(w,path)
    limits=[210,210,245] if rows[k]['printer_or_source']=='K1C' else [410,410,495]
    return dict(up=direction,dimensions=dims,spare=[round(m-t,4) for m,t in zip(limits,dims)],file=path.name)
def part(k):
    out=folder(k)
    p=get(out/'params.json')['parameters']
    log=[]
    def event(operation,detail):log.append(dict(operation=str(operation),detail=str(detail)))
    if k=='TC-W24':
        gaps=[min(x-a,c-x)-p['drain_d_mm']/2 for x,(a,c) in [(p['drains_x_mm'],p['clear_inside_x_mm'])]+[(z,p['clear_inside_z_mm']) for z in p['drains_z_mm']]]
        event('project',f"Both vertical Ø{p['drain_d_mm']} drain footprints into W19. Signed edge margins in X, Z1, Z2 are {gaps} mm. Zero independent volume.")
        save(out/'features.json',log)
        return
    objects=importlib.import_module(source[k]).build(k,p,event)
    labels=[]
    packet=[]
    beds=[]
    for idx,(suffix,o) in enumerate(objects):
        assert o is not None and len(o.solids()),k
        o.label=k+'_'+str(suffix)
        paint(o,k)
        labels.append(o.label)
        packet.append(dict(label=o.label,bbox=bounds(o),volume=round(o.volume,6),valid=bool(o.is_valid),solids=len(o.solids())))
        if k in printable and (idx==0 or k not in ('TC-C15',)):
            beds.append(bed(k,o,out/(o.label+'_bed.stl')))
    assert log and objects and len(set(labels))==len(objects),k
    group=b.Compound(children=[o for _,o in objects],label=k)
    step(group,out/(k+'.step'))
    stl(group,out/(k+'.stl'))
    save(out/'features.json',log)
    save(out/'metrics.json',dict(part=k,body=packet,bed=beds,source_hash=sha(here/(source[k]+'.py')),parameters_sha256=sha(out/'params.json')))
    print('BUILT',k,len(packet),'occurrences',len(log),'events',[(r['valid'],r['solids']) for r in packet],flush=True)
def walk(o):
    if not o.children:yield o
    else:
        for child in o.children:yield from walk(child)
def inherited():
    path=root/'skeleton/skeleton.step'
    assert sha(path)==get(root/'skeleton/manifest.json')['step_sha256']
    keep={}
    for o in walk(b.import_step(path)):
        k=o.label[:6]
        if k not in rows or not o.label.startswith('OD-'):continue
        if k=='OD-E02':
            pose=get(root/'concept/kardag/revision.json')['controls']
            o=b.Pos(*(line[3] for line in pose['matrix']))*b.Rot(0,90,0)*o
            o.label=k
            assert max(abs(x-y) for x,y in zip(bounds(o),pose['bounds']))<.01
        if o.label in keep:raise ValueError(o.label)
        o.color=b.Color(*((.83,.86,.88) if k.startswith('OD-C') else (.55,.61,.64)))
        keep[o.label]=o
    assert len(keep)==22,(len(keep),list(keep))
    return keep
def scene():
    placed=inherited()
    for code in sorted(parts-{'TC-W17'}):
        out=folder(code)
        doc=get(out/'metrics.json')
        actual=list(walk(b.import_step(out/(code+'.step'))))
        assert len(actual)==len(doc['body']),(code,len(actual),doc['body'])
        for entry,o in zip(doc['body'],actual):
            assert max(abs(a-c) for a,c in zip(bounds(o),entry['bbox']))<.01,(code,entry['bbox'],bounds(o))
            label=entry['label']
            o.label=label
            paint(o,code)
            placed[label]=o
    return placed
def member(group,code):
    if group=='TC-000':return True
    if group=='TC-E00':return code.startswith('OD-E') or code in ('TC-C34','TC-C35','TC-F19')
    if group=='TC-W00':return source.get(code)=='water'
    if group=='TC-W01':return code in ('TC-W02','TC-W04','TC-W05','TC-W06','TC-C37')
    if group=='TC-C00':return code.startswith(('OD-C','TC-C','TC-F'))
    if group=='TC-C09':return code in ('TC-C17','TC-C18','TC-C33')
    if group=='TC-C10':return code in ('TC-C31','TC-C32','TC-C28','TC-F17')
    return False
def assemble(groups):
    bodies=scene()
    for k in sorted(groups,reverse=True):
        out=folder(k)
        rec=get(out/'params.json')
        assert rec['skeleton_sha256']==sha(root/'skeleton/skeleton.step')
        chosen=[o for label,o in bodies.items() if member(k,label[:6])]
        group=b.Compound(children=chosen,label='KARDAG' if k=='TC-000' else k)
        target=out/(k+'.step')
        step(group,target)
        save(out/'features.json',[dict(operation='place',detail=t.label) for t in chosen])
        print('ASSEMBLY',k,len(chosen),bounds(group),flush=True)
        if k=='TC-000':
            (ass/'KARDAG.step').write_bytes(target.read_bytes())
            save(ass/'placements.json',{t.label:dict(bbox=bounds(t),solids=len(t.solids()),volume=t.volume) for t in chosen})
def main(args):
    if args==['init']:
        for k in source:init(k)
        return
    modules()
    if args==['inherited']:
        print({k:bounds(o) for k,o in inherited().items()})
        return
    if args==['assembly']:return assemble(assemblies)
    if args==['parts']:args=sorted(parts|{'TC-W24'})
    if len(args)==1 and args[0] in ('water','enclosure'):args=sorted(k for k in source if source[k]==args[0] and k not in assemblies)
    errors=[]
    for k in args:
        try:
            if k in assemblies:assemble({k})
            else:part(k)
        except Exception:
            traceback.print_exc()
            errors.append(k)
    if errors:raise SystemExit('Error '+repr(errors))
if __name__=='__main__':main(sys.argv[1:])
