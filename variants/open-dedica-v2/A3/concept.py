"""A3 Elbow, r06. Visual massing only. All dimensions in mm, Blender (X, p, h).
Based on Open Dedica and KARDAG contributors under CC BY 4.0.
Changes to suspension, column, dry controls, tray and vessel are in DESIGN.md.
Render using blender -b -t 3 --python-exit-code 1 --python concept.py
Use -- check to evaluate geometry without rendering. Output replaces the three images.
"""
import sys
keys=[(80.89815,110.72215,55.22075),(85.64115,107.49,81.83285),(80.41555,110.709819,108.30795)]

# Optional offline study with the original D12 viewer data and standard Python.
if len(sys.argv) > 2 and sys.argv[1] == '--screen':
    from pathlib import Path
    from math import *
    import json,base64,struct
    v=Path(sys.argv[2]).read_text(encoding='utf8')
    def part(name):
     a=v.index('{"id":"'+name+'"')
     p=json.JSONDecoder().raw_decode(v,a)[0]
     vs=[[y*.01+x for x,y in zip(p['center'],q)] for q in struct.iter_unpack('<hhh',base64.b64decode(p['v']))]
     tri=list(struct.iter_unpack('<III',base64.b64decode(p['t'])))
     print(name,len(vs),len(tri),[(round(min(x),3),round(max(x),3)) for x in zip(*vs)])
     return vs,tri
    verts,tris=part('OD-G10')
    ev,et=part('OD-E02')
    def dot(a,b):return sum(x*y for x,y in zip(a,b))
    def norm(a):return sqrt(dot(a,a))
    def unit(a):return [x/norm(a) for x in a]
    def diff(a,b):return [x-y for x,y in zip(a,b)]
    def cross(a,b):return [a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]]
    def seg(a,b):
     d=diff(b,a)
     t=max(0,min(1,-dot(d,a)/max(1e-12,dot(d,d))))
     return norm([x+t*y for x,y in zip(a,d)])
    def td(a,b,c):
     z=[x[0]*y[1]-x[1]*y[0] for x,y in [(a,b),(b,c),(c,a)]]
     return 0 if min(z)>0 or max(z)<0 else min(seg(a,b),seg(b,c),seg(c,a))

    def check(tag,eye,btn):
        d=unit(eye)
        r=unit(cross([0,0,1],d))
        u=cross(d,r)
        project=lambda v:(dot(r,v),dot(u,v))
        pts=[project((x-21,106-z,y+18)) for x,y,z in verts]
        distances=[]
        for b in btn:
            cent=project(b)
            vs=[diff(v,cent) for v in pts]
            gap=min(td(vs[i],vs[j],vs[k]) for i,j,k in tris)
            distances.append(round(gap,3))
        print(tag,eye,distances)
        return min(distances)

    def screen(keys):
        assert len(tris)==44210 and len(ev)==31925
        hero=(-715,-1000,352)
        old=[(68,143.6,144.5),(68,142.8,118),(68,143.6,91.5)]
        check('r04',hero,old)
        for eye in [hero,(0,-1200,0),(0,-1000,600),(0,-1000,900)]:
            assert check('r06',eye,list(reversed(keys)))>10
        epts=[(142+z,235.49-x,234-y) for x,y,z in ev]
        print('E02 transformed bounds',[(round(min(t),3),round(max(t),3)) for t in zip(*epts)])
        def radial(x,h):
            return min(hypot(x-q[0],h-q[2]) for q in keys)
        radius=max(radial(x,h) for x,p,h in epts if p<113)
        print('E02 p < 113 max radius about nearest cap axis',round(radius,3))
        assert radius<7.5
        def sd(x,p):
            dx=abs(x-72)-24
            dy=abs(p-228)-98
            return hypot(max(0,dx),max(0,dy))+min(0,max(dx,dy))-17
        outer=max(sd(x,p) for x,p,h in epts if p>=113)
        print('Maximum signed plan distance for remaining vertices',round(outer,4))
        assert outer<=0
        for angle in [60,65,75]:
            a=radians(angle)
            x=105+4*cos(a)+106.4*sin(a)
            p=130+4*sin(a)-106.4*cos(a)
            print('Wand',angle,'tip and side space',*[round(d,3) for d in (x,p,x-116-50,x-116-50-35,x+50+35-116)])

    screen(keys)

    raise SystemExit(0)

