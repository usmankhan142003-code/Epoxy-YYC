import * as T from 'three';
import {SVGLoader} from 'three/examples/jsm/loaders/SVGLoader.js';
import {RoundedBoxGeometry} from 'three/examples/jsm/geometries/RoundedBoxGeometry.js';
import LOGO from './logo.json';
import L from '../elegance/img/layers.json';
import {R,O,LK,lv,TAP} from './finishes.js';

const $=(s,r=document)=>r.querySelector(s),$$=(s,r=document)=>[...r.querySelectorAll(s)];
const cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),seg=(p,a,b)=>cl((p-a)/(b-a)),ez=t=>t*t*(3-2*t),mix=(a,b,t)=>a+(b-a)*t;
const calm=matchMedia('(prefers-reduced-motion:reduce)').matches,small=Math.min(screen.width,screen.height)<700;
const INK=0x141e26,GOLD=0xad8337,AIR=0xf1f3f4;

/* pictures come from the folder, or from the packs on the private link */
const U=n=>(window.PACK||{})[n]||`img/${n}.webp`,IM={},WQ={};
window.onPack=()=>{for(const n in WQ)if(PACK[n]){WQ[n]();delete WQ[n]}};
const img=n=>IM[n]||(IM[n]=new Promise((ok,no)=>{const m=new Image;m.onload=()=>m.decode().then(()=>ok(m),()=>ok(m));m.onerror=()=>{delete IM[n];no(n)};window.PACK&&!PACK[n]?(WQ[n]=()=>{m.src=PACK[n]}):m.src=U(n)}));

/* ---------- stage ---------- */
const cv=$('#world');let gl;try{gl=new T.WebGLRenderer({canvas:cv,antialias:true,powerPreference:'high-performance'})}catch(e){$('#nogl').hidden=false;throw e}
$('[data-home]').onclick=e=>{e.preventDefault();tog(false);go(0)};
gl.toneMapping=T.ACESFilmicToneMapping;gl.toneMappingExposure=1.05;
const maxAni=Math.min(8,gl.capabilities.getMaxAnisotropy());
const S3=new T.Scene();S3.background=new T.Color(AIR);S3.fog=new T.Fog(AIR,34,120);
const cam=new T.PerspectiveCamera(40,1,.1,400);
// studio lights for the metal: long soft strips, so the gold has something to reflect
{const e=new T.Scene();e.background=new T.Color(0x0c1217);const lamp=(w,h,x,y,z,v,c=0xffffff)=>{const m=new T.Mesh(new T.PlaneGeometry(w,h),new T.MeshBasicMaterial({color:new T.Color(c).multiplyScalar(v),side:2}));m.position.set(x,y,z);m.lookAt(0,0,0);e.add(m)};
 lamp(14,3,0,9,5,9);lamp(9,3.4,-5,3.4,11,3.4,0xffe9c4);lamp(5,5,7,-1,11,1.1,0xffd9a0);lamp(3,12,-10,2,3,7,0xfff1dc);lamp(2.4,12,10,3,4,5);lamp(16,1.2,0,-5,8,1.6,0xffdca8);lamp(8,8,0,2,-11,3);
 const p=new T.PMREMGenerator(gl);S3.environment=p.fromScene(e,.03).texture}
const key=new T.DirectionalLight(0xffffff,1.6);key.position.set(6,14,12);S3.add(key,new T.HemisphereLight(0xffffff,0xd9dde0,1.1));
const gold=new T.MeshStandardMaterial({color:0xc6943f,metalness:1,roughness:.24}),goldNear=gold.clone(),ink=new T.MeshStandardMaterial({color:INK,metalness:.1,roughness:.62}),inkFar=new T.MeshStandardMaterial({color:0x07131f,roughness:.95,envMapIntensity:.18,fog:false});
const mirror=(o,y=0)=>{const g=new T.Group;g.scale.y=-1;g.position.y=2*y;g.add(o);S3.add(g);return g};

goldNear.fog=false;
/* ---------- the logo, built: gold letters standing under a doorway cut in the shape of its roofline ---------- */
const K=.02,LX=v=>(v-723)*K,LY=v=>(563-v)*K,ld=new SVGLoader();
const parts=d=>{const s=ld.parse(`<svg xmlns="http://www.w3.org/2000/svg"><path fill-rule="evenodd" d="${d}"/></svg>`),o=[];s.paths.forEach(p=>o.push(...p.toShapes()));return o};
const FL=0,hero=new T.Group;S3.add(hero);const letters=[];
for(const s of parts(LOGO.gold)){const g=new T.ExtrudeGeometry(s,{depth:44,bevelEnabled:true,bevelThickness:7,bevelSize:5,bevelOffset:-4,bevelSegments:small?2:4,curveSegments:small?6:12});
 g.scale(K/4,-K/4,K);g.translate(LX(0),LY(0),0);{const i=g.index;if(!i){const p=g.attributes.position,n=g.attributes.normal;for(let k=0;k<p.count;k+=3)for(const a of[p,n]){const t=[a.getX(k),a.getY(k),a.getZ(k)];a.setXYZ(k,a.getX(k+1),a.getY(k+1),a.getZ(k+1));a.setXYZ(k+1,...t)}}}
 g.computeBoundingBox();const c=g.boundingBox.getCenter(new T.Vector3),h=g.boundingBox.getSize(new T.Vector3);if(h.x*h.y<.3)continue;g.translate(-c.x,-c.y,-c.z);
 const m=new T.Mesh(g,goldNear);m.position.set(c.x,c.y,1.6);m.userData={x:c.x,y:c.y,big:h.y>5};hero.add(m);letters.push(m)}
