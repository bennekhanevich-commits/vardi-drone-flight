# replaces LaMa's guess by the same surface seen from a neighbouring clean photo:  xfer.py dst:src[:yaw,pitch,fov] ...
import sys;from pano import *
from embreex import rtcore_scene as rs
from embreex.mesh_construction import TriangleMesh
T=np.load('T3.npy').astype(np.float32);sc=rs.EmbreeScene();TriangleMesh(sc,T)
def cast(o,d):return np.asarray(sc.run(np.repeat(np.float32([o]),len(d),0) if np.ndim(o)==1 else o.astype(np.float32),d.astype(np.float32),query='DISTANCE'))
for a in sys.argv[1:]:
    p=a.split(':');k,j=int(p[0]),int(p[1]);v=tuple(map(float,p[2].split(',')));N=1600
    F=faces(k);G=faces(j);m3=cv2.imread(f'mask/m{k}.png',0);M=[m3[i//3*1024:(i//3+1)*1024,i%3*1024:(i%3+1)*1024] for i in range(6)];r3=lambda q:[np.repeat(x[...,None],3,2) for x in q]
    w=dirs(*v,N,N);im=look(k,F,w).astype(np.float32);m=(look(k,r3(M),w)[...,0]>60).astype(np.uint8);ring=(cv2.dilate(m,np.ones((61,61)))>0)&(cv2.dilate(m,np.ones((9,9)))==0)
    d=(w/np.linalg.norm(w,axis=2,keepdims=True)).reshape(-1,3);t=cast(C[k],d);X=C[k]+d*np.minimum(t,60)[:,None];vv=X-C[j];L=np.linalg.norm(vv,axis=1);ok=(t<50)&(cast(np.repeat(C[j][None],len(vv),0),vv/L[:,None])>L-.08-.012*L)
    m2=cv2.imread(f'mask/m{j}.png',0);M2=[m2[i//3*1024:(i//3+1)*1024,i%3*1024:(i%3+1)*1024] for i in range(6)];W2=vv.reshape(N,N,3);S=look(j,G,W2).astype(np.float32);ok=ok.reshape(N,N)
    if len(p)<4:ok&=look(j,r3(M2),W2)[...,0]<60
    ok=cv2.erode(cv2.morphologyEx(ok.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((9,9))),np.ones((5,5)))
    # slow colour match from the ring around the hole
    g=ring&(ok>0);D=np.where(g[...,None],im-S,0).astype(np.float32);ww=cv2.GaussianBlur(g.astype(np.float32),(0,0),60)+1e-4;D=cv2.GaussianBlur(np.clip(D,-50,50),(0,0),60)/ww[...,None];S=np.clip(S+D,0,255)
    al=cv2.GaussianBlur((cv2.dilate(m,np.ones((7,7)))&ok).astype(np.float32),(0,0),3);A=dict(tocube(k,v,(al*255).astype(np.uint8)))
    for i,c in tocube(k,v,S.astype(np.uint8),interp=cv2.INTER_CUBIC):
        q=A[i].astype(np.float32)[...,None]/255
        if q.max():F[i][:]=(F[i]*(1-q)+c*q+.5).clip(0,255).astype(np.uint8)
    cv2.imwrite(f'cur/t{k}.png',np.vstack([np.hstack(F[:3]),np.hstack(F[3:])]),[cv2.IMWRITE_PNG_COMPRESSION,1]);print(a,'filled %.2f'%((al>.5).sum()/max(1,m.sum())),'diff',np.abs(im-S)[g].mean().round(1))
