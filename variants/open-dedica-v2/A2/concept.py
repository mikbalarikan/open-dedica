"""A2 Twin r05 | Open Dedica
Dry, unpowered design study. Run with Blender 5.3 in background, 3 threads.
Blender x, y, z = right, rear from front datum, height above counter, all in mm.
Check the scene by default. Pass -- --render to write PNGs and checks.json beside
a copy of this script. All geometry, materials and lighting are procedural.
"""
import json
import math
import sys

import bpy as b
from mathutils import Vector
from math import pi, sin, cos, radians, hypot
from pathlib import Path
root=Path(__file__).resolve().parent
render='--render' in sys.argv
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene
s.unit_settings.system='METRIC'; s.unit_settings.scale_length=.001
s.render.engine='CYCLES'
s.render.threads_mode='FIXED'
s.render.threads=3
s.cycles.samples=28
s.cycles.device='CPU'
s.cycles.use_denoising=True
s.cycles.max_bounces=9
s.cycles.transmission_bounces=7
s.render.resolution_x=s.render.resolution_y=1080
s.render.resolution_percentage=100
s.render.use_stamp_filename=False
s.render.use_stamp_date=False
s.render.film_transparent=True
s.render.image_settings.file_format='PNG'
s.render.image_settings.color_mode='RGBA'
s.view_settings.view_transform='AgX'
s.view_settings.look='AgX - Medium High Contrast'
s.view_settings.exposure=-.31
world=b.data.worlds.new("Warm grey studio");s.world=world;world.use_nodes=True
world.node_tree.nodes['Background'].inputs[0].default_value=(.66,.68,.71,1)
world.node_tree.nodes['Background'].inputs[1].default_value=.72
def mat(name,h,metal=0,r=.35,glass=0):
 m=b.data.materials.new(name)
 m.use_nodes=True
 c=tuple((int(h[i:i+2],16)/255)**2.2 for i in (0,2,4))+(1,)
 m.diffuse_color=c
 n=m.node_tree.nodes.get('Principled BSDF')
 for k,v in [('Base Color',c),('Metallic',metal),('Roughness',r),('Transmission Weight',glass),('IOR',1.46)]: n.inputs[k].default_value=v
 if glass: n.inputs['Coat Weight'].default_value=.45
 return m
steel=mat('Nickel','ccd1d1',.91,.235)
bright=mat('Polished','ebedeb',.98,.15)
dark=mat('Ink','1e2123',.08,.34)
grip=mat('Grip','292622',.12,.37)
black=mat('Gap','101216',.16,.30)
plinth=mat('Foot','323233',.2,.38)
glass=mat('Tint','dae2dc',.025,.085,.93)
water=mat('Level','90aaad',.015,.09,.70)
brass=mat('Pale brass','d3a779',.76,.27)
ivory=mat('Porcelain','ede2c9',0,.26)
shell=mat('Black cherry satin','6b252b',.38,.305)
core=mat('Roasted coffee','382421',.26,.34)
alloy=mat('Alloy','aaa69d',.78,.285)
def end(o,m,a=0,smooth=True):
 if m:o.data.materials.append(m)
 if smooth:
  for f in o.data.polygons: f.use_smooth=True
 if a>0:
  d=o.modifiers.new('Edge roll','BEVEL');d.width=a;d.segments=5;d.limit_method='ANGLE';d.angle_limit=.30;d.harden_normals=True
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
def bridge(x,p,x2,p2,r,r2,lo,hi,m,a):
 t=math.atan2(p2-p,x2-x)
 poly=[(xx+rr*cos(u),yy+rr*sin(u)) for i,(xx,yy,rr) in enumerate([(x,p,r),(x2,p2,r2)]) for u in [t+pi*.5+i*pi+j*pi/40 for j in range(41)]]
 return slab(poly,lo,hi,m,a,'Crown')
