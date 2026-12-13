"""Service revision. Regenerate after export.py publish, review.py read and rivnut.py.
All references stay rigid. New IDs are local. Smooth threads are gauges only.
"""
from review import *
import pickle
folder=ROOT/'cad'/'step'/'service'
folder.mkdir(exist_ok=True)
base=load()
s=base.copy()
info={k:dict(v) for k,v in M.items()}
changed=set()
actions={}
checks=[]
newdrives=[]
def put(k,p,name=None,mat=None,process=None):
    assert p.is_valid and len(p.solids())==1,(k,name,len(p.solids()))
    changed.add(k)
    if k not in info: info[k]=dict(module=int(k[1:3]))
    v=info[k]
    if name:v.update(name=name,finish=mat,process=process)
    p=p.solids()[0]
    p.label=k+' '+v['name']
    p.color=Color('#'+palette[v['finish']])
    s[k]=p
    return p
def bore(k,*cutters):
    put(k,s[k].cut(*cutters))
def bolt(m,n,x,y,z,axis,L,d=3,ins=False):
    rot={'z':Rot(),'-z':Rot(180,0,0),'y':Rot(-90,0,0),'-y':Rot(90,0,0),'-x':Rot(0,-90,0),'x':Rot(0,90,0)}[axis]
    k=f'F{m:02d}-{n:02d}'
    head=cyl(0,0,0,d*.93,.58*d)
    head=fillet(head.faces().sort_by(Axis.Z)[-1].edges(),.16*d)
    head-=Pos(0,0,d*.21)*extrude(RegularPolygon(d*.39,6),d)
    p=Pos(x,y,z)*rot*(head+cyl(0,0,-L,d/2,L))
    newdrives.append([k,(x,y,z),axis,d,L])
    put(k,p,f"{'dielectric' if ins else 'socket'}_M{d}x{L}",'ivory' if ins else 'socket','polymer fastener study' if ins else 'hardware envelope')
def nut(m,n,x,y,z,d=3):
    p=extrude(RegularPolygon(d*1.06,6),d*.9)-cyl(0,0,-1,d/2+.05,d+2)
    put(f'F{m:02d}-{n:02d}',Pos(x,y,z)*Rot(90,0,0)*p,'captive_nut_M'+str(d),'ivory','insulating nut study')
def power():
    for i,(x,z) in enumerate([(77.001,105.003),(24.991,105.013)]):
        bolt(6,25+i,x,181,z,'y',14,3,True)
        nut(6,27+i,x,170.5,z)
    for i,x in enumerate((10,90)):
        # Stack below and above the isolated floor. Tie posts via a short double-ended stud.
        bore('F01-03',cyl(x,179.5,12,2.2,12))
        bore('F06-03',cyl(x,179.5,62,2.2,8))
        foot=box(x,179.5,22,12,12,42,1)-cyl(x,179.5,21,2.05,12)-cyl(x,179.5,54,2.05,12)
        put(f'F06-{30+i}',foot,'dry_standoff','black','insulating stock')
        bolt(6,32+i,x,179.5,14,'-z',16,4)
        put(f'F06-{34+i}',cyl(x,179.5,56,2,18),'shelf_tie','ivory','polymer fastener study')
        rail=box(x,179.5,67,12,12,163,1)-cyl(x,179.5,66,2.05,10)
        for j,z in enumerate([86,218]):
            bore('F06-04',cyl(x,169,z,1.7,7,'y'))
            rail-=cyl(x,172,z,1.55,12,'y')
            bolt(6,36+2*i+j,x,170.5,z,'-y',10,3,True)
        put(f'F06-{40+i}',rail,'dry_upright','black','insulating stock')
    # Two remote soft bump stops at the far ends of the board. Keep H5 and H6 unused.
    for i,x in enumerate([25,77]):
        put(f'F06-{42+i}',box(x,176.469,191,6,5.938,6,.6),'upper_pcb_support','seal','bonded dry bumper')
