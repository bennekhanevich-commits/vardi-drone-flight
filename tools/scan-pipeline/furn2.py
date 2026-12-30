import numpy as np,cv2,time,fast_simplification as fs
from scipy import ndimage as nd
from skimage.measure import marching_cubes
from multiprocessing import Pool
t0=time.time()
def cr(T):return np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0])
def samp(T,h):
    A=np.linalg.norm(cr(T),axis=1)/2;n=np.ceil(A/h**2*1.6).astype(int)+3;i=np.repeat(np.arange(len(T)),n);r=np.random.default_rng(0).random((len(i),2));m=r.sum(1)>1;r[m]=1-r[m]
    a=T[i];return np.concatenate([a[:,0]+r[:,:1]*(a[:,1]-a[:,0])+r[:,1:]*(a[:,2]-a[:,0]),T.reshape(-1,3)]),np.r_[i,np.repeat(np.arange(len(T)),3)]
# --- the rest: voxel closing removes tears and pinholes
R=np.load('mp/R2.npy');v=.0125;cell=2.5;pad=.12;P,_=samp(R,.009);keys=np.unique(np.floor(P[:,:2]/cell).astype(int),axis=0)
ball=np.linalg.norm(np.mgrid[-3:4,-3:4,-3:4],axis=0)<=3.2
def job(k):
    a=k*cell;m=((P[:,:2]>=a-pad)&(P[:,:2]<a+cell+pad)).all(1);p=P[m]
    if len(p)<50:return np.zeros((0,3,3),np.int32)
    o=np.array([a[0]-pad,a[1]-pad,0.]);o=np.floor(o/v)*v;o[2]=np.floor((p[:,2].min()-pad)/v)*v;s=np.ceil(np.array([cell+2*pad,cell+2*pad,p[:,2].max()-o[2]+pad])/v).astype(int)+1
    G=np.zeros(s,bool);q=np.floor((p-o)/v).astype(int);G[tuple(q.T)]=1
    G=nd.binary_closing(G,ball)
    L,n=nd.label(G,np.ones((3,3,3)));sz=np.bincount(L.ravel());sz[0]=0;G&=(sz>350)[L]
    f=nd.gaussian_filter(G.astype(np.float32),1.1)
    if f.max()<.3:return np.zeros((0,3,3),np.int32)
    V,F,_,_=marching_cubes(f,.27);V=V*v+o+v/2
    V=np.round(V/v*64).astype(np.int32);t=V[F];cc=t.mean(1)[:,:2]*v/64;return t[((cc>=a)&(cc<a+cell)).all(1)]
if __name__=='__main__':
    with Pool(4) as p:F=np.concatenate(p.map(job,keys,chunksize=1))
    print('raw',len(F),time.time()-t0,flush=True)
    import json
    from embreex import rtcore_scene as rs
    from embreex.mesh_construction import TriangleMesh
    from concurrent.futures import ThreadPoolExecutor as TP
    B=[np.load('mp/PX.npy'),np.load('mp/S1b.npy'),np.load('mp/S2.npy')];n0=sum(map(len,B));sc=rs.EmbreeScene();TriangleMesh(sc,np.concatenate(B+[F*(v/64)]).astype(np.float32))
    J=json.load(open('app/route.json'));P0=[p['c'] for p in json.load(open('app/ph/geo.json'))['pts']];rt=np.load('mp/rt.npy');E=np.concatenate([P0,rt])
    n=260000;i=np.arange(n)+.5;ph=np.arccos(1-2*i/n);th=np.pi*(1+5**.5)*i;Dn=np.stack([np.cos(th)*np.sin(ph),np.sin(th)*np.sin(ph),np.cos(ph)],1).astype(np.float32)
    seen=np.zeros(n0+len(F),bool)
    def sh(e):h=np.asarray(sc.run(np.repeat(np.float32([e]),n,0),Dn));seen[h[h>=0]]=1
    with TP(4) as p:list(p.map(sh,E))
    k=seen[n0:];Vv,inv=np.unique(F.reshape(-1,3),axis=0,return_inverse=True);f=inv.reshape(-1,3)
    # grow the seen area a few rings so nothing is clipped at its edge
    for _ in range(6):
        q=np.zeros(len(Vv),bool);q[f[k]]=1;k=q[f].any(1)
    f=f[k];u,inv=np.unique(f,return_inverse=True);f=inv.reshape(-1,3);V=Vv[u]*(v/64);print('visible',len(f),'eyes',len(E),time.time()-t0,flush=True)
    V=V.astype(np.float32);f=f.astype(np.int32)
    V,f=fs.simplify(V,f,target_count=300000,agg=5);
    import scipy.sparse as sp
    ed=np.unique(np.sort(np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]),1),axis=0);nv=len(V);G=sp.coo_matrix((np.ones(len(ed)*2),(np.r_[ed[:,0],ed[:,1]],np.r_[ed[:,1],ed[:,0]])),shape=(nv,nv)).tocsr();dg=np.maximum(np.asarray(G.sum(1)),1);W0=V.astype(float);X=W0.copy()
    for _ in range(4):X=X+.4*(G@X/dg-X)
    dd=X-W0;ln=np.linalg.norm(dd,axis=1,keepdims=True);V=W0+dd*np.minimum(1,.011/np.maximum(ln,1e-9))
    o=V[f].astype(float);print('final',len(o),time.time()-t0);np.save('mp/F1.npy',o)
