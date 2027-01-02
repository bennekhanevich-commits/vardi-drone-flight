from lib import *
def faces(k,d='cur'):
    a=cv2.imread(D+f'{d}/t{k}.jpg') if not os.path.exists(D+f'{d}/t{k}.png') else cv2.imread(D+f'{d}/t{k}.png');s=a.shape[0]//2;return [a[i//3*s:(i//3+1)*s,i%3*s:(i%3+1)*s] for i in range(6)]
def dirs(yaw,pitch,f,W,H):
    y,p=np.radians([yaw,pitch]);d=np.array([np.cos(p)*np.cos(y),np.cos(p)*np.sin(y),np.sin(p)]);r=np.cross(d,[0,0,1]);r/=np.linalg.norm(r);u=np.cross(r,d);h=np.tan(np.radians(f/2))
    a,b=np.meshgrid(((np.arange(W)+.5)/W*2-1)*h,(1-(np.arange(H)+.5)/H*2)*h*H/W);return d+a[...,None]*r+b[...,None]*u
def look(k,im,w):
    l=w@RQ[k];c=np.stack([l[...,0],l[...,2],l[...,1]],-1);a=np.abs(c);ax=a.argmax(-1);X,Y,Z=c[...,0],c[...,1],c[...,2];F=np.where(ax==0,np.where(X>0,0,1),np.where(ax==1,np.where(Y>0,2,3),np.where(Z>0,4,5)))
    M=a.max(-1);S=np.choose(F,[-Z,Z,X,X,X,-X])/M;T=np.choose(F,[-Y,-Y,Z,-Z,-Y,-Y])/M;o=np.zeros((*F.shape,3),im[0].dtype)
    for i in range(6):
        m=F==i
        if m.any():
            s=im[i].shape[0];ys,xs=np.nonzero(m);sl=(slice(ys.min(),ys.max()+1),slice(xs.min(),xs.max()+1));r=cv2.remap(im[i],((S[sl]+1)/2*s-.5).astype(np.float32),((T[sl]+1)/2*s-.5).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE);o[sl][m[sl]]=(r if r.ndim>2 else r[...,None])[m[sl]]
    return o
# a view pasted back onto the cube faces: yields (face index, remapped image)
def tocube(k,v,img,s=2048,interp=cv2.INTER_LINEAR):
    y,p,f=v;N=img.shape[0];yy,pp=np.radians([y,p]);d=np.array([np.cos(pp)*np.cos(yy),np.cos(pp)*np.sin(yy),np.sin(pp)]);r=np.cross(d,[0,0,1]);r/=np.linalg.norm(r);u=np.cross(r,d);h=np.tan(np.radians(f/2));a=(np.arange(s)+.5)/s*2-1;S,TT=np.meshgrid(a,a);o=np.ones_like(S)
    for i,c in enumerate([(o,-TT,-S),(-o,-TT,S),(S,o,TT),(S,-o,-TT),(S,-TT,o),(-S,-TT,-o)]):
        l=np.stack([c[0],c[2],c[1]],-1);w=l@RQ[k].T;z=w@d;zz=np.where(z>1e-6,z,1);x=(w@r)/zz/h;q=(w@u)/zz/h;ok=(z>1e-6)&(abs(x)<1)&(abs(q)<1)
        if ok.any():yield i,cv2.remap(img,np.where(ok,(x+1)/2*N-.5,-9).astype(np.float32),np.where(ok,(1-q)/2*N-.5,-9).astype(np.float32),interp,borderMode=cv2.BORDER_CONSTANT,borderValue=0)
def samp(k,im,v):  # list of directions, any length
    n=len(v);W=4096;q=-n%W;w=np.concatenate([v,np.repeat(np.array([[1.,0,0]]),q,0)]).reshape(-1,W,3);return np.concatenate([look(k,im,w[i:i+4096]) for i in range(0,len(w),4096)]).reshape(-1,3)[:n]