letters.sort((a,b)=>a.userData.x-b.userData.x);
const apex=[LX(723),LY(100)],eL=[LX(478),LY(257)],eR=[LX(969),LY(257)];
{const w=new T.Shape([[-90,0],[eL[0],0],eL,apex,eR,[eR[0],0],[90,0],[90,60],[-90,60]].map(p=>new T.Vector2(...p)));
 const m=new T.Mesh(new T.ExtrudeGeometry(w,{depth:1.6,bevelEnabled:false}),inkFar);m.position.z=-3;hero.add(m);
 // the roofline and chimney from the logo, as a lit gold rail around the doorway
 const rail=pts=>{const c=new T.CurvePath;for(let i=1;i<pts.length;i++)c.add(new T.LineCurve3(new T.Vector3(...pts[i-1],-1.32),new T.Vector3(...pts[i],-1.32)));const t=new T.Group;for(let i=1;i<pts.length;i++){const a=new T.Vector3(...pts[i-1],-1.32),b=new T.Vector3(...pts[i],-1.32),q=new T.Mesh(new T.CapsuleGeometry(.11,a.distanceTo(b),4,12),goldNear);q.position.copy(a).lerp(b,.5);q.quaternion.setFromUnitVectors(new T.Vector3(0,1,0),b.clone().sub(a).normalize());t.add(q)}hero.add(t)};
 rail([[eL[0],0],eL,apex,eR,[eR[0],0]]);rail([[LX(563),LY(203)],[LX(563),LY(132)],[LX(608),LY(132)],[LX(608),LY(174)]]);rail([[LX(782),LY(134)],[LX(828),LY(104)],[LX(1059),LY(254)]]);
 const f=new T.Mesh(new T.PlaneGeometry(300,160),new T.MeshBasicMaterial({color:0x0b141a,fog:false,transparent:true,opacity:.8,toneMapped:false}));f.rotation.x=-Math.PI/2;f.position.set(0,0,77);hero.add(f);
 // daylight falling out of the doorway onto the floor
 const c=document.createElement('canvas');c.width=512;c.height=256;const x=c.getContext('2d');x.filter='blur(14px)';const gr=x.createLinearGradient(0,0,0,256);gr.addColorStop(0,'rgba(255,246,228,.62)');gr.addColorStop(1,'rgba(255,246,228,0)');x.fillStyle=gr;x.beginPath();x.moveTo(176,-30);x.lineTo(336,-30);x.lineTo(470,240);x.lineTo(42,240);x.fill();
 const l=new T.Mesh(new T.PlaneGeometry(31,15),new T.MeshBasicMaterial({map:new T.CanvasTexture(c),transparent:true,fog:false,toneMapped:false,depthWrite:false,blending:T.AdditiveBlending}));l.rotation.x=-Math.PI/2;l.position.set(0,.02,4.6);l.renderOrder=2;hero.add(l)}
const heroM=mirror(hero.clone());heroM.children[0].children.forEach(c=>{if(c.geometry?.type==='PlaneGeometry')c.visible=false});const lettersM=heroM.children[0].children.filter(c=>c.userData.x!==undefined).sort((a,b)=>a.userData.x-b.userData.x);
// white floor past the doorway, thin enough to show a reflection
{const f=new T.Mesh(new T.PlaneGeometry(400,420),new T.MeshBasicMaterial({color:AIR,transparent:true,opacity:.86,toneMapped:false}));f.rotation.x=-Math.PI/2;f.position.set(0,0,-211.4);S3.add(f)}
const porch=new T.Mesh(new T.PlaneGeometry(400,200),new T.MeshBasicMaterial({color:AIR,toneMapped:false}));porch.rotation.x=-Math.PI/2;porch.position.set(0,-.01,98.6);S3.add(porch);

/* ---------- the house ---------- */
let HZ=-38;const hc=document.createElement('canvas');hc.width=small?1200:1600;hc.height=hc.width*9/16;const hx=hc.getContext('2d'),tex=(c,srgb=true)=>{const t=new T.CanvasTexture(c);if(srgb)t.colorSpace=T.SRGBColorSpace;t.anisotropy=maxAni;return t};
const ht=tex(hc);ht.generateMipmaps=false;ht.minFilter=T.LinearFilter;
const house=new T.Mesh(new T.PlaneGeometry(32,18),new T.MeshBasicMaterial({map:ht,transparent:true,toneMapped:false,fog:false,depthWrite:false}));house.position.set(1.2,9.2,HZ);house.renderOrder=5;S3.add(house);
const word=(t,w,x,y,z)=>{const c=document.createElement('canvas');c.width=2048;c.height=700;const g=c.getContext('2d');g.font='520px Marcellus';const k=Math.min(1,1960/g.measureText(t).width);g.font=520*k+'px Marcellus';g.textAlign='center';g.textBaseline='middle';g.fillStyle='#141e26';g.fillText(t,1024,350);const m=new T.Mesh(new T.PlaneGeometry(w,w*700/2048),new T.MeshBasicMaterial({map:tex(c),transparent:true,toneMapped:false,fog:false,depthWrite:false}));m.position.set(x,y,z);m.renderOrder=3;S3.add(m);return m};
let words=[];document.fonts.load('100px Marcellus').then(()=>{words=[word('Open',13,-13.8,12.8,HZ-7),word('it up',13,15.6,12.8,HZ-7),word('Open it up',20,.6,21,HZ-7)];wake()});
const NF=49,fr=[];let hf=-1;for(let i=0;i<=NF;i++)img('house/'+(i?String(i-1).padStart(2,'0'):'h')).then(m=>{fr[i]=m;hf=-1;wake()}).catch(()=>{});
function houseAt(p){let i=Math.round(p*NF);while(i&&!fr[i])i--;if(!fr[i]||i===hf)return;hf=i;hx.clearRect(0,0,hc.width,hc.height);hx.drawImage(fr[i],0,0,hc.width,hc.height);ht.needsUpdate=true}
// rooms you can step into straight from the open house: [room, x, y] in picture per cent
const DOTS=[['b',38,46],['m',66,45,1],['l',33,67],['k',50.5,67,1],['q',64,77,1]];

