"""Build or render the Sedef 02 assembly. blender -b -t 10 -P studio.py -- <output> <mode>"""
import sys
import math
from math import pi, sin, cos, radians
from pathlib import Path
import bpy
import bmesh
from mathutils import Vector, Matrix

args=sys.argv[sys.argv.index('--')+1:]
root=Path(args[0]).resolve()
mode=args[1] if len(args)>1 else 'preview'
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.name='Sedef 02 | Open Dedica'
sc.unit_settings.system='METRIC'
sc.unit_settings.scale_length=.1
sc.unit_settings.length_unit='MILLIMETERS'
sc.render.engine='CYCLES'
cp=bpy.context.preferences.addons['cycles'].preferences
for backend in ('OPTIX','HIP','METAL','CUDA','ONEAPI'):
    try:
        cp.compute_device_type=backend
        cp.get_devices()
        if not any(d.type==backend for d in cp.devices):
            continue
        for d in cp.devices:
            d.use=d.type==backend
        sc.cycles.device='GPU'
        break
    except (TypeError,RuntimeError):
        continue
print('Backend:',sc.cycles.device,cp.compute_device_type,[(d.name,d.use) for d in cp.devices],flush=True)
sc.cycles.samples=18
sc.cycles.denoising_use_gpu=True
sc.cycles.use_denoising=True
sc.cycles.use_adaptive_sampling=True
sc.cycles.adaptive_threshold=.04
sc.cycles.max_bounces=5
sc.cycles.diffuse_bounces=2
sc.cycles.glossy_bounces=4
sc.cycles.transmission_bounces=5
sc.cycles.sample_clamp_indirect=4
sc.cycles.use_animated_seed=False
sc.render.use_persistent_data=True
sc.render.resolution_percentage=100
sc.render.resolution_x=1920
sc.render.resolution_y=1080
sc.render.image_settings.file_format='PNG'
sc.render.image_settings.color_mode='RGB'
sc.render.image_settings.compression=20
sc.render.fps=24
sc.frame_start=1
sc.frame_end=144
sc.view_settings.view_transform='AgX'
sc.view_settings.look='AgX - Medium High Contrast'
sc.view_settings.exposure=-.55
sc.world=bpy.data.worlds.new('Studio • diffuse skylight')
sc.world.use_nodes=True
sc.world.node_tree.nodes['Background'].inputs[0].default_value=(.68,.76,.92,1)
sc.world.node_tree.nodes['Background'].inputs[1].default_value=.29
od=bpy.data.collections.new('01  /  NX solids')
rig=bpy.data.collections.new('02  /  Motion')
studio=bpy.data.collections.new('03  /  Daylight')
ink=bpy.data.collections.new('04  /  Print')
for c in (od,rig,studio,ink):
    sc.collection.children.link(c)

def mat(name,rgb,rough=.32,metal=0,coat=.0):
    m=bpy.data.materials.new(name)
    m.use_nodes=True
    m.diffuse_color=(*rgb,1)
    a=m.node_tree.nodes.get('Principled BSDF')
    a.inputs['Base Color'].default_value=(*rgb,1)
    a.inputs['Metallic'].default_value=metal
    a.inputs['Roughness'].default_value=rough
    a.inputs['Coat Weight'].default_value=coat
    a.inputs['Coat Roughness'].default_value=.22
    return m

def texture(m,freq,scale,amp,palette=None):
    tree=m.node_tree
    n=tree.nodes
    link=tree.links.new
    bs=n.get('Principled BSDF')
    coord=n.new('ShaderNodeTexCoord')
    coord.location=(-950,260)
    v=n.new('ShaderNodeVectorMath')
    v.operation='MULTIPLY'
    v.location=(-750,240)
    v.inputs[1].default_value=freq
    link(coord.outputs['Object'],v.inputs[0])
    noise=n.new('ShaderNodeTexNoise')
    noise.location=(-530,240)
    noise.inputs['Scale'].default_value=scale
    noise.inputs['Detail'].default_value=3
    noise.inputs['Roughness'].default_value=.62
    link(v.outputs[0],noise.inputs['Vector'])
    if palette:
        ramp=n.new('ShaderNodeValToRGB')
        ramp.location=(-240,400)
        r=ramp.color_ramp
        r.elements.remove(r.elements[1])
        for j,(pos,col) in enumerate(palette):
            k=r.elements.new(pos) if j else r.elements[0]
            k.position=pos
            k.color=(*col,1)
        link(noise.outputs['Fac'],ramp.inputs['Fac'])
        link(ramp.outputs['Color'],bs.inputs['Base Color'])
    bump=n.new('ShaderNodeBump')
    bump.location=(-220,-100)
    bump.inputs['Strength'].default_value=amp
    bump.inputs['Distance'].default_value=.001
    link(noise.outputs['Fac'],bump.inputs['Height'])
    link(bump.outputs['Normal'],bs.inputs['Normal'])

