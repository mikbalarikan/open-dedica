"""Open Dedica V2. NX 2206 native feature trees. X right, Y up, -Z depth, mm."""
import sys,os,math,json,hashlib,traceback,time,csv
from pathlib import Path
from collections import Counter
sys.dont_write_bytecode=True
sys.path.insert(0,os.environ["NXH_DIR"])
sys.path.insert(0,os.environ["CURVEKIT_DIR"])
import NXOpen,nxh as h,nxf as f,nxa as a,curvekit as ck
from math import pi,sin,cos,sqrt,hypot,acos,atan2
out=Path(sys.argv[1]);inp=Path(sys.argv[2]);mode=sys.argv[3]
only=sys.argv[4:] if len(sys.argv)>4 else []
param=json.loads((inp/'parameters.json').read_text('utf-8-sig'))
c=param["code"];b1=c=='B1';a2=c=='A2';a3=c=='A3'
gx,gp=param['group']['axis_xp_mm']
w,d,ht=param['body']['size_wdh_mm']
tank=param['tank'];tx,tp=tank['centre_xp_mm'];tw,td=tank['shell_wd_mm']
seat=tank['seat_h_mm'];rim=tank['cavity_rim_h_mm'];lid=tank['lid_top_h_mm']
deck=20 if a3 else 22
rail=203.5 if b1 else 204 if a2 else 216
upper=210 if b1 else 214 if a2 else 222
top=273 if b1 else 271 if a2 else 266
crown=276.6 if b1 else 276.7 if a2 else 272
X=(1,0,0);Y=(0,1,0);Z=(0,0,1);P=(0,0,-1)
report=out/'features.json'
rec=json.loads(report.read_text('utf-8')) if report.exists() else {}
def put(fn,obj):
 fn.write_text(json.dumps(obj,indent=2,ensure_ascii=False,default=str),encoding='utf8')
def log(msg):
 with (out/'journal.log').open("a",encoding="utf8") as f0:f0.write(str(msg)+"\n")
def exp(k,v,unit="mm"):
 if k not in dims:h.expr(p,k,v,unit);dims[k]=v
 return k
def val(x):return f._num(p,x) if isinstance(x,str) else float(x)
def xyz(x,q,y):return (x,y,-q)
def stamp(b,key):
 b.SetName(key);return b
def body(ff,name):
 if isinstance(ff,tuple):ff=ff[0]
 ff.SetName(name);return ff.GetBodies()[0]
def cut(b,x,q,y,diam,length,axis=Y):
 return h.cylinder(p,xyz(x,q,y),axis,diam,length,op=h.BOOL.Subtract,target=b)
def rod(x,q,y,diam,length,axis=Y):
 return body(h.cylinder(p,xyz(x,q,y),axis,diam,length),'TURNED')
def rounded(b,r,axis=1,ends=None):
 bb=h.bbox(b)
 edges=[]
 for j in (ends if ends is not None else (0,1)):
  edges+=h.edges_at(b,axis,bb[axis+3*j])
 if edges and val(r)>0:f.edge_blend(p,[(edges,r)])
 return b
def vert(b,r):
 e=h.edges(b,lambda u:u[4]-u[1]>.2)
 assert len(e)==4,('plan edges',len(e))
 if isinstance(r,(int,float,str)):
  f.edge_blend(p,[(e,r)])
 else:
  bb=h.bbox(b);sets={}
  for z in e:
   a=h.bbox(z);k=(a[0]>(bb[0]+bb[3])/2)+2*(a[2]<(bb[2]+bb[5])/2)
   sets.setdefault(r[k],[]).append(z)
  f.edge_blend(p,[(es,rad) for rad,es in sets.items()])
 return b
def plate(tag,x,q,W,L,lo,hi,rad=0,edge=0):
 sk=f.new_sketch(p,D.xz,D.x,D.origin,'SK_'+tag)
 point=h.point(p,x,0,'-('+str(q)+')')
 f.sketch_rect_centered(p,sk,point,W,L)
 stat=f.finish_sketch(sk)
 info['sketches'][tag]=stat
 assert stat['status']=='WellConstrained' and stat['dof']==0,stat
 sk.Feature.SetName(tag+'_PROFILE');sk.Blank()
 sec=h.section_feature(p,[sk.Feature],help_point=(val(x)+val(W)/2,0,-val(q)),curves_only=True)
 b=body(h.extrude(p,sec,Y,lo,hi),tag+'_PAD')
 if rad:vert(b,rad)
 if edge:rounded(b,edge)
 return b
