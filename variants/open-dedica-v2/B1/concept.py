"""B1 / r06. Run in Blender 5.3 with --background --threads 3 --python concept.py.
Dry form study. X right, P back from the leading edge, H up from the counter.
"""
from math import pi, sin, cos, radians, sqrt
from pathlib import Path
import sys
import json

OUT = Path(__file__).resolve().parent
W, D, R, H = 42, 160, 16, 190
AREA = W * D - (4 - pi) * R ** 2


def filled(z):
    return (AREA * z - 2 * pi * 11 ** 2 * min(z, 22)) / 1000


def capacity_report():
    values = dict(area_mm2=AREA, gross_ml=AREA * H / 1000, net_ml=filled(H),
                  max_ml=filled(H-12), min8_ml=filled(8), min12_ml=filled(12),
                  over8_ml=filled(H-12) - filled(8), over12_ml=filled(H-12) - filled(12),
                  stress_ml=filled(H-18)-filled(16))
    assert values["over12_ml"] > 1000 and values["stress_ml"] > 1000


    return {k: round(v, 4) for k, v in values.items()}


water_results = capacity_report()
if '--water' in sys.argv:
    print(json.dumps(water_results, indent=2))
    sys.exit(0)

import bpy as b
from mathutils import Vector

b.ops.wm.read_factory_settings(use_empty=True)
s = b.context.scene
s.name = 'B1 | r06 | Form study'
s.unit_settings.system = 'METRIC'
s.unit_settings.scale_length = .001
s.unit_settings.length_unit = 'MILLIMETERS'
s.render.engine = 'CYCLES'
s.render.threads_mode = 'FIXED'
s.render.threads = 3
s.cycles.device = 'CPU'
s.cycles.samples = 36
s.cycles.use_denoising = True
s.cycles.max_bounces = 9
s.cycles.transmission_bounces = 7
s.cycles.transparent_max_bounces = 10
s.render.resolution_x = s.render.resolution_y = 1080
s.render.resolution_percentage = 100
s.render.film_transparent = True
s.render.use_stamp_filename = False
s.render.image_settings.file_format = 'PNG'
s.render.image_settings.color_mode = 'RGBA'
s.view_settings.view_transform = 'AgX'
s.view_settings.look = 'AgX - Medium High Contrast'
s.view_settings.exposure = -.47
world = b.data.worlds.new('Diffuse studio')
s.world = world
world.use_nodes = True
bg = world.node_tree.nodes['Background']
bg.inputs[0].default_value = (.72,.75,.76,1)
bg.inputs[1].default_value = .57
s['scope'] = 'Dry visual study. No released part or assembly.'
s['body_limit_mm'] = [188,356,280]
s['group_x_p_mm'] = [0,74]


def section(name):
    global part
    part = b.data.collections.new(name)
    s.collection.children.link(part)


def material(name, rgb, metal=0, rough=.31, transmit=0, coat=0, skip=0, ior=1.47):
    m = b.data.materials.new(name)
    m.use_nodes = True
    colour = tuple((int(rgb[i:i+2],16)/255)**2.2 for i in (0,2,4)) + (1,)
    m.diffuse_color = colour
    t = m.node_tree
    sh = t.nodes['Principled BSDF']
    for k,v in [('Base Color',colour), ('Metallic',metal), ('Roughness',rough),
                ('Transmission Weight',transmit), ('Coat Weight',coat), ('IOR',ior)]:
        sh.inputs[k].default_value = v
    if skip:
        mix = t.nodes.new('ShaderNodeMixShader')
        mix.inputs[0].default_value = skip
        clean = t.nodes.new('ShaderNodeBsdfTransparent')
        t.links.new(sh.outputs[0],mix.inputs[1])
        t.links.new(clean.outputs[0],mix.inputs[2])
        t.links.new(mix.outputs[0],t.nodes['Material Output'].inputs[0])
    return m


