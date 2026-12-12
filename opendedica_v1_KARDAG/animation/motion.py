"""D12 exploded study. Y vertical, Z toward operator. Distances in mm."""
import numpy as np, math,json,base64
from pathlib import Path
root=Path(__file__).resolve().parents[1]
parts=json.loads((root/'assembly/viewer-data.js').read_text(encoding='utf-8-sig').split('=',1)[1].strip().rstrip(';'))
box=json.loads((root/'assembly/placements.json').read_text())
assert len(parts)==84 and {p['id'] for p in parts}==set(box)
duration=16
def ease(t,start,end):
    u=max(0,min(1,(t-start)/(end-start)))
    return u*u*u*(10+u*(-15+6*u))
def tween(t,a,b):return 1-ease(t,a,b)
def pose(p,t):
    n=p['id']; k=n[:6]; c=k[3:]
    def shift(v,a,b):return np.array(v,dtype=float)*tween(t,a,b)
    # Floating plate and feet lower together as the foot stack closes.
    base=shift([0,110,0],1.15,2.85)
    d=np.zeros(3)
    angle=0.
    if k=='OD-C01':pass
    elif c=='C15': d=-base
    elif c=='C38': d=-base*.5
    elif c=='F22': d=shift([0,69,0],1.55,2.95)
    elif c=='C16': d=shift([0,45,0],1.72,2.98)
    elif c=='C02':d=shift([30,59,0],2.,3.24)
    elif c in ('C03','H01'):
        d=shift([0,55,-22],2.12,3.28)
        if c=='H01':d+=shift([0,100,0],3.12,4.35)
    elif c in ('C04','H11'):
        d=shift([0,88,-8],2.21,3.54)
        if c=='H11':d+=shift([0,111,0],3.28,4.56)
    elif c in ('C05','W25','G01','G04'):
        d=shift([0,81,0],2.8,4.05)
        if c in ('G01','G04'):
            d+=shift([0,-33,123],3.3,4.28)+shift([0,-42,0],4.28,5.12)
        if c=='W25':d+=shift([0,26,0],3.9,4.62)
    elif c in ('C07','H22','H24'):
        d=shift([-94,45,0],2.1,3.4)
        if c in ('H22','H24'):d+=shift([0,86 if c=='H22' else 56,0],3.36,4.48)
    elif c in ('C08','E01'):
        d=shift([95,31,0],2.32,3.68)
        if c=='E01':d+=shift([0,89,0],3.48,4.82)
    elif c=='W26':d=shift([0,0,65],2.54,3.56) if n.endswith('02') else shift([0,24,0],1.3,2.3)
    elif c in ('C11','C14','F21','W11','W16','W27'):
        d=shift([0,0,-204],4.3,5.92)
        if c in ('W27','C14','F21'):d+=shift([0,0,-50],3.46,4.45)
    elif c=='C19':d=shift([-108 if n.endswith('L') else 108,0,-204],4.3,5.92)
    elif c=='C12':d=shift([-391,0,0],6.14,7.72)
    elif c in ('C13','C34','C35','E02','F19'):
        d=shift([377,0,0],5.52,7.1)
        if c in ('C34','F19'):d+=shift([92,0,0],4.1,5.42)
        if c=='C35':d+=shift([-126,0,0],4.75,5.58)
        if c=='E02':d+=shift([-71,0,0],4.25,5.23)
    elif c in ('C17','C18'):d=shift([(-1 if c=='C17' else 1)*90,0,164],5.47,6.94)
    elif c=='C33':d=shift([0,79,154],6.3,7.56)
    elif c in ('C32','C28','F17'):
        d=shift([0,122,125],6.92,8.4)
        if c!='C32':d+=shift([0,0,88],7.96,9.16)
    elif c=='C31':d=shift([0,265,0],7.7,9.24)
    elif c in ('C06','C29','W02','W03','W04','W05','W06','W07','W08','W09','W18','F18','C37'):
        d=shift([0,0,-475],8.52,10.37)
        if c=='F18':d-=base
        if c in ('W02','W04','C37','W05','W06'):
            d+=shift([0,113,0],6.74,8.33)
        if c in ('W04','C37'):d+=shift([0,64,0],7.75,8.68)
        if c=='C37':d+=shift([0,20,0],8.16,8.85)
    elif c=='W19': d=shift([0,0,441],9.65,11.37)-base
    elif c in ('C21','C22','C23','C24','C27','C36'):
        d=shift([0,0,298],11.43,12.87)+shift([0,34,0],9.45,11.42)
        if c in ('C22','C36'):d+=shift([0,34,0],9.4,10.26)
        if c in ('C23','C24'):d+=shift([0,68 if c=='C23' else 41,0],9.98 if c=='C23' else 9.55,11.25 if c=='C23' else 10.8)
        if c=='C27':d+=shift([0,0,45],10.14,11.26)
    elif c=='G10':
        d=shift([0,53,330],10.9,12.5)+shift([0,-15,0],13.36,13.94)+shift([0,0,150],12.41,13.39)
        angle=-50*ease(t,11.04,12.49)*tween(t,13.97,14.86)
    else:raise ValueError(n)
    a=math.radians(angle)
    ca,sa=math.cos(a),math.sin(a)
    return base+d+np.array([-32*sa,0,32*(1-ca)]),ca,sa