/* ---------- the rooms: real openings, with depth behind them ---------- */
const KEYS=Object.keys(R),PW=16,PH=9,GAP=27,Z0=-84,rooms={},CW=small?1280:1920;
const vs=`varying vec2 vu;varying vec3 vd;void main(){vu=uv;vec4 w=modelMatrix*vec4(position,1.);vec3 e=cameraPosition-w.xyz;mat3 m=mat3(modelMatrix);vd=vec3(dot(e,normalize(m[0])),dot(e,normalize(m[1])),dot(e,normalize(m[2])));gl_Position=projectionMatrix*viewMatrix*w;}`;
const fs=`uniform sampler2D a,b,z;uniform float t,on,amt;uniform vec2 c;uniform vec3 fogC;uniform float fn,ff;varying vec2 vu;varying vec3 vd;
void main(){vec2 s=-vd.xy/max(vd.z,1.)*amt;vec2 u=(vu-.5)*.93+.5;float d=texture2D(z,u).r;d=texture2D(z,u-s*(d-.45)).r;u-=s*(d-.45);u=clamp(u,.001,.999);
 float r=distance((vu-c)*vec2(1.78,1.),vec2(0.)),k=smoothstep(t*2.3-.16,t*2.3-.16-.12,r);vec3 q=mix(texture2D(a,u).rgb,texture2D(b,u).rgb,k);
 float rim=smoothstep(.1,0.,abs(r-(t*2.3-.2)))*step(.001,t)*step(t,.999);q+=rim*vec3(.32,.22,.08);
 q*=.55+.45*smoothstep(0.,.05,min(min(vu.x,1.-vu.x)*1.78,min(vu.y,1.-vu.y))+.012);
 float f=smoothstep(fn,ff,length(vd));gl_FragColor=vec4(mix(mix(vec3(.02,.035,.05),q,on),fogC,f),1.);
 #include <colorspace_fragment>
}`;
const blank=new T.DataTexture(new Uint8Array([20,30,38,255]),1,1);blank.colorSpace=T.SRGBColorSpace;blank.needsUpdate=true;const half=new T.DataTexture(new Uint8Array([115,115,115,255]),1,1);half.needsUpdate=true;
const frame=(X,Y)=>{const s=new T.Shape([[-X,-6.1],[X,-6.1],[X,Y],[-X,Y]].map(p=>new T.Vector2(...p))),h=new T.Path([[-8,-4.5],[8,-4.5],[8,4.5],[-8,4.5]].map(p=>new T.Vector2(...p)));s.holes.push(h);return new T.ExtrudeGeometry(s,{depth:1.1,bevelEnabled:true,bevelSize:.05,bevelThickness:.05,bevelSegments:2})},frW=frame(9.3,6),frT=frame(11.5,17);
const lip=(()=>{const s=new T.Shape([[-8.14,-4.64],[8.14,-4.64],[8.14,4.64],[-8.14,4.64]].map(p=>new T.Vector2(...p))),h=new T.Path([[-8,-4.5],[8,-4.5],[8,4.5],[-8,4.5]].map(p=>new T.Vector2(...p)));s.holes.push(h);return new T.ExtrudeGeometry(s,{depth:.1,bevelEnabled:false})})();
KEYS.forEach((r,i)=>{const sx=i%2?1:-1,g=new T.Group;g.position.set(sx*10.4,6.1,Z0-i*GAP);g.rotation.y=-sx*.3;
 const m=new T.ShaderMaterial({uniforms:{a:{value:blank},b:{value:blank},z:{value:half},t:{value:0},on:{value:1},amt:{value:.055},c:{value:new T.Vector2(.5,.5)},fogC:{value:new T.Color(AIR)},fn:{value:40},ff:{value:112}},vertexShader:vs,fragmentShader:fs,toneMapped:false});
 const p=new T.Mesh(new T.PlaneGeometry(PW,PH),m);p.position.z=.12;p.userData.r=r;const w=new T.Mesh(frW,ink),q=new T.Mesh(lip,gold);q.position.z=1.12;
 g.add(p,w,q);S3.add(g);const mg=mirror(g.clone());rooms[r]={i,g,mg,w:[w,mg.children[0].children[1]],m,p,n:R[r].n,state:0,sx}});