import bpy as b, math
from mathutils import Vector
from math import pi, sin, cos, radians
from pathlib import Path
root = Path(__file__).resolve().parent
check_only = '--' in sys.argv and 'check' in sys.argv[sys.argv.index('--')+1:]
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene
s.unit_settings.system='METRIC'; s.unit_settings.scale_length=.001
s.render.engine='CYCLES'
s.render.threads_mode='FIXED'
s.render.threads=3
b.context.preferences.filepaths.save_version=0
s.cycles.samples=36
s.cycles.seed=58
s.cycles.use_denoising=True
s.cycles.max_bounces=6
s.cycles.transmission_bounces=4
s.render.resolution_x=s.render.resolution_y=1080
s.render.resolution_percentage=100
s.render.film_transparent=True
# Disable all Blender stamp fields, including the blend path in PNG text.
for prop in s.render.bl_rna.properties:
 if prop.identifier.startswith('use_stamp') and prop.type=='BOOLEAN' and not prop.is_readonly:
  setattr(s.render,prop.identifier,False)
assert not s.render.use_stamp and not s.render.use_stamp_filename
s.render.image_settings.file_format='PNG'
s.render.image_settings.color_mode='RGBA'
s.view_settings.view_transform='AgX'
s.view_settings.look='AgX - Medium High Contrast'
s.view_settings.exposure=-.36
world=b.data.worlds.new("Warm grey studio");s.world=world;
if b.app.version < (5,0,0):world.use_nodes=True
world.node_tree.nodes['Background'].inputs[0].default_value=(.66,.68,.71,1)
world.node_tree.nodes['Background'].inputs[1].default_value=.72
def mat(name,h,metal=0,r=.35,glass=0):
 m=b.data.materials.new(name)
 if b.app.version < (5,0,0):m.use_nodes=True
 c=tuple((int(h[i:i+2],16)/255)**2.2 for i in (0,2,4))+(1,)
 m.diffuse_color=c
 n=m.node_tree.nodes.get('Principled BSDF')
 for k,v in [('Base Color',c),('Metallic',metal),('Roughness',r),('Transmission Weight',glass),('IOR',1.46)]: n.inputs[k].default_value=v
 if glass: n.inputs['Coat Weight'].default_value=.45
 return m

steel=mat('Cool brushed steel','c3c8ca',.89,.26)
bright=mat('Polished stainless','edf0ef',.98,.159)
plum=mat('Aubergine enamel','493040',.24,.29)
shadow=mat('Plum underside','301f2c',.22,.31)
core=mat('Dry insert','291d2a',.19,.32)
dark=mat('Phenolic grip','221c21',.09,.38)
black=mat('Joint','0d0d12',.04,.38)
glass=mat('Clear cartridge','d6e1e4',0,.087,.94)
water=mat('Cool water line','aecad0',.03,.102,.70)
champ=mat('Pale champagne satin','dcc5a2',.74,.265)
brass=mat('Turned brass edging','e0b77e',.85,.20)
glint=mat('Warm key legends','fff0dc',.10,.26)
glint.node_tree.nodes.get('Principled BSDF').inputs['Emission Color'].default_value=(1,.88,.6,1)
glint.node_tree.nodes.get('Principled BSDF').inputs['Emission Strength'].default_value=.58
def end(o,m,a=0,smooth=True):
 if m:o.data.materials.append(m)
 if smooth:
  for f in o.data.polygons: f.use_smooth=True
 if a>0:
  d=o.modifiers.new('Edge roll','BEVEL');d.width=a;d.segments=7;d.limit_method='ANGLE';d.angle_limit=.30;d.harden_normals=True
 if smooth:
  d=o.modifiers.new('Studio normals','WEIGHTED_NORMAL');d.keep_sharp=True
 return o
