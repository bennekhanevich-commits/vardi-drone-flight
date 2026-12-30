# which scan point the camera stands at, for every 10 cm of the route
import numpy as np,json
from embreex import rtcore_scene as rs
from embreex.mesh_construction import TriangleMesh
T=np.concatenate([np.load(f'mp/{f}.npy') for f in('PX','S1b','S2','F1')]).astype(np.float32);sc=rs.EmbreeScene();TriangleMesh(sc,T)
R=np.array([q[:3] for q in json.load(open('app/route.json'))['p']]);C=np.array([p['c'] for p in json.load(open('app/ph/geo2.json'))['pts']]);n=len(R)
def vis(a,b):
    d=b-a;L=np.linalg.norm(d,axis=1);h=np.asarray(sc.run(a.astype(np.float32),(d/L[:,None]).astype(np.float32),query='DISTANCE'));return h>L-.05
V=np.zeros((n,35));D=np.linalg.norm(R[:,None]-C[None],axis=2)
for k in range(35):
    for o in((0,0,0),(.12,0,0),(-.12,0,0),(0,.12,0),(0,-.12,0)):V[:,k]+=vis(np.repeat(C[k][None],n,0),R+o)/5
h=np.gradient(R,axis=0);h/=np.maximum(np.linalg.norm(h,axis=1,keepdims=True),1e-6);w=R[:,None]-C[None];ah=(w*h[:,None]).sum(2)/D
cost=(1-V)*9+np.maximum(0,1.15-D)*9+np.maximum(0,D-2.6)*.7+np.maximum(0,D-5)*2-.35*ah
PP=np.zeros((35,35))
for a in range(35):
    b=[j for j in range(35) if j!=a];PP[a,b]=~vis(np.repeat(C[a][None],34,0),C[b])
sw=9+np.linalg.norm(C[:,None]-C[None],axis=2)*1.2+PP*14;np.fill_diagonal(sw,0)
c=cost[0].copy();B=np.zeros((n,35),int)
for i in range(1,n):m=c[:,None]+sw;B[i]=m.argmin(0);c=m.min(0)+cost[i]
s=[int(c.argmin())]
for i in range(n-1,0,-1):s.append(int(B[i][s[-1]]))
s=np.array(s[::-1]);i=np.arange(n);print('changes',(np.diff(s)!=0).sum(),'points used',len(set(s)),'drone hidden %',round(100*(V[i,s]<.5).mean(),1),'dist',np.percentile(D[i,s],[0,5,50,95,100]).round(2),'hops through walls',int(sum(PP[a,b] for a,b in zip(s[:-1],s[1:]))))
r=[];
for k in s:
    if r and r[-1][0]==k:r[-1][1]+=1
    else:r.append([int(k),1])
json.dump(r,open('app/ph/tour.json','w'));print(r)
bad=np.nonzero(V[i,s]<.5)[0];print('hidden at m',sorted(set((bad/10).round().astype(int))))
