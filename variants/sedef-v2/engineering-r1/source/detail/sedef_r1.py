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
               key_d=19, grille_n=13, slot_pitch=8, slot_w=4, group_bore=111, tray_t=4)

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
    slab('S02_Shadow','case_w-1',-138.5,104.5,245,246.2,34.5,0,12.5)
    slab('S03_Crown','case_w-1',-138.5,104.5,246.2,251,34.5,2.15,12.5)
    slab('S04_Plinth','case_w-13',-189,98.5,-9,-3,30,2.4,16)
    slab('S05_Deck','case_w',-195,105,-3,1.5,'nose_r',1.2,19)
    screen=rect('S06_Liner','case_w-12',148,77,-34.8,-33.3,front=True)
    f.edge_blend(p,[(h.edges(screen,lambda a:a[5]-a[2]>1),9)])
    soften(screen,.55,2)
    tank=slab('S07_Reservoir','case_w-2',-195,-141,6.5,245,18)
    open_shell(tank,'tank_t',[6.5,245])
    slab('S08_TankCap','case_w-2',-195,-141,245,250.5,18,2)
    return tank

def tray():
    b=rect('S09_Collector','case_w',135,37.5,1.5,17)
    walls=[fc for fc in b.GetFaces() if abs(h.face_data(fc)[2][1])<0.5]
    f.draft_faces(p,walls,(0,-1,0),.7,stationary_faces=h.faces(b,at=(1,17)))
    round_plan(b,'nose_r',11)
    f.edge_blend(p,[(h.edges_at(b,1,1.5),5.6)])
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
    f.hole(p,bridge,[(i*44,211,k) for i in (-1,1) for k in (-12,76)],3.4,vector=(0,-1,0))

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
    turn('S14_Collar',0,0,32,187,190,55,50.5,.35)
    turn('S15_Lip',0,0,32,175.3,187,55,50.5,.55)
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
        if name=='OD-E01':
            f.move_object(p,[b],'delta',(0,0,-4))
            source[name]=[q-4 if i%3==2 else q for i,q in enumerate(source[name])]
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

# Hardware reference geometry. Shaft dimensions are envelope diameters.
def locate_y(b,origin,axis):
    rotation={(1,0,0):(Z,-90),(-1,0,0):(Z,90),(0,-1,0):(Z,180),
              (0,0,1):(X,90),(0,0,-1):(X,-90)}
    if tuple(axis) != Y:
        vec,angle=rotation[tuple(axis)]
        f.move_object(p,[b],'angle',angle,vec=vec)
    if any(abs(a)>1e-7 for a in origin):
        f.move_object(p,[b],'delta',tuple(origin))
    return b

def pin(name,origin,axis,length,od,id=0,edge=.15):
    s=f.new_sketch(p,D.xy,D.x,D.origin,'SK_'+name)
    f.sketch_rect_centered(p,s,h.point(p,(od+id)/4,length*.5,0),(od-id)/2,length)
    sec=sk_done(s,name,(od*.5,length*.5,0))
    feat=f.revolve(p,sec,f.axis_from(p,D.y))
    feat.SetName(name+'_turn')
    b=mark(name,feat.GetBodies()[0])
    if edge:
        soften(b,edge)
    return locate_y(b,origin,axis)

def cap(name,origin,axis,d,length):
    R={2:3.8,2.5:4.5,3:5.5,3.5:6,4:7,5:8.5}.get(d,1.8*d)*.5
    P=h.P
    hx,hy=P(50,0,0),P(0,50,0)
    s=f.new_sketch(p,D.xy,D.x,D.origin,'SK_'+name)
    pts=[(0,0),(R,0),(R,d),(d/2,d),(d/2,d+length),(0,d+length)]
    ls=f.hv_polygon(p,s,pts,lambda u,v:P(u,v,0))
    for i,(u,v) in enumerate(pts):
        ref,rh,value=(D.y,hy,u) if i%2 else (D.x,hx,v)
        f.pdim(s,ref,rh,ls[i],f.A.StartPoint,P(u+6,v+4,0),str(value))
    sec=sk_done(s,name,(R*.7,0,0))
    feat=f.revolve(p,sec,f.axis_from(p,D.y))
    feat.SetName(name+'_profile')
    b=mark(name,feat.GetBodies()[0])
    f.edge_blend(p,[(h.edges_at(b,1,0)+h.edges_at(b,1,d+length),.15)])
    return locate_y(b,[q-d*a for q,a in zip(origin,axis)],axis)


