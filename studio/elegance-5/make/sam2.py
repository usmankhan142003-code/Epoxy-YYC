# points are in 1920x1080; each entry is one object: ([[x,y,label],...])
import torch,cv2,numpy as np,time,json,sys
from transformers import Sam2Model
torch.set_num_threads(4); m=Sam2Model.from_pretrained('sam').eval(); F={'k':241,'l':312,'t':616,'u':712,'m':783,'b':869}
J=json.load(open(sys.argv[1])); 
for r,els in J.items():
    im=cv2.imread(f"../cp/jh/{F[r]:04d}.jpg"); x=cv2.resize(im,(1024,1024),interpolation=cv2.INTER_AREA)[:,:,::-1]/255.; x=torch.tensor(((x-[.485,.456,.406])/[.229,.224,.225]).transpose(2,0,1)[None].astype('f'))
    with torch.inference_mode():
        emb=m.get_image_embeddings(x); vis=im.copy(); rng=np.random.default_rng(1)
        for e,objs in els.items():
            U=np.full((1080,1920),-20,'f')
            for o in objs:
                p=torch.tensor([[[[a*1024/1920,b*1024/1080] for a,b,_ in o]]],dtype=torch.float32); l=torch.tensor([[[c for *_,c in o]]],dtype=torch.int32)
                y=m(image_embeddings=emb,input_points=p,input_labels=l,multimask_output=len(o)==1); s=y.iou_scores[0,0]; k=int(s.argmax()); U=np.maximum(U,cv2.resize(y.pred_masks[0,0,k].numpy(),(1920,1080),interpolation=cv2.INTER_CUBIC)); print(r,e,o[0],round(float(s[k]),2),end='; ')
            np.save(f'sm_{r}_{e}.npy',U.astype('f2')); c=rng.integers(0,255,3); vis[U>0]=(.4*vis[U>0]+.6*c).astype('u1')
            for o in objs:
                for a,b,q in o: cv2.circle(vis,(a,b),7,(0,255,0) if q else (0,0,255),-1)
    cv2.imwrite(f'sv_{r}.jpg',cv2.resize(vis,(1280,720),interpolation=3)); print()
