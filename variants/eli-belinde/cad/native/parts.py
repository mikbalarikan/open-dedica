"""Eli Belinde. All local geometry in mm, +Y back, +Z up. See export.py for OD mapping."""
import csv, math, os, json, hashlib
from pathlib import Path
from build123d import *
ROOT=Path(__file__).resolve().parents[2]
REPO=ROOT.parents[1]
CACHE=Path(os.environ.get("ELI_BELINDE_CACHE",ROOT/".cache")).resolve()
CACHE.mkdir(exist_ok=True,parents=True)
for folder in ("cad/step","cad/assembly","validation","engineering","bom","media/renders","media/animation","media/blender","manufacturing","presentation"):
    (ROOT/folder).mkdir(exist_ok=True,parents=True)
palette=dict(graphite="383940",steel="c5c3bf",brushed="bcb9b4",black="191920",seal="222328",glass="b4cbd8",alloy="93969a",pcb="225e52",pump="9c3830",brass="b78551",ivory="ddd7cb",grip="222126",dial="c9c7c2",socket="bfbdb9",mark="383738")
modules=["frame","brewing","hydraulics","reservoir","steam","electrical","controls","tray","enclosure","isolation"]
items={}
drives=[]
# Independent dimensions. Heights above counter. Master deck, aperture and side planes.
A=100                         # inside half-width of cheeks
T=12                          # cheek stock
B=22                          # deck top
H=312                         # roof underside
LIFT=27                       # net OD-000 group translation in local Z
CLOCK=-29.74                  # locked handle on centre line
SX,SY=76,-10
# Centre the outer edges of the complete control bank inside the rolled tangencies.
E02_AXES=((-26.5135,269.7522),(0,265),(26.5737,270.2348))
TRIM_R,DIAL_R=10.1,22
BANK=-((E02_AXES[0][0]-TRIM_R)+(68+DIAL_R))/2
DIAL=68+BANK
RISE=4
DZ=268+RISE
KEYS=tuple((BANK+x,z+RISE) for x,z in E02_AXES)
assert abs(KEYS[0][0]-TRIM_R+DIAL+DIAL_R)<1e-8
LEGENDS=("SINGLE","DOUBLE","STEAM","STEAM FLOW")
TEXT_Z=297+RISE
TYPE_SIZE=4.5
TX,TY=-51,201
C=Align.CENTER
def add(m,num,name,p,mat,process="CNC"):
    key=num if isinstance(num,str) else f"F{m:02d}-{num:02d}"
    assert key not in items,key
    assert len(p.solids())==1,(key,name,len(p.solids()))
    s=p.solids()[0]
    s.label=key+" "+name
    s.color=Color("#"+palette[mat])
    items[key]=(m,name,s,mat,process)
    return s
def box(x,y,z,w,d,h,r=0):
    p=Box(w,d,h)
    if r:p=fillet(p.edges().filter_by(Axis.Z),r)
    return Pos(x,y,z+h/2)*p
def cyl(x,y,z,r,h,axis="z"):
    rot={"z":(0,0,0),"y":(-90,0,0),"x":(0,90,0)}[axis]
    return Pos(x,y,z)*Rot(*rot)*Cylinder(r,h,align=(C,C,Align.MIN))
def ring(x,y,z,r,b,h,axis="z"):
    return cyl(x,y,z,r,h,axis)-cyl(x,y,z,b,h,axis)
def bevel(p,c,axis=Axis.Z):
    return chamfer(p.faces().filter_by(axis).edges(),c)
def cut(p,*q):
    return p.cut(*q)
def slot(x,y,z,l,w,h):
    return Pos(x,y,z)*extrude(SlotOverall(l,w),h)
def profile(x,pts,t,r):
    a=Polygon(*pts,align=None)
    a=fillet(a.vertices(),r)
    return Pos(x,0,0)*extrude(Plane.YZ*a,amount=t,dir=(1,0,0))
