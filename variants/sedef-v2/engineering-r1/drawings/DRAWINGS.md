# Sedef 02 | Reading the drawing set

Use **Sedef-02-drawings.pdf** for review. Bookmarks lead to the assembly, individual parts and bore maps. The title block identifies the source STEP by the first 18 characters of its SHA-256 digest. The accompanying JSON stores the full digest, page IDs, measured dimensions and cylindrical face limits.

- The OD assembly frame is in millimetres. X points right, Y up and Z toward the operator. The front view looks along negative Z. First-angle placement puts the left view to the right and the plan below. Section A-A looks along positive X through the displayed X station. A one-wall section enlarges one side of an annulus.
- Each component sheet uses the coordinates of the named occurrence. Its quantity includes the listed repeats. The indicated axes and face coordinates govern positioning. Box minima give a reference for local measurement. Dimensions are rounded to 0.001 mm where needed. Use the trial tolerances for the stated checks only.
- Bore centres use assembly coordinates. Each row describes one complete cylindrical region. Opposing blind regions and coaxial counterbores occupy separate rows. Cylindrical spans can stop at a blend, extend to a curved surface or represent the envelope of a threaded fastener. Consult the feature notes, model and hardware schedule before selecting a tool.
- In `sheets/`, each DXF is an A3 sheet in model space. Views use the printed scale. Linear DIMENSION entities carry a scale factor to report the model value. The view geometry is a vector projection of STEP edges and silhouettes. The assembly uses tessellated hidden-line removal for readability.
- In `profiles/`, each DXF is a **1:1 planar section** through the midpoint of the named axis in `drawings.json`. Its projected box minimum is the origin. Axis Y projects to X and -Z. Axis Z projects to X and Y. Axis X projects to Z and Y. These contours can intersect counterbores or omit blind holes, steps, radii and chamfers away from that plane. They contain no cutting offsets or bend allowances.
- All deliverables are on hold for engineering review. Limit physical checks to dry, disconnected samples. Confirm actual materials, tolerances, electrical isolation, thermal conditions and service access separately.

## Rebuild

With Python 3.12, cadquery-ocp 8, NumPy, SciPy, ezdxf, ReportLab and PyMuPDF, run the following from the script directory. Use a fresh output directory to keep prior revisions separate.

```sh
python drawings.py Sedef-02-R1-assembly.step targets.json parts.json out
```

The neutral assembly uses the combined targets file, including the separately checked OD-H24. For an NX-only export, pass its own STEP and matching passing journal report instead. Each input report requires one named record per solid. Metadata keys are the NX body names. Each row provides title, material, process, finish, datum, tol, features and hold. The optional same list groups equivalent translated instances. Set skip for purchased items. Specify the turn axis for round parts, the flat axis for a profile and slots as an array of length, pitch, first Z and count for the X-centred grate.

The generator checks the units, matches solid bounds and volumes, and verifies reloaded DXF measurements, A3 page size and page identifiers. Inspect the exported pages at readable scale after any geometry or metadata change. The PDF and DXFs are regenerated from STEP, without live associative links to NX.
