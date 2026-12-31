import L from '../elegance/img/layers.json';
import FILM from './film/film.json';
import {R,O,LK,lv,TAP} from './finishes.js';
const $=(s,r=document)=>r.querySelector(s),$$=(s,r=document)=>[...r.querySelectorAll(s)];
const cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),seg=(p,a,b)=>cl((p-a)/(b-a)),ez=t=>t*t*(3-2*t),mix=(a,b,t)=>a+(b-a)*t;
const calm=matchMedia('(prefers-reduced-motion:reduce)').matches,small=Math.min(screen.width,screen.height)<700,SET=small?'p':'d';

/* files come from the folder, or from the packs on the private link */
const wait={};window.onPack=()=>{for(const n in wait)if(PACK[n]){wait[n]();delete wait[n]}};
const blob=n=>window.PACK?new Promise(ok=>{const go=()=>{const b=atob(PACK[n].split(',')[1]),a=new Uint8Array(b.length);for(let i=0;i<a.length;i++)a[i]=b.charCodeAt(i);ok(new Blob([a],{type:'image/webp'}))};PACK[n]?go():(wait[n]=go)}):fetch(`img/${n}.webp`).then(r=>{if(!r.ok)throw n;return r.blob()});
const bmp=n=>blob(n).then(b=>createImageBitmap(b)),IM={},keep=n=>IM[n]||(IM[n]=bmp(n).catch(e=>{delete IM[n];throw e}));

/* ---------- the walk: film, then a room you can change, then film again. lengths are in screens ---------- */
const SRC=[{f:'x',len:3.1,out:1.15},{f:'f',len:3.1,out:.16},{r:'k',len:1.5,out:.14},{f:'l',len:2.1,out:.16},{r:'l',len:1.35,out:.6},{f:'m',len:1.6,out:.16},{r:'m',len:1.35,out:.6},{r:'b',len:1.6,out:.6},{r:'u',len:1.6,out:.6},{r:'t',len:1.6,out:.6},{r:'q',len:1.5,out:0}];
{let s=0;for(const q of SRC){q.s0=s;s+=q.len;q.s1=s;s-=q.out}}const END=SRC.at(-1).s1,ROOM={};SRC.forEach((q,i)=>{q.i=i;if(q.r){ROOM[q.r]=q;q.st=0}});const KEYS=Object.keys(ROOM);