const S={},el={k:'cab',l:'fire',b:'tile',m:'wall',u:'wall',t:'wall',q:'cab'},tk={};for(const r of KEYS)S[r]=Object.fromEntries(Object.keys(R[r].e).map(e=>[e,0]));
async function compose(r){const im=await Promise.all([img(r+'_base'),...Object.keys(R[r].e).filter(e=>S[r][e]).map(e=>img(`${r}_${e}_${O(r,e)[2][S[r][e]]}`).then(m=>[m,L[r][e]]))]),c=document.createElement('canvas');c.width=CW;c.height=CW*9/16;const x=c.getContext('2d'),k=CW/2560;x.drawImage(im[0],0,0,CW,c.height);for(const[m,[a,b,w,h]]of im.slice(1))x.drawImage(m,a*k,b*k,w*k,h*k);return c}
async function paint(r,at){const o=rooms[r],t=tk[r]=(tk[r]||0)+1;try{const c=await compose(r);if(tk[r]!==t)return;const n=tex(c),u=o.m.uniforms;gl.initTexture(n);
  if(o.tw){u.a.value!==blank&&u.a.value.dispose();u.a.value=u.b.value}
  if(at)u.c.value.set(at[0]/100,1-at[1]/100);u.b.value=n;o.tw=true;o.t0=performance.now();o.state=2;wake()}catch{o.state=0}}
function bring(r){const o=rooms[r];if(o.state)return;o.state=1;paint(r);img('depth/'+r).then(m=>{const t=new T.Texture(m);t.needsUpdate=true;o.m.uniforms.z.value=t;wake()})}

/* finish blocks: solid pieces you can pick up */
const blocks=[],bg=new T.Group,side=new T.MeshStandardMaterial({color:0xd9d5cc,roughness:.7});S3.add(bg);
for(let i=0;i<4;i++){const f=new T.MeshStandardMaterial({color:0xffffff,roughness:.55,envMapIntensity:.55}),b=new T.Mesh(new RoundedBoxGeometry(1.5,1.9,.26,3,.045),f),h=new T.Mesh(new RoundedBoxGeometry(1.62,2.02,.2,3,.06),gold);{const p=b.geometry.attributes.position,u=b.geometry.attributes.uv;for(let k=0;k<p.count;k++)u.setXY(k,cl(p.getX(k)/1.5+.5),cl(p.getY(k)/1.9+.5))}
 h.position.z=-.08;const g=new T.Group;g.add(b,h);bg.add(g);blocks.push({g,b,h,f,l:0,hv:0})}
const shade=(()=>{const c=document.createElement('canvas');c.width=4;c.height=256;const x=c.getContext('2d'),g=x.createLinearGradient(0,0,0,256);g.addColorStop(0,'rgba(8,15,20,0)');g.addColorStop(.75,'rgba(8,15,20,.86)');g.addColorStop(1,'rgba(8,15,20,.94)');x.fillStyle=g;x.fillRect(0,0,4,256);const m=new T.Mesh(new T.PlaneGeometry(1,1),new T.MeshBasicMaterial({map:new T.CanvasTexture(c),transparent:true,opacity:0,toneMapped:false,fog:false,depthTest:false,depthWrite:false}));m.material.map.colorSpace=T.SRGBColorSpace;m.renderOrder=8;bg.add(m);return m})(),brow=new T.Mesh(shade.geometry,shade.material);brow.renderOrder=8;brow.rotation.z=Math.PI;bg.add(brow);blocks.forEach(b=>{b.b.renderOrder=b.h.renderOrder=9;for(const m of[b.b,b.h]){m.material=m===b.b?b.f:gold.clone();m.material.fog=false;m.material.transparent=true}});let sl=0;const base=new T.Mesh(shade.geometry,new T.MeshBasicMaterial({color:INK,transparent:true,opacity:0,toneMapped:false,fog:false,depthTest:false,depthWrite:false}));base.renderOrder=8;bg.add(base);for(const m of[base,shade])m.onBeforeRender=()=>gl.clearDepth();
const swT={};async function swatch(r,e,i){const k=r==='q'&&e!=='cab'?'q_'+e:e,n=`sw/${k}_${i}`;if(!swT[n])swT[n]=img(n).then(m=>{const t=new T.Texture(m);t.colorSpace=T.SRGBColorSpace;t.anisotropy=maxAni;t.needsUpdate=true;return t});return swT[n]}

/* ---------- doors to the other pages ---------- */
const DZ=Z0-KEYS.length*GAP-38,doors=[],DN=[['Gallery','l'],['About','k'],['Reviews','m'],['Contact','b']];
{const W=2.7,H=5.2,A=7,o=new T.Shape([[-W-.5,0],[W+.5,0],[W+.5,H+.25],[0,A+.6],[-W-.5,H+.25]].map(p=>new T.Vector2(...p))),pts=[[-W,0],[W,0],[W,H],[0,A],[-W,H]].map(p=>new T.Vector2(...p));o.holes.push(new T.Path(pts));const fg=new T.ExtrudeGeometry(o,{depth:.5,bevelEnabled:false}),pg=new T.ShapeGeometry(new T.Shape(pts));{const p=pg.attributes.position,u=pg.attributes.uv;for(let k=0;k<p.count;k++)u.setXY(k,(p.getX(k)/A+1.0)*.5,p.getY(k)/A)}
 DN.forEach(([n,r],i)=>{const g=new T.Group,x=(i-1.5)*7.4;g.position.set(x,0,DZ+Math.abs(x)*.32);g.rotation.y=-x*.045;const im=ink.clone(),fm=new T.Mesh(fg,im),leaf=new T.Group,lm=new T.MeshBasicMaterial({color:0xffffff,toneMapped:false,side:2}),l=new T.Mesh(pg,lm);leaf.position.x=-W;l.position.x=W;leaf.position.z=.2;leaf.add(l);g.add(fm,leaf);S3.add(g);const mg=mirror(g.clone());
  doors.push({g,mg:mg.children[0],im,z:g.position.z,lm,n,r,o:0})})}
