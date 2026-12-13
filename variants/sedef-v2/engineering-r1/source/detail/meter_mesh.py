from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
import mesh
shape=mesh.read_step(Path('release/OD-H24-reference.step').read_text('latin1'))[1][0]['shape']
tess=mesh.BRepMesh_IncrementalMesh(shape,.016,False,.18,True)
assert tess.IsDone() and mesh.StlAPI_Writer().Write(shape,'detail/run3/mesh/OD-H24.stl')
