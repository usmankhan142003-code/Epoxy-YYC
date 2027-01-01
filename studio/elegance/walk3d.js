// Walks a real camera through the photos. Each photo carries its depth from the floor plan, so walls stay straight and sharp.
function Walk3D(cv){
const g=cv.getContext('webgl2',{antialias:false,alpha:false,powerPreference:'high-performance'});if(!g)return null;
const sh=(t,s)=>{const o=g.createShader(t);g.shaderSource(o,s);g.compileShader(o);if(!g.getShaderParameter(o,35713))throw Error(g.getShaderInfoLog(o));return o},
prog=(v,f,n)=>{const p=g.createProgram();g.attachShader(p,sh(35633,v));g.attachShader(p,sh(35632,f));g.linkProgram(p);p.u={};n.split(' ').forEach(k=>p.u[k]=g.getUniformLocation(p,k));return p};
const GW=1020,GH=574,H9='#version 300 es\nprecision highp float;';
const P=prog(H9+`uniform sampler2D Z;uniform mat3 R,V;uniform vec3 C,E;uniform vec2 sf;uniform float f,F,asp,lay;out vec2 uv;
void main(){ivec2 q=ivec2(gl_VertexID%${GW},gl_VertexID/${GW});vec4 t=texelFetch(Z,q+ivec2(0,int(lay)*${GH}),0);float z=(floor(t.r*255.+.5)*256.+floor(t.g*255.+.5))/65535.*.8;
uv=(vec2(q)+.5)/vec2(${GW}.,${GH}.);vec3 w=C+R*vec3(uv.x-.5,(.5-uv.y)*.5625,-f)/(f*z),e=(w-E)*V;gl_Position=vec4((e.x*2.*F-e.z*sf.x),(e.y*2.*F*asp-e.z*sf.y),-e.z*1.0002-.1,-e.z);}`,
H9+`uniform sampler2D T,T2,O;uniform float a,mx,pick,bk,nd;in vec2 uv;out vec4 o;
void main(){if(pick>.5){vec2 k=floor(uv*4095.);o=vec4(floor(k.x/16.),mod(k.x,16.)*16.+floor(k.y/256.),mod(k.y,256.),255.)/255.;return;}
vec2 p=uv,X=dFdx(uv),Y=dFdy(uv);if(bk<.5&&abs(X.x*Y.y-X.y*Y.x)<nd*.3)discard;if(bk>.5){vec4 t=floor(texture(O,uv)*255.+.5);p+=(vec2(t.r*16.+floor(t.g/16.),mod(t.g,16.)*256.+t.b)/4.-512.)/vec2(1360.,765.);}
o=vec4(mix(textureGrad(T,p,X,Y).rgb,textureGrad(T2,p,X,Y).rgb,mx),1.)*a;}`,'Z R V C E sf f F asp lay T T2 O bk nd a mx pick');
const Q=prog(H9+`out vec2 u;void main(){u=vec2((gl_VertexID<<1)&2,gl_VertexID&2);gl_Position=vec4(u*2.-1.,0.,1.);}`,H9+`uniform sampler2D A,B;uniform float w;in vec2 u;out vec4 o;void main(){o=vec4(mix(texture(A,u).rgb,texture(B,u).rgb,w),1.);}`,'A B w');
const S={},fb=[],vao=g.createVertexArray();let W=0,H=0;const an=g.getExtension('EXT_texture_filter_anisotropic');
const tex=(im,mip)=>{const t=g.createTexture();g.bindTexture(3553,t);g.pixelStorei(37441,0);g.pixelStorei(37443,0);g.texImage2D(3553,0,mip?32856:32849,mip?6408:6407,5121,im);g.texParameteri(3553,10242,33071);g.texParameteri(3553,10243,33071);g.texParameteri(3553,10240,mip?9729:9728);g.texParameteri(3553,10241,mip?9987:9728);if(mip){g.generateMipmap(3553);an&&g.texParameterf(3553,34046,4)}return t};
// one grid of triangles shared by every photo. Where a near edge pulls away from the wall behind it the picture would stretch; the shader drops those bits and the second layer shows through
const grid=[1,2].map(st=>{const ix=new Uint32Array(Math.ceil((GW-st)/st)*Math.ceil((GH-st)/st)*6);let n=0;for(let y=0;y<GH-st;y+=st)for(let i=0;i<GW-st;i+=st){const a=y*GW+i,b=a+st,c=a+GW*st,e=c+st;ix[n++]=a;ix[n++]=c;ix[n++]=b;ix[n++]=b;ix[n++]=c;ix[n++]=e}
const bf=g.createBuffer();g.bindVertexArray(null);g.bindBuffer(34963,bf);g.bufferData(34963,ix,35044);return[bf,n]});
const rest=()=>new Promise(r=>requestAnimationFrame(()=>setTimeout(r))),dc=document.createElement('canvas');dc.width=GW;dc.height=GH;const dx=dc.getContext('2d',{willReadFrequently:true});
const pk={f:g.createFramebuffer(),t:g.createTexture(),d:g.createRenderbuffer()};g.bindTexture(3553,pk.t);g.texStorage2D(3553,1,32856,1,1);g.bindRenderbuffer(36161,pk.d);g.renderbufferStorage(36161,33190,1,1);g.bindFramebuffer(36160,pk.f);g.framebufferTexture2D(36160,36064,3553,pk.t,0);g.framebufferRenderbuffer(36160,36096,36161,pk.d);
function size(w,h){if(w===W&&h===H)return;W=cv.width=w;H=cv.height=h;for(const f of fb){g.deleteFramebuffer(f.m);g.deleteFramebuffer(f.r);g.deleteTexture(f.t);g.deleteRenderbuffer(f.c);g.deleteRenderbuffer(f.d)}fb.length=0;
for(let i=0;i<2;i++){const f={m:g.createFramebuffer(),r:g.createFramebuffer(),t:g.createTexture(),c:g.createRenderbuffer(),d:g.createRenderbuffer()};
g.bindTexture(3553,f.t);g.texStorage2D(3553,1,32856,w,h);for(const[k,v]of[[10241,9729],[10240,9729],[10242,33071],[10243,33071]])g.texParameteri(3553,k,v);g.bindFramebuffer(36160,f.r);g.framebufferTexture2D(36160,36064,3553,f.t,0);g.bindFramebuffer(36160,f.m);
g.bindRenderbuffer(36161,f.c);g.renderbufferStorageMultisample(36161,4,32856,w,h);g.framebufferRenderbuffer(36160,36064,36161,f.c);g.bindRenderbuffer(36161,f.d);g.renderbufferStorageMultisample(36161,4,33190,w,h);g.framebufferRenderbuffer(36160,36096,36161,f.d);fb.push(f)}}
// a view is a photo, a step away from where it was taken, and how it sits on the screen
function basis(p,t){let z=[p[0]-t[0],p[1]-t[1],p[2]-t[2]],l=Math.hypot(...z);z=z.map(v=>v/l);let x=[-z[1],z[0],0];l=Math.hypot(...x);x=x.map(v=>v/l);return[...x,z[1]*x[2]-z[2]*x[1],z[2]*x[0]-z[0]*x[2],z[0]*x[1]-z[1]*x[0],...z]}
function eye(v){const m=S[v.n].cam.m,fx=-m[2],fy=-m[6],fz=-m[10],h=Math.hypot(fx,fy),p=[m[3]+(fx*v.fw+fy*(v.sd||0))/h,m[7]+(fy*v.fw-fx*(v.sd||0))/h,m[11]+(v.up||0)];const D=v.pv||9;return{p,V:basis(p,[m[3]+fx*(D+v.fw)/h,m[7]+fy*(D+v.fw)/h,m[11]+fz*(D+v.fw)/h-(v.up||0)*0])}}
function scene(v,lays,pick,px){const s=S[v.n],m=s.cam.m,c=eye(v),u=P.u;g.useProgram(P);g.bindVertexArray(vao);g.enable(2929);g.disable(3042);g.disable(2884);
g.uniformMatrix3fv(u.R,false,[m[0],m[4],m[8],m[1],m[5],m[9],m[2],m[6],m[10]]);g.uniform3f(u.C,m[3],m[7],m[11]);g.uniformMatrix3fv(u.V,false,c.V);g.uniform3f(u.E,...c.p);g.uniform1f(u.f,s.cam.f);g.uniform1f(u.F,s.cam.f*v.z);g.uniform1f(u.asp,W/H);g.uniform2f(u.sf,v.sx||0,v.sy||0);g.uniform1f(u.pick,pick?1:0);g.uniform1f(u.nd,16/9/(W*v.z*W*v.z));
g.uniform1i(u.T,0);g.uniform1i(u.Z,1);g.uniform1i(u.T2,2);g.activeTexture(33985);g.bindTexture(3553,s.z);const now=performance.now(),mx=s.t2?Math.min(1,(now-s.at)/420):0;if(mx>=1){g.deleteTexture(s.t);s.t=s.t2;s.t2=null}
g.activeTexture(33986);g.bindTexture(3553,s.t2||s.t);g.uniform1i(u.O,3);g.activeTexture(33987);g.bindTexture(3553,s.b);g.activeTexture(33984);g.bindTexture(3553,s.t);g.uniform1f(u.a,1);
for(const l of lays){g.uniform1f(u.mx,s.t2?mx:0);g.uniform1f(u.bk,l);g.uniform1f(u.lay,l);g.enable(32823);g.polygonOffset(l?3:0,l?9:0);g.bindBuffer(34963,grid[l][0]);g.drawElements(4,grid[l][1],5125,0)}g.disable(32823);return!!s.t2}
return{S,size,async add(n,cam,im,of,zi){const t=tex(im,1);await rest();const b=tex(of,0),z=tex(zi,0);await rest();dx.drawImage(zi,0,0);S[n]={cam,t,b,z,d:dx.getImageData(0,0,GW,GH).data}},
paint(n,im,fade){const s=S[n];if(!s)return;if(s.t2){g.deleteTexture(s.t);s.t=s.t2;s.t2=null}const t=tex(im,1);if(fade){s.t2=t;s.at=performance.now()}else{g.deleteTexture(s.t);s.t=t}},
drop(n){const s=S[n];if(s){[s.t,s.t2,s.b,s.z].forEach(t=>t&&g.deleteTexture(t));delete S[n]}},
draw(a,b,w){let busy=false;[a,b].forEach((v,i)=>{if(!v)return;const f=fb[i];g.bindFramebuffer(36160,f.m);g.viewport(0,0,W,H);g.clearColor(...(v.bg||[.86,.85,.83]),1);g.clear(16640);busy=scene(v,[0,1])||busy;g.bindFramebuffer(36008,f.m);g.bindFramebuffer(36009,f.r);g.blitFramebuffer(0,0,W,H,0,0,W,H,16384,9728)});
g.bindFramebuffer(36160,null);g.viewport(0,0,W,H);g.disable(2929);g.useProgram(Q);g.uniform1i(Q.u.A,0);g.uniform1i(Q.u.B,1);g.uniform1f(Q.u.w,b?w:0);g.activeTexture(33985);g.bindTexture(3553,fb[1].t);g.activeTexture(33984);g.bindTexture(3553,fb[0].t);g.drawArrays(4,0,3);return busy},
// which point of the photo is under this spot of the screen (0..1 from the top left)
pick(v,x,y){if(!S[v.n])return null;g.bindFramebuffer(36160,pk.f);g.viewport(-Math.round(x*W),-Math.round((1-y)*H),W,H);g.clearColor(0,0,0,0);g.clear(16640);scene(v,[0],1);const o=new Uint8Array(4);g.readPixels(0,0,1,1,6408,5121,o);return o[3]?[(o[0]*16+(o[1]>>4))/4095,((o[1]&15)*256+o[2])/4095]:null},
// and the other way round, for the markers
where(v,u,w){const s=S[v.n];if(!s)return null;const m=s.cam.m,k=(Math.min(GH-1,w*GH|0)*GW+Math.min(GW-1,u*GW|0))*4,z=(s.d[k]*256+s.d[k+1])/65535*.8,f=s.cam.f,c=eye(v),a=[(u-.5)/(f*z),(.5-w)*.5625/(f*z),-1/z],p=[0,1,2].map(i=>m[i*4+3]+m[i*4]*a[0]+m[i*4+1]*a[1]+m[i*4+2]*a[2]-c.p[i]),e=[0,3,6].map(i=>p[0]*c.V[i]+p[1]*c.V[i+1]+p[2]*c.V[i+2]);
return[(e[0]*2*f*v.z/-e[2]+(v.sx||0))/2+.5,.5-(e[1]*2*f*v.z*W/H/-e[2]+(v.sy||0))/2]}}}
