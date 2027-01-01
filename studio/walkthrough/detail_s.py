# ---- detail pass: everything that should be in the final film ----
import random, bmesh
rnd=random.Random(7); TINT={}
OD=mat('oakdark',(.27,.15,.07)); CP=mat('oakpanel',(.49,.29,.145)); NK=mat('nickel',(.40,.38,.35)); SS=mat('steel',(.42,.42,.42)); BK=mat('black',(.025,.025,.028)); VN=mat('vein',(.60,.59,.58)); LN=mat('linen',(.60,.50,.40)); LN2=mat('linen2',(.50,.41,.32)); BC=mat('boucle',(.76,.71,.63)); WH=mat('white',(.88,.87,.85)); GN=mat('green',(.27,.34,.24)); TP=mat('taupe',(.42,.35,.28)); LT=mat('lamp',(1,.93,.80)); CR=mat('ceramic',(.62,.55,.46)); FI=mat('fire',(1,.42,.08)); SN=mat('snow',(.90,.92,.96)); LF=mat('leaf',(.17,.30,.07)); LW=mat('leaf2',(.24,.36,.10)); MU=mat('mulch',(.12,.07,.045)); FL=mat('flower',(.88,.88,.84)); CN=mat('conc2',(.55,.55,.54)); RS=mat('shingle2',(.17,.17,.18)); BA=mat('bark',(.17,.13,.10)); FE=mat('fence',(.42,.30,.20)); MI=mat('mirror',(.56,.60,.61)); GR=mat('grass',(.44,.34,.20)); BB=mat('brickface',(.36,.135,.075)); SP=mat('sidepanel',(.085,.09,.10)); BLU=mat('blue',(.16,.24,.33))
def mesh(v,f,m,t=None,fix=False):
    me=bpy.data.meshes.new('d'); me.from_pydata([tuple(p) for p in v],[],f)
    if fix: bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free()
    o=bpy.data.objects.new('d',me); S.collection.objects.link(o); me.materials.append(m)
    if t: TINT[me.name]=t
    return o
V3=Vector
def plane(o,U,V,N):
    o,U,V,N=V3(o),V3(U),V3(V),V3(N); fl=U.cross(V).dot(N)<0
    return (lambda u,v,k=0:o+U*u+V*v+N*k),(lambda i:(i,i+3,i+2,i+1) if fl else (i,i+1,i+2,i+3))
def grid(o,U,V,N,w,h,pu,pv,gu,gv,m,var=.08,stag=.5,keep=None,col=False):
    P,Q=plane(o,U,V,N); v=[];f=[];t=[]; r=0; b=0.
    while b<h-1e-6:
        a=-pu*((r*stag)%1); c=0
        while a<w-1e-6:
            u0,u1,v0,v1=max(0,a+gu/2),min(w,a+pu-gu/2),b+gv/2,min(h,b+pv-gv/2)
            if u1>u0+.01 and v1>v0+.01 and (not keep or all(keep(x,y) for x in(u0,u1) for y in(v0,v1))):
                f.append(Q(len(v))); v+=[P(u0,v0),P(u1,v0),P(u1,v1),P(u0,v1)]; t.append(1+var*(2*random.Random(c*7919+(0 if col else r*104729)+1).random()-1))
            a+=pu; c+=1
        b+=pv; r+=1
    return mesh(v,f,m,t) if v else None
def rect(o,U,V,N,a,b,c,d,k,m):
    P,Q=plane(o,U,V,N); return mesh([P(a,c,k),P(b,c,k),P(b,d,k),P(a,d,k)],[Q(0)],m)
def tube(pts,r,m,n=8):
    pts=[V3(p) for p in pts]; v=[];f=[]
    for i,p in enumerate(pts):
        d=(pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)]).normalized(); a=d.cross(V3((0,0,1)) if abs(d.z)<.95 else V3((1,0,0))).normalized(); b=d.cross(a); rr=r[i] if isinstance(r,list) else r
        v+=[p+a*rr*math.cos(j*2*math.pi/n)+b*rr*math.sin(j*2*math.pi/n) for j in range(n)]
    for i in range(len(pts)-1): f+=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for j in range(n)]
    f+=[tuple(range(n)),tuple(range(len(v)-n,len(v)))]; return mesh(v,f,m,fix=True)
def lathe(cx,cy,prof,m,sx=1,sy=1,n=32):
    v=[(cx+r*sx*math.cos(j*2*math.pi/n),cy+r*sy*math.sin(j*2*math.pi/n),z) for r,z in prof for j in range(n)]
    f=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(len(prof)-1) for j in range(n)]+[tuple(range(n)),tuple(range(len(v)-n,len(v)))]
    return mesh(v,f,m,fix=True)
from mathutils import Euler
def pillow(c,lx,ly,lz,m,rot=(0,0,0),e=4,n=14):
    R=Euler([math.radians(a) for a in rot]).to_matrix(); v=[];f=[]
    for s in(1,-1):
        for i in range(n+1):
            for j in range(n+1):
                a,b=math.sin((i/n-.5)*math.pi),math.sin((j/n-.5)*math.pi); z=((1-abs(a)**e)*(1-abs(b)**e))**.5
                v.append(V3(c)+R@V3((a*lx/2*(1-.05*b*b),b*ly/2*(1-.05*a*a),s*z*lz/2)))
    w=n+1
    for s in(0,1): f+=[tuple((s*w*w+q) for q in ((i*w+j,(i+1)*w+j,(i+1)*w+j+1,i*w+j+1) if s==0 else (i*w+j,i*w+j+1,(i+1)*w+j+1,(i+1)*w+j))) for i in range(n) for j in range(n)]
    return mesh(v,f,m)
def veins(o,U,V,N,w,h,cnt,seed,keep=None):
    P,Q=plane(o,U,V,N); q=random.Random(seed); v=[];f=[]
    for _ in range(cnt):
        x,y=q.uniform(0,w),q.uniform(0,h); a=.55+q.uniform(-.35,.35)+(math.pi if q.random()<.5 else 0); wd=q.choice([.012,.018,.03,.05])
        for s in range(q.randint(8,22)):
            a+=q.uniform(-.35,.35); x2,y2=x+.3*math.cos(a),y+.3*math.sin(a); nx,ny=-math.sin(a)*wd/2,math.cos(a)*wd/2
            if all(.03<p<w-.03 and .03<r<h-.03 and (not keep or keep(p,r)) for p,r in((x,y),(x2,y2))):
                f.append(Q(len(v))); v+=[P(x-nx,y-ny),P(x2-nx,y2-ny),P(x2+nx,y2+ny),P(x+nx,y+ny)]
            x,y=x2,y2
    if v: mesh(v,f,VN)
