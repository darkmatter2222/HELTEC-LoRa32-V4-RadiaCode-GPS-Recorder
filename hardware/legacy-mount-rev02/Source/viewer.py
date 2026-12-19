from pathlib import Path
import base64,json
root=Path(__file__).resolve().parent.parent
data={p.stem:base64.b64encode(p.read_bytes()).decode() for p in sorted((root/'STL').glob('*.stl')) if int(p.name[:2])<8}
html="""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Heltec / V2 • Rev 02</title>
<style>*{box-sizing:border-box}body{font:15px system-ui,Arial,sans-serif;margin:0;background:#171b20;color:white}main{margin:auto;max-width:1400px;padding:3vh 4vw}header,aside,nav{display:flex;flex-wrap:wrap;align-items:center;gap:10px}
header{justify-content:space-between}h1{font-size:clamp(21px,3vw,38px);margin:0}b,output{color:#ffcf14;font-weight:650}b{font-size:12px;letter-spacing:.12em}canvas{display:block;width:100%;height:58vh;background:radial-gradient(#f1f4f6,#a6b0bd);border-radius:12px;margin:16px 0;touch-action:none;cursor:grab}button{padding:10px 15px;background:#303840;color:white;font:inherit;cursor:pointer;border:0;border-radius:8px}button[aria-pressed=true]{background:#ffcf14;color:#13161c}aside{margin:14px 0}input{accent-color:#fc0;flex:1}p{color:#d0d6da;line-height:1.55;margin:10px 0}small{color:#a4b0bc}</style>
<main><header><h1>Heltec Wireless Tracker V2</h1><b>DARKMATTER 2222 &nbsp; / &nbsp; REV 02</b></header>
<canvas aria-label="Rotate the printable parts"></canvas>
<nav></nav><aside><label for=s>Release tracker</label><input id=s type=range min=0 max=110 value=0><output>Locked</output></aside>
<p id=note></p><small>Drag to orbit · Scroll to zoom · Printable geometry only. Electronics, foam, fasteners and glass omitted.</small></main>
<script>
const meshData=DATA, canvas=document.querySelector('canvas'), slider=document.querySelector('input'), label=document.querySelector('output'), info=document.querySelector('#note'), gl=canvas.getContext('webgl',{antialias:true});
if(!gl){info.textContent='Open in a WebGL browser or consult the assembly guide.';throw Error('WebGL unavailable')}
let program=gl.createProgram();
function shader(type,src){let s=gl.createShader(type);gl.shaderSource(s,src);gl.compileShader(s);if(!gl.getShaderParameter(s,gl.COMPILE_STATUS))throw Error(gl.getShaderInfoLog(s));gl.attachShader(program,s)}
shader(gl.VERTEX_SHADER,`attribute vec3 p,n;uniform vec3 center,offset,scale;uniform float ax,ay,gate;varying vec3 N;
mat3 X(float a){float s=sin(a),c=cos(a);return mat3(1,0,0,0,c,s,0,-s,c);}
mat3 Y(float a){float s=sin(a),c=cos(a);return mat3(c,0,-s,0,1,0,s,0,c);}
void main(){mat3 cam=X(ax)*Y(ay);vec3 pivot=vec3(0.,-25.2,2.);vec3 v=cam*(X(gate)*(p-pivot)+pivot+offset-center);N=cam*X(gate)*n;gl_Position=vec4(v*scale,1.);}`);
shader(gl.FRAGMENT_SHADER,`precision mediump float;varying vec3 N;uniform vec3 paint;
void main(){vec3 n=normalize(N);float key=max(0.,dot(n,normalize(vec3(-.48,.7,.8))));
float gloss=pow(max(0.,dot(n,normalize(vec3(-.3,.48,1.)))),23.);
gl_FragColor=vec4(paint*(.57+.64*key)+vec3(.124*gloss+.08*pow(1.-abs(n.z),4.)),1.);}`);
gl.linkProgram(program);gl.useProgram(program);gl.enable(gl.DEPTH_TEST);
const U=n=>gl.getUniformLocation(program,n),parts=[];
for(const [name,raw] of Object.entries(meshData)){
 let src=new DataView(Uint8Array.from(atob(raw),v=>v.charCodeAt(0)).buffer), count=src.getUint32(80,true), xyz=new Float32Array(count*18);
 for(let f=0;f<count;f++)for(let a=0;a<3;a++)for(let k=0;k<3;k++){
 let base=84+50*f+4*k,i=f*18+a*6+k;xyz[i]=src.getFloat32(base+12+a*12,true);xyz[i+3]=src.getFloat32(base,true)}
 let buffer=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,buffer);gl.bufferData(gl.ARRAY_BUFFER,xyz,gl.STATIC_DRAW);
 parts.push({buffer,count:count*3,id:parseInt(name),color:/Yellow|Keeper/.test(name)?[1,.76,.018]:parseInt(name)<3?[.121,.145,.175]:[.22,.255,.285]})}
let ax,ay,span,mode=0;
const presets=[
['Mounted',-.37,-.94,169,'Slide in from the right, USB end first. Close the yellow keeper across the lid. The four corner tabs capture the bezel.'],
['Remove',-.45,-.57,212,'Unplug USB. Rotate the keeper toward the screen, then slide the tracker to the right. Move the slider to see both steps.'],
['Pocket',-.54,-.61,104,'The case keeps the original board guides and battery cavity. The artwork is flush with the outer walls.'],
['Back',2.75,.36,109,'Both long sides carry the project label. The rear is flat and the four magnet recesses are filled.'],
['Joint',-.37,-2.05,194,'Exploded view. The two jaws close behind the ball with four rear-entry M4 × 16 screws and brass inserts. The long stem and glass pad print in one piece.'],
['Keeper',-.26,-1.33,111,'Watch the yellow keeper rotate around the M3 pivot. Tighten the pivot after locking it.']];
function choose(i){mode=i;let [name,x,y,r,note]=presets[i];ax=x;ay=y;span=r;info.textContent=note;slider.value=i===1?110:0;document.querySelector('aside').style.display=[2,3,4].includes(i)?'none':'flex';document.querySelectorAll('button').forEach((b,j)=>b.setAttribute('aria-pressed',String(j===i)));draw()}
function draw(){let w=canvas.width=Math.round(canvas.clientWidth*devicePixelRatio),h=canvas.height=Math.round(canvas.clientHeight*devicePixelRatio),dist=Math.max(0,slider.value-20),angle=Math.min(1,slider.value/20)*1.5707963;
label.textContent=dist?dist+' mm':angle?Math.round(angle*180/Math.PI)+'°':'Locked';
gl.viewport(0,0,w,h);gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);
let total=span+(mode===0?dist*.85:0),size=Math.max(total,total*.76*w/h);
let center=mode===2||mode===3?[0,0,4.5]:mode===5?[23,-7,-3]:[dist/2,0,mode===4?-40:-26];
gl.uniform3f(U('center'),...center);gl.uniform3f(U('scale'),2/size,2*w/(size*h),-.004);
gl.uniform1f(U('ax'),ax);gl.uniform1f(U('ay'),ay);
for(const a of parts){if((mode===2||mode===3)&&a.id>2)continue;
gl.bindBuffer(gl.ARRAY_BUFFER,a.buffer);['p','n'].forEach((name,k)=>{let l=gl.getAttribLocation(program,name);gl.enableVertexAttribArray(l);gl.vertexAttribPointer(l,3,gl.FLOAT,false,24,k*12)});
gl.uniform3f(U('offset'),a.id<=2?dist:0,mode===4?(a.id===5?26:a.id===6?-26:0):0,mode===4&&a.id===7?-22:0);
gl.uniform1f(U('gate'),a.id===4?angle:0);gl.uniform3f(U('paint'),...a.color);gl.drawArrays(gl.TRIANGLES,0,a.count)}}
presets.forEach(([name],i)=>{let b=document.createElement('button');b.textContent=name;b.onclick=()=>choose(i);document.querySelector('nav').append(b)});
let pt;canvas.onpointerdown=e=>{pt=[e.clientX,e.clientY];canvas.setPointerCapture(e.pointerId)};canvas.onpointermove=e=>{if(!pt)return;ay+=(e.clientX-pt[0])*.011;ax+=(e.clientY-pt[1])*.011;pt=[e.clientX,e.clientY];draw()};canvas.onlostpointercapture=()=>pt=null;
canvas.onwheel=e=>{e.preventDefault();span=Math.max(60,Math.min(370,span*Math.exp(.001*e.deltaY)));draw()};slider.oninput=draw;window.onresize=draw;choose(0);
</script></html>"""
(root/'Tracker-Rev02-3D.html').write_text(html.replace('=DATA,','='+json.dumps(data)+','),encoding='utf8')
