"""Place OD-H24 beside Sedef-02 as a separate reference and check static gaps.

Run with the same environment as review_step.py:
    python flowmeter.py REPO_ROOT DIRECTORY_WITH_STEP_AND_RESULT
"""
import hashlib
import json
import math
from pathlib import Path
import sys

import OCP
from OCP.BRepCheck import BRepCheck_Analyzer
from OCP.BRepExtrema import BRepExtrema_DistShapeShape

import prepare
import review_step as review


def box_distance(a, b):
    """Euclidean lower bound from axis-aligned boxes in machine coordinates."""
    return math.hypot(*(max(0, a[i]-b[i+3], b[i]-a[i+3]) for i in range(3)))


def main(repo, folder):
    key = "OD-H24"
    product = folder / "Sedef-02.step"
    nx = json.loads((folder / "result.json").read_text(encoding="utf-8-sig"))
    expected = nx["bodies"]
    review.require(len({b["name"] for b in expected}) == len(expected) == 35,
                   "Expected the 35-body NX release")
    review.require(all(b["name"] != key for b in expected), "Flowmeter already installed")

    # Keep the proposed centre and orientation from the donor extraction.
    parts = {key: prepare.extract(repo / prepare.BASE)[key]}
    step = folder / (key + "-reference.step")
    prepare.export(parts, step)
    text = review.clean_metadata(step.read_bytes().decode("ascii"), step.name)
    text = text.replace("'OD-000 donors'", "'OD-H24 reference'")
    step.write_bytes(text.encode("ascii"))
    prepare.check(step, parts)
    _, (flow,) = review.read_step(text)
    review.require(BRepCheck_Analyzer(flow["shape"]).IsValid(), "Invalid flowmeter")
    review.require([m[3] for m in review.BREP.finditer(text)] == ["'OD-H24'"], "Wrong label")

    data = product.read_bytes()
    _, assembly = review.read_step(data.decode("latin-1"))
    assignment = review.match(assembly, expected)
    review.require(len(assignment) == len(assembly) == len(expected), "Assembly count mismatch")
    candidates = []
    for i, j in assignment.items():
        body, record = assembly[i], expected[j]
        _, db, dv = review.delta(body, record)
        review.require(db <= review.BOX and dv <= review.REL, "Geometry mismatch " + record["name"])
        review.require(BRepCheck_Analyzer(body["shape"]).IsValid(), "Invalid " + record["name"])
        candidates.append((box_distance(body["bbox"], flow["bbox"]), record["name"], body))

    best, nearest, measurements = math.inf, None, []
    for lower, name, body in sorted(candidates):
        # Only prune when even the closest box points cannot beat the best gap.
        row = dict(name=name, box_lower_bound_mm=round(lower, 7))
        if lower <= best + 1e-6:
            d = BRepExtrema_DistShapeShape(flow["shape"], body["shape"])
            review.require(d.IsDone() and math.isfinite(d.Value()), "Distance failed " + name)
            row["distance_mm"] = round(d.Value(), 7)
            if d.Value() < best:
                best, nearest = d.Value(), name
        measurements.append(row)
    result = dict(
        name=key, scope="Separate reference only, outside the 35-body NX master.",
        source_sha256=prepare.SHA256, reference_sha256=hashlib.sha256(step.read_bytes()).hexdigest(),
        assembly_sha256=hashlib.sha256(data).hexdigest(), ocp=OCP.__version__,
        centre_mm=prepare.CENTRES[key], bbox_mm=[round(c, 7) for c in flow["bbox"]],
        volume_mm3=round(flow["volume"], 7), nearest=nearest, nearest_distance_mm=round(best, 7),
        result="CLEAR" if best > review.CONTACT else "CONTACT_OR_INTERFERENCE",
        limitations="Static solid geometry only. Mounts, tubing, wire routes, heat and service motion are unverified.",
        checks=measurements,
    )
    (folder / "flowmeter.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(result["result"], nearest, best, result["reference_sha256"])
    return int(best <= review.CONTACT)


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("Usage: python flowmeter.py REPO_ROOT RELEASE_DIRECTORY")
    sys.exit(main(*map(Path, sys.argv[1:])))