X,Y_,Z=(1,0,0),(0,1,0),(0,0,1)
def door(o,U,V,N,a,b,c,d,h=None,drawer=False,m=None):
    rect(o,U,V,N,a,b,c,d,.008,OD); rect(o,U,V,N,a+.025,b-.025,c+.025,d-.025,.02,m or C)
    if not drawer: rect(o,U,V,N,a+.2,b-.2,c+.2,d-.2,.03,CP)
    P,_=plane(o,U,V,N)
    if h:
        t,p,q,l=h; e=[P(p,q-l/2,.13),P(p,q+l/2,.13)] if t=='v' else [P(p-l/2,q,.13),P(p+l/2,q,.13)]
        tube(e,.022,NK); [tube([e[i]*.93+e[1-i]*.07,e[i]*.93+e[1-i]*.07-V3(N)*.12],.018,NK,6) for i in(0,1)]
def book(x,y,z,l,w,h,m): box(x,x+l,y,y+w,z,z+h,m); box(x+.02,x+l+.004,y+.02,y+w-.02,z+.02,z+h-.02,WH)
def lamp(x,y,z,s=1): lathe(x,y,[(.12*s,z),(.26*s,z+.12),(.28*s,z+.35),(.16*s,z+.62),(.05*s,z+.72),(.03*s,z+1)],CR,n=20); lathe(x,y,[(.42*s,z+.92),(.34*s,z+1.75)],LT,n=24)
def bowl(x,y,z,r,m=CR): lathe(x,y,[(r*.4,z),(r*.8,z+r*.3),(r,z+r*.68),(r*.93,z+r*.68),(r*.7,z+r*.33),(.02,z+r*.16)],m,n=26)
# floors: planks with a slightly different tone each
for x0,x1,y0,y1 in((.5,42.2,.5,21.5),(42.2,44.7,11.7,21.5)): grid((x0,y0,.032),X,Y_,Z,x1-x0,y1-y0,6.5,.62,.02,.02,F,.10,.37)
for x0,x1,y0,y1 in((-2.6,9.45,.4,15.2),(9.45,21.25,.4,21.6),(21.25,36.2,7.15,21.6),(36.2,42.2,.4,21.6),(42.2,47,11.3,21.6),(25.25,32.4,4.95,7.15)): grid((x0,y0,U0+.014),X,Y_,Z,x1-x0,y1-y0,6.5,.62,.02,.02,F,.10,.37)
GT=mat('grout',(.50,.47,.42)); rect((-.27,15.6,U0+.03),X,Y_,Z,0,10.7,0,7.7,0,GT); [rect((-.262,15.6,U0),Y_,Z,X,*q_,0,GT) for q_ in((0,.38,0,9.05),(5.22,6,0,9.05),(.38,5.22,0,2.98),(.38,5.22,8.02,9.05))]
grid((-.27,15.6,U0+.042),X,Y_,Z,10.7,7.7,2,2,.03,.03,CT,.04,0); [grid((-.25,15.6+a,U0+c),Y_,Z,X,b-a,d-c,2,1.5,.03,.03,CT,.05,0) for a,b,c,d in((0,.36,0,9.05),(5.24,6,0,9.05),(.36,5.24,0,2.96),(.36,5.24,8.04,9.05))]
for o in(-0.24,): [box(-.27,-.2,16.0+a,16.0+b,c,d,K) for a,b,c,d in((-.08,.04,14.2,19.3),(4.76,4.88,14.2,19.3),(0,4.8,14.17,14.29),(0,4.8,19.2,19.32),(2.33,2.47,14.2,19.3))]
# kitchen fronts
f=((0,19.4,0),X,Z,(0,-1,0)); g19=((0,19.3,0),X,Z,(0,-1,0)); u=((0,20.3,0),X,Z,(0,-1,0)); wv=((32.3,0,0),Y_,Z,(-1,0,0))
door(*g19,15.33,18.27,.3,6.4,('v',17.95,3.9,1.6)); door(*g19,15.33,18.27,6.43,7.97)
for a,b,s in((18.32,20.45,1),(20.45,22.58,0)): door(*u,a,b,4.72,7.98,('v',b-.18 if s else a+.18,5.3,.75))
for a,b,s in((27.02,29.65,1),(29.65,32.28,0)): door(*u,a,b,4.72,7.98,('v',b-.18 if s else a+.18,5.3,.75))
for a,b in((18.32,20.6),(20.6,22.78),(26.82,28.6),(28.6,32.28)):
    for c,d in((2.2,2.88),(1.25,2.2),(.3,1.25)): door(*f,a,b,c,d,('h',(a+b)/2,(c+d)/2+.12,.9),True)
rect(*f,18.3,32.3,0,.3,.006,BK)
for a,b,s in((11.52,13.33,1),(13.33,15.18,0)): door(*wv,a,b,.3,7.98,('v',b-.18 if s else a+.18,4,1.6))
door(*wv,15.22,18.18,.3,2.3,('h',16.7,1.9,1.2),True); door(*wv,15.22,18.18,7.1,7.98)
wo=((32.2,0,0),Y_,Z,(-1,0,0)); rect(*wo,15.5,17.9,2.4,7,.012,SS); rect(*wo,15.6,17.8,6.4,6.9,.02,BK); rect(*wo,16.3,17.1,6.52,6.78,.03,BLU)
for c,d in((2.6,4.35),(4.5,6.25)): rect(*wo,15.65,17.75,c,d,.02,BK); tube([(32.02,15.8,d-.2),(32.02,17.6,d-.2)],.035,SS)
# range
rg=((0,19.1,0),X,Z,(0,-1,0)); box(22.82,26.78,19.1,21.4,3.05,3.1,SS); box(22.95,26.65,19.45,21.3,3.1,3.115,BK); rect(*rg,22.82,26.78,.1,3.05,.01,SS)
for i in range(7): lathe(23.2+i*.53+(.0),0,[(.001,0)],SS,n=4) if 0 else tube([(23.2+i*.53,19.09,2.72),(23.2+i*.53,18.95,2.72)],.085,BK if i==3 else NK,12)
rect(*rg,22.95,25.4,.35,2.3,.02,SP); rect(*rg,23.3,25.05,.75,1.9,.03,BK); rect(*rg,25.55,26.65,.35,2.3,.02,SP); tube([(23.1,18.9,2.42),(25.3,18.9,2.42)],.035,SS); tube([(25.65,18.9,2.42),(26.55,18.9,2.42)],.035,SS)
for i in range(3):
    a=23+i*1.22; [box(a+j*.2,a+j*.2+.035,19.5,21.25,3.17,3.21,BK) for j in range(7)]; [box(a,a+1.2,19.5+j*.43,19.535+j*.43,3.15,3.2,SP) for j in range(5)]; [lathe(a+.6,yy,[(.24,3.115),(.24,3.15),(.12,3.16)],SS,n=16) for yy in(19.95,20.85)]
