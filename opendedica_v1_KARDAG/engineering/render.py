"""Render only the KARDAG STEP tessellation. Blender 5.3 in background."""
from pathlib import Path
import bpy,sys,math,base64,json,numpy as np
from mathutils import Vector
root=Path(__file__).resolve().parents[1]
view=root/'assembly/viewer-data.js'
parts=json.loads(view.read_text(encoding='utf-8-sig').split('=',1)[1].strip().rstrip(';'))
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
s.render.engine='CYCLES'
s.cycles.samples=10
s.cycles.max_bounces=5
s.cycles.use_denoising=True
s.render.resolution_percentage=100
s.render.resolution_x,s.render.resolution_y=1440,1080
s.render.image_settings.file_format='PNG'
s.render.image_settings.color_mode='RGB'
s.world=bpy.data.worlds.new('Day')
s.world.use_nodes=True
bg=s.world.node_tree.nodes.get('Background')
bg.inputs[0].default_value=(.73,.81,.93,1)
bg.inputs[1].default_value=.42
s.view_settings.look='AgX - Medium High Contrast'
def material(name,c,m=0,tr=0):
    a=bpy.data.materials.new(name)
    a.use_nodes=True
    b=a.node_tree.nodes.get('Principled BSDF')
    for key,val in [('Base Color',(*c,1)),('Metallic',m),('Roughness',.33),('Transmission Weight',tr)]:b.inputs[key].default_value=val
    return a
white=material('Snow',(.94,.95,.94))
silver=material('Satin',(.6,.65,.7),.8)
clear=material('Clear',(.74,.88,.94),0,.62)
ice=material('Technical polymer',(.37,.5,.56))
floor=material('Ground',(.42,.47,.52))
dark=material('Loom and buttons',(.13,.2,.24))
for p in parts:
    key=p['code']
    xyz=np.frombuffer(base64.b64decode(p['v']),dtype='<i2').reshape((-1,3))*.01+p['center']
    xyz=xyz[:,[0,2,1]]*[1,-1,1]
    faces=np.frombuffer(base64.b64decode(p['t']),dtype='<u4').reshape((-1,3))
    data=bpy.data.meshes.new(p['id'])
    data.from_pydata(xyz.tolist(),[],faces.tolist())
    data.update()
    o=bpy.data.objects.new(p['id'],data)
    s.collection.objects.link(o)
    mat=clear if key=='TC-W02' else silver if key.startswith(('OD-H','OD-G','TC-F22','TC-C23')) else dark if key.startswith('OD-E') else ice if key.startswith(('OD-C','TC-W0')) and key!='OD-C01' else white
    data.materials.append(mat)
    if key=='OD-G10':
        data.materials.append(white)
        for face in data.polygons:
            if face.center.y < -87:face.material_index=1
bpy.ops.mesh.primitive_plane_add(size=60000,location=(0,0,-33.07))
bpy.context.object.data.materials.append(floor)
def aim(o,target):
    o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
for x,y,z,w,energy in [(-410,-390,600,470,675),(420,-315,310,340,240),(70,490,530,385,510),(-300,85,210,240,95)]:
    bpy.ops.object.light_add(type='AREA',location=(x,y,z))
    light=bpy.context.object
    light.data.energy=energy*10000
    light.data.shape='DISK'
    light.data.size=w
    aim(light,(0,60,94))
bpy.ops.object.camera_add()
s.camera=cam=bpy.context.object
cam.data.clip_end=60000
cam.data.lens=74
for view in sys.argv[sys.argv.index('--')+1:]:
    cam.location=(560,-1080,402) if view=='cad' else (-670,-1150,653)
    aim(cam,(3,65,99) if view=='cad' else (-10,52,90))
    if view=='hero':
        cam.location=(-553,-1112,362)
        aim(cam,(-7,58,104))
        s.cycles.samples=16
    if view=='inside':
        for o in s.objects:
            if o.name[:6] in ('TC-C12','TC-C17','TC-C19','TC-C31','TC-C32','TC-C28','TC-F17','TC-C33','OD-G10','TC-C11','TC-F21','TC-C14'):o.hide_render=True
            if o.name[:6]=='TC-W19':o.location.y=-142
    s.render.filepath=str(root/'delivery'/(view+'.png'))
    bpy.ops.render.render(write_still=True)