/* ---------- picture engine ---------- */
const cv=$('#world'),gl=cv.getContext('webgl2',{antialias:false,alpha:false,powerPreference:'high-performance'});
if(!gl){$('#nogl').hidden=false}else{
const FS=`#version 300 es
precision highp float;uniform sampler2D a,b,d,a2,b2,d2;uniform vec2 px,mo;uniform vec4 g1,g2;uniform vec4 k1,k2;uniform vec3 w1;uniform float p,mode,op,fe;out vec4 o;
const vec3 INK=vec3(.043,.059,.075);
vec3 far(sampler2D t,vec2 u){vec3 c=vec3(0.);for(int y=-2;y<3;y++)for(int x=-2;x<3;x++)c+=textureLod(t,clamp(u+vec2(x,y)*vec2(.03,.045),.01,.99),5.).rgb;return c/25.;}
// g: focus x, centre y, width, height of the picture on screen. k: push, parallax, blend, 1 = blend is a finish sweeping across
vec3 lay(sampler2D ta,sampler2D tb,sampler2D td,vec2 s,vec4 g,vec4 k,vec3 w,out float z){
 vec2 u=vec2((s.x-.5)/g.z+g.x,(s.y-g.y)/g.w+.5);z=texture(td,clamp(u,0.,1.)).r;
 for(int i=0;i<2;i++){vec2 q=(u-.5)/(1.+k.x*(.7+.4*z))+.5+mo*k.y*(z-.4);z=texture(td,clamp(q,0.,1.)).r;if(i==1)u=q;}
 float over=max(-u.y,u.y-1.);vec2 m=vec2(u.x,u.y<0.?-u.y:u.y>1.?2.-u.y:u.y);m=clamp(m,.0015,.9985);
 float e=k.z;if(k.w>.5){float r=distance((u-w.xy)*vec2(1.78,1.),vec2(0.));e=smoothstep(w.z*2.4,w.z*2.4-.5,r);}
 vec3 c=mix(texture(ta,m).rgb,texture(tb,m).rgb,e);
 if(g.w<.999){float soft=smoothstep(-.11,.0,over);if(soft>0.){vec3 f=mix(far(ta,m),far(tb,m),k.w>.5?w.z:e);f=mix(f,INK,smoothstep(-.02,.62,over)*.96);c=mix(c,f,soft);}}
 return c;}
void main(){vec2 s=vec2(gl_FragCoord.x/px.x,1.-gl_FragCoord.y/px.y);float z,z2;vec3 c=lay(a,b,d,s,g1,k1,w1,z);
 if(p>0.){vec3 n=lay(a2,b2,d2,s,g2,k2,vec3(.5,.5,0.),z2);
 if(mode>1.5){ // the front door swings open and the hall is really behind it
  vec2 q=vec2((s.x-.5)/g1.z+g1.x,(s.y-g1.y)/g1.w+.5);float x0=.2818,x1=.3737,bt=.768,h=(q.x-x0)/(x1-x0),tp=.409+.0216*h,ax=fwidth(q.x),ay=fwidth(q.y);
  float in0=smoothstep(0.,ax,q.x-x0)*smoothstep(0.,ax,x1-q.x)*smoothstep(0.,ay,q.y-tp)*smoothstep(0.,ay,bt-q.y);vec3 v=n;
  float l=(h-op)/max(1.-op,.02);if(l>0.&&op<.985){float sk=op*.11*(1.-l),a0=mix(tp,bt,sk),b0=mix(bt,tp,sk*.45),lm=smoothstep(0.,ay,q.y-a0)*smoothstep(0.,ay,b0-q.y)*smoothstep(0.,ax/(x1-x0),l);
   vec3 w=texture(a,vec2(mix(x0+.002,x1-.002,l),mix(tp+.004,bt-.004,(q.y-a0)/(b0-a0)))).rgb*(1.-.3*op);v=mix(n,w,lm);}
  c=mix(mix(c,v,in0),n,fe);
 }else{float t=mode<.5?p:smoothstep(0.,.45,p*1.45-(1.-z2)*.45);c=mix(c,n,t);}}
 float v=length((s-.5)*vec2(1.,.9));c*=1.-.1*smoothstep(.5,.85,v);o=vec4(c+(fract(sin(dot(gl_FragCoord.xy,vec2(12.98,78.2)))*43758.5)-.5)/255.,1.);}`;
const sh=(t,s)=>{const x=gl.createShader(t);gl.shaderSource(x,s);gl.compileShader(x);if(!gl.getShaderParameter(x,gl.COMPILE_STATUS))throw Error(gl.getShaderInfoLog(x));return x},P=gl.createProgram();
gl.attachShader(P,sh(gl.VERTEX_SHADER,'#version 300 es\nvoid main(){vec2 p=vec2((gl_VertexID<<1)&2,gl_VertexID&2);gl_Position=vec4(p*2.-1.,0.,1.);}'));gl.attachShader(P,sh(gl.FRAGMENT_SHADER,FS));gl.linkProgram(P);gl.useProgram(P);gl.bindVertexArray(gl.createVertexArray());
const un={};['a','b','d','a2','b2','d2','px','mo','g1','g2','k1','k2','w1','p','mode','op','fe'].forEach(n=>un[n]=gl.getUniformLocation(P,n));['a','b','d','a2','b2','d2'].forEach((n,i)=>gl.uniform1i(un[n],i));
const mkTex=()=>{const t=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,t);for(const[k,v]of[[gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE],[gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE],[gl.TEXTURE_MAG_FILTER,gl.LINEAR],[gl.TEXTURE_MIN_FILTER,gl.LINEAR_MIPMAP_LINEAR]])gl.texParameteri(gl.TEXTURE_2D,k,v);return t};
const put=(t,im)=>{gl.activeTexture(gl.TEXTURE7);gl.bindTexture(gl.TEXTURE_2D,t);gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,im);gl.generateMipmap(gl.TEXTURE_2D);return t};
const solid=v=>{const t=mkTex();gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,1,1,0,gl.RGBA,gl.UNSIGNED_BYTE,new Uint8Array([...v,255]));gl.generateMipmap(gl.TEXTURE_2D);return t},black=solid([11,15,19]),flat=solid([102,102,102]);