# stone
box(18.3,32.3,21.38,21.5,3.02,5.65,T); veins((18.3,21.375,3.02),X,Z,(0,-1,0),14,2.6,34,3,lambda x,z:True)
veins((18.8,12,3.055),X,Y_,Z,10.1,4,34,5,lambda x,y:not(3.9<x<6.7 and 2.1<y<3.6)); veins((18.3,19.3,3.025),X,Y_,Z,4.5,2,8,8); veins((26.8,19.3,3.025),X,Y_,Z,5.5,2,8,9)
box(28.75,28.9,12,16,0,2.9,T); box(18.8,18.95,12,16,0,2.9,T); veins((28.905,12,0),Y_,Z,X,4,2.9,14,11); veins((18.795,12,0),Y_,Z,(-1,0,0),4,2.9,14,12)
isl=((0,13.1,0),X,Z,(0,-1,0)); [rect(*isl,18.95+i*1.96,18.97+i*1.96,0,2.9,.01,OD) for i in range(1,5)]
isb=((0,15.9,0),X,Z,Y_); [door(*isb,a,a+1.95,.3,2.88,('h',a+.97,2.6,.8),True) for a in(18.97,20.92,25.0,26.8)]
box(22.95,25.25,14.25,15.45,3.052,3.062,SS); box(23.02,25.18,14.32,15.38,3.062,3.066,BK); box(23.12,25.08,14.42,15.28,3.066,3.07,SP); lathe(24.1,14.85,[(.09,3.07),(.09,3.075)],NK,n=14)
tube([(24.1,14.08,3.05),(24.1,14.08,3.13)],.09,NK,14); tube([(24.1,14.08,3.05),(24.1,14.08,4.25)]+[(24.1,14.08+.3*(1-math.cos(a)),4.25+.3*math.sin(a)) for a in[i*math.pi/10 for i in range(1,11)]]+[(24.1,14.68,3.95)],.045,NK,12); tube([(24.14,14.08,3.3),(24.42,14.08,3.42)],.025,NK)
bowl(21.9,14.4,3.05,.42); [pillow((21.75+.2*i,14.35+.12*(i%2),3.3),.24,.24,.24,mat('lemon',(.75,.52,.08)) if i==0 else bpy.data.materials['lemon'],e=2,n=8) for i in range(3)]
box(19.3,21.2,20.9,21.35,3.02,3.06,C); [lathe(19.6+i*.42,21.0,[(.13,3.06),(.14,3.6),(.09,3.75),(.06,3.95)],(CR,GN,WH)[i],n=16) for i in range(3)]; box(27.4,28.6,21.05,21.12,3.02,4.6,CP); box(28.0,29,21.15,21.2,3.02,4.2,OD); lathe(30.4,20.7,[(.24,3.02),(.27,3.55),(.2,3.6)],WH,n=18); [tube([(30.4+.05*i,20.7,3.5),(30.3+.1*i,20.62+.05*(i%2),4.25)],.018,C if i else NK,6) for i in range(4)]
for x in(20.9,31.2): rect((0,21.375,0),X,Z,(0,-1,0),x,x+.25,3.75,4.15,.012,WH); rect((0,21.375,0),X,Z,(0,-1,0),x+.08,x+.17,3.83,4.07,.018,VN)
# stools
for x in(20.2,22.7,25.2,27.6):
    pillow((x,11.95,2.28),1.5,1.4,.42,BC,e=6); pillow((x,11.28,2.95),1.45,1.35,.34,BC,(86,0,0),e=6)
    for a,b in(((x-.6,11.3),(x+.6,11.3)),((x-.6,12.38),(x+.6,12.38)),((x-.56,11.3),(x-.56,12.38)),((x+.55,11.3),(x+.55,12.38))): tube([(*a,.75),(*b,.75)],.03,K,6)