# R1. Axis x right, y up, z towards cup. Sectioned major threads stand for mating hardware.
down=(0,-1,0)
aft=(0,0,-1)
def join_block(name,b,x,z,w,d,y0,y1):
    s=f.new_sketch(p,D.xz,D.x,D.origin,'SK_'+name)
    f.sketch_rect_centered(p,s,h.point(p,x,0,z),w,d)
    sec=sk_done(s,name,(x+w/2,0,z))
    feat=h.extrude(p,sec,Y,y0,y1,op=h.BOOL.Unite,target=b)
    feat.SetName(name+'_boss')

def closure():
    skin,rim,lid,foot,deck=[parts[a] for a in ('S01_Mantle','S02_Shadow','S03_Crown','S04_Plinth','S05_Deck')]
    # The centre of this gasket stays open. Break the cut corners for the steel rule.
    rect('Gasket_window',122,206,-16,244,247,target=rim)
    edges=h.edges(rim,lambda a:abs(abs(a[0])-61)<.02 and a[4]-a[1]>1.1)
    assert len(edges)==4,len(edges)
    f.edge_blend(p,[(edges,9)])
    base_points=[(i*71.5,z) for i in (-1,1) for z in (-120,-78)]
    cap_points=[(i*71.5,-120) for i in (-1,1)]
    for j,(x,z) in enumerate(base_points+cap_points):
        top=j>=4
        low,high=(232,245) if top else (1.5,14.5)
        join_block('Lug_'+str(j+1),skin,math.copysign(74,x),z,16,13,low,high)
        corners=h.edges(skin,lambda a:abs(a[0]-math.copysign(66,x))<.01 and abs(a[1]-low)<.01 and abs(a[4]-high)<.01 and abs(a[2]-z)<7)
        assert len(corners)==2,len(corners)
        f.edge_blend(p,[(corners,3)])
        ori=down if top else Y
        seat=high if top else low
        f.hole(p,skin,[(x,seat,z)],4.6,depth=8,vector=ori)
        pin('M01_Insert_'+str(j+1),(x,seat,z),ori,6,4.6,3,.08)
    f.hole(p,deck,[(x,1.5,z) for x,z in base_points],3.4,vector=down)
    f.hole(p,foot,[(x,-9,z) for x,z in base_points],3.4,cbore=(6.5,3.5),vector=Y)
    for j,(x,z) in enumerate(base_points):
        cap('F01_Base_'+str(j+1),(x,-5.5,z),Y,3,12)
    for j,x in enumerate((-68,68)):
        arm=parts['S12_Arm_'+('L' if x<0 else 'R')]
        f.hole(p,arm,[(x,215,36)],3,depth=9,vector=down)
        pin('M02_CrownTube_'+str(j+1),(x,215,36),Y,30,9,3.5,.2)
        cap_points.append((x,36))
    f.hole(p,rim,[(x,245,z) for x,z in cap_points],4,vector=Y)
    f.hole(p,lid,[(x,251,z) for x,z in cap_points],3.4,cbore=(6.5,3.4),vector=down)
    for j,(x,z) in enumerate(cap_points):
        # 2.6 total grip above boss, 5.4 effective engagement
        cap(('F02_Rear_' if j<2 else 'F03_Front_')+str(1+j%2),(x,247.6,z),down,3,8 if j<2 else 40)
    f.hole(p,foot,[(x,-9,48) for x in (-51,51)],3.4,cbore=(6.5,3.5),vector=Y)
    f.hole(p,deck,[(x,-3,48) for x in (-51,51)],3,vector=Y)
    for j,x in enumerate((-51,51)):
        cap('F04_Toe_'+str(j+1),(x,-5.5,48),Y,3,6)

