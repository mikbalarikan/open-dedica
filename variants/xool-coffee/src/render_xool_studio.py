"""
Blender 5.3 Cycles Studio Renderer for XOOL Coffee · XC-01 (Calibrated Studio Lighting)
Renders hero, front, rear_3q, and exploded studio visuals directly from
Fusion 360 exported high-res B-Rep STLs with exact occurrence transforms.
"""
import json
import math
import os
import bpy
from mathutils import Matrix, Vector

MANIFEST_PATH = os.environ.get("XOOL_MESH_MANIFEST", os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "cad", "manifest.json")))
OUT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "media"))
os.makedirs(OUT_DIR, exist_ok=True)


def srgb_to_linear(c):
    if c <= 0.04045:
        return c / 12.92
    return ((c + 0.055) / 1.055) ** 2.4


def hex_rgba(hex_str, a=1.0):
    h = hex_str.lstrip("#")
    r = srgb_to_linear(int(h[0:2], 16) / 255.0)
    g = srgb_to_linear(int(h[2:4], 16) / 255.0)
    b = srgb_to_linear(int(h[4:6], 16) / 255.0)
    return (r, g, b, a)


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def make_mat(name, color_hex, metallic=0.0, roughness=0.35, coat=0.0, transmission=0.0, ior=1.49, emission_hex=None, emission_strength=0.0):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = hex_rgba(color_hex)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = coat
        bsdf.inputs["Coat Roughness"].default_value = 0.16
    if transmission > 0.0 and "Transmission Weight" in bsdf.inputs:
        bsdf.inputs["Transmission Weight"].default_value = transmission
        bsdf.inputs["IOR"].default_value = ior
    if emission_hex and emission_strength > 0.0:
        if "Emission Color" in bsdf.inputs:
            bsdf.inputs["Emission Color"].default_value = hex_rgba(emission_hex)
            bsdf.inputs["Emission Strength"].default_value = emission_strength
    return mat


def build_materials():
    return {
        # Rich, saturated XOOL Signature Orange (#FF7900) powder-coat satin
        "XOOL_Orange_Satin": make_mat("XOOL_Orange_Satin", "#F56900", metallic=0.05, roughness=0.28, coat=0.25),
        # Deep luxury matte/satin obsidian charcoal
        "XOOL_Graphite_Satin": make_mat("XOOL_Graphite_Satin", "#1D1F22", metallic=0.12, roughness=0.40, coat=0.08),
        "XOOL_Obsidian_Matte": make_mat("XOOL_Obsidian_Matte", "#16171A", metallic=0.08, roughness=0.44, coat=0.06),
        # Crisp warm ivory logo strokes (#F8F6F0)
        "XOOL_Ivory_Emblem": make_mat("XOOL_Ivory_Emblem", "#F6F3EC", metallic=0.02, roughness=0.22, coat=0.30),
        # Authentic brushed 304 stainless steel
        "XOOL_Stainless_Brushed": make_mat("XOOL_Stainless_Brushed", "#AEB3B8", metallic=0.96, roughness=0.26),
        "XOOL_Stainless_Satin": make_mat("XOOL_Stainless_Satin", "#BFC4C9", metallic=0.95, roughness=0.20),
        # Smoked translucent polycarbonate reservoir
        "XOOL_Smoked_Reservoir": make_mat("XOOL_Smoked_Reservoir", "#2A2E33", metallic=0.0, roughness=0.07, transmission=0.82, ior=1.49),
        "XOOL_Rubber_Foot": make_mat("XOOL_Rubber_Foot", "#111214", metallic=0.0, roughness=0.75),
        "XOOL_Chassis_Steel": make_mat("XOOL_Chassis_Steel", "#565D66", metallic=0.85, roughness=0.34),
        # Warm barista shot illumination LED bar
        "XOOL_Amber_LED": make_mat("XOOL_Amber_LED", "#FF9F2E", metallic=0.0, roughness=0.15, emission_hex="#FF9420", emission_strength=4.5),
        # Realistic donor hardware finishes for exploded view
        "Donor_Aluminum": make_mat("Donor_Aluminum", "#A8AEB6", metallic=0.90, roughness=0.32),
        "Donor_PCB": make_mat("Donor_PCB", "#1E4B33", metallic=0.08, roughness=0.42),
        "Donor_Polymer": make_mat("Donor_Polymer", "#2E3136", metallic=0.04, roughness=0.48),
        "Donor_Brass": make_mat("Donor_Brass", "#B88B42", metallic=0.92, roughness=0.28),
    }


def pick_material(rec, mats):
    app = rec.get("appearance", "")
    comp = rec.get("component", "")
    if app in mats:
        return mats[app]
    if "OD-E01" in comp or "OD-E02" in comp:
        return mats["Donor_PCB"]
    if "OD-H11" in comp:
        return mats["Donor_Aluminum"]
    if "OD-H01" in comp:
        return mats["Donor_Brass"]
    if "OD-H22" in comp or "OD-H24" in comp:
        return mats["Donor_Polymer"]
    return mats["Donor_Aluminum"]


