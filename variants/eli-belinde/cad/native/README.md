# Rebuild the dry assemblies

Run from the variant root in a local copy of the complete [pinned repository](../../README.md). The geometry source is Python and build123d. No proprietary CAD session is needed. The tested environment used CPython 3.12, build123d 0.14.0, NumPy, ezdxf 1.4.5, the installed Georgia Bold and Arial Bold fonts, Blender 5.3 and FFmpeg. Font substitution changes the marks. Keep the original donor files and the supplied SVG source in their current relative locations.

Set ELI_BELINDE_CACHE to a new absolute directory outside the checkout. [inlet.py](inlet.py) supplies the original C14 envelope without any supplier CAD dependency. Only use a trusted local cache. The renderer deserializes mesh data with Python pickle. Rebuilding replaces generated files. Preserve this delivery separately if comparing revisions.

## Sequence

Each command depends on previous files. Stop on an error or a reported conflict. Here the word publish means local disk export only.

```sh
python cad/native/export.py publish
python cad/native/review.py read clash
python cad/native/motion.py lock wand pull hatch driver
python cad/native/ledger.py
python cad/native/fabrication.py
python cad/native/routes.py
python cad/native/rivnut.py
python cad/native/service.py publish
python cad/native/motion.py service pull hatch driver wand lock
python cad/native/fit_tests.py
python cad/native/hatch.py
python cad/native/routes.py service
python cad/native/ledger.py service
python cad/native/audit.py
python cad/native/estimates.py
python cad/native/looms.py screen deliver
python cad/native/route_motion.py
python cad/native/separation.py
python cad/native/package.py
```

The baseline defines donor transforms, main datums, control-bank centring, panel layout and engraving. [service.py](service.py) changes selected supports, walls, arms and fasteners. [looms.py](looms.py) derives panel penetrations and a third, complete STEP. Edit the waypoint and hole tables together. The JSON path file is a report. Motion sampling uses a common service pose and merges previous results only for retained bodies. Changing any datum requires a complete rebuild. Check dependent stock, hand, bend limits, motion poses, review text, minimum gaps and attachment loads again. Raw coordinates exist alongside shared parameters. This is a specific design with a reproducible build order, not a size-independent generator.

[delta.py](delta.py) and [recheck.py](recheck.py) record prior iteration comparisons. Historical evidence may need earlier snapshots and is not an input to the current regeneration. Byte hashes will vary on STEP export. Compare identifiers, solids, volumes, transforms and distances in addition to the current hashes.

## Presentation

Use the same environment variable and run Blender without a UI. The routed scene is saved before the isolated views. The extra flags select the alternate full product views and detail cameras.

```sh
blender -b --factory-startup --python-exit-code 1 -P media/blender/studio.py -- routed service plumbing quick portfolio detail test
blender -b --factory-startup --python-exit-code 1 -P media/blender/studio.py -- service renew signature
blender -b --factory-startup --python-exit-code 1 -P media/blender/studio.py -- service movie
```

For the film, use a fresh service-film folder. The render skips existing frame numbers. The MP4 records the earlier 230-body mechanical iteration. The animated scene uses the 234-body mechanical study with the revised inlet. To render the updated animation, render frames 1–240 from the saved [animated scene](../../media/blender/Eli_Belinde.blend) to its configured frames directory. From the frame folder use

```sh
ffmpeg -framerate 24 -i film_%04d.png -vf "fade=t=in:st=0:d=0.25,fade=t=out:st=9.65:d=0.35,format=yuv420p" -c:v libx264 -crf 16 -movflags +faststart Eli_Belinde.mp4
```

Review the regenerated images, tables and local links. The root checks are `python tools/build_bom.py --check`, `python tools/build_progress.py --check`, `git diff --check` and `git diff --cached --check`. These do not certify the variant.
