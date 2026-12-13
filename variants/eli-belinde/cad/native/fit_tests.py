"""Tests added to the service model after the first drive access screen."""
from review import *
import ezdxf
from fabrication import dxf
s={k:import_brep(CACHE/('service-'+k+'.brep')) for k in json.loads((ROOT/'engineering/service.json').read_text())}
bb={k:bounds(p) for k,p in s.items()}
drives=json.loads((ROOT/'engineering/service_drives.json').read_text())
result=[]
for k,a,dia,reach in [('F06-21','y',2.3,22),('F06-22','y',2.3,22),('F03-48','z',5,19),('F03-49','z',5,19),('F03-52','z',5,19),('F03-53','z',5,19)]:
    _,pt,axis,d,length=next(v for v in drives if v[0]==k)
    x,y,z=pt
    test=cyl(x,y+.11,z,dia/2,reach,'y') if a=='y' else cyl(x,y,z+.58*d+.05,dia/2,reach)
    if a=='z':
        test+=cyl(x,y,z+.58*d+10,5.5,9)
    hits=[]
    for j,q in s.items():
        if j==k or gap(bounds(test),bb[j])>1e-6:continue
        v=common(test,q)
        if v>1e-5:hits.append(j)
    result.append([k,dia,reach,' '.join(hits) or 'clear'])
table(V/'short_tools.csv',['id','shaft_diameter','axial_reach','obstructions'],result)
print(result)
# Compare the true 2D aperture at the inside chamfer root and liner projection.
for key,axis,level in [('F01-01','x',-106),('F01-02','x',106),('F09-04','x',-98),('F09-05','x',98),('R09-10','y',233.15),('F09-44','y',231.25),('F09-45','y',231.25),('F03-01','x',5),('F03-10','z',100),('F03-11','z',166),('F03-12','z',206)]:
    plane={'z':Plane.XY,'y':Plane.XZ,'x':Plane.YZ}[axis]
    plane=plane.offset(-level if axis=='y' else level)
    dxf(plane.to_local_coords(section(s[key],section_by=plane)),key+'_service_section.dxf')
for key,sign in [('F09-04',-1),('F09-05',1)]:
    ap=profile(97 if sign==1 else -99,[(60,60),(140,60),(117,126),(87,126)],2,9)
    uncovered=ap.volume-common(ap,s[key])
    assert abs(uncovered)<1e-4
    print('Uncovered area',key,uncovered/2)
