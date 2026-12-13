(()=>{
const $=id=>document.getElementById(id);const canvas=$('mesh'),viewport=$('spin');
let angle=.05,pitch=0.,zoom=1.04,style=0,draw=null,loading=false;
const paint=()=>{if(draw && !viewport.hidden)draw()};
async function init(){
 if(loading)return;loading=true;
 try{
 const gl=canvas.getContext('webgl2',{antialias:true,alpha:true,preserveDrawingBuffer:true});
 if(!gl)throw new Error('WebGL 2');
 const response=await fetch('./mesh.gz'); if(!response.ok)throw new Error('Mesh download failed');const bytes=new Uint8Array(await response.arrayBuffer());
 const payload=bytes[0]!==31 ? bytes.buffer : await new Response(new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();
 const [v,nt,nl]=new Uint32Array(payload,0,3);
 const shader=(type,s)=>{
   const sh=gl.createShader(type);gl.shaderSource(sh,s);gl.compileShader(sh);
   if(!gl.getShaderParameter(sh,gl.COMPILE_STATUS))throw new Error(gl.getShaderInfoLog(sh));
   return sh
 };
 const pg=gl.createProgram();
 gl.attachShader(pg,shader(gl.VERTEX_SHADER,`#version 300 es
 precision highp float;
 layout(location=0)in vec3 position;layout(location=1)in vec3 normal;layout(location=2)in vec3 paint;
 out vec3 norm;out vec3 col;uniform vec2 rot;uniform float zoom;
 vec3 orient(vec3 p){
    float u=cos(rot.x),v=sin(rot.x),s=sin(rot.y),c=cos(rot.y);
    vec3 t=vec3(p.x*u-p.y*v,p.x*v+p.y*u,p.z);
    return vec3(t.x,t.z*c+t.y*s,t.y*c-t.z*s);
 }
 void main(){
    vec3 p=orient(position/4096.-vec3(0.,0.,.10));
    gl_Position=vec4(p.x*zoom*.375,(p.y*zoom+.10)*.5,p.z*.215,1.);
    col=paint;norm=orient(normal);
 }`));
 gl.attachShader(pg,shader(gl.FRAGMENT_SHADER,`#version 300 es
 precision highp float;
 in vec3 norm;in vec3 col;out vec4 color;uniform int mode;
 void main(){
   vec3 n=normalize(norm);
   if(n.z>0.)n=-n;
   vec3 l=normalize(vec3(-.56,.74,-.73));
   float ambient=dot(n,l)*.5+.5;
   float rim=pow(1.-abs(n.z),4.);
   vec3 c=col*(.745+.322*ambient)+.059*rim;
   if(mode==1)c=vec3(.98,.945,.888)*(.47+.55*ambient)+.15*rim;
   if(mode==2)c=vec3(.82,.87,.90)*(.55+.52*ambient);
   if(mode==3)c=vec3(.10,.19,.245);
   color=vec4(c,1.);
 }`));
 gl.linkProgram(pg);if(!gl.getProgramParameter(pg,gl.LINK_STATUS))throw new Error('shader link');
 gl.useProgram(pg);
 function attr(i,data,kind,normal){
   gl.bindBuffer(gl.ARRAY_BUFFER,gl.createBuffer());gl.bufferData(gl.ARRAY_BUFFER,data,gl.STATIC_DRAW);
   gl.enableVertexAttribArray(i);gl.vertexAttribPointer(i,3,kind,normal,0,0)
 }
 attr(0,new Int16Array(payload,16,3*v),gl.SHORT,false);
 attr(1,new Int8Array(payload,16+6*v,3*v),gl.BYTE,true);
 attr(2,new Uint8Array(payload,16+9*v,3*v),gl.UNSIGNED_BYTE,true);
 gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,gl.createBuffer());
 gl.bufferData(gl.ELEMENT_ARRAY_BUFFER,new Uint32Array(payload,16+12*v,nt+nl),gl.STATIC_DRAW);
 const ur=gl.getUniformLocation(pg,'rot'),uz=gl.getUniformLocation(pg,'zoom'),um=gl.getUniformLocation(pg,'mode');
 gl.enable(gl.DEPTH_TEST);
 draw=()=>{
   gl.viewport(0,0,canvas.width,canvas.height);gl.clearColor(0,0,0,0);
   gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);
   gl.uniform2f(ur,angle,pitch);gl.uniform1f(uz,zoom);gl.uniform1i(um,style);
   if(style===2){gl.enable(gl.POLYGON_OFFSET_FILL);gl.polygonOffset(1,1)}
   gl.drawElements(gl.TRIANGLES,nt,gl.UNSIGNED_INT,0);
   if(style===2){
    gl.disable(gl.POLYGON_OFFSET_FILL);gl.uniform1i(um,3);
    gl.drawElements(gl.LINES,nl,gl.UNSIGNED_INT,4*nt)
   }
 };
 $('loading').hidden=true;paint();
 }catch(e){$('loading').textContent='预览加载失败，请使用支持 WebGL 2 的浏览器，或直接下载 Blender 工程。';console.error(e)}
}

let dragstart;
canvas.onpointerdown=e=>{dragstart=[e.clientX,e.clientY,angle,pitch];canvas.setPointerCapture(e.pointerId)};
canvas.onpointermove=e=>{
 if(!canvas.hasPointerCapture(e.pointerId))return;
 angle=dragstart[2]+(e.clientX-dragstart[0])/canvas.clientWidth*4.8;
 pitch=Math.min(.72,Math.max(-.72,dragstart[3]+(e.clientY-dragstart[1])/canvas.clientHeight*2.8));paint()
};
canvas.onwheel=e=>{e.preventDefault();zoom=Math.max(.8,Math.min(4.9,zoom*Math.exp(-e.deltaY*.0016)));paint()};
function choose(i){
 style=i;
 Array.from($('material').querySelectorAll('button')).forEach((btn,j)=>btn.setAttribute('aria-pressed',i===j));
 paint()
}
$('material').querySelectorAll('button').forEach((btn,j)=>btn.onclick=()=>{if(j==3){angle=0;pitch=0;zoom=1;paint()}else choose(j)});
canvas.onkeydown=e=>{
 if(['ArrowLeft','ArrowRight','ArrowUp','ArrowDown'].includes(e.key)){
   e.preventDefault();angle+=(e.key==='ArrowLeft'?-.09:e.key==='ArrowRight'?.09:0);
   pitch=Math.max(-.72,Math.min(.72,pitch+(e.key==='ArrowUp'?-.06:e.key==='ArrowDown'?.06:0)));paint()
 }
};
choose(0);init();

})();