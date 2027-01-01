# White guide model of the main floor (feet, from the plan) + walking camera.
# python walk.py out_dir start end step samples width | python walk.py out_dir still x y z tx ty tz hfov
import bpy, sys, math
from mathutils import Vector
a=sys.argv[1:]; ARG=a; out=a[0]
bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene
def mat(n,c,r=.8,alpha=None):
    m=bpy.data.materials.new(n); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=r
    if alpha: b.inputs['Alpha'].default_value=alpha
    return m
W=mat('wall',(.80,.77,.72)); F=mat('floor',(.56,.39,.25)); C=mat('cab',(.54,.33,.17)); T=mat('top',(.87,.86,.84),.4); K=mat('dark',(.035,.035,.04)); SO=mat('soft',(.70,.65,.57)); G=mat('glass',(.55,.68,.75),.1,.22); L=mat('leaf',(.17,.23,.13))
def box(x0,x1,y0,y1,z0,z1,m=W,bev=0):
    me=bpy.data.meshes.new('b'); v=[(x,y,z) for x in(x0,x1) for y in(y0,y1) for z in(z0,z1)]
    me.from_pydata(v,[],[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]); o=bpy.data.objects.new('b',me); S.collection.objects.link(o); me.materials.append(m)
    if bev: q=o.modifiers.new('b','BEVEL'); q.width=bev; q.segments=3
    return o
H=10.1; t=.5
# shell
box(-60,140,-70,125,-3,-2.3,mat('ground',(.20,.34,.09))); box(0,42.2,0,22,-.02,0,F); box(34.5,45.2,11.2,22,-.02,0,F); box(42.2,47.6,0,11,-.3,-.02,T)
ce=[]
for x0,x1,y0,y1 in((-3,21.65,0,22),(36.2,42.2,0,22),(42.2,47.4,11.2,22),(21.65,36.2,7.15,22),(25.2,32.5,4.7,7.15),(2.3,10.8,22,23.8)):
    ce.append(box(x0,x1,y0,y1,H,11.22)); ce.append(box(x0+.01,x1-.01,y0+.01,y1-.01,11.22,11.25,F))
ce.append(box(-.6,9.6,15.75,23.3,11.25,11.27,CT:=mat('tile',(.70,.67,.62))))
for o in ce: o.visible_shadow=False; o.visible_diffuse=False
def wallx(x,y0,y1,holes=()):   # wall on a line of constant x
    y=y0
    for h0,h1,z0,z1 in sorted(holes): box(x,x+t,y,h0,0,H); box(x,x+t,h0,h1,z1,H); (z0>0) and box(x,x+t,h0,h1,0,z0); y=h1
    box(x,x+t,y,y1,0,H)
def wally(y,x0,x1,holes=()):
    x=x0
    for h0,h1,z0,z1 in sorted(holes): box(x,h0,y,y+t,0,H); box(h0,h1,y,y+t,z1,H); (z0>0) and box(h0,h1,y,y+t,0,z0); x=h1
    box(x,x1,y,y+t,0,H)
wallx(0,0,15.4,[(2.8,12.8,0,8)]); wally(0,0,42.2,[(16.4,20.4,2.5,7.5)]); wally(21.5,0,45.2); wally(15.2,0,15.3,[(2.8,5.8,0,8)]); wallx(14.8,15.7,22)
wallx(41.7,0,11.2,[(3,4.4,0,8),(4.6,8,0,8)]); wallx(34.3,11.2,22); wallx(44.7,11.2,22,[(12.9,20.2,1.6,8)]); wally(11.2,42.2,45.2)
# slider and window frames
for y in (2.8,5.2,7.7,10.2,12.65): box(.1,.35,y,y+.15,0,8,K)
box(.1,.35,2.8,12.8,7.85,8,K); box(.1,.35,2.8,12.8,0,.12,K)
for x in (16.4,20.25): box(x,x+.15,.1,.35,2.5,7.5,K)
box(16.4,20.4,.1,.35,2.5,2.65,K); box(16.4,20.4,.1,.35,7.35,7.5,K)
box(-10,0,0,19.3,-.3,-.05,T)
for i in range(40): box(-9.9,-9.85,i*.48,i*.48+.05,0,3.5,K)
box(-9.95,-9.8,0,19.3,3.4,3.55,K)
# open front door, sidelight