/* film: files stream in coarse to fine, a few frames around you stay decoded, a handful live on the graphics card */
const N={},FB={},dec=new Map,pool=[];for(const f in FILM){N[f]=FILM[f].length;FB[f]=[]}
const fname=(f,i)=>`film/${SET}/${f}${String(i).padStart(3,'0')}`;
async function stream(f){const n=N[f],o=[],seen=new Set;for(const st of[16,8,4,2,1])for(let i=0;i<n;i+=st)if(!seen.has(i)){seen.add(i);o.push(i)}if(!seen.has(n-1))o.unshift(n-1);
 const job=async()=>{while(o.length){const i=o.shift();try{FB[f][i]=await blob(fname(f,i));wake()}catch{}}};await Promise.all([job(),job(),job(),job(),job(),job()])}
const started={},startFilm=f=>started[f]||(started[f]=stream(f));
function decode(f,i){const k=f+i;if(dec.has(k)||!FB[f][i])return;dec.set(k,0);createImageBitmap(FB[f][i]).then(b=>{if(!dec.has(k)){b.close();return}dec.set(k,b);wake()},()=>dec.delete(k))}
function around(f,x,dir){const a=small?5:8,lo=Math.floor(x)-(dir<0?a:3),hi=Math.ceil(x)+(dir<0?3:a);for(let j=0;j<=a+1;j++){for(const i of[Math.floor(x)+j*dir,Math.floor(x)-j*dir])if(i>=lo&&i<=hi&&i>=0&&i<N[f])decode(f,i)}
 for(const[k,b]of dec)if(k[0]===f){const i=+k.slice(1);if((i<lo-4||i>hi+4)&&b){b.close();dec.delete(k)}}}
const tidy=on=>{for(const[k,b]of dec)if(!on.has(k[0])){b&&b.close();dec.delete(k)}};
let stamp=0;function ftex(f,i){const k=f+i;let e=pool.find(e=>e.k===k);if(e){e.u=++stamp;return e.t}const b=dec.get(k);if(!b)return null;if(pool.length<6){e={t:mkTex()};pool.push(e)}else e=pool.reduce((a,b)=>a.u<b.u?a:b);e.k=k;e.u=++stamp;put(e.t,b);return e.t}
function near(f,i){for(let j=0;j<N[f];j++)for(const q of[i-j,i+j])if(q>=0&&q<N[f]){const t=ftex(f,q);if(t)return[t,q]}return null}

/* rooms */
const S={},el={},CW=small?1600:2304;for(const r of KEYS){S[r]=Object.fromEntries(Object.keys(R[r].e).map(e=>[e,0]));el[r]=Object.keys(R[r].e)[0]}
const tk={};async function compose(r){const im=await Promise.all([keep(r+'_base'),...Object.keys(R[r].e).filter(e=>S[r][e]).map(e=>keep(`${r}_${e}_${O(r,e)[2][S[r][e]]}`).then(m=>[m,L[r][e]]))]),c=document.createElement('canvas');c.width=CW;c.height=CW*9/16;const x=c.getContext('2d'),k=CW/2560;x.drawImage(im[0],0,0,CW,c.height);for(const[m,[a,b,w,h]]of im.slice(1))x.drawImage(m,a*k,b*k,w*k,h*k);return c}
async function paint(r,at){const o=ROOM[r],t=tk[r]=(tk[r]||0)+1;try{const c=await compose(r);if(tk[r]!==t||!o.st)return;if(!o.a){o.a=put(mkTex(),c);o.b=o.a}else{if(o.sw){if(o.a!==o.b)gl.deleteTexture(o.a);o.a=o.b}o.b=put(mkTex(),c);o.at=at||[50,60];o.sw=performance.now()}o.st=2;wake()}catch{o.st=0}}
function bring(r){const o=ROOM[r];if(o.st)return;o.st=1;paint(r);if(!o.d)keep('depth/'+r).then(m=>{o.d=put(mkTex(),m);wake()}).catch(()=>{})}
function drop(r){const o=ROOM[r];if(o.st!==2)return;gl.deleteTexture(o.a);if(o.b!==o.a)gl.deleteTexture(o.b);o.a=o.b=o.sw=null;o.st=0}

