# KARDAG D12 · Exploded assembly film

16 seconds at 60 fps, 1920 × 1080, AVC. The stereo edition adds synthetic fitting and sliding effects. No recorded audio, music or remote rendering service.

The 84 named meshes come from assembly/viewer-data.js and use the D12 STEP occurrence coordinates. motion.py uses rigid transforms in machine millimetres. Exploded offsets are display choices. The subassemblies close in stages, and G10 ends with an approach from −50° and rotation about the original Y axis at Z 32. All offsets and rotations are zero in the last frame. This is a visual sequence. It does not validate a physical insertion path, service clearance, fastener access or the operation of the appliance.

[Download with sound](KARDAG-D12-Assembly.mp4) · [Download silent](KARDAG-D12-Assembly-Silent.mp4)

## Repeat locally

Use Python 3.12 with numpy, scipy, moderngl and imageio-ffmpeg, an OpenGL 3.3 context and local scratch space in the .scratch folder. The D12 dependencies stay in the parent project. From this folder run python studio.py movie, then python foley.py. For a test frame use python studio.py 4.5. The KARDAG owner artwork in concept/kardag/wordmark.svg is used as a vector overlay with the original contours. The project [credit and reserved marks](../LICENSE.md) apply.