# glass office
box(37.3,41.7,11.2,11.24,0,8.9,G); box(34.8,41.7,11.17,11.27,8.9,9.05,K)
for x in (34.8,37.3,39.5,41.6): box(x,x+.1,11.17,11.27,0,9,K)
wally(11.1,34.8,41.7,[(34.81,41.69,0,9.05)]); box(37,42,16,18.3,2.4,2.5,C); box(39,40.6,14,15.6,1.4,3.3,SO,.2)
# kitchen
box(18.3,34.3,19.4,21.5,0,2.9,C); box(18.3,34.3,19.3,21.5,2.9,3.02,T); box(15.3,18.3,19.3,21.5,0,8,C); box(18.3,22.6,20.3,21.5,4.7,8,C); box(27,32.3,20.3,21.5,4.7,8,C)
box(23.1,26.5,19.9,21.5,5.6,H,W); box(22.8,26.8,19.1,21.4,0,3.05,SO)
box(32.3,34.3,15.2,18.2,0,8,C); box(32.2,32.3,15.5,17.9,2.4,7,K); box(32.3,34.3,11.5,15.2,0,8,C); box(32.3,34.3,18.2,21.5,0,2.9,C)
for y in(13.3,): box(32.25,32.3,y,y+.04,0,8,K)
box(18.95,28.75,13.1,15.9,0,2.9,C); box(18.8,28.9,12,16,2.9,3.05,T);
for x in (20.2,22.7,25.2,27.6):
    for dx in(-.6,.5):
        for dy in(11.25,12.35): box(x+dx,x+dx+.08,dy,dy+.08,0,2.1,K)

# stair block
wallx(21.4,0,7.2); wally(6.7,21.4,25.5); wallx(25.2,4.9,7.2); wally(4.6,25.5,32.6); box(25.72,32.3,5.12,6.9,0,H,W); box(25.7,32.3,6.9,6.95,.3,8,C); box(28.98,29.02,6.95,6.97,.3,8,K)
R=.625
for i in range(3): box(32.62,36.2,7.15-.84*(i+1),7.15-.84*i,0,R*(i+1),C)
box(32.66,36.2,.5,4.63,0,2.5,C); box(21.65,25.13,.5,4.64,7.9,8.75,C)
for i in range(9): box(32.66-.837*(i+1),32.66-.837*i,.5,4.6,max(0,R*(i+5)-2.2),R*(i+5),C)
for i in range(3): box(21.9,25.2,4.64+.84*i,4.64+.84*(i+1),R*(i+15)-1,R*(i+15),C)
ST2=mat('trim',(.93,.93,.92))
# upper floor from the plan
U0,U1=11.25,20.33; UP=[]
def wx(x,y0,y1,holes=(),z0=U0,z1=U1,th=.4,m=W):
    y=y0
    for a,b,c,d in sorted(holes): UP.append(box(x,x+th,y,a,z0,z1,m)); UP.append(box(x,x+th,a,b,d,z1,m)); (c>z0) and UP.append(box(x,x+th,a,b,z0,c,m)); y=b
    UP.append(box(x,x+th,y,y1,z0,z1,m))
def wy(y,x0,x1,holes=(),z0=U0,z1=U1,th=.4,m=W):
    x=x0
    for a,b,c,d in sorted(holes): UP.append(box(x,a,y,y+th,z0,z1,m)); UP.append(box(a,b,y,y+th,d,z1,m)); (c>z0) and UP.append(box(a,b,y,y+th,z0,c,m)); x=b
    UP.append(box(x,x1,y,y+th,z0,z1,m))
def fr(ax,p,a,b,c,d,n):
    for i in range(n+1): q=a+(b-a)*i/n; UP.append(box(p,p+.14,q-.07,q+.07,c,d,K) if ax=='x' else box(q-.07,q+.07,p,p+.14,c,d,K))
    for z in(c,d): UP.append(box(p,p+.14,a,b,z-.07,z+.07,K) if ax=='x' else box(a,b,p,p+.14,z-.07,z+.07,K))
