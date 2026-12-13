"""Sedef 02, millimetres. Run with NX 2206 and the v2 journal launcher, after prepare.py."""
import os
import sys
import json
import math
import traceback
from collections import Counter
from pathlib import Path

sys.path.insert(0, os.environ['NXH_DIR'])
import nxh as h
import nxf as f

out = Path(sys.argv[1])
res = dict(result="FAIL", sketches={}, bodies=[], checks={})
parts = {}
source = {}
X, Y, Z = (1,0,0), (0,1,0), (0,0,1)
keys = [(-26.6121,218.743), (0,214), (26.4751,219.2256)]
masters = dict(case_w=168, nose_r=35, skin_t=2.4, crown_y=245, throat_r=26, tank_t=2.5,
               key_d=19, grille_n=13, slot_pitch=8, slot_w=4, group_bore=111, tray_t=2.5)

def log(msg):
    with (out / 'progress.txt').open('a') as fp:
        fp.write(str(msg)+'\n')

def check(name, passed, value):
    res["checks"][name] = value
    if not passed:
        raise ValueError((name, value))

def nominal(x):
    return f._num(p,x)

def mark(name, b):
    b.SetName(name)
    parts[name] = b
    log(name)
    return b

def sk_done(s, name, hp):
    st = f.finish_sketch(s)
    res["sketches"][name] = st
    assert st["status"] == "WellConstrained" and st["dof"] == 0, (name,st)
    s.Feature.SetName(name+'_section')
    s.Blank()
    return h.section_feature(p,[s.Feature],help_point=hp,curves_only=True)

def rect(name,w,depth,z,lo,hi,x=0,target=None,front=False):
    s=f.new_sketch(p,D.xy if front else D.xz,D.x,D.origin,'SK_'+name)
    c=(x,z,0) if front else (x,0,z)
    f.sketch_rect_centered(p,s,h.point(p,*c),w,depth)
    hp = list(map(nominal,c))
    hp[0] += nominal(w)/2
    sec=sk_done(s,name,hp)
    feat=h.extrude(p,sec,Z if front else Y,lo,hi,op=h.BOOL.Subtract if target else None,target=target)
    feat.SetName(name+'_extrude')
    return feat if target else mark(name,feat.GetBodies()[0])

def upright(b, filter_z=lambda z:True):
    return h.edges(b,lambda a: a[4]-a[1]>0.5 and filter_z(a[2]))

def round_plan(b,r,rr=None):
    if rr is None:
        edges=upright(b)
        assert len(edges)==4
        return f.edge_blend(p,[(edges,r)])
    split=(h.bbox(b)[2]+h.bbox(b)[5])/2
    return f.edge_blend(p,[(upright(b,lambda z:z>split),r),(upright(b,lambda z:z<split),rr)])

def soften(b,r,axis=1):
    bb=h.bbox(b)
    return f.edge_blend(p,[(h.edges_at(b,axis,bb[axis])+h.edges_at(b,axis,bb[axis+3]),r)])

def slab(name,w,z0,z1,lo,hi,r,edge=0,back=None,x=0):
    b=rect(name,w,z1-z0,(z0+z1)*0.5,lo,hi,x)
    round_plan(b,r,back)
    if edge:
        soften(b,edge)
    return b

def open_shell(b,wall,ends):
    before=h.volume(p,b)
    faces=[h.one(h.faces(b,at=(1,yy))) for yy in ends]
    f.shell(p,b,faces,wall)
    v=h.volume(p,b)
    check(b.Name+' shell',0<v<before,[before,v])

