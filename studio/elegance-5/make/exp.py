import cv2,pickle,numpy as np,json,sys
D='/home/user/Epoxy-YYC/studio/elegance-5/'; FR={'k':626,'l':802,'t':1562,'u':1800,'m':1978,'b':2190}; J={}; Q=[cv2.IMWRITE_WEBP_QUALITY]
LOOK={0:{},1:dict(cab=1,stone=2,metal=2,fire=1,floor=1,wall=1,drape=1,tile=1),2:dict(cab=2,metal=2,fire=2,floor=2,win=2,wall=2,drape=2,tile=2),3:dict(cab=3,stone=3,metal=3,fire=3,win=1,wall=3,drape=3,tile=3)}
ORD=['floor','stone','tile','fire','cab','wall','drape','win','metal']
for r in sys.argv[1]:
    O=pickle.load(open(f'out/{r}.pkl','rb')); I=cv2.imread(f'../cp/r60v/{FR[r]:04d}.jpg'); J[r]={}
    cv2.imwrite(f'{D}rooms/d/{r}.webp',I,Q+[88]); cv2.imwrite(f'{D}rooms/p/{r}.webp',cv2.resize(I,(1280,720),interpolation=3),Q+[86])
    mp=np.zeros((1080,1920),'u1')
    for k in ORD:
        ks=[o for o in(1,2,3) if (k,o) in O]
        if not ks: continue
        A=np.max([O[(k,o)][1] for o in ks],0); mp[A>.5]=(ORD.index(k)+1)*25; ys,xs=np.where(A>.01); x0,y0=xs.min()//3*3,ys.min()//3*3; x1,y1=min(1920,-(-(xs.max()+1)//3)*3),min(1080,-(-(ys.max()+1)//3)*3); J[r][k]=[int(v) for v in(x0,y0,x1-x0,y1-y0)]+[len(ks)]
        for o in ks:
            c,a=O[(k,o)]; c=np.clip(c,0,1); w=cv2.dilate((a>.004).astype('u1'),np.ones((9,9)))>0; z=np.dstack([np.where(w[...,None],c,cv2.blur(c,(9,9)))*255,a*255])[y0:y1,x0:x1]; z=np.uint8(np.round(np.clip(z,0,255)))
            cv2.imwrite(f'{D}rooms/d/{r}-{k}-{o}.webp',z,Q+[80]); cv2.imwrite(f'{D}rooms/p/{r}-{k}-{o}.webp',cv2.resize(z,((x1-x0)*2//3,(y1-y0)*2//3),interpolation=3),Q+[78])
    cv2.imwrite(f'{D}rooms/{r}-map.png',cv2.resize(mp,(320,180),interpolation=0))
    for L,s in LOOK.items():
        z=I/255.
        for k in ORD:
            if s.get(k) and (k,s[k]) in O: c,a=O[(k,s[k])]; z=z*(1-a[...,None])+c*a[...,None]
        cv2.imwrite(f'{D}gallery/{r}{L}.webp',np.uint8(np.clip(z,0,1)*255+.5),Q+[84])
json.dump(J,open(f'lay_{sys.argv[1]}.json','w'))
