"""Independent of renderer. Report nominal geometry only, never electrical ratings."""
from looms import paths,R,s,table,V,bounds,gap
from itertools import combinations
data=[]
def nearest(k,j):
    b=paths[j] if j in paths else s[j]
    extra=R[j][3]/2 if j in paths else 0
    return paths[k].distance_to(b)-R[k][3]/2-extra
for k,j in combinations(paths,2):
    if k[:3]==j[:3]:continue
    data.append([k,j,nearest(k,j)])
for k in paths:
    for j in (['OD-E01','OD-E02','F06-20'] if k[:3] in ('L01','L02') else ['OD-H11','OD-S01','OD-G01']):
        data.append([k,j,nearest(k,j)])
table(V/'separation.csv',['route','neighbour','nominal_bound_mm'],data)
for a,b in [('L01','L03'),('L01','L04'),('L02','L03'),('L02','L04'),('L03','L04'),('L01','OD-E'),('L02','OD-E'),('L03','OD-H'),('L04','OD-H')]:
    print(a,b,min([r for r in data if r[0].startswith(a) and r[1].startswith(b)],key=lambda r:r[-1]))
assert min(r[-1] for r in data)>0
