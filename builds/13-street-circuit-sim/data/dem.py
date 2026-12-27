# free elevation data: terrarium tiles (Mapzen / AWS open data)
import math,urllib.request,io,numpy as np
from PIL import Image
Z=15
def txy(lat,lon): n=2**Z; return (lon+180)/360*n,(1-math.asinh(math.tan(math.radians(lat)))/math.pi)/2*n
for n,(a,b,c,d) in {'harbour':(43.7270,7.4110,43.7460,7.4340),'marina':(1.2820,103.8450,1.2990,103.8690)}.items():
    x0,y1=txy(a,b); x1,y0=txy(c,d); X=range(int(x0),int(x1)+1); Y=range(int(y0),int(y1)+1); M=np.zeros((256*len(Y),256*len(X)),'f4')
    for j,y in enumerate(Y):
        for i,x in enumerate(X):
            r=urllib.request.Request(f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{Z}/{x}/{y}.png',headers={'User-Agent':'dem-extract/1.0'})
            t=np.asarray(Image.open(io.BytesIO(urllib.request.urlopen(r,timeout=60).read())).convert('RGB')).astype('f4'); M[j*256:j*256+256,i*256:i*256+256]=t[...,0]*256+t[...,1]+t[...,2]/256-32768
    np.savez_compressed(f'data/{n}.dem.npz',M=M,x0=X[0],y0=Y[0],z=Z); print(n,M.shape,M.min(),M.max())
