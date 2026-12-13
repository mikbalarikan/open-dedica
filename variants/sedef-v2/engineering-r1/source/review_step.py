"""Audit one NX flat, millimetre AP242 or AP214 model against its journal measurements.

Run with Python 3.12, cadquery-ocp 8 and scipy:
    python review_step.py model.step result.json review.json

Use a fresh export. A successful name match replaces only STEP label/metadata
strings, in place. The JSON status is independent of whether labels were set.
The adjacent PLAN.md must include 'Required features: EXTRUDE, ...'.
"""
import hashlib
import io
import itertools
import json
import math
import os
from pathlib import Path
import re
import sys
import tempfile
from collections import Counter

import OCP
from OCP.Bnd import Bnd_Box
from OCP.BOPAlgo import BOPAlgo_PaveFiller
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common, BRepAlgoAPI_Section
from OCP.BRepBndLib import BRepBndLib
from OCP.BRepCheck import BRepCheck_Analyzer
from OCP.ShapeFix import ShapeFix_Shape
from OCP.BRepGProp import BRepGProp
from OCP.GProp import GProp_GProps
from OCP.IFSelect import IFSelect_RetDone
from OCP.Interface import Interface_Static
from OCP.STEPControl import STEPControl_Reader
from OCP.StepShape import StepShape_ManifoldSolidBrep
from OCP.StepToTopoDS import StepToTopoDS_Builder
from OCP.TopAbs import TopAbs_SOLID, TopAbs_VERTEX
from OCP.TopExp import TopExp_Explorer
from OCP.collections import Sequence_TCollection_AsciiString
from scipy.optimize import linear_sum_assignment

BOX = 0.01          # mm, optimal STEP bounds vs analytical or optimal source bounds
REL = 1e-4          # NX harness relative volume limit
CONTACT = 1e-6      # mm
OVERLAP = 1e-5      # mm^3
QUOTE = re.compile(r"'(?:[^']|'')*'")
BREP = re.compile(r"(#(\d+)\s*=\s*MANIFOLD_SOLID_BREP\s*\(\s*)(" + QUOTE.pattern + ")", re.I)
PATH = re.compile(r"[A-Z]:[\\/]|\\\\[^\\\s]+\\[A-Z0-9_.$-]+[\\/]|/Users/|/home/", re.I)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def rename(text, names):
    return BREP.sub(lambda m: m[1] + "'" + names[m[2]].replace("'", "''") + "'", text)


def clean_metadata(text, filename):
    # Keep all entity references, schema, export time and coordinate text intact.
    record = re.compile(r"\b(FILE_NAME|PERSON|ORGANIZATION|PERSONAL_ADDRESS|ORGANIZATIONAL_ADDRESS)"
                        r"\s*\((?:'(?:[^']|'')*'|[^';])*\)\s*;", re.I)

    def clean_record(m):
        if m[1].upper() == "FILE_NAME":
            args = QUOTE.findall(m[0])
            require(len(args) >= 2, "Malformed FILE_NAME")
            fields = ["''"] * len(args)
            fields[0] = "'" + filename.replace("'", "''") + "'"
            fields[1] = args[1]
            if len(args) >= 7:
                fields[-3:-1] = args[-3:-1]  # Preserve translator and originating CAD system
            labels = iter(fields)
            return QUOTE.sub(lambda _: next(labels), m[0])
        return QUOTE.sub("''", m[0])

    text = record.sub(clean_record, text)
    account = os.environ.get("USERNAME")
    private = re.compile(r"\b" + re.escape(account) + r"\b", re.I) if account else None

    def scrub(m):
        s = m[0]
        if PATH.search(s):
            return "''"
        return private.sub("Open Dedica", s) if private else s

    text = re.sub(r"/\*.*?\*/", lambda m: "/**/" if PATH.search(m[0]) or
                  (private and private.search(m[0])) else m[0], text, flags=re.S)
    text = QUOTE.sub(scrub, text)
    require(not PATH.search(text) and not (private and private.search(text)), "Private metadata remains")
    require(text.isascii(), "Unexpected non-ASCII STEP text")
    return text


def volume(shape):
    props = GProp_GProps()
    BRepGProp.VolumeProperties_s(shape, props, 1e-8, True, False)
    return props.Mass()