def structure():
    deck,foot,bridge=[parts[a] for a in ('S05_Deck','S04_Plinth','S13_Bridge')]
    for sign,side in ((-1,'L'),(1,'R')):
        x=sign*68
        post,arm=parts['S11_Post_'+side],parts['S12_Arm_'+side]
        zs=(-58,-47)
        for part,y,dia,direction,depth in ((deck,-3,4.5,Y,None),(foot,-9,9,Y,None),
                (post,1.5,4,Y,12),(post,205,4,down,10),(arm,215,4.5,down,None)):
            f.hole(p,part,[(x,y,z) for z in zs],dia,depth=depth,vector=direction)
        # Carrier screws between and below the two end-tapped post holes.
        toward=(-sign,0,0)
        if sign>0:
            f.hole(p,post,[(73,y,-53) for y in (114,141)],3.1,depth=8.5,vector=toward)
        f.hole(p,post,[(sign*73,y,-52.5) for y in (188,199)],3.4,vector=toward)
        f.hole(p,arm,[(sign*73,208,z) for z in (0,54)],3.4,vector=toward)
        f.hole(p,bridge,[(sign*63,208,z) for z in (0,54)],3,depth=10,vector=toward)
        for j,z in enumerate(zs):
            suffix=side+str(j+1)
            cap('F05_Heel_'+suffix,(x,-3,z),Y,4,12)
            cap('F06_Arm_'+suffix,(x,215,z),down,4,16)
            cap('F07_Bridge_'+suffix,(sign*73,208,(0,54)[j]),toward,3,16)
            cap('F08_Bay_'+suffix,(sign*73,(188,199)[j],-52.5),toward,3,16)
    f.hole(p,bridge,[(x,208,86) for x in (-43,43)],3,depth=7,vector=aft)
    for j,(x,z) in enumerate([(x,z) for x in (-44,44) for z in (-12,76)]):
        pin('M03_GroupInsert_'+str(j+1),(x,205,z),down,5,4,3,.08)
        cap('F09_Group_'+str(j+1),(x,211,z),down,3,10)
    hot=[(x,-121.5) for x in (-53,-18,17)]
    pump=[(x,z) for x in (1.475,41.475) for z in (-109.325,-58.325)]
    f.hole(p,deck,[(x,1.5,z) for x,z in hot+pump],3,vector=down)
    for j,(x,z) in enumerate(hot):
        cap('F10_Heat_'+str(j+1),(x,4.5,z),down,3,6)
    for j,(x,z) in enumerate(pump):
        cap('F11_Pump_'+str(j+1),(x,5.5,z),down,3,8)
    closure()

def docking():
    tank,cover,deck,grate,pan=[parts[k] for k in ('S07_Reservoir','S08_TankCap','S05_Deck','S10_Grate','S09_Collector')]
    base=slab('S20_TankFloor',166,-195,-141,1.5,6.5,18)
    f.edge_blend(p,[(h.edges_at(base,1,1.5),1.2)])
    for part,z,depth in ((base,-168,2.4),(pan,34,2.4)):
        f.hole(p,part,[(x,1.5,z) for x in (-46,46)],4.6,depth=depth,vector=Y)
        f.hole(p,deck,[(x,1.5,z) for x in (-46,46)],4,depth=3.3,vector=down)
        for j,x in enumerate((-46,46)):
            pin('M04_Dowel_'+('Tank' if z<0 else 'Tray')+str(j+1),(x,-1.5,z),Y,5,4,0,.25)
    # Grate and cap guide blocks seat inside the removable tray and tank. Film included in heights.
    for j,(x,z) in enumerate([(x,z) for x in (-69,69) for z in (-21,85)]):
        slab('S21_Stop_'+str(j+1),8,z-4,z+4,13,17,2,.25,x=x)
    for j,(x,z) in enumerate([(x,z) for x in (-56,56) for z in (-188,-148)]):
        join_block('Tank_key_'+str(j+1),cover,x,z,12,8,241,245.5)
        edges=h.edges(cover,lambda a:abs(a[1]-241)<.01 and a[4]-a[1]>3.9 and abs(a[0]-x)<7)
        f.edge_blend(p,[(edges,2)])
    # Clearance for two over-lid mock hoses, not a pressure or water seal.
    for plate,yy,zz in ((cover,250.5,-168),(parts['S03_Crown'],251,-105)):
        f.hole(p,plate,[(x,yy,zz) for x in (17,34)],10,vector=down)