/* ---------- layout ---------- */
let vw=1,vh=1,sv=1,tall=false,ph=0,pb=0,dpr=1;const dMax=Math.min(devicePixelRatio||1,2),dMin=Math.min(dMax,small?1.5:1);dpr=dMax;let crisp=false,slow=0,fast=0;
const track=$('#walk');track.style.height=(END+1)*100+'lvh';if(!CSS.supports('height','1lvh'))track.style.height=(END+1)*100+'vh';
function size(){const w=innerWidth,h=$('#stage').clientHeight;if(w===vw&&h===vh)return;vw=w;vh=h;sv=$('#safe').clientHeight||h;tall=vw/vh<.95;setPx();ph=vw*9/16;pb=tall?74+cl((sv-ph-400)*.45,0,170)+ph:0;document.documentElement.style.setProperty('--st',pb+'px');wake()}
const setPx=()=>{const m=crisp?dMax:dpr;cv.width=Math.round(vw*m);cv.height=Math.round(vh*m);gl.viewport(0,0,cv.width,cv.height)};
// where the picture sits. on tall screens film fills more of the height and rooms always show whole
const COV=()=>Math.max(1,vh*16/9/vw)*1.012;
function geo(q,t){let w,fx=.5,cy=.5;if(!tall){w=COV()}else{const big=Math.min(2.15,vh*.62*16/9/vw),rc=(pb-ph/2)/vh;if(q.r){w=1;cy=rc}else{const e=ez(t);if(q.f==='x'){w=big;fx=mix(.37,.3,e);cy=.46}else if(q.f==='f'){const k=ez(seg(t,.25,1));w=mix(big,1,k);fx=mix(.62,.5,k);cy=mix(.46,rc,k)}else{const k=Math.sin(Math.PI*t);w=1+(q.f==='m'?mix(.8,0,e):.35*k);fx=q.f==='m'?mix(.5,.5,e):.5;cy=mix(rc,.42,q.f==='m'?1-e:k*.6)}}fx=cl(fx,.5/w,1-.5/w)}
 return[fx,cy,w,w*vw*9/16/vh]}
let cur=0,raf=0,last=0,mx=0,my=0,tx=0,ty=0,jump=false,settle=null,dir=1,shown='',G1=null,K1=null;
const go=s=>{jump=true;scrollTo({top:track.offsetTop+s*vh,behavior:'instant'});wake()};
const hold=q=>q.s0+(SRC[q.i-1]?.out||0)+.12;
const wake=()=>{if(!raf)raf=requestAnimationFrame(tick)};
const door={op:0,fe:0},DX=.328,DY=.595;
function doorway(q,s,g){const X=SRC[0],p=seg(s,X.s1-X.out,X.s1);door.op=ez(seg(p,.02,.5));door.fe=ez(seg(p,.6,.97));if(!p||p>=1&&q.f==='f')return;
 const lift=.36*p+1.95*p*p,g1=q.f==='x'?g:geo(X,1),g2=q.f==='f'?g:geo(SRC[1],seg(s,SRC[1].s0,SRC[1].s1)),L1=Math.log(g2[3]/(.4*g1[3])),pm=ez(cl(lift/L1)),x0=.5+(DX-g1[0])*g1[2],y0=g1[1]+(DY-.5)*g1[3],c2=.5+(.5-g2[0])*g2[2],dx=mix(x0,c2,pm),dy=mix(y0,g2[1],pm);
 if(q.f==='x'){const z=Math.exp(lift);g[2]*=z;g[3]*=z;g[0]=cl(DX-(dx-.5)/g[2],.5/g[2],1-.5/g[2]);g[1]=dy-(DY-.5)*g[3];if(!tall)g[1]=cl(g[1],1-g[3]/2,g[3]/2)}
 else{const z=Math.min(1,.4*Math.exp(lift)*g1[3]/g2[3]);g[2]*=z;g[3]*=z;g[0]=.5-(dx-.5)/g[2];g[1]=dy}}
