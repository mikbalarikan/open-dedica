#version 330
uniform sampler2D image;
uniform int factor;
in vec2 uv;
out vec4 final;
void main(){
    ivec2 fromPixel=ivec2(gl_FragCoord.xy)*factor;
    vec3 c=vec3(0.);
    for(int y=0;y<factor;y++)for(int x=0;x<factor;x++)
        c+=texelFetch(image,fromPixel+ivec2(x,y),0).rgb;
    c/=float(factor*factor);
    c=pow(max(c,vec3(0.)),vec3(.83));
    c-=.50*max(c-vec3(.89),vec3(0.));
    vec2 p=vec2((uv.x-.036),(.089-uv.y)*.5625)*5680.;
    if(p.x>=-1. && p.x<564. && p.y>=-4. && p.y<=101.){
        float weight=0.;
        vec2 centre=p;
        for(int i=0;i<4;i++)for(int j=0;j<4;j++){
            p=centre+(vec2(i,j)-1.5)*5680.*float(factor)/float(textureSize(image,0).x)/4.;
            bool on=false;
            //MARK
            if(on)weight+=.0625;
        }
        c=mix(c,vec3(.13,.19,.23),weight);
    }
    final=vec4(c,1.);
}
