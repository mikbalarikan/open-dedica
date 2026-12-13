# Rebuild Sedef 02

For a quick review, open [the STEP](cad/Sedef-02.step) or play [the Blender scene](media/Sedef-02.blend). The blend contains the Cycles lighting, procedural materials, 35 product meshes and keyframes. The scene spans frames 1–144 at 24 fps. The final edit uses 132 rendered frames and holds the lit product for the last half-second. Frames 131 and 132 used CPU Cycles after a GPU stall. The original soundtrack is synthesized separately. The GLB retains the rigid motion, uses simplified materials and has no soundtrack.

## Native model

Use Python 3.12 with cadquery-ocp 8, SciPy and trimesh for the geometry scripts. The journal uses NX 2206 and the external v2 NX harness, including its nxh and nxf modules. Supply the location of its nx-journal-core launcher through NX_V2_LAUNCHER. Start PowerShell in this variant directory. Use a fresh output directory because translators and the journal replace generated files of the same name.

```powershell
$src = (Resolve-Path ./src).Path
$repo = (Resolve-Path ../..).Path
$out = Join-Path ([IO.Path]::GetTempPath()) ("sedef-" + [guid]::NewGuid().ToString("N"))
New-Item -ItemType Directory -Path $out | Out-Null
Copy-Item ./PLAN.md -Destination $out
python "$src/prepare.py" $repo $out
& $env:NX_V2_LAUNCHER -Script "$src/sedef.py" -WorkDir $out -JArgs $out -TimeoutSec 600
if ((Get-Content "$out/result.json" -Raw | ConvertFrom-Json).result -ne "PASS") { throw "Inspect result.json" }
python "$src/review_step.py" "$out/Sedef-02.step" "$out/result.json" "$out/review.json"
if ($LASTEXITCODE) { throw "Inspect review.json" }
python "$src/motion.py" "$out/Sedef-02.step" "$out/motion.json"
python "$src/flowmeter.py" $repo $out
```

The output contains the native Sedef-02.prt master. This file can embed local workstation metadata. The repository distributes the editable journal and checked STEP. The review script normalizes names and metadata in the generated STEP and reopens the final bytes. Keep the original donor assembly at its pinned revision. The supplied master used the NX 2206 AP214 import result described in [REVIEW.md](REVIEW.md).

## Film from the published STEP

This route needs no NX installation. In addition to the geometry environment, use Blender 5.3, NumPy, SciPy and imageio-ffmpeg. Use the same output folder as above after a native build, or start from the published files with the following PowerShell block.

```powershell
$src = (Resolve-Path ./src).Path
$out = Join-Path ([IO.Path]::GetTempPath()) ("sedef-film-" + [guid]::NewGuid().ToString("N"))
New-Item -ItemType Directory -Path $out | Out-Null
Copy-Item ./cad/Sedef-02.step,./checks/result.json -Destination $out
```

```powershell
python "$src/mesh.py" $out
blender -b --factory-startup --python-exit-code 1 -P "$src/studio.py" -- $out preview 1 60 96 144
blender -b --factory-startup --python-exit-code 1 -P "$src/studio.py" -- $out movie
blender -b --factory-startup --python-exit-code 1 -P "$src/studio.py" -- $out stills
blender -b "$out/Sedef-02.blend" --python-exit-code 1 -P "$src/glb.py"
python "$src/foley.py" "$out/foley.wav"
python "$src/encode.py" $out
```

The movie renderer skips existing image frames for resuming interrupted jobs. Use a fresh directory after changing geometry, materials or timing. The film uses 1920 × 1080 Cycles frames and a stereo 48 kHz master. The two stills use 2560 × 1440 pixels. The 12 fps GIF is a lightweight preview.