wy(0,-3,42.2,[(26.1,31.9,16.25,19.25)]); fr('y',.1,26.1,31.9,16.25,19.25,2)
wy(21.6,-.67,2.6); wy(21.6,10.5,45.2,[(19.5,24.5,14.25,19.25)]); wy(21.6,45.2,47.4); fr('y',21.7,19.5,24.5,14.25,19.25,2)
wy(23.3,2.3,10.8); wx(2.25,21.65,23.35); wx(10.45,21.65,23.35)
wx(-3,.4,15.2,[(4.1,11.5,12.75,19.25)]); fr('x',-2.9,4.1,11.5,12.75,19.25,3); UP.append(box(-2.9,-2.76,4.1,11.5,14.1,14.24,K))
wx(-.67,15.6,21.6,[(16,20.8,14.25,19.25)],m=CT); fr('x',-.57,16,20.8,14.25,19.25,2)
wy(15.2,-3,9.5,[(4.7,7.76,U0,19.25)]); wx(9.45,.4,7.1); wx(9.45,10.75,15.2)
wy(10.75,9.85,24.97); wy(10.76,27.4,32.6); UP.append(box(24.97,27.4,10.75,11.15,19.25,U1)); wy(6.75,9.85,21.4)
wx(12.5,7.15,10.75,[(7.6,10.2,U0,19.25)],th=.35); wx(32.3,4.7,12.7,[(7.6,10.2,U0,19.25)],th=.35)
wx(21.25,.4,7.15); wx(36.2,.4,8.8,z0=10.1); wy(7.15,32.65,36.2,z0=10.1); wx(15.8,11.15,21.6,th=.35); wx(27.85,11.15,21.6)
wx(9.85,11.15,14.4,th=.3); wy(14.4,9.85,15.8,th=.3)
# front bedroom
wy(12.3,32.6,36.6); wx(36.2,12.3,21.6); wy(8.4,36.6,42.1); wx(41.7,8.8,11.3); wy(10.9,42.1,47.4)
wx(47,11.3,21.6,[(12.9,20.2,12.8,19.2)]); fr('x',47.2,12.9,20.2,12.8,19.2,3); UP.append(box(47.2,47.34,12.9,20.2,14.1,14.24,K))
UP+=[box(36.6,36.66,13,15.5,U0,19.25,SO),box(39,41.3,8.8,8.86,U0,19.25,SO)]
UP+= [box(12.85,12.9,14.7,21.6,U0,18.5,G),box(10.2,10.3,12,14.3,U0,U0+.01,W)]
def quad(v,m=W): me=bpy.data.meshes.new('q'); me.from_pydata(v,[],[tuple(range(len(v)))]); o=bpy.data.objects.new('q',me); S.collection.objects.link(o); me.materials.append(m); UP.append(o); return o
CL=[quad([(-3,.3,20.3),(9.85,.3,20.3),(9.85,7.85,23.95),(-3,7.85,23.95)]),quad([(-3,15.3,20.3),(9.85,15.3,20.3),(9.85,7.85,23.95),(-3,7.85,23.95)]),quad([(-2.6,.3,20.32),(-2.6,15.3,20.32),(-2.6,7.85,23.95)]),quad([(9.45,.3,20.32),(9.45,15.3,20.32),(9.45,7.85,23.95)])]
CL+=[box(9.45,36.4,0,22,U1,U1+.15),box(36.4,42.2,0,11.1,U1,U1+.15)]
CL+=[quad([(36.3,11.05,20.3),(47.4,11.05,20.3),(47.4,16.5,24.85),(36.3,16.5,24.85)]),quad([(36.3,21.95,20.3),(47.4,21.95,20.3),(47.4,16.5,24.85),(36.3,16.5,24.85)]),quad([(36.6,11.05,20.31),(36.6,21.95,20.31),(36.6,16.5,24.85)]),quad([(47,11.05,20.31),(47,21.95,20.31),(47,16.5,24.85)])]
CL+=[box(-.7,9.45,15.2,23.8,U1,U1+.16)]
for q in((21.65,21.94,.5,7.17,0,U1),(21.9,26.1,.44,.53,0,U1),(31.9,36.25,.44,.53,0,U1),(26.1,31.9,.44,.53,0,16.25),(26.1,31.9,.44,.53,19.25,U1),(25.12,32.68,4.52,4.6,0,11.26),(25.12,25.2,4.52,7.17,0,11.26)): UP.append(box(*q,W))
def art(ax,p,a,b,c,d,q):
    lo,hi=sorted((p,p+q)); UP.append(box(a,b,lo,hi,c,d,K) if ax=='y' else box(lo,hi,a,b,c,d,K)); lo,hi=sorted((p,p+q*1.3)); UP.append(box(a+.12,b-.12,lo,hi,c+.12,d-.12,SO) if ax=='y' else box(lo,hi,a+.12,b-.12,c+.12,d-.12,SO))