def outside():
    b=slab('S01_Mantle','case_w',-139,105,1.5,'crown_y','nose_r',back=13)
    h.block(p,(-105,-10,-35),(210,197,170),op=h.BOOL.Subtract,target=b)
    fil=h.one([e for e in h.edges_at(b,1,187) if abs(h.bbox(e)[5]+35)<.01])
    f.edge_blend(p,[([fil],'throat_r')])
    # Tangent chain follows the whole bay outline including both radiused returns.
    seed=h.one([e for e in h.edges_at(b,1,187) if abs(h.bbox(e)[2]-105)<.01])
    f.edge_blend(p,[(f.tangent_edges(p,seed),4)])
    open_shell(b,'skin_t',[1.5,245])
    log('bore')
    h.cylinder(p,(0,170,32),Y,'group_bore',30,op=h.BOOL.Subtract,target=b)
    f.hole(p,b,[(x,y,105) for x,y in keys],'key_d+2.4',depth=4,vector=(0,0,-1))
    f.hole(p,b,[(51,216,105)],3.8,depth=4,vector=(0,0,-1))
    check('case width',abs(h.bbox(b)[3]-84)<.01,h.bbox(b))
    slab('S02_Shadow','case_w-6',-136,102,245,246.2,32,.28,11)
    slab('S03_Crown','case_w-1',-138.5,104.5,246.2,251,34.5,2.15,12.5)
    slab('S04_Plinth','case_w-13',-189,98.5,-9,-3,30,2.4,16)
    slab('S05_Deck','case_w',-195,105,-3,1.5,'nose_r',1.2,19)
    screen=rect('S06_Liner','case_w-12',148,77,-35,-33.5,front=True)
    f.edge_blend(p,[(h.edges(screen,lambda a:a[5]-a[2]>1),9)])
    soften(screen,.55,2)
    tank=slab('S07_Reservoir','case_w-2',-195,-141,1.5,245,18)
    f.edge_blend(p,[(h.edges_at(tank,1,1.5),4)])
    open_shell(tank,'tank_t',[245])
    slab('S08_TankCap','case_w-2',-195,-141,245,250.5,18,2)
    return tank

def tray():
    b=rect('S09_Collector','case_w',135,37.5,1.5,17)
    walls=[fc for fc in b.GetFaces() if abs(h.face_data(fc)[2][1])<0.5]
    f.draft_faces(p,walls,(0,-1,0),.7,stationary_faces=h.faces(b,at=(1,17)))
    round_plan(b,'nose_r',11)
    f.edge_blend(p,[(h.edges_at(b,1,1.5),3.1)])
    open_shell(b,'tray_t',[17])
    g=slab('S10_Grate','case_w-3',-28.5,103.5,17,19.5,33.5,.75,9.5)
    v=h.volume(p,g)
    cut=rect('Drain',114,'slot_w',-11,16,21,target=g)
    join=h.edges(g,lambda a: abs(abs(a[0])-57)<.01 and a[4]-a[1]>2.4 and -14<a[2]<-8)
    assert len(join)==4, len(join)
    end=f.edge_blend(p,[(join,1.94)])
    seed=v-h.volume(p,g)
    f.pattern_linear(p,[cut,end],Z,'grille_n','slot_pitch')
    actual=(v-h.volume(p,g))/seed
    check('grate repeated volume',abs(actual-13)<.001,actual)

def frame():
    for sig,label in [(-1,'L'),(1,'R')]:
        slab('S11_Post_'+label,10,-64,-41,1.5,205,2,.6,x=sig*68)
        slab('S12_Arm_'+label,10,-64,70,205,215,3,.7,x=sig*68)
    bridge=slab('S13_Bridge',126,-23,86,205,211,12,.9)
    f.hole(p,bridge,[(0,211,32)],52,vector=(0,-1,0))
    f.hole(p,bridge,[(i*55,211,k) for i in (-1,1) for k in (-11,74)],4.5,vector=(0,-1,0))

def turn(name,x,y,z,low,high,outer,inner=0,r=0,front=False):
    # A closed radial rectangle in XY or XZ with local axial datum, then move onto the mating axis.
    s=f.new_sketch(p,D.xz if front else D.xy,D.x,D.origin,'SK_'+name)
    center='((%s)+(%s))/2'%(inner,outer)
    mid=(low+high)*.5
    c=(center,0,mid) if front else (center,mid,0)
    f.sketch_rect_centered(p,s,h.point(p,*c),'(%s)-(%s)'%(outer,inner),high-low)
    hp=(nominal(outer),0,mid) if front else (nominal(outer),mid,0)
    sec=sk_done(s,name,hp)
    feat=f.revolve(p,sec,f.axis_from(p,D.z if front else D.y))
    feat.SetName(name+'_turn')
    b=mark(name,feat.GetBodies()[0])
    volume=h.volume(p,b)
    exact=math.pi*(nominal(outer)**2-nominal(inner)**2)*(high-low)
    check(name+' radial volume',abs(volume/exact-1)<1e-5,volume)
    if r:
        soften(b,r,2 if front else 1)
    f.move_object(p,[b],'delta',(x,y,z))
    return b