# Sedef 02 thermal and pump supports. Machine coordinates in mm.
def _thermal_add(name, target, x, z, width, depth, lo, hi):
    before = h.volume(p, target)
    s = f.new_sketch(p, D.xz, D.x, D.origin, 'SK_' + name)
    f.sketch_rect_centered(p, s, h.point(p, x, 0, z), width, depth)
    sec = sk_done(s, name, (x + nominal(width)/2, 0, z))
    feature = h.extrude(p, sec, Y, lo, hi, op=h.BOOL.Unite, target=target)
    feature.SetName(name + '_join')
    add = h.volume(p, target) - before
    check(name + ' added mm3', add > 0, add)
    return feature


def _thermal_bore(name, target, x, length):
    before = h.volume(p, target)
    feat, _ = h.cylinder(p, (x, 43.075, -84.025), X, 'th_saddle_d', length,
                         op=h.BOOL.Subtract, target=target)
    feat.SetName(name + '_seat')
    cut = before - h.volume(p, target)
    check(name + ' removed mm3', 0 < cut < before, cut)


def thermal():
    # Separate parameters for the access relief and the elastomer interface.
    for k, v in [('th_window_h', 48), ('th_saddle_d', 53.3), ('th_foot_w', 94),
                 ('th_deck_d', 3.4), ('th_rib_w', 6)]:
        h.expr(p, k, v, 'mm')
    y_down = (0,-1,0)
    rear, front = -130.495, -127.495
    axes = [(-37.404423, 160.243502), (7.225577, 149.143502)]
    web = rect('T01_Backstay', 'th_foot_w', 175.5, 89.25, rear, front, x=-17, front=True)
    _thermal_add('T01_Base', web, -17, -122.9975, 'th_foot_w', 14.995, 1.5, 4.5)
    heel = h.edges(web, lambda a: a[3]-a[0] > 90 and abs(a[1]-4.5)<.01 and abs(a[2]-front)<.01)
    toe = h.edges(web, lambda a: a[3]-a[0] > 90 and abs(a[1]-1.5)<.01 and abs(a[2]-rear)<.01)
    assert len(heel)==len(toe)==1
    f.edge_blend(p, [(heel,2.5),(toe,5.5)])
    top = h.edges(web, lambda a: a[5]-a[2] > 2.9 and abs(a[1]-177)<.01 and abs(a[4]-177)<.01)
    f.edge_blend(p, [(top, 8)])
    # Twin openings keep access to the pump and thermoblock from the back.
    v0 = h.volume(p, web)
    for i, cy in enumerate((41,104)):
        rect('T01_Window_' + str(i+1), 70, 'th_window_h', cy, rear-1, front+1,
             x=-17, target=web, front=True)
    inside = h.edges(web, lambda a: 2.99 < a[5]-a[2] < 3.01 and
                     abs(abs(a[0]+17)-35)<.01 and 14 < a[1] < 132)
    assert len(inside) == 8, len(inside)
    f.edge_blend(p, [(inside,7)])
    expected = 2 * 3 * (70*48 - (4-math.pi)*49)
    check('T01 window pair', abs(v0-h.volume(p,web)-expected)<.05, expected)
    f.hole(p, web, [(x, y, rear) for x,y in axes], 4, vector=Z)
    f.hole(p, web, [(x,4.5,-121.5) for x in (-53,-18,17)], 'th_deck_d', vector=y_down)
    f.hole(p, web, [(x,169.5,rear) for x in (-55,-20)], 'th_deck_d', vector=Z)
    v1 = h.volume(p, web)
    h.set_expr(p,'th_window_h',47)
    h.update()
    v2 = h.volume(p, web)
    h.set_expr(p,'th_window_h',48)
    h.update()
    v3 = h.volume(p, web)
    check('T01 service opening edit', abs(v2-v1-420)<.05 and abs(v3-v1)<.01,[v1,v2,v3])
    for i, (x,y) in enumerate(axes):
        pin(('T02_Spacer_A','T03_Spacer_B')[i], (x,y,front), Z, (10.1,37.7)[i], 7, 4, .12)
        cap(('T04_Retainer_A','T05_Retainer_B')[i], (x,y,rear), Z, (2.5,3)[i], (19,45)[i])

    # OD-H01 is eccentric. Machine the saddles about the coil, not the shaft.
    x0, yc, zc = 25.475, 43.075, -84.025
    tower_z = (zc-30.25, zc+30.25)
    base = slab('T06_Cradle',52,-115,-51.5,1.5,5.5,4,x=21.475)
    for i, x in enumerate((5.475,33.475)):
        _thermal_add('T06_Rib_' + str(i+1), base,x,zc,'th_rib_w',42,5,24.3)
    _thermal_bore('T06_Ribs',base,0,40)
    for i,z in enumerate(tower_z):
        _thermal_add('T06_Tower_' + str(i+1),base,x0,z,8,5.5,5.5,61.075)
    f.hole(p,base,[(x0,61.075,z) for z in tower_z],3.1,depth=9,vector=y_down)
    f.hole(p,base,[(x,5.5,z) for x in (1.475,41.475) for z in (-109.325,-58.325)],
           'th_deck_d',vector=y_down)
    # Separate lower and upper pads are clipped to clear the frame and tabs.
    for name, start, span, ylow in [('T07_LowerPad',-.525,38,yc-30),
                                    ('T08_UpperPad',21.475,8,yc)]:
        pin(name,(start,yc,zc),X,span,53.3,47.3,0)
        pad = parts[name]
        initial = h.volume(p,pad)
        h.block(p,(start-1,ylow,zc-19),(span+2,30,38),op=h.BOOL.Intersect,target=pad)
        clipped = h.volume(p,pad)
        check(name+' trimmed pad',0 < clipped < .45*initial, [initial, clipped])

    cover = slab('T09_Yoke',8,zc-33.75,zc+33.75,61.075,72.825,2,x=x0)
    _thermal_bore('T09_Yoke',cover,x0-6,12)
    f.hole(p,cover,[(x0,72.825,z) for z in tower_z],'th_deck_d',
           cbore=(6,3.4),vector=y_down)
    for i,z in enumerate(tower_z):
        cap(('T10_Clamp_A','T11_Clamp_B')[i], (x0,69.425,z),y_down,3,16)
    check('Thermal support bodies',len([k for k in parts if k.startswith('T0') or k in
          ('T10_Clamp_A','T11_Clamp_B')]) == 11,11)

