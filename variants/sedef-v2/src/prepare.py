"""Extract and position selected Open Dedica OD-000 components for NX.

Run with cadquery-ocp installed: python prepare.py REPO_ROOT OUTPUT_DIRECTORY
Lengths are mm, volumes mm^3. Machine coordinates are X right, Y up, Z front.
"""
import argparse
import hashlib
import json
import math
from pathlib import Path

from OCP.gp import gp_Ax1, gp_Dir, gp_Pnt, gp_Trsf, gp_Vec
from OCP.Bnd import Bnd_Box
from OCP.BRep import BRep_Builder
from OCP.TopoDS import TopoDS_Compound
from OCP.Interface import Interface_Static
from OCP.BRepBndLib import BRepBndLib
from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
from OCP.BRepCheck import BRepCheck_Analyzer
from OCP.BRepGProp import BRepGProp
from OCP.GProp import GProp_GProps
from OCP.IFSelect import IFSelect_RetDone
from OCP.STEPCAFControl import STEPCAFControl_Reader
from OCP.STEPControl import STEPControl_AsIs, STEPControl_Reader, STEPControl_Writer
from OCP.StepBasic import StepBasic_Product
from OCP.StepShape import StepShape_ManifoldSolidBrep
from OCP.TCollection import TCollection_ExtendedString, TCollection_HAsciiString
from OCP.TDataStd import TDataStd_Name
from OCP.TDF import TDF_Label
from OCP.TDocStd import TDocStd_Document
from OCP.TopAbs import TopAbs_SOLID
from OCP.TopExp import TopExp_Explorer
from OCP.TopLoc import TopLoc_Location
from OCP.XCAFDoc import XCAFDoc_DocumentTool, XCAFDoc_ShapeTool as ST

try:
    from OCP.TDF import TDF_LabelSequence
except ImportError:  # OCCT 8
    from OCP.collections import Sequence_TDF_Label as TDF_LabelSequence


BASE = Path("chassis/OD-000_open_dedica_assembly.step")
SHA256 = "46e32f1bc93c7104065fd005781ef2bae75a9efd734d748954eb7ffcdb2180bf"
# Retain the locked brew group exactly. Position the other donor envelopes
# by their final axis-aligned box centres, preserving installed orientations
# except for a quarter turn of the power board about global Y.
CENTRES = {
    "OD-H01": (0, 47, -84),
    "OD-H11": (-18, 140, -92),
    "OD-H22": (51, 122, -85),
    "OD-H24": (-28, 219, -96),
    "OD-E01": (0, 211, -44),
}
PARTS = ("OD-G01", "OD-G04", "OD-G10", *CENTRES)


def place(name, installed):
    if name not in CENTRES:
        return installed
    transform = gp_Trsf()
    if name == "OD-E01":
        axis = gp_Ax1(gp_Pnt(0, 0, 0), gp_Dir(0, 1, 0))
        transform.SetRotation(axis, math.pi / 2)
    box = Bnd_Box()
    rotated = installed.Moved(TopLoc_Location(transform))
    BRepBndLib.AddOptimal_s(rotated, box, False, False)
    middle = box.CornerMin().XYZ().Added(box.CornerMax().XYZ()).Multiplied(0.5)
    transform.SetTranslationPart(gp_Vec(gp_Pnt(middle), gp_Pnt(*CENTRES[name])))
    return BRepBuilderAPI_Transform(installed, transform, True).Shape()


def solids(shape):
    it = TopExp_Explorer(shape, TopAbs_SOLID)
    while it.More():
        yield it.Current()
        it.Next()


def measure(shape):
    if not BRepCheck_Analyzer(shape).IsValid():
        raise ValueError("Invalid B-rep")
    box = Bnd_Box()
    BRepBndLib.AddOptimal_s(shape, box, False, False)
    corners = box.CornerMin().Coord() + box.CornerMax().Coord()
    props = GProp_GProps()
    BRepGProp.VolumeProperties_s(shape, props, 1e-7, True, False)
    if props.Mass() <= 0:
        raise ValueError("Nonpositive volume")
    return dict(bbox=[round(v, 6) for v in corners], volume=round(props.Mass(), 6))


