"""
XOOL Coffee · XC-01 (Rev 2) — Parametric Fusion 360 Master Assembly Builder
Builds the complete XOOL Coffee orange-spine espresso machine around genuine
Open Dedica OD-000 donor components (EC685 internals), with real 3D vector
XOOL logo geometry imported from SVG.

Coordinate Frame (matches Open Dedica OD-000):
  +X = Right, +Y = Up, +Z = Forward (toward operator)
  Counter surface: Y = -14.0 mm
  Group head datum (OD-G01 / OD-G04 / OD-G10): preserved at exact OD-000 transform,
  vertical axis through (X=0, Z=32.0 mm).
  All Fusion internal API values are in centimeters (MM = 0.1).
"""
import math
import adsk.core
import adsk.fusion

MM = 0.1  # 1 mm in Fusion cm
import os
REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
OD000_STEP = os.path.join(REPO_ROOT, "chassis", "OD-000_open_dedica_assembly.step")
LOGO_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "assets"))


def pt(x_mm, y_mm, z_mm):
    return adsk.core.Point3D.create(x_mm * MM, y_mm * MM, z_mm * MM)


def sk_pt(sketch, x_mm, y_mm, z_mm):
    return sketch.modelToSketchSpace(pt(x_mm, y_mm, z_mm))


def get_or_create_appearance(app, design, name, base_name, rgb=None):
    existing = design.appearances.itemByName(name)
    if existing:
        return existing
    lib = app.materialLibraries.itemByName("Fusion Appearance Library")
    base = lib.appearances.itemByName(base_name)
    if not base:
        for i in range(lib.appearances.count):
            a = lib.appearances.item(i)
            if "Paint" in a.name or "Plastic" in a.name:
                base = a
                break
    copied = design.appearances.addByCopy(base, name)
    if rgb is not None:
        r, g, b = rgb
        for i in range(copied.appearanceProperties.count):
            prop = copied.appearanceProperties.item(i)
            if prop.objectType == adsk.core.ColorProperty.classType():
                cp = adsk.core.ColorProperty.cast(prop)
                if any(k in cp.id.lower() or k in cp.name.lower() for k in ["color", "albedo", "diffuse", "tint"]):
                    if "specular" not in cp.id.lower() and "emissive" not in cp.id.lower():
                        cp.value = adsk.core.Color.create(r, g, b, 255)
    return copied


def set_body_appearance(body, appearance):
    if body and appearance:
        body.appearance = appearance


def add_comp(root, name):
    occ = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
    comp = occ.component
    comp.name = name
    return occ, comp


def offset_plane(comp, base_plane, offset_mm):
    pi = comp.constructionPlanes.createInput()
    pi.setByOffset(base_plane, adsk.core.ValueInput.createByReal(offset_mm * MM))
    return comp.constructionPlanes.add(pi)


def add_poly_lines(sketch, pts_mm):
    lines = sketch.sketchCurves.sketchLines
    spts = [sk_pt(sketch, x, y, z) for (x, y, z) in pts_mm]
    created = []
    n = len(spts)
    for i in range(n):
        created.append(lines.addByTwoPoints(spts[i], spts[(i + 1) % n]))
    return created


def add_rounded_rect_on_xy(sketch, x0, x1, y0, y1, z_mm, r_mm):
    lines = sketch.sketchCurves.sketchLines
    arcs = sketch.sketchCurves.sketchArcs
    r = min(r_mm, (x1 - x0) * 0.45, (y1 - y0) * 0.45)
    if r <= 0.01:
        add_poly_lines(sketch, [(x0, y0, z_mm), (x1, y0, z_mm), (x1, y1, z_mm), (x0, y1, z_mm)])
        return
    lines.addByTwoPoints(sk_pt(sketch, x0 + r, y0, z_mm), sk_pt(sketch, x1 - r, y0, z_mm))
    lines.addByTwoPoints(sk_pt(sketch, x1, y0 + r, z_mm), sk_pt(sketch, x1, y1 - r, z_mm))
    lines.addByTwoPoints(sk_pt(sketch, x1 - r, y1, z_mm), sk_pt(sketch, x0 + r, y1, z_mm))
    lines.addByTwoPoints(sk_pt(sketch, x0, y1 - r, z_mm), sk_pt(sketch, x0, y0 + r, z_mm))
    d = r * (1.0 - math.sqrt(0.5))
    arcs.addByThreePoints(sk_pt(sketch, x1 - r, y0, z_mm), sk_pt(sketch, x1 - d, y0 + d, z_mm), sk_pt(sketch, x1, y0 + r, z_mm))
    arcs.addByThreePoints(sk_pt(sketch, x1, y1 - r, z_mm), sk_pt(sketch, x1 - d, y1 - d, z_mm), sk_pt(sketch, x1 - r, y1, z_mm))
    arcs.addByThreePoints(sk_pt(sketch, x0 + r, y1, z_mm), sk_pt(sketch, x0 + d, y1 - d, z_mm), sk_pt(sketch, x0, y1 - r, z_mm))
    arcs.addByThreePoints(sk_pt(sketch, x0, y0 + r, z_mm), sk_pt(sketch, x0 + d, y0 + d, z_mm), sk_pt(sketch, x0 + r, y0, z_mm))


def add_rounded_rect_on_xz(sketch, x0, x1, z0, z1, y_mm, r_mm):
    lines = sketch.sketchCurves.sketchLines
    arcs = sketch.sketchCurves.sketchArcs
    r = min(r_mm, (x1 - x0) * 0.45, (z1 - z0) * 0.45)
    if r <= 0.01:
        add_poly_lines(sketch, [(x0, y_mm, z0), (x1, y_mm, z0), (x1, y_mm, z1), (x0, y_mm, z1)])
        return
    lines.addByTwoPoints(sk_pt(sketch, x0 + r, y_mm, z0), sk_pt(sketch, x1 - r, y_mm, z0))
    lines.addByTwoPoints(sk_pt(sketch, x1, y_mm, z0 + r), sk_pt(sketch, x1, y_mm, z1 - r))
    lines.addByTwoPoints(sk_pt(sketch, x1 - r, y_mm, z1), sk_pt(sketch, x0 + r, y_mm, z1))
    lines.addByTwoPoints(sk_pt(sketch, x0, y_mm, z1 - r), sk_pt(sketch, x0, y_mm, z0 + r))
    d = r * (1.0 - math.sqrt(0.5))
    arcs.addByThreePoints(sk_pt(sketch, x1 - r, y_mm, z0), sk_pt(sketch, x1 - d, y_mm, z0 + d), sk_pt(sketch, x1, y_mm, z0 + r))
    arcs.addByThreePoints(sk_pt(sketch, x1, y_mm, z1 - r), sk_pt(sketch, x1 - d, y_mm, z1 - d), sk_pt(sketch, x1 - r, y_mm, z1))
    arcs.addByThreePoints(sk_pt(sketch, x0 + r, y_mm, z1), sk_pt(sketch, x0 + d, y_mm, z1 - d), sk_pt(sketch, x0, y_mm, z1 - r))
    arcs.addByThreePoints(sk_pt(sketch, x0, y_mm, z0 + r), sk_pt(sketch, x0 + d, y_mm, z0 + d), sk_pt(sketch, x0 + r, y_mm, z0))


