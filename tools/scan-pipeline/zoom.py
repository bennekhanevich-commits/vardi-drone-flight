import numpy as np,cv2
T=np.load('mp/R1.npy');cn=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);A=np.linalg.norm(cn,axis=1)/2;n=np.ceil(A/1e-4).astype(int)+2;ix=np.repeat(np.arange(len(T)),n);r=np.random.default_rng(0).random((len(ix),2));m=r.sum(1)>1;r[m]=1-r[m];a=T[ix];P=a[:,0]+r[:,:1]*(a[:,1]-a[:,0])+r[:,1:]*(a[:,2]-a[:,0])
S=np.load('mp/SP.npy');S=S[(S[:,2]>1.2)&(S[:,2]<1.5)]
def v(x0,x1,y0,y1,w=950):
    s=w/(x1-x0);h=int((y1-y0)*s);I=np.full((h,w,3),255,np.uint8)
    def put(p,c):
        q=(p[:,0]>x0)&(p[:,0]<x1)&(p[:,1]>y0)&(p[:,1]<y1);p=p[q];c=c[q] if hasattr(c,'shape') else c;I[(h-1-(p[:,1]-y0)*s).astype(int).clip(0,h-1),((p[:,0]-x0)*s).astype(int).clip(0,w-1)]=c
    o=np.argsort(P[:,2]);p=P[o];p=p[(p[:,2]>.1)&(p[:,2]<2.1)];put(p,cv2.applyColorMap((p[:,2]/2.1*255).astype(np.uint8)[:,None],cv2.COLORMAP_TURBO)[:,0]);put(S,(0,0,0))
    for g in np.arange(np.ceil(x0),x1,1):cv2.putText(I,f'{g:.0f}',(int((g-x0)*s),h-4),0,.5,(200,0,200),1);cv2.line(I,(int((g-x0)*s),0),(int((g-x0)*s),h),(230,200,230),1)
    for g in np.arange(np.ceil(y0),y1,1):cv2.putText(I,f'{g:.0f}',(2,int(h-(g-y0)*s)),0,.5,(200,0,200),1);cv2.line(I,(0,int(h-(g-y0)*s)),(w,int(h-(g-y0)*s)),(230,200,230),1)
    return I
B=[v(1,5,-1.5,2.5),v(9.5,15.5,-10.5,-4.5),v(16,21,-19,-14),v(5.5,10.5,-6.5,-1.5)]
W=np.vstack([np.hstack(B[:2]),np.hstack(B[2:])]);cv2.imwrite('ca.png',W)