let doorsOn=false;function bringDoors(){if(doorsOn)return;doorsOn=true;doors.forEach(d=>img(d.r+'_base').then(m=>{const c=document.createElement('canvas');c.width=c.height=720;c.getContext('2d').drawImage(m,560,0,1440,1440,0,0,720,720);const t=tex(c);d.lm.map=t;d.lm.needsUpdate=true;wake()}))}

/* ---------- camera path. s = how far down the page, in screens ---------- */
let vw=1,vh=1,sv=1,ph=0,pb=0,asp=1,tall=false;const V=(x,y,z)=>new T.Vector3(x,y,z),ST=[];
const RS=6.4,RL=1.45,END=RS+KEYS.length*RL;
function plan(){ST.length=0;const RK=tall?.42:1;KEYS.forEach(k=>{const o=rooms[k];for(const g of[o.g,o.mg.children[0]]){g.scale.setScalar(RK);g.position.set(o.sx*(tall?5:10.4),6.1*RK,g.position.z)}o.w.forEach(w=>w.geometry=tall?frT:frW)});house.scale.setScalar(tall?.76:1);house.position.set(tall?.5:1.2,tall?7:9.2,0);words.forEach((w,i)=>i===2&&w.scale.setScalar(.8));HZ=tall?-74:-38;house.position.z=HZ;words.forEach(w=>w.position.z=HZ-7);const fovW=2*Math.tan(20*Math.PI/180)*asp,far=w=>w/fovW,add=(s,p,t,o={})=>ST.push({s,p,t,...o});
 const d0=Math.max(27,far(tall?27.5:30));add(0,V(tall?-1.6:-.6,tall?6.2:5,d0),V(-1.85,tall?2.6:4.7,0));add(.35,V(-.4,5.2,d0*.93),V(-1.2,4.9,0));
 add(1.4,V(0,4.6,-5),V(0,5.8,-30));const dh=Math.max(27,far(tall?21:35)),hy=tall?6.6:9;
 add(2.4,V(tall?.6:-5,hy+1.5,HZ+dh),V(.6,hy,HZ));add(4.4,V(tall?.6:3.2,hy+.6,HZ+dh*.96),V(tall?.6:1.4,hy,HZ));
 add(5.2,tall?V(-3,4,-50):V(-15.5,8.5,HZ+4),V(tall?-5:-9,tall?2.6:6,Z0));
 KEYS.forEach((r,i)=>{const o=rooms[r],n=V(Math.sin(o.g.rotation.y),0,Math.cos(o.g.rotation.y)),x=V(n.z,0,-n.x),c=o.g.position,f=0,d=tall?far(17)*RK:Math.max(12.6,far(20.4)),dy=tall?0:-.5;
  const at=(k,sx)=>c.clone().addScaledVector(n,d*k).addScaledVector(x,sx+f),tg=c.clone().addScaledVector(x,f);const y=c.y+dy;
  const p1=at(tall?1.02:1.06,(tall?-2:-2.1)*o.sx),p2=at(tall?1:.95,(tall?1.6:1.7)*o.sx);p1.y=p2.y=y+(tall?.2:.5);tg.y=y;add(RS+i*RL,p1,tg,{r});add(RS+i*RL+RL*.62,p2,tg,{r})});
 if(tall){const d=Math.max(18,far(16.5));for(const[e,x]of[[.4,-7.4],[.95,-7.4],[1.75,7.4],[2.1,7.4]])add(END+e,V(x*.95,5,DZ+2.4+d),V(x,3.4,DZ+2.4))}
 else{add(END+.5,V(0,5.4,DZ+Math.max(19,far(37))),V(0,3.4,DZ));add(END+1.2,V(0,4.6,DZ+Math.max(18,far(35))),V(0,3.3,DZ))}
 $('#track').style.height=(END+(tall?3.2:2.2))*100+'vh'}
const P=V(0,0,0),Q=V(0,0,0);let stop='',near=false;
function rail(s){let i=0;while(i<ST.length-2&&s>ST[i+1].s)i++;const a=ST[i],b=ST[i+1],t=seg(s,a.s,b.s),hold=a.r&&a.r===b.r,k=hold?t:ez(t);P.lerpVectors(a.p,b.p,k);Q.lerpVectors(a.t,b.t,hold?0:cl(k*1.08));
 near=s>5.7&&s<END+.12;stop=hold||(a.r&&t<.16)?a.r:b.r&&t>.86?b.r:''}