def hollow(b,wall,both=False):
 bb=h.bbox(b)
 faces=[h.one(h.faces(b,at=(1,bb[j]))) for j in ((1,4) if both else (4,))]
 f.shell(p,b,faces,wall)
 return b
def collar(x,q,lo,hi,od,di,r):
 b=rod(x,q,lo,od,hi-lo)
 if di:cut(b,x,q,lo-1,di,hi-lo+2)
 if r:rounded(b,r)
 return b
def shape(tag,paths,lo,hi):
 cv=[]
 for op,a in paths:
  if op=='l':cc=h.line(p,*[xyz(x,z,0) for x,z in a])
  elif op=='a':
   x,q,r,s,e=a;cc=h.arc(p,xyz(x,q,0),X,P,r,s,e)
  else:
   feat,cc=ck.studio_spline(p,[xyz(x,z,0) for x,z in a],poles=True)
   feat.SetName(tag+'_GUIDE_'+str(len(cv)))
  cv.append(cc)
 xx,qq,rr,aa,ab=paths[0][1]
 sec=h.section(p,curves=cv,help_point=xyz(xx+rr*cos((aa+ab)*.5),qq+rr*sin((aa+ab)*.5),0))
 b=body(h.extrude(p,sec,Y,lo,hi),tag+'_PROFILE_EXTRUDE')
 for curve in cv:curve.Blank()
 return b
def contour(tag,lo,hi,inset=0,base=False):
 t=inset
 if b1:
  rr=82-t if base else 58-t
  q=82 if base else 74
  xl=-94+t if base else -40+t;xr=94-t if base else 92-t
  near=191 if base else 193
  a0=303 if base else 311; a1=326 if base else 311
  k=53-t if base else 40-t;j=30-t if base else 40-t
  rear=a0+k
  path=[('a',(0,q,rr,pi,2*pi)),('s',[(rr,q),(rr,130 if base else 129),(xr,145 if base else 132),(xr,near)]),('l',[(xr,near),(xr,a0)]),('a',(xr-k,a0,k,0,pi/2)),('l',[(xr-k,rear),(xl+j,rear)]),('a',(xl+j,a1,j,pi/2,pi)),('l',[(xl,a1),(xl,191 if base else 166)]),('s',[(xl,191 if base else 166),(xl,145 if base else 136),(-rr,130 if base else 118),(-rr,q)])]
 else:
  ax,aq=(60,184) if a2 else (73,190)
  r0=(61 if a2 else 59)-t;r1=(56 if a2 else 41)-t
  phi=atan2(aq-gp,ax-gx);alpha=acos((r0-r1)/hypot(ax-gx,aq-gp))
  a=phi+alpha;b=phi-alpha+2*pi
  def pt(x,z,r,th):return (x+r*cos(th),z+r*sin(th))
  path=[('a',(gx,gp,r0,a,b)),('l',[pt(gx,gp,r0,b),pt(ax,aq,r1,b)]),('a',(ax,aq,r1,b-2*pi,a)),('l',[pt(ax,aq,r1,a),pt(gx,gp,r0,a)])]
 return shape(tag,path,lo,hi)
def subtract(b,tools):h.subtract(p,b,tools);return b
def panel():
 if b1:
  b=contour('PLINTH',7,'deck_y',base=True);rounded(b,exp('roll_R',3.5))
 else:
  b=plate('PLINTH',0,'case_depth/2','case_width','case_depth',7,'deck_y',exp('round_R',75 if a2 else 45),exp('roll_R',3))
 for xx in (-1,1):
  for qq in (62,d-58):
   cut(b,xx*(w/2-43),qq,6,exp('socket_d',5.2),5)
def feet():
 for s in (-1,1):
  for q in (62,d-58):
   x=s*(w/2-43)
   b=rod(x,q,0,exp('pad_D',24),exp('pad_h',7));rounded(b,1.3)
   h.cylinder(p,xyz(x,q,6.8),Y,4.9,3.8,op=h.BOOL.Unite,target=b)
def mounting_relief(b):
 # Preserve the cast donor ears at the exact locked group datum.
 h.block(p,(gx-50.5,217.0,-gp-50.5),(101,6.3,101),op=h.BOOL.Subtract,target=b)
