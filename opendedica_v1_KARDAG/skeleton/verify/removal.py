"""Probe G10 versus C09 after a 15 mm drop at -50 degrees, advancing in 5 mm steps."""
from check import *
from OCP.gp import gp_Vec
from concurrent.futures import ProcessPoolExecutor
def block(offset):
    od=step(baseline)
    unlocked=swing(od['OD-G10'],-50)
    rows=[]
    for advance in range(offset,151,20):
        t=gp_Trsf()
        t.SetTranslation(gp_Vec(0,-15,advance))
        sh=unlocked.Moved(TopLoc_Location(t))
        d=BRepExtrema_DistShapeShape(sh,od['OD-C09'])
        assert d.IsDone()
        rows.append([advance,round(d.Value(),6),d.InnerSolution()])
    return rows
if __name__=='__main__':
    with ProcessPoolExecutor(max_workers=4) as pool:
        samples=sorted(row for rows in pool.map(block,[0,5,10,15]) for row in rows)
    data={'source_hash':hashfile(baseline),'columns':['advance_Z_mm','C09_gap_mm','inside'],'samples':samples}
    (here/'removal.json').write_text(json.dumps(data,indent=1)+'\n')
    print(min(samples,key=lambda r:r[1]))
    assert len(samples)==31 and all(r[1]>0 and not r[2] for r in samples)
