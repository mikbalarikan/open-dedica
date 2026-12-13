"""Generate reviewed A3 vector sheets and unscaled planar reference DXFs.

Python 3.12 with cadquery-ocp 8, scipy, ezdxf, reportlab and pymupdf.
Usage: python drawings.py MODEL.step result.json parts.json OUT
"""
import argparse
import hashlib
import json
import math
from pathlib import Path

import ezdxf
import numpy as np
import pymupdf
from reportlab.pdfgen import canvas
from reportlab.lib.units import mm

from projection import read, bounds, bores, project, section, tessellate, axes, AXES
from projection import GeomAbs_Line, GeomAbs_Circle
from sheet import Sheet, fmt, wrap

# Millimetres. GA includes all bodies supplied in the input STEP.
SCALES=[(40,1),(20,1),(10,1),(5,1),(4,1),(3,1),(2,1),(1,1),(1,2),(1,3),
        (1,4),(1,5),(1,10),(1,20)]
XYZ="XYZ"


def scale_for(room):
    a,b=next(pair for pair in SCALES if pair[0]/pair[1]<=room+.00001)
    return a/b,f"{a}:{b}"


def frame(sheet,tag,num,total,scale,src,info,general):
    line=sheet.line
    t=sheet.text
    sheet.box(10,10,400,277,"BORDER")
    line(10,268,410,268,"BORDER")
    line(10,44,410,44,"BORDER")
    line(296,44,296,268,"BORDER")
    t(16,279.1,"OPEN DEDICA",4.35,"DIM","bold")
    t(16,272.3,"SEDEF 02   /   "+info.get("revision","R1"),3.55,"TEXT","bold")
    line(71,268,71,287)
    t(77,278.3,info["title"],6.1,"TEXT","bold",limit=147)
    t(77,272,tag,3.75,"LABEL","mono",limit=147)
    line(230,268,230,287)
    t(236,280.3,"A3   /   mm   /   "+scale,3.55,"TEXT","bold")
    t(236,273.1,"FIRST ANGLE",3.05,"LABEL","bold")
    line(296,268,296,287)
    t(302,279.8,"FOR REVIEW   /   HOLD",4.25,"ALERT","bold")
    t(302,272.6,"Do not scale or fabricate.",3.3,"LABEL")
    line(375,268,375,287)
    t(392.5,279.4,"SHEET",3.05,"LABEL","bold","mid")
    t(392.5,272.5,f"{num:02d} / {total:02d}",4.25,"TEXT","bold","mid")

    line(10,27,410,27)
    cols=[(10,100,"MATERIAL",info["material"]),(100,190,"PROCESS",info["process"]),
          (190,258,"FINISH",info["finish"]),(258,345,"TRIAL TOLERANCE",info["tol"]),
          (345,378,"UNITS","mm"),(378,410,"QTY",str(1+len(info.get("same",[]))))]
    if general:
        cols[0]=(10,100,"REFERENCE",info["material"])
        cols[1]=(100,190,"PURPOSE",info["process"])
        cols[2]=(190,258,"STATUS",info["finish"])
        cols[3]=(258,345,"PHYSICAL FIT",info["tol"])
        cols[-1]=(378,410,"SETS","1")
    for x,x2,title,data in cols:
        if x!=10: line(x,27,x,44)
        t(x+4,38.8,title,2.97,"LABEL","bold")
        t(x+4,31.2,data,3.85,"TEXT","bold",limit=x2-x-7)
    t(14,21.3,"HOLD POINT",3.05,"ALERT","bold")
    t(14,14,info["hold"],3.6,"TEXT",limit=232)
    line(252,10,252,27)
    t(257,21.3,"SOURCE   /   STEP SHA-256",3.05,"LABEL","bold")
    t(257,14,src[:18],3.75,"TEXT","mono")
    line(328,10,328,27)
    t(333,21.3,"APPLICATION",3.05,"LABEL","bold")
    t(333,14,"Dry, unpowered fit study",3.65,"TEXT","bold")


