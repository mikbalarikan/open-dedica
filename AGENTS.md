# Open Dedica · Working in this repository

Read [README](README.md), [contribution rules](CONTRIBUTING.md) and [part numbering](docs/PART_NUMBERING.md). Use English for tracked files and public issue text. Reply to the owner in their latest language.

## Pick the right scope

| Task | Start here | Write here |
|---|---|---|
| EC685 measurements or donor STEP | [#10](https://github.com/mikbalarikan/open-dedica/issues/10) and the OD row in [the BOM](docs/bom.csv) | `scans/OD-…/`, `step/`, `step/reports/` |
| Reference printed chassis | [Chassis sequence](chassis/README.md) and the part's resume note | `chassis/` and `chassis/reports/<part>/` |
| DIY concepts | [Comparison brief](variants/README.md) and [#57](https://github.com/mikbalarikan/open-dedica/issues/57) | One named directory in `variants/` with its own materials and costs |
| KARDAG White 01 | [D12 report](opendedica_v1_KARDAG/delivery/REPORT.md) and [#58](https://github.com/mikbalarikan/open-dedica/issues/58) | `opendedica_v1_KARDAG/` only for explicit KARDAG work |

1. Check `git status --short --branch`, the requested revision, current issue comments and existing work. Preserve unrelated edits. Make one reviewable change on a branch. Use the owner's authorization for public writes.
2. Identify the source assembly, coordinate frame, units, affected part IDs and assumptions. Start DIY studies from the shared OD geometry. Keep the KARDAG TC numbering, marks, generated evidence and BOM inside its package.
3. For existing OD design jobs, follow the [OGUZ Atölye](https://github.com/mikbalarikan/oguz-atolye) instructions and `atolye/PLAYBOOK.md`. Use its `tools/jobstate.py` for job state. If unavailable, report which job checks remain unrun. Preserve recorded deviations and prior reviews.
4. Work in millimetres. Prefer measured interfaces over scans. Record datum sketches, resolution, source revision and uncertainty. A placeholder caliper sheet, a render or a successful STEP import gives no physical fit evidence.
5. Keep machine-specific paths, secrets, private measurements, scratch files and unlicensed assets out of commits. Keep files at or below 50 MB. Respect [CC BY 4.0](LICENSE) and [reserved marks](opendedica_v1_KARDAG/LICENSE.md).

## Deliver and verify

- For CAD, include editable source, named STEP bodies and a review note. Read the export back and check units, bounds, body count, placement, mating features and collisions. Explain intended contacts, tolerances and omissions. For printed parts check mesh closure, orientation and usable bed size. For formed parts check the flat pattern, bends and finished datums.
- Keep physical test status separate from digital results. Mark a donor part `validated` only after the interface measurements and real-part fit evidence are reviewed. Track remaining work on the active issue. Use `Refs #N` on partial PRs.
- Review the [safety requirements](docs/SOURCING_GUIDE.md) before changes near water, heat or mains. Preserve original protective functions. Flag changes to structural loads, conductive surfaces, wet paths or thermal clearances for review. Keep concept trials dry and unpowered. Do not infer certification or release from a model.
- Edit `docs/bom.csv` for base inventory changes. Regenerate with `python tools/build_bom.py` and `python tools/build_progress.py`. Keep variant studies out of the base inventory until shared adoption. For KARDAG checks use the [D12 procedure](opendedica_v1_KARDAG/engineering/VERIFY.md) in a copy. Some commands rewrite evidence.
- Run these checks from the repository root with Python 3.12. Inspect changed paths and new links. Report the tests run, outstanding assumptions and the next measurable action.

```sh
python tools/build_bom.py --check
python tools/build_progress.py --check
git diff --check
git diff --cached --check
git status --short
```

## Issue housekeeping

Search by part ID first. Link the current issue, merged evidence and successor in both directions. Preserve unfinished checklists, open risks, assignees and contributor credit. Update stale references in the BOM and regenerate its outputs. Close completed work against evidence. Mark superseded trackers as duplicates after checking that all remaining work is visible on the successor. Age alone is insufficient.