def add_rounded_rect_on_yz(sketch, z0, z1, y0, y1, x_mm, r_mm):
    lines = sketch.sketchCurves.sketchLines
    arcs = sketch.sketchCurves.sketchArcs
    r = min(r_mm, (z1 - z0) * 0.45, (y1 - y0) * 0.45)
    if r <= 0.01:
        add_poly_lines(sketch, [(x_mm, y0, z0), (x_mm, y0, z1), (x_mm, y1, z1), (x_mm, y1, z0)])
        return
    lines.addByTwoPoints(sk_pt(sketch, x_mm, y0, z0 + r), sk_pt(sketch, x_mm, y0, z1 - r))
    lines.addByTwoPoints(sk_pt(sketch, x_mm, y0 + r, z1), sk_pt(sketch, x_mm, y1 - r, z1))
    lines.addByTwoPoints(sk_pt(sketch, x_mm, y1, z1 - r), sk_pt(sketch, x_mm, y1, z0 + r))
    lines.addByTwoPoints(sk_pt(sketch, x_mm, y1 - r, z0), sk_pt(sketch, x_mm, y0 + r, z0))
    d = r * (1.0 - math.sqrt(0.5))
    arcs.addByThreePoints(sk_pt(sketch, x_mm, y0, z1 - r), sk_pt(sketch, x_mm, y0 + d, z1 - d), sk_pt(sketch, x_mm, y0 + r, z1))
    arcs.addByThreePoints(sk_pt(sketch, x_mm, y1 - r, z1), sk_pt(sketch, x_mm, y1 - d, z1 - d), sk_pt(sketch, x_mm, y1, z1 - r))
    arcs.addByThreePoints(sk_pt(sketch, x_mm, y1, z0 + r), sk_pt(sketch, x_mm, y1 - d, z0 + d), sk_pt(sketch, x_mm, y1 - r, z0))
    arcs.addByThreePoints(sk_pt(sketch, x_mm, y0 + r, z0), sk_pt(sketch, x_mm, y0 + d, z0 + d), sk_pt(sketch, x_mm, y0, z0 + r))


def extrude_profile(comp, prof, dist_mm, op=adsk.fusion.FeatureOperations.NewBodyFeatureOperation, symmetric=False, participants=None):
    ext = comp.features.extrudeFeatures
    inp = ext.createInput(prof, op)
    if symmetric:
        # isFullLength=True means total thickness = dist_mm (so ±dist_mm/2)
        inp.setSymmetricExtent(adsk.core.ValueInput.createByReal(dist_mm * MM), True)
    else:
        inp.setDistanceExtent(False, adsk.core.ValueInput.createByReal(dist_mm * MM))
    if participants:
        inp.participantBodies = participants
    return ext.add(inp)


def collect_solid_svg_profiles(sketch):
    profs = [sketch.profiles.item(i) for i in range(sketch.profiles.count)]
    bbs = [p.boundingBox for p in profs]
    selected = adsk.core.ObjectCollection.create()
    for i, p in enumerate(profs):
        if p.profileLoops.count >= 2:
            selected.add(p)
        else:
            b = bbs[i]
            is_hole = False
            for j, pj in enumerate(profs):
                if i == j or pj.profileLoops.count < 2:
                    continue
                bj = bbs[j]
                eps = 1e-4
                if (b.minPoint.x >= bj.minPoint.x - eps and b.maxPoint.x <= bj.maxPoint.x + eps and
                    b.minPoint.y >= bj.minPoint.y - eps and b.maxPoint.y <= bj.maxPoint.y + eps and
                    b.minPoint.z >= bj.minPoint.z - eps and b.maxPoint.z <= bj.maxPoint.z + eps):
                    is_hole = True
                    break
            if not is_hole:
                selected.add(p)
    return selected


def get_occ_world_bb(occ):
    """Compute exact live world BoundingBox3D from an occurrence's proxy BRepBodies."""
    bb = None
    for i in range(occ.bRepBodies.count):
        b_bb = occ.bRepBodies.item(i).boundingBox
        if bb is None:
            bb = b_bb.copy()
        else:
            bb.combine(b_bb)
    return bb


def move_donor_bodies_to(root, occ, target_xyz_mm, rot_axis_world=None, rot_deg=0.0):
    """Move all proxy BRepBodies of a donor occurrence directly in root world space."""
    def apply_world_matrix(m_world):
        bodies = adsk.core.ObjectCollection.create()
        for i in range(occ.bRepBodies.count):
            bodies.add(occ.bRepBodies.item(i))
        if bodies.count > 0:
            mf = root.features.moveFeatures
            mi = mf.createInput2(bodies)
            mi.defineAsFreeMove(m_world)
            mf.add(mi)

    # 1. Optional rotation around current live world BB center
    if rot_axis_world is not None and abs(rot_deg) > 1e-6:
        bb = get_occ_world_bb(occ)
        center = adsk.core.Point3D.create(
            0.5 * (bb.minPoint.x + bb.maxPoint.x),
            0.5 * (bb.minPoint.y + bb.maxPoint.y),
            0.5 * (bb.minPoint.z + bb.maxPoint.z),
        )
        m_rot = adsk.core.Matrix3D.create()
        m_rot.setToRotation(math.radians(rot_deg), rot_axis_world, center)
        apply_world_matrix(m_rot)

    # 2. Translate live world BB center to target_xyz_mm
    bb = get_occ_world_bb(occ)
    dx = target_xyz_mm[0] * MM - 0.5 * (bb.minPoint.x + bb.maxPoint.x)
    dy = target_xyz_mm[1] * MM - 0.5 * (bb.minPoint.y + bb.maxPoint.y)
    dz = target_xyz_mm[2] * MM - 0.5 * (bb.minPoint.z + bb.maxPoint.z)
    if abs(dx) + abs(dy) + abs(dz) > 1e-5:
        m_tr = adsk.core.Matrix3D.create()
        m_tr.translation = adsk.core.Vector3D.create(dx, dy, dz)
        apply_world_matrix(m_tr)


def try_fillet_edges(comp, edges_list, radius_mm):
    if not edges_list:
        return None
    ec = adsk.core.ObjectCollection.create()
    for e in edges_list:
        ec.add(e)
    fi = comp.features.filletFeatures.createInput()
    fi.addConstantRadiusEdgeSet(ec, adsk.core.ValueInput.createByReal(radius_mm * MM), True)
    try:
        return comp.features.filletFeatures.add(fi)
    except Exception as ex:
        print(f"Fillet R{radius_mm} skipped: {ex}")
        return None


def try_chamfer_edges(comp, edges_list, dist_mm):
    if not edges_list:
        return None
    ec = adsk.core.ObjectCollection.create()
    for e in edges_list:
        ec.add(e)
    ci = comp.features.chamferFeatures.createInput2()
    ci.chamferEdgeSets.addEqualDistanceChamferEdgeSet(ec, adsk.core.ValueInput.createByReal(dist_mm * MM), True)
    try:
        return comp.features.chamferFeatures.add(ci)
    except Exception as ex:
        print(f"Chamfer {dist_mm} skipped: {ex}")
        return None


