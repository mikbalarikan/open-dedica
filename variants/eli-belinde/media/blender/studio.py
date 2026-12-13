"""Blender 5.3 background. Geometry comes only from build123d. Units in scene are cm."""
import bpy, math, sys, os, pickle, random
from pathlib import Path
from mathutils import Vector,Quaternion
from math import radians as rad
root=Path(__file__).resolve().parents[2]
cache=Path(os.environ.get("ELI_BELINDE_CACHE",root/".cache"))
argv=sys.argv[sys.argv.index('--')+1:]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.render.use_stamp_filename=False
sc.unit_settings.system='METRIC'
sc.unit_settings.scale_length=.01
sc.render.engine='CYCLES'
pref=bpy.context.preferences.addons["cycles"].preferences
pref.compute_device_type='OPTIX'
pref.refresh_devices()
for dev in pref.devices:dev.use=(dev.type=='OPTIX')
sc.cycles.device='GPU' if any(d.use for d in pref.devices) else 'CPU'
sc.cycles.use_denoising=True
sc.cycles.denoiser='OPTIX' if sc.cycles.device=='GPU' else 'OPENIMAGEDENOISE'
sc.cycles.max_bounces=8
sc.cycles.transmission_bounces=7
sc.cycles.glossy_bounces=4
sc.cycles.diffuse_bounces=2
sc.cycles.sample_clamp_indirect=8
sc.render.use_persistent_data=True
sc.render.resolution_percentage=100
sc.render.image_settings.file_format='PNG'
sc.render.fps=24
sc.view_settings.exposure=-.38
sc.view_settings.view_transform='AgX'
sc.view_settings.look='AgX - Medium High Contrast'
sc.world=bpy.data.worlds.new("Studio")
sc.world.use_nodes=True
bg=sc.world.node_tree.nodes.get("Background")
bg.inputs[0].default_value=(.43,.47,.55,1)
bg.inputs[1].default_value=.45
materials={}
def mat(key,col,m,r,tex=None):
    a=bpy.data.materials.new(key)
    materials[key]=a
    a.use_nodes=True
    t=a.node_tree
    bs=t.nodes.get("Principled BSDF")
    bs.inputs['Base Color'].default_value=(*col,1)
    bs.inputs['Metallic'].default_value=m
    bs.inputs['Roughness'].default_value=r
    if key=='glass':
        bs.inputs['Transmission Weight'].default_value=1
        bs.inputs['IOR'].default_value=1.49
    def node(n,*inputs):
        a=t.nodes.new("ShaderNode"+n)
        for i,j in inputs:
            if isinstance(j,bpy.types.NodeSocket):t.links.new(j,a.inputs[i])
            else:a.inputs[i].default_value=j
        return a
    if tex:
        uv=node('TexCoord').outputs['Object']
        if tex in ['brush','flat','spin','grip','knurl']:
            if tex=='spin':
                v=node('SeparateXYZ',(0,uv))
                x=node('CombineXYZ',(0,v.outputs[0]),(1,v.outputs[2])).outputs[0]
                n=node('TexWave',('Scale',45.),('Vector',x))
                n.wave_type='RINGS'
                n.rings_direction='Z'
                noise=n.outputs[0]
            elif tex in ['grip','knurl']:
                v=node('SeparateXYZ',(0,uv))
                a1=node('Math',(0,v.outputs[0]),(1,v.outputs[2]))
                a1.operation='ARCTAN2'
                waves=[]
                for s in [-1,1]:
                    u=node('Math',(0,a1.outputs[0]),(1,72 if tex=='knurl' else 105))
                    u.operation='MULTIPLY'
                    h=node('Math',(0,v.outputs[1]),(1,s*(40 if tex=='knurl' else 63)))
                    h.operation='MULTIPLY'
                    k=node('Math',(0,u.outputs[0]),(1,h.outputs[0]))
                    sin=node('Math',(0,k.outputs[0]))
                    sin.operation='SINE'
                    waves.append(sin.outputs[0])
                w=node('Math',(0,waves[0]),(1,waves[1]))
                w.operation='MINIMUM'
                noise=w.outputs[0]
            else:
                v=node('VectorMath',(0,uv),(1,(.85,28,3) if tex=='flat' else (.6,.65,38)))
                v.operation='MULTIPLY'
                noise=node('TexNoise',('Vector',v.outputs[0]),('Scale',2.),('Detail',2.)).outputs[0]
        else:noise=node('TexNoise',('Vector',uv),('Scale',55.),('Detail',2.)).outputs[0]
        bump=node('Bump',('Height',noise),('Strength',.65 if tex in ['knurl','grip'] else .23),('Distance',.045 if tex=='knurl' else .015 if tex=='grip' else .0009))
        t.links.new(bump.outputs[0],bs.inputs['Normal'])
        m1=node('MapRange',('Value',noise),('To Min',r-.07),('To Max',r+.07))
        t.links.new(m1.outputs[0],bs.inputs['Roughness'])
        if tex in ['knurl','grip']:
            tint=node('MapRange',('Value',noise),('From Min',-1.),('From Max',1.),('To Min',.08 if tex=='knurl' else .006),('To Max',.69 if tex=='knurl' else .048))
            t.links.new(tint.outputs[0],bs.inputs['Base Color'])
    return a