function state(q,s,now){ // everything the shader needs for one source
 const t=seg(s,q.s0,q.s1),g=geo(q,t);
 if(q.f){const f=q.f;startFilm(f);let x=(f==='x'?mix(seg(s,0,q.s1-q.out),1-Math.pow(1-seg(s,0,q.s1-q.out),1.6),.5):mix(t,ez(t),.45))*(N[f]-1);if(settle!==null&&settle.f===f)x=mix(x,Math.round(x),settle.k);around(f,x,dir);const i=Math.floor(x),A=near(f,i);if(!A)return null;let B=A[1]===i&&x>i?ftex(f,Math.min(N[f]-1,i+1)):null;
if(f==='x'||f==='f')doorway(q,s,g);
  return{a:A[0],b:B||A[0],d:flat,g,k:[0,0,B?ez(x-i):0,0],w:[0,0,0]}}
 const o=q;bring(q.r);if(!o.a)return null;let w=[.5,.5,0];if(o.sw){const e=seg(now-o.sw,0,calm?1:900);w=[o.at[0]/100,o.at[1]/100,ez(e)];if(e>=1){if(o.a!==o.b)gl.deleteTexture(o.a);o.a=o.b;o.sw=null}else busy=true}
 const af=SRC[q.i-1]?.f,bf=SRC[q.i+1]?.f,push=(af&&bf?Math.sin(Math.PI*seg(s,q.s0+.16,q.s1-.14))*.03:af?ez(seg(s,q.s0+.16,q.s1))*.05:(t-.5)*.09+.045)*(calm?0:1),quiet=(af?seg(s,q.s0+.16,q.s0+.45):1)*(bf?1-seg(s,q.s1-.4,q.s1-.14):1);
 return{a:o.a,b:o.b,d:o.d||flat,g,k:[push,(tall?.02:.026)*quiet,0,o.sw?1:0],w}}
