"""Tessellate the measured STEP solids in their shared coordinate frame."""
import sys
import json
from pathlib import Path
import trimesh
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.StlAPI import StlAPI_Writer
from review_step import read_step, match, delta

def main(folder):
    _, solids=read_step((folder/'Sedef-02.step').read_text(encoding='latin-1'))
    records=json.loads((folder/'result.json').read_text())['bodies']
    assert len(records)==len(solids)
    out=folder/'mesh'
    out.mkdir(exist_ok=True)
    writer=StlAPI_Writer()
    writer.ASCIIMode=False
    summary=[]
    for i,j in match(solids,records).items():
        a,b=solids[i],records[j]
        center,box,rel=delta(a,b)
        assert center<.01 and rel<.0001,(b['name'],center,box,rel)
        shape=a['shape']
        tess=BRepMesh_IncrementalMesh(shape,.016,False,.18,True)
        path=out/(b['name']+'.stl')
        assert tess.IsDone() and writer.Write(shape,str(path))
        mesh=trimesh.load_mesh(path)
        assert mesh.volume>0
        summary.append(dict(name=b['name'],triangles=len(mesh.faces),watertight=bool(mesh.is_watertight),
                            volume_error=round(abs(mesh.volume/b['volume']-1),6)))
    print(len(summary),'solids',sum(m['triangles'] for m in summary),'triangles')
    (folder/'tessellation.json').write_text(json.dumps(summary,indent=2)+'\n')

if __name__=='__main__':
    main(Path(sys.argv[1]))
