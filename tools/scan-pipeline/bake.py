import numpy as np,json,time,cv2,sys,base64,os
from numba import njit,prange
from embreex import rtcore_scene as rs
from embreex.mesh_construction import TriangleMesh
from scipy.spatial import cKDTree
from scipy import ndimage as nd
import scipy.sparse as sp
t0=time.time();lg=lambda *a:print(round(time.time()-t0),*a,flush=True)
PX=np.load('mp/PX.npy');A0=np.array([8,0.]);DU=np.array([.6526,-.7577]);DV=np.array([-.7577,-.6526])
def box(u0,u1,v0,v1,z0,z1):
    c=np.array([[*(A0+DU*u+DV*v),z] for u in(u0,u1) for v in(v0,v1) for z in(z0,z1)]);f=[(0,1,3),(0,3,2),(4,6,7),(4,7,5),(0,4,5),(0,5,1),(2,3,7),(2,7,6),(0,2,6),(0,6,4),(1,5,7),(1,7,3)];return c[np.array(f)]
S1=np.concatenate([np.load('mp/S1b.npy'),np.load('mp/S2.npy')]+[box(a+.004,c-.004,.02,.68,z-.028,z) for a,c,z in((-.72,.5,.775),(.5,1.67,.775),(7.77,8.99,.8),(1.67,2.88,.808),(2.88,4.1,.808),(4.1,5.32,.808),(5.32,6.55,.808),(6.55,7.77,.808))]+[box(a+.004,c-.004,.02,.68,.75,.778) for a,c in((1.67,2.88),(2.88,4.1),(4.1,5.32),(5.32,6.55),(6.55,7.77))]);F1=np.load('mp/F1.npy');T=np.concatenate([PX,S1,F1]);kind=np.r_[np.zeros(len(PX),int),np.ones(len(S1),int),np.full(len(F1),2)]
N=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);A=np.linalg.norm(N,axis=1);ok=A>1e-9;T,kind,N,A=T[ok],kind[ok],N[ok]/A[ok,None],A[ok]/2
lg('tris',len(T),'area',[round(A[kind==k].sum()) for k in range(3)])
O=[box(u+s-.05,u+s+.05,v-.05,v+.05,.8,1.56) for u in(1.67,2.88,4.1,5.32,6.55,7.77) for s in(-.06,.06) for v in(.07,.6)]
# modelled chairs hide the floor behind them, so their legs aren't painted onto it
for x in json.load(open('app/ph/chairs.json')):
    c=np.array(x['c']);a=np.array([np.cos(x['y']),np.sin(x['y'])]);o_=np.array([-a[1],a[0]])
    def cb(p0,p1,q0,q1,z0,z1):
        w=np.array([[*(c[:2]+a*p+o_*q),z] for p in(p0,p1) for q in(q0,q1) for z in(z0,z1)]);return w[np.array([(0,1,3),(0,3,2),(4,6,7),(4,7,5),(0,4,5),(0,5,1),(2,3,7),(2,7,6),(0,2,6),(0,6,4),(1,5,7),(1,7,3)])]
    O+=[cb(-.27,.27,-.27,.27,c[2]-.07,c[2]+.04),cb(x['b']-.09,x['b']+.09,-.27,.27,c[2]+.05,x['t']+.04)]+[cb(p-.05,p+.05,q-.05,q+.05,0.02,c[2]) for p in(-.2,.22) for q in(-.2,.2)]
for x in json.load(open('app/ph/carts.json')):
    c=np.array(x['o']);U_=np.array([np.cos(x['y']),np.sin(x['y'])]);V_=np.array([-U_[1],U_[0]]);l_,w_=x['l'],x['w']
    def kb(p0,p1,q0,q1,z0,z1):
        w=np.array([[*(c+U_*p+V_*q),z] for p in(p0,p1) for q in(q0,q1) for z in(z0,z1)]);return w[np.array([(0,1,3),(0,3,2),(4,6,7),(4,7,5),(0,4,5),(0,5,1),(2,3,7),(2,7,6),(0,2,6),(0,6,4),(1,5,7),(1,7,3)])]
    O+=[kb(-.04,l_+.04,-.04,w_+.04,.02,.26),kb(-.04,l_+.04,-.04,w_+.04,.62,.9),kb(l_-.05,l_+.2,0,w_,.75,1.08)]+[kb(p-.07,p+.07,q-.07,q+.07,0,.8) for p in(.05,l_-.05) for q in(.05,w_-.05)]