mat('steel',( .58,.56,.54),.96,.235,'flat')
mat('brushed',(.57,.54,.515),.96,.255,'brush')
mat('dial',(.68,.65,.60),.98,.21,'spin')
mat('chrome',(.73,.72,.70),1,.145)
mat('socket',(.58,.56,.54),.94,.17)
mat('knurl',(.45,.42,.39),.98,.28,'knurl')
mat('graphite',(.049,.048,.056),.76,.32,'grain')
mat('black',(.019,.019,.023),.27,.3)
mat('grip',(.018,.017,.02),.19,.45,'grip')
mat('seal',(.013,.012,.015),.02,.53,'grain')
mat('glass',(.87,.93,1),0,.065)
mat('alloy',(.19,.2,.22),.8,.32)
mat('pump',(.38,.037,.018),.1,.34)
mat('brass',(.5,.26,.09),.8,.29)
mat('ivory',(.69,.65,.58),0,.28)
mat('pcb',(.025,.115,.09),.07,.48)
mods={}
objs={}
for i in range(1,16):
    c=bpy.data.collections.new(f'M{i:02d}')
    sc.collection.children.link(c)
    mods[i]=c
service='service' in argv
with open(cache/('routed.bin' if 'routed' in argv else 'studio-service.bin' if service else 'studio.bin'),'rb') as f:data=pickle.load(f)
for key,m,name,finish,verts,tris in data:
    mesh=bpy.data.meshes.new(key)
    ob=bpy.data.objects.new(key+' '+name,mesh)
    mods[m].objects.link(ob)
    objs[key]=ob
    vmin=Vector([min(p[j] for p in verts) for j in range(3)])
    vmax=Vector([max(p[j] for p in verts) for j in range(3)])
    origin=(vmin+vmax)*.5
    if key=='OD-G10':origin=Vector((0,-90,187))
    ob.location=origin*.1
    unique={}
    index=[]
    for v in verts:
        xyz=tuple(round((p-c)*.1,6) for p,c in zip(v,origin))
        index.append(unique.setdefault(xyz,len(unique)))
    faces=[tuple(index[j] for j in face) for face in tris]
    mesh.from_pydata(list(unique),[],[f for f in faces if len(set(f))==3])
    mesh.validate()
    mesh.update()
    mesh.shade_smooth()
    mesh.set_sharp_from_angle(angle=rad(32))
    if key=='F05-05':finish='socket'
    if key in ['OD-G10','OD-S02']:finish='chrome'
    if finish.startswith('#') and finish not in materials:
        mat(finish,tuple((int(finish[i:i+2],16)/255)**2.2 for i in (1,3,5)),.06,.33)
    mesh.materials.append(materials[finish])
    if key=='F06-20':
        mesh.materials.append(materials['steel'])
        for f in mesh.polygons:
            x,y,z=f.center*10+origin
            if abs(x-50)<9.7 and abs(z-43)<5.65 and (223.51<y<238 or y<218.99):f.material_index=1
    if key=='OD-E01':
        for tint in ['alloy','black','steel','brass']:mesh.materials.append(materials[tint])
        for f in mesh.polygons:
            x,y,z=f.center*10+origin
            if y>181.001:
                f.material_index=1 if 145<z<163 and x<75 else 3 if (x>77 or x<24) else 2

    if key in ['OD-G10','OD-S02']:
        mesh.materials.append(materials['grip' if key=='OD-G10' else 'black'])
        for f in mesh.polygons:
            x,y,z=f.center*10+origin
            if (-159<y<-43 if key=='OD-G10' else 145<z<177):f.material_index=1
    if key=='F05-05' or name=='fluted_key':
        mesh.materials.append(materials['alloy'])
        for f in mesh.polygons:
            x,y,z=f.center*10
            if abs(f.normal.y)<.3 and math.hypot(x,z)<(17.67 if key=='F05-05' else 8.19):f.material_index=1
    if key=='F09-01':
        mesh.materials.append(materials['black'])
        for f in mesh.polygons:
            x,y,z=f.center*10+origin
            if (-73.995<y<-73.875 and ((297<z<305 and -65<x<65) or (223<z<252 and abs(x)<35))):f.material_index=1
