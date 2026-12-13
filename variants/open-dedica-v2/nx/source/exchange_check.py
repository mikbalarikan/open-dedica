"""Offline verification of NX STEP and STL exports. Run outside NX with OCP and trimesh."""
import hashlib
import json
import math
from pathlib import Path
import sys

import numpy as np
import trimesh
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.StlAPI import StlAPI_Writer
from OCP.STEPControl import STEPControl_Writer, STEPControl_AsIs
from OCP.Interface import Interface_Static
from itertools import combinations
from collections import Counter
from OCP.BRepBndLib import BRepBndLib
from OCP.BRepCheck import BRepCheck_Analyzer
from OCP.BRepGProp import BRepGProp
from OCP.Bnd import Bnd_Box
from OCP.GProp import GProp_GProps
from OCP.STEPControl import STEPControl_Reader
from OCP.TopAbs import TopAbs_SOLID
from OCP.TopExp import TopExp_Explorer


from OCP.STEPCAFControl import STEPCAFControl_Reader
from OCP.TDocStd import TDocStd_Document
from OCP.TCollection import TCollection_ExtendedString
from OCP.TDF import TDF_Label, TDF_LabelSequence
from OCP.TDataStd import TDataStd_Name
from OCP.XCAFDoc import XCAFDoc_DocumentTool
from OCP.IFSelect import IFSelect_RetDone


def product_names(path):
    doc = TDocStd_Document(TCollection_ExtendedString('XCAF'))
    reader = STEPCAFControl_Reader()
    reader.SetNameMode(True)
    if reader.ReadFile(str(path)) != IFSelect_RetDone or not reader.Transfer(doc):
        raise ValueError('STEPCAF transfer')
    tool = XCAFDoc_DocumentTool.ShapeTool_s(doc.Main())
    free = TDF_LabelSequence()
    tool.GetFreeShapes(free)

    def label_name(label):
        att = TDataStd_Name()
        return att.Get().ToExtString() if label.FindAttribute(TDataStd_Name.GetID_s(), att) else ''

    result = []
    for i in range(1,free.Length()+1):
        label = free.Value(i)
        children = TDF_LabelSequence()
        tool.GetComponents_s(label, children)
        for j in range(1,children.Length()+1):
            c = children.Value(j)
            target = TDF_Label()
            tool.GetReferredShape_s(c,target)
            result.append((label_name(c), label_name(target), tool.GetShape_s(c)))
    return result

def step_shape(path):
    reader = STEPControl_Reader()
    if reader.ReadFile(str(path)) != IFSelect_RetDone or not reader.TransferRoots():
        raise ValueError('Unreadable STEP')
    return reader.OneShape()


def solid_data(shape):
    solids = []
    it = TopExp_Explorer(shape, TopAbs_SOLID)
    while it.More():
        solid = it.Current()
        props = GProp_GProps()
        BRepGProp.VolumeProperties_s(solid, props, 1e-7)
        box = Bnd_Box()
        BRepBndLib.AddOptimal_s(solid, box, False, False)
        solids.append(dict(bbox_mm=list(box.Get()), volume_mm3=props.Mass(),
                           valid=bool(BRepCheck_Analyzer(solid).IsValid())))
        it.Next()
    if not solids:
        raise ValueError('No STEP solids')
    return solids


def check_file(directory, path_text, expected):
    source = directory / path_text
    if not source.is_file() or directory not in source.resolve().parents:
        raise ValueError('Missing exchange file')
    if hashlib.sha256(source.read_bytes()).hexdigest() != expected:
        raise ValueError('Exchange file changed')
    return source


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_step(shape, path):
    writer = STEPControl_Writer()
    Interface_Static.SetCVal_s('write.step.schema', 'AP214IS')
    if writer.Transfer(shape, STEPControl_AsIs) != IFSelect_RetDone:
        raise ValueError('STEP writer transfer')
    if writer.Write(str(path)) != IFSelect_RetDone:
        raise ValueError('STEP writer failed')