def slab(poly,lo,hi,m,a=1,n='Form',side=False):
 k=len(poly);v=[(x,y,z) for z in (lo,hi) for x,y in poly]
 if side:v=[(z,x,y) for x,y,z in v]
 faces=[tuple(reversed(range(k))),tuple(range(k,k*2))]+[(i,(i+1)%k,k+(i+1)%k,k+i) for i in range(k)]
 mesh=b.data.meshes.new(n);mesh.from_pydata(v,[],faces);mesh.update()
 o=b.data.objects.new(n,mesh);s.collection.objects.link(o);return end(o,m,a)
def rect(x,p,w,d,r):
 r=max(.001,min(r,w/2-.004,d/2-.004))
 return [(x+dx*(w*.5-r)+r*cos(t),p+dy*(d*.5-r)+r*sin(t)) for j,(dx,dy) in enumerate([(1,1),(-1,1),(-1,-1),(1,-1)]) for t in [(j+i/16)*pi/2 for i in range(17)]]
def box(x,p,w,d,lo,hi,r,m,a=1,n='Contour'):
 return slab(rect(x,p,w,d,r),lo,hi,m,a,n)
def cyl(x,p,z,r,h,m,a=1,n='Turned'):
 b.ops.mesh.primitive_cylinder_add(vertices=80,radius=r,depth=h,location=(x,p,z+h/2))
 b.context.object.name=n
 return end(b.context.object,m,a)
def line(a,c,r,m,e=.45,n='Bar'):
 l=Vector(c)-Vector(a);mid=(Vector(a)+Vector(c))*.5
 o=cyl(mid.x,mid.y,mid.z-l.length*.5,r,l.length,m,e,n);o.rotation_euler=l.to_track_quat('Z','Y').to_euler()
 return o
def ball(pos,r,m):
 b.ops.mesh.primitive_uv_sphere_add(segments=36,ring_count=18,radius=r,location=pos);return end(b.context.object,m)
def tube(points,r,m):
 u=b.data.curves.new('Tube','CURVE');u.dimensions='3D';u.resolution_u=14;u.bevel_depth=r;u.bevel_resolution=5
 sp=u.splines.new('BEZIER');sp.bezier_points.add(len(points)-1)
 for q,t in zip(sp.bezier_points,points):
  q.co=t;q.handle_left_type=q.handle_right_type='AUTO'
 o=b.data.objects.new('Steam',u);s.collection.objects.link(o);o.data.materials.append(m);return o

def station(name):
 global batch
 batch=b.data.collections.new(name)
 s.collection.children.link(batch)
def pack():
 for ob in list(s.collection.objects):
  batch.objects.link(ob)
  s.collection.objects.unlink(ob)
def path(points,r,m,n,loop=False):
 u=b.data.curves.new(n,'CURVE');u.dimensions='3D';u.resolution_u=7
 u.bevel_depth=r;u.bevel_resolution=3;u.use_fill_caps=True
 sp=u.splines.new('POLY');sp.points.add(len(points)-1)
 for q,t in zip(sp.points,points):q.co=(*t,1)
 sp.use_cyclic_u=loop
 o=b.data.objects.new(n,u);s.collection.objects.link(o);o.data.materials.append(m)
 return o
def outline(x,p,w,d,rad,z,th,m,n):
 return path([(xx,pp,z) for xx,pp in rect(x,p,w,d,rad)],th,m,n,True)
def front(x,p,w,d,z,h,r,m,a,n):
 o=slab(rect(x,z,w,h,r),-p-d/2,-p+d/2,m,a,n)
 o.rotation_euler.x=pi*.5
 return o
def roundcap(pos,r,m,n):
 o=ball(pos,r,m);o.name=n
 return o