let busy=false;const bind=(u,t)=>{gl.activeTexture(gl.TEXTURE0+u);gl.bindTexture(gl.TEXTURE_2D,t)};
function tick(now){raf=0;const raw=now-last,dt=Math.min(50,raw)/16.7;last=now;busy=false;
 if(crisp){crisp=false;if(dpr<dMax)setPx()}
 if(raw>0&&raw<200){if(raw>24){slow++;fast=0}else fast++;if(slow>14&&dpr>dMin){dpr=Math.max(dMin,dpr*.82);slow=0;setPx()}if(fast>40)slow=0}
 const tgt=(scrollY-track.offsetTop)/vh,gap=tgt-cur;if(calm||jump){cur=tgt;jump=false}else cur+=gap*(1-Math.pow(.905,dt));if(Math.abs(tgt-cur)<.0006)cur=tgt;else{busy=true;dir=gap<0?-1:1}
 mx+=(tx-mx)*(1-Math.pow(.94,dt));my+=(ty-my)*(1-Math.pow(.94,dt));if(Math.abs(tx-mx)+Math.abs(ty-my)>.004)busy=true;
 const s=cl(cur,0,END),moving=Math.abs(tgt-cur)>.002;let i=SRC.length-1;while(i&&s<SRC[i].s0)i--;const q0=SRC[i],ov=i&&s<SRC[i-1].s1,A=ov?SRC[i-1]:q0,B=ov?q0:null;
 // when you stop, the film lands on a real frame so what you look at is sharp
 {const f=q0.f||A.f;if(f){if(!settle||settle.f!==f)settle={f,k:0};const w=moving?0:1;settle.k+=(w-settle.k)*(1-Math.pow(.86,dt));if(Math.abs(w-settle.k)>.004)busy=true;else settle.k=w}else settle=null}
 if(cur<END+1.05){const x=state(A,s,now),y=B&&state(B,s,now),z=x||y;tidy(new Set([A.f,B?.f].filter(Boolean)));for(const q of SRC)if(q.r){if(q.i>=i-1&&q.i<=i+2)bring(q.r);else if(q.i<i-3||q.i>i+4)drop(q.r)}for(let j=i;j<=i+3&&j<SRC.length;j++)if(SRC[j].f)startFilm(SRC[j].f);
  if(z){bind(0,z.a);bind(1,z.b);bind(2,z.d);gl.uniform4fv(un.g1,z.g);gl.uniform4fv(un.k1,z.k);gl.uniform3fv(un.w1,z.w);let p=0;if(x&&y){p=seg(s,A.s1-A.out,A.s1);bind(3,y.a);bind(4,y.k[3]?y.a:y.b);bind(5,y.d);gl.uniform4fv(un.g2,y.g);gl.uniform4fv(un.k2,[y.k[0],y.k[1],y.k[2],0])}
   gl.uniform1f(un.p,ez(p));gl.uniform1f(un.mode,A.f==='x'&&B?2:B&&A.out>.3&&B.r?1:0);gl.uniform2f(un.mo,mx,my*.6);gl.uniform1f(un.op,door.op);gl.uniform1f(un.fe,door.fe);
   if(!busy&&dpr<dMax&&cv.width<Math.round(vw*dMax)){crisp=true;setPx()}gl.uniform2f(un.px,cv.width,cv.height);gl.drawArrays(gl.TRIANGLES,0,3);cv.classList.add('in');const top=B&&p>.5?y:z;G1=top.g;K1=top.k}else busy=false}
 // words and controls
 const h1=1-seg(s,.25,.7),h2=seg(s,3.15,3.45)*(1-seg(s,4.15,4.45));line($('#t1'),h1,s*-60);line($('#t2'),h2,(1-seg(s,3.15,3.45))*30);
 let r='';for(const q of SRC)if(q.r){const a=SRC[q.i-1].out;if(s>q.s0+a*.72&&s<(q.out?q.s1-q.out*.85:9e9))r=q.r}if(r!==shown){shown=r;ui.classList.toggle('on',!!r);if(r)draw()}
 document.body.classList.toggle('past',cur>END+1&&$('#pages').getBoundingClientRect().top<90);document.body.classList.toggle('lite',cur>END+.94&&$('#house').getBoundingClientRect().bottom>40);
 houseTick(dt);if(busy)wake()}
const line=(e,o,y)=>{e.style.opacity=o;e.style.visibility=o>0?'visible':'hidden';e.style.transform=`translateY(${y.toFixed(1)}px)`};

/* ---------- controls: one row ---------- */
const ui=$('#ui'),row=$('#row'),tabs=$('#tabs');let seenHint=false;
const chip=(r,e,i)=>`sw/${r==='q'&&e!=='cab'?'q_'+e:e}_${i}`,CU={},chipUrl=n=>window.PACK?(PACK[n]||''):`img/${n}.webp`;
const look=()=>LK.findIndex((_,i)=>KEYS.every(r=>Object.entries(S[r]).every(([e,v])=>v===lv(r,e,i))));
function draw(){const r=shown;if(!r)return;const e=el[r],all=e==='all',o=all?null:O(r,e),names=all?LK:o[1],on=all?look():S[r][e];
 $('#name').textContent=R[r].n;tabs.innerHTML=[...Object.keys(R[r].e),'all'].map(x=>`<button type="button" aria-pressed="${x===e}" data-el="${x}">${x==='all'?'Whole home':O(r,x)[0]}</button>`).join('');
 row.innerHTML=names.map((n,i)=>`<button type="button" data-v="${i}" aria-pressed="${on===i}" aria-label="${n}"><i style="background-image:url(${chipUrl(all?chip(r==='q'?'k':r,Object.keys(R[r].e)[0],lv(r,Object.keys(R[r].e)[0],i)):chip(r,e,i))})"></i><span>${n}</span></button>`).join('');$('#pick').textContent=names[on]||'Your own mix'}
