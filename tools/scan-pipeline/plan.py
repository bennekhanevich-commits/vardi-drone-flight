import numpy as np,heapq,json
from scipy import ndimage as nd
from scipy.interpolate import PchipInterpolator
G=np.load('G.npy');S=.05;O=np.array([-4.,-25.,-.1])
hi=np.load('hi.npy');lo=np.load('lo.npy')
def wall(a,b):
    for k in np.linspace(0,1,400):
        x,y=a[0]+k*(b[0]-a[0]),a[1]+k*(b[1]-a[1]);G[int((x+4)/S),int((y+25)/S),:]=1
for a,b in(((9.7,-5.65),(12,-8.3)),((10.2,-13.7),(12.3,-13.7)),((8.5,-4.3),(9.4,-5.2)),((14.3,-11.1),(15.0,-11.8)),((22.5,-17.1),(26.2,-16.8))):wall(a,b)
hi=nd.distance_transform_edt(~G[:,:,23:34].any(2))*S
A=np.array([8.0,0.0]);d=np.array([14.9,-17.3]);d/=np.hypot(*d);n=np.array([d[1],-d[0]])
W=lambda u,v:tuple(A+u*d+v*n)
def path(D,a,b,mn=.24):
    c=lambda p:(int((p[0]+4)/S)//2,int((p[1]+25)/S)//2);D=D[::2,::2]
    s,g=c(a),c(b);q=[(0,s)];best={s:0};prev={}
    while q:
        f,p=heapq.heappop(q)
        if p==g:break
        for dx in(-1,0,1):
            for dy in(-1,0,1):
                if not(dx or dy):continue
                m=(p[0]+dx,p[1]+dy)
                if not(0<=m[0]<D.shape[0] and 0<=m[1]<D.shape[1]):continue
                C=D[m]
                if C<mn and m!=g and p!=s:continue
                k=best[p]+np.hypot(dx,dy)*(1+.35/max(C,.05)**1.5)
                if k<best.get(m,1e9):best[m]=k;prev[m]=p;heapq.heappush(q,(k+np.hypot(m[0]-g[0],m[1]-g[1]),m))
    if g not in prev:raise SystemExit(('no path',a,b,D[s],D[g]))
    o=[g]
    while o[-1]!=s:o.append(prev[o[-1]])
    return np.array([(x*.1-3.95,y*.1-24.95) for x,y in o[::-1]])
L=lambda P:np.hypot(*np.diff(P,axis=0).T).sum()
rooms={ # door-in-hall point, loop
'shakuf':((20.0,-16.6),[(20.1,-18.6),(18.9,-19.6),(19.0,-21.0),(21.6,-21.1),(21.2,-19.4),(20.1,-18.6)]),
'art':((16.8,-17.2),[(14.8,-18.0),(9.2,-18.2),(8.8,-20.6),(14.2,-20.6),(14.8,-18.0)]),
'r4':((26.0,-15.6),[(28.3,-16.2),(29.4,-17.6),(30.8,-19.2),(30.5,-21.0),(29.2,-20.4),(28.2,-17.6),(28.3,-16.2)]),
'r3':((6.4,-14.5),[(4.7,-15.2),(4.7,-20.6),(2.4,-20.6),(2.4,-15.2),(4.7,-15.2)]),
'r1':((5.8,1.3),[(4.4,3.0),(2.9,4.4),(-1.4,1.3),(-.3,-1.0),(3.6,2.2),(4.4,3.0)])}
start=(3.95,-3.5)
pieces=[]
P=path(np.minimum(hi,np.maximum(lo,.0)*1.0+9*(np.add.outer(np.arange(740)*.05-4,np.arange(640)*.05-25)>3.2)),start,(5.9,-.1),.22);pieces.append(('r2',P))
P=path(hi,(5.9,-.1),W(-1.0,1.55));pieces.append(('hall',P))
pieces.append(('legs',np.array([W(-.4,1.4),W(.45,1.05),W(.95,.62),W(1.2,.4)]+[W(u,.33) for u in np.arange(1.3,8.3,.1)]+[W(8.7,.45),W(9.3,.85)])))
cur=W(10.0,1.3);last=pieces[-1]
left=set(rooms)
order=[];here=cur
nxt='shakuf'
while left:
    if nxt is None:
        ds={k:L(path(hi,here,rooms[k][0])) for k in left};nxt=min(ds,key=ds.get);print(order[-1],'->',{k:round(float(v),1) for k,v in ds.items()})
    door,loop=rooms[nxt];pieces.append(('hall',path(hi,here,door)))
    q=[path(hi,door,loop[0])]+[path(hi,a,b) for a,b in zip(loop,loop[1:])]
    pieces.append((nxt,np.vstack(q)))
    pieces.append((nxt+'x',path(hi,loop[-1],door)));here=door;left.discard(nxt);order.append(nxt);nxt=None
pieces.append(('hall',path(hi,here,(6.6,1.0) if order[-1]=='r1' else here)))
X=np.vstack([p for _,p in pieces]);tag=sum([[t]*len(p) for t,p in pieces],[])
k=np.r_[True,np.hypot(*np.diff(X,axis=0).T)>1e-6];X=X[k];tag=[t for t,g in zip(tag,k) if g]
s=np.r_[0,np.cumsum(np.hypot(*np.diff(X,axis=0).T))];t=np.arange(0,s[-1],.05)
XY=np.c_[np.interp(t,s,X[:,0]),np.interp(t,s,X[:,1])];tg=[tag[i] for i in np.searchsorted(s,t).clip(0,len(tag)-1)]
XY=nd.gaussian_filter1d(XY,7,axis=0,mode='nearest')
leg=np.array([g=='legs' for g in tg]);i0,i1=np.flatnonzero(leg)[[0,-1]]
z=np.full(len(t),1.35);
door2=np.flatnonzero(np.array(tg)!='r2')[0]
z[:door2]=np.where((XY[:door2]-start)[:,1]<2.0,.7,1.16);z[door2:i1+1]=1.16;z=nd.gaussian_filter1d(z,14,mode='nearest')
rng=np.arange(len(t));w=1-np.array([g in('hall','legs','r2') or g.endswith('x') for g in tg]);z+=nd.gaussian_filter1d(w.astype(float),20)*.12*np.sin(t*.9)
# clearance 3d
sub=G.copy();Dz=nd.distance_transform_edt(~sub)*S
P3=np.c_[XY,z];j=((P3-O)/S).astype(int);cl=Dz[tuple(j.T)]
for g in dict.fromkeys(tg):
    m=np.array([x==g for x in tg]);a=np.argmin(np.where(m,cl,9));print(g,'min clr %.2f'%cl[a],P3[a].round(2),'len %.1f'%(m.sum()*.05))
print('total',t[-1],order)
json.dump(dict(p=P3[::2].round(3).tolist(),t=[g for g in tg[::2]],order=order),open('path.json','w'))
from PIL import Image,ImageDraw
I=Image.open('hi.png');D=ImageDraw.Draw(I)
pt=[((x+4)*40,1280-(y+25)*40) for x,y in XY];D.line(pt,fill='#00c0ff',width=3);D.line([p for p,g in zip(pt,leg) if g],fill='#ff40a0',width=4);I.save('route.png')