def pump():
    for i,x in enumerate([5,33]):
        key=f'F03-0{i+1}'
        saddle=box(x,120,22,6,72,19.9)-cyl(x-5,120.2,58.9,26,10,'x')
        for j,y in enumerate((88.5,151.8)):
            n=2*i+j
            saddle+=box(x,y,40,6,7,37.2)
            saddle-=cyl(x,y,21,1.55,12)
            saddle-=cyl(x,y,68,1.55,12)
            bore('F01-03',cyl(x,y,13,1.7,11))
            bolt(3,20+n,x,y,14,'-z',16)
            shoe=box(x,y+(3 if not j else -3),77.2,6,13,3,1)-cyl(x,y,76,1.7,6)
            put(f'F03-{24+n}',shoe,'pump_toe_clamp','alloy','laser + finish bore')
            put(f'F03-{28+n}',box(x,94.7 if not j else 145.65,75.2,6,3,2,.4),'pump_pad','seal','elastomer')
            bolt(3,32+n,x,y,80.2,'z',10)
        put(key,saddle,'forked_saddle','alloy','profile + edge drill')
def rack():
    for i,(x,y,w,d) in enumerate([(-9,151.1,10,14),(17,151.1,12,14),(79.5,92,14,14),(79.5,147,14,14)]):
        p=box(x,y,22,w,d,4 if i!=3 else 6)-cyl(x,y,21,1.7 if i!=3 else 1.55,9)
        put(f'F03-{36+i}',p,'rail_lug','steel','weld to upright')
        if i==3:
            bore('F01-03',cyl(x,y,13,1.7,11),cyl(x,y,13,3.1,3))
            bolt(3,43,x,y,16,'-z',10)
        else:
            bore('F01-03',cyl(x,y,15,1.55,9))
            bolt(3,40+i,x,y,26,'z',10)
    # Heater proof pins in existing scan openings. No tapping of donor geometry.
    bolt(3,44,-44.62,161.1,184.18,'y',18,2.5)
    bolt(3,45,.01,161.1,173.08,'y',45,3)
    # H24 shelf under cylindrical shoulder with a removable padded hold-down.
    p=box(62,126,99,49,46,3,2)-cyl(62,126,98,8,6)-cyl(50.22,126.14,97,3,8)
    p-=box(51.5,106,98,10,10,6,1)
    span=box(62,140,124.9,46,8,3,1)
    for j,x in enumerate([42,82]):
        p-=cyl(x,140,98,1.55,6)
        span-=cyl(x,140,123,1.7,7)
        put(f'F03-{46+j}',ring(x,140,102,3.4,1.7,22.9),'meter_pillar','ivory','turn')
        bolt(3,48+j,x,140,127.9,'z',30)
    put('F03-10',p,'meter_shelf','steel','laser + finish + weld')
    put('F03-50',span,'meter_yoke','alloy','laser')
    put('F03-51',box(62,139,121.9,9,4,3,.5),'meter_pad','seal','elastomer')
    # H22 on two scanned ears.
    p=box(62.25,120,165,48.5,43,3,1)-cyl(60,120,164,11.8,5)
    for j,x in enumerate([44.662,75.447]):
        p-=cyl(x,120,164,1.55,7)
        bolt(3,52+j,x,120,170.26,'z',8)
    put('F03-11',p,'bypass_shelf','steel','laser + finish + weld')
    # H21, open side for the transverse outlet and collar below its shoulder.
    p=box(56.75,119,204.963,59.5,46,3,1)-cyl(49,119,204,8,6)
    span=box(48,119,222.5,32,44,3,2)-cyl(49,119,222,10.6,6)-box(58,119,221,22,14,7)
    for j,y in enumerate([101,137]):
        p-=cyl(49,y,204,1.55,6)
        span-=cyl(49,y,221,1.7,7)
        put(f'F03-{54+j}',ring(49,y,207.963,3.5,1.7,14.537),'anti_drip_pillar','steel','turn')
        bolt(3,56+j,49,y,225.5,'z',22)
    put('F03-12',p,'anti_drip_shelf','steel','laser + finish + weld')
    put('F03-58',span,'removable_fork','steel','laser')