# The returned layers are shape indications. The dock seal, catches, PCB and heat
# barriers are deliberately absent. Appearance skins can intersect at their seams.
accent=mat('Satin champagne','c69c72',.87,.30)
nickel=mat('Brushed satin steel','a19d96',.86,.32)
smoke=mat('Carafe collar','514340',.55,.27)
orange=mat('High float','c45632',.14,.32)
milk=mat('Porcelain graduations','e6decf',.10,.29)
keys=mat('Caps','2f2221',.26,.30)
fast=mat('Warm steel','d2cbc2',.94,.22)
g,p,h=-18,69,280
bx,bp=-60,293
buttons=((63.898,152.721,276.768),(68.641,179.333,280),(63.416,205.808,276.780))
shell.node_tree.nodes.get('Principled BSDF').inputs['Coat Weight'].default_value=.16

def lathe(name,profile,m,pos=(0,0,0),segments=112):
    vs=[(r*cos(i*2*pi/segments),r*sin(i*2*pi/segments),z) for r,z in profile for i in range(segments)]
    k=len(profile)
    faces=[(j*segments+i,j*segments+(i+1)%segments,
            ((j+1)%k)*segments+(i+1)%segments,((j+1)%k)*segments+i) for j in range(k) for i in range(segments)]
    mesh=b.data.meshes.new(name)
    mesh.from_pydata(vs,[],faces)
    mesh.update()
    ob=b.data.objects.new(name,mesh)
    s.collection.objects.link(ob)
    ob.location=pos
    return end(ob,m)
def ring(x,y,z,ra,rb,th,m,name):
    return lathe(name,[(ra,z),(rb,z),(rb,z+th),(ra,z+th)],m,(x,y,0))
def difference(plate,tool):
    d=plate.modifiers.new('Removable detail','BOOLEAN')
    d.operation='DIFFERENCE'
    d.object=tool
    d.solver='EXACT'
    tool.hide_render=True
    tool.hide_set(True)
def bridge_outline():
    # Keep the old front 146 and R34. Rear 234 to 229 with a smaller rear return.
    return [(x+r*cos(t),y+r*sin(t)) for j,(x,y,r) in enumerate(
        [(87,205,24),(-87,205,24),(-77,180,34),(77,180,34)])
        for t in [(j+i/64)*pi/2 for i in range(65)]]
low=bridge_outline()
# Broad feet stay below the dark base. A thin bright line reads as the return of the foot.
box(0,176,238,352,7,22,75,core,4,'V2-C01 base study')
box(0,176,230,346,5,9,73,nickel,1.5,'Lower return')
for i in (-1,1):
    for y in (55,300): cyl(i*84,y,0,14,7,plinth,1,'Support pad')
slab(low,21.6,99,core,5,'V2-C01 pump bridge')
slab(low,20,22.6,black,.8,'Pump access line')
# The upper cover ends behind the continuous steel wing. Covers carry no structural claim.
box(60,245,112,198,21,243.8,55.8,shell,5,'V2-C13 tower')
box(60,245,111.9,197.9,241.7,246,55.7,dark,.55,'Cover seam')
box(60,245,112,198,245,246,55.8,accent,.32,'Cover witness line')
box(60,245,112,198,246,263,55.8,shell,4.8,'Rear service cap')
bridge(g,p,60,184,61,56,204,214,nickel,2.8).name='V2-C05 continuous bearing band'
bridge(g,p,60,184,60.2,55.2,212,214,fast,.65).name='Steel edge'
bridge(g,p,60,184,60,55,214,218,black,1.0).name='Sealed return study'
bridge(g,p,60,184,61,56,216.4,271,shell,7).name='V2-C10 morello wing'
bridge(g,p,60,184,54,49,270,273,core,.8).name='Top cover reveal'
bridge(g,p,60,184,53,48,272,276.7,shell,2).name='V2-C10 lift-off cap'