def draw_scaled(sheet,paths,position,center,s):
    delta=position-center*s
    for layer,path in paths:
        sheet.path(path*s+delta,layer)
    return delta


def drawing(sheet,o,info,holes,general):
    shape=o["body"]
    box=o["box"]
    lo,hi=box
    size=hi-lo
    main=box.mean(axis=0)
    # Preserve projection alignment, making room at each axis for dimensions.
    s,label=scale_for(min(235/(size[0]+size[2]),157/(size[1]+size[2])))
    # Leave room for outboard arrowheads and the side-view caption on thin cards.
    if size[0]*s>200 and size[2]*s<8:
        s,label=scale_for(min(185/size[0],157/(size[1]+size[2])))
    w,h,d=s*size
    narrow=h>1.6*(w+d)
    x0=28+(235-w-d)*(.18 if narrow else .5)
    y0=60+(157-h-d)/2
    gx=28
    gy=34
    front=(x0+w/2,y0+d+gy+h/2)
    side=(x0+w+gx+d/2,front[1])
    plan=(front[0],y0+d/2)
    geom={}
    txt=sheet.text
    for name,pos in zip(("front","left","top"),(front,side,plan)):
        lines=project(shape,name,general)
        mat=axes(name)
        projected=box@mat.T
        points=np.vstack([v for _,v in lines])
        err=max(abs(np.ptp(points,axis=0)-abs(np.ptp(projected,axis=0))))
        assert err < (.65 if general else .07),(name,info["title"],err)
        tr=draw_scaled(sheet,lines,np.array(pos),mat@main,s)
        geom[name]=(mat,tr)
        cap={"front":"FRONT    /    X  Y","left":"LEFT    /    Z  Y","top":"TOP    /    X  -Z"}[name]
        y=pos[1]-np.ptp(projected[:,1])*s/2-9
        txt(pos[0],y,cap,3.1,"LABEL","bold","mid")
    bx=x0+w+gx
    by=y0+d+gy
    turn=info.get('turn')
    if turn!='X':
        sheet.dim(x0,x0+w,by+h,10,s,diam=bool(turn))
    if turn not in ('Z','X'):
        sheet.dim(by,by+h,x0,-11,s,True)
    if turn!='Y':
        sheet.dim(bx,bx+d,by+h,10,s,diam=turn=='X')
    if turn=='X':
        sheet.dim(x0,x0+w,by+h,10,s)
    drawn=set()
    for hole in sorted(holes,key=lambda h:-h["diameter"]):
        axis=hole['axis']
        location=(axis,*hole["pos"])
        if location in drawn:
            continue
        drawn.add(location)
        mat,tr=geom[AXES[axis]]
        pos=np.insert(hole['pos'],axis,0)
        x,y=(mat@pos)*s+tr
        r=s*hole["diameter"]/2
        if turn and len(holes)==1:
            if 5<r<13.5:
                sheet.line(x,y-r-1.5,x,y,"CENTRE")
                sheet.line(x,y+4.5,x,y+r+1.5,"CENTRE")
            else:
                sheet.line(x,y-r-1.5,x,y+r+1.5,"CENTRE")
            sheet.dim(x-r,x+r,y,0,s,diam=True)
        else:
            for dx,dy in ((r+1.5,0),(0,r+1.5)):
                sheet.line(x-dx,y-dy,x+dx,y+dy,"CENTRE")
    if turn and not holes:
        ax=XYZ.index(turn)
        mat,tr=geom[AXES[ax]]
        x,y=mat@main*s+tr
        r=max(np.delete(size,ax))*s/2+2
        sheet.line(x-r,y,x+r,y,"CENTRE")
        sheet.line(x,y-r,x,y+r,"CENTRE")
    if info.get("slots"):
        # Explicitly specified slot layout, viewed from above.
        length,pitch,first,count=info["slots"]
        px,py=geom["top"][1]
        px0,px1=px-s*length/2,px+s*length/2
        ymin,ymax=py-s*(first+pitch*(count-1)),py-s*first
        sheet.dim(px0,px1,ymax,y0+d+9-ymax,s)
        sheet.dim(ymin,ymax,px1,x0+w+8-px1,s,True)
    # Use the vacant quadrant for an independently scaled auxiliary view.
    iso=project(shape,"iso",general)
    pts=np.vstack([v for _,v in iso])
    center=(pts.max(axis=0)+pts.min(axis=0))/2
    ax=bx+d+19 if narrow else x0+w+17
    width=289-ax
    height=190 if narrow else by-75
    k,iso_scale=scale_for(min(width/np.ptp(pts[:,0]),height/np.ptp(pts[:,1])))
    anchor=np.array([ax+width/2,61+height/2])
    draw_scaled(sheet,iso,anchor,center,k)
    txt(anchor[0],51,"ISOMETRIC    /    "+iso_scale,3.1,"LABEL","bold","mid")
    if not general:
        for v,sign in [(by+h,1),(by,-1)]:
            yy=v+sign*3.3
            sheet.line(front[0]-3,yy,front[0]+3,yy,"DIM")
            sheet.arrow(front[0]+3,yy,-1,0,True)
            txt(front[0]-5.7,yy-1.2,"A",3.3,"DIM","bold","right")
        sheet.line(front[0],by-3.3,front[0],by+h+3.3,"CENTRE")
    return label