# Sedef 02 dry control hardware. X right, Y up, Z front. All lengths in mm.
E_MOUNT = (
    ("H1", 44.917, 237.0665, 4.044, 3, 6.8),
    ("H2", 44.907, 185.0565, 4.012, 3, 6.8),
    ("H5", -12.599, 239.0415, 2.486, 2, 4.4),
    ("H6", -12.591, 188.0575, 2.460, 2, 4.4),
)
E_DIVIDER = [(x,y) for x in (-58.75,58.75) for y in (195,232)]


def e_panel(name, width, height, x, y, back, front, radius, edge=.15):
    b = rect(name,width,height,y,back,front,x=x,front=True)
    corners = h.edges(b,lambda bounds: bounds[5]-bounds[2] > .5)
    check(name+" corner count",len(corners)==4,len(corners))
    f.edge_blend(p,[(corners,radius)])
    if edge:
        soften(b,edge,2)
    return b


def e_holes(body, name, points, diameter, length, direction, through=False):
    v0 = h.volume(p,body)
    feat = f.hole(p,body,points,diameter,depth=None if through else length,vector=direction)
    feat.SetName(name)
    dv = v0-h.volume(p,body)
    target = math.pi*(diameter/2)**2*length*len(points)
    check(name+" removed volume",abs(dv-target)<.003,[dv,target])


def e_seated(name, b, x, y, z0, z1):
    lo = h.bbox(b)
    err = max(abs(x-(lo[0]+lo[3])/2),abs(y-(lo[1]+lo[4])/2),abs(z0-lo[2]),abs(z1-lo[5]))
    check(name+" datum",err<.001,lo)


