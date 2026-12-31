# Finish pictures for each stop of the walk: real material scans, laid in perspective from the 3D model, lit with the light already in the film frame.
import cv2,numpy as np,json,sys,os

cv2.setNumThreads(1)
FR={'k':626,'l':802,'t':1562,'u':1800,'m':1978,'b':2190}; r=sys.argv[1]; W,H=1920,1080
I=cv2.imread(f'../cp/r60v/{FR[r]:04d}.jpg').astype('f')/255; lin=lambda x:np.power(np.clip(x,0,None),2.2); un=lambda x:np.power(np.clip(x,0,1),1/2.2)
LI=lin(I); Y=LI@np.float32([.0722,.7152,.2126]); G=np.load(f'geo_{r}.npz'); GP=G['P']; GN=G['N']; yy,xx=np.mgrid[0:H,0:W].astype('f')
def sm(*ns):
    o=np.zeros((H,W),bool)
    for n in ns: o|=np.load(f'sm_{r}_{n}.npy')>0
    return o
def clean(m,k=9,a=400):
    m=m.astype('u1'); e=cv2.getStructuringElement(2,(k,k)); m=cv2.morphologyEx(cv2.morphologyEx(m,cv2.MORPH_CLOSE,e),cv2.MORPH_OPEN,cv2.getStructuringElement(2,(5,5)))
    for inv in(0,1):
        n,l,s,_=cv2.connectedComponentsWithStats(m^inv,connectivity=4); m=np.where(np.isin(l,np.where(s[:,4]<a)[0])&(l>0),m^1,m).astype('u1')
    return m>0
def gf(p,rad=4,eps=1e-4):
    g=(I@np.float32([.114,.587,.299])); b=lambda x:cv2.blur(x,(2*rad+1,)*2); mg,mp=b(g),b(p); a=(b(g*p)-mg*mp)/(b(g*g)-mg*mg+eps); return np.clip(b(a)*g+b(mp-a*mg),0,1)
def soft(m,rad=4):
    m=m.astype('u1'); e=lambda k:cv2.getStructuringElement(2,(k,k)); inn=cv2.erode(m,e(11)).astype('f'); ou=(1-cv2.dilate(m,e(17))).astype('f')
    if inn.sum()<50 or rad<4: inn=cv2.erode(m,e(5)).astype('f'); ou=(1-cv2.dilate(m,e(7))).astype('f')
    g=lambda x,w,s: cv2.GaussianBlur(x*w[...,None],(0,0),s)/np.maximum(cv2.GaussianBlur(w,(0,0),s),1e-5)[...,None]
    F=g(LI,inn+1e-4*m,9); B=g(LI,ou+1e-4*(1-m),7); d=F-B; dd=(d*d).sum(2); a=np.clip(((LI-B)*d).sum(2)/np.maximum(dd,1e-6),0,1); w=dd/(dd+.004); geo=cv2.GaussianBlur(m.astype('f'),(0,0),.9); a=w*a+(1-w)*geo
    a=np.where(inn>.5,1,np.where(ou>.5,0,a)).astype('f'); a=np.minimum(a,cv2.blur(cv2.dilate(m,e(15 if rad>=4 else 7)).astype('f'),(3,3))); soft.F=F; return cv2.GaussianBlur(a,(0,0),.5)
def S_(m,rad=4):
    a=soft(m,rad); put.F=soft.F; return a
def poly(*p):
    z=np.zeros((H*2,W*2),'u1'); cv2.fillPoly(z,[np.int32(np.array(p)*2)],1); return cv2.resize(z,(W,H),interpolation=3)>0