# ceiling lights
for x,y in((3.5,4),(3.5,11),(11,4),(11,11),(18,10),(20,17.6),(24.8,17.6),(29.6,17.6),(30,10),(35.5,9.3),(39.2,5.8),(39,16),(42.5,16)): mesh([(x+.24*math.cos(-j*math.pi/12),y+.24*math.sin(-j*math.pi/12),H-.012) for j in range(24)],[tuple(range(24))],LT); lathe(x,y,[(.29,H-.008),(.29,H)],WH,n=24)
for x,y in((18.5,9),(24,9),(30,9),(1.6,18.5),(6.5,18.5),(3.5,22)): mesh([(x+.24*math.cos(-j*math.pi/12),y+.24*math.sin(-j*math.pi/12),U1-.012) for j in range(24)],[tuple(range(24))],LT)
# main floor trim
for x0,x1,y0,y1 in((.5,21.4,.5,.56),(.5,.56,.5,2.8),(.5,.56,12.8,15.2),(12.9,14.8,15.1,15.2),(.5,2.8,15.13,15.2),(36.7,41.7,.0,.01),(41.64,41.7,8,11.1),(41.64,41.7,2.3,3),(21.34,21.4,.5,7.2),(34.8,44.7,21.44,21.5)): box(x0,x1,y0,y1,0,.45,ST2)
for a,b,c,d in((2.45,2.8,0,8.35),(12.8,13.15,0,8.35),(2.8,12.8,8,8.35)): box(.5,.55,a,b,c,d,ST2)
tube([(.45,7.6,3),(.45,7.6,4.2)],.04,K); tube([(.45,8.0,3),(.45,8.0,4.2)],.04,K)
for y,z in((9.6,4.1),(2.6,4.1)): rect((41.7,0,0),Y_,Z,(-1,0,0),y,y+.28,z,z+.42,.02,WH)
# sofa
box(5,12,1.2,4.55,.35,1.05,LN,.12); box(4.9,12.1,.93,1.6,.35,2.45,LN,.2); box(4.85,5.75,.95,4.7,.3,2.0,LN,.18); box(11.25,12.15,.95,4.7,.3,2.0,LN,.18)
for i in range(2): pillow((7.12+i*2.76,3.15,1.35),2.78,3.0,.72,LN,e=10); pillow((7.12+i*2.76,1.95,2.25),2.7,1.75,.8,LN,(72,0,0),e=7)
pillow((6.25,2.6,2.2),1.5,1.5,.55,LN2,(62,0,24),e=4); pillow((10.75,2.55,2.2),1.5,1.5,.55,LN2,(62,0,-20),e=4); pillow((10.0,2.75,2.05),1.3,1.0,.45,TP,(60,0,-8),e=4)
[box(x,x+.12,y,y+.12,0,.35,K) for x in(5.1,11.8) for y in(1.1,4.4)]
for x,m in((1.0,0),): pass
def rug(x0,x1,y0,y1,z,m=BC,p=.17): box(x0,x1,y0,y1,z,z+.03,m); grid((x0+.05,y0+.05,z+.035),X,Y_,Z,x1-x0-.1,y1-y0-.1,.5,p,.02,.035,m,.07,.4)
rug(4,13,3.4,12,.04)
box(7,10,6.6,8.8,1,1.25,C,.05); box(7.4,9.6,7,8.4,.06,1,C); book(7.5,7.3,1.25,1.05,.8,.1,SP); book(7.55,7.36,1.35,.95,.7,.09,TP); bowl(9.2,7.9,1.25,.33); box(7.0,7.35,6.7,7,1.25,1.27,WH)
# bench + fireplace
fb=((0,13.7,0),X,Z,(0,-1,0)); [door(*fb,a,b,.35,1.75,None,True) for a,b in((5.82,7.58),(12.92,14.78))]; box(5.75,7.6,13.62,15.2,1.8,1.95,C); box(12.9,14.8,13.62,15.2,1.8,1.95,C)
ff=((0,13.35,0),X,Z,(0,-1,0)); rect(*ff,8.35,12.15,2.15,3.36,.01,BK); rect(*ff,8.42,12.08,2.2,3.3,.015,SP)
q=random.Random(4)
for i in range(26):
    x=8.75+i*.12; h=q.uniform(.18,.6); mesh([(x-.07,13.32,2.4),(x+.07,13.32,2.4),(x+.03,13.32,2.4+h*.6),(x+q.uniform(-.04,.04),13.32,2.4+h),(x-.05,13.32,2.4+h*.5)],[(0,1,2,3,4)],FI if i%3 else LT)
[lathe(8.6+i*.17,13.3,[(.05,2.24),(.08,2.3),(.03,2.38)],TP if i%2 else BK,n=7) for i in range(21)]
book(13.2,14,1.95,1,.75,.12,TP); lathe(14.2,14.5,[(.16,1.95),(.26,2.3),(.1,2.7),(.13,2.8)],CR,n=20)
# olive tree
lathe(1.65,13.35,[(.38,.03),(.5,.4),(.55,.95),(.55,1.2),(.48,1.2),(.46,1.1)],WH,n=28); lathe(1.65,13.35,[(.46,1.08),(.46,1.1)],BA,n=20)
q=random.Random(11); lv=[];lf=[]; lt=[]
def limb(p,d,l,r,k):
    e=p+d*l; tube([p,(p+e)/2+V3((q.uniform(-.04,.04),q.uniform(-.04,.04),0)),e],[r,r*.85,r*.7],BA,6)
    if k: [limb(e,(d+V3((q.uniform(-.75,.75),q.uniform(-.75,.75),q.uniform(-.15,.45)))).normalized(),l*.72,r*.62,k-1) for _ in range(3)]
    if k<2:
        for _ in range(9):
            c=p+(e-p)*q.random(); a=V3((q.uniform(-1,1),q.uniform(-1,1),q.uniform(-.3,1))).normalized(); s=a.cross(V3((q.uniform(-1,1),q.uniform(-1,1),q.uniform(-1,1)))).normalized()*.035; i=len(lv); lv.extend([c,c+a*.12+s,c+a*.27,c+a*.12-s]); lf.append((i,i+1,i+2,i+3)); lt.append(q.uniform(.7,1.35))
limb(V3((1.65,13.35,1.1)),V3((0,-.03,1)),1.5,.06,3); mesh(lv,lf,L,lt)
# dining
box(15.4,19.6,2.2,7,2.4,2.55,C,.04); lathe(17.5,4.6,[(.95,.04),(.95,.12),(.4,.2),(.35,2.4)],C,n=28)
for x in(15.0,20.0):
    for y in(3.4,5.8):
        s=1 if x<17 else -1; pillow((x,y,1.55),1.35,1.35,.32,BC,e=6); pillow((x-s*.6,y,2.35),1.25,1.35,.22,BC,(0,84,0),e=6); [tube([(x+a,y+b,1.45),(x+a*1.15,y+b*1.15,0)],.035,C,6) for a in(-.5,.5) for b in(-.5,.5)]
