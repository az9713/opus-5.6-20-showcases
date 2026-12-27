"""Step 1: each 8K HDRI -> cache/<name>_light.hdr (1024x512, sun removed: a sun lamp replaces it) + cache/<name>_back.hdr (sharp crop for camera rays, max 2048 px)."""
import os; os.environ['OPENCV_IO_ENABLE_OPENEXR']='1'
import cv2,numpy as np,json
B={'overcast_soil_puresky':None,'table_mountain_1_puresky':None,'kloofendal_48d_partly_cloudy_puresky':None}; out={}
for a in B:
    I=cv2.imread(f'dl/{a}/{a}_8k.hdr',cv2.IMREAD_UNCHANGED).astype('f4'); H,W=I.shape[:2]; L=I.mean(2); j,i=np.unravel_index(cv2.GaussianBlur(L,(0,0),4).argmax(),L.shape)
    s=dict(sun_az=(i+.5)/W*360-180,sun_el=90-(j+.5)/H*180,peak=float(L.max()),median=float(np.median(L[:H//2]))); out[a]=s; print(a,W,H,s)
    I=np.minimum(I,40*s['median']); cv2.imwrite(f'cache/{a}_light.hdr',cv2.resize(I,(1024,512),interpolation=cv2.INTER_AREA))
    V=cv2.resize(I[:H//2+200],(1600,1600*(H//2+200)//W)); V=np.clip(V/s['median']*.35,0,1)**(1/2.2)*255; cv2.imwrite(f'out/_{a}.jpg',V)
json.dump(out,open('cache/sky.json','w'))
# sharp crops: name -> (az0, az1, el0, el1) in degrees, az = 0..360 from the left edge of the image
C={'overcast_soil_puresky':(155,245,-4,31),'table_mountain_1_puresky':(150,240,-4,31),'kloofendal_48d_partly_cloudy_puresky':(150,240,-4,31)}
for a,(a0,a1,e0,e1) in C.items():
    I=cv2.imread(f'dl/{a}/{a}_8k.hdr',cv2.IMREAD_UNCHANGED).astype('f4'); H,W=I.shape[:2]; K=np.minimum(I[int((90-e1)/180*H):int((90-e0)/180*H),int(a0/360*W):int(a1/360*W)],40*out[a]['median']); K=cv2.resize(K,(2048,int(K.shape[0]*2048/K.shape[1]))); cv2.imwrite(f'cache/{a}_back.hdr',K)
    out[a]['crop']=dict(az0=a0,az1=a1,el0=int((90-e1)/180*H)*-180/H+90,el1=0); out[a]['crop'].update(el1=90-int((90-e1)/180*H)/H*180,el0=90-int((90-e0)/180*H)/H*180); print(a,K.shape)
json.dump(out,open('cache/sky.json','w'))