def screw(m,n,pt,axis,length,d=4):
    # Envelope, not a thread specification. pt is the bearing face. +axis points out.
    r=d*.93
    p=cyl(0,0,-length,d/2,length)+cyl(0,0,0,r,.58*d)
    p=fillet(p.faces().sort_by(Axis.Z)[-1].edges(),d*.21)
    p=p-Pos(0,0,d*.21)*extrude(RegularPolygon(d*.39,6),d)
    rot={"z":Rot(),"y":Rot(-90,0,0),"x":Rot(0,90,0),"-x":Rot(0,-90,0),"-z":Rot(180,0,0)}[axis]
    drives.append((f"F{m:02d}-{n:02d}",pt,axis,d,length))
    return add(m,n,f"socket_M{d}x{length}",Pos(*pt)*rot*p,"socket","hardware envelope")
def ref(k,installed=False):
    code="OD-"+k
    fp=CACHE/(code+("" if installed else "-raw")+".brep")
    if not fp.exists():
        if installed:
            od=import_step(REPO/"chassis/OD-000_open_dedica_assembly.step")
            assert len(od.solids())==33
            for g in od.children:
                for p in g.children:
                    if p.label in ("OD-G01","OD-G04","OD-G10"):
                        export_brep(p,CACHE/(p.label+".brep"))
        else:
            export_brep(import_step(next((REPO/"step").glob(code+"_*.step"))),fp)
    return import_brep(fp)
def donor(m,k,pose,mat,installed=False):
    path=next((REPO/("chassis" if k=="G01" else "step")).glob("OD-"+k+"_*.step"))
    return add(m,"OD-"+k,path.stem[7:],pose*ref(k,installed),mat,"OD-000" if installed else "donor STEP")
def frame():
    # Side pockets share a diagonal with the outer edge. The lower rail captures the tray.
    outline=[(-66,14),(235,14),(235,61),(164,61),(164,316),(-54,316),(-54,289),(61,154),(33,49),(-66,49)]
    upper=[(-20,288),(139,288),(139,163),(100,163)]
    lower=[(58,44),(139,44),(116,124),(88,124)]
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
            screw(1,20+i*5+j,(sign*(A+T-2.6),y,z),"-x" if not i else "x",18,d)
        add(1,i+1,["port_cheek","starboard_cheek"][i],p,"graphite")
    deck=bevel(box(0,77.5,14,2*A,315,B-14,11),.8)
    for side in [-1,1]:
        for y,z in holes[:2]:deck-=cyl(-A-1 if side<0 else A-12,y,z,1.55,13,"x")
        for y in (-55,211): deck-=cyl(side*84,y,13,2.1,7)
    add(1,3,"lower_deck",deck,"graphite")
    for j,(y,z) in enumerate(shoulder):
        for i,sign in enumerate([-1,1]):
            x=sign*(A-10)
            p=box(x,y,z-10,20,20,21 if z==301 else 20,2)
            p-=cyl(x-11,y,z,2.05,22,"x")
            if j<2:p-=cyl(x,y+4,303,1.55,12)
            add(1,4+2*j+i,"cheek_anchor",p,"alloy")
    # The transverse beam loads the side plates via two tapped end pairs.
    p=box(0,0,232,193,138,12,18)-cyl(0,0,231,29,14)
    for side in (-1,1):p+=box(side*98,5,232,4,26,12)
    p-=cyl(SX,SY,231,8,14)
    for j in range(4):
        a=math.radians(CLOCK+45+90*j)
        x,y=[44*math.sqrt(2)*f(a) for f in (math.cos,math.sin)]
        p=p-cyl(x,y,231,1.7,14)-cyl(x,y,240,3.6,6)
        screw(2,20+j,(x,y,240),"z",12,3)
    for i,side in enumerate([-1,1]):
        for j,y in enumerate((-2,12)):
            p-=cyl(-101 if side<0 else 84,y,238,2.05,17,"x")
            key=f"F01-0{i+1}"
            cheek=items.pop(key)
            cp=cheek[2]-cyl(-113 if side<0 else 99,y,238,2.2,14,"x")-cyl(-113 if side<0 else 109.4,y,238,4.2,3.6,"x")
            add(1,key,cheek[1],cp,"graphite")
            screw(1,30+2*i+j,(side*109.4,y,238),"-x" if side<0 else "x",22)
    add(1,10,"group_bridge",bevel(p,.35),"alloy")