def ui():
    # Support bridge behind original bosses. The two post axes do not follow the plunger axes.
    bracket=box(-28,-25,247,46,8,8,1)
    for i,(x,z) in enumerate([(-39.928,276.945),(-13.9445,277.0015)]):
        bracket+=box(x,-25,249,11,8,35,1)
        bracket-=cyl(x,-30,z,1.55,12,'y')
        put(f'F06-{44+i}',ring(x,-52,z,4.4,1.7,23,'y'),'ui_post','ivory','insulating stock')
        put(f'F06-{61+i}',ring(x,-69.1349,z,4,1.65,1,'y'),'ui_load_washer','ivory','insulating washer study')
        bolt(6,46+i,x,-69.1349,z,'-y',45,3,True)
    put('F06-48',bracket,'ui_support','black','profile + bond to UI floor')
    for j,(x,y) in enumerate([(-57,-35),(-36,-37),(-52,-57),(-35,-57)]):
        bore('F06-07',cyl(x,y,243,1.7,6))
        bore('F01-10',cyl(x,y,235,1.55,11))
        bolt(6,49+j,x,y,247,'z',10)
def rear():
    # Install the previously evaluated carrier. Leave the fixed frame in place.
    r=import_step(ROOT/'engineering/R09_rivnut_option.step')
    for k in ['F09-31','F09-33','F09-40','F09-41','F09-42','F09-43','F09-10']:
        del s[k],info[k]
    for p in r.children:
        if not p.label.startswith('R09'):continue
        k=p.label[:6]
        process='rivet nut allowance' if k in ['R09-40','R09-41'] else 'hardware envelope' if k in ['R09-42','R09-43'] else 'machined stock' if k in ['R09-30','R09-31'] else 'laser + countersink'
        put(k,Rot(90,0,0)*Pos(0,16,-32)*p,p.label[7:],'steel' if k not in ['R09-40','R09-41'] else 'brass',process)
    for i,x in enumerate([19,81]):
        newdrives.append([f'R09-{42+i}',(x,233.86,231),'y',3,12])
    # Round the entering toes and remove the sharp outside lip on each hook.
    for i,x in enumerate([25,75]):
        p=box(x,231.75,89.5,12,2.5,18.5)
        p=fillet([e for e in p.edges().filter_by(Axis.Y) if e.center().Z<90],1.8)
        p-=box(x,233.3,89,15,1.4,7)
        p=chamfer([e for e in p.edges().filter_by(Axis.X) if e.center().Z<90 and e.center().Y>232],.45)
        put(f'F09-{44+i}',p,'radiused_hook','steel','edge form + spot weld')
def steam():
    # Sandwich the original valve's two side lands. Stock-mounted carrier bolts to the bridge.
    x=DIAL
    foot=box(x,-62.25,244,41,15.5,6,1)
    front=box(x,-69,250,40,2,40)-cyl(x,-72,DZ,7,6,'y')
    for j,side in enumerate([-1,1]):
        xx=x+side*16.7
        post=box(x+side*16.5,-63.87,DZ-9,7,4,18)
        for i,h in enumerate([-5.5,5.5]):
            z=DZ+h
            front-=cyl(xx,-71,z,1.65,5,'y')
            post-=cyl(xx,-67,z,1.55,8,'y')
            bolt(5,10+2*j+i,xx,-70,z,'-y',8)
        put(f'F05-{14+j}',post,'valve_cheek','steel','tapped retainer')
        foot-=cyl(x+side*13,-59,243,1.7,9)
        bore('F01-10',cyl(x+side*13,-59,236,1.55,10))
        bolt(5,16+j,x+side*13,-59,250,'z',12)
    put('F05-02',foot,'valve_foot','steel','weld + finish')
    put('F05-18',front,'valve_window','steel','laser + weld')
    # Compliant tip shims. The outer plungers lie on sloped lands.
    for i,(x,z) in enumerate(KEYS):
        y=-81.9 if i==1 else -79.9
        # End planes based on three ray measurements per plunger.
        depth=[3.76412675,.74881257,3.83028535][i]
        slope=[-.36371445,.01030103,.37468867][i]
        tool=Pos(x,y,z)*cyl(0,0,0,2.5,6,'y')
        face=Pos(x,y+depth,z)*Rot(0,0,math.degrees(math.atan(slope)))*box(0,-5,-6,20,10,12)
        put(f'F07-{10+i}',(tool & (Pos(0,.32,0)*face)).cut(s['OD-E02']),'plunger_coupler','seal','trim to measured face + bond')
    # Split dry journal. Bore follows the tapered donor and turns with the wand.
    bush=cyl(SX,SY,211,6.8,10.8)+cyl(SX,SY,210,8.4,2)+cyl(SX,SY,220.1,8.4,1.7)
    bush-=s['OD-S02']
    for j,side in enumerate([-1,1]):
        put(f'F05-{19+j}',bush & box(SX+side*5.05,SY,209,10,20,14),'split_journal','ivory','profile soft bearing')
    bore('F05-01',cyl(SX,SY,220,8.6,4))
