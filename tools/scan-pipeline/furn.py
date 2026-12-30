import numpy as np,cv2,time,fast_simplification as fs
from scipy import ndimage as nd
from skimage.measure import marching_cubes
from multiprocessing import Pool
T=np.load('mp/F0.npy');t0=time.time()
def cr(T):return np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0])
def samp(T,h):
    A=np.linalg.norm(cr(T),axis=1)/2;n=np.ceil(A/h**2*1.6).astype(int)+3;i=np.repeat(np.arange(len(T)),n);r=np.random.default_rng(0).random((len(i),2));m=r.sum(1)>1;r[m]=1-r[m]
    a=T[i];return np.concatenate([a[:,0]+r[:,:1]*(a[:,1]-a[:,0])+r[:,1:]*(a[:,2]-a[:,0]),T.reshape(-1,3)]),np.r_[i,np.repeat(np.arange(len(T)),3)]
# --- flat tops -> clean slabs
c=cr(T);nz=np.abs(c[:,2])/np.maximum(np.linalg.norm(c,axis=1),1e-12);cz=T[:,:,2].mean(1)
P,ix=samp(T,.01);lo=P.min(0)-.3;g=.015;W=((P.max(0)-lo+.3)/g).astype(int)[:2]+1
flat=nz[ix]>.93;slabs=[];drop=np.zeros(len(T),bool)
tops=[]
for z in np.arange(.38,2.2,.02):
    m=flat&(np.abs(P[:,2]-z)<.022);
    if m.sum()<800:continue
    q=((P[m,:2]-lo[:2])/g).astype(int);M=np.zeros(W,np.uint8);M[q[:,0],q[:,1]]=1
    M=cv2.morphologyEx(M,cv2.MORPH_CLOSE,np.ones((5,5),np.uint8));L,n=nd.label(M);A=np.bincount(L.ravel())*g*g
    for k in np.nonzero(A[1:]>.12)[0]+1:tops.append((A[k],z,L==k))
tops.sort(key=lambda t:-t[0]);used=[]
K=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(17,17));K3=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(11,11))
for A,z,M in tops:
    o=[(M&U).sum()/M.sum() for zz,U in used if abs(zz-z)<.07]
    if sum(o)>.35:continue
    q=((P[:,:2]-lo[:2])/g).astype(int);s=flat&(np.abs(P[:,2]-z)<.04)&M[q[:,0],q[:,1]];h=float(np.median(P[s,2]))
    B=np.pad(M.astype(np.uint8),20);B=cv2.morphologyEx(B,cv2.MORPH_CLOSE,K);B=cv2.morphologyEx(B,cv2.MORPH_OPEN,K3)[20:-20,20:-20]
    cs,hi=cv2.findContours(B.copy(),cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE)
    if not cs:continue
    F=np.zeros_like(B)
    polys=[]
    for ct,hh in zip(cs,hi[0]):
        a=cv2.contourArea(ct)*g*g
        if hh[3]<0 and a>.1:polys.append((ct,1))
        elif hh[3]>=0 and a>.12:polys.append((ct,0))
    F=np.zeros((B.shape[0],B.shape[1]),np.uint8)
    for ct,v in polys:cv2.fillPoly(F,[cv2.approxPolyDP(ct,2.0,True)],v)
    if F.sum()*g*g<.12:continue
    used.append((h,F>0));slabs.append((h,[(cv2.approxPolyDP(ct,2.0,True)[:,0,::-1]*g+lo[:2]+g/2,v) for ct,v in polys]))
    gx=((T.mean(1)[:,:2]-lo[:2])/g).astype(int);dl=cv2.dilate(F,np.ones((5,5),np.uint8))>0
    drop|=dl[gx[:,0],gx[:,1]]&(np.abs(T[:,:,2]-h).max(1)<.035)&(nz>.5)
print('slabs',len(slabs),'area',sum(F.sum()*g*g for _,F in used),'dropped',drop.sum(),time.time()-t0)
import trimesh
from shapely.geometry import Polygon
S=[]
for h,ps in slabs:
    pg=None
    for p,v in sorted(ps,key=lambda x:-x[1]):
        if len(p)<3:continue
        q=Polygon(p).buffer(0);pg=q if pg is None else (pg.union(q) if v else pg.difference(q))
    for q in getattr(pg,'geoms',[pg]):
        if q.area<.05:continue
        m=trimesh.creation.extrude_polygon(q,.028,engine='earcut');m.apply_translation([0,0,h-.026]);S.append(m.triangles)
S=np.concatenate(S)
# --- the rest: voxel closing removes tears and pinholes
R=T[~drop];v=.0125;cell=2.5;pad=.12;P,_=samp(R,.009);keys=np.unique(np.floor(P[:,:2]/cell).astype(int),axis=0)
ball=np.linalg.norm(np.mgrid[-3:4,-3:4,-3:4],axis=0)<=3.2
def job(k):
    a=k*cell;m=((P[:,:2]>=a-pad)&(P[:,:2]<a+cell+pad)).all(1);p=P[m]
    if len(p)<50:return np.zeros((0,3,3))
    o=np.array([a[0]-pad,a[1]-pad,p[:,2].min()-pad]);s=np.ceil(np.array([cell+2*pad,cell+2*pad,np.ptp(p[:,2])+2*pad])/v).astype(int)+1
    G=np.zeros(s,bool);q=((p-o)/v).astype(int);G[tuple(q.T)]=1
    G=nd.binary_closing(G,ball)
    L,n=nd.label(G,np.ones((3,3,3)));sz=np.bincount(L.ravel());sz[0]=0;G&=(sz>350)[L]
    f=nd.gaussian_filter(G.astype(np.float32),1.1)
    if f.max()<.3:return np.zeros((0,3,3))
    V,F,_,_=marching_cubes(f,.27);V=V*v+o+v/2
    V2,F2=fs.simplify(V.astype(np.float32),F.astype(np.int32),target_reduction=.86,agg=3)
    t=V2[F2].astype(float);cc=t.mean(1)[:,:2];return t[((cc>=a)&(cc<a+cell)).all(1)]
if __name__=='__main__':
    with Pool(4) as p:o=p.map(job,keys,chunksize=1)
    F=np.concatenate(o);print('furniture',len(R),'->',len(F),'slab tris',len(S),time.time()-t0)
    np.save('mp/F1.npy',F);np.save('mp/S1.npy',S)