def electrical():
    nz = (0,0,-1)
    h.expr(p,"E_carrier_width",126,"mm")
    h.expr(p,"E_divider_t",1.6,"mm")
    h.expr(p,"E_card_t",1.6,"mm")
    # Open lower edge and top return. Bosses start at the PCB back face.
    cradle = e_panel("E01_Cradle","E_carrier_width",62.5,0,212.25,-62,-29.4,1.8,.25)
    rect("E01_Recess",109,64,210,-64,-31.8,target=cradle,front=True)
    corners = h.edges(cradle,lambda a: abs(abs(a[0])-54.5)<.001 and
                      abs(a[1]-242)<.001 and a[5]-a[2]>28)
    check("E01 recess corners",len(corners)==2,len(corners))
    f.edge_blend(p,[(corners,1.2)])
    boss_v = h.volume(p,cradle)
    for key,x,y,bore,d,od in E_MOUNT:
        h.cylinder(p,(x,y,-34.588),Z,od,2.788,op=h.BOOL.Unite,target=cradle)
    measured = h.volume(p,cradle)-boss_v
    target = sum(math.pi*2.788*(row[-1]/2)**2 for row in E_MOUNT)
    check("E01 boss volume",abs(measured-target)<.003,[measured,target])
    roots = [e for e in h.edges_at(cradle,2,-31.8) if 4<h.bbox(e)[3]-h.bbox(e)[0]<7]
    check("E01 boss roots",len(roots)==4,len(roots))
    f.edge_blend(p,[(roots,.22)])
    for d in (3,2):
        pts = [(x,y,-34.588) for key,x,y,bore,size,od in E_MOUNT if size==d]
        e_holes(cradle,"E01_seats_M"+str(d),pts,d+.04,4.75,Z)
    for sig,hand in ((-1,"L"),(1,"R")):
        pts = [(sig*63,y,-52.5) for y in (188,199)]
        e_holes(cradle,"E01_post_"+hand,pts,3.04,7.2,(-sig,0,0))
    e_holes(cradle,"E01_lid_taps",[(x,y,-62) for x,y in E_DIVIDER],2.54,7.2,Z)
    for key,x,y,bore,d,od in E_MOUNT:
        name = "E02_Screw_"+key
        screw = cap(name,(x,y,-36.15),Z,d,6)
        e_seated(name,screw,x,y,-36.15-d,-30.15)
        check(name+" diametral margin",bore>d,bore-d)
    lid = e_panel("E03_Divider",124,62.5,0,212.25,"-62-E_divider_t",-62,2.5)
    e_holes(lid,"E03_clearance",[(x,y,-63.6) for x,y in E_DIVIDER],2.9,1.6,Z,True)
    for i,(x,y) in enumerate(E_DIVIDER,1):
        name = "E04_Screw_"+str(i)
        screw = cap(name,(x,y,-63.6),Z,2.5,8)
        e_seated(name,screw,x,y,-66.1,-55.6)

    # Custom mechanical switch carrier replaces the non-fitting stock E02 assembly.
    card = e_panel("E05_Card",114,27.5,0,217.25,91,"91+E_card_t",3,.12)
    e_holes(card,"E05_bridge",[(x,208,91) for x in (-43,43)],3.3,1.6,Z,True)
    for x,hand in ((-43,"L"),(43,"R")):
        name = "E06_Sleeve_"+hand
        sleeve = pin(name,(x,208,86),Z,5,7.2,3.3,.18)
        e_seated(name,sleeve,x,208,86,91)
        name = "E07_Screw_"+hand
        screw = cap(name,(x,208,92.6),nz,3,12)
        e_seated(name,screw,x,208,80.6,95.6)
    for i,(x,y) in enumerate(keys,1):
        idx = str(i)
        seat = e_panel("E08_Switch_"+idx,9.6,9.6,x,y,92.6,96.2,1,.22)
        e_seated("E08_"+idx,seat,x,y,92.6,96.2)
        stem = pin("E09_Plunger_"+idx,(x,y,96.2),Z,4.1,4.4,edge=.25)
        e_seated("E09_"+idx,stem,x,y,96.2,100.3)
        stop = pin("E10_Stop_"+idx,(x,y,100.3),Z,1.2,22.6,edge=.22)
        e_seated("E10_"+idx,stop,x,y,100.3,101.5)
    e_panel("E11_Indicator",5.2,5.2,51,216,92.6,95.6,.6)
    guide = pin("E12_Guide",(51,216,95.6),Z,6.4,3.5,edge=.18)
    e_seated("E12",guide,51,216,95.6,102)