def posts():
    # The inset spans the inner edge of the grip cutout.
    put('F04-08',box(TX,222.5,300,46,1,11),'handle_inset','black','bonded trim')
    for i in (21,22):
        put(f'F06-{i}',Pos(0,-.50286359,0)*s[f'F06-{i}'])
    for j,x in enumerate([10,90]):
        y=215
        bore('F01-03',cyl(x,y,13,1.7,12))
        bore('F06-03',cyl(x,y,63,1.7,6))
        low=box(x,y,22,12,12,42,1)-cyl(x,y,21,1.55,12)-cyl(x,y,55,1.55,11)
        high=box(x,y,67,12,12,235,1)-cyl(x,y,66,1.55,11)
        put(f'F06-{53+j}',low,'lower_service_post','alloy','mill + anchor seat')
        put(f'F06-{55+j}',high,'upper_service_post','alloy','mill + anchor seat')
        put(f'F06-{57+j}',cyl(x,y,57,1.5,18),'service_stud','socket','hardware envelope')
        bore('F01-03',cyl(x,y,13,3.1,3.2))
        bolt(6,59+j,x,y,16.2,'-z',14)
    # Narrow contact flanges give the liners a locating surface at their vertical overlap.
    for i,x in enumerate([-96,96]):
        put(f'F09-{50+i}',box(x,113,82,2,70,15),'liner_return','steel','bonded folded return')
    # Dock location from both donor feet.
    for i,x in enumerate([TX-38.553,TX+38.508]):
        bore('F01-03',cyl(x,TY,13,1.7,11))
        put(f'F04-0{3+i}',ring(x,TY,22,4.4,1.55,[24.954,25.037][i]),'seat_post','alloy','tapped post + dry location')
        bore('F01-03',cyl(x,TY,13,3.1,3.2))
        bolt(4,10+i,x,TY,16.2,'-z',14)
def cheeks():
    # Renew the matched pair from the common profile definitions. No extra cosmetic bodies.
    outline=[(-66,14),(235,14),(235,61),(164,61),(164,316),(-54,316),(-54,289),(61,154),(33,49),(-66,49)]
    upper=[(-20,288),(139,288),(139,163),(100,163)]
    lower=[(60,60),(140,60),(117,126),(87,126)]
    # Fasteners along the base and apex. All hole pairs originate at a common datum.
    shoulder=[(-17,301),(146,301),(143,144)]
    holes=[(-44,18),(211,18)]+shoulder
    for i,sign in enumerate([-1,1]):
        x=-A-T if i==0 else A
        p=profile(x,outline,T,8)
        p=cut(p,profile(x-1,upper,T+2,10),profile(x-1,lower,T+2,9))
        p=bevel(p,1.15,Axis.X)
        for j,(y,z) in enumerate(holes):
            d=3 if j<2 else 4
            p=p-cyl(x-1,y,z,d/2+.15,T+2,"x")-cyl(x-1 if not i else A+T-2.6,y,z,d*1.04,3.6,"x")
        for y in (-2,12):
            p-=cyl(-113 if not i else 99,y,238,2.2,14,"x")
            p-=cyl(-113 if not i else 109.4,y,238,4.2,3.6,"x")
        put('F01-01' if not i else 'F01-02',p)
        # Liner above the tray. The apron extends forward well under the diagonal.
        a=-99 if sign<0 else 97
        p=profile(a,[(76,23),(163,23),(163,311),(-29.5,311),(-29.5,222),(8,222),(76,146),(76,130),(44,52),(76,52)],2,3)
        p-=box(a+1,5,231.5,4,27,13)
        p-=box(a+1,143,133,4,21,22)
        p-=box(a+1,146,290,4,21,23)
        p-=box(a+1,-17,290,4,21,23)
        put('F09-04' if sign<0 else 'F09-05',p)