def extract(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA256:
        raise ValueError("Unreviewed OD-000 revision. Check the source datums first.")
    doc = TDocStd_Document(TCollection_ExtendedString("MDTV-XCAF"))
    reader = STEPCAFControl_Reader()
    reader.SetNameMode(True)
    if reader.ReadFile(str(path)) != IFSelect_RetDone or not reader.Transfer(doc):
        raise ValueError("Failed to load OD-000")
    roots = TDF_LabelSequence()
    XCAFDoc_DocumentTool.ShapeTool_s(doc.Main()).GetFreeShapes(roots)
    found = {}

    def visit(label, parent):
        if ST.IsReference_s(label):
            ref = TDF_Label()
            ST.GetReferredShape_s(label, ref)
            visit(ref, parent.Multiplied(ST.GetLocation_s(label)))
        elif ST.IsAssembly_s(label):
            children = TDF_LabelSequence()
            ST.GetComponents_s(label, children)
            loc = parent.Multiplied(ST.GetLocation_s(label))
            for i in range(1, children.Length() + 1):
                visit(children.Value(i), loc)
        else:
            attr = TDataStd_Name()
            if not label.FindAttribute(TDataStd_Name.GetID_s(), attr):
                return
            name = attr.Get().ToExtString()
            if name not in PARTS:
                return
            if name in found:
                raise ValueError(f"Ambiguous component {name}")
            # Bake the entire occurrence transform into one independent solid.
            solid, = solids(ST.GetShape_s(label))
            loc = parent.Multiplied(solid.Location())
            local = solid.Located(TopLoc_Location())
            found[name] = BRepBuilderAPI_Transform(local, loc.Transformation(), True).Shape()

    for i in range(1, roots.Length() + 1):
        visit(roots.Value(i), TopLoc_Location())
    return {name: place(name, found[name]) for name in PARTS}


def export(shapes, path):
    writer = STEPControl_Writer()
    Interface_Static.SetIVal_s("write.step.assembly", 0)
    Interface_Static.SetIVal_s("write.surfacecurve.mode", 0)
    Interface_Static.SetCVal_s("write.step.schema", "AP214IS")
    writer.Model(True)
    compound, builder = TopoDS_Compound(), BRep_Builder()
    builder.MakeCompound(compound)
    for shape in shapes.values():
        builder.Add(compound, shape)
    if writer.Transfer(compound, STEPControl_AsIs) != IFSelect_RetDone:
        raise ValueError("Transfer failed")
    model = writer.Model()
    labels = iter(shapes)
    for i in range(1, model.NbEntities() + 1):
        entity = model.Value(i)
        if isinstance(entity, StepBasic_Product):
            label = TCollection_HAsciiString("OD-000 donors")
            entity.SetName(label)
            entity.SetId(label)
        elif isinstance(entity, StepShape_ManifoldSolidBrep):
            entity.SetName(TCollection_HAsciiString(next(labels)))
    if list(labels):
        raise ValueError("Missing STEP solids")
    if writer.Write(str(path)) != IFSelect_RetDone:
        raise ValueError("STEP write failed")


def check(path, shapes):
    reader = STEPControl_Reader()
    if reader.ReadFile(str(path)) != IFSelect_RetDone or reader.TransferRoots() != 1:
        raise ValueError("Unexpected exported STEP root count")
    output = []
    restored = list(solids(reader.OneShape()))
    if len(restored) != len(shapes):
        raise ValueError("Unexpected solid count")
    for (name, source), single in zip(shapes.items(), restored):
        ref, saved = measure(source), measure(single)
        if max(abs(a - b) for a, b in zip(ref["bbox"], saved["bbox"])) > 0.001:
            raise ValueError(f"Bounds changed for {name}")
        if abs(ref["volume"] - saved["volume"]) > 1e-5 * ref["volume"]:
            raise ValueError(f"Volume changed for {name}")
        if name in CENTRES:
            bounds = saved["bbox"]
            for i, target in enumerate(CENTRES[name]):
                if abs((bounds[i] + bounds[i+3]) / 2 - target) > 0.001:
                    raise ValueError(f"Incorrect final placement for {name}")
        output.append(dict(name=name, **saved))
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("repo_root", type=Path)
    parser.add_argument("output_directory", type=Path)
    args = parser.parse_args()
    parts = extract(args.repo_root / BASE)
    out = args.output_directory
    out.mkdir(exist_ok=True, parents=True)
    step = out / "donors.step"
    export(parts, step)
    report = check(step, parts)
    (out / "donors.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report))


if __name__ == "__main__":
    main()
