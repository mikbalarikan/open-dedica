"""Check every source face against its nearest corresponding STEP face of the same surface type."""
from check import *
from collections import defaultdict
def profiles(sh):
    d=defaultdict(list)
    for f in features(sh):
        t=BRepAdaptor_Surface(TopoDS.Face_s(f)).GetType().name
        d[t].append(box(f))
    return d
def pair(s,t):
    a,b=profiles(s),profiles(t)
    assert a.keys()==b.keys()
    out={}
    for family in a:
        first=a[family]
        second=b[family]
        assert len(first)==len(second)
        worst=0
        # One-to-one, unmatched nearest box in all six dimensions.
        for r in first:
            if r in second:second.remove(r)
            else:
                near=min(second,key=lambda q:delta(q,r))
                worst=max(worst,delta(r,near))
                second.remove(near)
        out[family]=[len(first),worst]
    return out
sk_path=here.parent/'skeleton.step'
sk=step(sk_path)
od=step(baseline)
rows={k:pair(v,sk[k]) for k,v in od.items()}
report={'source':hashfile(baseline),'skeleton':hashfile(sk_path),'metrics':['count','max_mm'],'rows':rows}
(here/'faces.json').write_text(json.dumps(report,indent=1)+'\n')
entries=[v for row in rows.values() for v in row.values()]
print(sum(v[0] for v in entries),max(v[1] for v in entries))
assert max(v[1] for v in entries)<=.1