def carrier():
 b=contour("BEARING",exp("rail_y",rail),exp("shell_y",upper),1.3)
 cut(b,gx,gp,rail-1,exp('group_bore',103),upper-rail+2)
 rounded(b,.65)
 if a3:mounting_relief(b)
 # Support all four real G01 ear faces. Pilot holes provisional.
 for sx in (-1,1):
  for sq in (-1,1):
   h.cylinder(p,xyz(gx+42.5*sx,gp+42.5*sq,rail+1),Y,exp('ear_D',15.8),exp('ear_length',217.3-rail-1),op=h.BOOL.Unite,target=b)
   cut(b,gx+44*sx,gp+44*sq,rail-1,exp('pilot_d',5.6),23)
def canopy():
 b=contour("CANOPY",exp("shell_y",upper),exp("cap_y",top))
 rounded(b,exp("crown_roll",5.6 if not a3 else 4),ends=(0,))
 rounded(b,exp("lid_bead",1.45),ends=(1,))
 exp("skin",2.4)
 core=contour("CAVITY","shell_y+skin","cap_y+2",2.4)
 rounded(core,exp('throat_roll',3.2 if not a3 else 1.6),ends=(0,))
 subtract(b,[core])
 cut(b,gx,gp,upper-1,exp('group_bore',103),6)
 mounting_relief(b)
 if not a3:
  for sx in (-1,1):
   for sq in (-1,1):
    cut(b,gx+42.5*sx,gp+42.5*sq,upper-1,exp('ear_opening',16.65),219-upper)
def roof():
 b=contour('CROWN',exp('start_y',top),exp('finish_y',crown),1.4)
 rounded(b,exp('edge_R',1.35),ends=(1,))
 rounded(b,.3,ends=(0,))
 if not a3:
  for key,g in param['controls']['keys'].items():
   x,q,y=g['xph_mm'];cut(b,x,q,top-1,exp('key_d',17.4),10)
def grouptrim():
 b=collar(gx,gp,196,rail,exp('outside_d',112),exp('bore',103),.85)
def nose():
 collar(gx,gp,rail-3.6,rail-1.7,exp('band_d',113.4),112,.25)
def tower():
 if b1:b=plate('SPINE',26,246,exp('spine_w',132),exp('spine_d',210),'deck_y',exp('bearing_y',rail),exp('spine_r',40))
 elif a2:b=plate('SPINE',60,245,exp('spine_w',112),exp('spine_d',198),99,exp('bearing_y',rail),exp('spine_r',55.8))
 else:b=plate('SPINE',73,228,exp('spine_w',82),exp('spine_d',230),'deck_y',exp('bearing_y',rail),exp('spine_r',17))
 if not b1:f.shell(p,b,[h.one(h.faces(b,at=(1,99 if a2 else deck)))],exp('wall',2.4))
 else:hollow(b,exp('wall',2.4),True)
 if a3:
  h.block(p,(24,25,-328),(13,54,115),op=h.BOOL.Subtract,target=b)
  cut(b,107.5,145,170.5,25,42,Z)
 elif a2:cut(b,89.2,170,179.3,24,42,Z)
 else:cut(b,77,169,183,18,42,Z)
 if a3:
  for key,g in param['controls']['keys'].items():
   x,q,y=g['xph_mm'];cut(b,x,120,y,18,12,Z)
 # Tool aperture and two provisional fastener pilots behind the rear door.
 x,q,low=(26,351,76) if b1 else (60,344,116) if a2 else (73,343,46)
 tool=body(h.block(p,(x-15,low+9,-q-3),(exp('throat_w',30),exp('throat_h',rail-low-30),17)),'SERVICE_PORT')
 f.edge_blend(p,[(h.edges(tool,lambda u:u[5]-u[2]>8),4)])
 subtract(b,[tool])
 for y in (low+4.5,rail-16.5):
  cut(b,x,q+3,y,exp('screw_pilot',2.9),11,Z)
