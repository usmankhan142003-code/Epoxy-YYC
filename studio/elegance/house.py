# Whole-house guide model. python house.py floor out.png samples width x y z tx ty tz hfov [more: out x y ...]
import sys,os,math
argv=sys.argv[1:]; here=os.path.dirname(os.path.abspath(__file__)); src=open(here+'/walk.py').read()
fl,sm,wd=argv[0],int(argv[1]),int(argv[2]); shots=argv[3:]; sys.argv=['x','x','still']
i0,i1,i2,i3=[src.index(k) for k in('# shell','# light','# path','def pose')]
g=globals(); exec(src[:i0],g)
if fl=='main': exec(src[i0:i1].replace("box(38.3,41.8,8.0,8.15,0,8,K); ",""),g)
else:
    t=.4
    def wx(x,y0,y1,holes=(),H=9.1,H2=None):
        y=y0
        for h0,h1,z0,z1 in sorted(holes): box(x,x+t,y,h0,0,H); box(x,x+t,h0,h1,z1,H); (z0>0) and box(x,x+t,h0,h1,0,z0); y=h1
        box(x,x+t,y,y1,0,H)
    def wy(y,x0,x1,holes=(),H=9.1):
        x=x0
        for h0,h1,z0,z1 in sorted(holes): box(x,h0,y,y+t,0,H); box(h0,h1,y,y+t,z1,H); (z0>0) and box(h0,h1,y,y+t,0,z0); x=h1
        box(x,x1,y,y+t,0,H)
    def poly(v,f,m=W):
        me=bpy.data.meshes.new('p'); me.from_pydata(v,[],f); o=bpy.data.objects.new('p',me); S.collection.objects.link(o); me.materials.append(m); o.visible_shadow=False; o.visible_diffuse=False; return o
    def ceil(x0,x1,y0,y1,z=9.1): o=box(x0,x1,y0,y1,z,z+.2); o.visible_shadow=False; o.visible_diffuse=False
    def vault(x0,x1,y0,y1,z0,zr):  # ridge runs along x
        ym=(y0+y1)/2; poly([(x0,y0,z0),(x1,y0,z0),(x1,ym,zr),(x0,ym,zr),(x0,y1,z0),(x1,y1,z0)],[(0,1,2,3),(3,2,5,4)]); poly([(x0+.02,y0,z0),(x0+.02,y1,z0),(x0+.02,ym,zr)],[(0,1,2)]); poly([(x1-.02,y0,z0),(x1-.02,y1,z0),(x1-.02,ym,zr)],[(0,1,2)])
    def winx(x,y0,y1,z0,z1,n):
        for i in range(n+1): yy=y0+(y1-y0-.14)*i/n; box(x,x+.2,yy,yy+.14,z0,z1,K)
        box(x,x+.2,y0,y1,z0,z0+.14,K); box(x,x+.2,y0,y1,z1-.14,z1,K)
    def winy(y,x0,x1,z0,z1,n):
        for i in range(n+1): xx=x0+(x1-x0-.14)*i/n; box(xx,xx+.14,y,y+.2,z0,z1,K)
        box(x0,x1,y,y+.2,z0,z0+.14,K); box(x0,x1,y,y+.2,z1-.14,z1,K)
    def bed(x0,x1,y0,y1,head):  # head: side the headboard is on (n/s/e/w)
        box(x0,x1,y0,y1,.4,1.1,C,.05); box(x0+.1,x1-.1,y0+.1,y1-.1,1.1,2.0,SO,.2)
        if head in'ns': y=y1-.3 if head=='n' else y0; box(x0-.3,x1+.3,y,y+.3,0,4,C,.05); py=y1-1.9 if head=='n' else y0+.4; [box(p,p+(x1-x0)/2-.4,py,py+1.4,2,2.6,T,.2) for p in(x0+.25,(x0+x1)/2+.1)]
        else: x=x1-.3 if head=='e' else x0; box(x,x+.3,y0-.3,y1+.3,0,4,C,.05); px=x1-1.9 if head=='e' else x0+.4; [box(px,px+1.4,p,p+(y1-y0)/2-.4,2,2.6,T,.2) for p in(y0+.25,(y0+y1)/2+.1)]
    box(-20,70,-20,42,-.6,-.5,mat('ground',(.86,.87,.88)))
    if fl=='up':
        box(0,50.6,0,22,-.02,0,F)
        # primary bedroom, hall side
        wx(0,0,15.6,[(4.1,11.6,1.3,7.8)]); winx(.1,4.1,11.6,1.3,7.8,3); wy(0,0,14.8); wy(15.2,0,12.9,[(7.7,10.7,0,8)]); wx(12.5,.4,15.2,[(1,3.3,0,8),(7.2,10.7,0,8.6)]); box(12.5,12.9,1,3.3,0,8,W)
        vault(.4,12.5,.4,15.2,9.1,12.8); wx(12.5,15.2,16)
        bed(4,10.2,.6,7.3,'s'); box(2.4,3.6,.6,2,0,1.9,C); box(10.6,11.8,.6,2,0,1.9,C); box(2.8,11.4,2.6,10,0,.05,SO); box(.8,2.4,12.6,14.6,.9,1.4,SO,.2); box(.8,1.3,12.6,14.6,.9,2.8,SO,.2); box(11.4,12.4,11.4,14.6,0,2.6,C)
        box(6.8,7.2,7.6,8,11,12.6,K); box(6.2,7.8,7,8.6,10.6,11,SO,.1)
        # vestibule + hall
        wy(6.8,12.9,24.7,[(18.9,21.4,0,6.8)]); box(18.9,21.4,6.95,7.05,0,6.8,W); wy(10.7,12.9,35.4,[(28,30.3,0,8)]); box(28,30.3,10.85,10.95,0,8,W); wx(15.6,7.2,7.6); wx(15.6,9.9,10.7); box(15.62,15.98,7.2,10.7,8,9.05); wx(35.3,6.8,11,[(7.6,9.9,0,8)])
        ceil(12.5,39.7,0,10.9); wx(24.3,.4,7.2); wx(39.3,0,8.8); wy(0,14.8,39.3,[(29,34.8,4,7)]); winy(.1,29,34.8,4,7,2)
        for i in range(18): box(28.4+i*.4,28.43+i*.4,4.95,5,0,3.4,K)
        box(28.4,35.4,4.9,5.05,3.35,3.5,K)
        for i in range(6): box(28.4,28.45,5+i*.4,5.04+i*.4,0,3.4,K)
        box(28.35,28.5,5,7.2,3.35,3.5,K); box(28.4,35.3,.4,4.9,-.01,.01,mat('void',(.4,.38,.35)))
        # ensuite
        wx(2.3,15.6,22,[(15.9,20.9,2.6,7.6)]); winx(2.4,15.9,20.9,2.6,7.6,2); wy(21.6,2.3,5.35); wy(23.4,5.4,13.8); wx(5.25,21.65,23.6); wx(13.45,21.65,23.6); wy(21.6,13.5,19.2); wx(18.8,10.9,21.8); wy(14.1,12.9,18.9,[(13.3,15.6,0,8)]); box(13.3,15.6,14.2,14.3,0,8,W); ceil(2.3,19.2,15.2,24)
        box(5.9,13.3,21.5,23.4,1,2.8,C); box(5.8,13.4,21.4,23.4,2.8,3,T); box(6.3,8.3,22,23,3,3.05,W); box(11,13,22,23,3,3.05,W); box(6,13.2,23.3,23.38,4,7.6,mat('mir',(.7,.75,.77),.05))
        for x in(7.3,12): box(x-.05,x+.05,22.6,23.3,3.9,4,K)
        box(3.1,5.7,15.9,21.3,.1,1.9,T,.5); box(15.9,15.95,15.9,21.6,0,7.6,G); box(15.88,16,15.9,16,0,7.6,K); box(15.9,18.8,14.5,15.9,0,1.5,T); box(17.2,17.5,20.6,20.9,7,7.1,K); box(16.9,17.8,20.3,21.2,6.9,7,K)
        # bedroom 3
        wx(35.3,11,21.6); wx(39,12.4,21.6); box(39,39.4,8.8,12.4,8,9.1); wy(12.3,35.7,39.4); wy(8.4,39.7,44.9); wy(10.9,44.9,50.6); wx(44.5,8.4,11.3); wy(21.6,39,50.6); wx(50.2,10.9,22,[(12.9,20.2,1.3,7.8)]); winx(50.3,12.9,20.2,1.3,7.8,3)
        vault(39.4,50.2,11.3,21.6,9.1,13.3); ceil(39.4,45,8.4,11.3); bed(42.6,47.6,14.9,21.4,'n'); box(41,42.1,20.2,21.4,0,1.9,C); box(48.1,49.2,20.2,21.4,0,1.9,C); box(41.4,49,12.8,18.6,0,.05,SO); box(46,48.8,11.4,12.9,2.4,2.55,C); box(47,48,12.6,13.6,1.4,3,SO,.15)
        # bedroom 2
        wy(21.6,19.2,31,[(22.6,27.4,2.6,7.6)]); winy(21.7,22.6,27.4,2.6,7.6,2); wx(30.8,11,21.6,[(12.6,15,0,8),(18.3,20.6,0,8)]); box(30.9,31,12.6,15,0,8,W); box(30.9,31,18.3,20.6,0,8,W); poly([(19.2,21.6,9.1),(30.8,21.6,9.1),(30.8,11.1,13),(19.2,11.1,13)],[(0,1,2,3)]); box(19.2,30.8,11,11.1,9,13)
        bed(19.4,25.9,13.6,18.6,'w'); box(19.4,20.6,12.2,13.2,0,1.9,C); box(19.4,20.6,19,20,0,1.9,C); box(21.4,28.4,12.6,19.6,0,.05,SO)
    if fl=='low':
        box(0,44,0,22,-.02,0,F); wy(21,2,44.4); wy(6.5,13.3,44,[(35.7,38.3,0,6.8),(22,24.7,0,6.8),(13.9,16.2,0,6.8)]); [box(a,b,6.6,6.7,0,6.8,W) for a,b in((35.7,38.3),(22,24.7),(13.9,16.2))]
        wx(43.6,6.5,21,[(14,19,4.4,7.2)]); winx(43.7,14,19,4.4,7.2,2); wx(13,6.5,14.2,[(7.7,10.1,0,8),(11.2,13.6,0,8)]); box(13.1,13.2,7.7,10.1,0,8,W); box(13.1,13.2,11.2,13.6,0,8,W); wy(13.9,13,15.65); wx(15.3,13.95,21); ceil(13,44,6.5,21.4)
        box(15.7,24.8,19,21,0,2.9,C); box(15.7,17.7,14,19,0,2.9,C); box(15.7,24.8,18.9,21,2.9,3.05,T); box(15.7,17.8,14,19,2.9,3.05,T); box(24.8,27.1,18.6,21,0,7.4,C); box(17.4,24.8,19.9,21,4.7,7.6,C); box(15.7,16.8,14,15.3,4.7,7.6,C); box(15.7,16.8,17.6,19.9,4.7,7.6,C); box(15.7,17.75,15.4,17.5,0,3.1,K); box(15.7,17,15.4,17.5,5.4,6.2,K); box(20,22.7,19.4,20.4,3.05,3.06,K)
        box(21.2,27,12.6,15.2,0,2.9,C); box(21.1,27.1,11.8,15.3,2.9,3.05,T)
        for x in(22.6,24.2,25.8): box(x-.6,x+.6,10.9,12.1,2.1,2.25,F,.05); box(x-.6,x+.6,10.85,10.95,2.2,3,F,.05); [box(x+a,x+a+.07,b,b+.07,0,2.1,K) for a in(-.5,.45) for b in(10.95,12)]
        box(31,39,10.5,18.5,0,.05,SO); box(31.4,38.8,18.2,20.8,.4,1.5,SO,.15); box(31.4,38.8,20,20.8,.4,2.8,SO,.15); box(33.6,36.6,14.4,16.4,1,1.25,F,.1); box(33.9,36.3,14.7,16.1,0,1,F)
exec(src[i1:i2],g); exec(src[i3:src.index("if __name__")],g)
S.render.engine='CYCLES'; S.cycles.use_denoising=True; S.cycles.max_bounces=6; S.view_settings.view_transform='Standard'; S.view_settings.exposure=.15 if fl=='main' else .3
S.cycles.samples=sm; S.render.resolution_x,S.render.resolution_y=wd,wd*9//16
if os.environ.get('TH'): S.render.threads_mode='FIXED'; S.render.threads=int(os.environ['TH'])
for i in range(0,len(shots),8):
    pose(*map(float,shots[i+1:i+8])); S.render.filepath=shots[i]; bpy.ops.render.render(write_still=True)
