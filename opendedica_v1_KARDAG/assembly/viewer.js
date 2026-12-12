'use strict';
const $=id=>document.getElementById(id), canvas=document.querySelector('canvas');
function start(){
 const gl=canvas.getContext('webgl2',{antialias:true,alpha:true});
 if(!gl)throw Error('WebGL 2 unavailable');
 const program=gl.createProgram();
 function shader(type,text){
  const s=gl.createShader(type);gl.shaderSource(s,text);gl.compileShader(s);
  if(!gl.getShaderParameter(s,gl.COMPILE_STATUS))throw Error(gl.getShaderInfoLog(s));gl.attachShader(program,s);
 }
 shader(gl.VERTEX_SHADER,`#version 300 es
 layout(location=0) in vec3 xyz;
 uniform vec3 offset;
 uniform vec2 angles,scale;
 out vec3 pos;
 void main(){
   vec3 a=xyz*.01+offset;
   float x=cos(angles.x)*a.x-sin(angles.x)*a.z;
   float z=sin(angles.x)*a.x+cos(angles.x)*a.z;
   pos=vec3(x,cos(angles.y)*a.y-sin(angles.y)*z,cos(angles.y)*z+sin(angles.y)*a.y);
   gl_Position=vec4(pos.xy*scale,-pos.z*.00085,1.);
 }`);
 shader(gl.FRAGMENT_SHADER,`#version 300 es
 precision highp float;
 in vec3 pos;
 uniform vec3 tint;
 out vec4 rgba;
 void main(){
   vec3 n=normalize(cross(dFdx(pos),dFdy(pos)));
   float k=.57+.38*max(0.,dot(n,normalize(vec3(-.45,.78,.5))))+.12*max(0.,dot(n,normalize(vec3(.92,.15,.32))));
   float s=.1*pow(max(0.,dot(n,normalize(vec3(-.25,.42,.88)))),26.);
   rgba=vec4(k*tint+s,1.);
 }`);
 gl.linkProgram(program);
 if(!gl.getProgramParameter(program,gl.LINK_STATUS))throw Error(gl.getProgramInfoLog(program));
 gl.useProgram(program);gl.enable(gl.DEPTH_TEST);
 const uni=k=>gl.getUniformLocation(program,k),offset=uni('offset'),angles=uni('angles'),scale=uni('scale'),color=uni('tint');
 const layers=['Outer shell','Controls','Brew tray','Rear vessel','Spill drawer','Retained mechanism','Hardware'];
 const layer=k=>k==='TC-W26'?0:k.startsWith('OD-E')||['TC-C34','TC-C35','TC-F19'].includes(k)?1:
 /^TC-C(21|22|23|24|27|36)$/.test(k)?2:k==='TC-W19'?4:k.startsWith('TC-W')||/^TC-(C06|C29|C37|F18)$/.test(k)?3:k.startsWith('OD-')?5:k.startsWith('TC-F')?6:0;
 layers.forEach((title,i)=>{let l=document.createElement('label');let t=document.createElement('input');t.id='layer'+i;t.type='checkbox';t.checked=true;l.append(t,title);$('layers').append(l)});
 function bytes(s){return Uint8Array.from(atob(s),c=>c.charCodeAt(0))}
 for(const p of parts){
  p.layer=layer(p.code);p.vao=gl.createVertexArray();gl.bindVertexArray(p.vao);
  const v=bytes(p.v),indices=bytes(p.t);p.count=indices.byteLength/4;
  gl.bindBuffer(gl.ARRAY_BUFFER,gl.createBuffer());gl.bufferData(gl.ARRAY_BUFFER,v,gl.STATIC_DRAW);
  gl.enableVertexAttribArray(0);gl.vertexAttribPointer(0,3,gl.SHORT,false,0,0);
  gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,gl.createBuffer());gl.bufferData(gl.ELEMENT_ARRAY_BUFFER,indices,gl.STATIC_DRAW);
  delete p.v;delete p.t;
 }
 for(const p of [...parts].sort((a,b)=>a.id.localeCompare(b.id)))$('pick').add(new Option(p.id,p.id));
 let yaw=-.56,elev=.30,drag=null;
 function pose(y,e){yaw=y;elev=e;draw()}
 function draw(){
  const d=Math.min(devicePixelRatio||1,2),w=Math.round(canvas.clientWidth*d),h=Math.round(canvas.clientHeight*d);
  if(!w||!h)return;
  if(canvas.width!==w||canvas.height!==h){canvas.width=w;canvas.height=h}
  gl.viewport(0,0,w,h);gl.clearColor(0,0,0,0);gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);
  const selected=parts.find(p=>p.id===$('pick').value),single=selected&&$('isolate').checked,travel=+$('travel').value,z=+$('zoom').value;
  const u=Math.min(w/(660+.75*travel),h/(515+.38*travel))*z/100;
  gl.uniform2f(scale,2*u/w,2*u/h);gl.uniform2f(angles,yaw,elev);
  let visible=0;
  for(const p of parts){
   if(single?p!==selected:!$('layer'+p.layer).checked)continue;
   visible++;
   let delta=p.layer===4?travel:0;
   const target=single?[selected.center[0],selected.center[1],selected.center[2]+delta]:[0,95,-90+travel*.4];
   gl.uniform3f(offset,p.center[0]-target[0],p.center[1]-target[1],p.center[2]+delta-target[2]);
   gl.uniform3fv(color,p===selected?[.23,.67,.77]:p.code==='TC-W02'?[.67,.85,.9]:p.layer===5?[.67,.75,.79]:p.layer===6?[.55,.64,.68]:[.985,.99,.985]);
   gl.bindVertexArray(p.vao);gl.drawElements(gl.TRIANGLES,p.count,gl.UNSIGNED_INT,0);
  }
  $('stroke').textContent=travel+' mm';$('scale').textContent=z+'%';
  $('note').textContent=selected?selected.name+' · '+selected.supply+(single||$('layer'+selected.layer).checked?'':' · layer hidden'):visible+' of '+parts.length+' occurrences visible';
 }
 canvas.onpointerdown=e=>{drag=[e.clientX,e.clientY,yaw,elev];canvas.setPointerCapture(e.pointerId)};
 canvas.onpointermove=e=>{if(drag)pose(drag[2]-(e.clientX-drag[0])*.009,Math.max(-1.57,Math.min(1.57,drag[3]+(e.clientY-drag[1])*.009)))};
 canvas.onlostpointercapture=canvas.onpointerup=canvas.onpointercancel=()=>drag=null;
 canvas.onwheel=e=>{e.preventDefault();$('zoom').value=+$('zoom').value*Math.exp(-e.deltaY*.001);draw()};
 for(const [k,y,e] of [['iso',-.56,.3],['front',0,0],['back',Math.PI,0],['right',Math.PI/2,0],['base',0,-Math.PI/2]])$(k).onclick=()=>pose(y,e);
 $('reset').onclick=()=>{layers.forEach((_,i)=>$('layer'+i).checked=true);$('isolate').checked=false;$('travel').value=0;$('zoom').value=100;$('pick').value='';pose(-.56,.3)};
 document.querySelectorAll('input,select').forEach(t=>t.oninput=draw);
 new ResizeObserver(draw).observe(canvas);draw();
}
try{start()}catch(e){$('err').hidden=false;console.error(e)}