# OD-C07 datums transformed into the Sedef machine coordinates.
def _valve_pad(name, body, x, z, width, depth, y0, y1):
    before = h.volume(p,body)
    s=f.new_sketch(p,D.xz,D.x,D.origin,'SK_'+name)
    f.sketch_rect_centered(p,s,h.point(p,x,0,z),width,depth)
    sec=sk_done(s,name,(x+width*.5,0,z))
    feat=h.extrude(p,sec,Y,y0,y1,op=h.BOOL.Unite,target=body)
    feat.SetName(name+'_join')
    added=h.volume(p,body)-before
    check(name+' added mm3',added>0,added)


def valve():
    h.expr(p,'vl_clear',3.4,'mm')
    h.expr(p,'vl_pocket',28.8,'mm')
    neg_x, neg_y = (-1,0,0), (0,-1,0)
    vx, vy, vz = 51.127455,130.596485,-84.9455
    ear_z = (vz-15.447,vz+15.338)
    fork=slab('V01_Fork',3.5,-109,-45,107,148,1,x=74.75)
    # Two separated fingers bypass both the central stem and its gussets.
    for i,z in enumerate(ear_z):
        _valve_pad('V01_Finger_'+str(i+1),fork,59.25,z,28.5,7.8,vy-6,vy)
    f.hole(p,fork,[(vx,vy,z) for z in ear_z],3.1,depth=6,vector=neg_y)
    f.hole(p,fork,[(76.5,y,-53) for y in (114,141)],'vl_clear',vector=neg_x)
    for i, z in enumerate(ear_z):
        cap(('V02_Ear_A','V03_Ear_B')[i],(vx,vy+2.26,z),neg_y,3,8)
    for i,y in enumerate((114,141)):
        cap(('V04_Post_A','V05_Post_B')[i],(76.5,y,-53),neg_x,3,10)

    # Rear shelf and landing for the two asymmetrically positioned pins.
    qx, qy, qz = -36.174678,204.265,-96
    back=-127.495
    shelf=rect('V06_Shelf',50,40.265,184.1325,back,back+3,x=-36,front=True)
    _valve_pad('V06_Ledge',shelf,-36,-97.4975,50,59.995,qy-3,qy)
    inner=h.edges(shelf,lambda a:a[3]-a[0]>49 and abs(a[1]-(qy-3))<.01 and abs(a[2]-(back+3))<.01)
    outer=h.edges(shelf,lambda a:a[3]-a[0]>49 and abs(a[1]-qy)<.01 and abs(a[2]-back)<.01)
    assert len(inner)==len(outer)==1
    f.edge_blend(p,[(inner,1.2),(outer,4.2)])
    f.hole(p,shelf,[(x,169.5,back) for x in (-55,-20)],3.1,vector=Z)
    v0=h.volume(p,shelf)
    f.hole(p,shelf,[(qx,qy,qz)],'vl_pocket',depth=.85,vector=neg_y)
    loss=v0-h.volume(p,shelf)
    check('V06 recessed seat volume',abs(loss-math.pi*14.4**2*.85)<.02,loss)
    for dx,dz,d in [(-.093,-.185,4.8),(-.14,11.78,3.8)]:
        f.hole(p,shelf,[(qx+dx,qy-.85,qz+dz)],d,vector=neg_y)
    fast_z=(qz-24.25,qz+24.25)
    f.hole(p,shelf,[(qx,qy,z) for z in fast_z],3.1,vector=neg_y)
    for i,x in enumerate((-55,-20)):
        cap(('V07_Shelf_A','V08_Shelf_B')[i],(x,169.5,-130.495),Z,3,6)
    for i,z in enumerate(fast_z):
        pin(('V09_Sleeve_A','V10_Sleeve_B')[i],(qx,qy,z),Y,19.9,6,3.4,.1)
        finger=slab(('V11_Tab_A','V12_Tab_B')[i],7,z-5.125+(1-i*2)*1.125,
                    z+5.125+(1-i*2)*1.125,qy+19.9,qy+22,2,.25,x=qx)
        f.hole(p,finger,[(qx,qy+22,z)],'vl_clear',vector=neg_y)
        cap(('V13_Stop_A','V14_Stop_B')[i],(qx,qy+22,z),neg_y,3,24)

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
    structure()
    docking()
    thermal()
    electrical()
    valve()
    h.save(p)
    log('donors')
    import_refs()
    h.save(p)
    finish()
except Exception:
    res['error']=traceback.format_exc()
    log(res['error'])
h.write_json(str(out/'result.json'),res)
log(res['result'])
