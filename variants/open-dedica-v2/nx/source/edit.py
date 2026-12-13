"""Unsaved interpart test on a copied package, NX 2206 v2.
run_journal arguments: copied output directory, parameter directory, edit.
A copied assembly must include all its siblings and V2-DATUM.prt.
"""
import hashlib
import json
import os
import sys
import traceback
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0,os.environ['NXH_DIR'])
import NXOpen
import nxh as h
import nxa as a

def require(ok,reason):
    if not ok:
        raise ValueError(reason)


def prt_hashes(folder):
    items = {}
    for path in folder.iterdir():
        if path.suffix.lower()!='.prt':
            continue
        require(path.resolve().parent == folder, 'External prototype')
        result=hashlib.sha256()
        with path.open('rb') as src:
            for buf in iter(lambda: src.read(1048576), b''):
                result.update(buf)
        items[path.name] = result.hexdigest()
    return items


def load_all(path):
    require(path.is_file() and path.resolve().parent==path.parent, 'Missing local file '+path.name)
    p=h.open_part(str(path),full=True)
    require(not h.LOAD_STATUS and Path(p.FullPath).resolve()==path, 'Incomplete load '+path.name)
    a.load_fully([p],update=False)
    require(p.IsFullyLoaded and p.PartUnits==NXOpen.BasePart.Units.Millimeters, 'Load state '+path.name)
    return p


def bounds(boxes):
    return [min(b[j] for b in boxes) if j<3 else max(b[j] for b in boxes) for j in range(6)]


def snapshot(datum, components, targets, label, rhs=None):
    if rhs is not None:
        h.set_expr(datum,'deck_y',rhs)
    m=h.mark(label)
    first=h.S.UpdateManager.DoUpdate(m)
    inter=h.S.UpdateManager.DoInterpartUpdate(m)
    last=h.S.UpdateManager.DoUpdate(m)
    state=dict(stage=label, deck_y_mm=datum.Expressions.FindObject('deck_y').Value,
               update_errors=[first,inter,last], features=h.feature_errors(datum), components={})
    for key in targets:
        comp=components[key]
        proto=comp.Prototype
        solids=h.solids(proto)
        require(solids,key+' has no solid')
        sub=[]
        for idx,solid in enumerate(solids):
            occ=a.occ(comp,solid)
            sub.append(dict(index=idx, name=solid.Name, volume_mm3=h.volume(proto,solid),
                            bbox_mm=h.bbox(solid), occurrence_bbox_mm=h.bbox(occ)))
        state['components'][key]=dict(fully_loaded=bool(proto.IsFullyLoaded), count=len(sub),
              deck_y_mm=proto.Expressions.FindObject('deck_y').Value, errors=h.feature_errors(proto),
              bodies=sub, bbox_mm=bounds([b['bbox_mm'] for b in sub]),
              occurrence_bbox_mm=bounds([b['occurrence_bbox_mm'] for b in sub]),
              volume_mm3=sum(b['volume_mm3'] for b in sub))
    return state


def verify(states, keys, nominal):
    for row,value in zip(states,[nominal,nominal+.5,nominal]):
        require(not any(row['update_errors']) and not row['features'], 'Update '+row['stage'])
        require(abs(row['deck_y_mm']-value)<1e-6, 'Master value '+row['stage'])
        for key in keys:
            q=row['components'][key]
            require(q['fully_loaded'] and not q['errors'], 'Component update '+key)
            require(abs(q['deck_y_mm']-value)<1e-6, 'Interpart value '+key)
    deltas={}
    for key in keys:
        start,changed,end=[r['components'][key] for r in states]
        idx=4 if key=='V2-C01' else 1
        require(start['count']==changed['count']==end['count'], 'Body count '+key)
        data={}
        for kind in ('bbox_mm','occurrence_bbox_mm'):
            u,v,w=(r[kind] for r in (start,changed,end))
            data[kind]=[round(y-x,6) for x,y in zip(u,v)]
            require(abs(data[kind][idx]-.5)<.001, 'Deck face delta '+key+' '+kind)
            require(max(abs(a-b) for a,b in zip(u,w))<.001,'Bounding box restore '+key)
        data['volume_change_mm3']=changed['volume_mm3']-start['volume_mm3']
        require(abs(data['volume_change_mm3'])>1e-6,'No geometry change '+key)
        require(abs(end['volume_mm3']-start['volume_mm3'])<max(.001,start['volume_mm3']*1e-6),
                'Volume restore '+key)
        deltas[key]=data
    return deltas


