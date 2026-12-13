"""STEP readback, static screening and configuration checks. Read-only on CAD."""
from export import *
import time
V=ROOT/"validation"
M=json.loads((ROOT/"engineering/parts.json").read_text())
def readback():
    master=ROOT/"cad/assembly/Eli_Belinde_master.step"
    a=import_step(master)
    print("STEP",a.label,len(a.children),len(a.solids()),flush=True)
    parts={}
    rows=[]
    for sub in a.children:
        print(sub.label,len(sub.children),flush=True)
        for part in sub.children:
            key=part.label[:6]
            p=M[key]
            b=bounds(part)
            de=max(abs(i-j) for i,j in zip(b,p["OD_bounds"]))
            ve=abs(part.volume/p["volume"]-1)
            assert key not in parts
            rows.append([key,sub.label,part.label,len(part.solids()),part.is_valid,de,ve])
            if de>.01 or ve>1e-4 or not part.is_valid:print("read error",rows[-1])
            s=Rot(90,0,0)*Pos(0,16,-32)*part
            parts[key]=s
            export_brep(s,CACHE/("read-"+key+".brep"))
    assert set(parts)==set(M)
    table(V/"translation.csv",["part","module","label","solids","valid","bound_error_mm","relative_volume_error"],rows)
    (V/"step_sha256.txt").write_text(hashlib.sha256(master.read_bytes()).hexdigest()+"  Eli_Belinde_master.step\n")
    return parts
def table(file,header,rows):
    with file.open("w",newline="") as f:
        w=csv.writer(f)
        w.writerow(header)
        w.writerows(rows)
def load():
    return {k:import_brep(CACHE/("read-"+k+".brep")) for k in M}
if __name__=="__main__":
    parts=readback() if "read" in sys.argv else load()
    if "clash" in sys.argv:inspect_pairs(parts,"static.csv")
