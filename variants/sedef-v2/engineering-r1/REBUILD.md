# R1  /  Reproduction guide

Use an empty local, non-synchronised scratch folder. Copy the contents of `source/` to it and work there. The R1 journal is self-contained apart from the NX v2 harness and the donor files. Parent geometry inputs are pinned by SHA-256 in `prepare.py`. Keep each attempt in a fresh NX work directory. All subsequent commands use the successful attempt as `detail/run3`.

## Rebuild the master

1. Use Siemens NX 2206, the v2 NX journal launcher, Python 3.12 and cadquery-ocp 8.0.1.1 with SciPy, NumPy, trimesh, reportlab, PyMuPDF and ezdxf 1.4.5. Install Blender 5.3 for the inspection images. The booklet uses the Windows fonts Segoe UI and Consolas.
2. Run `python prepare.py REPO_ROOT detail/run3` on the repository containing the original OD-000 STEP. Copy `detail/PLAN.md` into that output. The journal applies the additional negative 4 mm E01 shift after import. The OD-H24 side file in `release/` is the independent reference from the parent release.
3. Use the v2 harness `run_journal.ps1` with `-Script` the absolute path of `detail/sedef_r1.py`, `-WorkDir` the full run directory and `-JArgs` that same full directory. Set a timeout of 1200 seconds. Require PASS in result.json. The journal writes Sedef-02.prt and Sedef-02.step.
4. For a static assembly run the same launcher on `detail/native/make_assembly.py`. Use a fresh local directory and three absolute journal arguments, in order, for the master PRT, result.json and new assembly directory. Require PASS in native-review.json. Preserve all the PRT files together. The extracted components have no feature history or associative links. Do not publish local NX metadata.
5. Run the commands below on copies. The first independent audit relabels the flat STEP and cleans metadata in place. Test the nominal poses using the original run files. The motion report hashes the input flat file, while the A3 drawings carry the separate grouped assembly digest.

```text
python review_step.py COPY/Sedef-02.step COPY/result.json COPY/review.json
python detail/neutral.py detail/run3 detail/verify all
python detail/motion_r1.py detail/run3/Sedef-02.step detail/service.json
python detail/insertion.py detail/run3 detail/insertion.json
python detail/drawing_input.py detail/run3 detail/verify
python detail/drawings/drawings.py detail/verify/Sedef-02-R1-assembly.step detail/verify/targets.json detail/parts.json detail/sheets
python detail/develop.py detail/run3/result.json detail/development
python detail/register.py REPO_ROOT/docs/bom.csv
python detail/check_joints.py sheets
python detail/actions.py
```

Keep the copied PLAN.md beside the independent audit inputs. `detail/parts.json` is the description register for the exact R1 labels. Update this design data together with any geometry revisions. Check each result file and resolve all deviations before using new outputs. OD-000 part status is unchanged.

## Regenerate inspection images

Run `python mesh.py detail/run3`. Export the separate OD-H24 to `detail/run3/mesh/OD-H24.stl` with the same scale and tessellation using `python detail/meter_mesh.py`. Run `blender -b -P detail/render.py -- detail/run3` and `python detail/book.py sheets`. The PDF renderer assumes the same sheet ordering as this issue. Inspect all pages before publication. Rebuilt STEP and DXF files may carry fresh timestamps and entity IDs. Compare measurements, matched bodies, counts and the actual drawing inputs each time.