art('y',10.75,14.6,17.2,14.3,18,-.08); art('x',21.94,1.4,3.8,12.6,16.2,.08)
for x0,x1,y0,y1 in((12.9,24.7,10.68,10.75),(27.6,32.3,10.68,10.75),(12.9,21.4,7.15,7.2),(16.2,27.8,21.5,21.6),(-2.6,9.4,15.12,15.2),(-2.6,9.4,.4,.48)): UP.append(box(x0,x1,y0,y1,U0,U0+.5,ST2))
for x in(24.75,27.4): UP.append(box(x,x+.22,10.66,10.75,U0,19.4,ST2))
UP.append(box(24.75,27.62,10.66,10.75,19.25,19.5,ST2))
v=[(32.6-i*7.5,.5+d,6+i*5.6+e) for i in(0,1) for d in(0,.15) for e in(0,.15)]; me=bpy.data.meshes.new('h'); me.from_pydata(v,[],[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]); o=bpy.data.objects.new('h',me); S.collection.objects.link(o); me.materials.append(K)
# railing round the stairs
for a,b in((25.4,32.3),):
    n=20
    for i in range(n+1): UP.append(box(a+(b-a)*i/n,a+(b-a)*i/n+.05,4.95,5,U0,U0+3.4,K))
    UP.append(box(a,b,4.9,5.05,U0+3.4,U0+3.52,K))
for i in range(7): UP.append(box(25.4,25.45,5+i*.33,5.05+i*.33,U0,U0+3.4,K))
UP.append(box(25.35,25.5,4.9,7.15,U0+3.4,U0+3.52,K))
def fu(x0,x1,y0,y1,z0,z1,m,bv=0): UP.append(box(x0,x1,y0,y1,U0+z0,U0+z1,m,bv))
# primary bedroom
fu(1.2,7.4,.42,.75,0,3.6,C); fu(1.6,7,.75,7.6,.3,1,C); fu(1.55,7.05,.8,7.5,1,2,W,.2); fu(1.5,7.1,3.4,7.55,1.6,2.12,W,.15)
fu(-.9,.8,.5,1.9,0,1.8,C); fu(7.5,9.2,.5,1.9,0,1.8,C);
# ensuite
fu(2.65,10.4,21,23.3,1,2.6,C); fu(2.65,10.4,20.9,23.3,2.6,2.8,T);
for x0,x1,y0,y1 in((36.6,47,21.52,21.6),(36.6,36.68,15.5,21.6),(46.92,47,11.3,21.6),(42.1,47,11.3,11.38),(32.65,36.2,7.55,7.62),(32.65,36.2,12.22,12.3)): UP.append(box(x0,x1,y0,y1,U0,U0+.5,ST2))
for y in(7.38,10.2): UP.append(box(32.22,32.3,y,y+.22,U0,19.4,ST2)); UP.append(box(32.65,32.73,y,y+.22,U0,19.4,ST2))
UP.append(box(32.22,32.3,7.38,10.42,19.25,19.5,ST2))
fu(39.6,44.5,14.7,21.2,.3,1,SO); fu(39.55,44.55,14.65,21.1,1,2,W,.2); fu(39.5,44.6,14.6,17.6,1.6,2.12,W,.15); fu(39.55,44.55,14.62,15.9,1.65,2.18,BR0:=mat('throw',(.45,.2,.13)),.1)
fu(37.8,39.2,20.2,21.5,0,1.8,C); fu(44.9,46.3,20.2,21.5,0,1.8,C)
fu(44.9,46.9,11.5,15.2,2.35,2.5,C); fu(45,46.8,11.55,11.65,0,2.35,C); fu(45,46.8,15.05,15.15,0,2.35,C); fu(43.6,45,12.6,14.1,1.4,1.6,SO,.1); fu(43.5,43.65,12.6,14.1,1.5,2.9,SO,.05)
for x in(43.7,44.85):
    for y in(12.7,13.95): fu(x,x+.07,y,y+.07,0,1.4,C)
# second bedroom
fu(16.2,16.5,13.2,18.8,0,3.6,C); fu(16.5,23,13.5,18.5,.3,1,C); fu(16.5,22.9,13.45,18.55,1,2,W,.2); fu(19.4,22.95,13.4,18.6,1.6,2.12,W,.15); fu(16.2,17.6,19,20.6,0,1.8,C)
for o in UP:
    if o: o.visible_shadow=False; o.visible_diffuse=False