def furniture():
    turn('S14_Collar',0,0,32,178.1,190,55,50.5,.75)
    turn('S15_Lip',0,0,32,175.3,178.1,54.5,51,.7)
    for i,(x,y) in enumerate(keys,1):
        turn('S16_Seat_'+str(i),x,y,0,101.5,105.15,10.5,'key_d/2+0.2',.2,True)
        turn('S17_Key_'+str(i),x,y,0,101.5,107.2,'key_d/2',r=.85,front=True)
    turn('S18_Beacon',51,216,0,102,105.45,1.75,r=.35,front=True)
    for i,(x,z) in enumerate([(-57,-164),(57,-164),(-57,67),(57,67)],1):
        turn('S19_Pad_'+str(i),x,0,z,-14,-9,11,r=1.15)

def import_refs():
    recs=json.loads((out/'donors.json').read_text())
    p.Preferences.Modeling.DistanceToleranceData=.001
    new=f.step_import(p,str(out/'donors.step'),str(out/'ref.prt'))
    p.Preferences.Modeling.DistanceToleranceData=.01
    available=[b for b in new if b.IsSolidBody]
    # The NX 2206 AP214 reader can omit OD-H24. Identify this specific omission,
    # keep a record and verify every remaining volume before exporting.
    if len(available)==len(recs)-1 and not any(h.bbox(b)[1]>196 and h.bbox(b)[5]<-70 for b in available):
        res['untranslated']=['OD-H24']
        recs=[r for r in recs if r['name']!='OD-H24']
    check('donor solid count',len(available)==len(recs),len(available))
    for record in recs:
        b=min(available,key=lambda o:sum(abs(a-b) for a,b in zip(h.bbox(o),record['bbox'])))
        name=record['name']
        delta=abs(h.volume(p,b)/record['volume']-1)
        check(name+' import volume',delta<.0001,delta)
        available.remove(b)
        source[name]=record['bbox']
        mark(name,b)

def finish():
    check('solid count',len(parts)==len(h.solids(p)),len(parts))
    errors=h.feature_errors(p)
    check('feature errors',not errors,errors)
    top,internal=h.top_features(p)
    res['features']=[dict(type=a.FeatureType,name=a.Name or a.GetFeatureName()) for a in top]
    res['counts']=dict(Counter(a.FeatureType for a in top))
    res['internal']=internal
    for name,b in parts.items():
        b.SetName(name)
        b.Unblank()
        rec=dict(name=name,bbox=h.bbox(b),volume=h.volume(p,b),healthy=h.body_ok(p,b))
        if name in source:
            rec['optimal_bbox']=source[name]
        res['bodies'].append(rec)
    h.write_json(str(out/'result.json'),res)
    log('export')
    p.ModelingViews.WorkView.Fit()
    stp=str(out/'Sedef-02.step')
    f.step_export(p,stp,ap242=False)
    log('readback')
    rt=f.step_roundtrip_check(stp,str(out),restore=p,part=p)
    res['readback']={k:rt[k] for k in ['schema','solids','bbox','volume','healthy','match','max_rel']}
    assert rt['healthy'] and rt['match'] and all(r['healthy'] for r in res['bodies'])
    res['result']='PASS'

try:
    (out/'progress.txt').write_text('Sedef 02\n')
    p=h.new_part(str(out/'Sedef-02.prt'))
    D=h.Datums(p)
    for k,v in masters.items():
        h.expr(p,k,v,None if k=='grille_n' else 'mm')
    tank=outside()
    tray()
    frame()
    furniture()
    vols=[h.volume(p,tank)]
    for val in [2.8,masters['tank_t']]:
        h.set_expr(p,'tank_t',val)
        h.update()
        vols.append(h.volume(p,tank))
    check('tank wall regeneration',vols[1]>vols[0] and abs(vols[2]-vols[0])<.01,vols)
    h.save(p)
    log('donors')
    import_refs()
    finish()
except Exception:
    res['error']=traceback.format_exc()
    log(res['error'])
h.write_json(str(out/'result.json'),res)
log(res['result'])
