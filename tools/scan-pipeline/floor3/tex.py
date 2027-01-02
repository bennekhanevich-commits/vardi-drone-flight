import sys;from pano import *;from PIL import Image;import glob
from embreex import rtcore_scene as rs
from embreex.mesh_construction import TriangleMesh
Z=np.load('T3c.npz');P=Z['P'];T=Z['T'][~P];UV=Z['UV'][~P];TI=Z['TI'][~P];np.savez('kept.npz',T=T,UV=UV,TI=TI)
sc=rs.EmbreeScene();TriangleMesh(sc,T.astype(np.float32))
M=[];I=[]
for k in range(23):
    m=cv2.imread(f'mask/m{k}.png',0) if os.path.exists(f'mask/m{k}.png') else np.zeros((2048,3072),np.uint8);m=cv2.dilate(m,np.ones((9,9)));M.append([np.repeat(m[i//3*1024:(i//3+1)*1024,i%3*1024:(i%3+1)*1024,None],3,2) for i in range(6)]);I.append(None)
def vis(k,X,sc=sc):
    v=X-C[k];L=np.linalg.norm(v,axis=1);h=np.asarray(sc.run(np.repeat(np.float32(C[k][None]),len(X),0),(v/L[:,None]).astype(np.float32),query='DISTANCE'));return h>L-.03-.004*L,L
fs=sorted(glob.glob('raw/*.rgba'));os.makedirs('out',exist_ok=True)
for ti,f in enumerate(fs):
    if len(sys.argv)>1 and str(ti) not in sys.argv[1:]:continue
    A=np.frombuffer(open(f,'rb').read(),np.uint8).reshape(2048,2048,4)[...,:3].copy();W=2048
    # texel -> position
    X=np.zeros((W,W,3),np.float32);ok=np.zeros((W,W),np.uint8);N=np.zeros((W,W,3),np.float32);s=np.nonzero(TI==ti)[0]
    for a in s:
        uv=UV[a]*W-.5;x0,y0=np.floor(uv.min(0)-1).astype(int).clip(0);x1,y1=np.ceil(uv.max(0)+2).astype(int).clip(0,W)
        if x1<=x0 or y1<=y0:continue
        q=np.array([uv[1]-uv[0],uv[2]-uv[0]]).T;D=q[0,0]*q[1,1]-q[0,1]*q[1,0]
        if abs(D)<1e-9:continue
        gx,gy=np.meshgrid(np.arange(x0,x1)-uv[0,0],np.arange(y0,y1)-uv[0,1]);b=(q[1,1]*gx-q[0,1]*gy)/D;c=(-q[1,0]*gx+q[0,0]*gy)/D;e=1.2/max(1.2,np.sqrt(abs(D)));o=(b>-e)&(c>-e)&(b+c<1+e)
        if not o.any():continue
        nn=np.cross(T[a,1]-T[a,0],T[a,2]-T[a,0]);nn/=np.linalg.norm(nn)+1e-12
        X[y0:y1,x0:x1][o]=T[a,0]+b[o][:,None]*(T[a,1]-T[a,0])+c[o][:,None]*(T[a,2]-T[a,0]);N[y0:y1,x0:x1][o]=nn;ok[y0:y1,x0:x1][o]=1
    yy,xx=np.nonzero(ok);Q=X[yy,xx].astype(float);nn=N[yy,xx];bad=np.zeros(len(Q),bool);V=[]
    for k in range(23):
        d=np.linalg.norm(Q-C[k],axis=1)<14;v=np.zeros(len(Q),bool);L=np.full(len(Q),99.);i=np.nonzero(d)[0]
        if len(i):
            # masked from here at all (the person may hide it), not only seen
            m=samp(k,M[k],Q[i]-C[k])[:,0]>40;a,l=vis(k,Q[i]);v[i]=a;L[i]=l;bad[i]|=m&a;cosv=np.abs(((Q[i]-C[k])*nn[i]).sum(1))/l;s2=np.zeros(len(Q));s2[i]=np.where(a,(cosv+.08)/np.maximum(l,.6)**1.6*np.where(m,.25,1)*(.001 if k==4 else 1),0)
        else:s2=np.zeros(len(Q))
        V.append(s2.astype(np.float32))
    V=np.array(V);b=np.nonzero(bad)[0];best=V[:,b].argmax(0);sc_=V[best,np.arange(len(b))] if len(b) else [];n=0
    for k in np.unique(best):
        j=b[(best==k)&(np.asarray(sc_)>0)]
        if not len(j):continue
        if I[k] is None:I[k]=faces(int(k))
        A[yy[j],xx[j]]=samp(int(k),I[k],Q[j]-C[k])[:,::-1];n+=len(j)
    print(ti,'texels',len(Q),'repainted',n,flush=True)
    Image.fromarray(A).save(f'out/tex{ti}.jpg',quality=86,optimize=True)