scene=rs.EmbreeScene();TriangleMesh(scene,np.concatenate([T]+O).astype(np.float32))
g=json.load(open('app/ph/geo.json'));Cn=np.array([p['c'] for p in g['pts']]);Rm=np.array([p['r'] for p in g['pts']]).reshape(-1,3,3)
# wall pieces that neither the camera nor any photo can see are dropped
from concurrent.futures import ThreadPoolExecutor as TP
n=200000;i=np.arange(n)+.5;ph=np.arccos(1-2*i/n);th=np.pi*(1+5**.5)*i;Dn=np.stack([np.cos(th)*np.sin(ph),np.sin(th)*np.sin(ph),np.cos(ph)],1).astype(np.float32);seen=np.zeros(len(T)+9999,bool)
def sh(e):h=np.asarray(scene.run(np.repeat(np.float32([e]),n,0),Dn));seen[h[h>=0]]=1
with TP(4) as p:list(p.map(sh,Cn))
ps=seen.copy()
with TP(4) as p:list(p.map(sh,np.load('mp/rt.npy')))
q=np.unique(np.round(T/.002).astype(int).reshape(-1,3),axis=0,return_inverse=True)[1].reshape(-1,3);vs=np.zeros(q.max()+1,bool);vs[q[seen[:len(T)]]]=1
m=seen[:len(T)]|vs[q].any(1)
# furniture surfaces that no photo ever saw are guesswork: leave them out
k=ps[:len(T)]
for _ in range(4):
    vs[:]=0;vs[q[k]]=1;k=vs[q].any(1)
m&=(kind<2)|k;lg('unphotographed furniture dropped',((kind==2)&~k).sum());T,kind,N,A=T[m],kind[m],N[m],A[m];lg('after cull',len(T),[round(A[kind==k].sum()) for k in range(3)])
# smoothed normals, so neighbouring spots pick the same photo
q=np.unique(np.round(T/.0005).astype(int).reshape(-1,3),axis=0,return_inverse=True)[1].reshape(-1,3);NS=N*A[:,None]
for _ in range(20):
    vn=np.stack([np.bincount(q.ravel(),np.repeat(NS[:,k],3)) for k in range(3)],1);NS=vn[q].sum(1);NS/=np.maximum(np.linalg.norm(NS,axis=1,keepdims=True),1e-9);NS*=A[:,None]
NS/=np.maximum(np.linalg.norm(NS,axis=1,keepdims=True),1e-9);NS[kind<2]=N[kind<2]
# GL cube faces: direction for face,s,t
D=512
def facedirs():
    a=(np.arange(D)+.5)/D*2-1;s,t=np.meshgrid(a,a);o=np.ones_like(s);return np.stack([np.stack(x,-1) for x in[(o,-t,-s),(-o,-t,s),(s,o,t),(s,-o,-t),(s,-t,o),(-s,-t,-o)]])
C6=facedirs();L=np.stack([C6[...,0],C6[...,2],C6[...,1]],-1);L/=np.linalg.norm(L,axis=-1,keepdims=True)
def dep(k):
    w=(L@Rm[k].T).reshape(-1,3).astype(np.float32);d=np.asarray(scene.run(np.repeat(Cn[k][None].astype(np.float32),len(w),0),w,query='DISTANCE')).reshape(6,D,D);return np.minimum(d,60).astype(np.float32)
with TP(4) as p:DC=np.stack(list(p.map(dep,range(35))))
ke=np.ones((5,5),np.uint8);DMIN=np.stack([[cv2.erode(f,ke) for f in d] for d in DC]);DMAX=np.stack([[cv2.dilate(f,ke) for f in d] for d in DC]);lg('depth')
def im(k):
    a=cv2.imread(f'app/ph/p{k}.jpg');s=a.shape[0]//2;return np.stack([a[i//3*s:(i//3+1)*s,i%3*s:(i%3+1)*s] for i in range(6)])