for o in CL: o.visible_shadow=False; o.visible_diffuse=False
for i in range(11): box(36.25,36.3,2.5+i*.44,2.54+i*.44,0,3.4,K)
box(36.2,36.35,2.3,7.2,3.4,3.5,K); wallx(36.2,0,2.4); EC=box(36.6,41.7,.5,2.3,0,8.5,C)
# living / dining
box(5.8,14.8,13.7,15.2,0,1.9,C); box(7.6,12.9,13.4,15.2,0,H,W); box(8.2,12.3,13.35,13.42,2,3.5,K)
# light
w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.93,.96,1,1); w.node_tree.nodes['Background'].inputs[1].default_value=1
sun=bpy.data.lights.new('s','SUN'); sun.energy=1.6; sun.angle=.05; so=bpy.data.objects.new('s',sun); so.rotation_euler=(math.radians(52),0,math.radians(-60)); S.collection.objects.link(so)

BR=mat('brick',(.23,.10,.07)); SD=mat('siding',(.05,.053,.06)); RF=mat('roof',(.05,.05,.055)); ST=mat('stucco',(.86,.86,.84)); WD=mat('soffit',(.58,.27,.12)); CO=mat('conc',(.55,.55,.54)); TR=mat('tree',(.06,.10,.07))
GL=mat('warm',(.95,.80,.58)); GL.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value=(1,.75,.45,1); GL.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=.45
def poly(v,f,m):
    me=bpy.data.meshes.new('p'); me.from_pydata(v,[],f); o=bpy.data.objects.new('p',me); S.collection.objects.link(o); me.materials.append(m); return o
