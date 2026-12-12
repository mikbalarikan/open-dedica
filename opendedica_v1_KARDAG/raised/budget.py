"""Independent of the export generator. Static volume sensitivities, no flow model."""
import math as m,json
from pathlib import Path
root=Path(__file__).resolve().parent
data=json.loads((root/'water.json').read_text(encoding='utf-8-sig'))
p=data['TC-W19']['params']
def size(axis):
    a,b=p['drawer_'+axis+'_mm']
    return b-a
def capacity(pitch=0,roll=0,extra_wall=0,extra_floor=0):
    wall=p['wall_mm']+extra_wall
    w,d=size('x')-2*wall,size('z')-2*wall
    R,r=p['internal_plan_radius_mm'],p['internal_floor_fillet_mm']
    x,z=abs(m.tan(m.radians(roll))),abs(m.tan(m.radians(pitch)))
    # Support function of a rounded rectangular footprint.
    head=(w/2-R)*x+(d/2-R)*z+R*m.hypot(x,z)
    h=size('y')-p['freeboard_mm']-p['floor_mm']-extra_floor-head
    if h-head<r:raise ValueError('Clipped bottom requires a separate integral')
    def section(inset):
        return (w-2*inset)*(d-2*inset)-(4-m.pi)*(R-inset)**2
    # Independent midpoint slices through the root.
    n=20000
    curved=sum(section(r-m.sqrt(r*r-((i+.5)*r/n)**2)) for i in range(n))*r/n
    return ((h-r)*section(0)+curved)*.001
nom=capacity()
assert abs(nom-p['trial_useful_ceiling_ml'])<.00001
rows=[]
for a,b,e,f in [(0,0,0,0),(.5,0,0,0),(0,.5,0,0),(.5,.5,0,0),(1,0,0,0),(.5,0,.2,.2),(.5,.5,.2,.2)]:
    v=capacity(a,b,e,f)
    rows.append([a,b,e,f,round(v,3),round(v-1000,3)])
def threshold(residual):
    lo,hi=0.,2.
    for _ in range(46):
        t=(lo+hi)/2
        if capacity(t)>=1000+residual:lo=t
        else:hi=t
    return round(lo,6)
tank=data['TC-W02']['params']
head=tank['MAX_y_trial_mm']-tank['bottom_y_mm']
radius=tank['radius_trial_mm']
def tank_net(width,depth):
    return round((width*depth-(4-m.pi)*radius**2)*head/1000-tank['disp_test_ml'],5)
out={'units':'mm, degrees, mL','drawer_columns':['pitch','roll','extra per wall','extra floor','capacity','balance after 1 L'],
     'drawer':rows,'limiting_pitch_by_illustrative_residual_ml':{str(r):threshold(r) for r in [0,25,50,100]},
     'liner_width_depth_net_at_10_ml_intrusion':[[w,d,tank_net(w,d)] for w,d in [(156,34),(158,34),(156,34.5),(160,34),(156,35)]]}
print(json.dumps(out,ensure_ascii=False,indent=2))