def measure(shape):
    box = Bnd_Box()
    BRepBndLib.AddOptimal_s(shape, box, False, False)
    bounds = [v for p in (box.CornerMin(), box.CornerMax()) for v in (p.X(), p.Y(), p.Z())]
    return {"bbox": bounds, "volume": volume(shape), "shape": shape}


def read_step(text):
    reader = STEPControl_Reader()
    # NX declares a relatively coarse length uncertainty in the STEP context.
    # Resolve trimmed boundaries at a finer reader precision, independently
    # of the dimensional and volume gates used below.
    require(Interface_Static.SetIVal_s("read.precision.mode", 1) and
            Interface_Static.SetRVal_s("read.precision.val", 1e-6), "Cannot set reader precision")
    status = reader.ReadStream("model.step", io.BytesIO(text.encode("latin-1")))
    require(status == IFSelect_RetDone and reader.TransferRoots() > 0, "STEP transfer failed")
    lengths = Sequence_TCollection_AsciiString()
    reader.FileUnits(lengths, Sequence_TCollection_AsciiString(), Sequence_TCollection_AsciiString())
    units = [lengths.Value(i + 1).ToCString().lower() for i in range(lengths.Length())]
    require(units and all(s in ("millimetre", "millimeter", "mm") for s in units), "Expected mm")
    solids = []
    it = TopExp_Explorer(reader.OneShape(), TopAbs_SOLID)
    while it.More():
        solids.append(measure(it.Current()))
        it.Next()
    require(solids, "No transferred solids")
    return reader, solids


def identify(reader, text):
    # The reader's root traversal order may differ from the DATA records.
    # Resolve every marker through its actual STEP entity, including repeats.
    model = reader.StepModel()
    transfer = reader.WS().TransferReader()
    items = []
    for i in range(1, model.NbEntities() + 1):
        entity = model.Value(i)
        if isinstance(entity, StepShape_ManifoldSolidBrep):
            tag = entity.Name().ToCString()
            shape = transfer.ShapeResult(entity)
            if shape.IsNull():
                builder = StepToTopoDS_Builder()
                builder.Init(entity, transfer.TransientProcess())
                require(builder.IsDone(), "Could not convert BREP " + tag)
                # Reconstruct face orientations like the normal STEP reader.
                fixer = ShapeFix_Shape(builder.Value())
                fixer.Perform()
                shape = fixer.Shape()
            row = measure(shape)
            if row["volume"] <= 0:
                # The low-level converter can leave the shell unsewn. Resolve
                # this ID through the complete transfer pipeline, selecting
                # only that BREP in the flat representation in memory.
                key = tag.removeprefix("BREP")
                pattern = (r"(ADVANCED_BREP_SHAPE_REPRESENTATION\s*\(\s*"
                           + QUOTE.pattern + r"\s*,\s*\()([\s,#\d]+)(\))")
                def choose(m):
                    require(key in re.findall(r"#(\d+)", m[2]), "Missing BREP in representation")
                    return m[1] + "#" + key + m[3]
                subset, count = re.subn(pattern, choose, text, flags=re.I)
                require(count == 1, "Expected one flat BREP representation")
                _, selected = read_step(subset)
                require(len(selected) == 1, "Expected one isolated BREP")
                row = selected[0]
            items.append(dict(row, tag=tag))
    return items


def delta(a, b):
    x = a["bbox"]
    y = b.get("optimal_bbox") or b["bbox"]
    center = max(abs(x[i]+x[i+3]-y[i]-y[i+3])/2 for i in range(3))
    box = max(abs(x[i] - y[i]) for i in range(6))
    rel = abs(a["volume"] - b["volume"]) / max(abs(b["volume"]), 1e-12)
    return center, box, rel


def match(measured, expected):
    # A global assignment prevents two repeated details matching the same item.
    def cost(a, b):
        center, box, rel = delta(a, b)
        return center / BOX + box / BOX + rel / REL

    costs = [[cost(a, b) for b in expected] for a in measured]
    rows, cols = linear_sum_assignment(costs)
    return dict(zip(map(int, rows), map(int, cols)))