# Chord in mm and angular deflection in radians. Alternative profiles are
# permitted for fresh derived meshes only. Always restart from the STEP solid.
DEFAULT_PROFILE = (.016, .18)
LOCAL_PROFILES = {
    'V2-C09': ((.007, .11), (.0025, .065), (.0015, .05)),
    'OD-H22': ((.008, .12), (.006, .10), (.004, .08)),
    'OD-E02': ((.008, .12), (.006, .10), (.004, .08)),
}


def write_stl(shape, path, profile=DEFAULT_PROFILE):
    from OCP.BRepTools import BRepTools
    chord, angle = profile
    BRepTools.Clean_s(shape)
    tri = BRepMesh_IncrementalMesh(shape, chord, False, angle, False)
    wr = StlAPI_Writer()
    wr.ASCIIMode = False
    if not tri.IsDone() or not wr.Write(shape, str(path)):
        raise ValueError('STL writer failed')


def assemble_facets(path, parts):
    """The located component meshes already share one world coordinate system."""
    import struct
    import shutil
    total = sum(item['triangles'] for _,item in parts)
    if not parts or not (0 < total < 2**32):
        raise ValueError('Invalid assembly facet count')
    with path.open('xb') as output:
        output.write(b'NX AP214 component facets in assembly coordinates, mm'.ljust(80,b' '))
        output.write(struct.pack('<I',total))
        for src, row in parts:
            if digest(src) != row['stl_sha256']:
                raise ValueError('Part mesh changed before assembly')
            with src.open('rb') as item:
                header = item.read(84)
                if struct.unpack('<I',header[80:])[0] != row['triangles'] or src.stat().st_size != 84+50*row['triangles']:
                    raise ValueError('Component STL length')
                shutil.copyfileobj(item,output)
    if path.stat().st_size != 84+50*total:
        raise ValueError('Inconsistent assembly STL')


def read_mesh(stl, record, expected, shapes, aggregate):
    errors = []
    mesh = trimesh.load_mesh(str(stl), process=False)
    if not len(mesh.faces) or not np.isfinite(mesh.vertices).all():
        raise ValueError('Missing or non-finite STL geometry')
    if record.get('triangles') and int(record['triangles']) != len(mesh.faces):
        errors.append('STL triangle count')
    mesh.merge_vertices(digits_vertex=6)
    signed = float(mesh.volume)
    ref = sum(s['volume_mm3'] for s in expected)
    rel = abs(signed/ref-1)
    if signed <= 0 or rel > 0.01:
        errors.append('STL volume or orientation')
    boxes = np.array([e['bbox_mm'] for e in shapes]).reshape((-1,2,3))
    step_box = np.asarray([boxes[:,0,:].min(axis=0),boxes[:,1,:].max(axis=0)])
    delta = float(np.abs(mesh.bounds - step_box).max())
    if delta > .10:
        errors.append('STL vs STEP bounds')
    # An assembly STL can contain coincident contact facets. Check individual
    # components separately, with no repair, smoothing or remeshing.
    if not aggregate and len(expected) == 1 and (not mesh.is_watertight or not mesh.is_winding_consistent):
        errors.append('single solid STL topology')
    return dict(errors=errors, triangles=len(mesh.faces),
                watertight=bool(mesh.is_watertight), consistent_winding=bool(mesh.is_winding_consistent),
                stl_volume_mm3=signed, stl_rel_volume_error=rel, stl_step_max_bbox_error_mm=delta)


def mesh_check(shape, stl, record, expected, shapes, aggregate, previous, parts):
    if stl.exists():
        if previous.get('stl_sha256') and digest(stl) != previous['stl_sha256']:
            raise ValueError('Derived STL changed since last run')
        metrics = read_mesh(stl, record, expected, shapes, aggregate)
        return metrics, previous.get('tessellation',dict(method='Existing STL readback'))
    # Keep failed attempts inside this export directory, never alter a prior
    # delivered mesh. Only publish complete files after the independent reload.
    from tempfile import TemporaryDirectory
    key = stl.stem
    with TemporaryDirectory(dir=stl.parent, prefix='.mesh_') as folder:
        candidate=Path(folder)/stl.name
        if aggregate:
            assemble_facets(candidate,parts)
            metrics=read_mesh(candidate,record,expected,shapes,True)
            settings=dict(method='Located component facets',components=len(parts))
        else:
            attempts=[]
            for chord,angle in LOCAL_PROFILES.get(key,(DEFAULT_PROFILE,)):
                write_stl(shape,candidate,(chord,angle))
                metrics=read_mesh(candidate,record,expected,shapes,False)
                attempts.append(dict(chord_mm=chord,angle_rad=angle,**metrics))
                if not metrics['errors']:
                    break
            settings=dict(method='OCCT from STEP',chord_mm=chord,angle_rad=angle,attempts=attempts)
        if stl.exists():
            raise ValueError('Concurrent export detected')
        candidate.rename(stl)
    return metrics, settings