ivory=mat('01   Ceramic • pearl oat',(.702,.624,.482),.34,.1,.13)
texture(ivory,(1,1,1),530,.12)
metal=mat('02   Satin steel',(.61,.59,.555),.235,.94)
texture(metal,(.5,.5,15),53,.085)
nickel=mat('03   Machined nickel',(.67,.65,.61),.17,.98)
satin=mat('04   Linear brushed steel',(.58,.555,.51),.29,.88)
texture(satin,(.25,12,2),65,.08)
rubber=mat('05   Elastomer',(.019,.017,.015),.56)
graph=mat('06   Graphite ceramic',(.036,.033,.031),.345,.34)
black=mat('07   Laser mark',(.017,.013,.009),.36,.08)
glass=mat('08   Smoked copolyester',(.19,.16,.14),.14,.06,.26)
gbs=glass.node_tree.nodes['Principled BSDF']
gbs.inputs['Transmission Weight'].default_value=.61
gbs.inputs['IOR'].default_value=1.51
walnut=mat('09   Oiled walnut',(.16,.06,.028),.32,.04,.19)
texture(walnut,(1.25,1.25,1),7,.16,[(.24,(.038,.012,.005)),(.39,(.094,.029,.009)),(.49,(.121,.043,.017)),(.61,(.18,.071,.028)),(.72,(.092,.033,.015))])
# Align the grain with the original grip axis after mapping into Blender space.
v=next(n for n in walnut.node_tree.nodes if n.type=='VECT_MATH')
rot=walnut.node_tree.nodes.new('ShaderNodeVectorRotate')
rot.location=(-1000,-180)
rot.rotation_type='Z_AXIS'
rot.inputs['Angle'].default_value=radians(60.26)
wcoord=next(n for n in walnut.node_tree.nodes if n.type=='TEX_COORD')
walnut.node_tree.links.new(wcoord.outputs['Object'],rot.inputs['Vector'])
walnut.node_tree.links.new(rot.outputs[0],v.inputs[0])
v.inputs[1].default_value=(.78,9,9)
board=mat('10   Electronics',(.023,.103,.084),.34,.23)
copper=mat('11   Oxide',(.38,.067,.02),.35,.25)
led=mat('12   Amber',(.69,.218,.016),.21,.3)
em=led.node_tree.nodes['Principled BSDF']
em.inputs['Emission Color'].default_value=(1,.24,.015,1)
for frame,power in [(1,0),(112,0),(119,4.8),(129,2.9)]:
    a=em.inputs['Emission Strength']
    a.default_value=power
    a.keyframe_insert(data_path='default_value',frame=frame)
finish=[ivory,rubber,ivory,rubber,ivory,graph,glass,graph,ivory,satin,
        graph,graph,metal,metal,nickel,rubber,metal,led,rubber]
ref={'OD-G01':metal,'OD-G04':graph,'OD-G10':nickel,'OD-H11':metal,'OD-H01':copper,
     'OD-H22':nickel,'OD-H24':ivory,'OD-E01':board}
obj={}
for path in sorted((root/'mesh').glob('*.stl')):
    name=path.stem
    bpy.ops.wm.stl_import(filepath=str(path),global_scale=.01,use_scene_unit=False)
    o=bpy.context.object
    for c in list(o.users_collection):
        c.objects.unlink(o)
    od.objects.link(o)
    o.name=name
    o.data.name=name
    o.data.transform(Matrix.Rotation(pi/2,4,'X') @ o.matrix_world.copy())
    o.matrix_world=Matrix.Identity(4)
    bm=bmesh.new()
    bm.from_mesh(o.data)
    for face in bm.faces:
        face.smooth=True
    for edge in bm.edges:
        edge.smooth=edge.is_manifold and edge.calc_face_angle(0)<.47
    if name=='OD-G10':
        for face in bm.faces:
            q=face.calc_center_median()
            if .496*q.x-.868*(q.y+.32)>.555:
                face.material_index=1
    bm.to_mesh(o.data)
    bm.free()
    o.data.materials.append(ref.get(name) or finish[int(name[1:3])-1])
    if name=='OD-G10':
        o.data.materials.append(walnut)
    obj[name]=o
assert 'S01_Mantle' in obj and 'OD-G10' in obj
print('NX objects',len(obj),obj['S01_Mantle'].dimensions[:],flush=True)