function set(r0,e,v,at){for(const r of KEYS)if(e in S[r]&&(r===r0||(e==='floor'&&r!=='q'&&r0!=='q'))){S[r][e]=v;if(ROOM[r].st)paint(r,r===r0?at:null)}}
const touched=()=>{if(!seenHint){seenHint=true;$('#hint').classList.add('off')}};
ui.addEventListener('click',ev=>{const b=ev.target.closest('button');if(!b)return;const d=b.dataset,r=shown;let q;if(d.el){el[r]=d.el;q=`[data-el=${d.el}]`}else if(d.v){touched();q=`[data-v="${d.v}"]`;if(el[r]==='all'){for(const r of KEYS){for(const e in S[r])S[r][e]=lv(r,e,+d.v);if(ROOM[r].st)paint(r)}}else set(r,el[r],+d.v,R[r].e[el[r]])}draw();$(q,ui)?.focus({preventScroll:true})});
// touch the cabinet, wall or floor itself
const mk={},maskOf=(r,e)=>mk[r+e]||(mk[r+e]=keep(`${r}_${e}_${O(r,e)[2][1]}`).then(m=>{const c=document.createElement('canvas');c.width=320;c.height=180;const x=c.getContext('2d',{willReadFrequently:true}),b=L[r][e],s=.125;x.drawImage(m,b[0]*s,b[1]*s,b[2]*s,b[3]*s);return x.getImageData(0,0,320,180).data}));
async function under(x,y){const r=shown;if(!r||!G1)return null;const z=1+K1[0]*.8,u=(((x/vw-.5)/G1[2]+G1[0])-.5)/z+.5,v=(((y/vh-G1[1])/G1[3]+.5)-.5)/z+.5;if(u<0||u>1||v<0||v>1)return null;const p=(Math.floor(v*179)*320+Math.floor(u*319))*4+3;for(const e of TAP)if(e in R[r].e&&(await maskOf(r,e))[p]>110)return[r,e,u*100,v*100];return null}
cv.addEventListener('click',async ev=>{const h=await under(ev.clientX,ev.clientY);if(!h||h[0]!==shown)return;const[r,e,u,v]=h;touched();el[r]=e;set(r,e,(S[r][e]+1)%O(r,e)[1].length,[u,v]);draw()});
addEventListener('pointermove',e=>{if(e.pointerType!=='mouse')return;tx=e.clientX/vw*2-1;ty=e.clientY/vh*2-1;wake();if(e.target===cv)under(e.clientX,e.clientY).then(h=>cv.style.cursor=h?'pointer':'')},{passive:true});

/* ---------- the house that opens ---------- */
const hs=$('#house'),hc=$('#hc'),hx=hc.getContext('2d'),NF=49,hf=[];let hp=0,hd=-1,hOn=false;hc.width=small?1200:1600;hc.height=hc.width*9/16;
const HD=[['b',38,46],['m',66,45,1],['l',33,67],['k',50.5,67,1],['q',64,77,1]];$('#dots').innerHTML=HD.map(([r,x,y,k])=>`<button type="button" class="${k?'':'l'}" style="left:${x}%;top:${y}%" data-r="${r}"><span>${r==='m'?'Bedrooms':r==='b'?'Bathroom':R[r].n}</span></button>`).join('');
$('#dots').onclick=e=>{const b=e.target.closest('button');if(b)goRoom(b.dataset.r)};
function houseTick(dt){const b=hs.getBoundingClientRect();if(b.top>vh*2.5||b.bottom<0)return;if(!hOn){hOn=true;(async()=>{for(const st of[12,4,1])await Promise.all(Array.from({length:NF+1},(_,i)=>i).filter(i=>i%st===0&&!hf[i]).map(i=>bmp('house/'+(i?String(i-1).padStart(2,'0'):'h')).then(m=>{hf[i]=m;hd=-1;wake()}).catch(()=>{})))})()}
 const t=ez(seg(-b.top/(b.height-vh),.06,.72));hp+=(t-hp)*(calm?1:1-Math.pow(.88,dt));if(Math.abs(t-hp)>.001)busy=true;else hp=t;let i=Math.round(hp*NF);while(i&&!hf[i])i--;if(hf[i]&&hd!==i){hd=i;hx.clearRect(0,0,hc.width,hc.height);hx.drawImage(hf[i],0,0,hc.width,hc.height)}$('#dots').classList.toggle('on',hp>.93);if(!calm)$('#model').style.transform=`rotateY(${(mx*3).toFixed(2)}deg) rotateX(${(-my*1.6).toFixed(2)}deg)`}

