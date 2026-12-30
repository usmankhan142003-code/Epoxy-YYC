import torch,numpy as np,cv2,sys
from transformers import AutoModelForDepthEstimation
m=AutoModelForDepthEstimation.from_pretrained('dep').eval();torch.set_num_threads(4)
for n in sys.argv[1:]:
    a=cv2.cvtColor(cv2.imread(f'gen/{n}.png'),4).astype('f')/255;i=cv2.resize(a,(1218,686),interpolation=3)
    x=torch.from_numpy(((i-[.485,.456,.406])/[.229,.224,.225]).astype('f')).permute(2,0,1)[None]
    with torch.inference_mode():d=m(x).predicted_depth[0].numpy()
    np.save(f'zp/{n}_mono.npy',cv2.resize(d,(1360,765),interpolation=2).astype('f'));print(n,d.shape,d.min(),d.max(),flush=True)
