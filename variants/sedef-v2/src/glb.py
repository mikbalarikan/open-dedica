"""Export Sedef-02.glb next to the source, with one six-second assembly clip.

blender -b Sedef-02.blend --python-exit-code 1 -P glb.py
The source stays untouched. Procedural surfaces use constant PBR equivalents.
"""
import json
import struct
from pathlib import Path

import bpy

scene = bpy.context.scene
out = Path(bpy.data.filepath).with_suffix(".glb")
solids, rig, studio, marks = scene.collection.children
expected = {o.name for o in solids.objects}
moving = {o.name for c in (solids, rig) for o in c.objects if o.animation_data}
parents = {o.name: o.parent.name for c in (marks, solids) for o in c.objects if o.parent}

# Convert bevelled line art before export. Preserve each key as its parent.
bpy.ops.object.select_all(action="DESELECT")
for o in marks.objects:
    o.select_set(True)
bpy.context.view_layer.objects.active = marks.objects[0]
bpy.ops.object.convert(target="MESH")

# glTF uses metres. Put the unit conversion above the existing motion rig.
root = bpy.data.objects.new("Sedef 02", None)
scene.collection.objects.link(root)
root.scale = (scene.unit_settings.scale_length,) * 3
scene.unit_settings.scale_length = 1
root.select_set(True)
for collection in (solids, rig, marks):
    for o in collection.objects:
        if o.parent is None:
            o.parent = root
        o.select_set(True)

for mat in {m for o in bpy.context.selected_objects if o.type == "MESH" for m in o.data.materials}:
    tree = mat.node_tree
    tree.animation_data_clear()
    bs = tree.nodes["Principled BSDF"].inputs
    for socket in ("Base Color", "Normal"):
        for link in list(bs[socket].links):
            tree.links.remove(link)
    bs["Base Color"].default_value = mat.diffuse_color
    bs["Coat Weight"].default_value = 0
    bs["Coat Roughness"].default_value = 0
    if "Smoked" in mat.name:
        bs["Transmission Weight"].default_value = 0
        bs["Alpha"].default_value = .63
        mat.surface_render_method = "BLENDED"
    if "Amber" in mat.name:
        bs["Emission Strength"].default_value = .8

# Append one held sample at exactly six seconds. Use the assembled rest pose.
scene.frame_end += 1
scene.frame_set(scene.frame_end)
bpy.ops.export_scene.gltf(
    filepath=str(out), export_format="GLB", use_selection=True, export_texcoords=False,
    export_animation_mode="SCENE", export_anim_scene_split_object=False,
    export_frame_range=True, export_current_frame=True, export_anim_slide_to_zero=True,
)

with out.open("rb") as f:
    magic, version, size, length, kind = struct.unpack("<4sIII4s", f.read(20))
    assert (magic, version, kind) == (b"glTF", 2, b"JSON")
    assert size == out.stat().st_size < 25_000_000
    doc = json.loads(f.read(length))
nodes = {n["name"]: n for n in doc["nodes"]}
assert len(expected) == 35 and all("mesh" in nodes[name] for name in expected)
assert all(o.name not in nodes for o in studio.objects)
assert all(nodes[child] in [doc["nodes"][i] for i in nodes[p]["children"]] for child, p in parents.items())
assert len(doc["buffers"]) == 1 and "uri" not in doc["buffers"][0] and not doc.get("images")
clip, = doc["animations"]
targets = {doc["nodes"][c["target"]["node"]]["name"] for c in clip["channels"]}
assert moving <= targets
for sample in clip["samplers"]:
    times = doc["accessors"][sample["input"]]
    assert times["min"] == [0] and times["max"] == [6] and times["count"] == 145
print(out.name, size, "bytes,", len(expected), "solids,", len(moving), "moving nodes")
