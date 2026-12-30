# Extra finishes made in code from the room photo + its floor plan geometry. No image credits.
# python finishes.py <M|U|T|S> : writes hi/<room>_<part>_<option>.webp and hi/meta-<room>.json
import cv2,numpy as np,sys,json
from scipy import ndimage as nd
W,H=2560,1440;n=sys.argv[1];r=dict(M='m',U='u',T='t',S='s')[n];O='hi/'
z=np.load(f'zp/{n}.npz');q=np.load(f'zp/{n}_d.npz');who=q['who'];names=z['names'];lo,hi=z['lo'],z['hi'];M=z['cam'];f=float(z['f'])
b=cv2.resize(cv2.imread(f'gen/{n}.png'),(W,H),interpolation=3).astype('f')
up=lambda m,s=1.2:cv2.GaussianBlur(cv2.resize(m.astype('f'),(W,H),interpolation=1),(0,0),s)
yy,xx=np.mgrid[:H,:W].astype('f');u=(xx+.5)/W-.5;v=-((yy+.5)/H-.5)*H/W;d=np.stack([u,v,-np.full_like(u,f)],-1)@M[:3,:3].T;C=M[:3,3]
lab=cv2.cvtColor(b/255,cv2.COLOR_BGR2Lab);L,A,B=[lab[...,i] for i in range(3)];ch=np.hypot(A,B)
R=lambda c:np.array([int(c[i:i+2],16) for i in(4,2,0)],'f')
if n=='T':   # what you really see from the front of the house: the valley and Deerfoot
    vw=cv2.imread('gen/view.png').astype('f');g=up(nd.binary_dilation(who==-2,iterations=1),.9)
    t=d/np.linalg.norm(d[...,:2],axis=-1,keepdims=True);az=np.arctan2(t[...,1],t[...,0]);el=t[...,2];hw,ww=vw.shape[:2]
    gm=who==-2;gg=up(gm)>.5;az0=np.median(az[gg]);k=ww/1.02;hz=.497*hw
    m=cv2.remap(vw,((az0-az)*k+ww*.60).astype('f'),(hz-el*k).astype('f'),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
    m=cv2.GaussianBlur(m,(0,0),.8)*.88+44          # soft and slightly over-exposed, like a window in an interior photo
    # keep anything in front of the glass (chair, desk): only replace what the depth says is outside
    b=b*(1-g[...,None])+np.clip(m,0,250)*g[...,None];cv2.imwrite('gen/T0.png',cv2.imread('gen/T.png')) if False else None
cv2.imwrite(f'gen/{n}v.png',b.clip(0,255))
meta={};hit=np.zeros((108,192),'u1');E=[]
def put(e,opts,a):
    a=np.clip(a,0,1);ys,xs=np.where(a>.02);x0,x1,y0,y1=xs.min(),xs.max()+1,ys.min(),ys.max()+1;meta[e]=[int(x0),int(y0),int(x1-x0),int(y1-y0)];E.append(e)
    for o,p in opts.items():cv2.imwrite(f'{O}{r}_{e}_{o}.webp',np.dstack([p.clip(0,255),a*255])[y0:y1,x0:x1].astype('u1'),[cv2.IMWRITE_WEBP_QUALITY,86])
    hit[cv2.resize(a.astype('f'),(192,108),interpolation=3)>.45]=len(E)
g3=lambda x,s:cv2.GaussianBlur(x,(0,0),s)
def paint(ref,col,gam=1.):  # keep the photo's light, change the colour
    s=(b.mean(2)/ref)[...,None];return R(col)*np.clip(s,0,1.35)**gam
def wood(col,mean,k=1.):
    y=b.mean(2);return R(col)*np.clip(y/mean,0,2.2)[...,None]**k
if r in'mut':
    ax,pl,box=dict(m=(1,.4,(0,12.6)),u=(0,19.2,(10.9,21.8)),t=(1,21.6,(39,50.6)))[r]
    iw=np.isin(who,[i for i in np.unique(who) if i>=0 and names[i//8]=='wall' and ((lo[i//8][ax]<=pl+.02)&(hi[i//8][ax]>=pl-.02))])
    key=dict(m=22,u=172,t=142)[r];gable=[]
    for i in [i for i in np.unique(who) if i//8==key]:
        y1,x1=np.where((z['id'][0]==i));q1=(C+(np.stack([(x1+.5)/1360-.5,-((y1+.5)/765-.5)*765/1360,-np.full(len(x1),f)],-1)@M[:3,:3].T)/f/z['iz'][0][y1,x1][:,None])
        if len(x1) and q1.std(0).min()<.05:
            j=int(q1.std(0).argmin());gable.append(i)
            if j==ax and abs(q1[:,ax].mean()-pl)<.7:iw|=who==i
    t=(pl-C[ax])/d[...,ax];P=C+d*t[...,None];ww=P[...,1-ax];zz=P[...,2];ok=(t>0)&(zz>-.1)
    flat=np.where(ok&(zz<13.5)&(ww>box[0])&(ww<box[1]),1.,0.);a=up(iw,1.)*g3(flat.astype('f'),.7)*(g3(zz.astype('f'),.7)>.42)
    ref=np.percentile(b.mean(2)[a>.9],80);mw=(a>.6).astype('f');nb=lambda q,s:g3(q*mw,s)/np.maximum(g3(mw,s),1e-3);cL=L-nb(L,30);cC=np.abs(ch-nb(ch,60));odd=(np.abs(cL)>9)|((cC>7)&(np.abs(cL)>3));odd=nd.binary_opening(odd,iterations=2)
    odd&=(zz<5.2);l,k=nd.label(odd);sz=np.bincount(l.ravel());odd=(sz[l]>150)&odd;odd=nd.binary_dilation(odd,iterations=2)
    if r=='u':   # the lamp
        x0,x1,y0,y1=int(.115*W),int(.20*W),int(.655*H),int(.86*H);gc=np.full((H,W),0,'u1');gc[y0:y1,x0:x1]=3;gc[int(.70*H):int(.75*H),int(.140*W):int(.170*W)]=1;gc[int(.80*H):int(.83*H),int(.150*W):int(.162*W)]=1
        bb=(b[y0-40:y1+20,x0-40:x1+40]).clip(0,255).astype('u1');mm=gc[y0-40:y1+20,x0-40:x1+40].copy();cv2.grabCut(bb,mm,None,np.zeros((1,65)),np.zeros((1,65)),6,cv2.GC_INIT_WITH_MASK);o2=np.zeros((H,W),bool);o2[y0-40:y1+20,x0-40:x1+40]=nd.binary_dilation(nd.binary_fill_holes((mm&1)>0),iterations=2);odd=(odd&~((xx>x0)&(xx<x1)&(yy>y0)&(yy<y1)))|o2
    a=np.minimum(a,1-g3(odd.astype('f'),1.))
    # edges traced from the photo itself (2560x1440), so paint stops exactly at the real corners and furniture
    T_=dict(
     m=dict(c=[(155,0),(400,97),(600,178),(800,257),(890,290)],g=[(890,290),(1000,212),(1100,146),(1200,70),(1283,0)],g2=[(2290,0),(2330,16),(2400,35),(2480,60),(2560,80)],k=[(890,290),(899,740),(903,900),(907,986)],
      w=[(808,975),(750,993),(740,972),(730,948),(717,925),(713,906),(710,781),(0,859)],o=[]),
     u=dict(c=[(1100,0),(1160,42),(1200,73),(1240,104),(1280,135),(1320,163),(1360,197),(1400,232),(1432,255)],g=[(1432,255),(1480,240),(1520,225),(1600,197),(1680,165),(1760,140),(1800,127),(1880,98),(2000,60),(2080,28),(2150,0)],g2=[],k=[(1432,255),(1427,760),(1427,1083)],
      w=[(1404,1094),(1405,1008),(1322,980),(1262,994),(1243,980),(1242,773),(500,831),(511,1020),(518,1180),(519,1222),(514,1222),(495,1162),(293,1197),(287,1280),(294,1403),(160,1440),(52,1440),(45,1340),(38,1180),(20,800),(0,300)],
      o=[(322,1103),(328,985),(345,977),(370,972),(400,968),(430,967),(445,969),(454,975),(470,1077),(464,1084),(445,1094),(418,1103),(421,1113),(432,1117),(440,1128),(444,1150),(446,1172),(443,1192),(430,1215),(370,1215),(358,1192),(357,1165),(358,1145),(363,1130),(375,1118),(380,1110),(345,1110)]),
     t=dict(c=[(45,0),(160,35),(300,78),(400,108),(600,165),(700,200),(800,228),(900,255),(1000,290),(1097,318)],g=[(1097,318),(1120,280),(1200,165),(1240,110),(1280,55),(1322,0)],g2=[],k=[(1097,318),(1108,780),(1109,989)],
      w=[(1057,978),(1007,990),(1000,985),(980,972),(972,967),(970,820),(968,800),(962,793),(300,861),(235,866),(225,865),(221,870),(220,885),(225,1060),(229,1180),(233,1257),(183,1203),(0,1247)],o=[]))[r]
    SS=2
    def smooth(p,j=None):   # a crease is one clean line, not a string of points
        if len(p)<3:return p
        q=np.array(p,'f');w_=np.ones(len(q))
        if j is not None:w_[j]=60
        c_=np.polyfit(q[:,0],q[:,1],2,w=w_);x_=np.linspace(q[0,0],q[-1,0],40);return [(float(i),float(np.polyval(c_,i))) for i in x_]
    T_['c']=smooth(T_['c'],-1);T_['g']=smooth(T_['g'],0);T_['g2']=smooth(T_['g2'])
    def poly(ps):
        m=np.zeros((H*SS,W*SS),'u1');cv2.fillPoly(m,[np.round(np.array(ps,'f')*SS*16).astype('i4')],255,cv2.LINE_AA,4);return cv2.resize(m,(W,H),interpolation=cv2.INTER_AREA).astype('f')/255
    def far(ps):  # distance in pixels to a crease
        m=np.full((H*3,W*3),255,'u1');cv2.polylines(m,[np.round(np.array(ps,'f')*3*16).astype('i4')],False,0,1,8,4);return g3(cv2.resize(cv2.distanceTransform(m,cv2.DIST_L2,0),(W,H),interpolation=cv2.INTER_AREA)/3,.8)
    top=[(0,-4)] if r=='m' else [(0,-4)];up1=[(x,y-1.5) for x,y in T_['c']]
    a=poly(top+[(T_['c'][0][0],-4)]+up1+T_['k']+T_['w'])
    if T_['o']:a=np.minimum(a,1-np.clip((g3(poly(T_['o']),3.)-.58)*4+.5,0,1))
    dc,dg,dk=far(T_['c']),far(T_['g']),far(T_['k'])
    if T_['g2']:dg=np.minimum(dg,far(T_['g2']))
    ao=lambda d,k:1-k*(.55*np.exp(-d/9)+.45*np.exp(-d/48))
    # the photo's own light, without its compression blocks
    def light(m,s=7):
        w=(m>.98).astype('f');y=b.mean(2);return g3(y*w,s)/np.maximum(g3(w,s),1e-3)
    ly=np.where(g3((a>.98).astype('f'),7)>1e-3,light(a),b.mean(2));ref=np.percentile(ly[a>.98],80)
    grit=g3(np.random.default_rng(1).normal(0,1,(H,W)).astype('f'),.7)*2.2
    shade=(np.clip(ly/ref,0,1.3)*ao(dc,.30)*ao(dk,.26))[...,None]
    def paint(ref_,col):return R(col)*shade**1.08+grit[...,None]
    # oak slats: one every 2.6 inches, drawn on the real wall so they follow the perspective
    p=.2167;fr=ww/p;px=np.abs(np.gradient(fr,axis=1))+1e-3;x=fr-np.floor(fr);i=np.floor(fr).astype('i4')
    e=np.clip(px*.9,.02,.5);gap=1-np.clip((x-.06)/e+.5,0,1)*np.clip((.76-x)/e+.5,0,1);side=np.clip(1-np.abs(x-.70)/.12,0,1)
    rng=np.random.default_rng(3);tone=rng.normal(1,.055,4000)[i%4000];gr=cv2.resize(cv2.GaussianBlur(rng.normal(0,1,(900,1600)).astype('f'),(0,0),sigmaX=.8,sigmaY=26),(1600,900));gr/=gr.std()
    gx=((ww*60)%1599).astype('f');gy=((zz*42+i*137)%899).astype('f');grain=cv2.remap(gr,gx,gy,1)
    lum=shade;oak=np.array([112,154,190],'f')*(tone*(1+.05*grain)*(1-.22*side))[...,None];sl=oak*(1-gap[...,None])+np.array([22,28,34],'f')*gap[...,None]
    av=np.clip((px-.28)/.2,0,1)[...,None];mn=np.array([90,124,154],'f');sl=(sl*(1-av)+mn*av)*np.clip(lum,0,1.3)
    put('wall',dict(sage=paint(ref,'a3ab92'),navy=paint(ref,'39465a'),slat=sl),a)
    # vaulted ceiling lined in boards that run along the ridge
    key=dict(m=22,u=172,t=142)[r];fs=[i for i in np.unique(who) if i//8==key and i not in gable];a2=np.zeros((H,W),'f');out={o:b.copy() for o in('oak','smoke')};rng=np.random.default_rng(9);done_=np.zeros((H,W),bool);raw_={o:b.copy() for o in out}
    for i in fs:
        m=who==i
        if m.sum()<500:continue
        y1,x1=np.where(z['id'][0]==i);iz=z['iz'][0][y1,x1];p=np.stack([(x1+.5)/1360-.5,-((y1+.5)/765-.5)*765/1360,-np.full(len(x1),f)],-1)@M[:3,:3].T/f/iz[:,None]+C
        c0=p.mean(0);nr=np.linalg.svd(p[::7]-c0,full_matrices=False)[2][2];t=((c0-C)@nr)/(d@nr);P=C+d*t[...,None];al=P[...,0];hgt=np.hypot(P[...,1],P[...,2]-9) if 0 else np.sqrt((P[...,1]-lo[key][1])**2+(P[...,2]-9.1)**2)
        w_=.46;fr=hgt/w_;gy_,gx_=np.gradient(fr);px=np.hypot(gx_,gy_)+1e-3;ix=np.floor(fr).astype('i4');x=fr-ix;e=np.clip(px*.9,.015,.5);ln=1-np.clip((x-.02)/e+.5,0,1)*np.clip((.98-x)/e+.5,0,1);ln*=np.clip(.35/px,0,1)
        tn=rng.normal(1,.05,997)[(ix*31+np.floor((al+ix*2.7)/7.).astype('i4'))%997];gr2=cv2.resize(cv2.GaussianBlur(rng.normal(0,1,(1600,900)).astype('f'),(0,0),sigmaX=26,sigmaY=.8),(900,1600));gr2/=gr2.std()
        gn=cv2.remap(gr2,((al*42+ix*137)%899).astype('f'),((hgt*60)%1599).astype('f'),1);k_=(tn*(1+.055*gn)*(1-.55*ln))[...,None];rf=np.percentile(b.mean(2)[up(m)>.9],75);lm=np.clip(b.mean(2)/rf,0,1.25)[...,None]
        am=up(nd.binary_dilation(m,iterations=14),1.);sel=am>a2
        for o,c in(('oak','bf9c74'),('smoke','75543c')):raw_[o]=np.where(sel[...,None],R(c)*k_,raw_[o])
        done_|=sel&(am>.01)
        a2=np.maximum(a2,am)
    sel0={};flat_={}
    for o in out:sel0[o]=done_[...,None];flat_[o]=raw_[o]
    # ceiling: same traced creases, soft corner shadow, and a slim oak trim where it meets the walls
    a2=poly([(T_['c'][0][0],-4)]+T_['c']+T_['g'][1:]+[(T_['g'][-1][0],-4)])
    if T_['g2']:a2=np.maximum(a2,poly([(T_['g2'][0][0],-4)]+T_['g2']+[(2564,80),(2564,-4)]))
    cy=np.where(g3((a2>.98).astype('f'),7)>1e-3,light(a2),b.mean(2));cy/=np.percentile(cy[a2>.98],75);sh_=(np.clip(cy,0,1.2)*ao(dc,.26)*ao(dg,.26))[...,None]
    cx,cz=T_['k'][0];dd=np.hypot(xx-cx,yy-cz);tw=9+dd*.0085;de=np.minimum(dc,dg)
    for o,c in(('oak','bf9c74'),('smoke','75543c')):
        tw_=np.where(dc<dg,(13+dd*.043 if r=='t' else 9+dd*.0085),tw);t_=np.clip(tw_-de+.5,0,1)[...,None];ed=np.clip(1.6-np.abs(de-tw_-1),0,1)[...,None]
        v=np.where(sel0[o],flat_[o],R(c));v=v*(1-t_)+R(c)*.93*t_;v=v*(1-.5*ed);out[o]=v*sh_+grit[...,None]*.6
    put('ceil',out,a2)
    # window frames
    wn=up(nd.binary_dilation(np.isin(who,[i for i in np.unique(who) if i>=0 and names[i//8]=='dark']),iterations=8),1.)>.5
    if r=='u':wn|=(xx>2015)&(xx<2095)&(yy>255)&(yy<520)
    k=wn&(L<42)&(ch<14);k=nd.binary_closing(k,iterations=2);k=nd.binary_opening(k,iterations=2);l,q_=nd.label(k);sz=np.bincount(l.ravel());sz[0]=0;k=(sz[l]>3000)&k;k=nd.binary_dilation(k,iterations=5).astype('f');k=g3(k,.8)*np.clip((74-g3(L,.6))/30,0,1);k=g3(k,.7);y=g3(b.mean(2),.8);md=np.median(y[k>.9]);s_=np.clip(y/md,.6,1.25)[...,None]
    put('win',dict(white=R('d9d8d4')*(.86+.14*s_),bronze=R('6b5038')*(.55+.45*s_)),k)
if r=='s':
    fl=[i for i in np.unique(who) if i>=0 and (names[i//8]=='floor' and hi[i//8][2]<.05 or(names[i//8]=='soft' and hi[i//8][2]<.06))]
    a=up(np.isin(who,fl),1.)*np.clip((g3(B,2)-(9 if r=='s' else 10.5))/2.5,0,1)
    a=np.where(nd.binary_opening(a>.4,iterations=4),a,0);a=g3(nd.binary_closing(a>.4,iterations=6).astype('f'),1.)
    y=b.mean(2);mn=np.median(y[a>.9]);put('floor',dict(dark=wood('6d4f39',mn,1.25),grey=wood('a59b8c',mn,.8)),a)
if r=='s':
    ids=lambda nm:[i for i in np.unique(z['id'][0]) if i>=0 and names[i//8]==nm]
    big=lambda m:cv2.resize(m.astype('f'),(W,H),interpolation=1)>.5
    def smooth(m,s=2.5): return g3(m.astype('f'),s)>.5
    def matte(m,e=6,s=12,fall=9):   # soft edge taken from the photo's own colours
        fg=nd.binary_erosion(m,iterations=e);bg=nd.binary_erosion(~m,iterations=e);nb=lambda k:np.stack([g3(lab[...,c]*k,s) for c in range(3)],-1)/np.maximum(g3(k.astype('f'),s),1e-4)[...,None]
        F_,B_=nb(fg.astype('f')),nb(bg.astype('f'));dv=F_-B_;n2=(dv**2).sum(-1);al=((lab-B_)*dv).sum(-1)/np.maximum(n2,1);al=np.clip((al-.5)*1.5+.5,0,1);al=np.where(fg,1,np.where(bg,0,al))
        w=np.clip((np.sqrt(n2)-fall)/5,0,1);return al*w+g3(m.astype('f'),1.)*(1-w)
    cm,tm=np.isin(who,ids('cab')),np.isin(who,ids('top'))
    cabM=smooth(big(cm));topM=smooth(big(tm));dk=smooth(big(np.isin(who,ids('dark'))))
    a=matte(cabM|topM);t_=matte(topM,5,9)*(L>48)*(np.abs(B-g3(B,40))<60)
    oakish=np.clip((B-11)/3,0,1);a=a*np.clip(1-t_,0,1);a=np.where(nd.binary_erosion(cabM,iterations=6),1,a*oakish)*(1-(L<30)*nd.binary_dilation(dk,iterations=8))
    def pg(*p):
        k=np.zeros((H,W),'u1');cv2.fillPoly(k,[(np.array(p)+(820,300)).astype('i4')],255,cv2.LINE_AA);return g3(k.astype('f')/255,.7)
    rng_=pg((213,481),(384,472),(444,490),(444,562),(264,548),(264,499));tow=pg((709,534),(756,538),(757,586),(709,584))*g3(((ch<15)|(L>76)).astype('f'),1.)
    a=np.maximum(a,pg((556,139),(596,136),(596,360),(556,362)));a=a*(1-pg((-60,560),(105,560),(107,800),(-60,800)))*(1-rng_)*(1-tow)
    a=np.maximum(a,pg((380,141),(414,133),(414,238),(380,238))*(L>12))
    isl=pg((7,571),(383,544),(787,677),(787,706),(227,785),(8,589));per=np.maximum(pg((398,476),(548,470),(919,516),(919,585),(540,503),(440,506),(442,490)),pg((112,493),(216,484),(266,500),(266,522),(154,525),(112,503)))
    t_=np.maximum(isl,np.maximum(np.minimum(t_,per),per*g3(((L>64)&(ch<24)).astype('f'),.8))*(1-isl)*(1-rng_)*(1-tow))
    y=b.mean(2);sm=cv2.bilateralFilter(y.astype('f'),0,14,5);det=sm+.35*(y-sm);mn=np.percentile(det[a>.9],70);s=(det/mn)[...,None]
    put('cab',{o:R(c)*np.clip(s,0,1.25)**g+l for o,c,g,l in(('black','303235',1.1,4),('green','3f5a49',1.1,3),('cream','ddd4c4',.7,0))},a)
    a=t_;mn=np.median(y[a>.9]);rng=np.random.default_rng(5);ns=g3(rng.normal(0,1,(H,W)).astype('f'),1.3);ns/=ns.std();s=(y/mn)[...,None]
    put('stone',dict(black=np.clip(R('2d2e31')*np.clip(s,.3,1.3)**2.2+np.clip(y-mn-8,0,60)[...,None]*1.6+ns[...,None]*2.2,0,255),sand=R('d3bfa2')*np.clip(s,0,1.25)**1.1+ns[...,None]*2.5),a)
meta['hit']=''.join(map(str,hit.ravel()));json.dump({r:meta},open(f'hi/meta-{r}.json','w'));cv2.imwrite(f'hi/{r}_base.webp',b.clip(0,255),[cv2.IMWRITE_WEBP_QUALITY,88])
# proof sheet
import glob;K=max(len(glob.glob(f'hi/{r}_{e}_*.webp')) for e in E);sh=[]
for j in range(K):
    c=b.copy()
    for e in E:
        o=sorted(glob.glob(f'hi/{r}_{e}_*.webp'));i=cv2.imread(o[j%len(o)],-1).astype('f');x0,y0,w,h=meta[e];al=i[...,3:]/255;c[y0:y0+h,x0:x0+w]=c[y0:y0+h,x0:x0+w]*(1-al)+i[...,:3]*al
    sh.append(cv2.resize(c.clip(0,255).astype('u1'),(1000,562),interpolation=3))
cv2.imwrite(f'hi/proof-{r}.png',np.hstack([cv2.resize(b.clip(0,255).astype('u1'),(1000,562),interpolation=3)]+sh))