def poly_bezier(segments,steps=16):
 points=[]
 for a,b1,c,d in segments:
  for j in range(steps):
   t=j/steps; u=1-t
   points.append(tuple(u**3*a[i]+3*u*u*t*b1[i]+3*u*t*t*c[i]+t**3*d[i] for i in (0,1)))
 return points
def scale_poly(poly,ratio,center):
 return [(u+(x-u)*ratio,v+(y-v)*ratio) for x,y in poly for u,v in [center]]
g,p=-21,74
station('01  |  V2-C01  chassis and feet')
# The left-hand outline sweeps in under the cup, then opens out under the vessel.
footprint=poly_bezier([
 ((-53,0),(-12,0),(28,0),(44,0)),
 ((44,0),(86,0),(116,38),(116,92)),
 ((116,92),(116,166),(116,240),(116,313)),
 ((116,313),(116,347),(98,365),(69,365)),
 ((69,365),(30,365),(-42,365),(-76,365)),
 ((-76,365),(-99,365),(-116,350),(-116,320)),
 ((-116,320),(-116,274),(-111,244),(-103,213)),
 ((-103,213),(-90,155),(-104,101),(-104,54)),
 ((-104,54),(-104,20),(-86,0),(-53,0))])
slab(scale_poly(footprint,.960,(0,182)),4.5,9,shadow,1.9,'Lower base')
slab(footprint,8,19,plum,3,'Plum rail')
slab(scale_poly(footprint,.991,(0,182)),18.6,20,champ,.55,'Champagne deck')
for x,y in [(-75,54),(72,54),(-84,311),(83,311)]:
 cyl(x,y,0,12,6,dark,1.2,'Isolation foot')
pack()
station('02  |  V2-C21 and C23  tray')
# The 152 x 136 envelope and left-hand cup datum stay fixed.
# Increase only the rear-right radius. The hidden corner clears the R17 spine.
def tray_plan(x,p,w,d,r,rr):
 assert r+rr<min(w,d)
 points=[]
 for index,(dx,dy) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
  radius=rr if index==0 else r
  for j in range(33):
   theta=(index+j/32)*pi/2
   points.append((x+dx*(w/2-radius)+radius*cos(theta),
                  p+dy*(d/2-radius)+radius*sin(theta)))
 return points
slab(tray_plan(g,68.85,152,134.3,48,76),20,44,shadow,3,'Independent pan')
slab(tray_plan(g,68,151,136,47.5,75.5),42,46,bright,1.1,'Turned hem')
slab(tray_plan(g,68,148,132,46,74),45.5,49.91,steel,1.1,'Lift-out grate')
rim=tray_plan(g,68,143,127,43.5,71.5)
path([(xx,pp,49.76) for xx,pp in rim],.225,bright,'Grate reveal',True)
# Clip the rear ends to the new plan and break one slot around the witness.
def slot(x,start,stop):
 assert stop-start>3
 box(g+x,(start+stop)/2,2.95,stop-start,49.56,49.96,1.47,black,.07,'Slot')
for j in range(-10,11):
 x=j*6.25
 half=55-37+math.sqrt(max(0,37**2-max(0,abs(x)-26.25)**2))
 start=68-half
 stop=min(68+half,60+math.sqrt(64**2-max(0,x)**2))
 if j==8:
  slot(x,start,34.5)
  slot(x,53.5,stop)
 else:
  slot(x,start,stop)
