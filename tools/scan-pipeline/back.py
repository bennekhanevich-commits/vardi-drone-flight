import sys;sys.argv=sys.argv[:1]
import fill as F,numpy as np,cv2,os
from cases import *
by={}
for n in CASE:by.setdefault(CASE[n][0],[]).append(n)
from PIL import Image
for k,ns in by.items():
    a=cv2.imread(f'det/orig/t{k}.jpg');s=2048
    for n in ns:
        z=np.load(f'det/r_{n}.npz');al=(z['al'][...,0]*255).astype(np.uint8);A=F.tocube(n,al);B=F.tocube(n,z['b'],cv2.INTER_CUBIC)
        for i in A:
            w=A[i].astype(np.float32)[...,None]/255
            if w.max()==0:continue
            v=a[i//3*s:(i//3+1)*s,i%3*s:(i%3+1)*s];w=np.minimum(w*1.02,1);v[:]=(v*(1-w)+B[i]*w+.5).clip(0,255).astype(np.uint8)
    im=Image.fromarray(a[...,::-1]);im.save(f'app/ph/t{k}.jpg',quality=88,optimize=True)
    for z,q,nm in((1024,84,f't{k}s'),(1536,82,f'p{k}'),(1024,78,f'p{k}s')):
        o=Image.new('RGB',(z*3,z*2))
        for i in range(6):o.paste(im.crop((i%3*s,i//3*s,(i%3+1)*s,(i//3+1)*s)).resize((z,z),3),(i%3*z,i//3*z))
        o.save(f'app/ph/{nm}.jpg',quality=q,optimize=True)
    print(k,ns,flush=True)
