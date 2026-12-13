"""1:1 mm review profiles. Confirm real tooling before use."""
from review import *
import ezdxf
folder=ROOT/'manufacturing'
def dxf(sketch,file):
    writer=ExportDXF()
    writer.add_shape(sketch)
    writer.write(folder/file)
    doc=ezdxf.readfile(folder/file)
    assert len(doc.modelspace())>0 and not doc.audit().has_errors
    print(file,len(doc.modelspace()))
def profiles():
    for key,axis,level in [('F01-01','x',-106),('F08-02','z',47.5),('F09-09','y',234),('F09-10','y',233.15),('F09-06','z',314)]:
        part=import_brep(CACHE/("read-"+key+".brep"))
        plane={'z':Plane.XY,'y':Plane.XZ,'x':Plane.YZ}[axis]
        plane=plane.offset(-level if axis=='y' else level)
        profile2=section(part,section_by=plane)
        dxf(plane.to_local_coords(profile2),key+'_midsection.dxf')
    dxf(wordmark(),'front_signature.dxf')
    lettering=Sketch(Compound(children=[face for ((x,_),text) in zip((*KEYS,(DIAL,DZ)),LEGENDS)
        for face in (Pos(x,TEXT_Z)*Text(text,TYPE_SIZE,font="Arial",font_style=FontStyle.BOLD)).faces()]+list((Pos(0,238)*wordmark()).faces())))
    dxf(lettering,'fascia_marking.dxf')
    svg=ExportSVG()
    svg.add_shape(wordmark())
    svg.write(folder/'signature.svg')
    # Horizontal development calculated on the neutral axis. Sides are 24 mm to tangency.
    doc=ezdxf.new('R2010',units=4)
    m=doc.modelspace()
    for layer,color in [('BLANK',7),('ROLL_LIMITS_REFERENCE',4),('AFTER_FORM_ONLY',1)]:doc.layers.add(layer,color=color)
    R,t,K=18,2,.42
    length=math.pi/2*(R+t*K)
    half=79+length+24
    m.add_lwpolyline([(-half,222),(half,222),(half,312),(-half,312)],close=True,dxfattribs={'layer':'BLANK'})
    for x in [-79-length,-79,79,79+length]:
        m.add_line((x,222),(x,312),dxfattribs={'layer':'ROLL_LIMITS_REFERENCE'})
    for x,z in (*KEYS,(DIAL,DZ)):m.add_circle((x,z),9 if x==DIAL else 8.6,dxfattribs={'layer':'AFTER_FORM_ONLY'})
    doc.saveas(folder/'nose_development.dxf')
    assert not ezdxf.readfile(folder/'nose_development.dxf').audit().has_errors
    print("Bend allowance",length,"blank",2*half)
if __name__=='__main__':profiles()