with TP(4) as p:IM=np.stack(list(p.map(im,range(35))));
lg('images',IM.shape)
# charts
V,inv=np.unique(np.round(T.reshape(-1,3)/.0005).astype(int),axis=0,return_inverse=True);f=inv.reshape(-1,3)
lab=np.abs(N).argmax(1)*2+(N[np.arange(len(N)),np.abs(N).argmax(1)]>0)
key=np.zeros(len(T),np.int64);cen=T.mean(1)
pr=kind<2;q=np.c_[np.round(N*20),np.round((N*cen).sum(1)/.02),kind].astype(int)
tile=np.floor(cen/3.0).astype(int);tile[np.abs(N)>.95]=0
ku=np.unique(np.c_[q[pr],tile[pr]],axis=0,return_inverse=True)[1].ravel();key[pr]=ku
fi=np.nonzero(~pr)[0];e=np.concatenate([np.sort(f[fi][:,[a,b]],1) for a,b in((0,1),(1,2),(2,0))]);ei=np.tile(fi,3);o=np.lexsort((e[:,1],e[:,0]));e,ei=e[o],ei[o]
s=(e[1:]==e[:-1]).all(1)&(lab[ei[1:]]==lab[ei[:-1]])&(tile[ei[1:]]==tile[ei[:-1]]).all(1)
G=sp.coo_matrix((np.ones(s.sum()),(ei[1:][s],ei[:-1][s])),shape=(len(T),)*2);cl=sp.csgraph.connected_components(G,directed=False)[1];key[fi]=ku.max()+1+cl[fi]
key=np.unique(key,return_inverse=True)[1].ravel();nc=key.max()+1;lg('charts',nc)
mn=np.stack([np.bincount(key,N[:,i]*A) for i in range(3)],1);mn/=np.maximum(np.linalg.norm(mn,axis=1,keepdims=True),1e-9)
up=np.where(np.abs(mn[:,2:])>.9,[[1.,0,0]],[[0,0,1.]]);U=np.cross(up,mn);U/=np.maximum(np.linalg.norm(U,axis=1,keepdims=True),1e-9);W=np.cross(mn,U)
SZ=4096;hx=np.array([float(x) for x in sys.argv[1:4]]);ck=np.zeros(nc,int);ck[key]=kind;px=hx[ck];cz=np.zeros(nc);np.maximum.at(cz,key,T[:,:,2].min(1));px=np.where((ck==0)&(np.abs(mn[:,2])>.9)&(cz>1.9),.009,px)
u=(T*U[key][:,None]).sum(2);w=(T*W[key][:,None]).sum(2);u0=np.full(nc,9e9);w0=u0.copy();u1=-u0;w1=-u0
np.minimum.at(u0,key,u.min(1));np.maximum.at(u1,key,u.max(1));np.minimum.at(w0,key,w.min(1));np.maximum.at(w1,key,w.max(1))
PAD=2;cw=np.ceil((u1-u0)/px).astype(int)+2*PAD+1;ch=np.ceil((w1-w0)/px).astype(int)+2*PAD+1
@njit
def pack(cw,ch,od,SZ):
    # skyline
    n=len(cw);X=np.zeros(n,np.int64);Y=X.copy();Pg=X.copy();sky=np.zeros((64,SZ),np.int64);np_=1
    for i in od:
        w,h=cw[i],ch[i];done=False;g=0
        while not done:
            bx=-1;by=1<<40;x=0;st=4 if w<64 else 16
            s=sky[g]
            while x+w<=SZ:
                m=0
                for j in range(x,x+w):
                    if s[j]>m:m=s[j]
                if m<by:by=m;bx=x
                x+=st
            if bx>=0 and by+h<=SZ:
                s[bx:bx+w]=by+h;X[i]=bx;Y[i]=by;Pg[i]=g;done=True
            else:g+=1
            if g+1>np_:np_=g+1
    return X,Y,Pg,np_
