# depth and part ids for each photo, straight from the floor plan model
import sys,os
D='/home/user/Epoxy-YYC/studio/elegance/';fl=sys.argv[1];ZZ=sys.argv[2:];sys.argv=[D+'house.py',fl,'1','64']
src=open(D+'house.py').read();src=src[:src.index('for i in range(0,len(shots),8)')];__file__=D+'house.py';exec(compile(src,'h','exec'),globals())
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
bpy.context.view_layer.update();V=[[],[]];P=[[],[]];ID=[[],[]];N=[]
for i,o in enumerate(x for x in S.objects if x.type=='MESH'):
    vs=[o.matrix_world@v.co for v in o.data.vertices];lo=[min(v[k] for v in vs) for k in range(3)];hi=[max(v[k] for v in vs) for k in range(3)];m=o.data.materials[0].name if o.data.materials else ''
    if m=='glass' and True: continue
    soft=(m in('soft','leaf') or len(o.modifiers)>0 or (m=='dark' and hi[0]-lo[0]<.12 and hi[1]-lo[1]<.12 and hi[2]<2.4)) and hi[2]>.06
    N.append((m,soft,lo,hi));k=len(N)-1
    for j in((0,) if soft else (0,1)):
        b=len(V[j]);V[j]+=vs
        for p in o.data.polygons:P[j].append([b+q for q in p.vertices]);ID[j].append(k*8+p.index)
T=[BVHTree.FromPolygons(V[j],P[j]) for j in(0,1)];W_,H_=int(os.environ.get('RW','1360')),int(os.environ.get('RW','1360'))*9//16
for a in range(0,len(ZZ),8):
    pose(*map(float,ZZ[a+1:a+8]));bpy.context.view_layer.update();M=co.matrix_world.copy();O=M.translation;R=M.to_3x3();f=.5/math.tan(cam.angle/2)
    iz=np.zeros((2,H_,W_),'f');idm=np.full((2,H_,W_),-1,'i4')
    for y in range(H_):
        for x in range(W_):
            d=R@Vector(((x+.5)/W_-.5,-((y+.5)/H_-.5)*H_/W_,-f)); L_=d.length;d=d/L_
            for j in(0,1):
                h,n,i,t=T[j].ray_cast(O,d)
                if h is not None:
                    iz[j,y,x]=L_/(t*f)
                    idm[j,y,x]=ID[j][i]
    np.savez_compressed(f'zp/{ZZ[a]}.npz',iz=iz,id=idm,cam=np.array([list(r) for r in M]),f=f,names=np.array([n[0] for n in N]),soft=np.array([n[1] for n in N]),lo=np.array([n[2] for n in N]),hi=np.array([n[3] for n in N]))
    print(ZZ[a],'ok',flush=True)
