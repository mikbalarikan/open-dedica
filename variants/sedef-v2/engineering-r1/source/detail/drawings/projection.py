"""Read unmodified NX exports and derive first-angle views in the OD frame."""
import math
from collections import defaultdict
from pathlib import Path
import json

import numpy as np
from scipy.optimize import linear_sum_assignment
from OCP.gp import gp_Ax2, gp_Dir, gp_Pln, gp_Pnt
from OCP.TopAbs import TopAbs_SOLID, TopAbs_EDGE, TopAbs_FACE, TopAbs_REVERSED
from OCP.TopExp import TopExp_Explorer
from OCP.TopoDS import TopoDS
from OCP.STEPControl import STEPControl_Reader
from OCP.Interface import Interface_Static
from OCP.IFSelect import IFSelect_RetDone
from OCP.collections import Sequence_TCollection_AsciiString
from OCP.Bnd import Bnd_Box
from OCP.BRepBndLib import BRepBndLib
from OCP.BRepGProp import BRepGProp
from OCP.GProp import GProp_GProps
from OCP.BRepAdaptor import BRepAdaptor_Curve, BRepAdaptor_Surface
from OCP.BRepTools import BRepTools
from OCP.BRepLib import BRepLib
from OCP.GeomAbs import GeomAbs_Cylinder, GeomAbs_Line, GeomAbs_Circle
from OCP.HLRAlgo import HLRAlgo_Projector
from OCP.HLRBRep import HLRBRep_Algo, HLRBRep_HLRToShape, HLRBRep_PolyAlgo, HLRBRep_PolyHLRToShape
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.GCPnts import GCPnts_QuasiUniformDeflection
from OCP.BRepAlgoAPI import BRepAlgoAPI_Section

# Viewer direction and sheet right direction in the assembly frame.
VIEWS = {
    'front': ((0,0,1), (1,0,0)),
    'left': ((-1,0,0), (0,0,1)),
    'top': ((0,1,0), (1,0,0)),
    'iso': ((1,1,1), (1,0,-1)),
}
AXES = {0: 'left', 1: 'top', 2: 'front'}


def each(shape, kind):
    explorer = TopExp_Explorer(shape, kind)
    while explorer.More():
        yield explorer.Current()
        explorer.Next()


def bounds(shape):
    b = Bnd_Box()
    BRepBndLib.AddOptimal_s(shape, b, False, False)
    return np.array((b.CornerMin().Coord(), b.CornerMax().Coord()))


def read(step, report):
    reader = STEPControl_Reader()
    Interface_Static.SetIVal_s('read.precision.mode', 1)
    Interface_Static.SetRVal_s('read.precision.val', 1e-6)
    assert reader.ReadFile(str(step)) == IFSelect_RetDone and reader.TransferRoots()
    units = Sequence_TCollection_AsciiString()
    reader.FileUnits(units, Sequence_TCollection_AsciiString(), Sequence_TCollection_AsciiString())
    assert units.Length() and all(units.Value(i+1).ToCString().lower() in ('mm','millimeter','millimetre')
                                  for i in range(units.Length()))
    base = reader.OneShape()
    model = json.loads(Path(report).read_text(encoding='utf-8-sig'))
    assert model['result'] == 'PASS'
    targets = model['bodies']
    raw = []
    for body in each(base, TopAbs_SOLID):
        p = GProp_GProps()
        BRepGProp.VolumeProperties_s(body,p,1e-8,True,False)
        raw.append(dict(body=body, box=bounds(body), volume=p.Mass()))
    assert len(raw) == len(targets) > 0
    def compare(a, b):
        bb = np.array(b.get('optimal_bbox') or b['bbox']).reshape(2,3)
        return float(np.max(abs(a['box']-bb))), abs(a['volume']/b['volume']-1)
    costs = [[d + 100*r for d,r in (compare(a,b) for b in targets)] for a in raw]
    out = {}
    for i,j in zip(*linear_sum_assignment(costs)):
        a, b = raw[i], targets[j]
        d,r = compare(a,b)
        assert d < .01 and r < .0001, (b['name'],d,r)
        out[b['name']] = a
    assert len(out) == len(targets)
    return base, out


def axes(name):
    n, u = (np.array(v) / np.linalg.norm(v) for v in VIEWS[name])
    return np.array([u, np.cross(n,u)])