def run(folder,inputs):
    report=dict(result='FAIL', mode='edit', pid=os.getpid(), saved=False, stages=[],
                scope='Only V2-DATUM deck_y changed in memory. No file saved. Bounding boxes in NX XYZ, mm.')
    before={}
    settings=h.S.Parts.LoadOptions
    previous=(settings.ComponentLoadMethod, settings.UsePartialLoading, settings.ComponentsToLoad)
    delay=h.S.UpdateManager.InterpartDelay
    try:
        require(h.S.IsBatch and h.S.Parts.Work is None, 'Dedicated clean batch required')
        before=prt_hashes(folder)
        code=json.loads((inputs/'parameters.json').read_text(encoding='utf-8-sig'))['code']
        spec=json.loads((folder/'assembly.json').read_text(encoding='utf-8-sig'))
        require(code in ('A2','A3','B1') and spec['name']==code+'_MASTER','Mismatched package')
        nominal=20 if code=='A3' else 22
        targets=['V2-C01','V2-C21']+([] if code=='A2' else ['V2-W03'])
        report.update(code=code,targets=targets,nominal_mm=nominal,delta_mm=.5)
        settings.UsePartialLoading=False
        settings.ComponentsToLoad=NXOpen.LoadOptions.LoadComponents.All
        if hasattr(NXOpen.LoadOptions.LoadMethod,'FromDirectory'):
            settings.ComponentLoadMethod=NXOpen.LoadOptions.LoadMethod.FromDirectory
        h.S.UpdateManager.InterpartDelay=False
        datum=load_all(folder/'V2-DATUM.prt')
        assy=load_all(folder/(spec['name']+'.prt'))
        components={c.Name.upper(): c for c in assy.ComponentAssembly.RootComponent.GetChildren()}
        require(set(components)=={Path(n).stem.upper() for n in spec['parts']}, 'Unexpected component set')
        require(set(targets)<=set(components),'Missing dependent component')
        report['fully_loaded_now']=a.load_fully(list(components.values()),update=False)
        for key,c in components.items():
            p=c.Prototype
            require(p.IsFullyLoaded and Path(p.FullPath).resolve()==folder/(key+'.prt'),
                    'Component outside copy or partially loaded '+key)
        report['all_prototypes_local']=True
        driver=datum.Expressions.FindObject('deck_y')
        original=driver.RightHandSide
        require(abs(driver.Value-nominal)<1e-6,'Unexpected deck value')
        stages=report['stages']
        stages.append(snapshot(datum,components,targets,'nominal'))
        try:
            stages.append(snapshot(datum,components,targets,'plus_0_5',nominal+.5))
        finally:
            stages.append(snapshot(datum,components,targets,'restored',original))
        report['deltas']=verify(stages,targets,nominal)
        report['result']='PASS'
    except Exception:
        report['error']=traceback.format_exc().replace(str(folder),'.')
        raise
    finally:
        settings.ComponentLoadMethod, settings.UsePartialLoading, settings.ComponentsToLoad=previous
        h.S.UpdateManager.InterpartDelay=delay
        report['files_unchanged']=bool(before and before==prt_hashes(folder))
        if not report['files_unchanged']:
            report['result']='FAIL'
        (folder/'edit.json').write_text(json.dumps(report,indent=2,default=str)+'\n',encoding='utf-8')
    return report


if __name__=='__main__':
    require(sys.argv[3]=='edit','Use edit mode')
    run(Path(sys.argv[1]).resolve(),Path(sys.argv[2]).resolve())