def brew():
    pose=Pos(0,0,LIFT)*Rot(0,0,CLOCK)*Rot(90,0,0)*Pos(0,0,-32)
    for k,mat in (("G01","black"),("G04","ivory"),("G10","steel")):
        donor(2,k,pose,mat,True)
    add(2,1,"group_ferrule",bevel(ring(0,0,204.9,48,43.55,16.1),.65),"brushed","turn")
    add(2,2,"ferrule_reveal",ring(0,0,221,47.2,43.55,1),"black","turn")
    # G09 is a reference only. Never superimpose it on the G01 housing in the master.
def base():
    for j,(x,y) in enumerate(((-84,-55),(84,-55),(-84,211),(84,211))):
        add(10,1+j,"foot_shoe",bevel(cyl(x,y,4,15,10),.85)-cyl(x,y,3,2.1,12),"brushed","turn")
        add(10,5+j,"isolator",bevel(cyl(x,y,0,14,4),.5),"seal","elastomer")
        add(10,9+j,"stud",cyl(x,y,4,2,15),"steel","hardware envelope")
def tray():
    p=box(0,-5,B,197,150,24,14)-box(0,-5,B+2,192,145,25,11.5)
    locs=[(x,y) for x in (-85,85) for y in (-67,57)]
    for j,(x,y) in enumerate(locs):
        p=(p+cyl(x,y,23,5,23))-cyl(x,y,35,1.55,13)
        screw(8,10+j,(x,y,49),"z",10,3)
    add(8,1,"collector",p,"brushed","formed shell + welded bosses study")
    p=box(0,-5,46,197,150,3,14)
    for y in range(-61,52,14):
        end=32 if abs(y+5)<16 else 5
        p=cut(p,*[slot(s*(end+78)/2,y,45,78-end,6,5) for s in (-1,1)])
    p=cut(p,*[cyl(x,-5,45,8,5) for x in (-14,14)],*[cyl(x,y,45,1.75,5) for x,y in locs])
    add(8,2,"cup_grid",bevel(p,.5),"steel","laser + edge break")
def water():
    donor(4,"W03",Pos(TX,TY,62)*Rot(180,0,0),"ivory")
    p=box(TX,TY,22,98,68,39,7)-box(TX,TY,21,91,60,43,5)
    p-=box(TX,171,26,60,17,17,1)
    add(4,1,"tank_plinth",p,"graphite")
    p=box(TX,TY,61,98,68,5,7)-slot(TX,TY,60,73,34,9)
    add(4,2,"dock",p,"black")
    for i,x in enumerate((TX-38.553,TX+38.508)):
        add(4,3+i,"seat_post",ring(x,TY,22,4.4,2.2,24.954 if not i else 25.037),"alloy","turn")
    # Dry transparent packaging sample. No replacement wetted interface defined.
    p=box(TX,TY,66,96,66,225,9)-box(TX,TY,70,91,61,224,6.5)
    p=cut(p,*[cyl(TX+s*19.485,TY,65,8,6) for s in [-1,1]])
    add(4,5,"reservoir_sample",p,"glass","clear dry fit coupon")
    add(4,6,"lid_gasket",box(TX,TY,291,97,67,4,9)-box(TX,TY,290,89,59,6,6),"seal","elastomer")
    p=bevel(box(TX,TY,295,98,68,21,8),2.6)-box(TX,TY,294,90,42,18,5)
    p-=box(TX,233,300,56,22,11,4)
    add(4,7,"lift_cap",p,"graphite")
    add(4,8,"handle_inset",box(TX,222.5,300.5,46,1,10),"brushed","laser")