def check_features(plan, nx, report):
    features = Counter(f["type"] for f in nx["features"])
    require(features and features == nx["counts"], "Feature rows differ from NX counts")
    report["features"] = dict(sorted(features.items()))
    line = re.search(r"^Required features\s*:\s*(.+)$", plan, re.M | re.I)
    require(line, "PLAN.md lacks the Required features line")
    required = [s.strip().strip(chr(96)) for s in line[1].split(",")]
    report["required_features"] = required
    missing = [k for k in required if k.upper() not in {f.upper() for f in features}]
    require(not missing, "Missing planned NX features: " + ", ".join(missing))
    require(any(re.search("EXTRU|REVOL|SHELL|BLEND|SWEEP|SWEPT", t, re.I) for t in features),
            "No design features in NX census")
    require(nx.get("result") == "PASS" and not nx.get("feature_errors"), "NX journal did not pass")
    if "sketches" in nx:
        sketches = nx["sketches"]
        report["sketch_count"] = len(sketches)
        require(all(s["dof"] == 0 and s["status"] == "WellConstrained" for s in sketches.values()),
                "Unconstrained sketches in NX journal")


def collisions(solids, report):
    contacts, penetrations, errors = [], [], []
    n = len(solids)
    checks = report["collision_check"] = {
        "pairs": n*(n-1)//2, "bbox_candidates": 0, "boolean_checks": 0,
        "contacts": contacts, "penetrations": penetrations, "errors": errors,
    }
    for a, b in itertools.combinations(solids, 2):
        x, y = a["bbox"], b["bbox"]
        depth = min(min(x[i+3], y[i+3]) - max(x[i], y[i]) for i in range(3))
        if depth < -CONTACT:
            continue
        checks["bbox_candidates"] += 1
        pair = [a["name"], b["name"]]
        try:
            # Reuse the intersection curves for overlap and point/edge/face
            # contacts. Also check containment when there is no section curve.
            checks["boolean_checks"] += 1
            x_shape, y_shape = a["shape"], b["shape"]
            filler = BOPAlgo_PaveFiller()
            filler.AddArgument(x_shape)
            filler.AddArgument(y_shape)
            filler.SetRunParallel(True)
            filler.SetNonDestructive(True)
            filler.Perform()
            require(not filler.HasErrors(), "Intersection failed")
            common = BRepAlgoAPI_Common(x_shape, y_shape, filler)
            require(common.IsDone(), "Common volume evaluation failed")
            v = volume(common.Shape())
            require(math.isfinite(v) and v >= -OVERLAP, "Invalid common volume")
            if v > OVERLAP:
                penetrations.append({"pair": pair, "volume_mm3": round(v, 9)})
            else:
                section = BRepAlgoAPI_Section(x_shape, y_shape, filler)
                require(section.IsDone(), "Section evaluation failed")
                if TopExp_Explorer(section.Shape(), TopAbs_VERTEX).More() or v > 0:
                    contacts.append({"pair": pair, "volume_mm3": round(v, 9)})
        except Exception as error:
            errors.append({"pair": pair, "error": str(error)})
    if errors or penetrations:
        report["failures"].append(f"{len(penetrations)} penetrations, {len(errors)} pair errors")


