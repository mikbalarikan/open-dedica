"""Second measurement of delivered coupons, independent of generation."""
from build import modules,save,root
import build
modules()
import trimesh,numpy as np
b=build.b
f=root/'delivery/coupons'
data={}
for k,dims in dict(comb=[54,25,6],tongue=[10,18,6],bridge=[24,13.2,11.8],pin=[4,4,14]).items():
    t=trimesh.load_mesh(f/(k+'.stl'))
    s=b.import_step(f/(k+'.step'))
    assert abs(t.extents-dims).max()<.01 and abs(np.array(list(s.bounding_box().size))-dims).max()<.01
    assert s.is_valid and t.is_volume and t.is_watertight and t.is_winding_consistent and len(s.solids())==1
    assert abs(s.volume-t.volume)/s.volume<.001
    data[k]=dict(dimensions=t.extents.tolist(),step_mm3=s.volume,STL_mm3=t.volume,triangles=len(t.faces),closed=True)
    if k=='comb':
        ds=sorted(round(c.radius*2,3) for c in s.faces() if c.geom_type==b.GeomType.CYLINDER)
        assert ds==[4.2,4.4,4.6],ds
        xs=sorted(set(round(float(v[0]),4) for v in t.vertices if abs(v[1]-15)<.01))
        sizes=[round(xs[i+1]-xs[i],3) for i in (0,2,4)]
        assert sizes==[10.3,10.5,10.7],(sizes,xs)
        data[k].update(bores=ds,slots=sizes)
save(f/'measurements.json',data)
print('Coupon sizes, bores, slots, STEP and STL passed.')
