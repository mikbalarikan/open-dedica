# Contributing

All work is coordinated through **GitHub issues and pull requests** — no one is assigned by name. Anyone with the part (or the skills) can pick up a task.

## Workflow

1. **Find the active issue.** Check the [open list](https://github.com/mikbalarikan/open-dedica/issues), donor tracker [#10](https://github.com/mikbalarikan/open-dedica/issues/10) or DIY comparison [#57](https://github.com/mikbalarikan/open-dedica/issues/57). Search by OD number before creating a new request.
2. **Claim one deliverable.** Comment on the issue with your scope. A maintainer can assign it. After 14 days without progress the task returns to the pool.
3. **Use a branch or fork.** Submit one part per PR. Keep shared tooling and documentation changes separate from part geometry.
4. **Link the evidence.** Use `Refs #N` for partial work. Use `Closes #N` only when all acceptance criteria are met. A merged model can still have open physical checks.
5. **Review the record.** Link the PR and remaining measurements on the active issue. Reuse it for follow-up work on the same part. When consolidating issues, move every unfinished check, link both records and update any base BOM issue references.

## DIY concepts

Start with the [comparison brief](variants/README.md). Choose a [sheet-metal frame](variants/sheet-metal/README.md) or [plastic enclosure](variants/plastic-panels/README.md), or [propose another process](https://github.com/mikbalarikan/open-dedica/issues/new?template=design.yml). Keep experiment files, local part IDs, costs and the variant BOM in that design's directory. Reuse existing OD numbers for unchanged references. Follow the base numbering rules when a new shared part is accepted.

## Naming

Every part in the base BOM has a project part number `OD-Xnn` — see [docs/PART_NUMBERING.md](docs/PART_NUMBERING.md) and [docs/BOM.md](docs/BOM.md). Files and folders are named:

```
<part_no>_<short_name>          e.g.  OD-H01_ulka_ep5_pump
```

A part that is missing from the BOM gets a number first: add it to `docs/bom.csv`, run both generators and commit the CSV and changed outputs together. Edit the CSV as the source of truth.

```sh
python tools/build_bom.py
python tools/build_progress.py
python tools/build_bom.py --check
python tools/build_progress.py --check
```

Use Python 3.12 from the repository root. Include the changed issue links in your review. A change to an issue reference alone must preserve the part's status.

## Phase 1 — scan deliverables (`scans/<part>/`)

| File | Content |
|---|---|
| `photos/` | Top, bottom, 4 sides + close-ups of every connector / mounting feature, **part on a grid mat or next to a ruler** |
| `calipers.md` | Caliper measurements of every interface: hole patterns, boss Ø, tube spigots, connector pitch, overall envelope (mm, 0.05 mm resolution). Include a sketch/photo with the dimensions marked. |
| `<name>_raw.stl` (or `.ply`) | Raw scan mesh, **in millimetres**, holes closed if possible. Keep ≤ 50 MB (GitHub hard limit is 100 MB) — decimate or zip if larger, or link an external download in the README. |
| `README.md` | Scanner / method (structured light, photogrammetry, …), scan spray used, known defects of the mesh |

**Rules**

- **Calipers beat scans on every interface.** Scans give us envelopes; calipers give us fits.
- Shiny / chrome / translucent parts: use removable matte scanning spray.
- Photogrammetry: 60–100 photos, even lighting, scale reference in frame.
- State the scan accuracy you believe the mesh has.

## Phase 2 — STEP deliverables (`step/`)

- Parametric rebuild over the mesh — **no raw-mesh STEP exports**. Tubes, gaskets and brackets can be modeled from calipers alone.
- STEP AP214, millimetres, file name per the naming scheme; name the CAD body/component `OD-Xnn Name` too.
- Check-fixtures are named `OD-Xnn-FX_<name>`.
- When a part moves to scanned / modeled / validated, update its `status` in `docs/bom.csv` in the same PR.
- Validate with a printed check-fixture (ring / cradle) against the real part; add a photo of the fit to the PR.

## Safety

Anything touching the wet side, heater or mains wiring must follow the rules in [docs/SOURCING_GUIDE.md §6](docs/SOURCING_GUIDE.md). PRs that remove the thermal cutoff or put PLA near heat will not be merged.