X,Y,Pg,NP=pack(cw,ch,np.argsort(-ch),SZ);lg('pages',NP,'fill',round((cw*ch).sum()/NP/SZ**2,2))
uu=(u-u0[key][:,None])/px[key][:,None]+PAD+.5+X[key][:,None];vv=(w-w0[key][:,None])/px[key][:,None]+PAD+.5+Y[key][:,None];pg=Pg[key]
@njit
def raster(uu,vv,pg,id):
    for t in range(len(uu)):
        x,y=uu[t],vv[t];d=(x[1]-x[0])*(y[2]-y[0])-(x[2]-x[0])*(y[1]-y[0])
        if abs(d)<1e-9:continue
        for j in range(max(0,int(y.min()-1)),min(id.shape[1],int(y.max()+2))):
            for i in range(max(0,int(x.min()-1)),min(id.shape[1],int(x.max()+2))):
                a=i+.5;b=j+.5
                l1=((a-x[0])*(y[2]-y[0])-(x[2]-x[0])*(b-y[0]))/d;l2=((x[1]-x[0])*(b-y[0])-(a-x[0])*(y[1]-y[0]))/d
                m=min(l1,l2,1-l1-l2)
                if m>=-1e-6 or (m>-.6 and id[pg[t],j,i]<0 and min(abs(d),9)>=1):id[pg[t],j,i]=t
ID=np.full((NP,SZ,SZ),-1,np.int32);raster(uu,vv,pg,ID);lg('texels',(ID>=0).sum()/1e6)
@njit(inline='always')
def cube(x,y,z):
    ax,ay,az=abs(x),abs(y),abs(z)
    if ax>=ay and ax>=az:return (0,-z/ax,-y/ax) if x>0 else (1,z/ax,-y/ax)
    if ay>=az:return (2,x/ay,z/ay) if y>0 else (3,x/ay,-z/ay)
    return (4,x/az,-y/az) if z>0 else (5,-x/az,-y/az)
@njit(parallel=True)
def fuse(ID,g,T,uu,vv,N,kind,Cn,Rm,DC,DMIN,DMAX,IM,out,qa):
    S=ID.shape[1];Dn=DC.shape[2];Q=IM.shape[2]
    for j in prange(S):
        ws=np.zeros(6);cs=np.zeros((6,3))
        for i in range(S):
            t=ID[g,j,i]
            if t<0:continue
            x,y=uu[t],vv[t];d=(x[1]-x[0])*(y[2]-y[0])-(x[2]-x[0])*(y[1]-y[0]);a=i+.5;b=j+.5
            l1=((a-x[0])*(y[2]-y[0])-(x[2]-x[0])*(b-y[0]))/d;l2=((x[1]-x[0])*(b-y[0])-(a-x[0])*(y[1]-y[0]))/d;l0=1-l1-l2
            p0=l0*T[t,0,0]+l1*T[t,1,0]+l2*T[t,2,0];p1=l0*T[t,0,1]+l1*T[t,1,1]+l2*T[t,2,1];p2=l0*T[t,0,2]+l1*T[t,1,2]+l2*T[t,2,2]
            ws[:]=0;cnt=0
            for k in range(len(Cn)):
                v0=p0-Cn[k,0];v1=p1-Cn[k,1];v2=p2-Cn[k,2];r2=v0*v0+v1*v1+v2*v2
                if r2>100:continue
                r=r2**.5;c=-(v0*N[t,0]+v1*N[t,1]+v2*N[t,2])/r
                back=kind[t]==2 and c<.04
                if kind[t]==0:c=abs(c)
                if back:c=max(-c,.05)
                if c<.04:continue
                sc=min(c/max(r2,.8),.7)*min(1.,(r/1.1)**4)
                if back:sc*=.01
                if sc<=ws[5]:continue
                R=Rm[k];a0=R[0,0]*v0+R[1,0]*v1+R[2,0]*v2;a1=R[0,1]*v0+R[1,1]*v1+R[2,1]*v2;a2=R[0,2]*v0+R[1,2]*v1+R[2,2]*v2
                f,s,q=cube(a0,a2,a1);di=min(Dn-1,int((s+1)*.5*Dn));dj=min(Dn-1,int((q+1)*.5*Dn));tol=.025+.012*r
                if c<.3 or back or kind[t]==2:tol+=.03
                if r>DC[k,f,dj,di]+tol:continue
                if r>DMIN[k,f,dj,di]+tol+.05:sc*=.08
                if kind[t]>0 and DMAX[k,f,dj,di]>r+.2:sc*=.3
                if c<.15:sc*=.3
                h=5
                if sc<=ws[5]:continue
                fx=min(max((s+1)*.5*Q-.5,0),Q-1.001);fy=min(max((q+1)*.5*Q-.5,0),Q-1.001);ix=int(fx);iy=int(fy);fx-=ix;fy-=iy
                while h>0 and ws[h-1]<sc:
                    ws[h]=ws[h-1]
                    for m in range(3):cs[h,m]=cs[h-1,m]
                    h-=1
                ws[h]=sc
                for m in range(3):cs[h,m]=(IM[k,f,iy,ix,m]*(1-fx)+IM[k,f,iy,ix+1,m]*fx)*(1-fy)+(IM[k,f,iy+1,ix,m]*(1-fx)+IM[k,f,iy+1,ix+1,m]*fx)*fy
            if ws[0]<=0:continue
            best=1e18;bi=0
            for h in range(6):
                if ws[h]<=0:break
                e=0.
                for m in range(6):
                    if ws[m]>0:e+=ws[m]*min(90.,abs(cs[h,0]-cs[m,0])+abs(cs[h,1]-cs[m,1])+abs(cs[h,2]-cs[m,2]))
                e-=ws[h]*12
                if e<best:best=e;bi=h
            sw=0.;o0=o1=o2=0.
            for h in range(6):
                if ws[h]<=0:break
                e=(cs[h,0]-cs[bi,0])**2+(cs[h,1]-cs[bi,1])**2+(cs[h,2]-cs[bi,2])**2;w=(ws[h]/ws[0])**3*np.exp(-e/1200.)+1e-9
                sw+=w;o0+=w*cs[h,0];o1+=w*cs[h,1];o2+=w*cs[h,2]
            out[j,i,0]=int(o0/sw+.5);out[j,i,1]=int(o1/sw+.5);out[j,i,2]=int(o2/sw+.5);qa[j,i]=1