def stroke(label,parent,points,width=.00225):
    d=bpy.data.curves.new(label,'CURVE')
    d.dimensions='3D'
    d.bevel_depth=width
    d.bevel_resolution=3
    line=d.splines.new('POLY')
    line.points.add(len(points)-1)
    for q,co in zip(line.points,points):
        q.co=(*co,1)
    e=bpy.data.objects.new(label,d)
    ink.objects.link(e)
    e.parent=parent
    d.materials.append(black)

def icon(i,x,y):
    parent=obj['S17_Key_'+str(i)]
    def draw(path):
        stroke('Etch %02d'%i,parent,[((x+u)*.01,-1.0722,(y+v)*.01) for u,v in path])
    if i in (1,2):
        for dx in ([0] if i==1 else [-2.63,2.63]):
            k=1.12 if i==1 else .78
            def cup(path):
                draw([(dx+k*(u-.4),k*v) for u,v in path])
            cup([(-2.7,2),(2.7,2),(2.52,.1)]+[(2.52*cos(pi*j/24),.1-2.05*sin(pi*j/24)) for j in range(25)]+[(-2.7,2)])
            cup([(2.65+1.3*sin(pi*j/20),.67+.93*cos(pi*j/20)) for j in range(21)])
            cup([(-3.2,-2.48),(3.4,-2.48)])
    else:
        draw([(0,3.65)]+[(2.32*cos(.5-4.14159*j/40),-.8+2.32*sin(.5-4.14159*j/40)) for j in range(41)]+[(0,3.65)])
for i,(x,y) in enumerate([(-26.6121,218.743),(0,214),(26.4751,219.2256)],1):
    icon(i,x,y)

obj['S09_Collector'].data.materials.append(rubber)
for face in obj['S09_Collector'].data.polygons:
    if face.normal.z>.65 and face.center.z<.06:
        face.material_index=1

# Seamless studio floor and lighting. A grazing strip keeps the tank edge readable.
floor=mat('Cyclorama • putty',(.31,.292,.275),.58)
bpy.ops.mesh.primitive_plane_add(size=450,location=(0,0,-.141))
base=bpy.context.object
base.name='Sweep'
base.data.materials.append(floor)
for c in list(base.users_collection):
    c.objects.unlink(base)
studio.objects.link(base)

def aim(o,at):
    o.rotation_euler=(Vector(at)-o.location).to_track_quat('-Z','Y').to_euler()

def box(name,pos,at,dim,power,color,spread=140):
    d=bpy.data.lights.new(name,'AREA')
    o=bpy.data.objects.new(name,d)
    studio.objects.link(o)
    d.color=color
    d.energy=power
    d.shape='RECTANGLE'
    d.size,d.size_y=dim
    d.spread=radians(spread)
    o.location=pos
    aim(o,at)
    return o

box('Key • silk',(-4,-3.25,6.8),(0,.25,1),(4.2,5.8),650,(1,.92,.84))
box('Edge • cool',(2.45,4.5,4.55),(0,.3,1.45),(2.25,4.6),470,(.86,.935,1))
box('Strip • vertical',(4.45,-2.65,2.45),(0,.2,1.25),(1.15,4.75),360,(1,.89,.75))
box('Card • left',(-3.35,2.05,2.1),(0,.2,1.4),(.72,4.3),165,(1,.96,.93))
box('Top • veil',(.35,1.2,7),(0,1,.2),(3,3),108,(1,.95,.91))
box('Front • bounce',(.1,-5,.9),(0,0,1.6),(3,.75),82,(.94,.97,1))
sc.camera=bpy.data.objects.new('Camera • arc',bpy.data.cameras.new('Prime'))
studio.objects.link(sc.camera)
camera=sc.camera
camera.data.lens=72
camera.data.clip_start=.03
camera.data.clip_end=300
camera.data.dof.use_dof=True
camera.data.dof.aperture_fstop=5.6
camera.data.dof.aperture_blades=9

def ease(t):
    t=min(1,max(0,t))
    return t*t*t*(10+t*(-15+6*t))

def fly(names,offset,start,end):
    for name in names.split():
        ob=obj[name]
        for frame in range(start,end+1):
            u=ease((frame-start)/(end-start))
            ob.location=Vector(offset)*(.01*(1-u))
            ob.keyframe_insert(data_path='location',frame=frame,group='Assembly')

fly('S04_Plinth',(0,0,19),6,20)
fly('S05_Deck',(0,0,52),9,30)
fly('S11_Post_L S12_Arm_L',(-88,0,65),15,47)
fly('S11_Post_R S12_Arm_R',(26,0,65),15,47)
fly('S13_Bridge',(0,-22,99),24,55)
fly('OD-H01',(-64,63,88),13,39)
fly('OD-H11',(-39,82,105),18,48)
fly('OD-H22',(107,45,108),21,51)
if 'OD-H24' in obj:
    fly('OD-H24',(-45,78,121),25,54)
