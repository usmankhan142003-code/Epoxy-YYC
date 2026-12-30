# White guide model of the main floor (feet, from the plan) + walking camera.
# python walk.py out_dir start end step samples width | python walk.py out_dir still x y z tx ty tz hfov
import bpy, sys, math
from mathutils import Vector
a=sys.argv[1:]; out=a[0]
bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene
def mat(n,c,r=.8,alpha=None):
    m=bpy.data.materials.new(n); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=r
    if alpha: b.inputs['Alpha'].default_value=alpha
    return m
W=mat('wall',(.82,.82,.81)); F=mat('floor',(.60,.56,.50)); C=mat('cab',(.62,.56,.47)); T=mat('top',(.9,.9,.9),.4); K=mat('dark',(.12,.12,.13)); SO=mat('soft',(.74,.73,.70)); G=mat('glass',(.55,.68,.75),.1,.22); L=mat('leaf',(.32,.40,.30))
def box(x0,x1,y0,y1,z0,z1,m=W,bev=0):
    me=bpy.data.meshes.new('b'); v=[(x,y,z) for x in(x0,x1) for y in(y0,y1) for z in(z0,z1)]
    me.from_pydata(v,[],[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]); o=bpy.data.objects.new('b',me); S.collection.objects.link(o); me.materials.append(m)
    if bev: q=o.modifiers.new('b','BEVEL'); q.width=bev; q.segments=3
    return o
H=10.1; t=.5
# shell
box(-14,60,-14,36,-.5,-.02,mat('ground',(.86,.87,.88))); box(0,42.2,0,22,-.02,0,F); box(34.5,45.2,11.2,22,-.02,0,F); box(42.2,47.6,0,11,-.3,-.02,T)
ce=[box(0,42.2,0,22,H,H+.2),box(42.2,47.6,0,22,H,H+.2)]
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
box(38.3,41.8,8.0,8.15,0,8,K); box(41.8,42.1,3,3.1,0,8,K)
# glass office
box(37.3,41.7,11.2,11.24,0,8.9,G); box(34.8,41.7,11.17,11.27,8.9,9.05,K)
for x in (34.8,37.3,39.5,41.6): box(x,x+.1,11.17,11.27,0,9,K)
wally(11.1,34.8,41.7,[(34.81,41.69,0,9.05)]); box(37,42,16,18.3,2.4,2.5,C); box(39,40.6,14,15.6,1.4,3.3,SO,.2)
# kitchen
box(18.3,34.3,19.4,21.5,0,2.9,C); box(18.3,34.3,19.3,21.5,2.9,3.02,T); box(15.3,18.3,19.3,21.5,0,8,C); box(18.3,22.6,20.3,21.5,4.7,8,C); box(27,32.3,20.3,21.5,4.7,8,C)
box(23.1,26.5,19.9,21.5,5.6,H,W); box(22.8,26.8,19.1,21.4,0,3.05,K)
box(32.3,34.3,15.2,18.2,0,8,C); box(32.2,32.3,15.5,17.9,2.4,7,K); box(32.3,34.3,11.5,15.2,0,8,C); box(32.3,34.3,18.2,21.5,0,2.9,C)
for y in(13.3,): box(32.25,32.3,y,y+.04,0,8,K)
box(18.95,28.75,13.1,15.9,0,2.9,C); box(18.8,28.9,12,16,2.9,3.05,T); box(23,25.2,14.3,15.4,3.05,3.06,K)
for x in (20.2,22.7,25.2,27.6):
    box(x-.7,x+.7,11.2,12.5,2.1,2.25,F,.05); box(x-.7,x+.7,11.15,11.25,2.2,3.1,F,.05)
    for dx in(-.6,.5):
        for dy in(11.25,12.35): box(x+dx,x+dx+.08,dy,dy+.08,0,2.1,K)
