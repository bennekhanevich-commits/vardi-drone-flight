# 1) which triangles of the model are people  2) repaint texels people had coloured  -> T3c.npz + tex
import pickle,sys;from pano import *
from embreex import rtcore_scene as rs
from embreex.mesh_construction import TriangleMesh
import glob,re
H=pickle.load(open('mp/hd.pkl','rb'));names=sorted({h[0] for h in H})
T=np.concatenate([P[F] for _,P,U,F in H]).astype(np.float64);UV=np.concatenate([U[F] for _,P,U,F in H]).astype(np.float64);TI=np.concatenate([np.full(len(F),names.index(n)) for n,P,U,F in H])
M=[]
for k in range(23):
    m=cv2.imread(f'mask/m{k}.png',0) if os.path.exists(f'mask/m{k}.png') else np.zeros((2048,3072),np.uint8);M.append([np.repeat(m[i//3*1024:(i//3+1)*1024,i%3*1024:(i%3+1)*1024,None],3,2) for i in range(6)])
sc=rs.EmbreeScene();TriangleMesh(sc,T.astype(np.float32))
def vis(k,X,e=.03):
    v=X-C[k];L=np.linalg.norm(v,axis=1);h=np.asarray(sc.run(np.repeat(np.float32(C[k][None]),len(X),0),(v/L[:,None]).astype(np.float32),query='DISTANCE'));return (h>L-e-.004*L)&(h<L+.3),L
g=T.mean(1);n=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);ar=np.linalg.norm(n,axis=1)/2
see=np.zeros(len(T));hit=np.zeros(len(T))
for k in range(23):
    v,L=vis(k,g);w=1/np.maximum(L,1)**1.5;m=samp(k,M[k],g-C[k])[:,0]>128;see+=v*w;hit+=(v&m)*w
fr=hit/np.maximum(see,1e-9);print('seen',(see>0).mean(),'masked',(fr>.5).sum())
# room 6 people sit still: keep only chunks that stand free of the walls, floor and ceiling, and smooth the vote over neighbours
from scipy.spatial import cKDTree
K=cKDTree(g);d,i=K.query(g,k=24,distance_upper_bound=.15,workers=4);ok=np.isfinite(d)&(i<len(g));ii=np.minimum(i,len(g)-1);wg=np.where(ok,ar[ii]*(see[ii]>0),0);sm=(wg*fr[ii]).sum(1)/np.maximum(wg.sum(1),1e-9)
r6=(g[:,0]>-1.3)&(g[:,0]<6.45)&(g[:,1]<-.5)&(g[:,1]>-5.2);wall=(g[:,1]<-4.98)|(g[:,0]<-1.2)|(g[:,0]>6.35)|(g[:,1]>-.6)
flat=np.abs(n[:,2])/np.maximum(2*ar,1e-12)>.93;desk=flat&(np.abs(g[:,2]-.72)<.06)
P=(sm>.5)&(g[:,2]>.06)&(g[:,2]<2.0)&~desk&np.where(r6,~wall,True)
hall=~r6&(g[:,2]>-.5);P&=~hall|((np.abs(g[:,1]-2.1)>.1)&(g[:,1]<1.95)&(g[:,1]>.1)&(g[:,0]<25))|(g[:,0]>25.7)
P|=(g[:,0]>27.2)&(g[:,0]<27.8)&(g[:,1]>-.9)&(g[:,1]<.35)&(g[:,2]>.06)&(g[:,2]<2)  # hall: only things standing in the way
print('people tris',P.sum(),'area',ar[P].sum(),'r6',(P&r6).sum())
np.savez('T3c.npz',T=T,UV=UV,TI=TI,P=P,fr=fr,sm=sm)
# top view of what goes
im=np.full((420,1680,3),255,np.uint8)
for t,p,z in zip(T,P,g[:,2]):
    if z>2.2:continue
    q=((t[:,:2]-[-2,-5.5])*60).astype(int);q[:,1]=419-q[:,1];cv2.polylines(im,[q],1,(0,0,255) if p else (205,205,205),1)
cv2.imwrite('ppl.png',im)
