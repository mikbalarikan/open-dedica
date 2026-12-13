"""Use within Blender 5.3 to render a self-contained release scene as 4K frames."""
import sys
from pathlib import Path
import bpy
import hashlib
import json

args = sys.argv[sys.argv.index('--')+1:]
directory = Path(args[0]).resolve()
scene = bpy.context.scene
code = scene.name[:2]
assert code in ('B1', 'A2', 'A3')
assert scene.frame_start == 1 and scene.frame_end == 300
assert (scene.render.resolution_x, scene.render.resolution_y) == (3840, 2160)
assert scene.render.fps == 30 and scene.render.fps_base == 1
assert scene.render.resolution_percentage == 100
assert scene.render.engine == 'BLENDER_EEVEE'
objects = {o['part_id']: o for o in scene.objects if 'part_id' in o}
assert len(objects) == scene['parts']
scene.frame_set(300)
installed = {key: obj.matrix_world.copy() for key, obj in objects.items()}
for frame in range(241, 301):
    scene.frame_set(frame)
    for key, obj in objects.items():
        assert obj.matrix_world == installed[key], key
sounds = [snd for snd in bpy.data.sounds if snd.packed_file]
assert len(sounds) == 1
audio = bytes(sounds[0].packed_file.data)
assert audio[:4] == b'RIFF' and audio[8:12] == b'WAVE'
print(code, len(objects), 'parts. Audio SHA256', hashlib.sha256(audio).hexdigest())
if '--check' not in args[1:]:
    directory.mkdir(parents=True, exist_ok=False)
    frames = directory / 'frames'
    frames.mkdir()
    (directory / (code + '.wav')).write_bytes(audio)
    scene.frame_set(1)
    scene.render.use_sequencer = False
    settings = scene.render.image_settings
    if hasattr(settings, 'media_type'):
        settings.media_type = 'IMAGE'
    settings.file_format = 'JPEG'
    settings.color_mode = 'RGB'
    settings.quality = 98
    scene.render.use_file_extension = True
    scene.render.filepath = str(frames / (code + '_'))
    scene.render.use_persistent_data = True
    bpy.ops.render.render(animation=True)
    assert all((frames / (code + '_%04d.jpg' % i)).is_file() for i in range(1, 301))
