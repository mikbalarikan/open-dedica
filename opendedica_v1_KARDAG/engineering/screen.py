"""Read the installed STEP, run the lead dimensional checks, prepare viewer buffers."""
from build import *
import math,itertools,base64,struct,time,os
from collections import Counter
import build
import numpy as np
modules()
b=build.b
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common
from OCP.BRepExtrema import BRepExtrema_DistShapeShape
from OCP.BRepGProp import BRepGProp
from OCP.GProp import GProp_GProps
def pair(a,c):
    return math.sqrt(sum(max(0,a[i]-c[i+3],c[i]-a[i+3])**2 for i in range(3)))
def union(boxes):
    return [min(r[i] for r in boxes) for i in range(3)]+[max(r[i] for r in boxes) for i in range(3,6)]
def exact(a,c):
    d=BRepExtrema_DistShapeShape(a.wrapped,c.wrapped)
    if not d.IsDone():return 'indeterminate',None,None
    gap=d.Value()
    if gap>1.e-7:return 'separate',round(gap,7),0
    op=BRepAlgoAPI_Common(a.wrapped,c.wrapped)
    if not op.IsDone() or op.Shape().IsNull():return 'indeterminate',gap,None
    v=GProp_GProps()
    BRepGProp.VolumeProperties_s(op.Shape(),v)
    vol=v.Mass()
    if vol<0:return 'indeterminate',gap,vol
    return ('intersection' if vol>0 else 'touch'),gap,vol
def sweep(pairs,body,box):
    cache=Path(os.environ.get('TEMP',str(ass)))/'kardag-pair-v5.json'
    memo=get(cache) if cache.exists() else {}
    signatures={k:sha(folder(k[:6])/(k[:6]+'.step')) if k.startswith('TC-') else str(box[k]) for k in body}
    out=[]
    clashes=[]
    for n,(a,c) in enumerate(pairs):
        low=pair(box[a],box[c])
        kind,gap,vol='box_lower_bound',round(low,6),0
        assigned=a.startswith('OD-') and c.startswith('OD-')
        if assigned:kind,gap,vol='see independent pair table',round(low,6),None
        if not assigned and low<.25:
            print('Review',a,c,flush=True)
            key=' '.join([a,signatures[a],c,signatures[c]])
            if key not in memo:
                try:memo[key]=exact(body[a],body[c])
                except Exception as e:print('failure',a,c,e);memo[key]=('indeterminate',None,None)
                if len(memo)%10==0:save(cache,memo)
            kind,gap,vol=memo[key]
        issue=''
        if kind in ('intersection','indeterminate'):
            issue='package_conflict' if a.startswith('OD-') and c.startswith('OD-') else 'model_error'
            print(kind,a,c,vol,flush=True)
            clashes.append([a,c,kind,vol,issue])
        out.append([a,c,kind,gap,vol,issue])
    save(cache,memo)
    with (ass/'lead-pairs.csv').open('w',encoding='utf8',newline='') as f:
        writer=csv.writer(f,lineterminator='\n')
        writer.writerow(['a','b','method_or_result','gap_or_lower_bound_mm','common_mm3','initial_class_if_flagged'])
        writer.writerows(out)
    return dict(count=len(out),results=dict(Counter(r[2] for r in out)),flagged=clashes,heat_lower_bounds_mm={c if a=='OD-H11' else a:d for a,c,kind,d,vol,issue in out if 'OD-H11' in (a,c) and rows[(c if a=='OD-H11' else a)[:6]]['printer_or_source'] in ['K1C','Kobra Max 3']})