def audit(text, filename, nx, report):
    expected = nx["bodies"]
    if nx.get("untranslated"):
        report["untranslated"] = nx["untranslated"]
    require(expected and len({b["name"] for b in expected}) == len(expected), "Non-unique NX names")
    ids = {m[2]: m[3] for m in BREP.finditer(text)}
    tags = {key: "BREP" + key for key in ids}
    reader, solids = read_step(rename(text, tags))
    report.update(units="mm", import_precision_mm=1e-6, solids=len(solids), expected=len(expected), breps=len(ids),
                  bbox_mm=[round((min if k < 3 else max)(a["bbox"][k] for a in solids), 6)
                           for k in range(6)])
    assignment = match(solids, expected)
    rows = report["bodies"] = []
    failures = report["failures"]
    if len(solids) != len(expected) or len(ids) != len(solids):
        failures.append("STEP entity, transferred solid and NX counts differ")
    for i, a in enumerate(solids):
        a["name"] = f"unmatched-{i+1}"
        if i not in assignment:
            continue
        b = expected[assignment[i]]
        a["name"] = b["name"]
        center, box, rel = delta(a, b)
        valid = BRepCheck_Analyzer(a["shape"]).IsValid() and a["volume"] > 0
        row = {"name": a["name"], "valid": valid, "volume_mm3": round(a["volume"], 7),
               "bbox_mm": [round(x, 6) for x in a["bbox"]], "volume_rel_error": round(rel, 10),
               "center_max_error_mm": round(center, 7), "bbox_max_error_mm": round(box, 7)}
        if b.get("optimal_bbox"):
            row["bbox_reference"] = "optimal"
            row["raw_nx_bbox_delta_mm"] = round(max(abs(x-y) for x,y in zip(a["bbox"], b["bbox"])), 6)
        rows.append(row)
        if not valid or box > BOX or rel > REL:
            failures.append("STEP body verification failed for " + a["name"])
    if not failures:
        for a in solids:
            matches = [b["name"] for b in expected
                       if delta(a, b)[1] <= BOX and delta(a, b)[2] <= REL]
            if len(matches) != 1:
                failures.append("Ambiguous geometric match: " + ", ".join(matches))
    verified = not failures
    collisions(solids, report)
    require(verified, "Unverified body mapping")
    header = re.search(r"FILE_SCHEMA\s*\(([^;]+)\)\s*;", text, re.I)
    require(header, "Missing STEP schema")
    schema = header[1].upper()
    if "AP242" in schema:
        report["schema"] = "AP242"
    elif "AUTOMOTIVE_DESIGN" in schema or "AP214" in schema:
        report["schema"] = "AP214"
    else:
        raise ValueError("Expected AP242 or AP214")
    journal_schema = nx.get("readback", {}).get("schema")
    require(not journal_schema or journal_schema == report["schema"], "NX readback schema differs")
    entities = identify(reader, text)
    require(len(entities) == len(ids), "Unexpected manifold entity count")
    names = {}
    for i, j in match(entities, solids).items():
        e, a = entities[i], solids[j]
        _, db, dv = delta(e, a)
        require(db <= BOX and dv <= REL, "Unresolved STEP entity for " + a["name"])
        key = e["tag"].removeprefix("BREP")
        require(key in ids and key not in names, "Unexpected BREP marker")
        names[key] = a["name"]
        rows[j]["entity"] = "#" + key
    cleaned = clean_metadata(rename(text, names), filename)
    require({m[2]: m[3][1:-1].replace("''", "'") for m in BREP.finditer(cleaned)} == names,
            "Final STEP labels differ from NX")
    # Re-read the exact publication bytes and verify the geometry again.
    _, final = read_step(cleaned)
    require(len(final) == len(solids), "Solid count changed after metadata cleanup")
    for i, j in match(final, solids).items():
        _, db, dv = delta(final[i], solids[j])
        require(db < 1e-7 and dv < 1e-8, "Geometry changed during metadata cleanup")
    return cleaned.encode("ascii")


def main(step, result, review):
    require(len({p.resolve() for p in (step, result, review)}) == 3, "Specify three distinct paths")
    report = {"result": "FAIL", "ocp": OCP.__version__, "failures": [],
              "limits": {"bbox_mm": BOX, "volume_rel": REL, "bbox_prefilter_mm": CONTACT, "common_mm3": OVERLAP}}
    nx = {}
    try:
        nx = json.loads(result.read_text(encoding="utf-8-sig"))
        original = step.read_bytes()
        output = audit(original.decode("latin-1"), step.name, nx, report)
        if output != original:
            with tempfile.NamedTemporaryFile(dir=step.parent, delete=False) as tmp:
                tmp.write(output)
            Path(tmp.name).replace(step)
        report["sha256"] = hashlib.sha256(step.read_bytes()).hexdigest()
    except Exception as error:
        report["failures"].append(f"{type(error).__name__}: {error}")
    try:
        dirs = [result.parent, step.parent, Path(__file__).parent]
        plans = [p / "PLAN.md" for p in dirs if (p / "PLAN.md").is_file()]
        require(plans, "PLAN.md not found")
        check_features(plans[0].read_text(encoding="utf-8-sig"), nx, report)
    except Exception as error:
        report["failures"].append(f"{type(error).__name__}: {error}")
    if not report["failures"]:
        report["result"] = "PASS"
    review.write_text(json.dumps(report, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(report["result"], report["failures"])
    return int(report["result"] != "PASS")


if __name__ == "__main__":
    if len(sys.argv) != 4:
        sys.exit("Usage: review_step.py model.step result.json review.json")
    sys.exit(main(*map(Path, sys.argv[1:])))
