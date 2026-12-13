"""Read a labelled flat mm STEP and sample Sedef service motions with OCP 8.

    python motion.py Sedef-02.step motion.json

The locked angle is zero. Positive overtravel is a separate interference probe.
"""
import hashlib
import json
import math
from pathlib import Path
import sys

import OCP
from OCP.Bnd import Bnd_Box
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common
from OCP.BRepBndLib import BRepBndLib
from OCP.BRepExtrema import BRepExtrema_DistShapeShape
from OCP.BRepGProp import BRepGProp
from OCP.GProp import GProp_GProps
from OCP.IFSelect import IFSelect_RetDone
from OCP.Interface import Interface_Static
from OCP.STEPControl import STEPControl_Reader
from OCP.StepShape import StepShape_ManifoldSolidBrep
from OCP.StepToTopoDS import StepToTopoDS_Builder
from OCP.BRep import BRep_Tool
from OCP.BRepCheck import BRepCheck_Analyzer
from OCP.TopAbs import TopAbs_FACE, TopAbs_SOLID, TopAbs_VERTEX
from OCP.TopoDS import TopoDS
from OCP.TopExp import TopExp_Explorer
from OCP.TopLoc import TopLoc_Location
from OCP.collections import Sequence_TCollection_AsciiString as Strings
from OCP.gp import gp_Ax1, gp_Dir, gp_Pnt, gp_Trsf, gp_Vec

EPS = 1e-5  # report common solid volume above this many cubic millimetres
HANDLE = "OD-G10"
PIVOT = (0, 0, 32)
GROUP = ("OD-G01", "OD-G04", "S01_Mantle", "S14_Collar", "S15_Lip")
TRAY = ("S09_Collector", "S10_Grate", *("S21_Stop_"+str(i) for i in range(1,5)))
TANK = ("S07_Reservoir", "S08_TankCap","S20_TankFloor")


def vertex_box(shape):
    points = []
    it = TopExp_Explorer(shape, TopAbs_VERTEX)
    while it.More():
        points.append(BRep_Tool.Pnt_s(TopoDS.Vertex(it.Current())).Coord())
        it.Next()
    return [fn(col) for fn in (min, max) for col in zip(*points)]


def read(path):
    reader = STEPControl_Reader()
    if not (Interface_Static.SetIVal_s("read.precision.mode", 1) and
            Interface_Static.SetRVal_s("read.precision.val", 1e-6)):
        raise ValueError("STEP import precision unavailable")
    if reader.ReadFile(str(path)) != IFSelect_RetDone or not reader.TransferRoots():
        raise ValueError("STEP transfer failed")
    units = Strings()
    reader.FileUnits(units, Strings(), Strings())
    if not units.Length() or any(units.Value(i+1).ToCString().lower() not in
                                 ("mm", "millimeter", "millimetre") for i in range(units.Length())):
        raise ValueError("Expected mm")
    step, transfer = reader.StepModel(), reader.WS().TransferReader()
    # Entity-level transfer can precede STEP healing. Use only its vertex
    # fingerprint to associate a name with a fully transferred solid.
    solids = []
    it = TopExp_Explorer(reader.OneShape(), TopAbs_SOLID)
    while it.More():
        solids.append((vertex_box(it.Current()), it.Current()))
        it.Next()
    shapes = {}
    keys = {n.upper(): n for n in (*GROUP, *TRAY, *TANK)}
    for i in range(1, step.NbEntities() + 1):
        entity = step.Value(i)
        if not isinstance(entity, StepShape_ManifoldSolidBrep):
            continue
        name = entity.Name().ToCString()
        name = keys.get(name.upper(), name)
        if not name or name in shapes:
            raise ValueError("Run the name and geometry review before motion.py")
        shape = transfer.ShapeResult(entity)
        if shape.IsNull():
            builder = StepToTopoDS_Builder()
            builder.Init(entity, transfer.TransientProcess())
            if not builder.IsDone():
                raise ValueError("Cannot extract " + name)
            shape = builder.Value()
        stamp = vertex_box(shape)
        candidates = [s for b, s in solids if max(abs(x-y) for x, y in zip(b, stamp)) < 0.01]
        if len(candidates) != 1 or any(candidates[0].IsSame(s) for s in shapes.values()):
            raise ValueError("Unresolved label " + name)
        shapes[name] = candidates[0]

    if len(shapes) != len(solids):
        raise ValueError("B-rep name and solid counts differ")
    missing = set((HANDLE, *GROUP, *TRAY, *TANK)) - shapes.keys()
    if missing:
        raise ValueError("Missing labels " + str(sorted(missing)))
    return shapes


