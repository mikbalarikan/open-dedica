# Three assemblies in motion

[NX source and engineering review](../nx/README.md) · [Design history](../README.md)

| B1 · Narrow spine | A2 · Twin | A3 · Elbow |
|---|---|---|
| [![Green spine with a removable left wall](B1/assembly.gif)](B1/Open-Dedica-B1.mp4) | [![Red bridge with a separate reservoir](A2/assembly.gif)](A2/Open-Dedica-A2.mp4) | [![Plum body with a right-hand support](A3/assembly.gif)](A3/Open-Dedica-A3.mp4) |
| [4K film](B1/Open-Dedica-B1.mp4) · [Blender scene](B1/Open-Dedica-B1.blend) | [4K film](A2/Open-Dedica-A2.mp4) · [Blender scene](A2/Open-Dedica-A2.blend) | [4K film](A3/Open-Dedica-A3.mp4) · [Blender scene](A3/Open-Dedica-A3.blend) |
| [Layers](B1/layers.jpg) · [Poster](B1/poster.jpg) · [Checks](B1/audit.json) | [Layers](A2/layers.jpg) · [Poster](A2/poster.jpg) · [Checks](A2/audit.json) | [Layers](A3/layers.jpg) · [Poster](A3/poster.jpg) · [Checks](A3/audit.json) |
| 29 parts · [track](B1/motion.json) | 30 parts · [track](A2/motion.json) | 31 parts · [track](A3/motion.json) |

Download the MP4 files for full resolution and stereo sound. Each 10-second film has 300 frames at 3840 × 2160 and 30 fps. The original mechanical sound cues are synthetic. The packed 48 kHz WAV travels inside each scene. The camera frames each product individually.

## Reading the sequence

The first frame separates the layers. The lower modules settle before the bridge closes. The tank enters from the left, the tray from the front. OD-G10 approaches at −50°, rises 15 mm and rotates to its nominal lock at frame 240. Only the camera moves in frames 241–300. Some components travel as rigid modules. This sequence omits joining operations, hoses, wiring, hand access and tool clearances.

Each track maps a component identifier to 300 poses starting at frame 1. Each pose holds X, Y and Z offsets in mm followed by degrees around the positive Y axis through the group. The group centres in X and Z are (0, −74), (−18, −69) and (−21, −74) for B1, A2 and A3 respectively. Rotate first and then translate. The NX frame has X right, Y up and Z towards the user.

## What the checks cover

The three sampled motions contain 391,800 pair observations. Of these, 220,850 retain the installed relative position and 168,880 have disjoint or touching bounding boxes. The remaining 2,070 observations reduce to 1,648 distinct close configurations. Open CASCADE found no unintended common volume above the reporting floor of 0.00001 mm³ at these sampled poses. The final posed meshes match the located NX tessellations within 0.001 mm at every tested vertex. This is an export and placement check. Surface tessellation error and manufacturing tolerances are separate.

**Dry design study only.** Individual frames do not establish continuous clearance, assembly feasibility or safe operation. The [engineering review](../nx/README.md) records overtravel interference, vessel access, tank capacity and other unresolved issues. Leave the assemblies unpowered.

## Reproduce a film

Run from this media directory. Use Blender 5.3.1 with EEVEE and Python 3.12 with NumPy, Pillow, PyAV and imageio-ffmpeg. Choose fresh output directories. Replace B1 with A2 or A3 for the other studies.

```sh
python -B source/verify.py
blender --background --factory-startup --disable-autoexec B1/Open-Dedica-B1.blend --python-exit-code 9 --python source/render.py -- output/B1 --check
blender --background --factory-startup --disable-autoexec B1/Open-Dedica-B1.blend --python-exit-code 9 --python source/render.py -- output/B1
python -B source/encode.py B1 output/B1/frames output/B1/B1.wav encode/B1
```

[Verification](source/verify.py) checks file hashes and the recorded evidence. It does not recompute solid intersections. The [render script](source/render.py) checks the held pose, extracts the packed WAV and renders JPEG frames with the sequencer disabled. The [encoder](source/encode.py) checks decoded frames, presentation timestamps and audio. Results can vary with the GPU and encoder version.

To regenerate the optional sound masters, copy each motion.json into a new tracks directory as B1.json, A2.json and A3.json. Run `python -B source/foley.py --paths tracks --out masters` with NumPy and SciPy. The [synthesiser](source/foley.py) uses no external samples.

Adapted from Open Dedica by mikbalarikan and contributors under [CC BY 4.0](../../../LICENSE). The V2 layouts, animation, lighting and sound are new. Existing marks remain with their owners. Refs #10, #57, #58.
