"""Conservative continuous lower bound for frame and button clearance."""
from build import *
import build, math
import numpy as np
modules()
b=build.b
from OCP.BRepExtrema import BRepExtrema_DistShapeShape
from OCP.BRepBndLib import BRepBndLib
from OCP.Bnd import Bnd_Box
def bbox(o):
    bb=Bnd_Box()
    BRepBndLib.AddOptimal_s(o.wrapped,bb,False,True)
    return list(bb.Get())
def faces(t):
    f=list(t.faces())
    return f,np.array([bbox(s) for s in f])
names=['TC-C12','TC-C13','TC-C17','TC-C18','TC-C33','TC-C34','TC-C35','TC-W26','TC-C31','TC-C32','OD-E02']
objects={o.label:o for o in walk(b.import_step(ass/'KARDAG.step'))}
g=objects['OD-G10']
gf,gboxes=faces(g)
low,high=gboxes[:,:3],gboxes[:,3:]
r=max(math.hypot(x,z-32) for x in [low[:,0].min(),high[:,0].max()] for z in [low[:,2].min(),high[:,2].max()])
fixed={k:faces(o) for k,o in objects.items() if k[:6] in names}
def lower_gap(q,h,z):
    # Transform each initial face box conservatively under the rigid motion.
    a=math.radians(q)
    rot=np.array([[math.cos(a),0,math.sin(a)],[0,1,0],[-math.sin(a),0,math.cos(a)]])
    mid=((low+high)/2-[0,0,32])@rot.T+[0,-h,32+z]
    ext=(high-low)/2@abs(rot).T
    lo,hi=mid-ext,mid+ext
    loc=b.Pos(0,-h,32+z)*b.Rot(0,q,0)*b.Pos(0,0,-32)
    bound=11.
    for k,(sf,bb) in fixed.items():
        hit=np.flatnonzero(np.all((hi+bound>=bb[:,:3].min(0)) & (lo-bound<=bb[:,3:].max(0)),axis=1))
        if not len(hit):continue
        d=np.maximum(lo[hit,None,:]-bb[None,:,3:],bb[None,:,:3]-hi[hit,None,:])
        ok=(np.maximum(d,0)**2).sum(2)<=bound**2
        if not ok.any():continue
        A=b.Compound([gf[i].moved(loc) for i in hit[ok.any(1)]])
        B=b.Compound([sf[j] for j in np.flatnonzero(ok.any(0))])
        gtest=BRepExtrema_DistShapeShape(A.wrapped,B.wrapped)
        assert gtest.IsDone()
        bound=min(bound,gtest.Value())
    return bound
evidence={'sha256':sha(ass/'KARDAG.step'),'targets':list(fixed),'radial_ceiling':r,'max_reported_distance':11}
for key,start,end,pose,limit in [('swing',-55,10,lambda q:(q,0,0),2),('lower',0,15,lambda h:(-50,h,0),0),('pull',0,150,lambda z:(-50,15,z),0)]:
    values={}
    def sample(q):
        if q not in values:values[q]=lower_gap(*pose(q))
        return values[q]
    ranges=[]
    def interval(x,y):
        m=(x+y)/2
        movement=2*r*math.sin(math.radians((y-x)/4)) if key=='swing' else (y-x)/2
        lower=min(sample(x),sample(y))-movement
        if lower>limit or y-x<.01:ranges.append([x,y,lower])
        else:interval(x,m);interval(m,y)
    for q in range(start,end,5):interval(q,q+5)
    evidence[key]=dict(values=values,intervals=ranges,minimum=min(values.values()),continuous_bound=min(row[2] for row in ranges),required=limit)
    print(key,len(values),min(values.values()),evidence[key]['continuous_bound'],flush=True)
    save(ass/'clearance.json',evidence)
    assert evidence[key]['continuous_bound']>limit
