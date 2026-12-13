"""Vector A3 sheet in millimetres. Shared drawing operations for PDF and DXF."""
import math
from pathlib import Path

import ezdxf
from ezdxf.enums import TextEntityAlignment
import numpy as np
from reportlab.lib.units import mm
from reportlab.pdfbase.pdfmetrics import stringWidth

# RGB and nominal pen widths in mm. DXF colours use a dark-background palette.
PENS = {
    "BORDER": ("1D3041", .34, 7), "RULE": ("91A1A8", .16, 8),
    "LABEL": ("42586A", .16, 7), "TEXT": ("152C3C", .22, 7),
    "VISIBLE": ("102331", .36, 7), "HIDDEN": ("7A8998", .17, 8),
    "TANGENT": ("6D808F", .14, 9), "SECTION": ("102331", .38, 7),
    "HATCH": ("7294A0", .15, 8), "CENTRE": ("41809B", .16, 4),
    "DIM": ("00675E", .20, 3), "ALERT": ("A5431E", .28, 30),
}
DASH = {"HIDDEN": [2.,1.1], "CENTRE":[5.,.9,.8,.9]}
FONTS = {"regular":"Helvetica", "bold":"Helvetica-Bold", "mono":"Courier"}
ALIGN = {"left":TextEntityAlignment.LEFT, "mid":TextEntityAlignment.CENTER,
         "right":TextEntityAlignment.RIGHT}


def fmt(v, places=3):
    return str(round(float(v),places)+0.).removesuffix(".0")


def wrap(text,width,size,font="regular"):
    lines=[]
    row=""
    for word in text.split():
        test=(row+" "+word).strip()
        if row and stringWidth(test,FONTS[font],size)>width:
            lines.append(row)
            row=word
        else:
            row=test
    return lines+[row]