def massmodel(body):
    # Illustrative uniform effective density for polymer shells. Individual assumed donor mass in grams.
    mass={'OD-H01':520,'OD-H11':660,'OD-H24':65,'OD-H22':120,'OD-G10':405,'OD-G04':90,'OD-E01':110,'OD-E02':30}
    loads={'machine':[],'dock':[],'drawer':[]}
    for label,o in body.items():
        k=label[:6]
        group='drawer' if k=='TC-W19' else 'dock' if k in ('TC-C06','TC-C29','TC-C37','TC-F18','TC-W02','TC-W03','TC-W04','TC-W05','TC-W06','TC-W07','TC-W08','TC-W09','TC-W18') else 'machine'
        density=7.8 if k=='TC-F22' else .8 if rows[k]['printer_or_source'] in ('K1C','Kobra Max 3') else 1.
        wt=mass.get(k,o.volume*density/1000)
        center=list(o.center(b.CenterOf.MASS))
        loads[group].append([label,wt,center])
    save(ass/'assumed_masses.json',loads)
    def eval_group(name,pts,poly):
        m=sum(p[1] for p in pts)
        x,y,z=[sum(p[1]*p[2][i] for p in pts)/m for i in range(3)]
        angles=[math.degrees(math.atan2(d,y+33)) for d in [x-poly[0],poly[1]-x,z-poly[2],poly[3]-z]]
        return dict(g=m,xyz=[x,y,z],tilt_L_R_rear_front_deg=angles)
    result={}
    for name,poly in [('machine',[-110,110,-295,90]),('dock',[-114,42,-344.5,-312.5]),('drawer',[-99,55,-300,84])]:
        result[name]=eval_group(name,loads[name],poly)
        if name!='machine':
            water=[-36,124.27,-328.5] if name=='dock' else [-22,-22.2,-108]
            result[name+'_full']=eval_group(name,loads[name]+[['1L',1000,water]],poly)
    results=[]
    for ang in (-55,-30,0,10):
        for force in (0,20,40):
            # assumed tangential horizontal load at y=160, conservative side and front moments
            t=math.radians(ang)
            x0,y0,z0=result['machine']['xyz']
            weight=result['machine']['g']*.00981
            margins=[(110-abs(x0))*weight-193*force*abs(math.cos(t)),min(90-z0,z0+295)*weight-193*force*abs(math.sin(t))]
            results.append(dict(pose_deg=ang,force_N=force,margin_Nmm=margins,remaining_tilt_deg=[math.degrees(math.atan2(m,(y0+33)*weight)) for m in margins]))
    result['static_lock_examples']=results
    result['dry_g']=sum(result[k]['g'] for k in loads)
    return result
def preview(body):
    listing=[]
    for label,o in body.items():
        k=label[:6]
        vs,fs=o.tessellate(.08,.18)
        verts=np.array([tuple(x) for x in vs],dtype='f4')
        tri=np.array(fs,dtype='<u4')
        # 0.01 mm coordinates relative to each bbox centre.
        offset=(verts.min(0)+verts.max(0))/2
        packed=np.rint((verts-offset)*100)
        assert abs(packed).max()<32767
        raw=packed.astype('<i2').tobytes()
        row=rows[k]
        listing.append(dict(id=label,code=k,name=row['baseline_name'].split(' (')[0],supply=row['printer_or_source'],center=offset.tolist(),v=base64.b64encode(raw).decode(),t=base64.b64encode(tri.tobytes()).decode()))
    save(ass/'viewer-data.js','const parts='+json.dumps(listing,separators=(',',':'),ensure_ascii=False)+';')
    print('Viewer ready',len(listing),flush=True)
if __name__=='__main__':
    stepfile=ass/'KARDAG.step'
    bodies={o.label:o for o in walk(b.import_step(stepfile))}
    records=get(ass/'placements.json')
    assert bodies.keys()==records.keys(),(list(bodies),set(records)^set(bodies))
    boxes={k:bounds(o) for k,o in bodies.items()}
    rt={k:{'bbox_max_delta':max(abs(a-c) for a,c in zip(boxes[k],records[k]['bbox'])),'volume_delta':o.volume-records[k]['volume'],'valid':bool(o.is_valid),'solids':len(o.solids())} for k,o in bodies.items()}
    save(ass/'roundtrip.json',rt)
    print('STEP read',len(rt),max(r['bbox_max_delta'] for r in rt.values()),[k for k,v in rt.items() if not v['valid']],flush=True)
    preview(bodies)
    res={'sha256':sha(stepfile),'installed_bbox':union([v for k,v in boxes.items() if not k.startswith('OD-G10')]),'operating_bbox':union(list(boxes.values())),'loads':massmodel(bodies)}
    save(ass/'lead-screen.json',res)
    print('Envelope',res['installed_bbox'],'dry g',res['loads']['dry_g'],flush=True)
    res.update(sweep(itertools.combinations(bodies,2),bodies,boxes))
    save(ass/'lead-screen.json',res)
    print(res['results'],flush=True)