def hatch(sheet,paths):
    """Clip diagonal hatching by even-odd intersections with all section loops."""
    a=np.vstack([p[:-1] for p in paths])
    b=np.vstack([p[1:] for p in paths])
    da=a[:,0]-a[:,1]
    db=b[:,0]-b[:,1]
    for r in np.arange(min(da)-.1,max(da),2.8):
        keep=(da>r)!=(db>r)
        values=a[keep]+((r-da[keep])/(db[keep]-da[keep]))[:,None]*(b[keep]-a[keep])
        if len(values)%2:
            continue
        values=values[values[:,0].argsort()]
        for v,w in zip(values[::2],values[1::2]):
            sheet.path([v,w],"HATCH")


def cutview(sheet,o,info,holes):
    x=o["box"][:,0].mean()
    paths=[xy for _,xy in section(o["body"],0,x) if len(xy)>=2]
    assert paths
    wall=info.get("turn") in ("Y","Z") and len(holes)==1
    if wall:
        ia=0 if info["turn"]=="Y" else 1
        m=np.mean(o["box"][:,2-ia])
        selected=[p for p in paths if p[:,ia].min()>m]
        if selected:
            paths=selected
        else:
            wall=False
    pts=np.vstack(paths)
    cent=(pts.max(axis=0)+pts.min(axis=0))/2
    dx,dy=np.ptp(pts,axis=0)
    s,label=scale_for(min(81/dx,30/dy) if wall else min(95/dx,44/dy))
    paths=[(xy-cent)*s+[353,229] for xy in paths]
    sheet.text(302,259.5,"SECTION   A-A"+("    /    ONE WALL" if wall else ""),3.65,"DIM","bold")
    sheet.text(404,259.5,label,3.65,"LABEL","bold","right")
    hatch(sheet,paths)
    for p in paths:
        sheet.path(p,"SECTION")
    if wall:
        if ia==0:
            sheet.dim(353-dx*s/2,353+dx*s/2,229+dy*s/2,7,s)
        else:
            sheet.dim(229-dy*s/2,229+dy*s/2,353-dx*s/2,-7,s,True)
    sheet.text(302,198,"X "+fmt(x)+"    /    Looking along +X",3.2,"LABEL")
    sheet.line(296,193.5,410,193.5)