def sample(c, tol):
    if c.GetType() == GeomAbs_Line:
        return np.array([c.Value(t).Coord() for t in (c.FirstParameter(), c.LastParameter())])
    sampler = GCPnts_QuasiUniformDeflection(c,tol)
    if not sampler.IsDone():
        raise RuntimeError('Curve sampling failed')
    return np.array([sampler.Value(i + 1).Coord() for i in range(sampler.NbPoints())])


def project(shape, name, general=False):
    viewer, right = VIEWS[name]
    pr = HLRAlgo_Projector(gp_Ax2(gp_Pnt(), gp_Dir(*viewer), gp_Dir(*right)))
    if general:
        algo = HLRBRep_PolyAlgo(shape)
        algo.Projector(pr)
        algo.Update()
        lines = HLRBRep_PolyHLRToShape()
        lines.Update(algo)
    else:
        algo = HLRBRep_Algo()
        algo.Add(shape)
        algo.Projector(pr)
        algo.Update()
        algo.Hide()
        lines = HLRBRep_HLRToShape(algo)
    paths = []
    for mode, groups in [('HIDDEN',('HCompound','OutLineHCompound')),
                         ('TANGENT',('Rg1LineVCompound',)),
                         ('VISIBLE',('VCompound','OutLineVCompound'))]:
        if mode == 'HIDDEN' and (general or name == 'iso'):
            continue
        for typ in groups:
            gp = getattr(lines,typ)()
            if gp.IsNull():
                continue
            BRepLib.BuildCurves3d_s(gp)
            for edge in each(gp,TopAbs_EDGE):
                c = BRepAdaptor_Curve(TopoDS.Edge(edge))
                path = sample(c,.009)[:,:2]
                if len(path) >= 2 and np.ptp(path,axis=0).max() > (.12 if general else .0002):
                    paths.append((mode,path))
    if not paths:
        raise RuntimeError('Empty projection ' + name)
    return paths


def bores(body):
    """Merge the split angular surfaces of full cylindrical bores."""
    groups = defaultdict(list)
    for face in each(body, TopAbs_FACE):
        f = TopoDS.Face(face)
        s = BRepAdaptor_Surface(f)
        if s.GetType()!=GeomAbs_Cylinder or f.Orientation()!=TopAbs_REVERSED:
            continue
        cyl=s.Cylinder()
        vec=np.array(cyl.Axis().Direction().Coord())
        axis=int(abs(vec).argmax())
        if abs(vec[axis])<.999999:
            continue
        loc=cyl.Location().Coord()
        u0,u1,v0,v1=BRepTools.UVBounds_s(f)
        depth=sorted((loc[axis]+v0*vec[axis],loc[axis]+v1*vec[axis]))
        key=(axis, *(round(loc[i],5) for i in range(3) if i!=axis),round(2*cyl.Radius(),5))
        groups[key].append((u1-u0,*depth))
    holes=[]
    for (axis,a,b,d),parts in sorted(groups.items()):
        # Blind bores from opposite faces can share an axis and diameter.
        # Never combine those across a solid web in the middle.
        spans=[]
        for angle,start,end in sorted(parts,key=lambda p:p[1]):
            if not spans or start > spans[-1][2]+1.e-5:
                spans.append([angle,start,end])
            else:
                spans[-1][0]+=angle
                spans[-1][2]=max(spans[-1][2],end)
        for angle,start,end in spans:
            if angle > 2*math.pi-.0001:
                holes.append(dict(axis=axis, pos=[a,b], diameter=d,
                                  start=round(float(start),5),end=round(float(end),5)))
    return holes


def section(body,axis,offset):
    """Yield true section edges in view coordinates at an absolute datum."""
    pos=np.eye(3)[axis]
    cut=BRepAlgoAPI_Section(body,gp_Pln(gp_Pnt(*(pos*offset)),gp_Dir(*pos)))
    assert cut.IsDone()
    frame=axes(AXES[axis])
    for edge in each(cut.Shape(), TopAbs_EDGE):
        c=BRepAdaptor_Curve(TopoDS.Edge(edge))
        yield c,sample(c,.003) @ frame.T


def tessellate(body):
    mesh=BRepMesh_IncrementalMesh(body,.055,False,.2,False)
    assert mesh.IsDone()