front(g,1.15,54,1.5,32.2,10.2,5,black,.48,'Dry finger pocket')
front(g,.93,47,1.84,36.25,2.4,1,champ,.38,'Return lip')
box(g+50,44,5,15,49.75,50,2.48,brass,.11,'Float witness')
pack()
station('03  |  V2-W02 and W03  left cartridge')
box(-61,300,100,112,18.5,59,24,plum,4,'Stationary shoulder')
box(-61,300,98,110,58,61,23,shadow,.9,'Dock shadow')
box(-61,300,96,108,61,236,23,glass,2.3,'Clear tank')
box(-61,300,82,94,68,216,16,water,2,'Indicative water')
box(-61,300,95,107,235,238,22,core,.7,'Cover seam')
box(-61,300,96,108,237.2,243.68,23,champ,2.1,'Lift-off lid')
box(-61,302,18,65,243.57,243.82,9,shadow,.08,'Fold-flat lift recess')
box(-61,304,5.6,50,243.85,244,2.7,bright,.06,'Flush pull')
for j in range(9):
 z=76+j*17.85
 line((-109.10,278,z),(-109.10,278+(14 if j in (0,8) else 8 if j%2==0 else 4),z),.55,glint,.18,'Graduation')
for j in range(5):
 line((-109.1,303+4*j,169),(-109.1,303+4*j,218),.67,glass,.2,'Grip ridge')
outline(-61,300,95,107,22.5,66,.65,steel,'Washable foot rim')
pack()

station('04  |  V2-C02 and C13  right spine')
# Dry front bay and a smaller lower plinth leave a continuous sight line.
box(72,228,82,230,19,246,17,plum,4,'Right support')
box(73,229,83,228,221,252,19,shadow,5,'Upper return')
box(14.5,274,45,150,19,83,20,plum,6,'Low service heel')
box(47,279,55,129,19,229,24,shadow,5,'Rear column')
# The inner return catches a narrow highlight behind the open extraction bay.
inner=poly_bezier([
 ((124,217),(152,215),(181,210),(201,178)),
 ((201,178),(216,151),(212,98),(207,60)),
 ((207,60),(208,48),(221,47),(225,61)),
 ((225,61),(228,109),(229,156),(220,186)),
 ((220,186),(210,216),(191,226),(171,227)),
 ((171,227),(145,228),(128,223),(124,217))])
slab(inner,27.7,33.4,champ,1.35,'Inner elbow highlight',True)
for j in range(5):
 slab(rect(163+6.5*j,82,2.1,74,1),30.83,31.3,core,.2,'Vertical reveal',True)
# Visual side split. The panel is independently removable outboard.
slab(rect(242,131,178,182,19),112.35,113.6,black,.35,'Service perimeter',True)
slab(rect(242,131,175.8,179.8,18),113.45,114.5,plum,.45,'Service skin',True)
for pp,hh in [(169,57),(315,205)]:
 line((114.3,pp,hh),(115,pp,hh),3.25,steel,.2,'Captive fixing')
 line((114.93,pp,hh),(115.2,pp,hh),1.28,black,.1,'Drive')
for j in range(6):
 slab(rect(282+j*5.5,93,2.4,45,1.19),114.3,114.61,black,.09,'Side vent study',True)
pack()
station('05  |  V2-C34  dry control island')
# E02 turned 180 degrees in the panel plane. (x,p,h) = (142+Z,235.49-X,234-Y).

# The donor is stepped. Show a new dished island around the original faces.
front(82.5,112.96,41,3.1,81.5,99,19,champ,.56,'Dry trim')
front(82.5,111.97,38.7,1.4,81.5,96.7,18,core,.46,'Inset')
for i,(x,y,z) in enumerate(keys):
 line((x,112.42,z),(x,111.17,z),10.0,black,.27,'Dry seat')
 line((x,111.24,z),(x,110.98,z),9.1,brass if i==1 else steel,.22,'Witness ring')
 line((x,111.18,z),(x,110.875,z),7.84,core,.09,'Black surround')
 face=y
 line((x,110.95,z),(x,face,z),7.24,plum if i==1 else dark,.10,'Cap')
 for j in range(1 if i==0 else 2 if i==1 else 3):
  xx=x+(j-i/2)*3.4
  if i==2:
   path([(xx+.42*sin(t*.9),face-.18,z+(t-5)*.42) for t in range(11)],.40,glint,'Steam key')
  else:
   line((xx,face+.08,z),(xx,face-.22,z),1.05,glint,.07,'Dose key')
