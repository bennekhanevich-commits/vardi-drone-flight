import sys
from cases import *
from embreex import rtcore_scene as rs
from embreex.mesh_construction import TriangleMesh
T=np.concatenate([np.load(f'mp/{f}.npy') for f in('PX','S1b','S2','F1')]).astype(np.float32)
c_=T.mean(1);SHUT={'a1','a24','a25','a28r'};DOOR=bool(set(sys.argv[1:])&SHUT)
if DOOR:   # Room 3's door was shut in these photos: close it in the model, take the open leaf out
    T=T[~((c_[:,0]>5.7)&(c_[:,0]<6.35)&(c_[:,1]>-15.25)&(c_[:,1]<-14.6)&(c_[:,2]<2.12)&(c_[:,2]>.03))&~((c_[:,2]>1.1)&(c_[:,2]<2.2)&(c_[:,0]>6.3)&(c_[:,0]<13)&(c_[:,1]>-15.9)&(c_[:,1]<-14.2)&(np.arange(len(T))>=len(np.load('mp/PX.npy'))))]
    a_,b_=np.array([5.68,-14.82]),np.array([6.55,-13.83]);q_=np.array([[*a_,0],[*b_,0],[*b_,2.14],[*a_,2.14]]);T=np.concatenate([T,q_[[[0,1,2],[0,2,3]]]]).astype(np.float32)
sc=rs.EmbreeScene();TriangleMesh(sc,T)
C=np.array([g['c'] for g in G]);N=1200
P={'a1':[[(252,192),(342,192),(348,310),(335,402),(270,408),(252,310)],[(62,192),(108,192),(110,228),(106,273),(62,273)],[(140,196),(208,196),(208,268),(184,272),(150,262)],[(178,262),(215,262),(224,404),(182,404)]],
'a24':[[(117,225),(152,225),(152,266),(117,266)],[(158,230),(196,230),(196,292),(232,320),(232,390),(166,390),(158,300)],[(268,218),(326,218),(330,380),(268,380)]],
'a25':[[(168,236),(196,236),(196,262),(168,262)],[(264,242),(336,242),(336,440),(278,440),(278,330),(264,320)]],
'a17':[[(269,135),(345,135),(352,300),(335,330),(328,460),(255,460),(268,340),(269,264),(277,263),(280,260),(277,257),(269,256)]],
'a18':[[(259,155),(302,155),(312,300),(370,470),(372,515),(262,520)]],
'a27':[[(272,40),(319,40),(319,560),(290,560),(290,440),(272,340)]],
'a28r':[[(230,150),(360,150),(362,355),(330,442),(262,442),(262,335),(230,290)],[(458,80),(518,80),(518,170),(458,170)]],
'a28d':[[(255,150),(360,140),(360,210),(357,284),(331,292),(331,442),(300,442),(302,270),(314,240),(255,240)]],
'a32w':[[(266,128),(352,128),(356,372),(330,490),(236,490),(236,408),(280,340),(258,300)]],
'a32f':[[(294,135),(329,135),(329,466),(282,466),(282,415),(305,400),(305,275),(294,210)]]}
def mask(n):
    m=np.zeros((N,N),np.uint8)
    for q in P[n]:cv2.fillPoly(m,[np.array(q,np.int32)*2],255)
    return m
# people masks on the cube faces, so no source shows a person either
def tocube(n,img,interp=cv2.INTER_LINEAR,s=2048):
    k,y,p,f=CASE[n];yy,pp=np.radians([y,p]);d=np.array([np.cos(pp)*np.cos(yy),np.cos(pp)*np.sin(yy),np.sin(pp)]);r=np.cross(d,[0,0,1]);r/=np.linalg.norm(r);u=np.cross(r,d);h=np.tan(np.radians(f/2));R=np.array(G[k]['r']).reshape(3,3);a=(np.arange(s)+.5)/s*2-1;S,TT=np.meshgrid(a,a);o=np.ones_like(S);out={}
    for i,c in enumerate([(o,-TT,-S),(-o,-TT,S),(S,o,TT),(S,-o,-TT),(S,-TT,o),(-S,-TT,-o)]):
        l=np.stack([c[0],c[2],c[1]],-1);w=l@R.T;z=w@d;x=(w@r)/np.where(z>1e-6,z,1)/h;v=(w@u)/np.where(z>1e-6,z,1)/h;ok=(z>1e-6)&(abs(x)<1)&(abs(v)<1)
        if ok.any():
            mx=np.where(ok,(x+1)/2*N-.5,-9).astype(np.float32);my=np.where(ok,(1-v)/2*N-.5,-9).astype(np.float32);out[i]=cv2.remap(img,mx,my,interp,borderMode=cv2.BORDER_CONSTANT,borderValue=0)
    return out
MK={}
for n in CASE:
    for i,m in tocube(n,cv2.dilate(mask(n),np.ones((9,9),np.uint8)),s=1024).items():
        k=CASE[n][0];MK.setdefault(k,[np.zeros((1024,1024),np.uint8) for _ in range(6)]);MK[k][i]=np.maximum(MK[k][i],m)
