"""Bound G10 movement against critical new faces by recursive intervals."""
from build import *
import build,math
modules()
b=build.b
from OCP.BRepExtrema import BRepExtrema_DistShapeShape as Gap
def fromfile(k):return b.import_step(folder(k)/(k+'.step'))
def gap(a,c):
    d=Gap(a.wrapped,c.wrapped)
    if not d.IsDone():raise ArithmeticError('extrema')
    return d.Value()
def motion():
    src=get(ass/'placements.json')
    g=next(x for x in walk(b.import_step(ass/'KARDAG.step')) if x.label=='OD-G10')
    sb=src['OD-G10']['bbox']
    radius=max(math.hypot(x,z-32) for x in sb[0::3] for z in sb[2::3])
    neighbours=['TC-C17','TC-C18','TC-C33']
    portal=b.Compound(children=[fromfile(k) for k in neighbours])
    axis=b.Axis((0,0,32),(0,1,0))
    output={'assembly':sha(ass/'KARDAG.step'),'G10_radius_bound':radius,'targets':neighbours}
    def phase(name,pose,start,end,reach):
        samples={}
        def sample(q):
            if q not in samples:samples[q]=gap(pose(q),portal)
            return samples[q]
        leaves=[]
        def explore(a,c,depth):
            m=(a+c)/2
            d=sample(m)
            lower=d-reach((c-a)/2)
            if lower>.1 or depth>=11 or d<.0001:
                leaves.append([a,c,m,d,lower])
            else:
                explore(a,m,depth+1)
                explore(m,c,depth+1)
        sample(start);sample(end)
        explore(start,end,0)
        result=dict(intervals=leaves,endpoints=[sample(start),sample(end)],minimum_sample=min(samples.values()),continuous_lower_bound=min(q[4] for q in leaves))
        output[name]=result
        print(name,len(samples),result['minimum_sample'],result['continuous_lower_bound'],flush=True)
    phase('lock_deg',lambda a:g.rotate(axis,a),-55,10,lambda t:2*radius*math.sin(math.radians(t)/2))
    unlocked=g.rotate(axis,-50)
    phase('lower_mm',lambda d:b.Pos(0,-d,0)*unlocked,0,15,lambda t:t)
    phase('remove_mm',lambda d:b.Pos(0,-15,d)*unlocked,0,150,lambda t:t)
    output['cup_gap']=sb[1]-34
    output['lowered_cup_gap']=sb[1]-15-34
    # Continuous W19 translation. A separating box axis suffices. Never treat a box overlap as proof of collision.
    key=next(k for k in src if k.startswith('TC-W19'))
    sweep=src[key]['bbox'][:]
    sweep[5]+=401
    gaps={}
    for k,doc in src.items():
        if k==key:continue
        v=doc['bbox']
        gaps[k]=max(max(sweep[i]-v[i+3],v[i]-sweep[i+3]) for i in range(3))
    output['W19']={'swept_bbox':sweep,'gaps_lower_bound':gaps,'review':{k:v for k,v in gaps.items() if v<=0}}
    save(ass/'motion.json',output)
if __name__=='__main__':motion()