lathe(17.5,4.6,[(.2,2.55),(.3,2.85),(.12,3.2),(.15,3.3)],CR,n=20); q=random.Random(3)
for i in range(7): tube([(17.5,4.6,3.2),(17.5+q.uniform(-.3,.3),4.6+q.uniform(-.3,.3),3.8),(17.5+q.uniform(-.7,.7),4.6+q.uniform(-.7,.7),4.5)],.012,BA,5)
[lathe(17.5+a,4.6+b,[(.42,2.55),(.46,2.59),(.3,2.575)],WH,n=24) for a in(-1.4,1.4) for b in(-1.2,1.2)]
# closets + entry
hc=((0,6.95,0),X,Z,Y_); [door(*hc,a,b,.3,8,('v',p,4,1.3),False) for a,b,p in((25.72,29,28.8),(29,32.28,29.2))]
ec=((0,2.3,0),X,Z,Y_); [door(*ec,a,b,.3,8.45,('v',p,4,1.3),False) for a,b,p in((36.62,39.15,38.95),(39.15,41.68,39.35))]
rug(37,40.6,3.6,8.6,.04,TP); box(43.2,45.4,3.9,7.2,-.02,.03,SP)
# office
box(39.4,41.2,17.6,17.7,3,4.1,BK); box(40.2,40.4,17.6,17.75,2.5,3.1,K); box(39.6,41,16.6,17,2.5,2.54,WH); book(37.3,16.5,2.5,.9,.7,.12,TP); lamp(41.6,17.5,2.5,.8); [box(35.5,43.8,20.5,21.5,z,z+.1,C) for z in(3.4,5,6.6)]
q=random.Random(5)
for z in(3.5,5.1,6.7):
    x=35.7
    while x<43.4:
        if q.random()<.75: w_=q.uniform(.08,.17); h_=q.uniform(.75,1.15); box(x,x+w_,20.7,21.4,z,z+h_,q.choice([TP,SP,WH,GN,BLU,CR,BR0])); x+=w_+.01
        else: lathe(x+.35,20.95,[(.16,z),(.25,z+.3),(.12,z+.6)],q.choice([CR,WH]),n=16); x+=.8
# art
def shapes(ax,p,a,b,c,d,s):
    U=X if ax=='y' else Y_; N=(0,s,0) if ax=='y' else (s,0,0); o=(0,p,0) if ax=='y' else (p,0,0); P,Q=plane(o,U,Z,N)
    va=int(a*10)%4
    for i,(cu,cv,r,m) in enumerate((((.42,.62,.27,CR),(.6,.4,.24,TP),(.38,.3,.13,SP)),((.55,.36,.3,BR0),(.42,.66,.2,CR),(.68,.72,.1,SP)),((.5,.7,.24,GN),(.5,.42,.28,CR),(.5,.22,.16,TP)),((.36,.4,.22,SP),(.62,.5,.26,TP),(.5,.74,.15,BR0)))[va]):
        pts=[P(a+(b-a)*cu+r*(b-a)*math.cos(t*math.pi/16)*(1+.12*math.sin(3*t*math.pi/16)),c+(d-c)*cv+r*(b-a)*math.sin(t*math.pi/16),.012+i*.006) for t in range(32)]; mesh(pts,[tuple(range(32)) if Q(0)[1]==1 else tuple(range(31,-1,-1))],m)
shapes('y',10.75-.104,14.6,17.2,14.3,18,-1); shapes('x',21.94+.104,1.4,3.8,12.6,16.2,1)
art('y',15.2,.9,3.9,14.2,17.8,-.08); shapes('y',15.2-.104,.9,3.9,14.2,17.8,-1)
# bedrooms
def bz(x0,x1,y0,y1,z0,z1,m,b=0): return box(x0,x1,y0,y1,U0+z0,U0+z1,m,b)
def ns(x0,x1,y0,y1,ax,s):  # nightstand drawers
    o,U,N={'y':((0,y1 if s>0 else y0,U0),X,(0,s,0)),'x':((x1 if s>0 else x0,0,U0),Y_,(s,0,0))}[ax]; a,b=(x0,x1) if ax=='y' else (y0,y1)
    for c,d in((.15,.95),(.98,1.75)): door(o,U,Z,N,a+.05,b-.05,c,d,('h',(a+b)/2,(c+d)/2+.1,.4),True)
def folds(ax,x0,x1,y0,y1,z,m,n):   # soft ridges across a throw or duvet
    q=random.Random(n)
    for i in range(n):
        a=(i+.5)/n+q.uniform(-.2,.2)/n
        tube([(x0+(x1-x0)*a+q.uniform(-.05,.05),y0+(y1-y0)*t/5,z+.012*(t%2)) for t in range(6)] if ax=='y' else [(x0+(x1-x0)*t/5,y0+(y1-y0)*a+q.uniform(-.05,.05),z+.012*(t%2)) for t in range(6)],.035,m,6)
rug(-2.4,8.2,4.5,13,U0+.04)
folds('x',1.7,6.9,2.7,3.3,U0+1.985,W,2); folds('x',1.6,7,3.7,5.0,U0+2.09,W,3); bz(1.42,7.18,5.2,6.9,1.35,2.19,TP,.1); folds('x',1.5,7.1,5.3,6.8,U0+2.18,TP,6)
for x in(3.0,5.6): pillow((x,1.35,U0+2.75),2.4,1.7,.75,WH,(58,0,0)); pillow((x,1.85,U0+2.6),2.2,1.5,.65,LN,(54,0,0))
pillow((4.3,2.4,U0+2.42),2.0,1.0,.55,TP,(50,0,0))
ns(-.9,.8,.5,1.9,'y',1); ns(7.5,9.2,.5,1.9,'y',1); lamp(0,1.1,U0+1.8,1.1); lamp(8.3,1.1,U0+1.8,1.1); book(-.8,1.2,U0+1.8,.6,.45,.1,SP); bowl(8.9,1.5,U0+1.8,.18)
bz(-2.3,.3,12,14.7,.12,1.35,BC,.3); bz(-2.3,.3,13.9,14.8,.9,2.9,BC,.35)
bz(-2.2,-1.9,.6,.9,0,.01,W)
# ensuite: tub, filler, towel, vanity, wall taps, mirror
z=U0
lathe(1.45,18.65,[(.74,z+.04),(.86,z+.12),(.95,z+.7),(1.0,z+1.4),(1.04,z+1.88),(1.0,z+1.95),(.93,z+1.93),(.86,z+1.5),(.78,z+.8),(.55,z+.45),(.02,z+.42)],WH,1.25,2.5,48)
lathe(1.45,18.65,[(.05,z+.43),(.05,z+.44)],NK,n=12); bz(2.3,2.86,18.9,19.75,1.0,2.02,BC,.05); bz(2.0,2.5,18.9,19.75,1.93,2.03,BC,.04)
tube([(2.5,21.35,z),(2.5,21.35,z+3.1)]+[(2.5-.18*(1-math.cos(a)),21.35-.28*(1-math.cos(a)),z+3.1+.3*math.sin(a)) for a in[i*math.pi/8 for i in range(1,9)]]+[(2.14,20.79,z+2.9)],.05,NK,12); lathe(2.5,21.35,[(.2,z+.03),(.2,z+.08)],NK,n=18); tube([(2.5,21.35,z+2.5),(2.8,21.35,z+2.5)],.03,NK); tube([(2.62,21.3,z+1.2),(2.62,21.3,z+2.4)],.035,NK)
vf=((0,21,U0),X,Z,(0,-1,0))
for a,b,c,d in((2.67,3.95,1.02,2.58),(3.95,5.25,1.02,2.58),(5.25,7.75,1.02,1.8),(5.25,7.75,1.8,2.58),(7.75,9.05,1.02,2.58),(9.05,10.38,1.02,2.58)): door(*vf,a,b,c,d,None,True)
veins((2.65,20.9,U0+2.805),X,Y_,Z,7.75,2.3,26,21,lambda x,y:not((1.1<x<3 or 4.9<x<6.8) and .6<y<2)); veins((2.65,20.895,U0+2.6),X,Z,(0,-1,0),7.75,.2,5,22); bz(2.65,10.4,23.18,23.3,2.8,3.15,T)
for x in(4.7,8.5):
    lathe(x,22.15,[(1,U0+2.805),(1,U0+2.815)],VN,.86,.62,36); lathe(x,22.15,[(1,U0+2.815),(1,U0+2.82)],WH,.82,.58,36); lathe(x,22.2,[(1,U0+2.82),(1,U0+2.822)],mat('basin',(.70,.70,.69)) if x<5 else bpy.data.materials['basin'],.6,.4,36); lathe(x,22.2,[(.06,U0+2.822),(.06,U0+2.83)],NK,n=12)
    tube([(x,23.2,z+3.45),(x,22.75,z+3.45),(x,22.5,z+3.42),(x,22.42,z+3.32)],.045,NK,10); lathe(x+.35,23.12,[(.001,z+3.45)],NK,n=4) if 0 else tube([(x+.38,23.2,z+3.45),(x+.38,23.0,z+3.45)],.09,NK,14); tube([(x+.38,23.02,z+3.45),(x+.38,23.02,z+3.72)],.022,NK)