del data
bpy.ops.object.camera_add()
cam=bpy.context.object
sc.camera=cam
def look(ob,at):
    ob.rotation_euler=(Vector(at)-ob.location).to_track_quat('-Z','Y').to_euler()
def camera(pos,at,width,ortho=True):
    cam.location=pos
    look(cam,at)
    cam.data.type='ORTHO' if ortho else 'PERSP'
    cam.data.ortho_scale=width
    cam.data.lens=(Vector(pos)-Vector(at)).length*36/width
    cam.data.clip_end=2000
def softbox(n,pos,w,h,power,color):
    d=bpy.data.lights.new(n,'AREA')
    d.shape='RECTANGLE'
    d.size=w
    d.size_y=h
    d.energy=power
    d.color=color
    a=bpy.data.objects.new(n,d)
    sc.collection.objects.link(a)
    a.location=pos
    look(a,(0,6,15))
    return a
lights=[softbox('Silk',(-39,-32,51),18,55,62000,(1,.92,.85)),
        softbox('Strip R',(34,-23,26),9,52,45000,(.89,.93,1)),
        softbox('Overhead',(0,18,65),35,22,52000,(1,.95,.91)),
        softbox('Rim',(-18,47,34),24,30,58000,(.83,.89,1)),
        softbox('Strip L',(-43,16,23),6,42,22000,(1,1,1)),
        softbox('Front',(5,-47,12),8,39,17000,(1,.89,.8))]
bpy.ops.mesh.primitive_plane_add(size=2000,location=(0,0,-.01))
ground=bpy.context.object
ground.name='Studio floor'
ground.data.materials.append(mat('ash',(.12,.106,.105),.08,.42))
mat('chalk',(.73,.7,.65),0,.43)
mat('coal',(.018,.019,.023),.18,.35)
home={k:o.location.copy() for k,o in objs.items()}
def still(name,eye,at,span,style='ash',res=(1440,1200),samples=12,perspective=False):
    ground.data.materials[0]=materials[style]
    camera(eye,at,span,not perspective)
    sc.cycles.samples=min(10,samples) if 'quick' in argv else samples
    sc.render.resolution_x,sc.render.resolution_y=res
    sc.render.filepath=str(root/'media/renders'/(name+'.png'))
    bpy.ops.render.render(write_still=True)
hero=((-64,-108,61),(0,6.4,15.4),52)
if 'test' in argv:
    still('proof',*hero,res=(1080,900),samples=12)
    still('proof2',(64,102,45),(0,9,15),53,res=(900,750),samples=10)
if 'detail' in argv:
    still('controls',(15,-66,36),(0,-8.5,26.45),17,'coal',(1800,1080),24)
    still('inlet',(26,68,17),(5,23.5,4.7),11,'ash',(1440,960),22)
    still('frame',(-64,-17,35),(-10.5,4,23),26,'coal',(1440,1120),20)
    still('portafilter',(-32,-46,12),(-.5,-6,18.8),26,'ash',(1440,1080),20)
if 'labels' in argv:
    still('controls',(15,-66,36),(0,-8.5,26.45),17,'coal',(1600,960),18)
    still('front',(0,-105,22),(0,4,15.7),39,'chalk',(1320,1320),12)
    still('rear',(68,113,48),(0,8,15.4),52,'ash',(1600,1320),18)
    still('hero',*hero,'ash',(2160,1800),21)

