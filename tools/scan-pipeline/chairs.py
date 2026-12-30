import numpy as np,cv2,json
from scipy import ndimage as nd
T=np.load('mp/F0.npy');c=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);A=np.linalg.norm(c,axis=1)/2;nz=np.abs(c[:,2])/np.maximum(2*A,1e-12);z=T[:,:,2].mean(1)
n=np.ceil(A/1e-4*1.5).astype(int)+2;i=np.repeat(np.arange(len(T)),n);r=np.random.default_rng(0).random((len(i),2));m=r.sum(1)>1;r[m]=1-r[m];a=T[i];P=a[:,0]+r[:,:1]*(a[:,1]-a[:,0])+r[:,1:]*(a[:,2]-a[:,0])
g=.015;lo=P.min(0)[:2]-.3;W=tuple(((P.max(0)[:2]-lo+.3)/g).astype(int))
def grid(s):
    M=np.zeros(W,np.uint8);q=((P[s,:2]-lo)/g).astype(int);M[q[:,0],q[:,1]]=1;return M
s=(nz[i]>.8)&(P[:,2]>.36)&(P[:,2]<.52);M=cv2.morphologyEx(grid(s),cv2.MORPH_CLOSE,np.ones((7,7),np.uint8))
E=cv2.erode(M,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(11,11)));L,k=nd.label(E);out=[]
Zs=np.full(W,0.);q=((P[s,:2]-lo)/g).astype(int);Zs[q[:,0],q[:,1]]=P[s,2]
for j in range(1,k+1):
    xy=np.argwhere(L==j).astype(np.float32)
    if len(xy)*g*g<.03:continue
    (cx,cy),(w,h),an=cv2.minAreaRect(xy);w=w*g+.14;h=h*g+.14
    if not(.28<w<.62 and .28<h<.62) or len(xy)*g*g/max((w-.14)*(h-.14),1e-6)<.55:continue
    zz=Zs[L==j];zz=zz[zz>0];t=np.radians(an);u=np.array([np.cos(t),np.sin(t)]);v=np.array([-u[1],u[0]]);C=np.array([cx,cy])*g+lo+g/2
    uu=(C-[8,0])@[.6526,-.7577];vv=(C-[8,0])@[-.7577,-.6526]
    if -1<uu<10 and -1<vv<1.4:continue
    out.append([[round(float(x),3) for x in [*(C+a*u*(w/2-.03)+b*v*(h/2-.03))]] for a,b in((1,1),(1,-1),(-1,-1),(-1,1))]+[round(float(np.median(zz)),3)])
print(len(out),'seats');json.dump(out,open('app/ph/seats.json','w'),separators=(',',':'))
r2=[o for o in out if o[0][0]<7 and o[0][1]>-8 and o[0][1]<.5];print('room 2',len(r2),r2[:3])
