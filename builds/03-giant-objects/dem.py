"""Step 0a: elevation tiles (AWS Terrain Tiles, terrarium PNG) -> dl/dem-<area>/<level>.npz. python dem.py"""
import math,urllib.request,io,os,sys,numpy as np
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
# area: centre lat, lon, near half size km, near zoom, far half size km, far zoom
AREAS={'canyon':(36.800,-111.640,6,14,40,11),'autumn':(43.875,-72.810,5,14,24,11),'winter':(38.960,-106.990,5,14,24,11),'glacier':(46.500,8.040,8,13,36,11),'lake':(45.780,10.840,14,12,60,10)}
def tile(z,x,y,n=[0]):
    for k in range(4):
        try:
            r=urllib.request.Request(f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x}/{y}.png',headers={'User-Agent':'dem-extract/1.0'})
            t=np.asarray(Image.open(io.BytesIO(urllib.request.urlopen(r,timeout=60).read())).convert('RGB')).astype('f4'); return t[...,0]*256+t[...,1]+t[...,2]/256-32768
        except Exception as e: err=e
    raise err
if __name__=='__main__':
    for a,(lat,lon,h0,z0,h1,z1) in AREAS.items():
        os.makedirs(f'dl/dem-{a}',exist_ok=True)
        for lv,h,z in(('near',h0,z0),('far',h1,z1)):
            f=f'dl/dem-{a}/{lv}.npz'
            if os.path.exists(f): continue
            n=2**z; mpp=40075016.686*math.cos(math.radians(lat))/n/256; cx=(lon+180)/360*n; cy=(1-math.asinh(math.tan(math.radians(lat)))/math.pi)/2*n; r=h*1000/mpp/256
            X=range(int(cx-r),int(cx+r)+1); Y=range(int(cy-r),int(cy+r)+1)
            with ThreadPoolExecutor(8) as ex: T=list(ex.map(lambda q:tile(z,*q),[(x,y) for y in Y for x in X]))
            M=np.block([[T[j*len(X)+i] for i in range(len(X))] for j in range(len(Y))])
            np.savez_compressed(f,M=M,mpp=mpp,ox=(X[0]-cx)*256*mpp,oy=(cy-Y[0])*256*mpp); print(a,lv,M.shape,'m/px',round(mpp,2),M.min(),M.max(),flush=True)