/* ---------- on-screen parts that follow the 3D ---------- */
const ui=$('#ui'),say=$('.say'),slots=$('#slots'),pinsB=$('#pins'),dots=$('#dots'),doorB=$('#doors');let shown='',mx=0,my=0,tx=0,ty=0,hoverV=-1;
dots.innerHTML=DOTS.map(([r,,,l])=>`<button type="button" class="${l?'':'l'}" data-r="${r}"><span>${r==='m'?'Bedrooms':R[r].n.replace('Primary ensuite','Bathroom')}</span></button>`).join('');
doorB.innerHTML=DN.map(([n],i)=>`<button type="button" data-d="${i}"><b>${n}</b></button>`).join('');
$('#looks').innerHTML=LK.map((n,i)=>`<button type="button" data-look="${i}">${n}</button>`).join('');
const proj=(v,e,dx=0,dy=0)=>{v.project(cam);const x=(v.x*.5+.5)*vw+dx,y=(.5-v.y*.5)*vh+dy,ok=v.z<1&&x>-60&&x<vw+60&&y>-60&&y<vh+60;e.style.transform=`translate(${x.toFixed(1)}px,${y.toFixed(1)}px)`;e.style.visibility=ok?'':'hidden';return[x,y]};
function draw(){const r=shown;if(!r)return;const e=el[r],o=O(r,e);$('#name').textContent=R[r].n;$('#pick').textContent=o[1][S[r][e]];
 $('#els').innerHTML=Object.keys(R[r].e).map(x=>`<button type="button" aria-pressed="${x===e}" data-el="${x}">${O(r,x)[0]}</button>`).join('');
 slots.innerHTML=o[1].map((n,i)=>`<button type="button" data-v="${i}" aria-pressed="${S[r][e]===i}"><span>${n}</span></button>`).join('');
 pinsB.innerHTML=Object.keys(R[r].e).map(x=>`<button type="button" class="${x===e?'on':''}" data-pin="${x}" aria-label="Change ${O(r,x)[0].toLowerCase()}"></button>`).join('');
 $$('#looks button').forEach((b,i)=>b.setAttribute('aria-pressed',KEYS.every(r=>Object.entries(S[r]).every(([e,v])=>v===lv(r,e,i)))));
 blocks.forEach((b,i)=>{b.g.visible=i<o[1].length;b.k=r+e+i;if(b.g.visible)swatch(r,e,i).then(t=>{if(b.k===r+e+i){b.f.map=t;b.f.needsUpdate=true;b.f.metalness=e==='metal'?.75:0;b.f.roughness=e==='metal'?.32:.55;wake()}})});wake()}
function set(r0,e,v,at){for(const r of KEYS)if(e in S[r]&&(r===r0||(e==='floor'&&r!=='q'&&r0!=='q'))){S[r][e]=v;if(rooms[r].state)paint(r,r===r0?at:null)}}
const anchor=(r,e)=>R[r].e[e];
ui.addEventListener('click',ev=>{const b=ev.target.closest('button');if(!b)return;const d=b.dataset;let q='';
 if(d.el){el[shown]=d.el;q=`[data-el=${d.el}]`}else if(d.pin){const e=d.pin;if(el[shown]===e)set(shown,e,(S[shown][e]+1)%O(shown,e)[1].length,anchor(shown,e));el[shown]=e;q=`[data-pin=${e}]`}
 else if(d.v){set(shown,el[shown],+d.v,anchor(shown,el[shown]));q=`[data-v="${d.v}"]`}
 else if(d.look){for(const r of KEYS){for(const e in S[r])S[r][e]=lv(r,e,+d.look);if(rooms[r].state)paint(r,[50,60])}}
 else return;draw();if(q)$(q,ui)?.focus({preventScroll:true})});
dots.addEventListener('click',e=>{const b=e.target.closest('button');if(b)goRoom(b.dataset.r)});
slots.addEventListener('pointerover',e=>{hoverV=+(e.target.closest('button')?.dataset.v??-1);wake()});slots.addEventListener('pointerleave',()=>{hoverV=-1;wake()});
// tap the cabinet, wall or floor itself
const ray=new T.Raycaster,hit={};function maskOf(r,e){const k=r+e;return hit[k]||(hit[k]=img(`${r}_${e}_${O(r,e)[2][1]}`).then(m=>{const c=document.createElement('canvas');c.width=320;c.height=180;const x=c.getContext('2d',{willReadFrequently:true}),b=L[r][e],s=.125;x.drawImage(m,b[0]*s,b[1]*s,b[2]*s,b[3]*s);return x.getImageData(0,0,320,180).data}))}
cv.addEventListener('click',async ev=>{if(!shown)return;const r=shown;ray.setFromCamera(new T.Vector2(ev.clientX/vw*2-1,1-ev.clientY/vh*2),cam);const h=ray.intersectObject(rooms[r].p)[0];if(!h)return;const u=(h.uv.x-.5)*.93+.5,v=1-((h.uv.y-.5)*.93+.5),px=(Math.floor(v*180)*320+Math.floor(u*320))*4+3;
 for(const e of TAP)if(e in R[r].e){const m=await maskOf(r,e);if(m[px]>110){set(r,e,(S[r][e]+1)%O(r,e)[1].length,[h.uv.x*100,100-h.uv.y*100]);el[r]=e;draw();return}}});
const go=s=>{jump=true;scrollTo({top:s*vh,behavior:'instant'});wake()};let jump=false;const goRoom=r=>{const i=KEYS.indexOf(r),cut=$('#cut');cut.classList.add('on');setTimeout(()=>{go(RS+i*RL+.4);setTimeout(()=>cut.classList.remove('on'),160)},calm?0:260)};
addEventListener('pointermove',e=>{if(e.pointerType==='mouse'){tx=e.clientX/vw*2-1;ty=e.clientY/vh*2-1;wake()}},{passive:true});
if(small)addEventListener('deviceorientation',e=>{if(e.gamma==null)return;tx=cl(e.gamma/30,-1,1);ty=cl((e.beta-45)/40,-1,1);wake()},{passive:true});

/* menu */
const menu=$('#menu'),mb=$('#mb'),tog=on=>{menu.classList.toggle('on',on);menu.inert=!on;mb.setAttribute('aria-expanded',on);mb.textContent=on?'Close':'Menu';document.body.classList.toggle('lock',on)};mb.onclick=()=>tog(!menu.classList.contains('on'));menu.inert=true;
addEventListener('keydown',e=>{if(e.key==='Escape'&&menu.classList.contains('on')){tog(false);mb.focus()}});
menu.addEventListener('click',e=>{const a=e.target.closest('[data-go]');if(!a)return;e.preventDefault();tog(false);const g=a.dataset.go;g==='home'?go(0):g==='rooms'?goRoom('k'):go(END+(tall?(+g<2?.7:1.9):1.15)),g!=='home'&&(hd=+g)});
menu.addEventListener('pointermove',e=>{$('ul',menu).style.transform=`rotateY(${(e.clientX/vw-.5)*14}deg) rotateX(${(.5-e.clientY/vh)*10}deg)`});
const gc=new T.Color(0xc6943f);let hd=-1;doorB.addEventListener('pointerover',e=>{hd=+(e.target.closest('button')?.dataset.d??-1);wake()});doorB.addEventListener('pointerleave',()=>{hd=-1;wake()});doorB.addEventListener('focusin',e=>{hd=+e.target.dataset.d;wake()});
doorB.addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;hd=+b.dataset.d;$('#soon').textContent=`${DN[hd][0]} is the next page to be built.`;wake()});