def bounds(shape):
    box = Bnd_Box()
    BRepBndLib.AddOptimal_s(shape, box, False, False)
    return box.CornerMin().Coord() + box.CornerMax().Coord()


def union(boxes):
    boxes = list(boxes)
    return [(min if i < 3 else max)(b[i] for b in boxes) for i in range(6)]


def gap(a, b):
    # Positive means a separating axis, negative means overlapping boxes only.
    return max(max(a[i] - b[i+3], b[i] - a[i+3]) for i in range(3))


def common(a, b):
    op = BRepAlgoAPI_Common(a, b)
    if not op.IsDone():
        gap_test = BRepExtrema_DistShapeShape(a, b)
        if gap_test.IsDone() and gap_test.Value() > 1e-6:
            return 0
        raise ArithmeticError("Boolean common failed")
    props = GProp_GProps()
    BRepGProp.VolumeProperties_s(op.Shape(), props, 1e-8, True, False)
    v = props.Mass()
    if not math.isfinite(v) or v < -EPS:
        raise ArithmeticError("Invalid intersection volume")
    return max(0, v)


def face_bounds(shape):
    it = TopExp_Explorer(shape, TopAbs_FACE)
    while it.More():
        yield bounds(it.Current())
        it.Next()


def slide(shapes, boxes, names, axis, distance):
    # Screen the entire path by swept boxes. Subdivide a large fixed body's
    # surface into its face boxes to handle the open bay below the canopy.
    group = union(boxes[k] for k in names)
    swept = group[:]
    swept[axis+3] += distance
    supports, ruled_out, candidates = [], [], []
    for key, b in boxes.items():
        if key in names:
            continue
        if gap(swept, b) > 0:
            continue
        if gap(swept, b) >= -1e-6:
            supports.append(key)
        elif min(gap(swept, f) for f in face_bounds(shapes[key])) > 0:
            # Initial common must also be zero to rule out containment.
            if any(common(shapes[k], shapes[key]) > EPS for k in names):
                raise ValueError("Component inside " + key)
            ruled_out.append(key)
        else:
            candidates.append(key)
    hits = []
    for key in candidates:
        for t in sorted(set(range(0,distance+1,5)) | set(range(min(5,distance)+1))):
            tr = gp_Trsf()
            tr.SetTranslation(gp_Vec(*(t if i == axis else 0 for i in range(3))))
            for k in names:
                v = common(shapes[k].Moved(TopLoc_Location(tr)), shapes[key])
                if v > EPS:
                    hits.append(dict(pair=[k, key], travel_mm=t, common_mm3=v))
    return dict(parts=names, travel_mm=distance, direction="+" + "XYZ"[axis],
                swept_bbox_mm=swept, box_contact_within_1e_6_mm=supports,
                fixed_face_box_exclusions=ruled_out, sampled_every_5_mm=candidates,
                interferences=hits, assembly_service_bbox_mm=union([swept, *boxes.values()]))