fly('OD-E01',(87,-28,117),24,56)
fly('S07_Reservoir',(-72,156,56),31,68)
fly('S08_TankCap',(-72,156,126),33,74)
fly('S01_Mantle',(-293,0,71),25,64)
fly('S06_Liner',(-224,-75,52),27,64)
fly('OD-G01 OD-G04',(65,-116,109),31,64)
fly('S14_Collar',(65,-116,67),37,68)
fly('S15_Lip',(65,-116,38),38,70)
for i in range(1,4):
    fly('S16_Seat_'+str(i),(-293,-38,71),25,64)
    key=obj['S17_Key_'+str(i)]
    for frame in range(25,72):
        t=1-ease((frame-25)/39)
        u=1-ease((frame-29-i)/39)
        key.location=(-2.93*t,-.38*t-.32*u,.71*t)
        key.keyframe_insert(data_path='location',frame=frame,group='Keys')
fly('S18_Beacon',(-293,-48,71),25,64)
fly('S02_Shadow',(0,0,126),42,72)
fly('S03_Crown',(0,0,163),42,78)
fly('S09_Collector',(106,-134,34),48,83)
fly('S10_Grate',(106,-134,97),53,86)
pivot=bpy.data.objects.new('Lock • Y through 0 0 32',None)
rig.objects.link(pivot)
pf=obj['OD-G10']
pf.parent=pivot
pf.location=(0,.32,0)
for frame in range(1,111):
    t=ease((frame-57)/31)
    u=ease((frame-80)/16)
    v=ease((frame-95)/15)
    pivot.location=(2.42*(1-t),-.32-.54*(1-t),-.67*(1-u)+.43*(1-t))
    pivot.rotation_euler.z=radians(-49*(1-v)+53*(1-t))
    pivot.keyframe_insert(data_path='location',frame=frame,group='Insertion')
    pivot.keyframe_insert(data_path='rotation_euler',frame=frame,group='Bayonet')
for frame in range(1,145):
    t=ease((frame-4)/90)
    u=ease((frame-10)/140)
    v=ease((frame-85)/67)
    a=radians(-18-24*u+9*v)
    b=radians(21-9*u)
    height=6.63-2.55*ease((frame-33)/61)-.21*v
    dist=height*camera.data.lens*16/(36*9)
    target=Vector((-.23*(1-t)+.24*t,.18*(1-t)+.16*t,1.96-.86*ease((frame-33)/61)))
    camera.location=target+Vector((sin(a)*cos(b),-cos(a)*cos(b),sin(b)))*dist
    aim(camera,target)
    camera.data.dof.focus_distance=dist-1.22*t
    camera.keyframe_insert(data_path='location',frame=frame,group='Dolly')
    camera.keyframe_insert(data_path='rotation_euler',frame=frame,group='Dolly')
    camera.data.dof.keyframe_insert(data_path='focus_distance',frame=frame)
for fr,tag in [(1,'Exploded'),(30,'Base'),(47,'Frame'),(64,'Head'),(78,'Crown'),(86,'Grate'),(96,'Seat'),(110,'Lock'),(117,'Ready'),(144,'Sedef')]:
    sc.timeline_markers.new(tag,frame=fr)

sc.frame_set(144)
sc.render.filepath='//frames/'
bpy.context.preferences.filepaths.save_version=0
sc.render.use_motion_blur=True
sc.render.motion_blur_shutter=.35
if mode=='preview':
    sc.render.resolution_percentage=52
    sc.cycles.samples=5
    for frame in map(int,args[2:] or [144,1,42,79]):
        sc.frame_set(frame)
        sc.render.filepath=str(root/('proof_%03d.png'%frame))
        bpy.ops.render.render(write_still=True)
else:
    sc.render.image_settings.compression=15
    sc.render.filepath='//frames/'
    if mode!='stills':
        bpy.ops.wm.save_as_mainfile(filepath=str(root/'Sedef-02.blend'),compress=True,relative_remap=False)
    if mode=='movie':
        sc.render.filepath=str(root/'frames')+'/'
        sc.render.use_overwrite=False
        sc.render.use_placeholder=False
        bpy.ops.render.render(animation=True)
    elif mode=='stills':
        sc.render.resolution_x=2560
        sc.render.resolution_y=1440
        sc.cycles.samples=56
        for frame,shot in [(144,'hero'),(1,'exploded')]:
            sc.frame_set(frame)
            sc.render.filepath=str(root/(shot+'.png'))
            bpy.ops.render.render(write_still=True)
