"""Analytical single-bend developments. Usage: python develop.py result.json output_folder"""
import hashlib
import json
import math
from pathlib import Path
import sys

import ezdxf
from ezdxf import bbox, units

T, K, A = 3.0, 0.40, math.pi / 2
B = math.tan(math.pi / 8)  # DXF polyline bulge for a true quarter circle
CUT, AXIS, TANGENT = "CUT_PROFILE", "BEND_CENTER", "BEND_EXTENTS"
DRILL, THREAD, POCKET = "POST_DRILL", "POST_THREAD_ENVELOPE", "POST_POCKET"
NOTES = "HOLD_NOTES"


def dimensions(name):
    backstay = name == "T01_Backstay"
    if backstay:
        box = [-64, 1.5, -130.495, 30, 177, -115.5]
        r, a, b = 2.5, 14.995, 175.5  # first leg, second leg, outside dimensions
    else:
        box = [-61, 164, -127.495, -11, 204.265, -67.5]
        r, a, b = 1.2, 40.265, 59.995
    w, sb = box[3]-box[0], r+T
    ba = A*(r+K*T)
    v0, v1 = a-sb, a-sb+ba
    length = v1+b-sb
    # Row order is layer, u, v, diameter, face. No thread size is inferred
    # from nominal model cylinders. The shallow pocket is on the reverse.
    if backstay:
        holes = [(DRILL, x+64, 6, 3.4, "foot") for x in (-53, -18, 17)]
        holes += [(DRILL, x+64, v1+y-7, 4, "web")
                  for x,y in ((-37.404423,160.243502),(7.225577,149.143502))]
        holes += [(DRILL,x+64,v1+162.5,3.4,"web") for x in (-55,-20)]
    else:
        cx, cv = 61-36.174678, v1+27.295
        holes = [(THREAD, x+61, 5.5, 3.1, "return") for x in (-55,-20)]
        holes += [(THREAD, cx, cv+z, 3.1, "shelf") for z in (-24.25,24.25)]
        holes += [(POCKET,cx,cv,28.8,"top .85"), (DRILL,cx-.093,cv-.185,4.8,"shelf"),
                  (DRILL,cx-.14,cv+11.78,3.8,"shelf")]
    return box, r, a, b, w, v0, v1, length, holes


def profile(m, points):
    m.add_lwpolyline(points, format="xyb", close=True, dxfattribs={"layer":CUT})


def draw(name, path):
    box, r, a, b, w, lo, hi, length, holes = dimensions(name)
    doc = ezdxf.new("R2010", setup=True, units=units.MM)
    doc.header["$MEASUREMENT"] = 1
    doc.header["$LUNITS"] = 2
    doc.header["$LUPREC"] = 4
    for layer, color, lt in [(CUT,7,"Continuous"),(AXIS,1,"CENTER2"),(TANGENT,4,"DASHED2"),
                              (DRILL,3,"Continuous"),(THREAD,6,"Continuous"),
                              (POCKET,5,"Continuous"),(NOTES,7,"Continuous")]:
        doc.layers.add(layer,color=color,linetype=lt)
    m = doc.modelspace()
    if name == "T01_Backstay":
        profile(m,[(0,0),(w,0),(w,length-8,B),(w-8,length),(8,length,B),(0,length-8)])
        for cy in (41,104):
            y = hi+cy-7
            profile(m,[(19,y-24),(75,y-24,B),(82,y-17),(82,y+17,B),
                       (75,y+24),(19,y+24,B),(12,y+17),(12,y-17,B)])
    else:
        profile(m,[(0,0),(w,0),(w,length),(0,length)])
    for y, layer in ((lo,TANGENT),((lo+hi)/2,AXIS),(hi,TANGENT)):
        m.add_line((0,y),(w,y),dxfattribs={"layer":layer})
    for layer,x,y,d,_ in holes:
        m.add_circle((x,y), d/2, dxfattribs={"layer":layer})
    doc.set_modelspace_vport(height=length*1.08,center=(w/2,length/2))
    m.dxf.extmin, m.dxf.extmax = (0,0,0),(w,length,0)
    # Keep notes off the stock. A4 documentation is in paper space only.
    sheet = doc.layout()
    sheet.page_setup(size=(297,210),margins=(0,0,0,0),units="mm",scale=(1,1))
    doc.layers.add("VIEW_FRAME",color=8)
    sheet.add_viewport(center=(61,105),size=(108,196),view_center_point=(w/2,length/2),
                       view_height=196,dxfattribs={"layer":"VIEW_FRAME"})
    def note(y,s,size=3,color=7,x=122):
        sheet.add_text(s,height=size,dxfattribs={"layer":NOTES,"color":color}).set_placement((x,y))
    note(191,name.replace("_"," ")+"   /   SEDEF 02",5)
    note(180,"HOLD    /    GEOMETRY REVIEW ONLY",3.7,1)
    note(169,f"mm    /    Stock 3.00    /    Blank {w:g} x {length:.4f}    /    1:1",3.4)
    note(159,f"90 deg UP    R{r:g} inside    K {K:.2f} assumed    BA {hi-lo:.4f}")
    note(150,f"Legs {a:.3f} / {b:.3f} outside. Fold the higher-V panel up.")
    note(141,f"Tangencies V {lo:.4f} / {hi:.4f}    Centre V {(lo+hi)/2:.4f}",3,146)
    note(131,"Only CUT_PROFILE defines the blank. Bend lines are references.")
    columns = (122, 181, 208, 236, 262)
    for x, heading in zip(columns,("POST-FORM", "U", "V", "DIA", "FACE")):
        note(120,heading,3.1,7,x)
    for i,(layer,x,y,d,face) in enumerate(holes):
        fields = [layer[5:], f"{x:.3f}", f"{y:.3f}", f"{d:.2f}", face]
        for pos,value in zip(columns,fields):
            note(111-8*i,value,2.65,{DRILL:96, THREAD:216, POCKET:166}[layer],pos)
    if name.startswith("T"):
        note(46,"Two 70 x 48 R7 openings. Free web corners R8.")
        note(37,"V grows from the free foot edge toward the web.")
    else:
        note(46,"Pocket from opposite face, depth 0.85. Pins through floor.")
        note(37,"Thread envelopes are not tap-drill dimensions.")
    note(25,"Origin lower left. U along machine +X. Check K and tooling.")
    note(15,"No kerf, springback or production tolerance assigned.")
    doc.saveas(path)