pine = material('01 / Pine enamel', '15473c', .30,.295,coat=.18)
fern = material('02 / Pine shadow', '11322c', .23,.31,coat=.12)
ink = material('03 / Forest black', '101e1d', .18,.32)
steel = material('04 / Brushed stainless', 'c9cecd',.91,.26)
chrome = material('05 / Bright steel edge', 'e4e6e3',.98,.14)
satin = material('06 / Warm satin nickel', 'c8b28e',.82,.265)
bronze = material('07 / Champagne edge', 'bda17c',.84,.225)
soft = material('08 / Soft grip', '252724',.06,.43)
dark = material('09 / Reveal', '0b0f10',.04,.37)
glass = material('10 / Clear liner', 'c2e0df',.045,.115,.89,.23,0)
wet = material('10b / Liner below indicative fill', '699c9e',.04,.116,.79,.18,0)
water = material('11 / Indicative water', '699a9c',.045,.126,.53,.17,0,1.333)
gauge = material('12 / Level and keys', 'fff2cf',.10,.32)
accent = material('13 / Float', 'a55f39',.15,.32)
shadow = material('14 / Grate openings', '060b0a',.16,.4)


def finish(obj, mat, edge=0, weighted=True):
    if mat:
        obj.data.materials.append(mat)
    for f in obj.data.polygons:
        f.use_smooth = True
    if edge:
        d = obj.modifiers.new('Rolled edge', 'BEVEL')
        d.width = edge
        d.segments = 6
        d.limit_method = 'ANGLE'
        d.angle_limit = .48
        d.harden_normals = True
    if weighted:
        d = obj.modifiers.new('Surface normals','WEIGHTED_NORMAL')
        d.keep_sharp = True
    return obj


def mesh(name, verts, faces, mat, edge=0, weighted=True):
    geo = b.data.meshes.new(name)
    geo.from_pydata(verts, [], faces)
    geo.update()
    obj = b.data.objects.new(name, geo)
    part.objects.link(obj)
    return finish(obj,mat,edge,weighted)


def loft(name,rings,mat,edge=0):
    n = len(rings[0])
    assert all(len(r)==n for r in rings)
    k = n*(len(rings)-1)
    faces = [tuple(reversed(range(n))), tuple(range(k,k+n))]
    faces += [(j+i,j+(i+1)%n,j+n+(i+1)%n,j+n+i) for j in range(0,k,n) for i in range(n)]
    return mesh(name,[v for row in rings for v in row],faces,mat,edge)


def slab(name,shape,a,z,mat,edge=0):
    return loft(name,[[(x,p,h) for x,p in shape] for h in (a,z)],mat,edge)


def arc(x,p,r,lo,hi,n):
    return [(x+r*cos(t), p+r*sin(t)) for t in
            [radians(lo+(hi-lo)*i/n) for i in range(n+1)]]


def rect(x,p,w,d,r):
    r=min(r,w/2-.01,d/2-.01)
    return [q for j,(u,v) in enumerate([(1,1),(-1,1),(-1,-1),(1,-1)])
            for q in arc(x+u*(w/2-r),p+v*(d/2-r),r,j*90,j*90+90,16)]


def box(name,x,p,w,d,lo,hi,r,mat,edge=1):
    return slab(name,rect(x,p,w,d,r),lo,hi,mat,edge)


def cyl(name,x,p,lo,hi,r,mat,edge=.5):
    obj = slab(name,arc(x,p,r,0,360,96)[:-1],lo,hi,mat,edge)
    return obj


def line(name,a,c,r,mat,edge=.2,r2=None):
    vec=Vector(c)-Vector(a)
    obj=loft(name,[[(x,p,h) for x,p in arc(0,0,rad,0,360,64)[:-1]]
                   for rad,h in [(r,-vec.length/2),(r2 or r,vec.length/2)]],mat,edge)
    obj.location=(Vector(a)+Vector(c))*.5
    obj.rotation_euler=vec.to_track_quat('Z','Y').to_euler()
    return obj