mr=((0,23.21,U0),X,Z,(0,-1,0)); rect(*mr,2.65,10.35,3.55,7.45,.0,NK); rect(*mr,2.7,10.3,3.6,7.4,.01,MI); P,Q=plane(*mr); [mesh([P(a,3.6,.015),P(a+w_,3.6,.015),P(a+w_+1.6,7.4,.015),P(a+1.6,7.4,.015)],[Q(0)],mat('sheen%d'%a,(.63,.67,.68))) for a,w_ in((3.4,1.1),(5.1,.35),(7,1))]
lathe(6.6,22.3,[(.14,z+2.81),(.15,z+3.3),(.06,z+3.4),(.05,z+3.55)],CR,n=16); lathe(6.95,22.4,[(.12,z+2.81),(.12,z+3.15)],WH,n=16); bz(6.1,6.45,21.9,22.6,2.81,2.95,BC,.03); [bz(3.2+i*2.6,4.4+i*2.6,21.3,22.6,.0,.01,W) for i in(0,)]
box(12.83,12.92,14.7,21.6,U0+7.2,U0+7.28,K); tube([(15.7,18.3,U0+7),(14.6,18.3,U0+7)],.04,NK); lathe(14.6,18.3,[(.4,U0+6.92),(.4,U0+6.98)],NK,n=20)
# front bedroom
rug(38.4,45.8,13.2,19,U0+.04); bz(39.5,44.6,21.05,21.5,0,3.75,CR,.12); [bz(39.6,44.5,20.98,21.03,.8+i*.0,.81,CR) for i in(0,)]
folds('x',39.7,44.4,17.8,18.9,U0+1.985,W,3); folds('x',39.6,44.5,14.75,15.85,U0+2.17,BR0,5)
for x in(40.8,43.3): pillow((x,20.35,U0+2.65),2.3,1.6,.7,WH,(-50,0,0)); pillow((x,19.8,U0+2.45),2.1,1.3,.6,LN,(-42,0,0))
ns(37.8,39.2,20.2,21.5,'y',-1); ns(44.9,46.3,20.2,21.5,'y',-1); lamp(38.5,20.9,U0+1.8); lamp(45.6,20.9,U0+1.8); book(44.95,20.3,U0+1.8,.5,.4,.08,BLU)
box(45.0,46.0,12.9,14.1,U0+2.5,U0+2.54,SS); mesh([(46.0,12.9,U0+2.54),(46.0,14.1,U0+2.54),(46.35,14.1,U0+3.35),(46.35,12.9,U0+3.35)],[(0,1,2,3)],BK); lathe(46.5,11.9,[(.12,U0+2.5),(.14,U0+2.9)],CR,n=16); [tube([(46.5,11.9,U0+2.8),(46.45+i*.05,11.85+i*.04,U0+3.3)],.015,(K,NK,C)[i],5) for i in range(3)]; bz(44.92,44.98,12.3,14.6,2.0,2.33,CP)
# second bedroom
rug(18,25,12.4,20.4,U0+.04); folds('y',18.0,19.2,13.7,18.3,U0+1.985,W,3); bz(20.0,21.9,13.36,18.64,1.4,2.2,GN,.1); folds('y',20.1,21.8,13.5,18.5,U0+2.19,GN,6)
for y in(14.8,17.2): pillow((17.35,y,U0+2.7),1.6,2.3,.7,WH,(0,52,0)); pillow((17.85,y,U0+2.5),1.3,2.1,.6,LN,(0,44,0))
ns(16.2,17.6,19,20.6,'x',1); lamp(16.8,19.8,U0+1.8); bz(16.2,17.6,11.6,12.9,0,1.8,C); ns(16.2,17.6,11.6,12.9,'x',1); lamp(16.8,12.25,U0+1.8)
for x,y in((21.6,8.4),(32.0,8.9)): pass
# outside: brick, siding, snow, yard
def exdet(Y,paul):
    s=1 if Y(1)>Y(0) else -1; U=(0,s,0)
    def kb(y,zz): zz-=2.3; return zz<11.55+6.4/5.5*min(y,11-y) and not(1.98<y<9.02 and (zz<8.7 or (y-5.5)**2+(zz-8.7)**2<4.15**2))
    grid((47.54,Y(0),-2.3),U,Z,X,11,20.3,.74,.27,.035,.035,BB,.22,.5,kb)
    v=[];f=[];t=[]; q=random.Random(2); P,Q=plane((47.55,Y(0),0),U,Z,X)
    for i in range(34):
        a0,a1=(i+.06)*math.pi/34,(i+.94)*math.pi/34; f.append(Q(len(v))[::-1]); t.append(q.uniform(.78,1.2)); v+=[P(5.5-r*math.cos(a),8.7+r*math.sin(a)) for r,a in((3.52,a0),(3.52,a1),(4.15,a1),(4.15,a0))]
    mesh(v,f,BB,t)
    for y,n in((0,-1),(11,1),(2,1),(9,-1)): grid((46.02,Y(y)+s*n*.03,-2.3),X,Z,(0,s*n,0),1.48,10.9,.74,.27,.035,.035,BB,.22,.5)
    grid((45.38,Y(11),-2.3),U,Z,X,11,3.75,.74,.27,.035,.035,BB,.22,.5,lambda y,zz:not(2<y<6.2 and 1.7<zz<3.3))
    p_,r_=sorted((Y(13.1),Y(17.1))); box(45.35,45.4,p_,r_,-.55,.95,K); box(45.36,45.42,p_+.15,r_-.15,-.4,.8,GL)
    grid((42.33,Y(0),10.4),U,Z,X,11,9.9,.5,9.9,.09,0,SP,.10,0,None,True)
    grid((45.33,Y(11),1.65),U,Z,X,11,8.35,.5,.5,.09,0,SP,.10,0,lambda y,zz:not(1.75<y<9.35 and zz<6.5),True)
    if paul: grid((47.53,Y(11),10),U,Z,X,11,18.6,.5,.5,.09,0,SP,.10,0,lambda y,zz:zz<10.2+8.2/5.5*min(y,11-y) and not(1.75<y<9.35 and 2.65<zz<9.4) and not(4.9<y<6.1 and 11<zz<16.4),True)
    for y,x in((1.0,53),(9.8,53),(1.0,62),(9.8,62)): a=Y(y); box(x,x+.5,a-.25,a+.25,-2.3,-.2,BK); box(x-.02,x+.52,a-.27,a+.27,-.75,-.3,GL); box(x-.03,x+.53,a-.28,a+.28,-.2,-.12,BK)
    q=random.Random(9)
    for i in range(6): r=q.uniform(.7,1.2); pillow((48.6+q.uniform(0,1.8),Y(12.6+i*1.7),-2.0),r*2,r*2,r*1.7,LW if i%2 else LF,e=2,n=9);  
    for i in range(24): a=Y(q.uniform(12,21)); x=q.uniform(47.5,51); tube([(x,a,-2.3),(x+q.uniform(-.4,.4),a+q.uniform(-.4,.4),q.uniform(-1.3,-.6))],.035,LW,4)
    m0,m1=sorted((Y(11.4),Y(21.8))); box(45.4,51.4,m0,m1,-2.3,-2.22,MU)
    for i in range(26): a=Y(q.uniform(12,21.4)); x=q.uniform(49.2,51.2); lathe(x,a,[(.03,-1.9),(.2,-1.75),(.2,-1.6),(.03,-1.5)],FL,n=6)
    for a,b in((42.3,42.36),): pass
    e0,e1=sorted((Y(0),Y(11))); [box(47.5+i*1.1,48.62+i*1.1,min(Y(8.4),Y(9)),max(Y(8.4),Y(9)),-.55-i*.45,-.545-i*.45,CN) for i in range(4)]
    box(45.02,45.38,Y(5.5)-.18,Y(5.5)+.18,10,10.05,K); [box(45.05+a,45.09+a,Y(5.5)-.17+b,Y(5.5)-.13+b,8.55,10,K) for a in(-.02,.26) for b in(0,.3)]