def hydro():
    # x' = z, y' = x, z' = y
    cycle=Rot(0,0,90)*Rot(90,0,0)
    donor(3,"H01",Pos(5,120,59)*Rot(180,0,0)*cycle,"pump")
    for i,x in enumerate((5,33)):
        y,z=120.2,58.9
        p=box(x,y,B,6,64,z-B-17)-cyl(x-5,y,z,26,10,"x")
        add(3,1+i,"pump_saddle",p,"alloy")
        add(3,3+i,"cradle_bushing",ring(x-3,y,z,26,23.65,6,"x") & box(x,y,B,8,64,z-B-17),"seal","split elastomer")
    donor(3,"H11",Pos(-25,148,164)*Rot(90,0,0),"alloy")
    p=box(-25,159.6,22,97,3,208)
    for i,(x,z,l) in enumerate([(-44.62,184.18,10.1),(.01,173.08,37.7)]):
        p-=cyl(x,157,z,2.1,6,"y")
        add(3,6+i,"heater_standoff",ring(x,158.1-l,z,3.5,2,l,"y"),"steel","turn")
    for z in (115,206):p-=box(-25,160,z,68,6,16,2)
    p-=box(-42,160,26,55,6,18,2)
    add(3,5,"heater_spine",p,"steel","laser")
    donor(3,"H24",Pos(62,126,102),"ivory")
    donor(3,"H22",Pos(60,120,168),"black")
    donor(3,"H21",Pos(49,119,222),"brass")
    p=box(88,119,B,3,74,225)-box(88,144,133,6,23,22)
    for i,(x,z,r) in enumerate(((62,98,16),(60,168,16),(49,215,16))):
        y=(126,120,119)[i]
        a=box((86.5+x-22)/2,y,z-3,86.5-x+22,43,3,1)-cyl(x,y,z-4,r,6)
        if i>0:a-=box(x-9,y,z-5,37,23,7)
        add(3,10+i,"accessory_fork",a,"alloy","laser")
    add(3,9,"wet_rail",p,"alloy","laser")
def electrics():
    donor(6,"E01",Pos(77,181,105)*Rot(-90,0,0)*Rot(0,0,-90),"pcb")
    # Map local E02 cap axes to the fascia. Three plungers, not two.
    donor(6,"E02",Pos(BANK,-52,265+RISE)*Rot(-90,0,0),"black")
    wall=box(0,164,22,194,2,287)-box(-51,164,27,61,5,15,2)
    add(6,1,"wet_partition",wall,"steel","laser")
    add(6,2,"tank_partition",box(1,200,22,2,70,287),"alloy","laser")
    add(6,3,"dry_floor",box(50,199,64,96,68,3),"black","laminate")
    p=box(50,172,76,94,3,154)
    for i,x in enumerate((77.001,24.991)):
        p-=cyl(x,169,105,1.7,6,"y")
        add(6,5+i,"pcb_pillar",ring(x,173.5,105,3.4,1.7,5.938,"y"),"ivory","insulator")
    add(6,4,"board_carrier",p,"black","laminate")
    add(6,7,"ui_floor",box(BANK,-36,244,86,63,3,2),"black","laminate")
    add(6,8,"ui_wall",box(BANK+44,-36,244,2,68,64),"black","laminate")
    add(6,9,"ui_back",box(BANK,-1,244,90,2,64),"black","laminate")
    add(6,10,"ui_splash_roof",box(BANK,-36,308,90,72,2),"black","laminate")
    for i,x in enumerate([BANK-41,BANK+41]):
        add(6,11+i,"ui_guide",box(x,-49,247,3,39,51,1),"ivory","insulator")
def straight_knurl(x,y,z,r,h,n,tool,depth):
    """Axial flutes, round roots. Profile can be form cut or index milled."""
    p=cyl(0,0,0,r,h)
    orbit=r+tool-depth
    cutters=[Rot(0,0,360*i/n)*cyl(orbit,0,-1,tool,h+2) for i in range(n)]
    return Pos(x,y,z)*Rot(-90,0,0)*p.cut(*cutters)
def controls():
    # Outboard switch axes follow the curved E02 bank. Annular escutcheons.
    for i,(x,z) in enumerate(KEYS):
        add(7,i+1,"key_bezel",bevel(ring(x,-76,z,TRIM_R,8.7,2,"y"),.35,Axis.Y),"black","turn")
        y=-84 if i==1 else -82
        p=straight_knurl(x,y+.75,z,8.3,-76.25-y,52,.38,.23)
        p+=bevel(cyl(x,y,z,7.95,.75,"y"),.2,Axis.Y)
        p-=cyl(x,y+2.1,z,7.15,10,"y")
        add(7,4+i,"fluted_key",p,"dial","turn + 52 flutes")
    x,z=DIAL,DZ
    donor(5,"S01",Pos(x,-68,z)*Rot(-90,0,0),"black")
    donor(5,"S02",Pos(SX,SY,173)*Rot(0,0,-40),"steel")
    add(5,1,"steam_boss",bevel(ring(SX,SY,212,12,7,10),.6),"black","turn")
    add(5,2,"valve_carrier",box(x,-61,244,43,13,2+RISE,2),"alloy","laser")
    add(5,3,"dial_bezel",bevel(ring(x,-79,z,DIAL_R,9,5,"y"),.7,Axis.Y),"black","turn")
    add(5,4,"dial_hub",ring(x,-82,z,8,4.5,10,"y"),"alloy","turn")
    p=straight_knurl(x,-103,z,17.8,21,88,.5,.36)-cyl(x,-89,z,5,10,"y")
    add(5,5,"fluted_grip",p,"brushed","turn + 88 flutes")
    add(5,6,"spin_face",bevel(cyl(x,-105,z,16.9,2,"y"),.5,Axis.Y),"dial","turn")