def configure_cycles(scene, samples=48, res_x=1440, res_y=1080):
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = samples
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.03
    scene.cycles.max_bounces = 6
    scene.cycles.diffuse_bounces = 3
    scene.cycles.glossy_bounces = 3
    scene.cycles.transmission_bounces = 4
    scene.cycles.transparent_max_bounces = 4
    scene.cycles.use_denoising = True
    try:
        scene.cycles.denoiser = "OPENIMAGEDENOISE"
    except Exception:
        pass

    scene.render.resolution_x = res_x
    scene.render.resolution_y = res_y
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.view_settings.view_transform = "AgX"
    try:
        scene.view_settings.look = "AgX - Medium High Contrast"
    except Exception:
        pass
    scene.view_settings.exposure = -0.35


def setup_studio(scene):
    world = bpy.data.worlds.new("XOOL_Studio_World")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value = hex_rgba("#D6D2CA")
    bg.inputs["Strength"].default_value = 0.22

    # Warm minimalist architectural stone countertop at Z = -0.014 m (exact counter datum!)
    bpy.ops.mesh.primitive_plane_add(size=5.0, location=(0.0, 0.0, -0.014))
    floor = bpy.context.active_object
    floor.name = "Studio_Countertop"
    m_floor = make_mat("Studio_Stone", "#CFC8BE", metallic=0.0, roughness=0.45, coat=0.05)
    floor.data.materials.append(m_floor)

    # Soft studio cyclorama walls around back
    bpy.ops.mesh.primitive_plane_add(size=6.0, location=(0.0, 1.4, 1.2), rotation=(math.radians(90), 0, 0))
    wall = bpy.context.active_object
    wall.name = "Studio_Backdrop"
    m_wall = make_mat("Studio_Wall", "#DDD9D2", metallic=0.0, roughness=0.88)
    wall.data.materials.append(m_wall)

    def add_area_light(name, loc, target, energy, size, color_hex="#FFFFFF"):
        ldata = bpy.data.lights.new(name=name, type="AREA")
        ldata.energy = energy
        ldata.size = size
        ldata.color = hex_rgba(color_hex)[:3]
        lobj = bpy.data.objects.new(name=name, object_data=ldata)
        scene.collection.objects.link(lobj)
        lobj.location = Vector(loc)
        direction = Vector(target) - lobj.location
        lobj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
        return lobj

    # Calibrated 3-Point Product Photography Softbox Rig (balanced exposure!)
    add_area_light("Key_Softbox", (0.85, -0.95, 0.90), (0.0, 0.02, 0.14), energy=26.0, size=0.65, color_hex="#FFF8EF")
    add_area_light("Fill_Softbox", (-0.95, -0.70, 0.50), (0.0, 0.02, 0.14), energy=10.0, size=0.90, color_hex="#EBF2FF")
    add_area_light("Rim_Light", (-0.50, 1.05, 0.90), (0.0, 0.02, 0.15), energy=22.0, size=0.55, color_hex="#FFFFFF")
    add_area_light("Front_Logo_Kick", (0.15, -1.05, 0.28), (0.0, -0.09, 0.22), energy=6.5, size=0.45, color_hex="#FFFFFF")


def make_camera(scene, name, loc, target, lens=60.0):
    cdata = bpy.data.cameras.new(name=name)
    cdata.lens = lens
    cdata.clip_start = 0.005
    cdata.clip_end = 50.0
    cobj = bpy.data.objects.new(name=name, object_data=cdata)
    scene.collection.objects.link(cobj)
    cobj.location = Vector(loc)
    direction = Vector(target) - cobj.location
    cobj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    return cobj


def fusion_mat_to_blender(arr_cm):
    """Convert Fusion row-major 4x4 matrix (translation in cm) to Blender 4x4 Matrix (translation in m)."""
    return Matrix((
        (arr_cm[0],  arr_cm[1],  arr_cm[2],  arr_cm[3] * 0.01),
        (arr_cm[4],  arr_cm[5],  arr_cm[6],  arr_cm[7] * 0.01),
        (arr_cm[8],  arr_cm[9],  arr_cm[10], arr_cm[11] * 0.01),
        (arr_cm[12], arr_cm[13], arr_cm[14], arr_cm[15]),
    ))