exdet(lambda y:y,False); exdet(lambda y:52-y,True)
def spruce(x,y,r,h,seed):
    q=random.Random(seed); tube([(x,y,-2.3),(x,y,h*.5)],.35,BA,7); n=18
    for k in range(9):
        z0=-1+(h)*(k/9.4); R_=r*(1-k/9.6)*1.05; z1=z0+(h+1)*.2; v=[(x+R_*(1 if j%2 else .74)*q.uniform(.9,1.1)*math.cos(j*2*math.pi/n),y+R_*(1 if j%2 else .74)*q.uniform(.9,1.1)*math.sin(j*2*math.pi/n),z0-(.35 if j%2 else 0)) for j in range(n)]+[(x,y,z1)]
        mesh(v,[(i,(i+1)%n,n) for i in range(n)],TR,[q.uniform(.7,1.25) for _ in range(n)]); v2=[(x+(a-x)*.62,y+(b-y)*.62,c+(z1-c)*.38+.12) for a,b,c in v[:-1]]+[(x,y,z1+.1)]; mesh(v2,[(i,(i+1)%n,n) for i in range(0,n,2)],LF)
def bare(x,y,h,seed,z=-2.3):
    q=random.Random(seed); v=[];f=[]; lv=[];lf=[];lt=[]
    def br(p,d,l,r,k):
        e=p+d*l; a=d.cross(V3((.3,.9,.1))).normalized(); b=d.cross(a); i=len(v)
        v.extend([p+a*r,p+b*r,p-a*r,p-b*r,e+a*r*.65,e+b*r*.65,e-a*r*.65,e-b*r*.65]); f.extend([(i+j,i+(j+1)%4,i+4+(j+1)%4,i+4+j) for j in range(4)])
        if k<=1:
            for _ in range(5 if k else 9):
                c=e+V3((q.gauss(0,1),q.gauss(0,1),q.gauss(0,.9)))*h*.030; w1=V3((q.gauss(0,1),q.gauss(0,1),q.gauss(0,1))).normalized()*h*.021; w2=w1.cross(V3((q.gauss(0,1),q.gauss(0,1),q.gauss(0,1)))).normalized()*h*.021; i=len(lv); lv.extend([c-w1,c-w2,c+w1,c+w2]); lf.append((i,i+1,i+2,i+3)); lt.append(q.uniform(.65,1.35))
        if k: [br(e,(d+V3((q.uniform(-.7,.7),q.uniform(-.7,.7),q.uniform(-.1,.5)))).normalized(),l*q.uniform(.6,.82),r*.6,k-1) for _ in range(3)]
    br(V3((x,y,z)),V3((0,0,1)),h*.3,h*.018,5); mesh(v,f,BA); mesh(lv,lf,LF,lt)
