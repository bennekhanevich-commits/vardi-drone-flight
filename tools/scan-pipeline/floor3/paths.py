import numpy as np,json,heapq,cv2
from scipy import ndimage as nd
from scipy.interpolate import splprep,splev
X=json.load(open('xf.json'));R=np.array(X['R']);o=np.array(X['o'])
S=.05;T=np.load('kept.npz')['T'];W=T@R.T+o;rng=np.random.default_rng(0)
def vox(T,O,N):
    n=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);a=np.linalg.norm(n,axis=1)/2;c=np.ceil(a*2500).astype(int)+3;k=np.repeat(np.arange(len(T)),c);r=rng.random((len(k),2));m=r.sum(1)>1;r[m]=1-r[m];t=T[k];P=t[:,0]+r[:,:1]*(t[:,1]-t[:,0])+r[:,1:]*(t[:,2]-t[:,0]);G=np.zeros(N,bool);i=((P-O)/S).astype(int);ok=((i>=0)&(i<N)).all(1);G[tuple(i[ok].T)]=1;return G
O3=np.array([-2,-6,-4.6]);G3=vox(T,O3,(720,200,160))
T2=np.load('T2.npy').astype(float);O2=np.array([-4.,-25.,-.1]);G2=vox(T2,O2,(740,640,60))
# where f3's model also sees floor 2's hall, both count
def clr(G,O,a,b):return nd.distance_transform_edt(~G[:,:,int((a-O[2])/S):int((b-O[2])/S)].any(2))*S
def astar(D,O,a,b,mn):
    c=lambda p:(int((p[0]-O[0])/S)//2,int((p[1]-O[1])/S)//2);D=D[::2,::2];s,g=c(a),c(b);q=[(0,s)];best={s:0};prev={}
    while q:
        f,p=heapq.heappop(q)
        if p==g:break
        for dx in(-1,0,1):
            for dy in(-1,0,1):
                if not(dx or dy):continue
                m=(p[0]+dx,p[1]+dy)
                if not(0<=m[0]<D.shape[0] and 0<=m[1]<D.shape[1]):continue
                C=D[m]
                if C<mn and m!=g:continue
                k=best[p]+np.hypot(dx,dy)*(1+.35/max(C,.05)**1.5)
                if k<best.get(m,1e9):best[m]=k;prev[m]=p;heapq.heappush(q,(k+np.hypot(m[0]-g[0],m[1]-g[1]),m))
    if g not in prev:raise SystemExit(('no path',a,b,D[s],D[g]))
    L=[g]
    while L[-1]!=s:L.append(prev[L[-1]])
    return np.array([(x*.1+O[0]+.05,y*.1+O[1]+.05) for x,y in L[::-1]])
def smooth(P,s,step=.1):
    P=np.asarray(P,float);k=np.r_[True,np.linalg.norm(np.diff(P,axis=0),axis=1)>1e-6];P=P[k];tk,u=splprep(P.T,s=s*len(P),k=3);Q=np.array(splev(np.linspace(0,1,4000),tk)).T;d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Q,axis=0),axis=1))];n=max(2,int(round(d[-1]/step))+1);return np.stack([np.interp(np.linspace(0,d[-1],n),d,Q[:,i]) for i in range(Q.shape[1])],1)
def chk(nm,P,D,O):
    c=D[tuple(((P[:,:2]-O[:2])/S).astype(int).T)];print(nm,'len %.1f'%(len(P)*.1),'min clearance %.2f'%c.min(),'at',P[c.argmin()].round(2));return c.min()
H=1.25;Y=.85;D3=clr(G3,O3,H-.1,H+.12);D3h=clr(G3,O3,1.42,1.66)
via=lambda D,O,pts,mn=.36:np.concatenate([astar(D,O,a,b,mn) for a,b in zip(pts[:-1],pts[1:])])
rooms={}
# name: hallway x, points, height
def room(nm,hx,pts,D,z,mn=.36,s=.004):
    P=smooth(via(D,O3,[(hx,Y)]+pts+[(hx,Y)],mn),s);P[0]=(hx,Y);P[-1]=(hx,Y);chk(nm,P,D,O3);h=np.full(len(P),z);k=np.minimum(np.arange(len(P)),np.arange(len(P))[::-1]);w=np.clip(k/25,0,1);h=H+(z-H)*w*w*(3-2*w);rooms[nm]=dict(x=hx,p=np.c_[P,h])