def wire(name,points,r,mat,curved=False,cyclic=False):
    cu=b.data.curves.new(name,'CURVE')
    cu.dimensions='3D'
    cu.resolution_u=14
    cu.bevel_depth=r
    cu.bevel_resolution=4
    cu.use_fill_caps=True
    if curved:
        sp=cu.splines.new('BEZIER')
        sp.bezier_points.add(len(points)-1)
        for q,co in zip(sp.bezier_points,points):
            q.co=co
            q.handle_left_type=q.handle_right_type='AUTO'
    else:
        sp=cu.splines.new('POLY')
        sp.points.add(len(points)-1)
        for q,co in zip(sp.points,points):
            q.co=(*co,1)
    sp.use_cyclic_u=cyclic
    obj=b.data.objects.new(name,cu)
    part.objects.link(obj)
    obj.data.materials.append(mat)
    return obj


def cubic(a,b,c,d,n=24):
    return [tuple((1-t)**3*A + 3*t*(1-t)**2*B + 3*t*t*(1-t)*C + t**3*D
                  for A,B,C,D in zip(a,b,c,d)) for t in [i/n for i in range(1,n+1)]]


def scaled(poly,sx,sp,x0=0,p0=178):
    return [(x0+(x-x0)*sx,p0+(p-p0)*sp) for x,p in poly]


# Round leading edge merging into the tapered side rails.
section('01 | Footprint and spine')
foot = arc(0,82,82,180,360,72)
foot += cubic(foot[-1],(82,130),(94,145),(94,191))
foot += [(94,303)] + arc(41,303,53,0,90,24)[1:]
foot += [(-64,356)] + arc(-64,326,30,90,180,20)[1:]
foot += [(-94,191)] + cubic((-94,191),(-94,145),(-82,130),(-82,82))[:-1]
slab('Inset undertray',scaled(foot,.93,.963),4.5,13,ink,2.4)
slab('Fine metal return',scaled(foot,.976,.986),8,11.5,steel,1)
slab('Swept plinth',foot,10,22,fern,3)
for sign in (-1,1):
    for p in (62,297):
        cyl('Foot',sign*53,p,0,7,13,soft,1.6)

# The straight left boundary stays right of the tank on the removal path.
box('Vertical core shadow',26,246,130,208,18,78,39,fern,5)
box('Core waist',26,246,131,209,66,70,39.5,ink,1.1)
box('Rolled shoulder',26,246,132,210,69,213,40,pine,6)
box('Undercut at return',26,246,128,207,206,218,39,fern,3)
box('Wet dock',-68,252,51,169,20,48.8,20.5,fern,3.1)
box('Floating cassette rest',-68,252,48,166,47,50,19,ink,.75)

section('02 | Monolithic canopy')
roof = arc(0,74,58,180,360,72)
roof += cubic(roof[-1],(58,129),(92,132),(92,193),36)
roof += [(92,311)] + arc(52,311,40,0,90,28)[1:]
roof += [(0,351)] + arc(0,311,40,90,180,28)[1:]
roof += [(-40,166)] + cubic((-40,166),(-40,136),(-58,118),(-58,74),36)[:-1]
slab('Deep drawn undercut',scaled(roof,.974,.988,0,154),203.5,213,ink,3.4)
slab('Rolled pine canopy',roof,208,274.8,pine,7.9)
slab('Inset removable crown',scaled(roof,.908,.957,0,154),273.3,275.2,fern,.7)
slab('Ceramic satin crown',scaled(roof,.895,.949,0,154),274.5,276.6,pine,.88)
cyl('Nose undercut',0,74,198,209,56.3,ink,2)
cyl('Champagne lower edge',0,74,199.4,201.3,56.5,bronze,.38)
cyl('Bright collar',0,74,193,199.4,55.7,steel,1.8)