def notes(sheet,o,info,holes,general):
    txt=sheet.text
    lo,hi=o["box"]
    y=259.5
    if not general:
        cutview(sheet,o,info,holes)
        y=185
    def title(label):
        nonlocal y
        txt(302,y,label,3.65,"DIM","bold")
        y-=7.2
    def lines(text,face="regular",font=3.38):
        nonlocal y
        for row in wrap(text,102,font,face):
            txt(302,y,row,font,"TEXT",face,limit=102)
            y-=5.2
    title("DATUM FRAME")
    lines("Assembly axes X right, Y up, Z front.")
    if not general:
        lines("Box min    "+"    ".join(a+" "+fmt(v) for a,v in zip(XYZ,lo)),"bold",3.2)
    if info.get("datum"):
        lines(info["datum"])
    y-=3
    title("REVIEW GEOMETRY" if not general else "ASSEMBLY ENVELOPE")
    for row in info.get("features",[]):
        lines(row)
    if general:
        y-=5
        title("BODY INDEX")
        for code,count in info["counts"].items():
            lines(code,"regular",3.5)
            txt(403,y+5.2,count,3.5,"TEXT","bold","right")
        y-=5
        title("LINE CONVENTIONS")
        for key,name in (("VISIBLE","Visible edge"),("TANGENT","Tangent transition"),
                         ("HIDDEN","Concealed edge on part sheet"),("CENTRE","Axis or section trace")):
            sheet.line(302,y+1,322,y+1,key)
            txt(327,y,name,3.4)
            y-=6.5
        y-=3
        title("INSPECTION")
        lines("Check threaded features against the fastener list. Model diameters can represent major thread envelopes.")
        lines("Section DXFs show the indicated plane only. Blind features and edge breaks require the 3D model.")
    if info.get("maps"):
        y-=3
        title("BORE SCHEDULE")
        lines("See the following bore maps for diameters, axis limits and centre coordinates.")
        lines("Sheets  "+", ".join(str(n) for n in info["maps"]),"bold")
    elif holes:
        y-=3
        title("BORES    /    ASSEMBLY DATUM")
        for x,k in zip((302,315,331,354,378),("Axis","Ø","Centre 1","Centre 2","Span*")):
            txt(x,y,k,3.1,"LABEL","bold")
        sheet.line(302,y-1.6,404,y-1.6)
        y-=6.6
        for hole in holes:
            key=XYZ[hole["axis"]]
            p,q=XYZ.replace(key,"")
            a,b=hole["pos"]
            values=[key,fmt(hole["diameter"]),p+" "+fmt(a),q+" "+fmt(b),
                    fmt(hole["start"])+" / "+fmt(hole["end"])]
            for x,v,w in zip((302,315,331,354,378),values,(10,14,21,21,27)):
                txt(x,y,v,3.16,"TEXT",limit=w)
            y-=5.4
        lines("* Axial limits of cylindrical faces, in mm.","regular",3)
    if info.get("same"):
        y-=2
        lines("Same geometry    "+", ".join(info["same"]),font=3.1)
    assert y>=47,(info["title"],y)
    if y>=66:
        sheet.line(302,61,404,61)
        txt(302,55,"ASSEMBLY BOUNDS" if general else "SOLID VOLUME",2.9,"LABEL","bold")
        data=" x ".join(fmt(v) for v in hi-lo)+" mm" if general else fmt(o["volume"]/1000,3)+" cm³"
        txt(404,54.6,data,3.62,"TEXT","bold","right")
        txt(302,48.5,"Reference dimensions only. Inspect against CAD.",3.08,"LABEL")