IMG={}
def I(k):
    if k not in IMG:IMG[k]=faces(k)
    return IMG[k]
def ray(o,d):return np.asarray(sc.run(o.astype(np.float32),d.astype(np.float32),query='DISTANCE'))
def solve(n,prefer=None,log=True):
    k,y,p,f=CASE[n];w=dirs(y,p,f,N,N);base=look(k,I(k),w).astype(np.float32);M=mask(n);big=cv2.dilate(M,np.ones((61,61),np.uint8))>0;ys,xs=np.nonzero(big);d=w[ys,xs];d=d/np.linalg.norm(d,axis=1,keepdims=True);t=ray(np.repeat(C[k][None],len(d),0),d);X=C[k]+d*np.minimum(t,50)[:,None]
    acc=base.copy();todo=M>0;src=[]
    for j in range(35):
        if j==k:continue
        v=X-C[j];L=np.linalg.norm(v,axis=1);h=ray(np.repeat(C[j][None],len(v),0),v/L[:,None]);ok=(h>L-.06-.01*L)&(t<49)&(L>.5)
        Z=np.zeros((N,N,3));Z[...,2]=1;Z[ys,xs]=v
        if n in SHUT and j not in(1,24,25,28):
            if j not in(31,32,26):continue
            ok&=~((X[:,0]<7)&(X[:,1]>-15))
        if j in MK:ok&=look(j,MK[j],Z)[ys,xs,0]<20
        O=np.zeros((N,N),bool);O[ys,xs]=ok;cov=(O&todo).sum()/todo.sum()
        if cov<.04:continue
        ang=np.degrees(np.arccos(np.clip((d*(v/L[:,None])).sum(1),-1,1)))[ok].mean();src.append((cov-ang/60-.03*max(0,np.median(L)/np.median(t)-1),j,cov,ang,O,Z))
    src.sort(key=lambda s:-s[0])
    prefer=prefer or {'a18':[29],'a1':[25,28],'a24':[25,1,28],'a25':[24,1],'a28r':[25,1,24]}.get(n)
    if prefer:src.sort(key=lambda s:prefer.index(s[1]) if s[1] in prefer else 99)
    if log:print(n,'photo',k,[(s[1],round(s[2],2),round(float(s[3]))) for s in src[:7]])
    used=[]
    ek=np.ones((19,19) if n in SHUT else (5,5),np.uint8)
    for ps,(_,j,cov,ang,O,Z) in [(0,q) for q in src]+[(1,q) for q in src]:
        u=(cv2.erode(O.astype(np.uint8),ek)>0 if ps==0 else O)&todo
        if u.sum()<max(60,todo.sum()*.02):continue
        im=look(j,I(j),Z).astype(np.float32);ring=O&~(M>0)&big;ring&=np.abs(np.log((base+8)/(im+8))).max(2)<.35
        if ring.sum()>300:
            a=ring.astype(np.float32);g=[]
            q=np.log((base+8)/(im+8))*a[...,None];b=cv2.GaussianBlur(q,(0,0),60);c=cv2.GaussianBlur(a,(0,0),60)[...,None];med=np.median(q[ring],0);gain=(b+med*.02)/(c+.02);im=(im+8)*np.exp(gain)-8
        acc[u]=im[u];todo&=~u;used.append(j)
        if log:cv2.imwrite(f'det/s_{n}_{j}.png',cv2.resize(im.clip(0,255).astype(np.uint8)*O[...,None],(600,600)))
        if not todo.any():break
    left=todo.sum()/(M>0).sum()
    r=acc.clip(0,255).astype(np.uint8)
    if todo.any():r=cv2.inpaint(r,cv2.dilate(todo.astype(np.uint8),np.ones((3,3),np.uint8)),7,cv2.INPAINT_TELEA)
    al=cv2.GaussianBlur(cv2.erode(M,np.ones((5,5),np.uint8)),(0,0),2.5).astype(np.float32)[...,None]/255;out=base*(1-al)+r*al
    if log:print('   used',used,'guessed %',round(100*left,1))
    return base.clip(0,255).astype(np.uint8),out.clip(0,255).astype(np.uint8),al
if __name__=='__main__':
    for n in sys.argv[1:]:
        a,b,al=solve(n);np.savez(f'det/r_{n}.npz',a=a,b=b,al=al);z=[c for c in np.array(sum(P[n],[]))];q=np.array(z)*2;c=(q.min(0)+q.max(0))//2;R=int(max((q.max(0)-q.min(0)).max()*.65,200));x0,y0=np.clip(c-R,0,max(0,N-2*R));cv2.imwrite(f'det/r_{n}.png',cv2.resize(np.hstack([a[y0:y0+2*R,x0:x0+2*R],b[y0:y0+2*R,x0:x0+2*R]]),(960,480),interpolation=3))