def wordmark():
    monkey=import_svg(ROOT/"manufacturing/eli_belinde.svg")
    raw=[scale(f,.69) for f in monkey]
    bb=Compound(children=raw).bounding_box()
    tx=-bb.center().X
    assert abs(tx+6.9)<1e-5,tx  # face axis as well as silhouette centred inside the ring
    ty=3.55-bb.center().Y
    icon=[Pos(tx,ty)*f for f in raw]
    centred=Compound(children=icon).bounding_box().center()
    assert math.hypot(centred.X,centred.Y-3.55)<1e-5
    print('Centred icon',centred,flush=True)
    edge_r=max(math.hypot(p.X,p.Y-3.55) for f in icon for e in f.edges() for p in e.positions([i/16 for i in range(17)]))
    print("Mark outer radius",edge_r,flush=True)
    assert edge_r<8.51
    border=Pos(0,3.55)*(Circle(9.45)-Circle(8.98))
    faces=[]
    pos=0
    for ch in "ELİ BELİNDE":
        if ch==" ":
            pos+=1.5
            continue
        glyph=Text(ch,5.3,font="Georgia",font_style=FontStyle.BOLD)
        b=glyph.bounding_box()
        faces.extend((Pos(pos-b.min.X,0)*glyph).faces())
        pos+=b.size.X+.62
    lettering=Pos(-(pos-.62)/2,-10.3)*Sketch(Compound(children=faces))
    return Sketch(Compound(children=[*icon,*border.faces(),*lettering.faces()]))