def module(k):return int(objs[k].users_collection[0].name[1:])
def offset(k):
    m=module(k)
    if m>10:return Vector((0,0,0))
    x,y,z=home[k]
    v={1:(0,0,0),2:(0,-10,0),3:(-8,9,7),4:(0,18,14),5:(14,-9,4),
       6:(20,9,9),7:(0,-26,7),8:(0,-15,0),9:(0,0,14),10:(0,0,0)}[m]
    if m==1 and abs(x)>9:v=(math.copysign(18,x),0,0)
    if k in ['F09-04','F09-05']:v=(math.copysign(10,x),0,0)
    if k in ['F09-01','F09-02','F09-03']:v=(0,-16,7)
    if m==9 and y>16:v=(10,17,3)
    if k in ('F09-06','F09-20','F09-21','F09-22','F09-23'):v=(0,1,23)
    if m==6 and y<5:v=(0,0,11)
    if k=='OD-G10':v=(0,-19,-5)
    return Vector(v)
def reset():
    for k,o in objs.items():
        o.hide_render=False
        o.location=home[k]
        o.rotation_euler=(0,0,0)
if 'routed' in argv:
    sc.render.threads_mode="FIXED"
    sc.render.threads=10
    camera(*hero)
    sc.render.resolution_x=1800
    sc.render.resolution_y=1500
    sc.cycles.samples=16
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(root/'media/blender/Routed.blend'),compress=True)
if 'hooks' in argv:
    sc.render.threads_mode='FIXED'
    sc.render.threads=6
    for k,o in objs.items():o.hide_render=k not in ('R09-10','F09-11','F09-13','F09-44','F09-45')
    still('hooks',(42,-48,10),(5,23.4,16.4),19,'coal',(1120,1420),13)
    still('toe',(40,-23,4),(7.25,23.2,9.65),4.4,'ash',(1280,920),12)
    reset()
if 'connector' in argv:
    still('inlet',(26,68,17),(5,23.5,4.7),11,'ash',(1440,960),18)
    still('rear',(68,113,48),(0,8,15.4),52,'ash',(1600,1320),16)
    for k,o in objs.items():o.hide_render=module(k) not in (13,14,15) and k not in ('OD-E01','OD-E02','F06-20','OD-H01','OD-H24','OD-H11')
    still('looms',(91,69,48),(0,9,16.5),46,'chalk',(1560,1240),10)
    reset()
    for k in ['R09-42','R09-43']:objs[k].location.y+=8
    for k in ['F09-44','F09-45','R09-10','F09-11','F09-13']:
        pivot=Vector((0,23.5,9.6))
        q=Quaternion((1,0,0),rad(-12))
        objs[k].rotation_euler=q.to_euler()
        objs[k].location=pivot+q@(home[k]-pivot)+Vector((0,5,1))
    still('hatch',(58,78,31),(4,24,16),31,'ash')
    reset()
if 'plumbing' in argv:
    for k,o in objs.items():
        o.hide_render=module(k) not in (3,5,11,12,13,14,15) and k not in ('OD-E01','OD-E02','OD-W03','OD-G01','F06-20')
    still('routing',(-67,-103,63),(0,7,16.6),49,'chalk',(1600,1300),10)
    for k,o in objs.items():o.hide_render=module(k) not in (3,11,12) and k not in ('OD-S01','OD-S02','OD-W03','OD-G01')
    still('hoses',(57,-109,51),(0,9,16),45,'chalk',(1520,1240),10)
    for k,o in objs.items():o.hide_render=module(k) not in (13,14,15) and k not in ('OD-E01','OD-E02','F06-20','OD-H01','OD-H24','OD-H11')
    still('looms',(91,69,48),(0,9,16.5),46,'chalk',(1560,1240),10)
    for k,o in objs.items():o.hide_render=module(k)!=6 or k in ['F06-02','F06-20','F06-21','F06-22','F06-23','F06-24']
    still('power',(5,99,22),(5,18,15.4),21,'ash',(1440,1200),12)
    reset()
