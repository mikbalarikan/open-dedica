"""Compile the active bill, STEP/STL index and per-bed Core 3MF geometry."""
from build import *
from html import escape
from pathlib import Path
import os,zipfile,xml.etree.ElementTree as ET,shutil
import numpy as np,trimesh
out=root/'delivery'
od=Path(os.environ.get('KARDAG_SOURCE',root.parent))
def table(path,fields,values):
    with path.open('w',encoding='utf8',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(fields)
        w.writerows(values)
def threefile(stl,new):
    m=trimesh.load_mesh(stl)
    assert m.is_volume and m.is_watertight and m.is_winding_consistent
    xml='<?xml version="1.0" encoding="UTF-8"?>'
    model=xml+'<model unit="millimeter" xml:lang="en-US" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02"><metadata name="Title">KARDAG '+stl.stem+' DEVELOPMENT HOLD</metadata><resources><object id="1" name="'+stl.stem+'" type="model"><mesh><vertices>'
    model+=''.join('<vertex x="%.10g" y="%.10g" z="%.10g"/>'%tuple(v) for v in m.vertices)
    model+='</vertices><triangles>'+''.join('<triangle v1="%d" v2="%d" v3="%d"/>'%tuple(v) for v in m.faces)
    model+='</triangles></mesh></object></resources><build><item objectid="1"/></build></model>'
    with zipfile.ZipFile(new,'w',8) as z:
        z.writestr('[Content_Types].xml',xml+'<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>')
        z.writestr('_rels/.rels',xml+'<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>')
        z.writestr('3D/3dmodel.model',model)
    with zipfile.ZipFile(new) as z:
        assert z.testzip() is None
        t=ET.fromstring(z.read('3D/3dmodel.model'))
        v=np.array([[float(r.attrib[c]) for c in 'xyz'] for r in t.findall('.//{*}vertex')])
        f=np.array([[int(r.attrib[c]) for c in ('v1','v2','v3')] for r in t.findall('.//{*}triangle')])
        assert np.max(abs(v-m.vertices))<1e-6 and np.array_equal(f,m.faces)
    return len(f)
def create():
    src=csv.DictReader(read(od/'docs/bom.csv').splitlines())
    upstream={r['part_no']:r for r in src}
    fields=src.fieldnames
    data=[];mesh=[];links=[];coverage=[]
    placed=get(ass/'placements.json')
    for k,r in rows.items():
        supply=r['printer_or_source']
        name={'TC-W01':'Removable rear vessel assembly','TC-W26':'Two-piece insulating splash and drain shield kit','TC-W02':'Rear liner, 35 mm clear depth trial','TC-W24':'Drain landing area included in W19'}.get(k,r['baseline_name'])
        mat=r['baseline_material_candidate'] if r['material_study']=='Retain candidate' else r['material_study']
        qty={'TC-W26':'1 set','TC-W24':'0'}.get(k,r['qty_target'])
        old=upstream.get(k,{})
        kind=old.get('type') or {'Integrated':'REF','Assembly':'ASM','Purchased':'STD'}.get(supply,'PRINT')
        ids=[x for x in placed if x[:6]==k]
        state='reference' if ids else 'unplaced'
        if k in assemblies:state='selection'
        elif k=='TC-W24':state='integrated'
        elif k=='TC-W17':state='loose'
        elif k in parts:state='trial' if k in printable else 'proxy'
        elif supply=='Assembly':state='group'
        if k=='OD-F12':name='M3 hex nut in TC-C15 foot'
        cad=old.get('cad') or ('DESIGN' if k in printable or k in assemblies else 'ENVELOPE')
        data.append([k,r['parent'],kind,name,old.get('ref',''),old.get('oem_code',''),qty,cad,mat,old.get('source') or supply,'',old.get('issue',''),state+' / HOLD'])
        coverage.append([k,state,qty,len(ids),' '.join(ids),supply,mat])
        if k not in source:continue
        a=folder(k)
        path='../raised/'+k+'/'
        def link(target,label):return '<a href="'+path+target+'">'+label+'</a>'
        files=[link('cad/PLAN.md','Plan'),link('cad/build.py','Script'),link('cad/params.json','Parameters'),link('verify/REVIEW.md','Review')]
        if k!='TC-W24':files.insert(0,link('cad/'+k+'.step','STEP'))
        if k in parts:
            files.append(link('cad/'+k+'.stl','STL · global'))
            for m in get(a/'metrics.json')['bed']:
                bed=a/m['file']
                target=bed.with_suffix('.3mf')
                tris=threefile(bed,target)
                mesh.append([k,bed.stem,supply,4 if k=='TC-C15' else 1,m['up'],*m['dimensions'],*m['spare'],tris,sha(target)])
                files.append(link('cad/'+target.name,'3MF · '+bed.stem.split('_')[1]))
                files.append(link('cad/'+bed.name,'STL · bed'))
        links.append('<tr data-kind="'+('print' if k in printable else state)+'"><td>'+k+'</td><td>'+escape(name)+'</td><td>'+supply+'</td><td>'+' '.join(files)+'</td></tr>')
    assert len(data)==119 and len(links)==53 and len(mesh)==16
    table(out/'bom.csv',fields,data)
    table(out/'coverage.csv',['part_no','scope','qty','installed_shapes','labels','provision','material_candidate'],coverage)
    table(out/'beds.csv',['part_no','mesh','printer','qty','up','x','y','z','spare_x','spare_y','spare_z','facets','3mf_sha256'],mesh)
    html=read(here/'catalog.html.in').replace('<!--items-->','\n'.join(sorted(links)))
    save(out/'index.html',html)
    # Retain donor shapes unchanged. No source is modified.
    originals=out/'retained'
    originals.mkdir(exist_ok=True)
    for k,r in rows.items():
        if k.startswith('OD-') and r['printer_or_source'] in ('K1C','Kobra Max 3'):
            for ext in ['step','stl','3mf']:
                files=list((od/'chassis').glob(k+'_*.'+ext))
                if files:shutil.copyfile(files[0],originals/files[0].name)
    print(len(data),'register entries,',len(mesh),'3MF validated,',len(links),'package links')
if __name__=='__main__':create()
