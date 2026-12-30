import hdlib as H
from prfill import *
def mir(o,poly,seam,strip,unit):
    s=o.shape[0]/unit;m=np.zeros(o.shape[:2],np.uint8);cv2.fillPoly(m,[np.round(np.array(poly)*s).astype(np.int32)],255);n=o.shape[1];x=np.arange(n);sx=np.clip(2*seam*s-x,0,n-1).astype(int);g=o[:,sx].astype(np.float32)
    a,b=[int(c*s) for c in strip];A,B=int((2*seam-strip[1])*s),int((2*seam-strip[0])*s)
    q=(o[:,a:b].astype(np.float32).mean(1)-o[:,A:B].astype(np.float32).mean(1));q=cv2.GaussianBlur(q[:,None],(1,0),0,sigmaY=25*s) if False else cv2.blur(q[:,None],(1,int(50*s)|1));g+=q
    al=cv2.GaussianBlur(m,(0,0),5*s).astype(np.float32)[...,None]/255;return (o*(1-al)+g*al).clip(0,255).astype(np.uint8),m
v=(33,180-1990/2321*360,20-190/319*49.5-6,60);s=2048;a=cv2.imread('det/orig/t33.jpg');F=[a[i//3*s:(i//3+1)*s,i%3*s:(i%3+1)*s] for i in range(6)]
import prfill;N=prfill.N=2700
o=look(33,F,dirs(*v[1:],N,N));g,m=mir(o,[(518,205),(560,205),(566,335),(642,345),(636,480),(622,612),(550,612),(530,560),(480,555),(488,340),(515,335)],436.5,(445,475),900)
al=cv2.GaussianBlur(cv2.dilate(m,np.ones((61,61),np.uint8)),(0,0),8);W=dict(tocube(v,al,s,1))
for i,c in tocube(v,g,s,cv2.INTER_CUBIC):
    w=W[i].astype(np.float32)[...,None]/255
    if w.max():F[i][:]=(F[i]*(1-w)+c*w+.5).clip(0,255).astype(np.uint8)
im=Image.fromarray(a[...,::-1]);im.save('app/ph/t33.jpg',quality=88,optimize=True)
for z,q,nm in((1024,84,'t33s'),(1536,82,'p33'),(1024,78,'p33s')):
    O=Image.new('RGB',(z*3,z*2))
    for i in range(6):O.paste(im.crop((i%3*s,i//3*s,(i%3+1)*s,(i//3+1)*s)).resize((z,z),3),(i%3*z,i//3*z))
    O.save(f'app/ph/{nm}.jpg',quality=q,optimize=True)
r=cv2.resize(cv2.imread('det/el_before.jpg'),(1280,1280),interpolation=cv2.INTER_CUBIC)
g2,m2=mir(r,[(410,145),(446,145),(450,195),(465,290),(458,380),(453,436),(440,440),(390,458),(355,458),(366,380),(385,300),(408,240)],317,(325,350),640)
H.paint((33,-128,-15,60),g2,cv2.dilate(m2,np.ones((25,25),np.uint8)))