def pump():
 if a2:
  b=plate('BRIDGE',0,187.5,222,83,'deck_y',99,[34,34,24,24])
  bb=plate('RETURN',60,274,112,140,'deck_y',99,[22,22,55,55])
  h.unite(p,b,[bb])
  f.shell(p,b,[h.one(h.faces(b,at=(1,deck)))],exp('wall',2.4))
  mouth=plate('RISER',60,245,106,192,94,101,52.9)
  subtract(b,[mouth])
 elif a3:
  b=plate('HEEL',12,274,40,150,20,83,13)
  f.shell(p,b,[h.one(h.faces(b,at=(1,20)))],exp('wall',2.4))
  h.block(p,(24,25,-328),(13,54,115),op=h.BOOL.Subtract,target=b)
 else:
  b=plate('LOWER_REVEAL',26,246,133.2,211.2,65.5,69,40.6)
  hollow(b,exp('wall',.6),True)
def controltrim():
 if a3:
  b=plate("DRY_TRIM",82.5,112,41,2,32,131,.85)
  for key,g in param['controls']['keys'].items():
   x,q,y=g['xph_mm'];cut(b,x,115,y,18,7,Z)
 else:
  for key,g in param['controls']['keys'].items():
   x,q,y=g['xph_mm'];collar(x,q,crown,crown+.45,20,17.4,.14)
def buttons():
 for i,(key,g) in enumerate(param['controls']['keys'].items()):
  x,q,y=g['xph_mm']
  length=2.4 if not b1 or key=='double' else 4.7
  b=rod(x,q+length if a3 else q,y if a3 else y-length,exp('button_d',param['controls']['cap_diameter_mm']),exp('cap_'+key,length),Z if a3 else Y)
  rounded(b,.62,2 if a3 else 1)

def vessel():
 if a2:
  b=rod(tx,tp,seat,exp('bottle_D',tw),exp('body_height',rim-seat))
  rounded(b,2.8,ends=(0,))
  cut(b,tx,tp,tank['cavity_floor_h_mm'],exp('cavity_D',100),rim-tank['cavity_floor_h_mm']+1)
 else:
  b=plate('TANK',tx,tp,exp('bottle_W',tw),exp('bottle_L',td),seat,exp('rim_y',rim),tank['plan_radius_mm'],0)
  base=tank['cavity_floor_h_mm'];iw,il=tank['capacity']['clear_section_wd_mm']
  t=plate('CAVITY',tx,tp,exp('inner_W',iw),exp('inner_D',il),base,rim+1,exp('inside_R',16))
  subtract(b,[t])
  if b1:
   for k in range(18):
    # vertical external flutes clear the wet liner
    cut(b,tx-tw/2-.48,201+6*k,seat+6,exp('flute_d',1.85),rim-seat-12)
 for offset in (-17,17):
  cut(b,tx if b1 else tx+offset,tp+offset if b1 else tp,seat-1,exp('port_d',20),12)
def valves():
 # Seating envelope, not a functional valve or a seal.
 for offset in (-17,17):
  x,q=(tx,tp+offset) if b1 else (tx+offset,tp)
  y=tank['cavity_floor_h_mm']
  b=rod(x,q,seat-8,exp('pilot_d',20),y-seat+8.15)
  h.cylinder(p,xyz(x,q,y),Y,exp('intrusion_d',22),exp('intrusion_h',22),op=h.BOOL.Unite,target=b)
def cap():
 if a2:b=rod(tx,tp,rim,exp('lid_D',113.5),exp('lid_h',lid-rim))
 else:b=plate('LID',tx,tp,exp('lid_W',tw),exp('lid_L',td),rim,lid,tank['plan_radius_mm'])
 rounded(b,1.3)
 if b1 or a3:
  t=plate('POCKET',tx,tp,17,72,lid-2.1,lid+1,8)
  subtract(b,[t])
def bail():
 if a2:
  b=plate('BOW',tx,tp,77,28,lid,233,13,0)
  t=plate('SLOT',tx,tp-4,66,28,lid-1,234,11)
  subtract(b,[t]);rounded(b,.7)
 else:
  b=plate('LIFT',tx,tp,13.5,64,lid-2.1,257.2 if b1 else 244,6)
  t=plate('GAP',tx,tp,8.2,56,lid-3.1,260,3.9)
  subtract(b,[t]);rounded(b,.53)
def dock():
 if a2:b=rod(tx,tp,deck,exp('dock_D',116),exp('stand_h',seat-deck))
 else:b=plate('DOCK',tx,tp,exp('dock_w',51 if b1 else 100),exp('dock_d',169 if b1 else 112),'deck_y',seat,20.5 if b1 else 23)
 rounded(b,1.35)
 for delta in (-17,17):
  cut(b,tx if b1 else tx+delta,tp+delta if b1 else tp,deck-1,exp('valve_d',22),seat-deck+2)
