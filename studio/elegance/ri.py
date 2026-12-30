import sys,cv2,numpy as np,torch,time
sys.path.insert(0,'rf/m')
from rife.IFNet_HDv3 import IFNet
dv=torch.device('cpu');N=IFNet(dv);sd=torch.load('rf/m/vsrife/flownet.pkl',map_location='cpu',weights_only=True)
r=N.load_state_dict({k.replace('module.',''):v for k,v in sd.items()},False);N.eval()
def T(a):return torch.nn.functional.pad(torch.from_numpy(a.astype('f')/255).permute(2,0,1)[[2,1,0]][None],(0,-a.shape[1]%128,0,-a.shape[0]%128))
@torch.inference_mode()
def mid(a,b,t):
    h,w=a.shape[:2];o=N(torch.cat((T(a),T(b)),1),t,[8,4,2,1])[2][3][0,:,:h,:w];return (o[[2,1,0]].permute(1,2,0).numpy()*255).clip(0,255).round().astype('u1')