# The r04 contact stack. The middle button is raised, both outer buttons are recessed.
for i,(x,y,top) in enumerate(buttons):
    cyl(x,y,275.4,10.4,1.31,black,.22,'V2-C34 gasket')
    b.ops.mesh.primitive_torus_add(major_radius=8.86,minor_radius=.83,major_segments=72,
        minor_segments=14,location=(x,y,277.605))
    end(b.context.object,accent if i==1 else steel).name='Tactile bezel'
    cyl(x,y,276.61,8.15,.11,black,.01,'Light seal')
    cyl(x,y,276.7001,7.45,top-276.7001,keys,.02 if i!=1 else .66,'OD-E02 cap '+str(i+1))
    # White flush inlays, no added display. Physical legends and light path still open.
    if i<2:
        for sx in ([-1.9,1.9] if i else [0]):
            cyl(x+sx,y,top-.012,1.23,.012,milk,.003,'Cup lens')
    else:
        for dx in (-2.2,0,2.2):
            box(x+dx,y,.8,4,top-.01,top,.39,milk,.001,'Steam lens')

# W03 is fixed. Every W02 detail stays inside the 114 by 181 extraction envelope.
cyl(bx,bp,18,58,31.8,core,3,'V2-W03 fixed foot')
cyl(bx,bp,48,57.25,2.5,nickel,.57,'V2-W03 docking band')
cyl(bx,bp,50.25,54,1.75,dark,.45,'V2-W03 valve seat indicator')
cyl(bx,bp,52,56.9,6.5,smoke,1.75,'V2-W02 shoe')
lathe('V2-W02 body',[(.01,55),(49,55),(54,55.8),(56.5,57),(57,60.5),
    (57,220),(56.6,221.3),(55.5,222),(51,222),(50,221),(50,60),(.01,60)],glass,(bx,bp,0))
cyl(bx,bp,60.3,49.75,101.2,water,.85,'Illustrative fill only')
ring(bx,bp,160.95,48,49.78,.65,glass,'Meniscus')
# Marks face into the front-left viewing quadrant. Neutral position on counter.
for i in range(9):
    z=68+i*142/8
    a=radians(213)
    half=(8 if i in (0,8) else 5.2 if i%2==0 else 3.3)/56.99
    q=[(bx+rad*cos(a+t),bp+rad*sin(a+t)) for rad,ts in
        [(57,[half*j/8 for j in range(-8,9)]),(56.3,[half*j/8 for j in range(8,-9,-1)])] for t in ts]
    slab(q,z-.55,z+.55,milk if i not in (0,8) else accent,.04,'Water graduation')
cyl(bx,bp,222,56.9,1.65,dark,.4,'Lid seal')
cyl(bx,bp,223.25,57,7,fast,2.0,'V2-W02 cap')
cyl(bx,bp,229.65,53.5,1.15,nickel,.5,'Cap return')
cyl(bx,bp,230.55,48,.46,core,.21,'Swing handle recess')
# A flat U-shaped carry bow parked inside a circular well, grip on the user-facing side.
a=[(bx+rr*cos(t),bp+rr*sin(t)) for rr,ts in
    [(46,[pi+i*pi/96 for i in range(97)]),(36,[2*pi-i*pi/96 for i in range(97)])] for t in ts]
slab(a,230.7,233,fast,.8,'Fold-flat bow')
for sign in (-1,1):
    cyl(bx+sign*41,bp,230.72,5,2.17,fast,.85,'Bow pivot')
    cyl(bx+sign*41,bp,232.5,2.45,.48,core,.17,'Pivot pin')
cyl(bx,bp+10,230.7,23,.65,smoke,.3,'Finger well back')
box(bx,bp-23,43,11.5,230.88,231.13,5.65,dark,.11,'Lift approach')
# The central opening is a finger approach, not proof of a structurally safe lifting point.