def flat_dxf(o,axis,path):
    """A 1:1 section. Preserve line and arc primitives. No tool offsets."""
    doc=ezdxf.new("R2010",units=ezdxf.units.MM)
    doc.layers.add("PROFILE_HOLD",color=7)
    ms=doc.modelspace()
    args={"dxfattribs":{"layer":"PROFILE_HOLD"}}
    coord=o["box"][:,axis].mean()
    frame=axes(AXES[axis])
    offset=(o["box"]@frame.T).min(axis=0)
    ends=[]
    for c,p in section(o["body"],axis,coord):
        p=p-offset
        if len(p)<2 or np.ptp(p,axis=0).max()<1e-6:
            continue
        ends.extend([p[0],p[-1]])
        if c.GetType()==GeomAbs_Line:
            ms.add_line(p[0],p[-1],**args)
        elif c.GetType()==GeomAbs_Circle:
            circle=c.Circle()
            centre=frame@circle.Location().Coord()-offset
            if np.linalg.norm(p[0]-p[-1])<.00001:
                ms.add_circle(centre,circle.Radius(),**args)
            else:
                u,v=(p[[0,-1]]-centre)
                ref=p[1]-centre
                if u[0]*ref[1]-u[1]*ref[0]<0:
                    u,v=v,u
                start,end=[math.degrees(math.atan2(x[1],x[0]))%360 for x in (u,v)]
                ms.add_arc(centre,circle.Radius(),start,end,**args)
        else:
            ms.add_lwpolyline(p,**args)
    assert ends
    for point in ends:
        assert sum(np.linalg.norm(ends-point,axis=1)<.001)%2==0, (path,point)
    doc.saveas(path)
    check=ezdxf.readfile(path)
    assert not check.audit().errors
    return {"axis":XYZ[axis],"station":round(float(coord),4),"curves":len(ms)}


def map_pages(info,holes):
    """Group counterbores at one station and split maps by normal axis."""
    budget=sum(len(wrap(s,102,3.38)) for s in info.get("features",[]))
    budget+=len(wrap(info.get("datum",""),102,3.38))
    budget+=len(wrap(", ".join(info.get("same",[])),90,3.1))
    if not holes or len(holes)+budget<=13:
        return []
    pages=[]
    for axis in range(3):
        stations={}
        for h in holes:
            if h["axis"]==axis:
                stations.setdefault(tuple(h["pos"]),[]).append(h)
        block=[]
        for group in stations.values():
            if sum(map(len,block))+len(group)>25:
                pages.append((axis,block))
                block=[]
            block.append(group)
        if block:
            pages.append((axis,block))
    return pages