def grill():
 tr=param['tray']
 W,L=tr['grate_wd_mm']
 if b1:
  b=rod(0,68,47,exp('grate_d',134.8),exp('grate_t',3))
  rounded(b,.6)
  for i,r in enumerate(tr['detail']['ring_radii_mm']):
   curves=[]
   for k in range(4):
    a=k*pi/2+3.4/r;z=(k+1)*pi/2-3.4/r
    ri,ro=r-1.45,r+1.45
    def pt(rad,ang):return xyz(rad*cos(ang),68+rad*sin(ang),0)
    curves.extend([h.arc(p,xyz(0,68,0),X,P,ri,a,z),h.line(p,pt(ri,z),pt(ro,z)),h.arc(p,xyz(0,68,0),X,P,ro,a,z),h.line(p,pt(ri,a),pt(ro,a))])
   sec=h.section(p,curves=curves,help_point=pt(ri,a))
   h.extrude(p,sec,Y,46,51,op=h.BOOL.Subtract,target=b).SetName('DRAIN_'+str(i+1))
   for cv in curves:cv.Blank()
 else:
  b=plate('GRATE',gx,68,exp('grate_w',W),exp('grate_d',L),47,'cup_y',59.2 if a2 else [46,46,46,74],.55)
  n=17 if a2 else 21
  slot=exp('slot_w',3.3 if a2 else 2.95);pitch=7 if a2 else 6.25
  for j in range(n):
   off=(j-(n-1)/2)*pitch
   if a2:
    length=2*(11+sqrt(max(10,59**2-off**2)))-14
    t=plate('CHANNEL_'+str(j),gx,68+off,length,slot,46,51,1.53)
   else:
    length=2*(19+sqrt(max(0,46**2-max(0,abs(off)-28)**2)))-16
    front=68-length/2
    rear=min(68+length/2,60+sqrt(max(0,74**2-max(0,off+2)**2))-8)
    t=plate('CHANNEL_'+str(j),gx+off,(front+rear)*.5,slot,rear-front,46,51,1.39)
   subtract(b,[t])
def tray():
 tr=param['tray']
 w0=tr['width_mm']
 b=plate('PAN',gx,68,exp('tray_w',w0),exp('tray_d',136),'deck_y',47,tr['pan_corners_R_mm_front_left_right_rear_left_right'])
 rounded(b,3.4,ends=(0,))
 hollow(b,exp('tray_wall',4.6 if a2 else 3.2))
 # shallow finger relief at front, not a through opening
 h.block(p,(gx-14,deck+5,-1.75),(28,5,3),op=h.BOOL.Subtract,target=b)
def wand():
 guide=param['steam']['guide_xph_mm']
 tip=param['steam']['parked_tip']['xph_mm']
 pts=[xyz(*q) for q in guide]+[xyz(*tip)]
 feat,crv=ck.studio_spline(p,pts,degree=3,poles=False)
 feat.SetName("WAND_AXIS")
 ff,b=f.tube(p,exp('tube_OD',8.1),exp('tube_ID',5.4),curves=[crv])
 ff.SetName("PARKED_STEAM_TUBE");crv.Blank()
def heater_cap():
 if b1:return
 x,q,W,L=(60,270,109,144) if a2 else (73,267,79,151)
 z=exp("rear_top",244 if a2 else 251)
 b=plate("REAR",x,q,W,L,rail+.65,z,52 if a2 else 16,2)
 # Keep the rear fairing out of the arm footprint.
 tool=contour("WING_CLEAR",rail-1,252,-.4)
 subtract(b,[tool])
 core=plate("RETURN_CORE",x,q,W-4.8,L-4.8,rail-1,241.6 if a2 else 248.6,49.6 if a2 else 13.6)
 relief=contour("RETURN_WALL",rail-2,252,-2.8)
 subtract(core,[relief])
 subtract(b,[core])
def retainer():
 for q in (180,310):
  for y in (54,185):
   rod(114,q,y,exp('head_d',5.2),1.3,X)