pack()
station('06  |  V2-C05 and C10  suspended head')
# One sweep. The left edge recedes before the right column, with a concave heel.
arm=poly_bezier([
 ((-21,15),(13,15),(31,27),(53,58)),
 ((53,58),(76,90),(114,121),(114,154)),
 ((114,154),(114,173),(114,184),(114,199)),
 ((114,199),(114,220),(100,231),(79,231)),
 ((79,231),(55,231),(45,228),(34,214)),
 ((34,214),(22,199),(16,180),(-6,161)),
 ((-6,161),(-32,138),(-80,126),(-80,75)),
 ((-80,75),(-80,40),(-55,15),(-21,15))])
slab(scale_poly(arm,.96,(20,115)),209,226,shadow,4.5,'Load rail shadow')
slab(arm,219,266,champ,6.0,'Suspended champagne arm')
slab(scale_poly(arm,.95,(20,115)),264,268,core,1.1,'Fine canopy seam')
slab(scale_poly(arm,.968,(20,115)),266.6,272,champ,2.3,'Cap')
# Rounded metal return on the rear flank, ending above the plinth.
slab(rect(263,232,155,39,17),111.5,114.6,champ,1.4,'Right cheek',True)
# Floating oval is centred over the group, its low face turns away from the rail.
for z,r,h,m,a,n in [(203,54,13,champ,3,'Hanging head'),(198,50.7,7,bright,1,'Rolled lip'),(194,48.7,5,shadow,1,'Collar seal'),(185,42,10,steel,1.4,'Group carrier'),(181,36,5,black,1,'Basket gasket'),(162,31.5,20,bright,2,'Basket'),(158,25,6,steel,1,'Basket base')]:
 cyl(g,p,z,r,h,m,a,n)
for i in (-1,1):
 line((g,p,161),(g+i*13.5,p,156),5.3,steel,.55,'Spout bridge')
 cyl(g+i*13.5,p,150.296,5.1,7,bright,.5,'Outlet')
 cyl(g+i*13.5,p,150.296,3.15,.2,black,.07,'Orifice')
pack()
station('07  |  OD-G10  indicative locked grip')
# The geometric sweep is based on the separate donor measurements.
def along(t):return (g+.5*t,p-.8660254*t,175-.0145*t)
for a,c,r,m,edge in [(25,53,10,steel,1.2),(48,54,12,bright,.8),(53,58,12.1,champ,.6),(57,63,12.7,black,.9),(61,162,14.1,dark,4.2),(159,163,11.7,champ,.75),(162,164,9.7,plum,.66)]:
 line(along(a),along(c),r,m,edge,'Grip')
for j in range(9):
 t=72+3.4*j
 line(along(t),along(t+.64),14.19,core,.2,'Tactile band')
pack()
station('08  |  OD-S02  parked reach study')
pivot=(105,130,177)
line((105,137,177),(105,127,177),9.4,champ,.85,'Socket')
roundcap(pivot,7.9,bright,'Steam pivot')
tube([(105,130,177),(105,119,168),(107,96,159),(108,71,147),(109,48,129),(109,34,104),(109,25,81)],4.15,bright).name='Wand'
line((109,50,131),(109,37,108),6.4,dark,1.5,'Cool grip')
line((109,25.6,82.4),(109,23.6,76.5),5.4,steel,.6,'Tip')
pack()

station('09  |  Studio')
def aim(o,at):o.rotation_euler=(Vector(at)-o.location).to_track_quat('-Z','Y').to_euler()
def light(pos,wid,hgt,pow,color):
 data=b.data.lights.new('Light','AREA');data.shape='RECTANGLE';data.size=wid;data.size_y=hgt
 data.energy=pow*1000000;data.color=color
 o=b.data.objects.new('Softbox',data);s.collection.objects.link(o);o.location=pos;aim(o,(0,160,126))