const cut=$('#cut'),goRoom=r=>{cut.classList.add('on');setTimeout(()=>{go(hold(ROOM[r]));setTimeout(()=>cut.classList.remove('on'),220)},calm?0:320)};
/* ---------- menu, pages, start ---------- */
const menu=$('#menu'),mb=$('#mb'),tog=on=>{menu.classList.toggle('on',on);menu.inert=!on;mb.setAttribute('aria-expanded',on);mb.textContent=on?'Close':'Menu';document.body.classList.toggle('lock',on)};menu.inert=true;mb.onclick=()=>tog(!menu.classList.contains('on'));addEventListener('keydown',e=>{if(e.key==='Escape'&&menu.classList.contains('on')){tog(false);mb.focus()}});
$$('[data-home]').forEach(a=>a.onclick=e=>{e.preventDefault();tog(false);go(0)});$$('[data-rooms]').forEach(a=>a.onclick=e=>{e.preventDefault();tog(false);goRoom('k')});
$$('[data-page]').forEach(a=>a.onclick=e=>{e.preventDefault();tog(false);$('#pages').scrollIntoView();$('#soon').textContent=`${a.dataset.page} is the next page to be built.`});
{const pv=$('#peek'),im=$$('#peek i');let x=0,y=0,X=0,Y=0,on=-1,rf=0,rx=0;const step=()=>{rf=0;x+=(X-x)*.12;y+=(Y-y)*.12;rx+=((X-x)*.05-rx)*.2;pv.style.transform=`translate(${x}px,${y}px) translate(-50%,-50%) perspective(900px) rotateY(${cl(rx,-16,16)}deg) rotateX(${cl((y-Y)*.04,-10,10)}deg)`;if(Math.abs(X-x)+Math.abs(Y-y)+Math.abs(rx)>.3)rf=requestAnimationFrame(step)};
 $('#pages ul').addEventListener('pointermove',e=>{if(e.pointerType!=='mouse')return;const r=$('#pages').getBoundingClientRect();X=e.clientX-r.left;Y=e.clientY-r.top;const li=e.target.closest('li'),n=li?[...li.parentNode.children].indexOf(li):-1;if(n!==on){if(on<0){x=X;y=Y}on=n;im.forEach((m,i)=>m.classList.toggle('on',i===n));pv.classList.toggle('on',n>=0)}if(!rf)rf=requestAnimationFrame(step)});$('#pages ul').addEventListener('pointerleave',()=>{on=-1;pv.classList.remove('on')});
 const io=new IntersectionObserver(e=>{if(e[0].isIntersecting){io.disconnect();['l','k','m','b'].forEach((r,i)=>blob(r+'_base').then(b=>im[i].style.backgroundImage=`url(${URL.createObjectURL(b)})`))}},{rootMargin:'60%'});io.observe($('#pages'))}
addEventListener('resize',size);addEventListener('scroll',wake,{passive:true});cv.addEventListener('webglcontextlost',()=>location.reload());size();window.__s={go,SRC,ROOM,END,hold};
}