def service():
 # cover at the rear of the vertical housing
 x=26 if b1 else 60 if a2 else 73
 q=351 if b1 else 344 if a2 else 343
 W=45 if b1 else 46 if a2 else 48
 low=116 if a2 else 76 if b1 else 46
 if a2:
  b=plate('COVER',60,245,115.2,201.2,low,rail-12,57.4)
  hollow_tool=plate('NEST',60,245,112,198,low-1,rail-11,55.8)
  subtract(b,[hollow_tool])
  h.block(p,(-3,low-1,-330),(126,rail-low,210),op=h.BOOL.Subtract,target=b)
  for x0 in (-5,83):h.block(p,(x0,low-1,-350),(42,rail-low,30),op=h.BOOL.Subtract,target=b)
 else:
  b=body(h.block(p,(x-W/2,low,-q-1.6),(exp('service_w',W),exp('service_h',rail-low-12),1.6)),'SERVICE_COVER')
  f.edge_blend(p,[(h.edges(b,lambda u:u[5]-u[2]>1),6)])
 for y in (low+4.5,rail-16.5):cut(b,x,q+3,y,exp('clearance_d',3.6),11,Z)
def layout():
 for name,pt,normal in [('COUNTER',(0,0,0),Y),('CENTRE',(0,0,0),X),('FRONT',(0,0,0),Z),('GROUP_X',('group_x',0,0),X),('GROUP_Z',(0,0,'-group_p'),Z),('CUP',(0,'cup_y',0),Y),('WATER',(0,seat,0),Y),('CHASSIS',(0,'deck_y',0),Y),('BACK',(0,0,'-case_depth'),Z),('CROWN',(0,'case_height',0),Y)]:
  h.datum_plane(p,pt,normal,name)
 for k,v in param['donor'].items():
  box=v.get('bbox_XYZ_mm')
  if not box:continue
  delta=shift(k);box=[q+delta[j%3] for j,q in enumerate(box)]
  dims0=[box[j+3]-box[j] for j in range(3)]
  if min(dims0)<=0:continue
  b=body(h.block(p,box[:3],dims0),'KEEP_'+k)
  b.SetName('REFERENCE_'+k);b.Blank()
 for s in (-1,1):
  for u in (62,d-58):h.point(p,s*(w/2-43),7,-u).SetName('BASE_HOLE')
 h.line(p,(gx,0,-gp),(gx,ht,-gp)).SetName('BREW_AXIS')
 h.line(p,(gx,50,-68),(gx,50,77)).SetName('TRAY_WITHDRAWAL')
 h.polyline(p,[(tx,seat,-tp),(tx,seat+tank['lift_mm'],-tp),(tx-tank['left_reserve_mm'],seat+tank['lift_mm'],-tp)],closed=False)
def donor():
 src=inp/'donors'/(key+'.step')
 assert src.is_file(),str(src)
 p.Preferences.Modeling.DistanceToleranceData=.001
 if key=="OD-H24" and not a2:
  src=inp.parent/'A2'/'donors'/(key+'.step')
  objs=f.step_import(p,str(src),str(out/('temp_rotated_'+key+'.prt')))
  solid=[b for b in objs if b.IsSolidBody]
  assert len(solid)==1
  f.move_object(p,solid,'angle',90,vec=Y)
  f.move_object(p,solid,'delta',(325,0,-178) if b1 else (292,-8,-229))
  info['exchange_method']='A2 original plus rigid 90 degree Y and delta'
  bb=h.bbox(solid[0]);expected=param['donor'][key]['bbox_XYZ_mm']
  assert max(abs(a-b) for a,b in zip(bb,expected))<.15,(bb,expected)
 else:
  objs=f.step_import(p,str(src),str(out/('temp_'+key+'.prt')))
 p.Preferences.Modeling.DistanceToleranceData=.01
 assert len([b for b in objs if b.IsSolidBody])==1,'donor import'
 info['source_sha256']=hashlib.sha256(src.read_bytes()).hexdigest()
def shift(k):
 if k=='OD-E02':return (0,0,-3.0) if a3 else (0,-3.0,0)
 if k=='OD-E01':return (0,-20 if b1 else -8 if a2 else -7,0)
 if k=='OD-H11':return (0,-26 if b1 else -22 if a2 else -13.5,0)
 return (0,0,0)