def cover():
    p=box(0,45,222,198,238,90,20)-box(0,45,221,194,234,92,18)
    p-=box(0,80,221,210,220,93)
    for x,z in (*KEYS,(DIAL,DZ)):
        p-=cyl(x,-80,z,8.6 if x!=DIAL else 9,14,"y")
    for (x,_),caption in zip((*KEYS,(DIAL,DZ)),LEGENDS):
        lettering=Text(caption,TYPE_SIZE,font="Arial",font_style=FontStyle.BOLD)
        p-=Pos(x,-73.92,TEXT_Z)*Rot(90,0,0)*extrude(lettering,.2)
    p-=Pos(0,-73.90,238)*Rot(90,0,0)*extrude(wordmark(),.2,dir=(0,0,1))
    add(9,1,"nose_wrap",p,"brushed","roll + laser mark")
    p=box(0,2,222,193.6,147,2,17)-cyl(0,0,220,43.7,6)-cyl(SX,SY,220,7.2,6)
    add(9,2,"brew_soffit",p,"steel","laser")
    add(9,3,"splashback",box(0,77,22,194,2,202),"brushed","laser")
    for i,x in enumerate((-99,97)):
        p=profile(x,[(76,23),(163,23),(163,311),(-29.5,311),(-29.5,222),(8,222),(76,146)],2,3)
        p-=box(x+1,5,231.5,4,27,13)
        p-=box(x+1,143,133,4,21,22)
        p-=box(x+1,146,290,4,21,23)
        p-=box(x+1,-17,290,4,21,23)
        add(9,4+i,"recess_liner",p,"brushed","laser")
    p=box(0,45,312,198,238,5,20)
    p=cut(p,*[slot(0,2+15*i,311,126,7,7) for i in range(10)])
    for j,(x,y) in enumerate([(x,y) for x in (-90,90) for y in (-13,150)]):
        p-=cyl(x,y,311,1.75,7)
        screw(9,20+j,(x,y,317),"z",12,3)
    add(9,6,"vented_crown",bevel(p,.7),"steel","laser + mill")
    p=bevel(box(50,199,302,96,68,14,6),2.4)-box(50,199,301,89,61,11,4)
    add(9,7,"service_cap",p,"graphite")
    add(9,8,"dry_side",box(99,199,22,2,68,280),"brushed","laser")
    p=box(50,234,22,96,2,280)-box(50,234,95,78,6,145,2)
    for z in (76,270):
        for x in range(20,85,8):
            p-=Pos(x,238,z)*Rot(90,0,0)*Rot(0,0,90)*slot(0,0,0,24,3.8,8)
    for j,(x,z) in enumerate([(x,z) for x in (10,90) for z in (34,291)]):
        p-=cyl(x,231,z,1.75,6,"y")
        screw(9,24+j,(x,235,z),"y",10,3)
        add(9,30+j,"service_anchor",box(x,227,z-6,16,12,12,1)-cyl(x,222,z,1.55,13,"y"),"alloy")
    p-=Pos(50,237,43)*Rot(90,0,0)*box(0,0,0,28.1,20.1,6,1.5)
    from inlet import inlet_study
    add(6,20,"Eli_Belinde_C14_study",inlet_study(),"black","original fit envelope")
    for j,x in enumerate([30,70]):
        p-=cyl(x,231,43,1.75,6,"y")
        a=cyl(0,0,-8,1.5,8.85)+Pos(0,0,.85)*Cone(1.5,2.9,1.4,align=(C,C,Align.MIN))
        a-=Pos(0,0,1.15)*extrude(RegularPolygon(1.15,6),1.4)
        add(6,21+j,"csk_M3",Pos(x,235,43)*Rot(-90,0,0)*a,"socket","hardware envelope")
        nut=extrude(RegularPolygon(3.18,6),2.4)-cyl(0,0,-1,1.55,5)
        add(6,23+j,"nut_M3",Pos(x,233,43)*Rot(90,0,0)*nut,"steel","hardware envelope")
        drives.append((f"F06-{21+j}",(x,235.55,43),"y",3,10))
    add(9,9,"rear_frame",p,"brushed","laser")
    p=box(50,234,96,76,2,143)-box(50,234,227,24,4,15)
    for i,x in enumerate([19,81]):
        # Flush M3 head, 90 degree seat on the service cover.
        p-=cyl(x,232,231,1.7,5,"y")
        p-=Pos(x,233.55,231)*Rot(-90,0,0)*Cone(1.7,3.3,1.6,align=(C,C,Align.MIN))
        block=box(16 if not i else 84,230,222,24,6,30,1)-cyl(x,226,231,1.55,8,"y")
        add(9,40+i,"hatch_tap_block",block,"steel","tap + weld to rear frame")
        pin=cyl(0,0,-8,1.5,6.62)+Pos(0,0,-1.38)*Cone(1.5,2.88,1.38,align=(C,C,Align.MIN))
        pin-=Pos(0,0,-1.14)*extrude(RegularPolygon(1.15,6),1.4)
        add(9,42+i,"hatch_csk_M3x8",Pos(x,235,231)*Rot(-90,0,0)*pin,"socket","hardware envelope")
        drives.append((f"F09-{42+i}",(x,233.86,231),"y",3,8))
        toe=box(25 if not i else 75,231.75,89.5,12,2.5,18.5)
        toe-=box(25 if not i else 75,233.3,89,15,1.4,7)
        add(9,44+i,"lower_hook",toe,"steel","mill rebate + spot weld to hatch")
    add(9,10,"access_panel",p,"brushed","laser + countersink")
    cup=box(50,228.5,222,34,9,17,1)-box(50,231,226,25,10,11,1)
    add(9,11,"finger_cup",cup,"black","recess + bond to hatch")
    p=box(50,235.6,110,57,1.2,12,.4)
    letters=Pos(50,235.85,116)*Rot(-90,0,0)*Rot(0,0,180)*extrude(Text("ELİ BELİNDE",5.2,font="Arial",font_style=FontStyle.BOLD),.7)
    add(9,13,"identity_plate",p-letters,"graphite","laser mark")
def build():
    for fn in (frame,brew,base,tray,water,hydro,electrics,controls,cover):
        print(fn.__name__,flush=True)
        fn()
    return items
