# Use the Sedef studio material library and light rig. Four subsystem inspection views.
import sys
from pathlib import Path
parent=Path(__file__).resolve().parent.parent
code=(parent/'studio.py').read_text('utf8')
exec(code[:code.index('for path in sorted')])
teal=mat('Hydraulic locating hardware',(.055,.24,.235),.29,.55)
case=mat('Control carrier',(.18,.22,.255),.33,.23)
al=mat('Clear anodized',(.47,.54,.62),.31,.72)
gold=mat('Fasteners',(.66,.34,.095),.26,.81)
pump=mat('Coil',(.40,.078,.025),.41,.15)
ref.update({'OD-E01':board,'OD-H11':al,'OD-H22':graph,'OD-H01':pump,'OD-H24':ivory})
def material(k):
    if k in ref:return ref[k]
    n=k[:3]
    if n in ('T07','T08','S19'):return rubber
    if n in ('S11','S12','S13'):return al
    if n=='S05':return satin
    if n in ('E01','E03'):return case
    if n in ('T01','V06','V01','T06','T09','V11','V12'):return teal
    if k[0]=='S':return (finish+[ivory,graph])[int(k[1:3])-1]
    if k[0]=='E':
        if n in ('E05',):return board
        if n in ('E08','E09','E10','E11','E12'):return graph
    return gold
exec(code[code.index('for path in sorted'):code.index('def stroke(')].replace("ref.get(name) or finish[int(name[1:3])-1]","material(name)"))
exec(code[code.index('def aim('):code.index('camera.data.dof.use_dof=True')])
camera.data.type='ORTHO'
sc.render.image_settings.color_mode='RGBA'
sc.render.film_transparent=True
sc.render.resolution_x=sc.render.resolution_y=1750
sc.cycles.samples=24
sc.cycles.use_adaptive_sampling=True
sc.view_settings.exposure=-.1
assert len(obj)==145
def shot(tag,pred,view):
    objects=[]
    for k,o in obj.items():
        o.hide_render=not pred(k)
        if not o.hide_render:objects.append(o)
    vec=Vector(view).normalized()
    camera.location=vec*10
    aim(camera,(0,0,0))
    rot=camera.rotation_euler.to_matrix()
    bpy.context.view_layer.update()
    coords=[rot.transposed() @ (o.matrix_world @ v.co) for o in objects for v in o.data.vertices]
    lo=Vector(tuple(min(v[i] for v in coords) for i in range(3)))
    hi=Vector(tuple(max(v[i] for v in coords) for i in range(3)))
    point=rot @((lo+hi)/2)
    camera.location=point+vec*10
    aim(camera,point)
    camera.data.ortho_scale=max((hi-lo)[:2])*1.11
    sc.render.filepath=str(root/(tag+'.png'))
    bpy.ops.render.render(write_still=True)
def keep(k):
    return k[:3] not in ['S01','S02','S03','S06','S07','S08','S09','S10','S20','S21','E03','E04','M01','F01','F02','F03','S14','S15','S16','S17','S18'] and k!='OD-G10'
shot('Frame',keep,(5,-7,3.7))
shot('Hydraulics',lambda k:k[0] in ('V','T') or k.startswith(('OD-H','F10','F11')),(4,-7,3.4))
shot('Electronics',lambda k:k[:3] in ('E01','E02','F08') or k=='OD-E01',(-4,8,3.8))
shot('Bridge',lambda k:k[:3] in ('S11','S12','S13','F06','F07','F09','M03','E05','E06','E07','E08','E09','E10') or k in ('OD-G01','OD-G04'),(-5,-6,6))
shot('Meter',lambda k:k[0]=='V' or k in ('OD-H22','OD-H24'),(5,-7,5.4))
shot('Pump',lambda k:k.startswith(('T06','T07','T08','T09','T10','T11','F11','OD-H01')),(5,-8,4.5))