for x in(21.4,26.3): box(x,x+.04,14,14.04,6.6,H,K); box(x-.35,x+.4,13.65,14.4,6.2,6.6,K,.15)
# stair block
wallx(21.4,0,7.2); wally(6.7,21.4,25.5); wallx(25.2,4.9,7.2); wally(4.6,25.5,32.6); box(25.7,32.3,4.9,6.9,0,H,W); box(25.7,32.3,6.9,6.95,.3,8,C); box(28.98,29.02,6.95,6.97,.3,8,K)
for i in range(4): box(32.7,36.2,4.7,7.2-i*.8,0,(i+1)*.6,C)
for i in range(13): box(25.7,36.2-i*.83,.5,4.7,2.4+i*.6,3+i*.6,C)
for i in range(11): box(36.25,36.3,2.5+i*.44,2.54+i*.44,0,3.4,K)
box(36.2,36.35,2.3,7.2,3.4,3.5,K); wallx(36.1,0,2.4); box(36.6,41.7,.5,2.3,0,8.5,C)
# living / dining
box(5.8,14.8,13.7,15.2,0,1.9,C); box(7.6,12.9,13.4,15.2,0,H,W); box(8.2,12.3,13.35,13.42,2,3.5,K)
box(4,13,3.4,12,0,.05,SO); box(5,12,1.6,4.6,.4,1.5,SO,.15); box(4.9,12.1,.95,2,.38,2.7,SO,.15); box(4.85,5.8,.93,4.7,.36,2.1,SO,.15); box(11.2,12.15,.93,4.7,.36,2.1,SO,.15); box(7,10,6.6,8.8,1,1.25,F,.1); box(7.4,9.6,7,8.4,0,1,F)
box(15.4,19.6,2.2,7,2.4,2.55,F,.05); box(17.2,17.8,3.4,5.8,0,2.4,F)
for x in(14.9,20.1):
    for y in(3.4,5.8): box(x-.6,x+.6,y-.6,y+.6,1.4,1.55,SO,.05); box(x-.6 if x<17 else x+.5,x-.5 if x<17 else x+.6,y-.6,y+.6,1.4,2.8,SO,.05)
box(1.2,2.1,13,13.9,0,1.2,T,.1)
for k in range(9): box(1.2+.3*math.cos(k*2.1),1.9+.4*math.cos(k*2.1),13.1+.4*math.sin(k*1.7)-.5,13.7+.4*math.sin(k*1.7),2+k*.42,2.4+k*.42,L,.15)
# light
w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.93,.96,1,1); w.node_tree.nodes['Background'].inputs[1].default_value=1
sun=bpy.data.lights.new('s','SUN'); sun.energy=1.6; sun.angle=.05; so=bpy.data.objects.new('s',sun); so.rotation_euler=(math.radians(52),0,math.radians(-60)); S.collection.objects.link(so)
cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); S.collection.objects.link(co); S.camera=co; cam.clip_start=.05; cam.sensor_width=36
# path: time, x,y, look x,y, look z, hfov
P=[(0,50.5,6.3,40,6.3,5.2,74),(1.6,43.6,6.3,30,7.4,5.2,78),(3,37.5,8.4,24,10,5.1,82),(4.4,30.2,9.4,20,12,4.9,86),(5.8,24.6,8,24.2,18,4.5,96),(7.6,24.3,7.8,24.3,18,4.4,96),(9.2,21,8.6,8,12.6,4.6,90),(10.6,17.3,8.8,2,9.8,4.5,86),(12,16.6,8.6,1,9.8,4.4,86)]
def at(tm):
    i=max(0,min(len(P)-2,next((k for k in range(len(P)-1) if tm<=P[k+1][0]),len(P)-2))); p1,p2=P[i],P[i+1]; p0,p3=P[max(0,i-1)],P[min(len(P)-1,i+2)]; u=(tm-p1[0])/(p2[0]-p1[0]); r=[]
    for k in range(1,7):
        d=p2[0]-p1[0]; m1=(p2[k]-p0[k])/max(.01,p2[0]-p0[0])*d; m2=(p3[k]-p1[k])/max(.01,p3[0]-p1[0])*d
        r.append((2*u**3-3*u*u+1)*p1[k]+(u**3-2*u*u+u)*m1+(-2*u**3+3*u*u)*p2[k]+(u**3-u*u)*m2)
    return r
def pose(x,y,z,tx,ty,tz,f): co.location=(x,y,z); co.rotation_euler=(Vector((tx,ty,tz))-co.location).to_track_quat('-Z','Y').to_euler(); cam.angle=math.radians(f)
if __name__=='__main__':
    S.render.engine='CYCLES'; S.cycles.use_denoising=True; S.cycles.max_bounces=5; S.view_settings.view_transform='Standard'; S.view_settings.exposure=.15
    if a[1]=='still':
        S.cycles.samples=48; S.render.resolution_x,S.render.resolution_y=1600,900; pose(*map(float,a[2:9])); S.render.filepath=out+'.png'; bpy.ops.render.render(write_still=True)
    else:
        s,e,st,sm,wd=map(int,a[1:6]); S.cycles.samples=sm; S.render.threads_mode='FIXED'; S.render.threads=1; S.render.resolution_x,S.render.resolution_y=wd,wd*9//16
        for f in range(s,e,st):
            x,y,tx,ty,tz,fv=at(f/12); pose(x,y,5.3,tx,ty,tz,fv); S.render.filepath=f'{out}/{f:03d}.png'; bpy.ops.render.render(write_still=True); print('F',f,flush=True)
