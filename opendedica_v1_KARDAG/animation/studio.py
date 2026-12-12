"""Local studio renderer. Offscreen OpenGL 3.3, no external assets."""
from motion import *
import moderngl as gl, time,sys,subprocess,os,re
import imageio_ffmpeg
from pathlib import Path
out=Path(__file__).resolve().parent
tmp=out/'.scratch'
tmp.mkdir(exist_ok=True)
g=gl.create_standalone_context(require=330)
print(g.info['GL_RENDERER'],flush=True)
def shader(name):
    text=Path(__file__).with_name(name).read_text(encoding='utf8')
    if name=='finish.glsl':
        import xml.etree.ElementTree as ET
        d=ET.parse(root/'concept/kardag/wordmark.svg').getroot().find('{*}path').attrib['d']
        code=[]
        for row in re.findall('M([^Z]+)Z',d):
            coords=np.array([float(i) for i in re.findall(r'-?[0-9.]+',row)]).reshape(-1,2)
            for a,b in zip(coords,np.roll(coords,-1,axis=0)):
                if a[1]==b[1]:continue
                code.append('if(((p.y>%.5f)!=(p.y>%.5f)) && p.x<%.5f+(p.y - %.5f)*%.8f) on=!on;'%(a[1],b[1],a[0],a[1],(b[0]-a[0])/(b[1]-a[1])))
        text=text.replace('//MARK','\n'.join(code))
    return text
quad="""#version 330
out vec2 uv;
void main(){uv=vec2((gl_VertexID<<1)&2,gl_VertexID&2);gl_Position=vec4(uv*2.-1.,0,1);}
"""
vtx="""#version 330
in vec3 pos;
in vec3 normal;
in float material;
uniform mat3 view;
uniform vec3 frame;
uniform vec3 off;
uniform vec2 turn;
out vec3 N;
out vec3 point;
flat out int mat;
void main(){
mat3 r=mat3(turn.x,0,-turn.y,0,1,0,turn.y,0,turn.x);
point=r*pos+off;
vec3 v=view*point;
gl_Position=vec4((v.xy-frame.xy)*vec2(1.125,2.)/frame.z,-v.z/2400.,1.);
N=r*normal;mat=int(material+.5);
}
"""
fragment="""#version 330
in vec3 N; in vec3 point; flat in int mat;
layout(location=0) out vec4 norm;
layout(location=1) out vec4 coord;
void main(){norm=vec4(normalize(N),float(mat));coord=vec4(point,1.);}
"""
depth="""#version 330
void main(){}
"""
shadow=g.program(vertex_shader=vtx,fragment_shader=depth)
surface=g.program(vertex_shader=vtx,fragment_shader=fragment)
light=g.program(vertex_shader=quad,fragment_shader=shader('light.glsl'))
last=g.program(vertex_shader=quad,fragment_shader=shader('finish.glsl'))
def unit(q):
    return q/np.maximum(np.linalg.norm(q,axis=-1,keepdims=True),1e-12)
def mesh(p):
    v,f=coords(p)
    xyz=v[f]
    ns=unit(np.cross(xyz[:,1]-xyz[:,0],xyz[:,2]-xyz[:,0]))
    # Average the normals of smooth tessellation patches only; retain machined edges.
    normals=np.repeat(ns[:,None,:],3,1)
    _,iv=np.unique(np.round(v,4),axis=0,return_inverse=True)
    group=iv.flatten()[f]
    sm=np.zeros((len(v),3))
    for i in range(3):np.add.at(sm,group[:,i],ns)
    sm=unit(sm)[group]
    use=(sm*normals).sum(-1)>.959
    normals[use]=sm[use]
    key=p['code']
    material=1
    if key.startswith('OD-C') and key!='OD-C01':material=2
    if key.startswith('OD-H') or key in ('OD-G04','OD-G01','OD-G10','TC-F22','TC-C23'):material=3
    if key.startswith('OD-E'):material=4
    if key.startswith('TC-W') and key not in ('TC-W26','TC-W04','TC-W19'):material=2
    if key=='TC-W02':material=5
    if key=='TC-C15':material=6
    rows=np.full((len(f),3,1),material)
    if key=='OD-G10':rows[xyz[:,:,2].mean(1)>87]=1
    return np.concatenate((xyz,normals,rows),axis=2).astype('f4')