room('r6',.75,[(-.01,.1),(-.01,-.45),(0.1,-1.2),(4.9,-1.6),(5.1,-3.4),(4.3,-3.9),(.9,-3.6),(-.3,-3.0),(-.2,-1.5),(-.01,-.45),(-.01,.1)],D3h,1.54)
room('r5',.7,[(-.2,1.38),(-.72,1.42),(-.2,1.3)],D3,H,.34)
A=[(19.42,-.3),(19.42,-1.3),(19.5,-1.78),(19.72,-2.06),(20.05,-2.2),(20.6,-2.08)]
room('rob',19.3,A+[(21.45,-1.85),(21.75,-2.0),(21.4,-2.12)]+A[::-1],D3,H,.3,.0006)
B=[(25.0,.6),(25.45,.37),(26.2,.3)]
room('lab',23.6,B+[(27.3,.35),(27.7,0),(27.2,-.1)]+B[::-1],D3,H,.3,.002)
w2l=lambda p:(np.asarray(p)-o[:len(np.atleast_1d(p))])@R[:2,:2] if len(p)==2 else (np.asarray(p)-o)@R
L2W=lambda P:P@R.T+o
# stairs, world: x,y,z
DIR=np.array([-.76,-.65]);DIR/=np.linalg.norm(DIR)
Hp=np.array([10.55,-5.45,1.25]);Z3=o[2]-.02
st=[Hp,(11.0,-6.3,1.25),(11.15,-7.35,1.3),(10.75,-8.15,1.75),(9.8,-8.97,2.45),(8.85,-9.75,3.05),(8.1,-9.95,3.15),(7.45,-9.55,3.2),(7.3,-8.75,3.35),(7.75,-8.25,3.65),(8.75,-7.42,4.3),(9.7,-6.6,4.78),(10.6,-5.95,4.83),(11.5,-5.6,4.83)]
w=L2W(np.array([[9.0,Y,H]]))[0];st.append(tuple(w));print('hall start',w)
Ps=smooth(st,.0002)
Q=(Ps-o)@R
c=[]
for q,p in zip(Q,Ps):
    i=((q-O3)/S).astype(int);a=G3[max(0,i[0]-20):i[0]+21,max(0,i[1]-20):i[1]+21,i[2]-2:i[2]+3].any(2);g=np.argwhere(a);c.append(np.hypot(*((g-[min(20,i[0]),min(20,i[1])])*S).T).min() if len(g) else 1)
c=np.array(c);print('stairs len',len(Ps)*.1,'min',c.min(),'at',Ps[c.argmin()].round(2));bl=[];
for q in Q[::6]:
    i=((q-O3)/S).astype(int);z=np.nonzero(G3[i[0],i[1],:i[2]])[0];bl.append(round((i[2]-z.max())*S,2) if len(z) else None)
print('height above step',bl)
# floor 2: from the last room to the hover point
r=json.load(open('../../../web/route.json'));e=np.array(r['p'][-1]);D2=clr(G2,O2,1.05,1.4);print('f2 end',e,r['t'][-12:])
k=len(r['p'])-10;a=np.array(r['p'][k][:2]);P=smooth(via(D2,O2,[tuple(a),tuple(Hp[:2])],.36),.004);P[0]=a;chk('to stairs',P,D2,O2);z0=r['p'][k][2];P=np.c_[P,np.interp(np.arange(len(P)),[0,20],[z0,1.25])]
f2={'p':[x for x in r['p'][:k]]+P.round(3).tolist(),'t':r['t'][:k]+['hall']*len(P),'order':r['order']}
json.dump(f2,open('route2.json','w'),separators=(',',':'))
# elevator
DU=np.array([.6526,-.7577]);N=np.array([.7577,.6526])
out=dict(stairs=Ps.round(3).tolist(),rooms={k:dict(x=v['x'],p=L2W(v['p']).round(3).tolist()) for k,v in rooms.items()},hall=dict(y=Y,z=H),R=[R[0,0],R[0,1],R[1,0],R[1,1]],o=o.round(4).tolist())
json.dump(out,open('paths.json','w'))
im=np.full((200*4,720*4,3),30,np.uint8);v=(np.clip(D3/.8,0,1)*200).astype(np.uint8);im=cv2.cvtColor(cv2.resize(np.flipud(v.T),None,fx=4,fy=4),cv2.COLOR_GRAY2BGR)
for nm,v in rooms.items():
    q=((v['p'][:,:2]-O3[:2])/S*4).astype(int);q[:,1]=800-q[:,1];cv2.polylines(im,[q],0,(0,0,255),3)
cv2.polylines(im,[np.c_[((Q[:,0]-O3[0])/S*4).astype(int),800-((Q[:,1]-O3[1])/S*4).astype(int)]],0,(0,255,255),3);cv2.imwrite('paths.png',im[:,:2400])