os.makedirs('app/bk',exist_ok=True);tot=0;miss=0;OUT=[];QA=[]
for p in range(NP):
    out=np.zeros((SZ,SZ,3),np.uint8);qa=np.zeros((SZ,SZ),np.uint8);fuse(ID,p,T,uu,vv,NS,kind,Cn,Rm,DC,DMIN,DMAX,IM,out,qa)
    miss+=((ID[p]>=0)&(qa==0)).sum();tot+=(ID[p]>=0).sum()
    OUT.append(out);QA.append(qa);lg('page',p)
lg('unseen',round(miss/tot,3))
# spots no photo saw take the colour of the nearest surface that was seen
@njit(parallel=True)
def where(ID,uu,vv,T,js,is_,g):
    o=np.zeros((len(js),3),np.float32)
    for n in prange(len(js)):
        j,i=js[n],is_[n];t=ID[g,j,i];x,y=uu[t],vv[t];d=(x[1]-x[0])*(y[2]-y[0])-(x[2]-x[0])*(y[1]-y[0]);a=i+.5;b=j+.5
        l1=((a-x[0])*(y[2]-y[0])-(x[2]-x[0])*(b-y[0]))/d;l2=((x[1]-x[0])*(b-y[0])-(a-x[0])*(y[1]-y[0]))/d
        for m in range(3):o[n,m]=(1-l1-l2)*T[t,0,m]+l1*T[t,1,m]+l2*T[t,2,m]
    return o
rg=np.random.default_rng(1);SPp=[];SC=[]
for p in range(NP):
    n=600000;js=rg.integers(0,SZ,n*3);is_=rg.integers(0,SZ,n*3);m=QA[p][js,is_]>0;js,is_=js[m][:n],is_[m][:n];SPp.append(where(ID,uu,vv,T,js,is_,p));SC.append(OUT[p][js,is_])
SC=np.concatenate(SC).astype(np.float32);Kd=cKDTree(np.concatenate(SPp),balanced_tree=False,compact_nodes=False);lg('tree')
need=np.zeros(len(T),bool)
for p in range(NP):
    z=ID[p][(ID[p]>=0)&(QA[p]==0)];need[z]=1