for i,(x,y,r,h) in enumerate(((2,-15,4.5,22),(12,70,6,30),(-50,20,5,24),(-52,-8,4.5,21),(-47,41,5,26),(-47,-22,5,24))): spruce(x,y,r,h,i)
for i,(x,y,h) in enumerate(((58,-13,30),(60,66,32),(-38,9,26),(-44,26,30),(-40,-14,28),(-14,-13,26),(22,80,34))): bare(x,y,h,i)
# back lane: fence, garage-side houses with roofs and windows
grid((-34,-60,-2.3),Y_,Z,X,140,5.4,.5,5.4,.05,0,FE,.14,0,None,True); box(-34.3,-34.05,-60,80,-2.3,3.1,OD); box(-34.4,-33.9,-60,80,3.1,3.28,OD)
for y0,m in((-34,CR),(17,TP),(46,CR)):
    box(-78,-56,y0,y0+20,-2.3,8,m); poly([(-55,y0-1.5,8),(-55,y0+21.5,8),(-55,y0+10,15.5),(-79,y0-1.5,8),(-79,y0+21.5,8),(-79,y0+10,15.5)],[(0,1,2),(3,5,4),(0,2,5,3),(1,4,5,2)],RS)
    for a in(4,12.5): box(-56,-55.9,y0+a-.2,y0+a+4.2,2.3,6.7,WH); box(-55.95,-55.85,y0+a,y0+a+4,2.5,6.5,SP); box(-55.9,-55.8,y0+a+1.95,y0+a+2.05,2.5,6.5,WH)
for a in(-2.2,5.5): box(-55,-54.9,a-.2,a+4.2,1.8,6.2,WH); box(-54.95,-54.85,a,a+4,2,6,SP); box(-54.9,-54.8,a+1.95,a+2.05,2,6,WH)
box(-10,-.1,.2,19.1,-.05,.04,CN)
# across the street and the valley view
q=random.Random(6)
for i in range(70): x,y=q.uniform(150,320),q.uniform(-260,280); r=q.uniform(4,16); mesh([(x+r*math.cos(j*.628)*1.8,y+r*2.2*math.sin(j*.628),-24.85) for j in range(10)],[tuple(range(10))],LW)
for i in range(46): x,y=q.uniform(190,320),q.uniform(-260,280); h_=q.uniform(8,16); n=8; mesh([(x+h_*.2*math.cos(j*2*math.pi/n),y+h_*.2*math.sin(j*2*math.pi/n),-25) for j in range(n)]+[(x,y,-25+h_)],[(j,(j+1)%n,n) for j in range(n)],TR)
for y in range(-600,600,24): box(345,346,y,y+12,-24.3,-24.2,WH)
for i in range(26): y=q.uniform(-420,420); x=q.choice([334,340,350,356]); box(x,x+6,y,y+15,-24.2,-19.5,q.choice([SP,WH,BLU,BR0,SS]))
box(300,400,38,62,-10,-7,CO); [box(x,x+4,40,60,-25,-10,CO) for x in(320,346,372)]
for i in range(60): y=q.uniform(-900,900); x=q.uniform(520,900); box(x,x+30,y,y+q.uniform(20,50),-25,-25+q.uniform(8,20),q.choice([CR,TP,WH,SP]))

box(4,44,-36,-21,-2.3,8.5,CR); poly([(3,-20,8.5),(45,-20,8.5),(45,-28.5,15),(3,-28.5,15),(3,-37,8.5),(45,-37,8.5)],[(0,1,2,3),(3,2,5,4),(0,3,4),(1,5,2)],RS)
for a in(12,22,33): box(a-.2,a+4.2,-21,-20.9,2.3,6.7,WH); box(a,a+4,-20.95,-20.85,2.5,6.5,SP); box(a+1.95,a+2.05,-20.9,-20.8,2.5,6.5,WH)
grid((-34,-19,-2.3),X,Z,Y_,70,5.4,.5,5.4,.05,0,FE,.14,0,None,True); box(-34,36,-19.2,-19.02,-2.3,3.1,OD)

# second bedroom curtains: sheer across the glass, heavier drapes each side
def drape(x0,x1,y,z0,z1,m,wave,amp,seed):
    q=random.Random(seed); n=int((x1-x0)/wave*10); v=[]
    for i in range(n+1):
        x=x0+(x1-x0)*i/n; d=amp*math.sin(i/10*2*math.pi)+amp*.3*math.sin(i/10*2.3+seed)
        v+=[(x,y+d*.8,z1),(x,y+d,(z0+z1)/2),(x,y+d*1.15,z0)]
    f=[(i*3+j,i*3+j+1,i*3+j+4,i*3+j+3) for i in range(n) for j in(0,1)]
    t=[1+.16*math.cos((f_[0]//3+.5)/10*2*math.pi) for f_ in f]
    o=mesh(v,f,m,t); p=o.data.polygons[0].normal
    if p.y>0: o.data.flip_normals()
drape(19.2,24.8,21.42,U0+.06,19.72,WH,.3,.05,1); drape(18.5,20.1,21.22,U0+.05,19.75,LN,.34,.1,2); drape(23.9,25.5,21.22,U0+.05,19.75,LN,.34,.1,3)
tube([(18.3,21.25,19.82),(25.7,21.25,19.82)],.045,K,10); [lathe(x,21.25,[(.02,19.72),(.09,19.82),(.02,19.92)],K,n=12) for x in(18.25,25.75)]
def seen(lo,hi):   # frames where the removed picture or the curtains are in view
    from bpy_extras.object_utils import world_to_camera_view as wv; R=[]; pts=[(20.4+2.6*i/6,10.6,14.3+3.7*j/6) for i in range(7) for j in range(7)]+[(18.3+7.4*i/14,21.1,11.4+8.5*j/9) for i in range(15) for j in range(10)]
    bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get()
    for i in range(lo,hi):
        frame(i); bpy.context.view_layer.update(); c=co.location.copy()
        for p in pts:
            p=V3(p); q=wv(S,cam_ob(),p)
            if q.z>0 and -.04<q.x<1.04 and -.04<q.y<1.04:
                d=p-c; h=S.ray_cast(dg,c,d.normalized(),distance=max(d.length-.35,.01))
                if not h[0]: R.append(i); break
    return R
cam_ob=lambda:co