def vao(data):
    buf=g.buffer(data.tobytes())
    return g.vertex_array(surface,[(buf,'3f 3f 1f','pos','normal','material')]),g.vertex_array(shadow,[(buf,'3f 16x','pos')])
vaos=[vao(mesh(p)) for p in parts]
floor=vao(np.array([[x,-33.05,z,0,1,0,0]for x,z in [(-16000,-16000),(-16000,16000),(16000,16000),(-16000,-16000),(16000,16000),(16000,-16000)]],dtype='f4'))[0]
def tex(wh,dtype='f2'):
    t=g.texture(wh,4,dtype=dtype);t.filter=(gl.NEAREST,gl.NEAREST);t.repeat_x=t.repeat_y=False
    return t
def matrix(p,name,value):p[name].write(np.asarray(value.T,dtype='f4').tobytes())
def vector(p,name,v):p[name].value=tuple(float(x) for x in v)
def draw(prog,which,poses):
    for i,(ofs,ca,sa) in enumerate(poses):
        vector(prog,'off',ofs);prog['turn'].value=(ca,sa)
        vaos[i][which].render()
def source(axis):
    z=unit(np.array(axis));x=unit(np.cross([0,1,0],z))
    return np.array([x,np.cross(z,x),z])
sun=source([-.52,1,.38])
maptex=g.depth_texture((3584,3584));maptex.compare_func='';maptex.repeat_x=maptex.repeat_y=False;maptex.filter=(gl.NEAREST,gl.NEAREST)
shadowf=g.framebuffer(depth_attachment=maptex)
matrix(shadow,'view',sun);matrix(light,'sun',sun)
shadow['frame'].value=(0,0,1860)
light['depthmap'].value=0;light['normals'].value=1;light['coords'].value=2
last['image'].value=0
lightq=g.vertex_array(light,[]);lastq=g.vertex_array(last,[])
def setup(w,h,ss):
    global scene,lighting,final,norm,points,lum
    res=(int(w*ss),int(h*ss))
    norm=tex(res);points=tex(res,'f4');lum=tex(res)
    scene=g.framebuffer([norm,points],g.depth_renderbuffer(res))
    lighting=g.framebuffer([lum])
    final=g.framebuffer([tex((w,h),'f1')])
    last['factor'].value=ss
def frame(t):
    poses=[pose(p,t) for p in parts]
    cam,x,y,h=camera(t)
    g.enable_only(gl.DEPTH_TEST)
    shadowf.use();shadowf.clear(depth=1)
    draw(shadow,1,poses)
    scene.use();scene.clear(0,0,0,0,depth=1)
    matrix(surface,'view',cam);surface['frame'].value=(float(x),float(y),float(h))
    surface['off'].value=(0,0,0);surface['turn'].value=(1,0)
    floor.render();draw(surface,0,poses)
    g.disable(gl.DEPTH_TEST)
    lighting.use();maptex.use(0);norm.use(1);points.use(2)
    matrix(light,'camera',cam);light['height'].value=h
    lightq.render(vertices=3)
    final.use();lum.use(0)
    lastq.render(vertices=3)
    return final.read(components=3,alignment=1)
def main():
    cmd=sys.argv[1:]
    movie=cmd[0]=='movie'
    w,h,ss=(1920,1080,2) if movie else (960,540,2)
    setup(w,h,ss)
    ff=imageio_ffmpeg.get_ffmpeg_exe()
    raw=[ff,'-y','-hide_banner','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{h}','-r','60','-i','pipe:','-vf','vflip,scale=out_color_matrix=bt709:out_range=tv']
    start=time.time()
    if movie:
        enc=subprocess.Popen(raw+['-threads','5','-vcodec','libx264','-pix_fmt','yuv420p','-crf','15','-preset','fast','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart','-metadata','title=KARDAG Espresso | D12 • Assembly',str(tmp/'film.mp4')],stdin=subprocess.PIPE)
        for i in range(60*duration):
            enc.stdin.write(frame(i/60))
            if i%60==0: print(i,round(time.time()-start,2),flush=True)
        enc.stdin.close(); assert enc.wait()==0
    else:
        for item in cmd:
            subprocess.run(raw+['-frames:v','1',str(tmp/('frame'+item+'.png'))],input=frame(float(item)),check=True)
            print(item,round(time.time()-start,2),flush=True)
if __name__=='__main__':main()