def area(loop):
    points = list(loop.get_points("xyb"))
    result = 0
    for (x,y,bulge),(u,v,_) in zip(points, points[1:]+points[:1]):
        result += (x*v-y*u)/2
        if bulge:
            angle = 4*math.atan(bulge)
            rad = math.hypot(u-x,v-y)/(2*math.sin(angle/2))
            result += rad**2*(angle-math.sin(angle))/2
    return abs(result)


def validate(path, body):
    box, r, a, b, w, lo, hi, length, holes = dimensions(body["name"])
    drawing = ezdxf.readfile(path)
    audit = drawing.audit()
    if audit.errors or audit.fixes or drawing.units != units.MM:
        raise ValueError("DXF audit or units failed")
    m = drawing.modelspace()
    loops = list(m.query("LWPOLYLINE"))
    assert len(loops) == (3 if body["name"].startswith("T") else 1)
    assert all(q.closed and q.dxf.layer == CUT for q in loops)
    ext = bbox.extents(loops)
    actual = [ext.extmin.x,ext.extmin.y,ext.extmax.x,ext.extmax.y]
    assert max(abs(x-y) for x,y in zip(actual,[0,0,w,length])) < 1e-6
    lines = sorted((q.dxf.start.y,q.dxf.end.y,q.dxf.start.x,q.dxf.end.x,q.dxf.layer)
                   for q in m.query("LINE"))
    assert lines == [(y,y,0,w,layer) for y,layer in
                     [(lo,TANGENT),((hi+lo)/2,AXIS),(hi,TANGENT)]]
    circles = list(m.query("CIRCLE"))
    assert len(circles) == len(holes)
    for c,(layer,x,y,d,_) in zip(circles,holes):
        assert c.dxf.layer == layer and abs(c.dxf.radius*2-d) < 1e-7
        assert math.dist((x,y),(c.dxf.center.x,c.dxf.center.y)) < 1e-7
        assert y+d/2 < lo or y-d/2 > hi
    # Re-form a constant-thickness geometric bend. Its stock volume follows
    # the t/2 radius, whereas blank length uses the assumed K neutral axis.
    flat_area = area(loops[0])-sum(map(area,loops[1:]))
    formed = flat_area*T + w*T*A*(.5-K)*T
    for c in circles:
        depth = T
        if c.dxf.layer == POCKET:
            depth = .85
        elif body["name"].startswith("V") and c.dxf.layer == DRILL:
            depth = T-.85
        formed -= math.pi*c.dxf.radius**2*depth
    legs = [lines[0][0]+r+T,actual[3]-lines[2][0]+r+T]
    assert max(abs(x-y) for x,y in zip(legs,[a,b])) < 1e-6
    assert max(abs(x-y) for x,y in zip(box,body["bbox"])) < .005
    assert abs(formed-body["volume"]) < .01
    return dict(name=body["name"],status="HOLD",sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                units="mm",width=w,length=length,inside_radius=r,bend_allowance=hi-lo,
                bend_extents_v=[lo,hi],centre_v=(lo+hi)/2,formed_outside_legs=legs,
                stock_area_mm2=flat_area,formed_volume_mm3=formed,nx_volume_mm3=body["volume"],
                discrepancy_mm3=abs(formed-body["volume"]),closed_contours=len(loops),
                post_form_circles=len(circles),dxf_audit_errors=0)


if __name__ == "__main__":
    source, output = map(Path, sys.argv[1:])
    nx = json.loads(source.read_text(encoding="utf-8-sig"))
    rows = {row["name"]:row for row in nx["bodies"]}
    output.mkdir(parents=True,exist_ok=True)
    results=[]
    for name in ("T01_Backstay","V06_Shelf"):
        filename = output / (name+".dxf")
        draw(name,filename)
        results.append(validate(filename,rows[name]))
    data=dict(stock_mm=T,assumed_k=K,angle_deg=90,checks=results)
    (output/"development.json").write_text(json.dumps(data,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(data))
