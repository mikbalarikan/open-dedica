#version 330
in vec2 uv;
uniform sampler2D coords,normals,depthmap;
uniform mat3 camera,sun;
uniform float height;
out vec4 result;
const float tau=6.2831853;
float sat(float x){return clamp(x,0.,1.);}
float random(vec2 a){return fract(52.982*fract(dot(a,vec2(.06711056,.00583715))));}
float shadowing(vec3 p, vec3 n,float seed,float floorw){
    vec3 q=sun*(p+n*.50);
    vec2 st=vec2(.5)+q.xy*vec2(.5625,1.)/1860.;
    float ref=.5-q.z/4800.;
    vec2 v=vec2(cos(seed),sin(seed));
    float sumd=0.,count=0.;
    for(int i=0;i<16;i++){
        vec2 disk=v*(float(i)*mix(2.6,6.7,floorw));
        float dd=(ref-texture(depthmap,st+disk*vec2(.5625,1.)/1860.).r)*4800.;
        float k=smoothstep(1.,5.,dd);
        sumd+=clamp(dd,0.,440.)*k;count+=k;
        v=mat2(-.73737,.67549,-.67549,-.73737)*v;
    }
    float width=2.+mix(.18,.41,floorw)*sumd/max(1.,count);
    width=min(width,mix(47.,148.,floorw));
    float f=0.;
    vec3 normal=sun*n;
    for(int i=0;i<44;i++){
        vec2 disk=v*sqrt((float(i)+.5)/44.)*width;
        float dep=texture(depthmap,st+disk*vec2(.5625,1.)/1860.).x;
        float bias=clamp(dot(normal.xy,disk)/max(.15,normal.z),-16.,16.);
        float d=(ref-dep)*4800.+bias;
        f+=smoothstep(.4,1.5,d)*(1.-smoothstep(50.,610.,d));
        v=mat2(-.73737,.67549,-.67549,-.73737)*v;
    }
    return f/44.;
}
float occlusion(vec3 p,vec3 n,float seed){
    vec2 dir=vec2(cos(seed),sin(seed));
    float acc=0.;
    float texheight=float(textureSize(coords,0).y);
    float px=height/texheight;
    for(int i=0;i<28;i++){
        float s=(float(i)+.55)/28.;
        float radius=px*1.5+48.*s*s;
        vec3 d=texture(coords,uv+radius*dir*vec2(.5625,1.)/height).xyz-p;
        float dist2=max(dot(d,d),.0001);
        float facing=max(0.,dot(n,d)*inversesqrt(dist2)-.06);
        acc+=facing/(1.+dist2*.00098);
        dir=mat2(-.73737,.67549,-.67549,-.73737)*dir;
    }
    return clamp(acc/28.,0.,.85);
}
vec3 softbox(vec3 r,vec3 at,float edge){
    return vec3(smoothstep(edge,edge+.14,dot(r,normalize(at))));
}
void main(){
    vec3 world=texture(coords,uv).xyz;
    vec4 v=texture(normals,uv);
    int m=int(v.w+.5);
    vec3 eye=transpose(camera)*vec3(0,0,1);
    vec3 n=normalize(v.xyz);
    if(dot(n,eye)<0.)n*=-1.;
    float seed=random(gl_FragCoord.xy)*tau;
    float block=shadowing(world,n,seed,m==0?1.:0.);
    float ao=occlusion(world,n,seed+1.76);
    vec3 c;
    if(m==0){
        float grad=smoothstep(.04,1.,uv.y);
        vec3 base=mix(vec3(.88,.905,.917),vec3(.695,.751,.79),grad);
        base+=.042*(1.-length((uv-.5)*vec2(1.5,1.)));
        vec2 r=(world.xz-vec2(-2,-102))/vec2(180,253);
        float soft=exp(-dot(r,r)*1.44);
        c=base*(1.-.34*block)*(1.-.32*soft)*(1.-.80*ao);
    }else{
        vec3 R=reflect(-eye,n);
        float key=sat(dot(n,normalize(vec3(-.52,1.,.38))));
        float rim=sat(dot(n,normalize(vec3(.43,.35,-1.))));
        float fill=sat(dot(n,normalize(vec3(.56,.10,.57))));
        float fr=pow(1.-sat(dot(n,eye)),4.);
        vec3 base=vec3(.96,.99,1.);
        if(m==2)base=vec3(.43,.525,.595);
        if(m==4)base=vec3(.116,.179,.20);
        if(m==5)base=vec3(.69,.84,.90);
        if(m==6)base=vec3(.67,.72,.76);
        c=base*(.515+.032*n.y+.13*fill+.11*rim+.365*key*(1.-.82*block));
        c+=vec3(.19,.23,.30)*(.44-.39*key)*.17;
        vec3 spec=softbox(R,vec3(-.8,.65,.06),.67)+softbox(R,vec3(.3,.8,-.6),.77)+softbox(R,vec3(.88,.06,.24),.91);
        c+=.06*spec+.092*fr;
        c+=.088*clamp((world.y+10.)/260.,0.,1.)-.014;
        if(m==3){
            c=mix(vec3(.07,.096,.13),vec3(.51,.58,.65),smoothstep(-1.,.9,R.y));
            c+=spec*.58+vec3(.28)*exp(-abs(R.y+.13)*12.);
            c+=.15*fr+.105*key;
        }
        c*=1.-.066*block;
        c*=1.-min(.75,ao*1.7);
    }
    float edge=0.;
    if(m!=0){
        vec2 k=1./vec2(textureSize(coords,0));
        vec3 diff1=texture(normals,uv+vec2(k.x,0)).xyz-n;
        vec3 diff2=texture(normals,uv+vec2(0,k.y)).xyz-n;
        edge=clamp(max(length(diff1),length(diff2))-.18,0.,1.);
        c+=.085*edge*float(m==1);
    }
    result=vec4(c,1.);
}
