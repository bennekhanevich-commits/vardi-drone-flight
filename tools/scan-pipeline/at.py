# what triangle sits where the doorway glitch is
import numpy as np
from embreex import rtcore_scene as rs
from embreex.mesh_construction import TriangleMesh
import json
PX=np.load('mp/PX.npy');S=np.load('mp/S1.npy');F=np.load('mp/F1.npy');T=np.concatenate([PX,S,F]).astype(np.float32);sc=rs.EmbreeScene();TriangleMesh(sc,T)
J=json.load(open('app/route.json'));p=np.array([q[:3] for q in J['p']]);d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]
for s in(1.5,2.6,3.2):
    i=np.searchsorted(d,s);print(s,p[i],(p[i+5]-p[i]))
i=np.searchsorted(d,2.7);e=p[i];f=p[i+5]-e;yaw=np.arctan2(f[1],f[0])
for a in(20,12,5,0,-5,-8,-10,-12,-16,-20):
  for z in(-10,0,10,20):
    y=yaw+np.radians(a);v=np.float32([[np.cos(y),np.sin(y),np.tan(np.radians(z))]]);h=sc.run(np.float32([e]),v)[0];k='proxy' if h<len(PX) else 'slab' if h<len(PX)+len(S) else 'furn';print(a,z,k,T[h].mean(0).round(2) if h>=0 else None,end=' | ')
  print()
