# Clip 1 -> 2: hide the ~20 px sideways jump at the join by easing it in/out over ~36 frames each side (tiny matching zoom hides the borders).
import cv2,os,shutil,numpy as np
os.makedirs('cp/jh_pre',exist_ok=True); J=np.array([-13.,-14.5])
for i in range(60,134):
    p=f'cp/jh/{i:04d}.jpg'; b=f'cp/jh_pre/{i:04d}.jpg'
    if not os.path.exists(b): shutil.copy(p,b)
    a=(i-59)/37 if i<=96 else (134-i)/37; a=a*a*(3-2*a); d=(J if i<=96 else -J)/2*a; s=1+2*np.abs(J/2/np.array([1920,1080])).max()*a*1.02
    M=np.float32([[s,0,960*(1-s)+d[0]],[0,s,540*(1-s)+d[1]]]); o=cv2.warpAffine(cv2.imread(b),M,(1920,1080),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE); cv2.imwrite(p+'.t.jpg',o,[1,98]); os.replace(p+'.t.jpg',p)