if 'renew' in argv:
    sc.render.threads_mode="FIXED"
    sc.render.threads=12
    still('left',(-150,5,16),(0,4,16),49,'chalk',samples=8)
    still('lower',(-85,-14,22),(-10,9.9,8.7),19,'ash',(1400,960),12)
    still('right',(150,5,16),(0,4,16),49,'chalk',samples=8)
    still('hero',*hero,'ash',(2160,1800),17)
    for k,o in objs.items():
        o.hide_render=module(k)!=6 or k in ['F06-02','F06-20','F06-21','F06-22','F06-23','F06-24']
    still('power',(23,99,33),(5,18,15.4),25,'ash',(1440,1200),13)
    for k,o in objs.items():
        o.hide_render=module(k)!=3
    still('wet',(-39,-87,48),(0,12,13),34,'ash',(1440,1300),14)
    still('pump',(42,-68,47),(0,12,6.6),21,'ash',(1440,900),12)
    for k,o in objs.items():
        o.hide_render=not (k in ('OD-E02','F01-10') or (k.startswith('F06-') and int(k[-2:]) in [7,8,11,12,*range(44,53)]) or module(k) in [5,7] and k!='OD-S02')
    still('switches',(-27,75,48),(0,-4,27),23,'ash',(1440,900),13)
    for k,o in objs.items():
        o.hide_render=k not in ['F09-09','F09-11','F09-13','F09-44','F09-45','F09-25','F09-27'] and not k.startswith('R09-')
    still('rivets',(33,-48,37),(5,23,24),16.2,'ash',(1500,1020),16)
    reset()
if 'verify' in argv:
    still('brand',(0,-62,23.82),(0,-7.4,23.82),6.9,'ash',(1480,780),14)
if 'portfolio' in argv:
    sc.render.threads_mode='FIXED'
    sc.render.threads=9
    still('dark',(72,-106,53),(0,6,15),52,'coal',samples=16)
    still('left',(-150,5,16),(0,4,16),49,'chalk')
    still('right',(150,5,16),(0,4,16),49,'chalk')
    still('top',(0,3.5,160),(0,3.5,0),49,'chalk',(1400,1400),12)
    still('perspective',(37,-85,37),(0,4,15),55,'chalk',perspective=True)
    still('rear',(68,113,48),(0,8,15.4),52,'ash',(1600,1320),16)
    still('port_view',(-94,-36,35),(0,4,16),58,'ash',perspective=True)
    still('starboard_view',(94,45,35),(0,4,16),58,'ash',perspective=True)
    for k,o in objs.items():
        if module(k) in (4,8,9) or k=='F01-01' or k in ('F06-01','F06-02'):o.hide_render=True
    still('inside',(-72,43,51),(0,6,15),51,'chalk',samples=16)
    reset()
    for k,o in objs.items():
        if module(k) not in (1,10):o.hide_render=True
    still('structure',(-72,-96,56),(0,7,15),52,'chalk')
    reset()
    for k,o in objs.items():
        o.location=home[k]+offset(k)
    still('exploded',(-78,-116,60),(0,6,25),102,'chalk',(2060,1620),18)
    reset()
    for k in (['R09-42','R09-43'] if service else ['F09-42','F09-43']):objs[k].location.y+=8
    for k in ['F09-44','F09-45','R09-10' if service else 'F09-10','F09-11','F09-13']:
        pivot=Vector((0,23.5,9.6))
        q=Quaternion((1,0,0),rad(-12))
        objs[k].rotation_euler=q.to_euler()
        objs[k].location=pivot+q@(home[k]-pivot)+Vector((0,5,1))
    still('hatch',(58,78,31),(4,24,16),31,'ash')
    reset()
    # Context only. The machine has no added components.
    stone=mat('lava',(.09,.083,.079),.12,.38,'grain')
    oak=mat('walnut',(.18,.081,.042),.05,.38,'brush')
    def setbox(n,centre,size,material):
        bpy.ops.mesh.primitive_cube_add(size=1,location=centre)
        o=bpy.context.object
        o.name=n
        o.dimensions=size
        o.data.materials.append(material)
        return o
    ground.hide_render=True
    setbox('Counter / set',(0,0,-2),(240,120,4),stone)
    for i in range(-21,22):
        setbox('Oak slats / set',(i*5,48,42),(4.8,4,90),oak)
    for i in range(-2,3):
        setbox('Tile / set',(i*40,44,8),(39.88,2,16),stone)
    cam.data.dof.use_dof=True
    camera((-42,-68,36),(0,7,15),64,False)
    cam.data.dof.focus_distance=(cam.location-Vector((0,-5,22))).length
    cam.data.dof.aperture_fstop=5.6
    still('counter',(-42,-68,36),(0,7,15),64,'coal',(1920,1280),24,True)