def import_all_parts(mats):
    with open(MANIFEST_PATH) as f:
        manifest = json.load(f)

    rot_y_to_z = Matrix.Rotation(math.radians(90.0), 4, "X")
    scale_mm_to_m = Matrix.Scale(0.001, 4)
    imported = []
    for rec in manifest:
        bpy.ops.wm.stl_import(filepath=rec["file"], global_scale=1.0)
        obj = bpy.context.active_object
        obj.name = f"{rec['component']}__{rec['body']}"

        # Apply mm->m scale, then Fusion occurrence world transform (in m), then +90X (Fusion Y-up +Z-fwd -> Blender Z-up -Y-fwd)
        m_occ = fusion_mat_to_blender(rec["transform_cm"])
        obj.matrix_world = rot_y_to_z @ m_occ @ scale_mm_to_m
        bpy.context.view_layer.objects.active = obj
        bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

        # Verify world alignment for OD-G10 and OD-H11
        if rec["component"] in ("OD-G10", "OD-H11", "OD-E01"):
            corners = [obj.matrix_world @ Vector(c) for c in obj.bound_box]
            xs = [c.x * 1000 for c in corners]
            ys = [c.y * 1000 for c in corners]
            zs = [c.z * 1000 for c in corners]
            print(f"  Aligned {rec['component']}: Blender mm X=[{min(xs):.1f},{max(xs):.1f}] Y=[{min(ys):.1f},{max(ys):.1f}] Z=[{min(zs):.1f},{max(zs):.1f}]", flush=True)

        try:
            bpy.ops.object.shade_auto_smooth(angle=math.radians(32.0))
        except Exception:
            pass
        mat = pick_material(rec, mats)
        obj.data.materials.clear()
        obj.data.materials.append(mat)
        imported.append((obj, rec))
    return imported


def explode_vector_m(rec):
    comp = rec["component"]
    body = rec["body"]
    if "XC-29" in comp or "XC-18" in comp:
        return Vector((0.0, -0.145, 0.0))
    if "XC-13" in comp:
        return Vector((0.0, -0.095, 0.0))
    if "XC-23" in comp:
        if "Grate" in body:
            return Vector((0.0, -0.115, 0.035))
        return Vector((0.0, -0.115, 0.0))
    if "XC-20" in comp:
        if "Rail" in body:
            return Vector((0.0, 0.0, 0.34))
        return Vector((0.0, 0.0, 0.29))
    if "XC-12" in comp:
        if "Lid" in body or "Handle" in body:
            return Vector((0.0, 0.08, 0.28))
        return Vector((0.0, 0.08, 0.17))
    if "XC-11" in comp:
        return Vector((-0.115, 0.0, 0.0)) if "Left" in body else Vector((0.115, 0.0, 0.0))
    if "XC-28" in comp:
        return Vector((-0.155, 0.0, 0.0)) if "Left" in body else Vector((0.155, 0.0, 0.0))
    if "XC-30" in comp:
        return Vector((0.0, 0.065, 0.0))
    if "OD-G10" in comp:
        return Vector((0.0, -0.045, -0.025))
    if "XC-10" in comp:
        return Vector((0.0, 0.0, 0.21))
    return Vector((0.0, 0.0, 0.0))


def main():
    clear_scene()
    scene = bpy.context.scene
    mats = build_materials()
    configure_cycles(scene, samples=48, res_x=1440, res_y=1080)
    setup_studio(scene)
    parts = import_all_parts(mats)
    print(f"Imported {len(parts)} aligned parts into Blender 5.3 Cycles scene.", flush=True)

    # 1. HERO 3/4 FRONT-RIGHT STUDIO SHOT (Full machine cleanly framed!)
    cam_hero = make_camera(scene, "Cam_Hero", (0.56, -0.76, 0.39), (0.01, 0.01, 0.135), lens=62.0)
    scene.camera = cam_hero
    scene.render.filepath = os.path.join(OUT_DIR, "hero.png")
    bpy.ops.render.render(write_still=True)
    print("Rendered hero.png", flush=True)

    # 2. FRONT ARCHITECTURAL ELEVATION
    cam_front = make_camera(scene, "Cam_Front", (0.0, -0.96, 0.145), (0.0, 0.0, 0.140), lens=62.0)
    scene.camera = cam_front
    scene.render.filepath = os.path.join(OUT_DIR, "front.png")
    bpy.ops.render.render(write_still=True)
    print("Rendered front.png", flush=True)

    # 3. REAR-LEFT 3/4 VIEW (Tank sight window, IEC inlet, left louvers & side emblem)
    cam_rear = make_camera(scene, "Cam_Rear3Q", (-0.56, 0.78, 0.39), (0.0, 0.04, 0.138), lens=62.0)
    scene.camera = cam_rear
    scene.render.filepath = os.path.join(OUT_DIR, "rear_3q.png")
    bpy.ops.render.render(write_still=True)
    print("Rendered rear_3q.png", flush=True)

    # 4. TECHNICAL EXPLODED VIEW
    for obj, rec in parts:
        obj.location += explode_vector_m(rec)

    cam_exp = make_camera(scene, "Cam_Exploded", (0.88, -1.04, 0.64), (0.0, 0.02, 0.21), lens=58.0)
    scene.camera = cam_exp
    scene.render.filepath = os.path.join(OUT_DIR, "exploded.png")
    bpy.ops.render.render(write_still=True)
    print("Rendered exploded.png", flush=True)


if __name__ == "__main__":
    main()