section('03 | Top keys')
for j in (-1,0,1):
    x,p = j*26.5,74 if j else 69.2
    top = 279.12 if j else 279.74
    cyl('Control seal',x,p,276.1,277.2,9.7,ink,.38)
    cyl('Key rim',x,p,277,top-.6,8.97,satin if j==0 else steel,.27)
    cyl('Pine key',x,p,top-1,top,7.58,fern,.43)
    if j<1:
        for k in ([0] if j else [-2.7,2.7]):
            size = .72 if j else .49
            wire('Cup',[(x+k+u*size,p+v*size,top+.025)
                        for u,v in [(-4,3),(-3,-2),(-1,-3),(2,-3),(3,-2),(4,3),(-4,3)]],.19,gauge)
            line('Saucer',(x+k-4*size,p-5*size,top+.025),(x+k+4*size,p-5*size,top+.025),.19,gauge,.06)
    else:
        for k in (-2.4,0,2.4):
            wire('Steam',[(x+k+u,p+v,top+.02) for u,v in [(-.38,-3),(.38,-1),(-.38,1),(.38,3)]],.22,gauge,True)

section('04 | Side cassette')
# Outer flutes are relieved into the wall. The inner surface stays smooth.
outer=arc(-63,316,20,0,90,24)+arc(-73,316,20,90,180,24)
for step in range(1,512):
    p=316-step/4
    cut=0
    for start in (192,267):
        if start < p < start+45:
            cut=1.32*sin(pi*(p-start)/5)**2
    outer.append((-93+cut,p))
outer+=arc(-73,188,20,180,270,24)+arc(-63,188,20,270,360,24)
# Keep the gauge smooth between the two bands. Bottom, top return and inner
# wall use matching loop counts for an open vessel with a continuous floor.
inside=arc(-63,316,16,0,90,24)+arc(-73,316,16,90,180,24)
inside += [(-89,316-i/4) for i in range(1,512)]
inside += arc(-73,188,16,180,270,24)+arc(-63,188,16,270,360,24)
assert len(outer)==len(inside)
rings = [[(x,p,z) for x,p in ring] for ring,z in
         [(outer,50),(outer,181.2),(outer,246),(inside,246),(inside,56)]]
vessel=loft('Clear fluted shell and smooth cavity',rings,glass)
vessel.data.materials.append(wet)
for f in vessel.data.polygons[2:2+len(outer)]:
    f.material_index=1
for f in vessel.data.polygons[:2]:
    f.use_smooth=False
box('Indicative fill',-68,252,W-.4,D-.4,56.35,181.2,R-.2,water,.4)
wire('Meniscus',[(x,p,181.23) for x,p in outer],.24,glass,cyclic=True)
for i in range(11):
    z=64+i*17
    length=16 if i in [0,10] else 10 if i%2==0 else 5
    line('Level tick',(-93.09,252-length/2,z),(-93.09,252+length/2,z),.46,gauge,.17)
for z in (64,234):
    wire('Minimum or maximum', [(-93.15,p,h) for p,h in arc(239,z,1.48,0,360,36)[:-1]],.39,gauge,cyclic=True)
box('Lower seal',-68,252,50.2,168.2,245.1,247,20.1,ink,.6)
box('Lid return',-68,252,50.3,168.3,246.5,248.4,20.15,satin,.62)
box('Lift-off lid',-68,252,50,168,248,254,20,pine,2.15)
box('Bail recess',-68,252,36,123,253.83,254.14,15.8,ink,.10)
box('Finger pocket',-67,252,21,77,254.08,254.18,10.4,soft,.04)
for p in (201,303):
    line('Bail pivot',(-60.5,p-2,254.1),(-60.5,p+2,254.1),3.19,bronze,.5)
handle=[(-60,p) for p in [201]] + arc(-73,211,10,270,180,14)
handle+=arc(-73,293,10,180,90,14)+[(-60,303)]
wire('Folding bail',[(x,p,254.35) for x,p in handle],1.78,satin)
line('Bail soft sleeve',(-83,228,254.35),(-83,276,254.35),2.38,fern,.9)