def nb(x,m,s):  # blur that ignores everything outside the surface
    m=m.astype('f'); q=lambda z:cv2.resize(cv2.GaussianBlur(cv2.resize(z,(W//4,H//4),interpolation=3),(0,0),s/4),(W,H),interpolation=1); w=q(m); w=np.maximum(w,1e-4); return q(x*(m if x.ndim==2 else m[...,None]))/(w if x.ndim==2 else w[...,None])
def plane(m,want=None):
    s=m[1::2,1::2]&(G['I']>=0); n=np.round(GN*2)/2; best=None
    for ax in range(3):
        if want is not None and ax!=want: continue
        q=s&(np.abs(GN[...,ax])>.9)
        if q.sum()<200: continue
        c=np.median(GP[...,ax][q]); q&=np.abs(GP[...,ax]-c)<.35
        if best is None or q.sum()>best[0]: best=(q.sum(),ax,q)
    _,ax,q=best; o=[a for a in(0,1,2) if a!=ax]; ys,xs=np.where(q); k=np.random.default_rng(0).choice(len(ys),min(len(ys),4000),False); src=np.float32([xs[k]*2+1,ys[k]*2+1]).T; dst=np.float32([GP[...,o[0]][q][k],GP[...,o[1]][q][k]]).T
    Hm,_=cv2.findHomography(src,dst,cv2.RANSAC,.03); return Hm,ax
TX={}
def tex(name,uv,scale,rot=0,off=(0,0),ss=2):  # scale = feet covered by one copy of the scan
    if name not in TX: TX[name]=lin(cv2.imread(f'tx/{name}.jpg').astype('f')/255)
    t=TX[name]; h,w=t.shape[:2]; X,Yy=np.meshgrid((np.arange(W*ss)+.5)/ss-.5,(np.arange(H*ss)+.5)/ss-.5); d=uv[2,0]*X+uv[2,1]*Yy+uv[2,2]; u=(uv[0,0]*X+uv[0,1]*Yy+uv[0,2])/d+off[0]; v=(uv[1,0]*X+uv[1,1]*Yy+uv[1,2])/d+off[1]
    if rot: u,v=v,u
    u=u/scale*w; v=-v/scale*w; sz=np.hypot(np.gradient(u)[1],np.gradient(v)[1])+np.hypot(np.gradient(u)[0],np.gradient(v)[0]); lv=np.clip(np.log2(np.maximum(sz/1.6,1)),0,4.99); out=np.zeros((H*ss,W*ss,3),'f'); p=t
    for L in range(6):
        a=np.clip(1-np.abs(lv-L),0,1).astype('f')
        if a.max()>0: hh,ww=p.shape[:2]; out+=a[...,None]*cv2.remap(p,np.mod(u/2**L,ww).astype('f'),np.mod(v/2**L,hh).astype('f'),1,borderMode=cv2.BORDER_WRAP)
        p=cv2.resize(p,None,fx=.5,fy=.5,interpolation=3)
    return cv2.resize(out,(W,H),interpolation=3)
OUT={}
def put(k,o,c,a):
    F=getattr(put,'F',None); A=np.clip(a/.45,0,1); full=np.clip(LI+a[...,None]*(np.clip(c,0,1)-(F if F is not None else LI)),0,1); lo,hi=np.minimum(np.clip(c,0,1),LI),np.maximum(np.clip(c,0,1),LI); full=np.clip(full,lo,hi); ed=(a>.001)&(a<.995); C=np.where(ed[...,None],(full-LI*(1-A[...,None]))/np.maximum(A,.02)[...,None],c); C=np.where(ed[...,None],np.clip(C,np.minimum(lo,full),np.maximum(hi,full)),C); OUT[(k,o)]=(un(C).astype('f'),A if F is not None else a)
col=lambda h:lin(np.float32([int(h[i:i+2],16)/255 for i in(5,3,1)]))
def grade(t,mean): m=t.reshape(-1,3).mean(0); return t*(mean/m)
def shade(m,s=26,q=.9):  # light falling on the surface, with its own pattern taken out
    d=max(9,int(s)|1); z=cv2.bilateralFilter(np.where(m,Y,nb(Y,m,30)).astype('f'),0,.10,s/2.2) if 0 else nb(Y,m,s); ref=np.quantile(z[m],q); return z/ref,ref
def light(m): c=nb(LI,m,60); c=c/np.maximum(c@np.float32([.0722,.7152,.2126]),1e-3)[...,None]; w=np.median(c[m],0); return c/w
def paint(k,o,m,a,h,keep=1.,q=.6,gl=.0,s=30):  # flat colour that keeps every shadow and highlight of the photo
    ref=np.quantile(Y[m],q); S=.80*(Y/ref)**keep; put(k,o,np.clip(col(h)*S[...,None]*light(m)+gl*np.maximum(S-1,0)[...,None],0,1),a)
def bars(L,ex=4):
    g=I.mean(2); out=np.zeros((H,W),'f'); core=out.copy()
    for(x0,y0,x1,y1,wd) in L:
        A,B=np.float32((x0,y0)),np.float32((x1,y1)); d=(B-A)/np.hypot(*(B-A)); n=np.float32([-d[1],d[0]])
        for q,t in((wd/2+ex,out),(wd*.32,core)):
            z=np.zeros((H*2,W*2),'u1'); cv2.fillPoly(z,[np.int32(np.float32([A-d*3+n*q,B+d*3+n*q,B+d*3-n*q,A-d*3-n*q])*2)],255); t[:]=np.maximum(t,cv2.resize(z,(W,H),interpolation=3).astype('f')/255)
    a=np.clip((.52-g)/.24,0,1); a=cv2.morphologyEx(a.astype('f'),cv2.MORPH_CLOSE,np.ones((5,5))); put.F=np.broadcast_to(np.float32([.012,.01,.009]),LI.shape); return np.maximum(a*out,np.where(g<.5,core,a*out))
def frames(a,cut=None):
    if cut is not None: a=a*(1-cut)
    m=a>.5; g=Y/np.median(Y[m])
    for o,h,b in((1,'#e9e7e2',.55),(2,'#6b5138',.8)): S=np.clip(.72+.28*np.clip(g,0,3),0,1.5) if o==1 else np.clip(.6+.4*np.clip(g,0,4),0,1.9); put('win',o,col(h)*S[...,None]*(b if o==1 else 1),a)
def metal(k,m,a):
    ref=np.median(Y[m])
    for o,h in((1,'#1b1b1c'),(2,'#7a6248'),(3,'#b49a72')):
        S=Y/ref; c=col(h)*(np.minimum(S,2.6)**({1:.8,2:.75,3:.95}[o]))[...,None]*(1.05 if o>1 else 1)+(.05*np.maximum(S-1.2,0)[...,None] if o==1 else 0); put(k,o,np.clip(c,0,1),a)
def slats(k,o,m,a,uv,pitch=.17):
    w=tex('oak_veneer_01',uv,4,off=(0,0)); w=grade(w,col('#a88c6e')); X,Yy=np.meshgrid((np.arange(W*3)+.5)/3-.5,(np.arange(H*3)+.5)/3-.5); d=uv[2,0]*X+uv[2,1]*Yy+uv[2,2]; f=np.mod((uv[0,0]*X+uv[0,1]*Yy+uv[0,2])/d/pitch,1)
    b=np.where(f<.72,.80+.32*np.sin(np.pi*np.clip(f/.72,0,1))**.5,.10); b=cv2.resize(b.astype('f'),(W,H),interpolation=3); S=nb(Y,m,16); S=S/np.quantile(S[m],.6); put(k,o,w*b[...,None]*S[...,None]*light(m),a)
def walls(k,m,uv=None,pm=None,s=.8):
    a=S_(m)
    for o,h in((1,'#2b3a4a'),(2,'#979c88')): paint(k,o,m,a,h,q=s)
    if uv is not None: slats(k,3,pm,S_(pm),uv)
    return a
def fitline(a,b,y0):
    g=cv2.GaussianBlur(cv2.cvtColor(I,cv2.COLOR_BGR2LAB)[...,2],(0,0),1.2); d=g[2:]-g[:-2]; X=[x for x in range(a,b,4) if not sm('keep')[int(y0)-20:int(y0)+20,max(0,x-14):x+14].any()]; P=np.array([(x,y0-20+1+d[int(y0)-20:int(y0)+20,x].argmax()) for x in X]); z=np.ones(len(P),bool)
    for _ in range(8): c=np.polyfit(P[z,0],P[z,1],1); e=np.abs(P[:,1]-np.polyval(c,P[:,0])); z=e<max(1.5,2*np.median(e))
    print('top line',a,b,c.round(3)); return np.polyval(c,xx)
if r=='k':
    keep=sm('keep'); pp=sm('pulls'); dr=pp&(xx>1330)&(xx<1780)&(yy>670); lb=cv2.cvtColor(I,cv2.COLOR_BGR2LAB)[...,2]; pp&=~dr|((lb<9)&(yy>695)&(yy<722)&(xx>1405)&(xx<1585)); pulls=clean(pp,3,30); mt=clean(sm('metal'),5,100); top=clean(sm('top')&~mt); spl=clean(sm('splash')&(yy>365)&~sm('keep'),9,3000)
    lab=cv2.cvtColor(I,cv2.COLOR_BGR2LAB); wood=((lab[...,2]>9.5)&(yy>105)&(yy<935))|sm('cab'); X0=~top&~spl&~keep&~mt; wood&=X0&~((xx<330)&(xx>70)&(yy<235)&sm('keep')); wood&=~((xx>545)&(xx<1010)&(yy>740)); wood&=(((xx-360)/98)**2+((yy-795)/64)**2>1); wood&=~((yy>608)&(yy<632)&(xx>420)&(xx<640))
    wall=(lab[...,2]<9.5)&(yy<200)&~sm('cab'); wood=clean(wood&~wall,9,1500)&~pulls; TL=np.where(xx<292,fitline(5,280,122),np.where(xx<800,fitline(300,740,131),fitline(1190,1900,118))); wood&=yy>=TL
    a=S_(wood); 
    for o,h,ke in((1,'#26272a',.9),(2,'#48574c',1.),(3,'#e6e2d9',.75)): paint('cab',o,wood,a,h,keep=ke,q=.72,gl=.01)
    st=top|spl; ht,_=plane(top,2); hs,_=plane(spl); as_=S_(spl); Fs=soft.F; at=S_(top); put.F=np.where((as_>at)[...,None],Fs,put.F); S1=nb(Y,top,26); S1/=np.quantile(S1[top],.6); S2=nb(Y,spl,22); S2/=np.quantile(S2[spl],.6)
    for o,t,sc,mean,sp in((1,'Marble016',4.2,'#2c2d30',.035),(2,'Marble014',5,'#e6e0d3',0),(3,'Travertine009',5.5,'#c8b89f',0)):
        A=grade(tex(t,ht,sc,rot=o==3),col(mean))*S1[...,None]; B=grade(tex(t,hs,sc,off=(1.7,.6)),col(mean))*S2[...,None]*.92; 
        if sp: A=A+sp*np.clip(S1,0,1.5)[...,None]**1.5
        d=np.clip(Y/np.maximum(nb(Y,top,5),1e-3),0,1.0)[...,None]; A*=np.where(d<.8,d,1); put('stone',o,np.where((as_>at)[...,None],B,A)*light(st),np.maximum(at,as_))
    mm=pulls|mt; metal('metal',mm,S_(mm,2))
if r=='l':
    lab_=cv2.cvtColor(np.uint8(I*255),cv2.COLOR_BGR2LAB); lab_=cv2.GaussianBlur(lab_,(0,0),1.5)
    box=clean(sm('box'),9,3000); fire=clean(sm('fire')&~box,15,3000); a=S_(fire); hf,ax=plane(fire); print('fire axis',ax); S=nb(Y,fire,14); S/=np.quantile(S[fire],.6)
    A=grade(tex('Marble016',hf,9),col('#36383b')); put('fire',1,(A*.10+col('#34363a')*.9)*S[...,None],a); put('fire',2,grade(tex('red_brick_03',hf,3.3),col('#7c5a4e'))*S[...,None],a); put('fire',3,grade(tex('Travertine009',hf,6),col('#c4b49b'))*S[...,None],a)
    fl=clean(sm('floor')&~clean(cv2.dilate(sm('box').astype('u1'),np.ones((25,25)))>0)&(xx<1435)&(yy>815),11,1500); a=S_(fl); hh,_=plane(fl,2); Yb=cv2.bilateralFilter(Y.astype('f'),0,.09,9); S=np.where(fl,Yb,nb(Yb,fl,20)); S/=np.quantile(S[fl],.7); S=S*.95
    put('floor',1,grade(tex('WoodFloor051',hh,5,rot=0),col('#6a5644'))*S[...,None],a); put('floor',2,grade(tex('herringbone_parquet',hh,5),col('#b8997c'))*S[...,None],a)
    plant=soft(sm('keep')&(xx>1130)&(yy<790),2); f=bars([(411,258,416,840,30),(599,280,600,822,18),(782,270,782,826,38),(970,280,969,822,18),(1146,258,1140,828,28),(400,268,1158,270,28),(400,826,1152,818,34)]); frames(f,np.maximum(soft(sm('keep')&(xx<452)&(yy>758),2),np.clip((125.5-lab_[...,1].astype('f'))/2,0,1)*((xx>1125)&(yy>470)&(yy<700))*np.clip((I.mean(2)-.10)/.06,0,1)))
if r in 'tum':
    if r=='t':
        w=clean((sm('wall')|sm('wall2')|sm('wall3'))&~sm('keep'),15,2500); w=(cv2.dilate(w.astype('u1'),np.ones((9,9)))>0)&~poly((631,-5),(657,729),(1040,811),(1515,811),(1587,-5))&(w|((xx>600)&(xx<690)&(yy<735))|(np.abs(xx-(1586-(yy)*.085))<14)&(yy<760)|((np.abs(yy-(728+(xx-656)*.215))<12)&(xx<1030)&(xx>650))); left=w&(xx<515); h,ax=plane(left); print('t axis',ax)
        wh=lin(I).min(2); L3=cv2.GaussianBlur(cv2.cvtColor(I,cv2.COLOR_BGR2LAB),(0,0),1); vb=(xx>1690)&(xx<1765)&(yy>680)&(yy<800); rf=np.median(L3[(xx>1770)&(xx<1800)&(yy>690)&(yy<790)],0); w=np.where(vb&(yy<766),np.abs(L3-rf).max(2)<7,w); a=walls('wall',w,h,left)
        f=bars([(660,4,680,732,24),(886,0,894,755,24),(1190,0,1160,712,24),(1579,0,1511,820,14),(670,570,1300,652,20),(674,717,1030,776,20),(650,20,800,1,14)]); frames(f,soft(sm('keep')&(yy>560),2))
    if r=='u':
        w=clean(sm('wall')&~sm('jamb'),15,2500); h,ax=plane(w&(xx<950)); print('u axis',ax); a=walls('wall',w,h,w&(xx<1092))
        d=clean(sm('drape'),15,2500); a=S_(d)
        for o,c in((1,'#38424c'),(2,'#868c79'),(3,'#8a6a5a')): paint('drape',o,d,a,c,q=.6)
        t=clean(sm('throw')); a=S_(t)
    if r=='m':
        w0=clean(sm('left'),15,2500); w=poly((-5,-5),(216,-5),(585,146),(600,716),(-5,716))&(w0|((cv2.dilate(w0.astype('u1'),np.ones((25,25)))>0)&((yy<200+0*xx)|(xx>560))&(yy<700))); h,ax=plane(w); print('m axis',ax); a=walls('wall',w,h,w)
        c=clean(sm('ceil')&~w,15,2500); np.save('dbg.npy',c)
        f=bars([(853,226,861,742,18),(1049,205,1046,765,22),(1282,180,1263,795,22),(1558,165,1530,818,20),(848,231,1562,172,18),(853,738,1535,816,20)]); frames(f)
        fl=clean(sm('floor'),11,1500); a=S_(fl); hh,_=plane(fl,2); Yb=cv2.bilateralFilter(Y.astype('f'),0,.09,9); S=np.where(fl,Yb,nb(Yb,fl,20)); S/=np.quantile(S[fl],.7); S=S*.95
        put('floor',1,grade(tex('WoodFloor051',hh,5),col('#6a5644'))*S[...,None],a); put('floor',2,grade(tex('herringbone_parquet',hh,5),col('#b8997c'))*S[...,None],a)
if r=='b':
    mt=clean(sm('metal'),5,60); t2=clean(sm('tile2')&~mt,15,3000); t1=clean(sm('tile')&~mt&~t2&~sm('tub')&(xx<1240)&(yy<800),11,800); lab=cv2.cvtColor(I,cv2.COLOR_BGR2LAB)
    gl=(xx>470)&(xx<1170)&(yy<612); t2=(cv2.dilate(t2.astype('u1'),np.ones((15,15)))>0)&poly((1256,-5),(1470,-5),(1372,1080),(1190,1080),(1218,688))&(t2|(yy<770))&~mt; t1=poly((392,-5),(442,-5),(499,619),(1146,603),(1174,-5),(1256,-5),(1218,688),(1204,890),(478,890),(472,760))&~sm('tub','keep')&~mt&~t2; t1=clean(t1,3,500); np.save('dbg.npy',t1)
    H1,a1=plane(t1); H2,a2=plane(t2); print('tile axes',a1,a2); A2=S_(t2); F2=soft.F; A1=S_(t1); put.F=np.where((A2>A1)[...,None],F2,put.F); al=t1|t2; S=nb(Y,al,10); S/=np.quantile(S[al],.6)
    grout=lambda uv,sz,w,run=.5:_grout(uv,sz,w,run)
    def _grout(uv,sz,w,run):
        X,Yy=np.meshgrid((np.arange(W*3)+.5)/3-.5,(np.arange(H*3)+.5)/3-.5); d=uv[2,0]*X+uv[2,1]*Yy+uv[2,2]; u=(uv[0,0]*X+uv[0,1]*Yy+uv[0,2])/d/sz[0]; v=(uv[1,0]*X+uv[1,1]*Yy+uv[1,2])/d/sz[1]; j=np.floor(v); u=u+run*np.mod(j,2); fu,fv=np.mod(u,1),np.mod(v,1)
        e=((fu*sz[0]<w)|(fv*sz[1]<w)).astype('f'); rnd=np.mod(np.sin(np.floor(u)*12.9898+j*78.233)*43758.5453,1).astype('f'); return cv2.resize(e,(W,H),interpolation=3)[...,None],cv2.resize(rnd,(W,H),interpolation=0)[...,None]
    for o,t,sc,mean,sz,gw,gc,var in((1,'Marble016',5,'#3a3c40',(4,2),.025,'#24262a',.12),(2,'Marble025',3,'#667a6c',(.22,.75),.022,'#b9c0b4',.5),(3,'Travertine009',5,'#c2b196',(4,2),.02,'#a8926f',.12)):
        R=[]
        for hm in(H1,H2): e,rn=_grout(hm,sz,gw,.5 if o!=2 else 0); T=tex(t,hm,sc); T=(T*.35+T.reshape(-1,3).mean(0)*.65) if o==1 else T; T=grade(T,col(mean))*(1-var/2+var*rn); R.append(T*(1-e)+col(gc)*e)
        put('tile',o,np.where((A2>A1)[...,None],R[1],R[0])*S[...,None]*light(al)**.5,np.maximum(A1,A2))
    lab=cv2.cvtColor(I,cv2.COLOR_BGR2LAB); c=clean((lab[...,2]>12)&poly((1395,744),(1440,748),(1935,1062),(1370,1090))&~sm('top'),9,1000); a=S_(c)
    for o,h in((1,'#26272a'),(2,'#48574c'),(3,'#e6e2d9')): paint('cab',o,c,a,h,keep=.9,q=.6)
    metal('metal',mt,S_(mt,2)); f=bars([(478,0,522,592,34),(838,0,838,590,50),(1138,0,1112,590,32),(510,594,1130,588,24)]); frames(f,soft(mt,2))
ks=sorted({k for k,_ in OUT}); rows=[]; base=I
def app(img,k,o): c,a=OUT[(k,o)]; return img*(1-a[...,None])+c*a[...,None]
for k in ks:
    rows.append(np.hstack([cv2.resize(app(I,k,o),(960,540),interpolation=3) if (k,o) in OUT else np.zeros((540,960,3),'f') for o in(1,2,3)]))
cv2.imwrite(f'fv_{r}.jpg',np.uint8(np.clip(np.vstack(rows),0,1)*255)); import pickle; pickle.dump(OUT,open(f'out/{r}.pkl','wb'),4); print(r,ks)