def ext(Y,paul):
    n0=len(S.collection.objects)
    def b(x0,x1,y0,y1,z0,z1,m): p,q=sorted((Y(y0),Y(y1))); return box(x0,x1,p,q,z0,z1,m)
    up=[]
    b(0,45.2,0.02,21.98,-2.3,-.05,ST); b(42.2,47.42,0,11,-2.3,-.05,CO)
    # brick entry with arch
    arc=[(5.5-3.5*math.cos(a*math.pi/28),8.7+3.5*math.sin(a*math.pi/28)) for a in range(29)]
    pr=[(0,-2.3),(2,-2.3)]+arc+[(9,-2.3),(11,-2.3),(11,11.6),(5.5,18),(0,11.6)]; n=len(pr)
    L=[(0,1,2,n-1) ,(n-4,n-5,n-6,n-3)]; cap=[(i,i+1,n-2 if 0 else (n-1 if i<16 else n-3)) for i in range(2,n-6)]+[(n-1,16,n-3),(n-1,n-3,n-2)]
    v=[(47.5,Y(y),z) for y,z in pr]+[(46,Y(y),z) for y,z in pr]
    up.append(poly(v,L+cap+[tuple(i+n for i in f) for f in L+cap]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)],BR))
    v=[(x,Y(y),z) for x in(42.2,46) for y,z in arc]; up.append(poly(v,[(i,i+1,i+30,i+29) for i in range(28)],WD))
    up+=[b(42.2,46,0,2,8.7,8.8,WD),b(42.2,46,9,11,8.7,8.8,WD),b(42.2,46,0,.6,8.7,11.6,BR),b(42.12,42.25,0,11,8,12.4,ST)]
    b(42.3,46,.16,.28,3.4,3.5,K)
    for x in(42.4,): b(44.9,45.2,5.35,5.65,8.6,10,GL); b(45,45.05,5.48,5.52,10,12.2,K)
    # roofs
    def slope(p,th=.45,m=RF): q=[(x,Y(y),z) for x,y,z in p]; return poly(q+[(x,y,z-th) for x,y,z in q],[tuple(range(len(p))),tuple(range(len(p),2*len(p)))]+[(i,(i+1)%len(p),(i+1)%len(p)+len(p),i+len(p)) for i in range(len(p))],m)
    up+=[slope([(42.25,-.7,11.1),(48.5,-.7,11.1),(48.5,5.5,18.4),(42.25,5.5,18.4)]),slope([(42.25,11.7,11.1),(48.5,11.7,11.1),(48.5,5.5,18.4),(42.25,5.5,18.4)])]
    up+=[slope([(42.3,9,20.5),(48.5,9,20.5),(48.5,16.5,29.3),(42.3,16.5,29.3)]),slope([(18,9.9,21.56),(42.3,9.9,21.56),(42.3,16.5,29.3),(18,16.5,29.3)]),slope([(-2,24,20.5),(48.5,24,20.5),(48.5,16.5,29.3),(-2,16.5,29.3)])]
    up+=[slope([(44.2,-2,20.5),(44.2,16.5 if paul else 11,20.5),(20,16.5 if paul else 11,28.5),(20,4.9,28.5)]),slope([(44.2,-2,20.5),(20,4.9,28.5),(-3,-2,20.5)])]
    # upper floor
    fr=SD if paul else ST
    up+=[] if not paul else [b(0,42.2,0,11.01,10.35,20.3,ST),b(0,45.3,11,22,10.35,20.3,ST)]
    up+=[b(42.2,42.3,0,11,10.35,20.3,SD),*([b(45.2,47.4,11,22,10,20.3,ST),b(47.4,47.5,11,22,10,20.3,fr)] if paul else [b(45.2,47.4,11,22,10,10.09,ST),b(42.3,47.4,10.85,10.9,10,20.3,ST),b(42.3,47.4,22,22.05,10,20.3,ST),b(47.4,47.5,10.85,12.9,10,20.3,fr),b(47.4,47.5,20.2,22.05,10,20.3,fr),b(47.4,47.5,12.9,20.2,10,12.8,fr),b(47.4,47.5,12.9,20.2,19.2,20.3,fr)])]
    up.append(poly([(47.5,Y(11),20.3),(47.5,Y(22),20.3),(47.5,Y(16.5),28.6)],[(0,1,2)],fr)); up.append(b(47.5,47.55,16.25,16.75,21.4,26.2,K))
    def win(x,y0,y1,z0,z1,g):
        o=[b(x,x+.04,y0,y1,z0,z1,g)] if g else []
        for i in range(4): c=y0+(y1-y0)*i/3; o.append(b(x,x+.16,c-.1,c+.1,z0-.1,z1+.1,K))
        for z in(z0,z0+(z1-z0)*.22,z1): o.append(b(x,x+.16,y0,y1,z-.1,z+.1,K))
        return o
    w3=win(47.5,12.9,20.2,12.8,19.2,GL); up+=w3
    if not paul: globals()['PANE']=w3[0]
    win(45.2,12.9,20.2,1.6,8,GL if paul else None)
    for z0,z1,m in((1.5,1.6,K),(-2.3,1.5,BR)): b(45.2,45.35 if m is BR else 45.45,11,22,z0,z1,m)
    b(45.2,45.3,11,12.9,1.6,10,SD); b(45.2,45.3,20.2,22,1.6,10,SD); b(45.2,45.3,12.9,20.2,8,10,SD)
    # steps, rails, walk
    for i in range(4): b(47.5,48.7+i*1.1,2-i*.02,9+i*.02,-2.3,-.55-i*.45,CO)
    b(51,78,3.2,7.8,-2.3,-2.24,CO)
    for y in(2.1,8.9):
        v=[(47.6,Y(y+d),3.1+e) for d in(0,.1) for e in(0,.12)]+[(51.8,Y(y+d),.7+e) for d in(0,.1) for e in(0,.12)]
        poly(v,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],K); b(47.6,47.7,y,y+.1,0,3.1,K); b(51.7,51.8,y,y+.1,-2.3,.7,K)
    if paul:
        b(0,42.1,0,22,0,10.4,ST); b(42,45.1,11.2,22,0,10.4,ST); b(42.15,42.22,4.6,8.1,0,8,K); b(42.15,42.2,3,4.4,0,8,GL)
    for o in up:
        o.visible_shadow=False; o.visible_diffuse=False
ext(lambda y:y,False); ext(lambda y:52-y,True)
box(78,84,-70,125,-2.3,-2.2,CO); box(88,140,-70,125,-2.35,-2.28,mat('road',(.42,.43,.45)))
box(-75,-55,-6,15,-2.3,9,ST); poly([(-54,-8,9),(-54,17,9),(-54,4.5,18),(-76,-8,9),(-76,17,9),(-76,4.5,18)],[(0,1,2),(3,4,5),(0,2,5,3),(1,2,5,4)],SO)
def cone(x,y,r,h):
    n=10; poly([(x+r*math.cos(i*2*math.pi/n),y+r*math.sin(i*2*math.pi/n),-1.6) for i in range(n)]+[(x,y,h)],[(i,(i+1)%n,n) for i in range(n)],TR)