def bore_map(sheet,o,axis,block):
    """One enlarged true projection and its keyed drilling schedule."""
    view=AXES[axis]
    key=XYZ[axis]
    mat=axes(view)
    pts=o["box"]@mat.T
    w,h=np.ptp(pts,axis=0)
    s,label=scale_for(min(224/w,151/h))
    paths=project(o["body"],view)
    tr=draw_scaled(sheet,paths,np.array([153.,155.]),pts.mean(axis=0),s)
    # Keep numbered balloons clear of the outline and of earlier leaders.
    p0=np.vstack([xy[:-1] for layer,xy in paths if layer=="VISIBLE"])*s+tr
    p1=np.vstack([xy[1:] for layer,xy in paths if layer=="VISIBLE"])*s+tr
    vec=p1-p0
    length2=np.maximum(np.sum(vec*vec,axis=1),1.e-14)
    def clearance(q):
        t=np.clip(np.sum((q-p0)*vec,axis=1)/length2,0.,1.)
        return np.min(np.linalg.norm(q-p0-t[:,None]*vec,axis=1))
    txt=sheet.text
    txt(17,258,view.upper()+"    /    "+key+" AXIS    /    BORE LOCATIONS",3.8,"DIM","bold")
    txt(17,51,"Numbers identify coaxial features. All coordinates use the assembly origin.",3.5,"LABEL")
    centres=[]
    for group in block:
        centre=mat@np.insert(group[0]["pos"],axis,0)*s+tr
        r=max(g["diameter"] for g in group)*s/2
        centres.append((centre,r))
        x,y=centre
        sheet.line(x-r-1,y,x+r+1,y,"CENTRE")
        sheet.line(x,y-r-1,x,y+r+1,"CENTRE")
    used=[]
    for i,(pos,r) in enumerate(centres,1):
        for extension in (8,13,18,24,30,42):
            good=False
            for angle in (45,135,-45,-135,0,90,180,-90,20,70,110,160,-20,-70,-110,-160):
                a=math.radians(angle)
                u=np.array([math.cos(a),math.sin(a)])
                at=pos+u*(r+extension)
                if not (22<at[0]<286 and 65<at[1]<246):
                    continue
                if any(np.linalg.norm(at-q)<10 for q in used):
                    continue
                if any(np.linalg.norm(at-q)<radius+5 for q,radius in centres):
                    continue
                if clearance(at)<4.4:
                    continue
                if any(np.linalg.norm(pos+u*np.clip((q-pos)@u,r,r+extension)-q)<radius+1.1
                       for j,(q,radius) in enumerate(centres,1) if i!=j):
                    continue
                if any(np.linalg.norm(pos+u*np.clip((q-pos)@u,r,r+extension)-q)<4.2 for q in used):
                    continue
                good=True
                break
            if good:
                break
        assert good,("Bore label could not be placed",i,pos)
        used.append(at)
        start=pos+u*r
        sheet.path([start,at-u*3.6],"DIM")
        sheet.arrow(*start,*u,True)
        sheet.style("DIM")
        sheet.pdf.setFillColor("#FFFFFF")
        sheet.pdf.circle(*at,3.6,stroke=1,fill=1)
        sheet.pen=""
        sheet.ms.add_circle(at,3.6,dxfattribs={"layer":"DIM"})
        txt(at[0],at[1]-1.1,str(i),3.15,"DIM","bold","mid")
    txt(302,258,"BORE SCHEDULE   /   "+key,3.9,"DIM","bold")
    txt(302,250,"Assembly datum    /    mm",3.35,"LABEL")
    x,y=XYZ.replace(key,"")
    columns=(302,313,329,348,367,387)
    for col,text in zip(columns,("No.","Ø",x,y,key+" min",key+" max")):
        txt(col,241,text,3.3,"LABEL","bold")
    sheet.line(302,238.5,404,238.5)
    v=233
    for i,group in enumerate(block,1):
        for h in group:
            for col,val in zip(columns,[i,h["diameter"],*h["pos"],h["start"],h["end"]]):
                txt(col,v,fmt(val),3.35,"TEXT",limit=15.8)
            v-=6
        sheet.line(302,v+4.15,404,v+4.15)
    txt(302,72,"READING THE TABLE",3.4,"DIM","bold")
    txt(302,65,"Limits describe each cylindrical face in CAD.",3.35)
    txt(302,59,"Confirm cut depth and thread details before machining.",3.35)
    txt(302,53,"Multiple rows per number share a centre location.",3.35)
    return label