def coords(p):
    v=np.frombuffer(base64.b64decode(p['v']),dtype='<i2').reshape((-1,3))*.01+p['center']
    tri=np.frombuffer(base64.b64decode(p['t']),dtype='<u4').reshape((-1,3))
    return v,tri
def basis(t):
    # Slow pan across the exposed left side, ending on the badge and grip.
    az=math.radians(-52-10*ease(t,0,6)+33*ease(t,6,15.95))
    el=math.radians(21+5*ease(t,.1,5)-12*ease(t,7,15.9))
    x=np.array([math.cos(az),0,-math.sin(az)])
    z=np.array([math.sin(az)*math.cos(el),math.sin(el),math.cos(az)*math.cos(el)])
    return np.array([x,np.cross(z,x),z])
def corners():
    a=np.array([box[p['id']]['bbox'] for p in parts])
    return np.stack([np.where(np.array([q&1,q&2,q&4])!=0,a[:,3:],a[:,:3]) for q in range(8)],axis=1)
verts=corners()
def fit(t):
    params=[pose(p,t) for p in parts]
    off=np.array([p[0] for p in params]); cs=np.array([p[1:] for p in params])
    v=verts.copy()
    v[:,:,0]=verts[:,:,0]*cs[:,0,None]+verts[:,:,2]*cs[:,1,None]
    v[:,:,2]=-verts[:,:,0]*cs[:,1,None]+verts[:,:,2]*cs[:,0,None]
    pts=(v+off[:,None,:]).reshape((-1,3))@basis(t).T
    lo,hi=pts.min(0),pts.max(0)
    centre=(hi+lo)*.5
    return np.array([*centre[:2],max((hi[0]-lo[0])*9/16/.922,(hi[1]-lo[1])/.87)])
def track():
    x=np.linspace(0,duration,161)
    a=np.stack([fit(t) for t in x])
    t=np.arange(-22,23)*.1
    w=np.exp(-.5*(t/.575)**2);w/=sum(w)
    a=np.stack([np.convolve(np.pad(v,22,mode='edge'),w,'valid') for v in a.T],axis=1)
    return x,a
times,curve=track()
def camera(t):
    ax=basis(t)
    u,v,h=[np.interp(t,times,z) for z in curve.T]
    return ax,u,v,h*(1.03+.068*math.exp(-((t-8.93)/.9)**2))
if __name__=='__main__':
    print(len(parts),sum(len(coords(p)[1]) for p in parts))
    for t in range(17):print(t,curve[t*10].round(2))
    assert all(np.max(abs(pose(p,duration)[0]))==0 for p in parts)