def check(parts,file):
    b={k:bounds(p) for k,p in parts.items()}
    rows=[]
    for i,(a,c) in enumerate(itertools.combinations(parts,2)):
        if not ({a,c} & changed):continue
        g=gap(b[a],b[c])
        if g>2:continue
        if len(rows)%40==0:print('Check',len(rows),a,c,flush=True)
        u,v=parts[a],parts[c]
        penetrates=all(min(b[a][j+3],b[c][j+3])-max(b[a][j],b[c][j])>1e-6 for j in range(3))
        if 'trial' in sys.argv and not penetrates:continue
        vol=common(u,v) if penetrates else 0
        d=0 if vol>1e-5 else u.distance_to(v) if 'trial' not in sys.argv else None
        if vol>1e-5:print('HIT',a,c,vol,flush=True)
        rows.append([a,c,g,d,vol])
    table(V/file,['A','B','AABB_gap','distance_mm','common_mm3'],rows)
    print(len(rows),sum(t[-1]>1e-5 for t in rows),'overlap count',flush=True)
    return rows
if __name__=='__main__':
    for fn in [power,ui,pump,rack,rear,steam,posts,cheeks]:
        print(fn.__name__,flush=True)
        fn()
    if 'trial' in sys.argv:check(s,'service_trial.csv')

def publish():
    master=ROOT/'cad/assembly/Eli_Belinde_service.step'
    out=[]
    meshes=[]
    for m,n in enumerate(modules,1):
        children=[]
        for k,p in s.items():
            v=info[k]
            if v['module']!=m:continue
            q=Pos(0,-16,32)*Rot(-90,0,0)*p
            q.label=k+' '+v['name']
            q.color=Color('#'+palette[v['finish']])
            children.append(q)
            vs,fs=p.tessellate(.045,.13)
            meshes.append((k,m,v['name'],v['finish'],[tuple(t) for t in vs],list(fs)))
            v.update(volume=p.volume,centre=list(p.center(CenterOf.MASS)),OD_bounds=bounds(q),bounds=bounds(p),triangles=len(fs))
        sub=Compound(label=f'M{m:02d} {n}',children=children)
        print(sub.label,len(children),flush=True)
        export_step(sub,folder/f'M{m:02d}_{n}.step')
        out.append(sub)
    with (CACHE/'studio-service.bin').open('wb') as f:pickle.dump(meshes,f)
    (ROOT/'engineering/service.json').write_text(json.dumps(info,indent=2))
    ds=[d for d in json.loads((ROOT/'engineering/drives.json').read_text()) if d[0] in s]+newdrives
    for row in ds:
        if row[0] in ('F06-21','F06-22'):row[1][1]=234.64713641
    (ROOT/'engineering/service_drives.json').write_text(json.dumps(ds,indent=2))
    (ROOT/'engineering/changed.json').write_text(json.dumps(sorted(changed)))
    export_step(Compound(label='Eli Belinde service study',children=out),master)
    print('Opening service export',flush=True)
    r=import_step(master)
    parts={}
    lines=[]
    for group in r.children:
        for p in group.children:
            k=p.label[:6]
            v=info[k]
            de=max(abs(x-y) for x,y in zip(bounds(p),v['OD_bounds']))
            ve=abs(p.volume/v['volume']-1)
            ok=p.is_valid and len(p.solids())==1
            lines.append([k,ok,de,ve])
            if not ok or de>.01 or ve>1e-4:print('Investigate',lines[-1],flush=True)
            q=Rot(90,0,0)*Pos(0,16,-32)*p
            parts[k]=q
            export_brep(q,CACHE/('service-'+k+'.brep'))
    assert len(lines)==len(s) and set(parts)==set(s)
    table(V/'service_translation.csv',['part','valid','error_mm','volume_ratio_error'],lines)
    (V/'service_sha256.txt').write_text(hashlib.sha256(master.read_bytes()).hexdigest()+'  Eli_Belinde_service.step\n')
    print('Readback',len(parts),flush=True)
    rows=check(parts,'service_changed.csv')
    prior=[r for r in list(csv.reader((V/'static.csv').open()))[1:] if all(k in s and k not in changed for k in r[:2])]
    table(V/'service_static.csv',['A','B','AABB_gap','distance_mm','common_mm3'],prior+rows)
    print('Checked',len(prior),len(rows),flush=True)
if __name__=='__main__' and 'publish' in sys.argv:publish()