def run(_context: str):
    app = adsk.core.Application.get()

    # Close any previous unsaved XOOL-Coffee-XC01 / OD-000 documents cleanly
    docs_to_close = []
    for i in range(app.documents.count):
        d = app.documents.item(i)
        if "XOOL-Coffee" in d.name or "OD-000" in d.name:
            docs_to_close.append(d)
    for d in docs_to_close:
        try:
            d.close(False)
        except Exception:
            pass

    im = app.importManager
    opts = im.createSTEPImportOptions(OD000_STEP)
    doc = im.importToNewDocument(opts)
    doc.name = "XOOL-Coffee-XC01"
    design = adsk.fusion.Design.cast(app.activeProduct)
    root = design.rootComponent

    # ------------------------------------------------------------------
    # 1. APPEARANCES (Official XOOL Brand Palette — Rich Viewport Contrast)
    # ------------------------------------------------------------------
    app_orange = get_or_create_appearance(app, design, "XOOL_Orange_Satin", "Paint - Enamel Glossy (Red)", (255, 121, 0))
    app_charcoal = get_or_create_appearance(app, design, "XOOL_Graphite_Satin", "Paint - Enamel Glossy (Dark Grey)", (52, 55, 60))
    app_charcoal_deep = get_or_create_appearance(app, design, "XOOL_Obsidian_Matte", "Paint - Enamel Glossy (Dark Grey)", (36, 38, 42))
    app_ivory = get_or_create_appearance(app, design, "XOOL_Ivory_Emblem", "Paint - Enamel Glossy (White)", (248, 246, 240))
    app_steel = get_or_create_appearance(app, design, "XOOL_Stainless_Brushed", "Stainless Steel - Brushed Linear Long")
    app_steel_satin = get_or_create_appearance(app, design, "XOOL_Stainless_Satin", "Stainless Steel - Satin")
    app_smoke = get_or_create_appearance(app, design, "XOOL_Smoked_Reservoir", "Glass (Grey)")
    app_rubber = get_or_create_appearance(app, design, "XOOL_Rubber_Foot", "Plastic - Matte (Black)", (28, 29, 32))
    app_frame = get_or_create_appearance(app, design, "XOOL_Chassis_Steel", "Aluminum - Anodized Rough (Grey)", (78, 84, 92))
    app_amber = get_or_create_appearance(app, design, "XOOL_Amber_LED", "Plastic - Glossy (Red)", (255, 170, 40))

    # ------------------------------------------------------------------
    # 2. REMOVE OD-C00 REFERENCE BOX & PACKAGE GENUINE DONOR INTERNALS
    # ------------------------------------------------------------------
    donor_occs = {}
    to_delete = []
    for i in range(root.occurrences.count):
        occ = root.occurrences.item(i)
        if occ.name.startswith("OD-C00"):
            to_delete.append(occ)
        else:
            for j in range(occ.childOccurrences.count):
                ch = occ.childOccurrences.item(j)
                key = ch.name.split(":")[0]
                donor_occs[key] = ch
    for occ in to_delete:
        occ.deleteMe()

    # Keep OD-G01, OD-G04, OD-G10 at EXACT OD-000 installed datum!
    if "OD-G01" in donor_occs:
        for b in donor_occs["OD-G01"].bRepBodies:
            set_body_appearance(b, app_frame)
    if "OD-G04" in donor_occs:
        for b in donor_occs["OD-G04"].bRepBodies:
            set_body_appearance(b, app_steel_satin)
    if "OD-G10" in donor_occs:
        for b in donor_occs["OD-G10"].bRepBodies:
            set_body_appearance(b, app_charcoal_deep)

    # Relocate internal wet & dry donor parts using real MoveFeatures (zero interference!)
    if "OD-H01" in donor_occs:
        move_donor_bodies_to(root, donor_occs["OD-H01"], (-10.0, 44.0, -113.0))
    if "OD-H11" in donor_occs:
        move_donor_bodies_to(root, donor_occs["OD-H11"], (-16.0, 150.0, -104.0))
    if "OD-H22" in donor_occs:
        move_donor_bodies_to(root, donor_occs["OD-H22"], (-34.0, 40.0, -61.0))
    if "OD-H24" in donor_occs:
        move_donor_bodies_to(root, donor_occs["OD-H24"], (-22.0, 238.0, -110.0))
    if "OD-E01" in donor_occs:
        move_donor_bodies_to(root, donor_occs["OD-E01"], (59.0, 145.0, -90.0))
    if "OD-E02" in donor_occs:
        move_donor_bodies_to(
            root,
            donor_occs["OD-E02"],
            (0.0, 245.0, 52.0),
            rot_axis_world=adsk.core.Vector3D.create(0, 0, 1),
            rot_deg=90.0,
        )

    for k in sorted(donor_occs.keys()):
        bb = get_occ_world_bb(donor_occs[k])
        print(f"  {k}: X=[{bb.minPoint.x*10:.1f},{bb.maxPoint.x*10:.1f}] Y=[{bb.minPoint.y*10:.1f},{bb.maxPoint.y*10:.1f}] Z=[{bb.minPoint.z*10:.1f},{bb.maxPoint.z*10:.1f}]")

    # ------------------------------------------------------------------
    # 3. INTERNAL STRUCTURAL FRAME (Independent Load Path — Zero Shell Load)
    # ------------------------------------------------------------------
    # XC-01 Structural Base Deck (168 x 308 x 6 mm, Y = -6..0)
    _, comp_c01 = add_comp(root, "XC-01_Structural_Base_Deck")
    pl_y_m6 = offset_plane(comp_c01, comp_c01.xZConstructionPlane, -6.0)
    sk = comp_c01.sketches.add(pl_y_m6)
    add_rounded_rect_on_xz(sk, -84.0, 84.0, -218.0, 88.0, -6.0, 8.0)
    f_c01 = extrude_profile(comp_c01, sk.profiles.item(0), 6.0)
    b_c01 = f_c01.bodies.item(0)
    b_c01.name = "XC-01 Structural Base Deck"
    set_body_appearance(b_c01, app_frame)

    # XC-08 Four Vibration-Damping TPU Feet (Y = -14..-6, Ø26 mm)
    _, comp_feet = add_comp(root, "XC-08_Vibration_Feet")
    pl_y_m14 = offset_plane(comp_feet, comp_feet.xZConstructionPlane, -14.0)
    sk_f = comp_feet.sketches.add(pl_y_m14)
    for fx, fz in [(-64.0, 68.0), (64.0, 68.0), (-64.0, -198.0), (64.0, -198.0)]:
        sk_f.sketchCurves.sketchCircles.addByCenterRadius(sk_pt(sk_f, fx, -14.0, fz), 13.0 * MM)
    for idx in range(sk_f.profiles.count):
        ff = extrude_profile(comp_feet, sk_f.profiles.item(idx), 8.0)
        bf = ff.bodies.item(0)
        bf.name = f"XC-08 Foot {idx+1}"
        set_body_appearance(bf, app_rubber)

    # XC-02 Twin Structural Spine Columns (X = -74..-64 and +24..+34, Z = -54..-38, Y = 0..205)
    _, comp_cols = add_comp(root, "XC-02_Spine_Columns")
    sk_col = comp_cols.sketches.add(comp_cols.xZConstructionPlane)
    add_rounded_rect_on_xz(sk_col, -74.0, -64.0, -54.0, -38.0, 0.0, 2.0)
    add_rounded_rect_on_xz(sk_col, 24.0, 34.0, -54.0, -38.0, 0.0, 2.0)
    for idx in range(sk_col.profiles.count):
        fc = extrude_profile(comp_cols, sk_col.profiles.item(idx), 205.0)
        bc = fc.bodies.item(0)
        bc.name = "XC-02L Spine Column Left" if idx == 0 else "XC-02R Spine Column Right"
        set_body_appearance(bc, app_frame)

    # XC-03 Cantilever Group Head Mounting Bridge (Y = 205..215, exact 4xM4 88x88 bolt pattern for OD-G01!)
    _, comp_br = add_comp(root, "XC-03_Group_Mounting_Bridge")
    pl_y205 = offset_plane(comp_br, comp_br.xZConstructionPlane, 205.0)
    sk_br = comp_br.sketches.add(pl_y205)
    add_rounded_rect_on_xz(sk_br, -74.0, 56.0, -54.0, 82.0, 205.0, 6.0)
    for hx, hz, hr in [(-44.0, -12.0, 2.2), (44.0, -12.0, 2.2), (-44.0, 76.0, 2.2), (44.0, 76.0, 2.2), (0.0, 32.0, 16.0)]:
        sk_br.sketchCurves.sketchCircles.addByCenterRadius(sk_pt(sk_br, hx, 205.0, hz), hr * MM)
    best_p = max([sk_br.profiles.item(i) for i in range(sk_br.profiles.count)], key=lambda p: p.areaProperties().area)
    f_br = extrude_profile(comp_br, best_p, 10.0)
    b_br = f_br.bodies.item(0)
    b_br.name = "XC-03 Group Mounting Bridge"
    set_body_appearance(b_br, app_frame)

    # XC-04 Sealed Dry Electronics Dielectric Bulkhead (isolates OD-E01 at X>=40, Y=88..200.5, Z=-143..-38)
    _, comp_dry = add_comp(root, "XC-04_Wet_Dry_Bulkhead")
    pl_z_m143 = offset_plane(comp_dry, comp_dry.xYConstructionPlane, -143.0)
    sk_dry = comp_dry.sketches.add(pl_z_m143)
    add_poly_lines(sk_dry, [
        (36.0, 84.0, -143.0), (79.0, 84.0, -143.0), (79.0, 88.0, -143.0),
        (40.0, 88.0, -143.0), (40.0, 200.5, -143.0), (79.0, 200.5, -143.0),
        (79.0, 204.5, -143.0), (36.0, 204.5, -143.0)
    ])
    f_dry = extrude_profile(comp_dry, sk_dry.profiles.item(0), 105.0)
    b_dry = f_dry.bodies.item(0)
    b_dry.name = "XC-04 Wet-Dry Dielectric Bulkhead"
    set_body_appearance(b_dry, app_charcoal_deep)

    # XC-05 Rear Tank Separation Bulkhead (Z = -147.5..-143.5, X = -79..+79, Y = 0..272)
    _, comp_tb = add_comp(root, "XC-05_Tank_Bulkhead")
    pl_z_m147 = offset_plane(comp_tb, comp_tb.xYConstructionPlane, -147.5)
    sk_tb = comp_tb.sketches.add(pl_z_m147)
    add_rounded_rect_on_xy(sk_tb, -79.0, 79.0, 0.0, 272.0, -147.5, 6.0)
    f_tb = extrude_profile(comp_tb, sk_tb.profiles.item(0), 4.0)
    b_tb = f_tb.bodies.item(0)
    b_tb.name = "XC-05 Tank Thermal Bulkhead"
    set_body_appearance(b_tb, app_charcoal_deep)

    # XC-06 ULKA Pump Isolation Cradle (Y = 0..14 under OD-H01)
    _, comp_pc = add_comp(root, "XC-06_Pump_Cradle")
    sk_pc = comp_pc.sketches.add(comp_pc.xZConstructionPlane)
    add_rounded_rect_on_xz(sk_pc, -68.0, 48.0, -135.0, -91.0, 0.0, 5.0)
    f_pc = extrude_profile(comp_pc, sk_pc.profiles.item(0), 14.0)
    b_pc = f_pc.bodies.item(0)
    b_pc.name = "XC-06 Pump Isolation Cradle"
    set_body_appearance(b_pc, app_rubber)

    # XC-07 Thermoblock High-Temp Stainless Standoffs (4 bosses bridging Z=-143..-130 to OD-H11)
    _, comp_tm = add_comp(root, "XC-07_Thermoblock_Standoff")
    pl_z_m143_tm = offset_plane(comp_tm, comp_tm.xYConstructionPlane, -143.0)
    sk_tm = comp_tm.sketches.add(pl_z_m143_tm)
    for tx in [-37.0, 7.0]:
        for ty in [120.0, 178.0]:
            sk_tm.sketchCurves.sketchCircles.addByCenterRadius(sk_pt(sk_tm, tx, ty, -143.0), 5.0 * MM)
    pc_tm = adsk.core.ObjectCollection.create()
    for idx in range(sk_tm.profiles.count):
        pc_tm.add(sk_tm.profiles.item(idx))
    f_tm = extrude_profile(comp_tm, pc_tm, 12.5)
    for idx in range(f_tm.bodies.count):
        bm = f_tm.bodies.item(idx)
        bm.name = f"XC-07 Thermoblock Standoff {idx+1}"
        set_body_appearance(bm, app_steel_satin)

    # ------------------------------------------------------------------
    # 4. SIGNATURE XOOL ORANGE MONOLITH C-SPINE SHELL (XC-10 — FULL 176 mm WIDTH!)
    # ------------------------------------------------------------------
    _, comp_c10 = add_comp(root, "XC-10_Orange_C_Spine")
    sk_spine = comp_c10.sketches.add(comp_c10.yZConstructionPlane)
    spine_pts = [
        (0.0, -6.0, -224.0),
        (0.0, -6.0, 92.0),
        (0.0, 26.0, 92.0),
        (0.0, 26.0, -34.0),
        (0.0, 194.0, -34.0),
        (0.0, 194.0, 94.0),
        (0.0, 282.0, 94.0),
        (0.0, 282.0, -224.0),
    ]
    sp_lines = add_poly_lines(sk_spine, spine_pts)
    arcs_sp = sk_spine.sketchCurves.sketchArcs
    for i1, i2, r_mm in [
        (7, 0, 14.0),   # rear-bottom corner
        (0, 1, 6.0),    # front-bottom nose
        (2, 3, 12.0),   # inner-lower alcove sweep
        (3, 4, 16.0),   # inner-upper alcove arch
        (4, 5, 6.0),    # brow lower chin
        (5, 6, 14.0),   # brow upper nose
        (6, 7, 18.0),   # rear-top spine sweep
    ]:
        try:
            arcs_sp.addFillet(sp_lines[i1], sp_lines[i1].endSketchPoint.geometry,
                              sp_lines[i2], sp_lines[i2].startSketchPoint.geometry, r_mm * MM)
        except Exception as ex:
            print(f"2D spine fillet ({i1},{i2}) note: {ex}")

    # FULL WIDTH = 176.0 mm (X = -88.0 .. +88.0)!!
    f_spine = extrude_profile(comp_c10, sk_spine.profiles.item(0), 176.0, symmetric=True)
    b_spine = f_spine.bodies.item(0)
    b_spine.name = "XC-10 XOOL Orange C-Spine"

    # 4a0. Base Deck Recess under XC-10 so XC-01 Structural Base Deck (Y=-6..0, X=-84..84, Z=-218..88) seats with 0.000 mm³ overlap!
    pl_cut_base = offset_plane(comp_c10, comp_c10.xZConstructionPlane, -6.5)
    sk_cbase = comp_c10.sketches.add(pl_cut_base)
    add_rounded_rect_on_xz(sk_cbase, -84.2, 84.2, -218.2, 88.2, -6.5, 8.2)
    extrude_profile(comp_c10, sk_cbase.profiles.item(0), 6.6, adsk.fusion.FeatureOperations.CutFeatureOperation, participants=[b_spine])

    # 4a. Machinery Bay Cavity (Z = -148..-38, X = -80..+80, Y = 0..274 — clears XC-05 tank bulkhead & all internal parts!)
    pl_cut_mach = offset_plane(comp_c10, comp_c10.xYConstructionPlane, -148.0)
    sk_cm = comp_c10.sketches.add(pl_cut_mach)
    add_rounded_rect_on_xy(sk_cm, -80.0, 80.0, 0.0, 274.0, -148.0, 6.0)
    extrude_profile(comp_c10, sk_cm.profiles.item(0), 110.0, adsk.fusion.FeatureOperations.CutFeatureOperation, participants=[b_spine])

    # 4b. Rear Water Tank Well (open through top Y = 36..290, X = -76..+76, Z = -218..-148)
    # Note: Tank rests on sealed Y=36 deck so lower rear plinth (Y=0..32) houses IEC mains inlet cleanly!
    pl_cut_tank = offset_plane(comp_c10, comp_c10.xZConstructionPlane, 36.0)
    sk_ct = comp_c10.sketches.add(pl_cut_tank)
    add_rounded_rect_on_xz(sk_ct, -76.0, 76.0, -218.0, -148.0, 36.0, 10.0)
    extrude_profile(comp_c10, sk_ct.profiles.item(0), 260.0, adsk.fusion.FeatureOperations.CutFeatureOperation, participants=[b_spine])

    # 4b2. Rear Lower Mains Plinth Cavity (below tank deck: Y = 0..32, X = -72..+72, Z = -220..-144)
    pl_cut_iec = offset_plane(comp_c10, comp_c10.xYConstructionPlane, -220.0)
    sk_ci = comp_c10.sketches.add(pl_cut_iec)
    add_rounded_rect_on_xy(sk_ci, -72.0, 72.0, 0.0, 32.0, -220.0, 4.0)
    extrude_profile(comp_c10, sk_ci.profiles.item(0), 76.0, adsk.fusion.FeatureOperations.CutFeatureOperation, participants=[b_spine])

    # 4c. Rear Spine Water-Level Sight Window (stadium slot X = -9..+9, Y = 56..244, through rear wall Z = -228..-214)
    pl_cut_sw = offset_plane(comp_c10, comp_c10.xYConstructionPlane, -228.0)
    sk_sw = comp_c10.sketches.add(pl_cut_sw)
    add_rounded_rect_on_xy(sk_sw, -9.0, 9.0, 56.0, 244.0, -228.0, 9.0)
    extrude_profile(comp_c10, sk_sw.profiles.item(0), 16.0, adsk.fusion.FeatureOperations.CutFeatureOperation, participants=[b_spine])

    # 4d. Front Brow Internal Cavity (for OD-G01 flange, XC-03 bridge, OD-E02 UI board: Z = -40..+84, X = -78..+78, Y = 198..274)
    pl_cut_brow = offset_plane(comp_c10, comp_c10.xYConstructionPlane, -40.0)
    sk_cb = comp_c10.sketches.add(pl_cut_brow)
    add_rounded_rect_on_xy(sk_cb, -78.0, 78.0, 198.0, 274.0, -40.0, 6.0)
    extrude_profile(comp_c10, sk_cb.profiles.item(0), 124.0, adsk.fusion.FeatureOperations.CutFeatureOperation, participants=[b_spine])

    # 4e. Group Head Underside Bore (Ø104 mm at X=0, Z=32 through brow chin Y=190..204)
    pl_cut_gh = offset_plane(comp_c10, comp_c10.xZConstructionPlane, 190.0)
    sk_gh = comp_c10.sketches.add(pl_cut_gh)
    sk_gh.sketchCurves.sketchCircles.addByCenterRadius(sk_pt(sk_gh, 0.0, 190.0, 32.0), 52.0 * MM)
    extrude_profile(comp_c10, sk_gh.profiles.item(0), 16.0, adsk.fusion.FeatureOperations.CutFeatureOperation, participants=[b_spine])

    # 4f. Front Brow Recessed Fascia Frame Pocket (Z = +88..+98, X = -77..+77, Y = 202..272, R8)
    # Leaves an unmistakable 11 mm vibrant XOOL Orange bezel framing the dark fascia!
    pl_cut_ff = offset_plane(comp_c10, comp_c10.xYConstructionPlane, 88.0)
    sk_ff = comp_c10.sketches.add(pl_cut_ff)
    add_rounded_rect_on_xy(sk_ff, -77.0, 77.0, 202.0, 272.0, 88.0, 8.0)
    extrude_profile(comp_c10, sk_ff.profiles.item(0), 12.0, adsk.fusion.FeatureOperations.CutFeatureOperation, participants=[b_spine])

    # 4g. Drip Tray Slide-Out Pocket (Z = -32..+96, X = -78..+78, Y = 0..28)
    pl_cut_dt = offset_plane(comp_c10, comp_c10.xYConstructionPlane, -32.0)
    sk_dt = comp_c10.sketches.add(pl_cut_dt)
    add_rounded_rect_on_xy(sk_dt, -78.0, 78.0, 0.0, 28.0, -32.0, 2.0)
    extrude_profile(comp_c10, sk_dt.profiles.item(0), 130.0, adsk.fusion.FeatureOperations.CutFeatureOperation, participants=[b_spine])

    # 4h. Top Cup-Warmer Recessed Well (Y = 276..286, X = -72..+72, Z = -140..+68, R10)
    pl_cut_cw = offset_plane(comp_c10, comp_c10.xZConstructionPlane, 276.0)
    sk_cw = comp_c10.sketches.add(pl_cut_cw)
    add_rounded_rect_on_xz(sk_cw, -72.0, 72.0, -140.0, 68.0, 276.0, 10.0)
    extrude_profile(comp_c10, sk_cw.profiles.item(0), 12.0, adsk.fusion.FeatureOperations.CutFeatureOperation, participants=[b_spine])

    # 4h2. Convection Thermal Chimney Aperture under cup-warmer slots (Y = 272..278, X = -56..+56, Z = -126..-66)
    pl_cut_ch = offset_plane(comp_c10, comp_c10.xZConstructionPlane, 272.0)
    sk_ch = comp_c10.sketches.add(pl_cut_ch)
    add_rounded_rect_on_xz(sk_ch, -56.0, 56.0, -126.0, -66.0, 272.0, 6.0)
    extrude_profile(comp_c10, sk_ch.profiles.item(0), 8.0, adsk.fusion.FeatureOperations.CutFeatureOperation, participants=[b_spine])

    # 4i. Side Armor Recessed Pockets on Left & Right (X = ±83.5 .. ±88.0 -> continuous 14 mm Orange C-Spine!)
    for side_sign in (-1.0, 1.0):
        x_pl = side_sign * 88.0
        pl_s = offset_plane(comp_c10, comp_c10.yZConstructionPlane, x_pl)
        sk_s = comp_c10.sketches.add(pl_s)
        add_rounded_rect_on_yz(sk_s, -208.0, -46.0, 14.0, 266.0, x_pl, 12.0)
        add_rounded_rect_on_yz(sk_s, -32.0, 78.0, 206.0, 266.0, x_pl, 8.0)
        pc_s = adsk.core.ObjectCollection.create()
        for idx in range(sk_s.profiles.count):
            pc_s.add(sk_s.profiles.item(idx))
        extrude_profile(comp_c10, pc_s, -4.5 if side_sign > 0 else 4.5,
                        adsk.fusion.FeatureOperations.CutFeatureOperation, participants=[b_spine])

    # 4i2. Functional Left-Side Thermal Exhaust Opening behind louvers (left -X thermoblock bay only; right +X dry PCB stays sealed!)
    pl_lvent = offset_plane(comp_c10, comp_c10.yZConstructionPlane, -85.0)
    sk_lv_c10 = comp_c10.sketches.add(pl_lvent)
    add_rounded_rect_on_yz(sk_lv_c10, -135.0, -65.0, 164.0, 232.0, -85.0, 4.0)
    extrude_profile(comp_c10, sk_lv_c10.profiles.item(0), 8.0,
                    adsk.fusion.FeatureOperations.CutFeatureOperation, participants=[b_spine])

    # Soften outer side-perimeter silhouette edges of XC-10 with R3.5 mm continuous fillet
    outer_edges = []
    for e in b_spine.edges:
        bb = e.boundingBox
        if abs(abs(bb.minPoint.x * 10) - 88.0) < 0.5 and abs(abs(bb.maxPoint.x * 10) - 88.0) < 0.5:
            ymin, ymax = bb.minPoint.y * 10, bb.maxPoint.y * 10
            zmin, zmax = bb.minPoint.z * 10, bb.maxPoint.z * 10
            if (ymin < 10.0 or ymax > 270.0 or zmin < -212.0 or zmax > 82.0 or (zmin > -40 and ymin < 200)):
                outer_edges.append(e)
    try_fillet_edges(comp_c10, outer_edges, 3.5)
    set_body_appearance(b_spine, app_orange)

    # ------------------------------------------------------------------
    # 5. SATIN GRAPHITE SIDE ARMOR PANELS + 6 THERMAL LOUVERS + 3D XOOL ICONS
    # ------------------------------------------------------------------
    _, comp_sides = add_comp(root, "XC-11_Side_Armor_Panels")
    for side_name, side_sign in [("Left", -1.0), ("Right", 1.0)]:
        x_inner = side_sign * 83.5
        pl_sp = offset_plane(comp_sides, comp_sides.yZConstructionPlane, x_inner)
        sk_sp = comp_sides.sketches.add(pl_sp)
        add_rounded_rect_on_yz(sk_sp, -206.5, -47.5, 15.5, 264.5, x_inner, 10.5)
        add_rounded_rect_on_yz(sk_sp, -30.5, 76.5, 207.5, 264.5, x_inner, 6.5)
        ext_d = 3.3 if side_sign > 0 else -3.3  # sits at ±86.8 (1.2 mm inset inside ±88.0 Orange C-Spine!)
        for idx in range(sk_sp.profiles.count):
            f_sp = extrude_profile(comp_sides, sk_sp.profiles.item(idx), ext_d)
            b_sp = f_sp.bodies.item(0)
            b_sp.name = f"XC-11 {side_name} Panel {'Main' if idx == 0 else 'Brow'}"
            set_body_appearance(b_sp, app_charcoal)

            # Cut 6 thermal exhaust louvers in the main side panel (Y=166..230, Z=-134..-66)
            if idx == 0:
                x_face = side_sign * 87.5
                pl_lv = offset_plane(comp_sides, comp_sides.yZConstructionPlane, x_face)
                sk_lv = comp_sides.sketches.add(pl_lv)
                for k in range(6):
                    ly = 166.0 + k * 12.0
                    add_rounded_rect_on_yz(sk_lv, -134.0, -66.0, ly, ly + 4.4, x_face, 2.2)
                pc_lv = adsk.core.ObjectCollection.create()
                for li in range(sk_lv.profiles.count):
                    pc_lv.add(sk_lv.profiles.item(li))
                extrude_profile(comp_sides, pc_lv, -5.5 if side_sign > 0 else 5.5,
                                adsk.fusion.FeatureOperations.CutFeatureOperation, participants=[b_sp])

    # 3D Side XOOL Chameleon Emblem (XC-28L, XC-28R) inlaid on both side panels (Y=82..126, Z=-148..-104)
    _, comp_side_logo = add_comp(root, "XC-28_Side_XOOL_Emblems")
    for side_name, side_sign in [("Right", 1.0), ("Left", -1.0)]:
        x_face = side_sign * 86.8
        pl_sl = offset_plane(comp_side_logo, comp_side_logo.yZConstructionPlane, x_face)
        scale_icon = 44.0 / 62.96
        for tag, svg_fn, app_mat, proud_mm in [
            ("Orange", "XOOL-Simge-CAD-Orange.svg", app_orange, 1.4),
            ("Base", "XOOL-Simge-CAD-Base.svg", app_ivory, 1.1),
        ]:
            sk_sl = comp_side_logo.sketches.add(pl_sl)
            origin_ref = sk_pt(sk_sl, x_face, 128.0, -126.0)
            ox = origin_ref.x - (44.0 * 0.5 * MM)
            oy = origin_ref.y
            ok = sk_sl.importSVG(f"{LOGO_DIR}/{svg_fn}", ox, oy, scale_icon)
            if ok and sk_sl.profiles.count > 0:
                profs = collect_solid_svg_profiles(sk_sl)
                if profs.count > 0:
                    f_em = extrude_profile(comp_side_logo, profs, proud_mm if side_sign > 0 else -proud_mm)
                    for bi in range(f_em.bodies.count):
                        be = f_em.bodies.item(bi)
                        be.name = f"XC-28 {side_name} XOOL Icon {tag} {bi+1}"
                        set_body_appearance(be, app_mat)

    # ------------------------------------------------------------------
    # 6. FRONT ARCHITECTURAL BROW FASCIA + HERO 3D XOOL COFFEE LOGO + CONTROLS
    # ------------------------------------------------------------------
    _, comp_brow = add_comp(root, "XC-13_Front_Brow_Fascia")
    pl_z88 = offset_plane(comp_brow, comp_brow.xYConstructionPlane, 88.0)
    sk_bf = comp_brow.sketches.add(pl_z88)
    add_rounded_rect_on_xy(sk_bf, -75.8, 75.8, 203.2, 270.8, 88.0, 6.8)
    f_bf = extrude_profile(comp_brow, sk_bf.profiles.item(0), 3.0)
    b_bf = f_bf.bodies.item(0)
    b_bf.name = "XC-13 Satin Graphite Front Fascia"
    set_body_appearance(b_bf, app_charcoal_deep)

    # HERO 3D XOOL LOGO (XC-29) on Front Brow (Z = 91.0 -> 92.8 mm, width=82 mm)
    _, comp_logo = add_comp(root, "XC-29_Hero_XOOL_Coffee_Badge")
    pl_z91 = offset_plane(comp_logo, comp_logo.xYConstructionPlane, 91.0)
    target_w = 82.0
    scale_wm = target_w / 244.65
    x_pos_wm = -0.5 * target_w * MM
    y_pos_wm = 263.5 * MM + 0.603 * scale_wm

    for tag, svg_fn, app_mat, proud_mm in [
        ("Orange_Chameleon", "XOOL-Wordmark-CAD-Orange.svg", app_orange, 1.8),
        ("Ivory_Wordmark", "XOOL-Wordmark-CAD-Letters.svg", app_ivory, 1.5),
    ]:
        sk_wm = comp_logo.sketches.add(pl_z91)
        ok = sk_wm.importSVG(f"{LOGO_DIR}/{svg_fn}", x_pos_wm, y_pos_wm, scale_wm)
        if ok and sk_wm.profiles.count > 0:
            profs = collect_solid_svg_profiles(sk_wm)
            if profs.count > 0:
                f_wm = extrude_profile(comp_logo, profs, proud_mm)
                for bi in range(f_wm.bodies.count):
                    bw = f_wm.bodies.item(bi)
                    bw.name = f"XC-29 Front {tag} {bi+1}"
                    set_body_appearance(bw, app_mat)

    sk_sub = comp_logo.sketches.add(pl_z91)
    add_rounded_rect_on_xy(sk_sub, -41.0, 41.0, 237.8, 239.0, 91.0, 0.5)
    f_bar = extrude_profile(comp_logo, sk_sub.profiles.item(0), 0.9)
    b_bar = f_bar.bodies.item(0)
    b_bar.name = "XC-29 Front Orange Divider Bar"
    set_body_appearance(b_bar, app_orange)

    sk_txt = comp_logo.sketches.add(pl_z91)
    st_in = sk_txt.sketchTexts.createInput2("C  O  F  F  E  E", 5.2 * MM)
    st_in.setAsMultiLine(
        sk_pt(sk_txt, -42.0, 228.5, 91.0),
        sk_pt(sk_txt, 42.0, 236.0, 91.0),
        adsk.core.HorizontalAlignments.CenterHorizontalAlignment,
        adsk.core.VerticalAlignments.MiddleVerticalAlignment,
        0.0,
    )
    st_in.fontName = "Helvetica Neue"
    try:
        st_in.textStyle = adsk.fusion.TextStyles.TextStyleBold
    except Exception:
        pass
    st = sk_txt.sketchTexts.add(st_in)
    try:
        f_txt = extrude_profile(comp_logo, st, 1.0)
        for bi in range(f_txt.bodies.count):
            bt = f_txt.bodies.item(bi)
            bt.name = f"XC-29 COFFEE Text {bi+1}"
            set_body_appearance(bt, app_ivory)
    except Exception as ex:
        print("COFFEE text extrude note:", ex)

    # 3 Tactile Brew Buttons (XC-18) + XOOL Orange Anodized Collar Rings (XC-19)
    _, comp_btns = add_comp(root, "XC-18_Tactile_Brew_Controls")
    pl_z91_b = offset_plane(comp_btns, comp_btns.xYConstructionPlane, 91.0)
    btn_xs = [-34.0, 0.0, 34.0]
    btn_y = 214.5
    btn_labels = ["Single_Shot", "Double_Shot", "Steam_PreInfuse"]

    sk_rings = comp_btns.sketches.add(pl_z91_b)
    for bx in btn_xs:
        sk_rings.sketchCurves.sketchCircles.addByCenterRadius(sk_pt(sk_rings, bx, btn_y, 91.0), 8.8 * MM)
        sk_rings.sketchCurves.sketchCircles.addByCenterRadius(sk_pt(sk_rings, bx, btn_y, 91.0), 7.1 * MM)
    ring_profs = [sk_rings.profiles.item(i) for i in range(sk_rings.profiles.count) if sk_rings.profiles.item(i).profileLoops.count == 2]
    for idx, rp in enumerate(ring_profs):
        fr = extrude_profile(comp_btns, rp, 1.8)
        br = fr.bodies.item(0)
        br.name = f"XC-19 Orange Collar Ring {btn_labels[idx]}"
        set_body_appearance(br, app_orange)

    sk_caps = comp_btns.sketches.add(pl_z91_b)
    for bx in btn_xs:
        sk_caps.sketchCurves.sketchCircles.addByCenterRadius(sk_pt(sk_caps, bx, btn_y, 91.0), 6.8 * MM)
    for idx in range(sk_caps.profiles.count):
        fc = extrude_profile(comp_btns, sk_caps.profiles.item(idx), 2.8)
        bc = fc.bodies.item(0)
        bc.name = f"XC-18 Stainless Button {btn_labels[idx]}"
        front_edges = [e for e in bc.edges if abs(e.boundingBox.maxPoint.z * 10 - 93.8) < 0.2]
        try_chamfer_edges(comp_btns, front_edges, 0.8)
        set_body_appearance(bc, app_steel_satin)

    # ------------------------------------------------------------------
    # 7. BREW ALCOVE SPLASHBACK, GROUP COLLAR TRIM & WARM SHOT LIGHT BAR
    # ------------------------------------------------------------------
    _, comp_al = add_comp(root, "XC-15_Brew_Alcove_Trim")
    pl_z_m34 = offset_plane(comp_al, comp_al.xYConstructionPlane, -34.0)
    sk_sb = comp_al.sketches.add(pl_z_m34)
    # Spans cleanly between XC-10 inner R12 lower fillet (Y=38) and R16 upper arch fillet (Y=178)
    add_rounded_rect_on_xy(sk_sb, -76.0, 76.0, 38.5, 177.5, -34.0, 6.0)
    f_sb = extrude_profile(comp_al, sk_sb.profiles.item(0), 2.5)
    b_sb = f_sb.bodies.item(0)
    b_sb.name = "XC-15 Brushed Stainless Splashback"
    set_body_appearance(b_sb, app_steel)

    # XC-14 Group Head Collar Shroud (R_out=51, R_in=44.5, Y=184..194)
    pl_y184 = offset_plane(comp_al, comp_al.xZConstructionPlane, 184.0)
    sk_gc = comp_al.sketches.add(pl_y184)
    sk_gc.sketchCurves.sketchCircles.addByCenterRadius(sk_pt(sk_gc, 0.0, 184.0, 32.0), 51.0 * MM)
    sk_gc.sketchCurves.sketchCircles.addByCenterRadius(sk_pt(sk_gc, 0.0, 184.0, 32.0), 44.5 * MM)
    gc_prof = [sk_gc.profiles.item(i) for i in range(sk_gc.profiles.count) if sk_gc.profiles.item(i).profileLoops.count == 2][0]
    f_gc = extrude_profile(comp_al, gc_prof, 10.0)
    b_gc = f_gc.bodies.item(0)
    b_gc.name = "XC-14 Group Head Collar Shroud"
    set_body_appearance(b_gc, app_charcoal_deep)

    # XC-14B Orange Group Accent Ring (Y = 182..184)
    pl_y182 = offset_plane(comp_al, comp_al.xZConstructionPlane, 182.0)
    sk_gr = comp_al.sketches.add(pl_y182)
    sk_gr.sketchCurves.sketchCircles.addByCenterRadius(sk_pt(sk_gr, 0.0, 182.0, 32.0), 51.5 * MM)
    sk_gr.sketchCurves.sketchCircles.addByCenterRadius(sk_pt(sk_gr, 0.0, 182.0, 32.0), 44.5 * MM)
    gr_prof = [sk_gr.profiles.item(i) for i in range(sk_gr.profiles.count) if sk_gr.profiles.item(i).profileLoops.count == 2][0]
    f_gr = extrude_profile(comp_al, gr_prof, 2.0)
    b_gr = f_gr.bodies.item(0)
    b_gr.name = "XC-14B Orange Group Accent Ring"
    set_body_appearance(b_gr, app_orange)

    # XC-17 Under-Brow Warm Shot LED Diffuser Bar (Z = +85..+89.5, clear of XC-14 Z_max=83.0 and front edge!)
    pl_y191 = offset_plane(comp_al, comp_al.xZConstructionPlane, 191.5)
    sk_led = comp_al.sketches.add(pl_y191)
    add_rounded_rect_on_xz(sk_led, -34.0, 34.0, 85.0, 89.5, 191.5, 2.0)
    f_led = extrude_profile(comp_al, sk_led.profiles.item(0), 2.5)
    b_led = f_led.bodies.item(0)
    b_led.name = "XC-17 Shot Illumination Light Bar"
    set_body_appearance(b_led, app_amber)

    # ------------------------------------------------------------------
    # 8. REMOVABLE SLIDE-OUT DRIP TRAY & LASER-SLOTTED STAINLESS GRATE
    # ------------------------------------------------------------------
    _, comp_tray = add_comp(root, "XC-23_Removable_Drip_Tray")
    pl_y05 = offset_plane(comp_tray, comp_tray.xZConstructionPlane, 0.5)
    sk_tb1 = comp_tray.sketches.add(pl_y05)
    add_rounded_rect_on_xz(sk_tb1, -76.5, 76.5, -28.0, 91.0, 0.5, 5.0)
    f_dt = extrude_profile(comp_tray, sk_tb1.profiles.item(0), 25.0)
    b_dt = f_dt.bodies.item(0)
    b_dt.name = "XC-23 Removable Drip Tray Basin"
    pl_y4 = offset_plane(comp_tray, comp_tray.xZConstructionPlane, 4.0)
    sk_tbh = comp_tray.sketches.add(pl_y4)
    add_rounded_rect_on_xz(sk_tbh, -72.5, 72.5, -24.0, 86.0, 4.0, 4.0)
    extrude_profile(comp_tray, sk_tbh.profiles.item(0), 23.0, adsk.fusion.FeatureOperations.CutFeatureOperation, participants=[b_dt])
    set_body_appearance(b_dt, app_charcoal_deep)

    pl_z91_t = offset_plane(comp_tray, comp_tray.xYConstructionPlane, 91.0)
    sk_tp = comp_tray.sketches.add(pl_z91_t)
    add_rounded_rect_on_xy(sk_tp, -34.0, 34.0, 8.0, 13.0, 91.0, 2.2)
    f_tp = extrude_profile(comp_tray, sk_tp.profiles.item(0), 1.8)
    b_tp = f_tp.bodies.item(0)
    b_tp.name = "XC-24 Orange Tray Pull Accent"
    set_body_appearance(b_tp, app_orange)

    pl_y255 = offset_plane(comp_tray, comp_tray.xZConstructionPlane, 25.5)
    sk_grate = comp_tray.sketches.add(pl_y255)
    add_rounded_rect_on_xz(sk_grate, -75.0, 75.0, -26.5, 89.5, 25.5, 4.5)
    f_grate = extrude_profile(comp_tray, sk_grate.profiles.item(0), 2.5)
    b_grate = f_grate.bodies.item(0)
    b_grate.name = "XC-25 Brushed Stainless Drip Grate"
    pl_y285 = offset_plane(comp_tray, comp_tray.xZConstructionPlane, 28.5)
    sk_slots = comp_tray.sketches.add(pl_y285)
    for k in range(-5, 6):
        sx = k * 12.0
        add_rounded_rect_on_xz(sk_slots, sx - 2.4, sx + 2.4, -18.0, 24.0, 28.5, 2.2)
        add_rounded_rect_on_xz(sk_slots, sx - 2.4, sx + 2.4, 38.0, 80.0, 28.5, 2.2)
    pc_sl = adsk.core.ObjectCollection.create()
    for si in range(sk_slots.profiles.count):
        pc_sl.add(sk_slots.profiles.item(si))
    extrude_profile(comp_tray, pc_sl, -4.0, adsk.fusion.FeatureOperations.CutFeatureOperation, participants=[b_grate])
    set_body_appearance(b_grate, app_steel)

    # ------------------------------------------------------------------
    # 9. TOP BRUSHED CUP-WARMER TRAY & XOOL ORANGE WRAP-AROUND CUP RAIL
    # ------------------------------------------------------------------
    _, comp_top = add_comp(root, "XC-20_Cup_Warmer_And_Rail")
    pl_y276 = offset_plane(comp_top, comp_top.xZConstructionPlane, 276.0)
    sk_cw2 = comp_top.sketches.add(pl_y276)
    add_rounded_rect_on_xz(sk_cw2, -71.0, 71.0, -138.0, 66.0, 276.0, 9.0)
    f_cw = extrude_profile(comp_top, sk_cw2.profiles.item(0), 3.5)
    b_cw = f_cw.bodies.item(0)
    b_cw.name = "XC-20 Stainless Cup Warmer Plate"
    pl_y281 = offset_plane(comp_top, comp_top.xZConstructionPlane, 281.0)
    sk_cws = comp_top.sketches.add(pl_y281)
    for k in range(-3, 4):
        cx = k * 16.0
        add_rounded_rect_on_xz(sk_cws, cx - 3.0, cx + 3.0, -124.0, -68.0, 281.0, 2.8)
    pc_cws = adsk.core.ObjectCollection.create()
    for si in range(sk_cws.profiles.count):
        pc_cws.add(sk_cws.profiles.item(si))
    extrude_profile(comp_top, pc_cws, -5.0, adsk.fusion.FeatureOperations.CutFeatureOperation, participants=[b_cw])
    set_body_appearance(b_cw, app_steel)

    pl_y279 = offset_plane(comp_top, comp_top.xZConstructionPlane, 279.5)
    sk_posts = comp_top.sketches.add(pl_y279)
    for px, pz in [(-62.0, 48.0), (62.0, 48.0), (-62.0, -126.0), (62.0, -126.0)]:
        sk_posts.sketchCurves.sketchCircles.addByCenterRadius(sk_pt(sk_posts, px, 279.5, pz), 3.8 * MM)
    for idx in range(sk_posts.profiles.count):
        fp = extrude_profile(comp_top, sk_posts.profiles.item(idx), 12.5)
        bp = fp.bodies.item(0)
        bp.name = f"XC-22 Cup Rail Post {idx+1}"
        set_body_appearance(bp, app_steel_satin)

    pl_y292 = offset_plane(comp_top, comp_top.xZConstructionPlane, 292.0)
    sk_rail = comp_top.sketches.add(pl_y292)
    add_poly_lines(sk_rail, [
        (-64.5, 292.0, 50.5), (-59.5, 292.0, 50.5), (-59.5, 292.0, -123.5),
        (59.5, 292.0, -123.5), (59.5, 292.0, 50.5), (64.5, 292.0, 50.5),
        (64.5, 292.0, -128.5), (-64.5, 292.0, -128.5)
    ])
    f_rail = extrude_profile(comp_top, sk_rail.profiles.item(0), 5.0)
    b_rail = f_rail.bodies.item(0)
    b_rail.name = "XC-21 XOOL Orange Cup Rail"
    try_fillet_edges(comp_top, [e for e in b_rail.edges], 1.6)
    set_body_appearance(b_rail, app_orange)

    # ------------------------------------------------------------------
    # 10. REMOVABLE REAR SMOKED WATER RESERVOIR, FLUSH LID & REAR IEC INLET
    # ------------------------------------------------------------------
    _, comp_tank = add_comp(root, "XC-12_Smoked_Water_Reservoir")
    pl_y38 = offset_plane(comp_tank, comp_tank.xZConstructionPlane, 38.0)
    sk_tk = comp_tank.sketches.add(pl_y38)
    add_rounded_rect_on_xz(sk_tk, -74.0, 74.0, -216.0, -150.0, 38.0, 9.0)
    f_tk = extrude_profile(comp_tank, sk_tk.profiles.item(0), 230.0)  # Y = 38..268 (~1.72 L gross!)
    b_tk = f_tk.bodies.item(0)
    b_tk.name = "XC-12 Smoked Translucent Reservoir"
    pl_y42 = offset_plane(comp_tank, comp_tank.xZConstructionPlane, 42.0)
    sk_tkh = comp_tank.sketches.add(pl_y42)
    add_rounded_rect_on_xz(sk_tkh, -71.0, 71.0, -213.0, -153.0, 42.0, 6.5)
    extrude_profile(comp_tank, sk_tkh.profiles.item(0), 232.0, adsk.fusion.FeatureOperations.CutFeatureOperation, participants=[b_tk])
    set_body_appearance(b_tk, app_smoke)

    pl_y270 = offset_plane(comp_tank, comp_tank.xZConstructionPlane, 270.0)
    sk_lid = comp_tank.sketches.add(pl_y270)
    add_rounded_rect_on_xz(sk_lid, -75.0, 75.0, -217.0, -149.0, 270.0, 9.5)
    f_lid = extrude_profile(comp_tank, sk_lid.profiles.item(0), 9.5)
    b_lid = f_lid.bodies.item(0)
    b_lid.name = "XC-26 Reservoir Top Lid"
    set_body_appearance(b_lid, app_charcoal_deep)

    pl_y279_l = offset_plane(comp_tank, comp_tank.xZConstructionPlane, 279.5)
    sk_tab = comp_tank.sketches.add(pl_y279_l)
    add_rounded_rect_on_xz(sk_tab, -24.0, 24.0, -189.0, -177.0, 279.5, 4.5)
    f_tab = extrude_profile(comp_tank, sk_tab.profiles.item(0), 3.0)
    b_tab = f_tab.bodies.item(0)
    b_tab.name = "XC-27 Orange Tank Lid Handle Tab"
    set_body_appearance(b_tab, app_orange)

    # XC-30 Rear IEC C14 Power Inlet + Main Rocker Switch Plate (lower rear plinth Z=-224, X=+16..+66, Y=4..28)
    _, comp_iec = add_comp(root, "XC-30_Rear_IEC_Mains_Module")
    pl_z_m224 = offset_plane(comp_iec, comp_iec.xYConstructionPlane, -224.0)
    sk_iec = comp_iec.sketches.add(pl_z_m224)
    add_rounded_rect_on_xy(sk_iec, 16.0, 66.0, 4.0, 28.0, -224.0, 3.0)
    f_iec = extrude_profile(comp_iec, sk_iec.profiles.item(0), -2.5)  # proud 2.5 mm on rear face
    b_iec = f_iec.bodies.item(0)
    b_iec.name = "XC-30 Rear IEC C14 Inlet Bezel"
    # Carve C14 socket cavity on left side of bezel (X = 20..44, Y = 8..24)
    pl_z_m227 = offset_plane(comp_iec, comp_iec.xYConstructionPlane, -227.0)
    sk_c14 = comp_iec.sketches.add(pl_z_m227)
    add_rounded_rect_on_xy(sk_c14, 21.0, 43.0, 9.0, 23.0, -227.0, 2.0)
    extrude_profile(comp_iec, sk_c14.profiles.item(0), 2.2, adsk.fusion.FeatureOperations.CutFeatureOperation, participants=[b_iec])
    set_body_appearance(b_iec, app_charcoal_deep)
    # 3 Brass/Satin C14 inlet blades inside socket
    pl_z_m2248 = offset_plane(comp_iec, comp_iec.xYConstructionPlane, -224.8)
    sk_pins = comp_iec.sketches.add(pl_z_m2248)
    for px, py in [(26.0, 14.0), (38.0, 14.0), (32.0, 19.0)]:
        add_rounded_rect_on_xy(sk_pins, px - 1.2, px + 1.2, py - 2.0, py + 2.0, -224.8, 0.3)
    for idx in range(sk_pins.profiles.count):
        fpn = extrude_profile(comp_iec, sk_pins.profiles.item(idx), -1.8)
        bpn = fpn.bodies.item(0)
        bpn.name = f"XC-30C IEC Pin {idx+1}"
        set_body_appearance(bpn, app_steel_satin)
    # Recessed orange main power rocker button on IEC module
    pl_z_m226 = offset_plane(comp_iec, comp_iec.xYConstructionPlane, -226.5)
    sk_sw_p = comp_iec.sketches.add(pl_z_m226)
    add_rounded_rect_on_xy(sk_sw_p, 49.0, 61.0, 9.0, 23.0, -226.5, 1.5)
    f_swp = extrude_profile(comp_iec, sk_sw_p.profiles.item(0), -2.0)
    b_swp = f_swp.bodies.item(0)
    b_swp.name = "XC-30B Orange Main Power Rocker"
    set_body_appearance(b_swp, app_orange)

    # Fit viewport
    app.activeViewport.fit()
    app.activeViewport.refresh()

    total_bodies = sum(occ.bRepBodies.count for occ in root.allOccurrences)
    bb_all = root.boundingBox
    print(f"SUCCESS Rev2: Total occurrences={root.allOccurrences.count}, bodies={total_bodies}")
    print(f"Assembly bounds (mm): X=[{bb_all.minPoint.x*10:.2f}, {bb_all.maxPoint.x*10:.2f}], Y=[{bb_all.minPoint.y*10:.2f}, {bb_all.maxPoint.y*10:.2f}], Z=[{bb_all.minPoint.z*10:.2f}, {bb_all.maxPoint.z*10:.2f}]")