section('05 | Group and handle')
for z,h,r,mat in [(189,5,48,dark),(184,6,45,chrome),(181,5,39,ink),
                  (164,19,32.5,steel),(161,4,28.6,chrome),(158,4,24,steel)]:
    cyl('Group ring',0,74,z,z+h,r,mat,min(h*.24,1.6))
for j in (-1,1):
    line('Double outlet',(0,74,160),(j*14,74,155.4),5.65,steel,.9)
    cyl('Outlet',j*14,74,150.295552,157,5.35,chrome,.7)
    cyl('Outlet bore',j*14,74,150.295552,150.55,3.83,ink,.08)
def at(u):
    return (.5*u,74-sqrt(.75)*u,175-u*.015)
for i,j,r,t,m,e in [(24,53,10,10.6,steel,1.2),(49,56,12.2,12.2,chrome,.68),
                    (55,59,11.7,11.7,bronze,.57),(58,164,12.7,15.3,soft,3.8),
                    (162,164.1,12.7,12.7,satin,.4),(164,165.7,10.8,10.8,ink,.58)]:
    line('Portafilter grip',at(i),at(j),r,m,e,t)

section('06 | Cup rest')
box('Removable drip well',0,68,144,136,22,47,67.9,fern,4.4)
box('Grate reveal',0,68,142.3,134.3,45.8,48.8,67.1,ink,1.2)
box('Turned brim',0,68,142,134,47,49.55,66.9,chrome,.9)
box('Slotted cup rest',0,68,138.5,130.5,48.5,49.945,65.2,steel,.54)
# These dark inserts illustrate the slot pattern. They do not drain.
for i in range(9):
    rad=11.5+5.9*i
    for k in range(4):
        span=2.8/rad*180/pi
        t0,t1=45+k*90+span,135+k*90-span
        def pol(angle,dist=rad):
            return (dist*cos(radians(angle)),68+dist*sin(radians(angle)))
        poly = arc(0,68,rad+1.45,t0,t1,30)
        poly += arc(*pol(t1),1.45,t1,t1+180,10)[1:]
        poly += arc(0,68,rad-1.45,t1,t0,30)[1:]
        poly += arc(*pol(t0),1.45,t0+180,t0+360,10)[1:-1]
        slab('Radial drain mark',poly,49.9,50,shadow)
cyl('Center inlay',0,68,49.88,49.97,6,chrome,.045)
cyl('Center disc',0,68,49.92,50,4.8,satin,.02)
cyl('Float bezel',37,31,49.84,49.97,2.9,ink,.05)
cyl('Float detail',37,31,49.9,50,1.89,accent,.025)
box('Lower pull recess',0,2.2,34,4,27,32,1.95,ink,1)
box('Tray pull lip',0,1.5,31,3,31.2,32.55,1.48,bronze,.43)

section('07 | Steam study')
line('Swivel',(77,175,184),(77,149,184),11,steel,.85)
line('Swivel seal',(77,151,184),(77,146,184),8,ink,.66)
wire('Parked wand',[(77,147,184),(78,139,171),(83,124,159),
                    (86,103,144),(86,90,114),(86,79,79)],4.05,chrome,True)
line('Wand grip',(86,96,126),(86,87,100),6.8,soft,1.65)
line('Wand tip',(86,80,82),(86,76,70),5.55,steel,.84)

section('08 | Studio')
def aim(obj,at):
    obj.rotation_euler=(Vector(at)-obj.location).to_track_quat('-Z','Y').to_euler()


def light(name,position,w,d,energy,colour):
    data=b.data.lights.new(name,'AREA')
    data.shape='RECTANGLE'
    data.size=w
    data.size_y=d
    data.energy=energy*1e6
    data.color=colour
    obj=b.data.objects.new(name,data)
    part.objects.link(obj)
    obj.location=position
    aim(obj,(0,160,126))