/* ---------- loop. it draws only when something moves, and drops resolution before it drops frames ---------- */
let cur=0,raf=0,last=0,dpr=Math.min(devicePixelRatio||1,small?2.25:2),crisp=false,slow=0,fast=0;const dprMax=dpr,dprMin=Math.min(dprMax,small?1.5:1),v3=V(0,0,0);
function size(){const w=innerWidth,h=$('#stage').clientHeight||innerHeight;if(w===vw&&h===vh)return;vw=w;vh=h;sv=$('#safe').clientHeight||h;asp=vw/vh;tall=asp<.95;cam.aspect=asp;cam.updateProjectionMatrix();gl.setPixelRatio(dpr);gl.setSize(vw,vh,false);ph=vw*16/17*9/16;pb=tall?66+cl((sv-ph-430)*.4,0,130)+ph:0;ui.style.setProperty('--st',pb+26+'px');plan();wake()}
function wake(){if(!raf)raf=requestAnimationFrame(tick)}
function tick(now){raf=0;const raw=now-last,dt=Math.min(50,raw)/16.7;last=now;let busy=false;if(crisp){crisp=false;gl.setPixelRatio(dpr)}
 if(raw<200&&raw>0){if(raw>24){slow++;fast=0}else if(raw<14.5||raw<17.5)fast++;if(slow>14&&dpr>dprMin){dpr=Math.max(dprMin,dpr*.82);slow=0;gl.setPixelRatio(dpr)}if(fast>600&&dpr<dprMax){dpr=Math.min(dprMax,dpr*1.1);fast=0;gl.setPixelRatio(dpr)}if(fast>40)slow=0}
 const tgt=scrollY/vh,gap=tgt-cur;if(calm||jump){cur=tgt;if(Math.abs(gap)>.001)jump=false}else cur+=gap*(1-Math.pow(.9,dt));if(Math.abs(tgt-cur)<.0004)cur=tgt;else busy=true;
 mx+=(tx-mx)*(1-Math.pow(.93,dt));my+=(ty-my)*(1-Math.pow(.93,dt));if(Math.abs(tx-mx)+Math.abs(ty-my)>.003)busy=true;
 const s=cur;rail(s);const amp=calm?0:s<1?1.5:shown?.75:1.1;cam.position.copy(P);cam.up.set(0,1,0);cam.lookAt(Q);cam.translateX(mx*amp);cam.translateY(-my*amp*.45);cam.lookAt(Q);const sh=tall?(vh/2-(pb-ph/2))*ez(seg(s,5.3,RS))*(1-ez(seg(s,END-.25,END+.35))):0;if(sh)cam.setViewOffset(vw,vh,0,sh,vw,vh);else if(cam.view?.enabled)cam.clearViewOffset();cam.updateMatrixWorld();
 // letters swing open as you walk in
 const op=ez(seg(s,.3,1.25));letters.forEach((m,i)=>{const u=m.userData,sd=u.x<0?-1:1,q=ez(cl(op*1.5-(1-Math.min(1,Math.abs(u.x)/12))*.5));m.position.x=u.x+sd*q*9;m.rotation.y=sd*q*1.25+mx*.05;m.position.z=1.6+q*3;const k=lettersM[i];if(k){k.position.copy(m.position);k.rotation.copy(m.rotation)}});
 hero.visible=heroM.visible=s<1.4;porch.visible=!hero.visible;{const f=mix(66,120,ez(seg(s,4.45,5.3)));S3.fog.near=mix(30,38,seg(s,4.45,5.3));S3.fog.far=f;for(const r of KEYS){const u=rooms[r].m.uniforms;u.fn.value=S3.fog.near;u.ff.value=f}}S3.environmentRotation.y=mx*.35+s*.5;
 $('#intro').style.cssText=`opacity:${1-seg(s,.08,.4)};visibility:${s>.4?'hidden':'visible'};transform:translateY(${-seg(s,0,.4)*60}px)`;
 const hp=seg(s,2.5,3.9);house.visible=s>0&&cam.position.z>HZ-4;if(tall){const o=1-seg(s,4.65,5);house.material.opacity=o;house.visible=house.visible&&o>0}else house.material.opacity=1;if(house.visible){houseAt(hp);house.rotation.y=Math.atan2(cam.position.x-house.position.x,cam.position.z-HZ)*.6}
 words.forEach((w,i)=>{const q=seg(s,1.25,2),o=q*(1-seg(s,4.5,4.9));w.visible=o>0&&(i===2)===tall;w.material.opacity=o;if(i<2)w.position.x=(i?15.6:-13.8)+(i?1:-1)*(1-ez(q))*9;else w.position.y=16.6+hp*1.1});
 const dn=s>3.75&&s<4.75;dots.classList.toggle('on',dn);if(dn)DOTS.forEach(([,x,y],i)=>proj(house.localToWorld(v3.set((x/100-.5)*32,(.5-y/100)*18,0)),dots.children[i]));$('#tip').classList.toggle('on',dn);
 // rooms load just ahead of you
 const at=Math.floor((s-RS+.7)/RL);KEYS.forEach((r,i)=>{const o=rooms[r];if(s>.6&&i<=Math.max(1,at+2)&&i>=at-2)bring(r);const d=cam.position.z-o.g.position.z;o.g.visible=o.mg.visible=d>-4&&d<112&&(!tall||s>4.62);if(o.tw){const t=cl((now-o.t0)/(calm?1:850));o.m.uniforms.t.value=ez(t)*1;if(t<1)busy=true;else{const u=o.m.uniforms;if(u.a.value!==blank)u.a.value.dispose();u.a.value=u.b.value;u.t.value=0;o.tw=false}}});
 if(stop!==shown){shown=stop;ui.classList.toggle('on',!!shown);if(shown)draw()}
 // finish blocks ride with the camera, tilted, in front of the room
 let any=false;sl+=((shown?1:0)-sl)*(1-Math.pow(.86,dt));if(Math.abs((shown?1:0)-sl)>.004)busy=true;const n=shown?O(shown,el[shown])[1].length:4,D=9,hh=Math.tan(20*Math.PI/180)*D,hw=hh*asp,bw=Math.min(1.36,hw*.165);let sc=Math.min(bw/1.72,hh*.42/1.9),step=sc*1.86;
 bg.position.copy(cam.position);bg.quaternion.copy(cam.quaternion);const px=vh/(2*hh);bg.translateY(-sh/px);const sb=tall?pb+26+say.offsetHeight+16:0;if(tall){const q=Math.min(vw-40,560)/px/n;sc=Math.min(q/1.72,cl(sv-sb-64,60,170)/px/2.02);step=q}
 blocks.forEach((b,i)=>{const w=shown?1:0,sp=1-Math.pow(w?.86-i*.012:.8,dt);b.l+=(w-b.l)*sp;if(Math.abs(w-b.l)>.004)busy=true;else b.l=w;const sel=shown&&S[shown][el[shown]]===i?1:0,hv=hoverV===i?1:0;b.hv+=(sel+hv*.6-b.hv)*(1-Math.pow(.85,dt));if(Math.abs(sel+hv*.6-b.hv)>.01)busy=true;if(b.l<.01){b.g.scale.setScalar(.0001);return}any=true;
  const x=tall?(i-(n-1)/2)*step:hw-(n-i-.5)*step-.42,y=tall?hh-sb/px-1.01*sc:-hh+1.12*sc+.5;b.g.position.set(x,y-(1-b.l)*3.2+b.hv*.2*sc,-D+b.hv*.2);b.g.scale.setScalar(sc);b.g.rotation.set(-.06-my*.1,-.32*(1-b.hv*.45)+mx*.22+(1-b.l)*1.6,0);b.h.visible=!!sel;
  const e=slots.children[i];if(e&&shown){e.style.width=1.6*sc*px+'px';e.style.height=(2*sc*px+34)+'px';proj(bg.localToWorld(v3.copy(b.g.position).add(V(-.8*sc,1*sc,0))),e)}});shade.material.opacity=sl;shade.scale.set(hw*2.6,hh*(tall?1.35:.95),1);shade.position.set(0,-hh+hh*(tall?1.35:.95)/2-.6,-D-2);shade.scale.multiplyScalar(1.24);brow.scale.set(hw*3,hh*.36,1);brow.position.set(0,hh*1.24-hh*.18,-D-2);bg.visible=any||sl>.01;brow.visible=shade.visible=!tall;base.visible=tall&&sl>.01;if(tall){const t=hh*1.24-(pb+18)/px*1.24-sh/px*.24;base.material.opacity=sl;base.scale.set(hw*3,40,1);base.position.set(0,t-20,-D-2.16)}
 if(shown){const o=rooms[shown];Object.keys(R[shown].e).forEach((e,i)=>{const[x,y]=anchor(shown,e),b=pinsB.children[i];if(b){const q=proj(o.p.localToWorld(v3.set(((x/100-.5)/.93)*PW,((.5-y/100)/.93)*PH,0)),b);if(q[1]>say.offsetTop-14&&(tall||q[0]<say.offsetLeft+say.offsetWidth+16))b.style.visibility='hidden'}})}
 // doors
 const de=s>END-.1;if(s>END-2.4)bringDoors();$('#end').classList.toggle('on',s>END+.35);doorB.classList.toggle('on',s>END+.1);if(s>END-3)doors.forEach((d,i)=>{const w=hd===i?1:0;d.o+=(w-d.o)*(1-Math.pow(.9,dt));if(Math.abs(w-d.o)>.003)busy=true;d.g.position.z=d.mg.position.z=d.z+d.o*3;d.im.color.set(INK).lerp(gc,d.o);d.im.metalness=.1+.9*d.o;d.im.roughness=.62-.36*d.o;if(de)proj(d.g.localToWorld(v3.set(0,7.9,.4)),doorB.children[i])});
 document.body.classList.toggle('dark',s<1.12||!!shown||(tall&&near));$('#bar').style.transform=`scaleX(${cl(s/(END+(tall?2.1:1.15)))})`;
 if(!busy&&dpr<dprMax){crisp=true;gl.setPixelRatio(dprMax)}gl.render(S3,cam);cv.classList.add('in');if(busy)wake()}
addEventListener('resize',size);addEventListener('scroll',wake,{passive:true});size();