# Rounded drawer with a real front finger recess and recessed dark well.
tray=box(g,68,148,136,22,47,63,core,3,'V2-C21 lift-out tray')
finger=slab(rect(g,33,56,11,5.4),-7,9,None,.85,'Finger recess tool',True)
# The slab helper uses (x,p,h) -> (h,x,p) when side=True. Turn the tool into the front plane.
finger.rotation_euler.z=pi/2
finger.location.x=2*g
difference(tray,finger)
box(g,12.5,54,8.5,27.5,38.5,3.9,black,1,'Recess backing')
box(g,68,147.4,135.4,45.45,47.8,62.7,fast,.8,'Tray lip')
box(g,68,143.6,131.6,47.28,48.7,60.8,black,.48,'Tray dark return')
grate=box(g,68,140.4,128.4,48.45,50,59.2,nickel,.55,'V2-C23 separate grate')
toolparts=[]
for i in range(-8,9):
    u=i*7.25
    r=52
    length=112-2*(r-math.sqrt(max(0,r*r-max(0,abs(u)-11)**2)))
    toolparts.append(box(g+u,68,3.3,length,47,51,1.65,None,0,'Slot tool'))
b.ops.object.select_all(action='DESELECT')
for tool in toolparts: tool.select_set(True)
b.context.view_layer.objects.active=toolparts[0]
b.ops.object.join()
slotset=b.context.object
difference(grate,slotset)
# A narrow orange float occupies part of the first slot. It never raises the cup datum.
box(g-58,59,2.6,12,48,49.95,1.3,orange,.24,'Tray fill flag')
box(g,68,138,125,47.78,48.5,58,black,.2,'Dark interior indication')

# The 51 mm donor fit and handle sweep still come from the donor record.
# These simplified volumes are visual cues only.
for bottom,radius,height,material in ((200,51,12,dark),(194.76,49.5,9,steel),
        (192.7,45,3,black),(186.5,40,6.9,bright),(182.6,35,5,dark),(164.5,31.5,19,steel),
        (161,30,4.7,nickel),(158,24,4.1,bright)):
    cyl(g,p,bottom,radius,height,material,min(height/4,1.4),'OD-G00 silhouette')
for i in (-1,1):
    line((g,p,160),(g+i*14,p,155),5.6,steel)
    cyl(g+i*14,p,150.296,5.3,7,bright,.65,'OD-G10 spout')
def at(distance):
    return Vector((g+.5*distance,p-.8660254*distance,175-distance*.015))
for u,v,r,m,e in [(25,53,10,steel,1.2),(49,55,13,bright,.65),
        (54.8,57.7,12,accent,.55),(57.7,60,11.2,black,.45)]:
    line(at(u),at(v),r,m,e,'Grip ferrule')
# Tapered, waisted portafilter grip and a recessed metallic heel.
handle=lathe('OD-G10 visual grip',
    [(.05,58),(10.4,58),(11.7,58.75),(12.5,60),(13.7,68),
     (13.8,73),(12.6,97),(12.9,112),(14.75,146),(14.45,157),
     (14.2,159),(12.8,161.7),(10.8,162),(.05,162)],grip,at(0))
handle.rotation_euler=(at(1)-at(0)).to_track_quat('Z','Y').to_euler()
line(at(161.8),at(163.2),10.3,nickel,.43,'Grip cap')
line(at(163),at(163.25),8.8,dark,.1,'Grip heel')
def wand(x,p,h):
 line((x,p+14,h),(x,p-4,h),11,steel,.9)
 ball((x,p-4,h),8,dark)
 tube([(x,p-5,h),(x+1,p-14,h-14),(x+6,p-29,h-25),(x+9,p-50,h-40),(x+9,p-63,h-70),(x+9,p-74,h-105)],4.1,bright)
 line((x+9,p-58,h-59),(x+9,p-67,h-84),7,dark,1.8)
 line((x+9,p-73,h-102),(x+9,p-77,h-114),5.6,steel,.9)

wand(87,157,182)
line((96,90,98),(96,89.4,96),5.25,accent,.3,'Steam grip edge')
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

# Common R04 review camera. The same 490 mm square window is used for every view.
def frame(name,eye,yp=140):
    at=Vector((0,yp,146))
    o.location=at+Vector(eye)
    aim(o,at)
    s.render.filepath=str(root/(name+'.png'))
    b.context.view_layer.update()
frame('hero',(-715,-1000,352))

