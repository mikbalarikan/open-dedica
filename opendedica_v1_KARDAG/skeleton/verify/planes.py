from check import *
od=step(baseline)
for d in [-55,-45,-35,-25,-15,-5,0,5,9,10,11,12]:
    print(d,dist(swing(od['OD-G10'],d),od['OD-C09']))
for left,right in [('C09','G01'),('C04','H11'),('C10','C05'),('C12','E02'),('C09','C12'),('C11','C12'),('C09','C13'),('C11','C13')]:
    print(left,right,dist(od['OD-'+left],od['OD-'+right]))
for k in ('OD-C09','OD-C02','OD-C11','OD-C10','OD-E02','OD-C12'):
    print(k)
    for f in features(od[k]):
        b=box(f)
        if k=='OD-E02':
            if b[5]>94.0:print(b)
        elif BRepAdaptor_Surface(TopoDS.Face_s(f)).GetType()==GeomAbs_Plane:print(b)
