# look straight at a world point from the best photo
import numpy as np,json,cv2,sys
g=json.load(open('app/ph/geo2.json'));C=np.array([p['c'] for p in g['pts']]);R=np.array([p['r'] for p in g['pts']]).reshape(-1,3,3)
def view(k,t,f=55,W=600,H=450):
    d=np.array(t,float)-C[k];d/=np.linalg.norm(d);r=np.cross(d,[0,0,1]);r/=np.linalg.norm(r);u=np.cross(r,d);h=np.tan(np.radians(f/2));x,y=np.meshgrid(np.linspace(-h,h,W),np.linspace(h*H/W,-h*H/W,H));w=d+x[...,None]*r+y[...,None]*u;l=w@R[k];c=np.stack([l[...,0],l[...,2],l[...,1]],-1);a=np.abs(c);im=cv2.imread(f'app/ph/p{k}.jpg');s=im.shape[0]//2;ax=a.argmax(-1);X,Y,Z=c[...,0],c[...,1],c[...,2];o=np.zeros((H,W,3),np.uint8)
    for i,(m,S,T,M) in enumerate([((ax==0)&(X>0),-Z,-Y,a[...,0]),((ax==0)&(X<=0),Z,-Y,a[...,0]),((ax==1)&(Y>0),X,Z,a[...,1]),((ax==1)&(Y<=0),X,-Z,a[...,1]),((ax==2)&(Z>0),X,-Y,a[...,2]),((ax==2)&(Z<=0),-X,-Y,a[...,2])]):
        F=im[i//3*s:(i//3+1)*s,i%3*s:(i%3+1)*s];o[m]=F[(((T/M)[m]+1)/2*s).astype(int).clip(0,s-1),(((S/M)[m]+1)/2*s).astype(int).clip(0,s-1)]
    return o
if __name__=='__main__':
    B=[]
    for t in ([2.5,-1.1,.5],[12.8,-8.7,.5],[13.9,-10.,.6],[18.9,-17.8,1.0]):
        ds=np.linalg.norm(C-t,axis=1);ks=[k for k in np.argsort(ds) if ds[k]>1.1][:3];print(t,[(int(k),C[k].round(1).tolist()) for k in ks]);B.append(np.hstack([view(k,t) for k in ks]))
    cv2.imwrite('ca.png',np.vstack(B))