box(42.2,42.24,-.02,3,0,10.2,ST); box(42.2,42.24,8.1,11.2,0,10.2,ST); box(21.38,25.72,7.2,7.23,0,H,W); box(42,44.7,11.7,21.5,0,.02,F)
box(21.35,21.4,0,7.24,0,H,W); box(34.82,42,11.19,21.5,0,.02,F)
gr=mat('ground2',(.30,.36,.14)); box(140,1500,-1200,1200,-26,-25,gr); box(330,362,-1200,1200,-25,-24.4,mat('hwy',(.20,.20,.21)))
# front door on its hinge
DR=box(-.09,.09,-3.45,0,0,8,K); hd=box(.12,.2,-3.1,-3.02,2,6,mat('pull',(.55,.54,.52))); hd.parent=DR; hd2=box(-.2,-.12,-3.1,-3.02,2,6,mat('pull2',(.55,.54,.52))); hd2.parent=DR; DR.location=(42.4,8.05,0)
import json; CAM=json.load(open('cp/cam60.json'))
def frame(i):
    PANE.hide_render=i>500
    for h_ in GS: h_.hide_render=i<700
    for h_ in HG: h_.hide_render=not 700<i<1200
    x,y,z,yw,pt=CAM[i]; u=max(0,min(1,(i*.4-92)/50)); u=u*u*(3-2*u); u=0 if i>700 else u; DR.rotation_euler=(0,0,-math.radians(138)*u)
    co.location=(x,y,z); co.rotation_euler=Vector((math.cos(yw)*math.cos(pt),math.sin(yw)*math.cos(pt),math.sin(pt))).to_track_quat('-Z','Y').to_euler(); cam.angle=math.radians(72)
cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); S.collection.objects.link(co); S.camera=co; cam.clip_start=.05; cam.sensor_width=36

cam.clip_end=1600
DKW=mat('darkwood',(.045,.036,.032)); DKP=mat('darkpanel',(.036,.029,.026))
_d=open('cp/detail_s.py').read(); _a="for a,b,p in((36.62,39.15,38.95)"; assert _d.count(_a)==1
_i=_d.rindex("False)",0,_d.index(_a)); _d=_d[:_i]+"False,DKW)"+_d[_i+6:]; _l=_d.split('\n'); _j=[i for i,x in enumerate(_l) if x.startswith('ec=(')][0]; _l[_j]='_o=(CP,OD); CP=DKP; OD=BK\n'+_l[_j]+'\nCP,OD=_o'; _d='\n'.join(_l); exec(_d)
EC.data.materials[0]=DKW
def skirt(ax,p0,p1,pts):
    n=len(pts); v=[((u,p,z) if ax=='y' else (p,u,z)) for p in(p0,p1) for u,z in pts]
    poly(v,[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],ST2)
skirt('y',.45,.6,[(36.2,2.5),(36.2,3),(33.36,3),(24.99,9.25),(21.94,9.25),(21.94,8.75),(24.99,8.2),(33,2.4)])
skirt('x',21.9,22.02,[(.6,8.75),(.6,9.25),(3.93,9.25),(7.15,11.65),(7.15,11.1),(4.64,8.75)])
RS=mat('riser',(.86,.85,.82)); e=.012
for i in range(3): z=.625*(i+1); box(32.66,36.2,7.15-.84*i,7.15-.84*i+e,z-.625,z-.11,RS); box(36.2,36.2+e,7.15-.84*(i+1),7.15-.84*i,0,z-.11,RS)
box(32.66,36.2,4.63,4.63+e,1.875,2.39,RS); box(36.2,36.2+e,.5,4.63,0,2.39,RS)
for i in range(9): x=32.66-.837*i; z=.625*(i+5); box(x,x+e,.5,4.6,z-.625,z-.11,RS)
box(25.13,25.13+e,.5,4.6,8.125,8.64,RS)
for i in range(4): y=4.64+.84*i; z=.625*(i+15); box(21.9,25.2,y-e,y,z-.625,z-.11,RS)
GS=[box(42.05,42.3,4.56,4.7,0,8.05,K),box(42.05,42.3,4.56,8.05,7.9,8.06,K)]
HG=[box(146,152,-90,140,-2.3,9,LF),box(150,160,-90,140,-2.3,22,LW)]