Vq,iv=np.unique(np.round(T[need].reshape(-1,3)/.004).astype(int),axis=0,return_inverse=True);cq=SC[Kd.query(Vq*.004,k=8,workers=4)[1]].mean(1);TC=np.zeros((len(T),3,3),np.float32);TC[need]=cq[iv.ravel()].reshape(-1,3,3);lg('fill',need.sum())
@njit(parallel=True)
def fill(ID,g,uu,vv,TC,out,qa):
    for j in prange(ID.shape[1]):
        for i in range(ID.shape[1]):
            t=ID[g,j,i]
            if t<0 or qa[j,i]:continue
            x,y=uu[t],vv[t];d=(x[1]-x[0])*(y[2]-y[0])-(x[2]-x[0])*(y[1]-y[0]);a=i+.5;b=j+.5
            l1=((a-x[0])*(y[2]-y[0])-(x[2]-x[0])*(b-y[0]))/d;l2=((x[1]-x[0])*(b-y[0])-(a-x[0])*(y[1]-y[0]))/d;l1=min(max(l1,0.),1.);l2=min(max(l2,0.),1.-l1)
            for m in range(3):out[j,i,m]=int((1-l1-l2)*TC[t,0,m]+l1*TC[t,1,m]+l2*TC[t,2,m])
            qa[j,i]=1
FLOOR=(kind==0)&(np.abs(N[:,2])>.9)&(T[:,:,2].max(1)<.12)
import glob
for f_ in glob.glob('app/bk/b*.jpg'):os.remove(f_)
def fin(p):
    out,qa=OUT[p],QA[p]
    fl=(ID[p]>=0)&FLOOR[np.maximum(ID[p],0)]
    if fl.any():
        # thin dark streaks on the floor are chair and table legs smeared by the photos
        L=out.max(2).astype(np.float32);L[~fl]=0;w=fl.astype(np.float32);bl=lambda a:cv2.blur(cv2.resize(a,None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA),(41,41));bg=cv2.resize(bl(L)/np.maximum(bl(w),1e-3),(SZ,SZ));o_=out.astype(np.int16);hue=fl&((o_[:,:,0]>o_[:,:,2]+14)|(o_[:,:,2]>o_[:,:,1]+48));sd=cv2.dilate(((fl&(L<bg-34))|hue).astype(np.uint8),np.ones((9,9),np.uint8))>0;qa[sd&fl]=0
        small=np.dstack([bl(np.where(fl&~sd,out[:,:,m_],0).astype(np.float32))/np.maximum(bl((fl&~sd).astype(np.float32)),1e-3) for m_ in range(3)]);out[sd&fl]=np.clip(cv2.resize(small,(SZ,SZ)),0,255).astype(np.uint8)[sd&fl];qa[sd&fl]=1
    fill(ID,p,uu,vv,TC,out,qa);ij=nd.distance_transform_edt(qa==0,return_distances=False,return_indices=True);out=out[ij[0],ij[1]]
    cv2.imwrite(f'app/bk/b{p}.jpg',out,[1,85]);cv2.imwrite(f'app/bk/b{p}s.jpg',cv2.resize(out,(2048,2048),interpolation=cv2.INTER_AREA),[1,84])
for p in range(NP):fin(p)
lg('written',sum(os.path.getsize(x) for x in glob.glob('app/bk/b*.jpg'))/1e6)
# geometry with texture coordinates
lo=T.reshape(-1,3).min(0);sc=float((T.reshape(-1,3).max(0)-lo).max()/65535);ck=(pg*10000+(cen[:,0]//9).astype(int)*100+(cen[:,1]//9).astype(int)+50);b=b'';chunks=[]
for k in np.unique(ck):
    m=np.nonzero(ck==k)[0];pos=np.round((T[m]-lo)/sc).astype(int).reshape(-1,3);uv=np.round(np.stack([uu[m],vv[m]],-1).reshape(-1,2)/SZ*65535).astype(int);z=np.c_[pos,uv]
    for h in range(0,len(z),60000):
        Vv,iv=np.unique(z[h:h+60000],axis=0,return_inverse=True);iv=iv.ravel();e=dict(t=int(pg[m[0]]),n=len(Vv),p=len(b));b+=Vv[:,:3].astype('<u2').tobytes()+(b'\0\0' if len(Vv)%2 else b'');e['u']=len(b);b+=Vv[:,3:].astype('<u2').tobytes();e['i']=len(b);e['m']=len(iv);b+=iv.astype('<u2').tobytes()+(b'\0\0' if len(iv)%2 else b'');chunks.append(e)
json.dump(dict(lo=lo.tolist(),sc=sc,c=chunks,pages=int(NP),pts=g['pts'],b=base64.b64encode(b).decode()),open('app/ph/geo2.json','w'));lg('geo MB',os.path.getsize('app/ph/geo2.json')/1e6,'chunks',len(chunks))