def segment_distance(a,c,q):
    dx,dy=c[0]-a[0],c[1]-a[1]
    t=max(0,min(1,((q[0]-a[0])*dx+(q[1]-a[1])*dy)/(dx*dx+dy*dy)))
    return hypot(q[0]-a[0]-t*dx,q[1]-a[1]-t*dy)
def edge_distance(q):
    return min(segment_distance(a,c,q) for a,c in zip(low,low[1:]+low[:1]))
def pump_clearance():
    # A convex outline. Test all four projected corners and their signed side.
    corners=[(x,y) for x in (-94.975,26.975) for y in (162.975,217.025)]
    for x,y in corners:
        for (a,c),(d,e) in zip(low,low[1:]+low[:1]):
            assert (d-a)*(y-c)-(e-c)*(x-a)>0
    return min(edge_distance(q) for q in corners)
assert len(buttons)==3
assert all(abs(b.data.objects['OD-E02 cap '+str(i+1)].location.z+
               b.data.objects['OD-E02 cap '+str(i+1)].dimensions.z*.5-top)<.001
           for i,(x,y,top) in enumerate(buttons))
swept=min(edge_distance((bx-i,bp))-57 for i in range(126))
static=edge_distance((bx,bp))-58
assert abs(swept-7)<.001 and abs(static-6)<.001
pump=pump_clearance()
assert pump>9.2
# Blender extents include neither the donor's removable handle nor the cutter tools.
deps=b.context.evaluated_depsgraph_get()
points=[]
for obj in s.objects:
    if obj.type not in ('MESH','CURVE') or obj.hide_render or obj.name.startswith('Grip') or obj.name.startswith('OD-G10 visual'): continue
    ev=obj.evaluated_get(deps)
    if obj.type=='CURVE':
        mesh=ev.to_mesh()
    else: mesh=ev.data
    if obj.name in ('V2-C21 lift-out tray','V2-C23 separate grate'):
        assert len(mesh.polygons)>250
    points.extend([ev.matrix_world @ v.co for v in mesh.vertices])
    if obj.type=='CURVE':ev.to_mesh_clear()
lo=[min(v[i] for v in points) for i in range(3)]
hi=[max(v[i] for v in points) for i in range(3)]
dims=[round(a-c,4) for a,c in zip(hi,lo)]
assert all(abs(x-y)<.01 for x,y in zip(dims,(238,352,280))),dims
audit=dict(units='mm',scope='Concept volumes only. No product CAD or fit validation.',
           body_xyz_mm=dims,group_xp=[g,p],button_xph_mm=buttons,
           moving_gap_mm=swept,dock_gap_mm=static,
           pump_to_outline_mesh_mm=round(pump,4),pump_to_outline_arcs_mm=round(34-hypot(17.975,17.025),5),bridge_rear_p_mm=max(y for x,y in low),
           assumed_lift=22,assumed_left_travel=125,ortho_scale=cam.ortho_scale,
           camera_location=list(o.location),threads=s.render.threads,blender=b.app.version_string)
print('A2_AUDIT',json.dumps(audit))

def write_view(name, samples):
    """Omit machine-specific and time-dependent ancillary PNG text."""
    s.cycles.samples = samples
    path = root / (name + '.png')
    s.render.filepath = str(path)
    b.ops.render.render(write_still=True)
    raw = path.read_bytes()
    clean = bytearray(raw[:8])
    pos = 8
    while pos < len(raw):
        length = int.from_bytes(raw[pos:pos+4], 'big')
        end_pos = pos + 12 + length
        if raw[pos+4:pos+8] not in (b'tEXt', b'iTXt', b'zTXt', b'tIME', b'eXIf'):
            clean.extend(raw[pos:end_pos])
        pos = end_pos
    assert pos == len(raw) and clean[-8:-4] == b'IEND'
    path.write_bytes(clean)


if render:
    write_view('hero', 28)
    for name,eye,y in (('front',(0,-1200,0),140),('side',(-1200,0,0),135)):
        frame(name,eye,y)
        write_view(name, 13)
    (root/'checks.json').write_text(json.dumps(audit,indent=2)+'\n',encoding='utf-8',newline='\n')
