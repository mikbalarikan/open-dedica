"""Four dry dimensional trials. Units mm. Profiles use local bed coordinates."""
from pathlib import Path
import os
for key in ('OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[key]='1'
from OCP.OSD import OSD_ThreadPool
pool=OSD_ThreadPool.DefaultPool_s(1)
pool.SetNbDefaultThreadsToLaunch(1)
from OCP.Font import Font_FontMgr
from OCP.TCollection import TCollection_AsciiString as A
Font_FontMgr.GetInstance_s().AddFontAlias(A('singleline'),A('Relief SingleLine CAD'))
from build123d import Solid, Plane, Edge, Face, Wire, export_step, export_stl, import_step

def brick(x,y,z,w,d,h):
    return Solid.make_box(w,d,h,Plane(origin=(x,y,z)))

def models(tongue=10.,pin=4.,side=(.15,.25,.35),radial=(.10,.20,.30),
           relief=.8,lines=(.8,1.,1.2,1.4),span=10.8,web=1.2,wipe=.8):
    """Separate gauges. No inferred production offset."""
    if len(side)!=3 or len(radial)!=3:
        raise ValueError('Three positions per series required')
    h=6.
    yield 'tongue',brick(0,0,0,tongue,18,h)
    yield 'pin',Solid.make_cylinder(pin/2,14,Plane(origin=(pin/2,pin/2,0)))
    plan=Wire.make_polygon([(3,0,0),(54,0,0),(54,25,0),(0,25,0),(0,3,0)],close=True)
    gauge=Solid.extrude(Face(plan),(0,0,h))
    for x,s,r in zip((9,27,45),side,radial):
        width=tongue+2*s
        gauge=gauge.cut(brick(x-width/2,15,-1,width,11,h+2),
            Solid.make_cylinder(pin/2+r,h+2,Plane(origin=(x,7,-1))))
    yield 'comb',gauge
    # Same skins and cavity height as the side trial. Open ends expose sag.
    length=sum(3*w for w in lines)+2.4*(len(lines)-1)+3.6
    depth=span+2*web
    sample=brick(0,0,0,length,depth,11).cut(brick(-1,web,3,length+2,span,5))
    outer=[e for e in sample.edges() if abs(e.center().Y)<1e-6 and
           abs(e.center().Z-11)<1e-6 and abs(e.length-length)<1e-6]
    if len(outer)!=1:raise RuntimeError('Wipe edge is ambiguous')
    sample=sample.fillet(wipe,outer)
    x=1.8
    for w in lines:
        sample=sample.fuse(brick(x,depth/2-4,11,w,8,relief),
                           brick(x+2*w,depth/2-4,11,w,8,relief))
        x+=3*w+2.4
    yield 'bridge',sample

def main():
    root=Path(__file__).resolve().parent
    for name,s in models():
        if not s.is_valid or len(s.solids())!=1:raise RuntimeError(name)
        s=s.solids()[0]
        s.label=name
        step=root/(name+'.step')
        if not export_step(s,step):raise RuntimeError(step)
        if not export_stl(s,root/(name+'.stl'),tolerance=.008,angular_tolerance=.06):
            raise RuntimeError(name)
        check=import_step(step)
        if not check.is_valid or abs(check.volume-s.volume)>1e-5:raise RuntimeError(name)
        print(name,round(s.volume,6),tuple(check.bounding_box().size))

if __name__=='__main__':main()