def run(path):
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    from neutral import load
    shapes={k:x['shape'] for k,x in load(path.parent).items()}
    invalid = [k for k, s in shapes.items() if not BRepCheck_Analyzer(s).IsValid()]
    if invalid:
        raise ValueError("Invalid motion geometry: " + str(invalid))
    boxes = {k: bounds(s) for k, s in shapes.items()}
    body = union(b for k, b in boxes.items() if k != HANDLE)
    locked = union(boxes.values())
    fixed_gaps = {}
    for name in GROUP[2:]:
        d = BRepExtrema_DistShapeShape(shapes[HANDLE], shapes[name])
        if not d.IsDone() or not math.isfinite(d.Value()):
            raise ArithmeticError("Distance failed for " + name)
        fixed_gaps[name] = d.Value()
    trim_contact = any(d < 1e-6 for d in fixed_gaps.values())
    axis = gp_Ax1(gp_Pnt(*PIVOT), gp_Dir(0, 1, 0))
    samples, hits, beyond = [], [], []
    for angle in range(-55, 11, 5):
        tr = gp_Trsf()
        tr.SetRotation(axis, math.radians(angle))
        moved = shapes[HANDLE].Moved(TopLoc_Location(tr))
        box, measures = bounds(moved), {}
        for name, shape in shapes.items():
            if name == HANDLE or (name not in GROUP and gap(box, boxes[name]) > 0):
                continue
            try:
                v = common(moved, shape)
            except ArithmeticError as exc:
                raise ArithmeticError(f"{name} at {angle} degrees") from exc
            measures[name] = v
            if v > EPS:
                (beyond if angle > 0 else hits).append(
                    dict(angle_deg=angle, other=name, common_mm3=v))
        samples.append(dict(angle_deg=angle, handle_bbox_mm=box, common_mm3=measures))
    # Release locating pins before translating the tray.
    lift = slide(shapes,boxes,TRAY,1,5)
    lifted=gp_Trsf()
    lifted.SetTranslation(gp_Vec(0,5,0))
    raised={k:(s.Moved(TopLoc_Location(lifted)) if k in TRAY else s) for k,s in shapes.items()}
    tray = slide(raised,{k:bounds(s) for k,s in raised.items()},TRAY,2,145)
    tray["initial_lift"]=lift
    tray["interferences"]+=lift["interferences"]
    tank = slide(shapes, boxes, TANK, 1, 255)
    service = union([locked, tray["swept_bbox_mm"], tank["swept_bbox_mm"]])
    return dict(
        sha256=digest, ocp=OCP.__version__, import_precision_mm=1e-6, valid_solids=len(shapes),
        body_bbox_mm=body, locked_bbox_mm=locked, axis="+Y", pivot_mm=PIVOT,
        combined_service_bbox_mm=service,
        combined_service_width_depth_height_mm=[service[i+3]-service[i] for i in (0, 2, 1)],
        vertical_gap_to_grate_mm=boxes[HANDLE][1] - boxes[TRAY[1]][4],
        operating_sweep_bbox_mm=union([body] + [s["handle_bbox_mm"] for s in samples
                                                if s["angle_deg"] <= 0]),
        locked_trim_clearance_mm=fixed_gaps,
        common_limit_mm3=EPS, samples=samples, interferences_to_lock=hits,
        positive_overtravel_interferences=beyond, tray=tray, tank=tank,
        result="REVIEW" if hits or trim_contact or tray["interferences"] or tank["interferences"]
               else "CLEAR_AT_SAMPLED_SERVICE_POSES",
        limits=[
            "Fixed-height rotation from -55 to 0 degrees, sampled every 5 degrees. "
            "+5 and +10 are separate overtravel probes beyond the lock.",
            "No continuous rotation, axial insertion or bayonet retention proof.",
            "Axis-aligned boxes or a positive B-rep distance exclude separated pairs. Zero common volume can include contact.",
            "Lift tray 5 mm then pull forward. Tank lifts vertically. Hoses disconnected. "
            "No allowance for hands, motion of hoses, flex, tolerances or manufacturing error.",
        ])


def rounded(data):
    if isinstance(data, dict):
        return {k: rounded(v) for k, v in data.items()}
    if isinstance(data, (list, tuple)):
        return [rounded(v) for v in data]
    return round(data, 8) if isinstance(data, float) else data


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("Usage: python motion.py model.step motion.json")
    source, destination = map(Path, sys.argv[1:])
    if source.resolve() == destination.resolve():
        sys.exit("Use distinct input and output paths")
    report = rounded(run(source))
    destination.write_text(json.dumps(report, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(report["result"], report["interferences_to_lock"], report["positive_overtravel_interferences"])
    sys.exit(int(report["result"] == "REVIEW"))