light('Key',(-410,-340,590),310,670,5.4,(1,.94,.84))
light('Right strip',(530,170,510),140,535,4.5,(.84,.93,1))
light('Bottle edge',(-150,580,344),200,445,5.6,(.92,.98,1))
light('Fill',(225,-455,215),102,490,1.9,(1,.96,.91))
light('Flute line',(-430,212,212),55,380,1.1,(.88,.98,1))
cam=b.data.cameras.new('r03 orthographic')
eye=b.data.objects.new('View',cam)
part.objects.link(eye)
s.camera=eye
cam.type='ORTHO'
cam.ortho_scale=490
cam.clip_end=6000
views=[('hero',(-715,-1000,352)),('front',(0,-1200,0)),('side',(-1200,0,0))]


def position(view,offset):
    target=Vector((0,135 if view=='side' else 140,146))
    eye.location=target+Vector(offset)
    aim(eye,target)
    s.render.filepath=str(OUT/(view+'.png'))


position(*views[0])
s['usable_at_MIN12_mL']=round(filled(H-12)-filled(12),4)
b.context.view_layer.update()

def check_study():
    """Check the visual envelope before rendering. Keep donor checks separate."""
    evaluated = b.context.evaluated_depsgraph_get()
    lo, hi = [float('inf')]*3, [-float('inf')]*3
    limits = {}
    canopy_left = float('inf')
    for obj in s.objects:
        if obj.type not in ('MESH', 'CURVE') or obj.name.startswith('Portafilter grip'):
            continue
        scene_obj = obj.evaluated_get(evaluated)
        geo = scene_obj.to_mesh() if obj.type == 'CURVE' else scene_obj.data
        vertices = [scene_obj.matrix_world @ v.co for v in geo.vertices]
        lower = [min(v[k] for v in vertices) for k in range(3)]
        upper = [max(v[k] for v in vertices) for k in range(3)]
        limits[obj.name] = lower + upper
        if obj.name == 'Rolled pine canopy':
            # Its forward nose turns outward before p166. Restrict to the
            # straight portion alongside the cassette and the rear return.
            canopy_left = min(v.x for v in vertices if v.y >= 166)
        for i in range(3):
            lo[i], hi[i] = min(lo[i],lower[i]), max(hi[i],upper[i])
        if obj.type == 'CURVE':
            scene_obj.to_mesh_clear()
    size = [round(v-u,4) for u,v in zip(lo,hi)]
    assert all(abs(v-target)<0.1 for v,target in zip(size,(188,356,280))),size
    keys = [k for k in limits if k.startswith('Pine key')]
    assert len(keys) == 3
    hull_gap = canopy_left - limits['Lid return'][3]
    assert abs(hull_gap-2.85) < .001, hull_gap
    support_gap = limits['Removable drip well'][2] - limits['Swept plinth'][5]
    cup_plane = max(q[5] for n,q in limits.items() if n.startswith('Radial drain mark'))
    assert abs(support_gap) < .0001 and abs(cup_plane-50) < .0001
    assert abs(limits['Removable drip well'][2]-22) < .0001
    actual = {name: [round(v,4) for v in limits[name]]
              for name in ('Clear fluted shell and smooth cavity','Lid return',
                           'Swept plinth','Removable drip well','Slotted cup rest','Bail pivot')}
    results = dict(scope='Unpowered Blender study. Sizes in mm, capacities in mL.',
                   support_gap_mm=round(support_gap,4), cup_plane_mm=round(cup_plane,4),
                   body_excluding_grip=size,
                   bounds_x_p_h_min_then_max=actual,
                   nominal_lid_to_canopy=round(hull_gap,3),
                   count_keys=len(keys), ortho_scale=cam.ortho_scale,
                   capacity=water_results)
    return results


audit = check_study()
print(json.dumps(audit, indent=2))
if '--check' not in sys.argv:
    (OUT/'checks.json').write_text(json.dumps(audit, indent=2)+'\n', encoding='utf-8')
    for view,offset in views:
        position(view,offset)
        s.cycles.samples=44 if view=='hero' else 18
        b.ops.render.render(write_still=True)