if 'movie' in argv:
    # Illustration only. Each group keeps its original dimensions during exploded assembly.
    sc.render.fps=24
    sc.frame_start=1
    sc.frame_end=240
    sc.render.resolution_x=1280
    sc.render.resolution_y=720
    sc.cycles.samples=2 if service else 3
    sc.render.threads_mode="FIXED"
    sc.render.threads=16
    sc.cycles.max_bounces=5
    sc.render.image_settings.file_format='PNG'
    sc.render.image_settings.compression=8
    sc.render.filepath=str(cache/'film'/'film_')
    (cache/'film').mkdir(exist_ok=True)
    ground.data.materials[0]=materials['coal']
    def shot(frame,pos,at,width):
        camera(pos,at,width)
        for prop in ['location','rotation_euler']:cam.keyframe_insert(prop,frame=frame)
        cam.data.keyframe_insert('ortho_scale',frame=frame)
    def tag(frame,label):
        sc.timeline_markers.new(label,frame=frame)
    tag(1,"Eli Belinde")
    shot(1,(-75,-96,50),(0,5,15),79)
    shot(36,(-52,-106,45),(0,5,15),74)
    tag(37,"01    Frame")
    shot(37,(-74,-108,58),(0,7,15),88)
    shot(68,(-81,-96,56),(0,7,15),76)
    tag(69,"02    Donor systems")
    shot(69,(-86,48,57),(0,7,16),89)
    shot(101,(-86,28,52),(0,7,16),78)
    tag(102,"03    Enclosure")
    shot(102,(-85,-117,63),(0,7,22),114)
    shot(154,(-56,-116,58),(0,6,15),79)
    tag(155,"04    Machining")
    shot(155,(29,-65,34),(0,-8,27.4),21)
    shot(184,(10,-65,32),(0,-8,26.5),20)
    tag(185,"05    Signature")
    shot(185,(-5,-68,24),(0,-7,23.8),7.1)
    shot(205,(2,-65,26),(0,-7,23.8),8.4)
    tag(206,"06    Eli Belinde")
    shot(206,(-35,-102,46),(0,5,15),72)
    shot(240,(-66,-108,61),(0,6,15),80)
    for k,o in objs.items():
        m=module(k)
        # Cut from the hero to the bare base. Group insertions are presentation moves.
        start,end={10:(37,38),1:(37,65),2:(78,101),3:(69,91),4:(109,137),5:(86,101),
                   6:(79,101),7:(124,150),8:(120,149),9:(102,148)}[m]
        shift=offset(k)
        if m==1 and k=='F01-10':shift=Vector((0,0,9))
        for f,delta,hide in [(1,0,False),(36,0,False),(37,1,start>37),(start,1,False),(end,0,False),(240,0,False)]:
            o.location=home[k]+shift*delta
            o.hide_render=hide
            o.hide_viewport=hide
            for prop in ('location','hide_render','hide_viewport'):o.keyframe_insert(prop,frame=f)
    sc.frame_set(240)
    sc.render.filepath="//../animation/frames/film_"
    bpy.context.preferences.filepaths.save_version=0
    print("Device",sc.cycles.device,flush=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(root/'media/blender/Eli_Belinde.blend'),compress=True)
    dest=cache/('service-film' if service else 'film11')
    dest.mkdir(exist_ok=True)
    sc.render.filepath=str(dest/'film_')
    sc.render.use_overwrite=False
    sc.cycles.use_adaptive_sampling=False
    if 'scene_only' not in argv:bpy.ops.render.render(animation=True)

if 'signature' in argv:
    sc.render.threads_mode='FIXED'
    sc.render.threads=9
    still('controls',(13,-68,36),(0,-8.5,26.6),17,'coal',(1600,960),14)
    still('hero',*hero,'ash',(2160,1800),20)
    still('front',(0,-105,16),(0,4,16),39,'chalk',(1440,1440),14)
    still('brand',(0,-62,23.82),(0,-7.4,23.82),6.9,'ash',(1480,780),16)
