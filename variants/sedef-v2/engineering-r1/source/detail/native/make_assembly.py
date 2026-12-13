"""Create a fixed native assembly from a Sedef NX master, without editing it.

Use the NX 2206 v2 launcher. Journal arguments in order:
master.prt result.json fresh_directory

All new NX files are local deliverables. Do not publish native binary metadata.
"""
import hashlib
import json
import os
from pathlib import Path
import re
import sys
import traceback
from collections import Counter

sys.path.insert(0, os.environ["NXH_DIR"])
import NXOpen.UF
import nxh as h
import nxa as a


ROOT = "Sedef-02-static.prt"
BOUND_TOL = 0.01
VOLUME_TOL = 1e-4


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def label(row):
    name = row["name"]
    require(re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]{0,78}", name),
            "Invalid component identifier")
    return name.upper()


def build(master, journal, folder, report, log):
    nx = json.loads(journal.read_text(encoding="utf-8-sig"))
    require(nx.get("result") == "PASS", "NX master journal did not pass")
    rows = nx["bodies"]
    names = {label(row): row for row in rows}
    require(names and len(rows) == len(names), "Missing or duplicate names")
    require(ROOT[:-4].upper() not in names, "Assembly name conflict")
    require(not list(folder.glob("*.prt")), "Use a fresh directory without NX parts")
    original = digest(master)
    report.update(master_sha256=original, expected=len(names),
                  untranslated=nx.get("untranslated", []),
                  limits={"bbox_mm": BOUND_TOL, "volume_relative": VOLUME_TOL})
    source = h.open_part(str(master), full=True)
    require(not h.LOAD_STATUS, "Master load failed")
    source_bodies = h.solids(source)
    solids = {body.Name.upper(): body for body in source_bodies}
    require(len(solids) == len(source_bodies) and set(names) == set(solids),
            "Master and journal body names differ")
    top, _ = h.top_features(source)
    census = dict(Counter(f.FeatureType for f in top))
    report["source_feature_counts"] = dict(sorted(census.items()))
    require(census == nx["counts"], "Master and journal feature counts differ")
    require(not h.feature_errors(source), "Master contains feature errors")
    os.chdir(folder)
    options = NXOpen.UF.Part.ExportOptions()
    options.NewPart = True
    options.ParamsMode = NXOpen.UF.Part.ExportParamsMode.REMOVE_PARAMS
    options.ExpressionMode = NXOpen.UF.Part.ExportExpMode.COPY_EXP_DEEPLY
    for i, (key,row) in enumerate(names.items(), 1):
        name = row["name"]
        log("Export",i,name)
        path = name + ".prt"
        h.UFS.Part.ExportWithOptions(path,1,[solids[key].Tag],options)
        require(Path(path).is_file(), "Missing export for " + name)
    h.close_all()
    root = folder / ROOT
    assy = a.new_assembly(str(root))
    for i,key in enumerate(sorted(names), 1):
        name = names[key]["name"]
        log("Fix",i,name)
        comp = a.add_component(assy,name + ".prt",name,refset="Entire Part")
        a.fix(assy,comp,"FIX_" + name)
        require(comp.IsFixed, "Unfixed component " + name)
    assy.ModelingViews.WorkView.Fit()
    h.save(assy)
    h.close_all()

    log("Reopen", ROOT)
    assy = h.open_part(str(root),full=True)
    require(not h.LOAD_STATUS, "Some components could not be loaded")
    children = list(assy.ComponentAssembly.RootComponent.GetChildren())
    a.load_fully(children)
    require(len(children) == len(names), "Component count differs")
    require(not h.solids(assy), "Unexpected duplicate solids at assembly root")
    require(not h.feature_errors(assy), "Assembly contains feature errors")
    checked = report["components"] = []
    seen = set()
    for i,comp in enumerate(children, 1):
        key = comp.Name.upper()
        log("Check",i,key)
        require(key in names and key not in seen, "Unknown or duplicate occurrence " + key)
        seen.add(key)
        source_row = names[key]
        prototype = comp.Prototype
        filename = source_row["name"] + ".prt"
        require(Path(prototype.FullPath).resolve() == (folder/filename).resolve(),
                "Incorrect prototype " + key)
        bodies = h.solids(prototype)
        require(len(bodies)==1 and bodies[0].Name.upper()==key, "Wrong body " + key)
        body = bodies[0]
        occurrence = a.occ(comp,body)
        origin,rotation = a.frame(comp)
        require(origin==[0,0,0] and rotation==a.IDENT, "Frame moved on " + key)
        require(comp.IsFixed and a.dof(comp)==[0,0], "Constraint failed on " + key)
        require(not body.IsBlanked and not comp.IsSuppressed, "Hidden component " + key)
        require(h.body_ok(prototype,body), "Geometry check failed on " + key)
        box = h.bbox(occurrence)
        db = max(abs(x-y) for x,y in zip(box,source_row["bbox"]))
        v = h.volume(prototype,body)
        dv = abs(v/source_row["volume"] - 1)
        checked.append(dict(name=source_row["name"],file=filename,occurrence=comp.Name,
                            bbox_mm=box,volume_mm3=round(v,8),volume_rel_error=round(dv,11),
                            bbox_max_error_mm=round(db,7)))
        require(db <= BOUND_TOL and dv <= VOLUME_TOL, "Measurements differ on " + key)
    require(seen == set(names), "Incomplete reopened assembly")
    h.close_all()
    require(original == digest(master), "Source hash changed")
    report.update(result="PASS",root=ROOT,source_unchanged=True,unit="mm",
                  fixed=len(children),reopened=len(checked),identity_transforms=len(children),
                  max_volume_relative_error=max(r["volume_rel_error"] for r in checked),
                  max_bbox_error_mm=max(r["bbox_max_error_mm"] for r in checked))


if __name__=="__main__":
    master,journal,folder = [Path(p).resolve() for p in sys.argv[1:4]]
    folder.mkdir(parents=True,exist_ok=True)
    report = {"result":"FAIL"}
    with (folder/"progress.txt").open("w",encoding="utf-8") as stream:
        def log(*items):
            print(*items,file=stream,flush=True)
        try:
            build(master,journal,folder,report,log)
        except Exception as exc:
            report["error_type"] = type(exc).__name__
            log(traceback.format_exc())
        h.write_json(str(folder/"native-review.json"),report)
        log(report["result"])
