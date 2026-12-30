import pickle,numpy as np,json,base64,os,glob,concurrent.futures as c
from PIL import Image
from scipy.spatial import cKDTree
os.chdir('mp')
KT=pickle.load(open('hdcut.pkl','rb')).reshape(-1,3,3).astype(float)
te=[P[F].astype(float) for _,_,P,U,F in pickle.load(open('tess.pkl','rb'))]
q=lambda a,b,z0,z1:np.array([[[*a,z0],[*b,z0],[*b,z1]],[[*a,z0],[*b,z1],[*a,z1]]],float)
te.append(q((11.63,-4.2),(12.78,-5.53),0,2.64));TS=np.concatenate(te)
nr=lambda T:(lambda n:n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9))(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]))
def samp(T,h):
    N=nr(T);P=[];M=[]
    for t,n in zip(T,N):
        e=max(np.linalg.norm(t[1]-t[0]),np.linalg.norm(t[2]-t[1]),np.linalg.norm(t[0]-t[2]));m=max(1,int(np.ceil(e/h)));a,b=np.meshgrid(np.arange(m+1),np.arange(m+1));k=a+b<=m;a=a[k]/m;b=b[k]/m
        P.append(t[0]+a[:,None]*(t[1]-t[0])+b[:,None]*(t[2]-t[0]));M.append(np.repeat(n[None],len(a),0))
    return np.concatenate(P),np.concatenate(M)
SP,SN=samp(TS,.035);print('proxy samples',len(SP));K=cKDTree(SP)
N=nr(KT);C=KT.mean(1);d,i=K.query(KT.reshape(-1,3),workers=4,distance_upper_bound=.3);i=np.minimum(i,len(SP)-1)
pl=np.abs(((KT.reshape(-1,3)-SP[i])*SN[i]).sum(1)).reshape(-1,3);d=d.reshape(-1,3);al=np.abs((N*SN[i].reshape(-1,3,3)[:,0]).sum(1))
flat=((pl<.075)&(d<.12)).all(1)|((pl<.13)&(d<.17)).all(1)&(al>.8)
# outside the building: beyond a wall, behind windows
hz=SN[:,2]**2<.2
# connected bits smaller than a hand floating in space are noise
import scipy.sparse as sp
keep=~flat
def comps(T):
    V,inv=np.unique(np.round(T.reshape(-1,3)/.002).astype(int),axis=0,return_inverse=True);f=inv.reshape(-1,3);n=len(V)
    G=sp.coo_matrix((np.ones(len(f)*2),(np.r_[f[:,0],f[:,1]],np.r_[f[:,1],f[:,2]])),shape=(n,n));return sp.csgraph.connected_components(G,directed=False)[1][f[:,0]]
T=KT[keep];L=comps(T);ar=np.linalg.norm(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]),axis=1)/2;A=np.bincount(L,ar);T=T[A[L]>.012]
# outside mask from floor plan of proxy floors
from matplotlib.path import Path
rooms=[[(-3.2,.5),(3.1,5.95),(6.0,2.5),(6.45,1.95),(20.95,-14.9),(32.05,-14.9),(32.05,-22.25),(1.1,-22.25),(1.1,-13.55),(10.4,-13.55),(9.9,-10.3),(7.6,-9.6),(6.9,-7.9),(8,-4.1),(3.85,-7.7)]]
ins=Path(rooms[0]).contains_points(T.mean(1)[:,:2]);T=T[ins];print('hd',len(KT),'furniture kept',len(T))
# vertex colour from the baked tiles, only seen where no photo reaches
H=pickle.load(open('hd.pkl','rb'));VC=[];VP=[]
names=sorted({h[0] for h in H})
for t,P,U,F in H:
    im=np.asarray(Image.open(f'../app/hd/t{names.index(t)}.jpg').resize((512,512)));VC.append(im[(U[:,1]*511).astype(int).clip(0,511),(U[:,0]*511).astype(int).clip(0,511)]);VP.append(P)
VC=np.concatenate(VC);KV=cKDTree(np.concatenate(VP))
def split(T,h):
    while 1:
        e=np.linalg.norm(T-T[:,[1,2,0]],axis=2);m=e.max(1)>h
        if not m.any():return T
        B=T[m];k=e[m].argmax(1);r=np.arange(len(B));a,b,c=B[r,k],B[r,(k+1)%3],B[r,(k+2)%3];x=(a+b)/2
        T=np.concatenate([T[~m],np.stack([a,x,c],1),np.stack([x,b,c],1)])
PX=split(TS,.35);print('proxy tris',len(PX));AT=np.concatenate([PX,T])
# chunk by space, index
lo=AT.reshape(-1,3).min(0);sc=float((AT.reshape(-1,3).max(0)-lo).max()/65535)
Cn=AT.mean(1);key=(Cn[:,0]//4*100+Cn[:,1]//4).astype(int);b=b'';out=[]
for k in np.unique(key):
    t=np.round((AT[key==k]-lo)/sc).astype(int).reshape(-1,3);V,inv=np.unique(t,axis=0,return_inverse=True);inv=inv.ravel();assert len(V)<65536
    f=inv.reshape(-1,3);f=f[(f[:,0]!=f[:,1])&(f[:,1]!=f[:,2])&(f[:,0]!=f[:,2])]
    col=VC[KV.query(V*sc+lo,k=4,workers=4)[1]].mean(1).astype(np.uint8);col=np.c_[col,np.full(len(V),255,np.uint8)]
    e=dict(p=len(b),n=len(V));b+=V.astype('<u2').tobytes()+(b'\0\0' if len(V)%2 else b'');e['c']=len(b);b+=col.tobytes();e['i']=len(b);e['m']=int(f.size);b+=f.astype('<u2').tobytes()+(b'\0\0' if f.size%2 else b'');out.append(e)
# photo points
Lc=json.load(open('pano.json'))['data']['model']['locations'];pts=[]
def R(q):
    x,y,z,s=(q[k] for k in'xyzw');return [1-2*(y*y+z*z),2*(x*y-z*s),2*(x*z+y*s),2*(x*y+z*s),1-2*(x*x+z*z),2*(y*z-x*s),2*(x*z-y*s),2*(y*z+x*s),1-2*(x*x+y*y)]
for l in Lc:pts.append(dict(c=[round(l['pano']['position'][k],4) for k in'xyz'],r=[round(v,6) for v in R(l['pano']['rotation'])]))
json.dump(dict(lo=lo.tolist(),sc=sc,c=out,pts=pts,b=base64.b64encode(b).decode()),open('../app/ph/geo.json','w'))
def atlas(k):
    n=Lc[k]['id'][:6];F=[Image.open(f'pn/{n}_{f}.jpg').convert('RGB') for f in range(6)]
    # GL order +x -x +y -y +z -z  <- faces 1,3,top,bottom,4,2
    O=[F[1],F[3],F[0].rotate(90),F[5].rotate(270),F[4],F[2]]
    for z,q,s in((1536,82,''),(1024,78,'s')):
        A=Image.new('RGB',(z*3,z*2))
        for i,f in enumerate(O):A.paste(f if z==2048 else f.resize((z,z),3),(i%3*z,i//3*z))
        A.save(f'../app/ph/p{k}{s}.jpg',quality=q,optimize=True)
with c.ThreadPoolExecutor(4) as e:list(e.map(atlas,range(len(Lc))))
for p in('p*[0-9].jpg','p*s.jpg','geo.json'):print(p,round(sum(os.path.getsize(f) for f in glob.glob('../app/ph/'+p))/1e6,1))