for x in(21.4,26.3): tube([(x,14,6.6),(x,14,H)],.02,K,6); lathe(x,14,[(.3,6.2),(.42,6.26),(.45,6.4),(.42,6.55),(.28,6.62),(.05,6.64)],K,n=32); mesh([(x+.27*math.cos(-a*math.pi/12),14+.27*math.sin(-a*math.pi/12),6.195) for a in range(24)],[tuple(range(24))],LT); lathe(x,14,[(.2,H-.06),(.2,H)],K,n=20)
S.render.engine='BLENDER_WORKBENCH'; S.view_settings.view_transform='Standard'
for m in bpy.data.materials:
    b=m.node_tree.nodes['Principled BSDF']; c=list(b.inputs['Base Color'].default_value); m.diffuse_color=(*c[:3],b.inputs['Alpha'].default_value); m.roughness=.9
GL.diffuse_color=(.33,.39,.45,1)
w.color=(.42,.63,.90); h=S.display; h.render_aa='8'; h.light_direction=(-.45,-.35,.82); h.shadow_shift=.1; g=h.shading

bpy.context.view_layer.update()
for o in S.objects:
    if o.type!='MESH' or not o.data.materials: continue
    m=o.data.materials[0]
    if m==G and o.data.vertices[0].co.y<23.2: o.hide_render=True; continue
    c=m.diffuse_color; me=o.data; at=me.color_attributes.new('Col','FLOAT_COLOR','CORNER'); me.color_attributes.active_color=at; me.color_attributes.render_color_index=0; R3=o.matrix_world.to_3x3()
    T_=TINT.get(me.name)
    for p in me.polygons:
        n=(R3@p.normal).normalized()
        if m in(RF,TR) and n.z<0 and len(p.vertices)<5 and m==RF: n=-n if n.z>-.2 else n
        k=.68+.30*max(n.z,0)+.18*max(-n.z,0)+.17*max(n.x,0)+.08*max(-n.x,0)+.24*max(-n.y,0)
        col=[min(1,(v**.86)*1.05*k) for v in c[:3]] if not T_ else [min(1,(v**.86)*1.05*k*T_[p.index]) for v in c[:3]]
        for l in p.loop_indices: at.data[l].color=(*col,1)
g.light='FLAT'; g.color_type='VERTEX'; g.show_shadows=False; g.show_cavity=True; g.cavity_type='WORLD'; g.cavity_ridge_factor=0; g.cavity_valley_factor=.9; h.matcap_ssao_distance=2.5; h.matcap_ssao_samples=24; g.show_specular_highlight=False
S.render.resolution_x=int(ARG[2]); S.render.resolution_y=int(ARG[2])*9//16; S.render.image_settings.file_format='JPEG'; S.render.image_settings.quality=95

import numpy as np,math
r_,f_=ARG[3],int(ARG[1]); frame(f_)
for o in S.objects: o.hide_viewport=o.hide_render or (o.type=='MESH' and bool(o.data.materials) and o.data.materials[0] is not None and o.data.materials[0].name.split('.')[0] in('glass','sheer'))

from mathutils.bvhtree import BVHTree
V_=[];Fc=[];Fi=[];mats=[]; M_=co.matrix_world.copy()
bpy.context.view_layer.update(); M_=co.matrix_world.copy()
for o in S.objects:
    if o.type!='MESH' or o.hide_viewport: continue
    b_=len(V_); mw=o.matrix_world; V_+=[mw@v.co for v in o.data.vertices]; k=len(mats); mats.append((o.name,o.data.materials[0].name if o.data.materials and o.data.materials[0] else '-'))
    for p in o.data.polygons: Fc.append([b_+v for v in p.vertices]); Fi.append(k)
T_=BVHTree.FromPolygons(V_,Fc); W_,H_=960,540; O_=M_.translation; R_=M_.to_3x3(); t_=math.tan(cam.angle/2)
P_=np.zeros((H_,W_,3),'f'); N_=np.zeros((H_,W_,3),'f'); I_=np.full((H_,W_),-1,'i4'); D_=np.zeros((H_,W_),'f')
for y in range(H_):
    for x in range(W_):
        d=R_@Vector(((2*(x+.5)/W_-1)*t_,(1-2*(y+.5)/H_)*t_*H_/W_,-1)); d.normalize(); l,n,fi,ds=T_.ray_cast(O_,d)
        if l is not None: P_[y,x]=l; N_[y,x]=n; I_[y,x]=Fi[fi]; D_[y,x]=ds
np.savez_compressed(f'web/geo_{r_}.npz',P=P_,N=N_,I=I_,D=D_,mats=np.array(mats),O=np.array(O_),R=np.array(R_)); print(r_,len(mats),flush=True)