class Sheet:
    def __init__(self,pdf):
        self.pdf=pdf
        self.doc=ezdxf.new("R2010",setup=True,units=ezdxf.units.MM)
        self.doc.header["$MEASUREMENT"]=1
        self.doc.header["$LTSCALE"]=1.
        self.ms=self.doc.modelspace()
        self.dimensions=[]
        for key,(rgb,width,index) in PENS.items():
            ltype="Continuous"
            if key in DASH:
                data=DASH[key]
                self.doc.linetypes.add(key+"_OD",[sum(data)]+[n*(-1)**i for i,n in enumerate(data)])
                ltype=key+"_OD"
            self.doc.layers.add(key,color=index,linetype=ltype,
                lineweight=min((13,15,18,20,25,30,35,40),key=lambda i:abs(i-100*width)))
        self.doc.styles.add("OD",font="Arial.ttf")
        self.doc.styles.add("OD_B",font="Arialbd.ttf")
        self.pdf.scale(mm,mm)
        self.pdf.setLineJoin(1)
        self.pdf.setLineCap(1)
        self.pen=""

    def style(self,key):
        if key!=self.pen:
            rgb,width,_=PENS[key]
            self.pdf.setLineWidth(width)
            self.pdf.setFillColor("#"+rgb)
            self.pdf.setStrokeColor("#"+rgb)
            self.pdf.setDash(DASH.get(key,[]))
            self.pen=key

    def path(self,points,key="RULE",dxf=True):
        self.style(key)
        p=self.pdf.beginPath()
        p.moveTo(*points[0])
        for q in points[1:]:
            p.lineTo(*q)
        self.pdf.drawPath(p)
        if dxf:
            if len(points)==2:
                self.ms.add_line(*points,dxfattribs={"layer":key})
            else:
                self.ms.add_lwpolyline(points,dxfattribs={"layer":key})

    def line(self,x,y,xx,yy,key="RULE",dxf=True):
        self.path([(x,y),(xx,yy)],key,dxf)

    def box(self,x,y,w,h,key="RULE"):
        self.path([(x,y),(x+w,y),(x+w,y+h),(x,y+h),(x,y)],key)

    def text(self,x,y,label,h=3.45,key="TEXT",face="regular",align="left",angle=0,limit=0,dxf=True):
        self.style(key)
        label=str(label)
        font=FONTS[face]
        if limit:
            h=min(h,limit/stringWidth(label,font,1))
        assert h>2.35, (label,h)
        self.pdf.saveState()
        self.pdf.translate(x,y)
        self.pdf.rotate(angle)
        self.pdf.setFont(font,h)
        self.pdf.drawString(-{"left":0,"mid":.5,"right":1}[align]*stringWidth(label,font,h),0,label)
        self.pdf.restoreState()
        if dxf:
            self.ms.add_text(label, height=h*.68, rotation=angle,
                dxfattribs={"layer":key,"style":"OD_B" if face=="bold" else "OD"}).set_placement(
                    (x,y),align=ALIGN[align])

    def arrow(self,x,y,ux,uy,dxf=False):
        # ux, uy point away from the tip.
        self.style("DIM")
        a=(x+ux*2.4-.42*uy,y+uy*2.4+.42*ux)
        b=(x+ux*2.4+.42*uy,y+uy*2.4-.42*ux)
        self.pdf.setDash()
        p=self.pdf.beginPath()
        p.moveTo(x,y)
        p.lineTo(*a)
        p.lineTo(*b)
        p.close()
        self.pdf.drawPath(p,stroke=0,fill=1)
        if dxf:
            self.ms.add_solid([(x,y),a,b],dxfattribs={"layer":"DIM"})

    def dim(self,start,end,ref,off,scale,vertical=False,diam=False):
        if end<start:
            start,end=end,start
        dim=(end-start)/scale
        assert dim>0 and abs(dim-round(dim,3))<.00051
        label=("Ø" if diam else "") + fmt(dim)
        sgn=1 if off>0 else -1
        def xy(a,b):
            return (b,a) if vertical else (a,b)
        p1=xy(start,ref)
        p2=xy(end,ref)
        d=self.ms.add_linear_dim(base=xy(start,ref+off),p1=p1,p2=p2,
            text="%%c<>" if diam else "<>",angle=90 if vertical else 0,
            override={"dimlfac":1/scale,"dimtxt":2.75,"dimexe":1.5,"dimexo":1,
                      "dimdec":3,"dimzin":8,"dimasz":2.4,"dimgap":.8,"dimtad":1,
                      "dimdsep":46,"dimtih":0,"dimtoh":0}, dxfattribs={"layer":"DIM"})
        d.render()
        self.dimensions.append(float(dim))
        t=ref+off
        wide=end-start>=max(10.,stringWidth(label,"Helvetica-Bold",3.9)+3)
        bot,top=(start,end) if wide else (start-4,end+4)
        self.path([xy(bot,t),xy(top,t)],"DIM",False)
        for a,move in ((start,1),(end,-1)):
            if off:
                self.path([xy(a,ref+sgn*.9),xy(a,t+sgn*1.6)],"DIM",False)
            self.arrow(*xy(a,t),*xy(move*(1 if wide else -1),0))
        u=t-1.3 if vertical else t+1.3
        if wide and off==0 and end-start<27:
            self.text(*xy((start+end)/2,u),label,3.25,"DIM","bold","mid",dxf=False)
        elif wide and off==0:
            self.text(*xy((start+end)/2+1.4,u),label,3.95,"DIM","bold","left",dxf=False)
        elif wide:
            self.text(*xy((start+end)/2,u),label,3.95,"DIM","bold","mid",90 if vertical else 0,dxf=False)
        else:
            self.text(*xy(top+1.3,u),label,3.95,"DIM","bold","left",90 if vertical else 0,dxf=False)

    def save(self,path):
        self.doc.saveas(path)
        check=ezdxf.readfile(path)
        assert not check.audit().errors
        values=[abs(d.get_measurement()*d.override().get("dimlfac",1.0))
                for d in check.modelspace().query("DIMENSION")]
        assert np.allclose(values,self.dimensions,atol=.0005), (values,self.dimensions)
        self.pdf.showPage()