def compare_solid(nx, step):
    v_rel = abs(step['volume_mm3']/nx['volume_mm3'] - 1)
    delta = [abs(a-b) for a,b in zip(nx['bbox_mm'],step['bbox_mm'])]
    return v_rel, max(delta)


def match_source(expected, shapes):
    if len(shapes) != len(expected):
        raise ValueError('STEP solid count differs from NX')
    available = list(shapes)
    worst = [0,0]
    for body in expected:
        j=min(range(len(available)), key=lambda i: sum(compare_solid(body,available[i])))
        error, box=compare_solid(body,available.pop(j))
        worst=[max(error,worst[0]),max(box,worst[1])]
    if worst[0] > 1e-4:
        raise ValueError('STEP relative volume delta '+str(worst[0]))
    return worst


def check_item(root, record, expected, aggregate, source, previous, parts=None):
    # Analytical export thresholds only. No manufacturing tolerance is assigned.
    stp, stl = root/record['step'], root/record['stl']
    for file in (stp,stl):
        if (root/'exports') not in file.resolve().parents:
            raise ValueError('Expected exchange files under exports')
    if source is not None:
        match_source(expected,solid_data(source))
    if record.get('step_sha256'):
        check_file(root, record['step'], record['step_sha256'])
    elif not stp.exists() and source is not None:
        write_step(source,stp)
    elif not stp.exists():
        raise ValueError('Missing component shape')
    elif previous.get('step_sha256') and digest(stp) != previous['step_sha256']:
        raise ValueError('Derived STEP changed since last run')
    shape = step_shape(stp)
    shapes = solid_data(shape)
    match_source(expected,shapes)
    unassigned = list(enumerate(shapes))
    matches = []
    errors = []
    if len(expected) != len(shapes):
        errors.append('solid count')
    for body in expected:
        if not unassigned:
            break
        p = min(range(len(unassigned)), key=lambda j: sum(compare_solid(body, unassigned[j][1])))
        idx, actual = unassigned.pop(p)
        relative, box = compare_solid(body, actual)
        if relative > 1e-4 or not actual['valid']:
            errors.append('STEP validity or relative volume '+str(idx))
        matches.append(dict(source=body['id'], index=idx, valid=actual['valid'],
                            volume_mm3=actual['volume_mm3'], rel_volume_error=relative,
                            bbox_mm=actual['bbox_mm'], bbox_delta_max_mm=box))
    metrics, settings = mesh_check(shape, stl, record, expected, shapes, aggregate, previous, parts)
    errors.extend(metrics.pop('errors'))
    return dict(result='FAIL' if errors else 'PASS', errors=errors,
                count_solids=len(shapes), bodies=matches, tessellation=settings,
                step_sha256=digest(stp),stl_sha256=digest(stl),
                nx_box_variance_over_025=any(x['bbox_delta_max_mm']>.25 for x in matches), **metrics)


def get_sources(root, build, data):
    master=build['exports'][build['name']]
    assembly=check_file(root,master['step'],master['step_sha256'])
    by_name={k.upper():k for k in data if k!=build['name']}
    refs={}
    names={}
    for instance, product, shape in product_names(assembly):
        hits={by_name[k.upper()] for k in (instance,product) if k.upper() in by_name}
        if len(hits)!=1:
            raise ValueError('Ambiguous or unknown STEP labels '+str((instance,product)))
        key=hits.pop()
        if key in refs:
            raise ValueError('Repeated occurrence '+key)
        delta=match_source(data[key],solid_data(shape))
        refs[key]=shape
        names[key]=dict(occurrence=instance,product=product,relative_volume_delta=delta[0],
                        max_bbox_delta_mm=delta[1])
    if set(refs)!=set(by_name.values()):
        raise ValueError('Incomplete STEP assembly or missing product names')
    return refs,names