def run(step,report,metadata,dest,only=None):
    config=json.loads(Path(metadata).read_text(encoding="utf-8-sig"))
    base,parts=read(step,report)
    digest=hashlib.sha256(Path(step).read_bytes()).hexdigest()
    cut=dest/"profiles"
    sheets=dest/"sheets"
    for folder in (dest,cut,sheets):
        folder.mkdir(exist_ok=True,parents=True)
    skip={val for item in config.values() for val in item.get("same",[])}
    item_names=[name for name in sorted(parts) if name not in skip and not name.startswith("OD-")
                and not config.get(name,{}).get("skip")]
    ga="GA"
    pages=[]
    by_name={}
    for tag in [ga]+item_names:
        if only and tag not in only:
            continue
        pages.append((tag,None))
        if tag==ga:
            continue
        by_name[tag]=bores(parts[tag]["body"])
        maps=map_pages(config[tag],by_name[tag])
        if maps:
            config[tag]["maps"]=list(range(len(pages)+1,len(pages)+len(maps)+1))
            pages.extend((tag,m) for m in maps)
    path=dest/"Sedef-02-drawings.pdf"
    pdf=canvas.Canvas(str(path),pagesize=(420*mm,297*mm),pageCompression=1,invariant=1)
    pdf.setTitle("Sedef 02  /  Engineering review")
    pdf.setAuthor("Open Dedica")
    audit={"step_sha256":digest,"pages":[]}
    for n,(tag,bore_data) in enumerate(pages,1):
        print("A3",tag,flush=True)
        general=tag==ga
        if general:
            tessellate(base)
            box=bounds(base)
            o={"body":base,"box":box}
            info=dict(title="General arrangement",material="OD-000 datum frame",process="Packaging review",
                      finish="Provisional",tol="Unverified",hold="Confirm clearances, fasteners, routing and service access on a disconnected sample.",
                      datum="Envelope includes fitted parts in their displayed positions.",
                      features=[f"{len(parts)} bodies in the source assembly.",f"{len(item_names)} component drawings follow.",
                                "Width including projections    "+fmt(box[1,0]-box[0,0]),
                                "Height above base    "+fmt(box[1,1]-box[0,1]),
                                "Depth including handle    "+fmt(box[1,2]-box[0,2])])
            info.update(config.get(ga,{}))
            groups={"S":"Body and frame","T":"Thermal and pump support","E":"Electrical carrier and keys",
                    "V":"Valve support","M":"Inserts and location","F":"Fasteners","OD-":"Shared reference"}
            info["counts"]={k+"    /    "+v:sum(i.startswith(k) for i in parts)
                            for k,v in groups.items() if any(i.startswith(k) for i in parts)}
            holes=[]
        else:
            o=parts[tag]
            info=dict(title=tag.replace("_"," "),material="Pending",process="Pending",finish="Pending",
                      tol="Proposed ±0.2 mm",hold="Confirm material, tolerances and physical fit before release.")
            info.update(config[tag])
            holes=by_name[tag]
            for repeat in info.get("same",[]):
                other=parts[repeat]
                assert np.allclose(np.ptp(o["box"],axis=0),np.ptp(other["box"],axis=0),atol=.005)
                assert abs(o["volume"]/other["volume"]-1)<.0001
        sheet=Sheet(pdf)
        page_id=tag
        if bore_data:
            axis,block=bore_data
            scale=bore_map(sheet,o,axis,block)
            page_id=tag+"_map_"+str(n)
            info["title"]+="   /   Bore map "+XYZ[axis]
            holes=[h for group in block for h in group]
        else:
            scale=drawing(sheet,o,info,holes,general)
            notes(sheet,o,info,holes,general)
        frame(sheet,page_id,n,len(pages),scale,digest,info,general)
        pdf.bookmarkPage(page_id)
        pdf.addOutlineEntry(tag+"   "+info["title"],page_id)
        row=dict(id=page_id,page=n,qty=len(info.get("same",[]))+1,scale=scale,
                 dimensions=[round(d,4) for d in sheet.dimensions],holes=holes)
        if info.get("flat") and not bore_data:
            ax=XYZ.index(info["flat"])
            row["section"]=flat_dxf(o,ax,cut/(tag+"_HOLD.dxf"))
        sheet.save(sheets/(page_id+".dxf"))
        audit["pages"].append(row)
    pdf.save()
    with pymupdf.open(path) as doc:
        assert len(doc)==len(pages)
        for page,entry in zip(doc,audit["pages"]):
            assert abs(page.rect.width/mm-420)<.01 and abs(page.rect.height/mm-297)<.01
            assert entry["id"] in page.get_text() and "FOR REVIEW" in page.get_text()
    (dest/"drawings.json").write_text(json.dumps(audit,indent=2)+"\n",encoding="utf-8")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for arg in ("step","report","metadata","dest"):
        parser.add_argument(arg,type=Path)
    parser.add_argument("--only",nargs="+")
    run(**vars(parser.parse_args()))