light((-400,-360,560),295,700,5,(1,.94,.83))
light((500,150,560),145,550,4,(.84,.91,1))
light((-160,590,340),240,460,5,(.91,.96,1))
light((210,-470,215),100,520,1.5,(1,.98,.95))
cam=b.data.cameras.new('Same lens');o=b.data.objects.new('View',cam);s.collection.objects.link(o);s.camera=o;cam.type='ORTHO';cam.ortho_scale=490;cam.clip_end=6000
at=Vector((0,140,146));o.location=at+Vector((-715,-1000,352));aim(o,at)

pack()
s.render.filepath='//hero.png'
s.render.image_settings.color_depth='8'
s.render.image_settings.compression=75
s.cycles.samples=28
b.context.view_layer.update()
# Check evaluated geometry, including the curves and bevels. Exclude the grip.
depsgraph=b.context.evaluated_depsgraph_get()
def extents(skip):
 lo=[float("inf")]*3;hi=[float("-inf")]*3
 for col in s.collection.children:
  if col.name.startswith(skip):continue
  for obj in col.objects:
   if obj.type not in ('MESH','CURVE'):continue
   obj=obj.evaluated_get(depsgraph)
   mesh=obj.to_mesh()
   for pt in mesh.vertices:
    co=obj.matrix_world@pt.co
    for i in range(3):
     lo[i]=min(lo[i],co[i]);hi[i]=max(hi[i],co[i])
   obj.to_mesh_clear()
 return lo,hi
def planar_span(obj,nx,np):
 evaluated=obj.evaluated_get(depsgraph)
 mesh=evaluated.to_mesh()
 values=[]
 for v in mesh.vertices:
  co=evaluated.matrix_world@v.co
  values.append(nx*co.x+np*co.y)
 evaluated.to_mesh_clear()
 return min(values),max(values)
def screen_interfaces():
 # A single separating axis is sufficient for all heights and the full stroke.
 # Moving the tray toward -p increases separation by travel * np.
 nx,np=69/math.hypot(69,70),70/math.hypot(69,70)
 support=planar_span(b.data.objects['Right support'],nx,np)[0]
 pieces=next(c for c in s.collection.children if c.name.startswith('02'))
 gaps={obj.name:support-planar_span(obj,nx,np)[1] for obj in pieces.objects}
 print('Evaluated tray plan gaps along fixed normal',gaps,flush=True)
 assert min(gaps.values())>=5.28
 shoulder=planar_span(b.data.objects['Stationary shoulder'],1,0)[1]
 heel=planar_span(b.data.objects['Low service heel'],1,0)[0]
 print('Stationary shoulder to heel, X clearance',heel-shoulder,flush=True)
 assert heel-shoulder>=2.999
screen_interfaces()
lo,hi=extents('07')
print("Body with parked steam, minimum and maximum",lo,hi,flush=True)
assert min(lo[0]+116,lo[1],lo[2])>=-.002 and min(116-hi[0],365-hi[1],272-hi[2])>=-.002
assert max(pt[2] for pt in keys)<109

def clean_png(filename):
    """Keep the original colour profile and pixel stream. Drop local metadata."""
    from struct import unpack_from
    data = filename.read_bytes()
    png = bytearray(data[:8])
    pos = 8
    while pos < len(data):
        size, tag = unpack_from(">I4s", data, pos)
        end = pos + size + 12
        if tag not in (b"tEXt", b"zTXt", b"iTXt", b"eXIf", b"tIME"):
            png.extend(data[pos:end])
        pos = end
    assert pos == len(data)
    filename.write_bytes(png)


if not check_only:
    for name,eye in [('hero',(-715,-1000,352)),('front',(0,-1200,0)),('side',(-1200,0,0))]:
     at=Vector((0,135 if name=='side' else 140,146))
     o.location=at+Vector(eye);aim(o,at)
     if name!='hero':s.cycles.samples=18
     s.render.filepath=str(root/(name+'.png'))
     b.ops.render.render(write_still=True)
     clean_png(root / (name + ".png"))