def overlap_check(refs):
    boxes={}
    for k,shape in refs.items():
        box=Bnd_Box()
        BRepBndLib.AddOptimal_s(shape,box,False,False)
        boxes[k]=box.Get()
    rows=[]
    for i,j in combinations(refs,2):
        x,y=boxes[i],boxes[j]
        if any(min(x[d+3],y[d+3]) < max(x[d],y[d])-1e-6 for d in range(3)):
            continue
        item=dict(pair=[i,j])
        try:
            op=BRepAlgoAPI_Common(refs[i],refs[j])
            if not op.IsDone():
                raise ValueError('OCCT common failed')
            props=GProp_GProps()
            BRepGProp.VolumeProperties_s(op.Shape(),props,1e-7)
            value=abs(float(props.Mass()))
            if not math.isfinite(value):
                raise ValueError('Nonfinite common volume')
            item.update(common_mm3=value,status='HARD' if value>1e-6 else 'NO_POSITIVE_VOLUME')
        except Exception as exc:
            item.update(status='OPEN',error=str(exc))
        rows.append(item)
    return dict(scope='Independent assembly STEP volume cross-check, not a distance or tolerance test.',
                screen='OCCT exact bounds before Boolean common, 1e-6 mm3 numeric reporting floor',
                total_pairs=len(refs)*(len(refs)-1)//2, candidate_count=len(rows),
                counts=dict(Counter(r['status'] for r in rows)),pairs=rows)


def run(directory):
    root = Path(directory).resolve()
    build = json.loads((root/'build.json').read_text(encoding='utf-8-sig'))
    if build['result'] != 'PASS':
        raise ValueError('Complete the assembly build first')
    name = build['name']
    data = {k:[dict(b,id=k+':'+str(i)) for i,b in enumerate(v['bodies'])]
            for k,v in build['components'].items()}
    data[name] = [b for bodies in data.values() for b in bodies]
    out = dict(result='FAIL', name=name, units='mm. STL coordinate convention, no embedded units.',
               method='Independent OCCT STEP reload and binary STL readback. NX occurrence boxes may be padded.',
               limits=dict(STEP_relative_volume=1e-4,STL_relative_volume=.01,STL_STEP_bbox_mm=.1),
               items={})
    previous = {}
    if (root/'exchange.json').exists():
        previous=json.loads((root/'exchange.json').read_text(encoding='utf-8')).get('items',{})
    refs, names=get_sources(root,build,data)
    out['matches']=names
    out['method']='XCAF names + NX identity position, volume and bounds, STEP read-back, OCCT tessellation and STL reload'
    out['mesh_chord_mm'], out['mesh_angle_rad'] = DEFAULT_PROFILE
    out['mesh_profiles_note'] = 'Default values above. See each component tessellation for the actual deflection.'
    parts = []
    for key, bodies in data.items():
        try:
            if key == name and len(parts) != len(build['components']):
                raise ValueError('Incomplete component meshes')
            row=check_item(root, build['exports'][key], bodies, key==name, refs.get(key),
                           previous.get(key,{}), parts)
            out['items'][key]=row
            if key != name:
                parts.append((root/build['exports'][key]['stl'], row))
        except Exception as exc:
            out['items'][key] = dict(result='FAIL', errors=[str(exc).replace(str(root),'.')])
    out['position_review']=[k for k,v in out['items'].items() if v.get('nx_box_variance_over_025')]
    out['failures'] = [k for k,v in out['items'].items() if v['result']!='PASS']
    out['result'] = 'FAIL' if out['failures'] else 'PASS'
    (root/'exchange.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8')
    if '--skip-common' not in sys.argv:
        pairs=overlap_check(refs)
        (root/'pairs_occt.json').write_text(json.dumps(pairs,indent=2)+'\n',encoding='utf-8')
        print('Independent overlap screen',pairs['counts'])
    print(name, out['result'], len(out['items']), 'items, failures', out['failures'])
    return out


if __name__ == '__main__':
    sys.exit(0 if run(sys.argv[1])['result']=='PASS' else 1)