def make(k,fun):
 global key,p,D,dims,info
 key=k
 path=out/(key+'.prt')
 if path.exists() and rec.get(k,{}).get('status')=='OK':return
 if only and k not in only:return
 assert not path.exists(),'Use new revision'
 info={'status':'OPEN','sketches':{},'bodies':[]}
 dims={}
 try:
  log('begin '+k)
  src=h.open_part(str(out/'V2-DATUM.prt'),full=True) if fun not in (layout,donor) else None
  p=h.new_part(str(path));D=h.Datums(p)
  if fun!=donor:
   for name,num in [('case_width',w),('case_depth',d),('case_height',ht),('deck_y',deck),('cup_y',50),('group_x',gx),('group_p',gp)]:
    if src is None:exp(name,num)
    else:a.interpart_expr(p,name,src);dims[name]=num
  fun()
  if fun==donor and any(shift(k)):
   f.move_object(p,h.solids(p),'delta',shift(k))
   info['shift_mm']=shift(k)
  n=h.update();err=h.feature_errors(p)
  assert not err and n==0,(n,err)
  bodies=h.solids(p);assert bodies or k=='V2-DATUM'
  for j,b in enumerate(bodies):
   if fun!=layout:
    b.SetName(key+('_%02d'%(j+1) if len(bodies)>1 else ''));b.Unblank()
   volume=h.volume(p,b);assert volume>0
   ok=h.body_ok(p,b)
   info['bodies'].append(dict(name=b.Name,bbox=h.bbox(b),volume=volume,healthy=ok))
   assert ok,'NX body health'
  ft,internal=h.top_features(p)
  info.update(expressions=dims,features=dict(Counter(o.FeatureType for o in ft)),internal=internal)
  p.ModelingViews.WorkView.Fit()
  h.save(p)
  info['status']='OK';log('ok '+key)
 except Exception:
  info.update(status='FAIL',error=traceback.format_exc());log(str(info['error']))
 finally:
  rec[k]=info;put(report,rec)
  h.close_all()
  if k=='V2-DATUM' and info['status']!='OK':raise RuntimeError('Datum setup failed')
def entries():
 funcs={'V2-DATUM':layout,'V2-C01':panel,'V2-C15':feet,'V2-C05':carrier,'V2-C10':canopy,'V2-C11':roof,'V2-C02' if a3 else 'V2-C13':tower,'V2-C03':pump,'V2-C34':controltrim,'V2-C35':buttons,'V2-W03':dock,'V2-W02':vessel,'V2-W06':valves,'V2-W04':cap,'V2-W05':bail,'V2-C21':tray,'V2-C23':grill,'V2-G00':grouptrim,'V2-C09':nose,'V2-S02':wand,'V2-C13' if a3 else 'V2-C16':service}
 if not b1:funcs['V2-C12']=heater_cap
 if a3:funcs['V2-F01']=retainer
 for k in ('OD-G01','OD-G04','OD-G10','OD-H01','OD-H11','OD-H22','OD-H24','OD-E01','OD-E02'):funcs[k]=donor
 return funcs
assert h.S.IsBatch
if mode=='make':
 for k,fun in entries().items():make(k,fun)
 good=[k for k in entries() if rec.get(k,{}).get('status')=='OK' and k!='V2-DATUM']
 spine='V2-C02' if a3 else 'V2-C13'
 contacts=[['V2-C01',x] for x in ['V2-C15','V2-C21','V2-W03']+([] if b1 else ['V2-C03'])+([] if a2 else [spine])]+[['V2-C21','V2-C23'],['V2-C03',spine],[spine,'V2-C05'],['V2-C10','V2-C05'],['V2-C10','V2-C11'],[spine if a3 else 'V2-C11','V2-C34'],['V2-W02','V2-W03'],['V2-W02','V2-W06'],['V2-C05','OD-G01'],['V2-W02','V2-W04'],['V2-W04','V2-W05'],['V2-C05','V2-G00'],['V2-G00','V2-C09'],[spine,'V2-C13' if a3 else 'V2-C16'],[spine,'V2-F01'],['OD-G10','OD-G01'],['OD-G01','OD-G04']]
 colors={k:(36 if k in ('V2-W02','V2-G00','V2-C23','V2-C05','V2-C09','V2-S02','V2-C35','OD-G01','OD-G10') else (108 if b1 else 186 if a2 else 144) if k.startswith('V2-') else 65) for k in good}
 put(out/'assembly.json',dict(name=c+'_MASTER',step_mode='split',parts=[k+'.prt' for k in good],contacts=[t for t in contacts if all(k in good for k in t)],colors=colors))
 put(out/'state.json',dict(completed=len(good),planned=len(entries())-1,failed=[k for k in entries() if rec.get(k,{}).get('status')!='OK']))
