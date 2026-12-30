import numpy as np,cv2,json,pickle
from PIL import Image
from scipy import ndimage as nd
from scipy.spatial import cKDTree
T=np.load('mp/F0.npy');c=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);A=np.linalg.norm(c,axis=1)/2;nz=np.abs(c[:,2])/np.maximum(2*A,1e-12)
n=np.ceil(A/1e-4*1.2).astype(int)+2;i=np.repeat(np.arange(len(T)),n);r=np.random.default_rng(0).random((len(i),2));m=r.sum(1)>1;r[m]=1-r[m];a=T[i];P=a[:,0]+r[:,:1]*(a[:,1]-a[:,0])+r[:,1:]*(a[:,2]-a[:,0]);nzp=nz[i]
H=pickle.load(open('mp/hd.pkl','rb'));names=sorted({h[0] for h in H});VC=[];VP=[]
for t,Q,U,F in H:
    im=np.asarray(Image.open(f'app/hd/t{names.index(t)}.jpg').convert('RGB').resize((1024,1024)));VC.append(im[(U[:,1]*1023).astype(int).clip(0,1023),(U[:,0]*1023).astype(int).clip(0,1023)]);VP.append(Q)
VC=np.concatenate(VC);KV=cKDTree(np.concatenate(VP))
def col(p):
    p=p[::max(1,len(p)//400)];return VC[KV.query(p)[1]].astype(float)
g=.015;lo=P.min(0)[:2]-.3;W=tuple(((P.max(0)[:2]-lo+.3)/g).astype(int));KP=cKDTree(P[:,:2])
def grid(s,v=1):
    M=np.zeros(W,np.uint8);q=((P[s,:2]-lo)/g).astype(int);M[q[:,0],q[:,1]]=v;return M
s=(nzp>.75)&(P[:,2]>.36)&(P[:,2]<.54);M=cv2.morphologyEx(grid(s),cv2.MORPH_CLOSE,np.ones((7,7),np.uint8))
D=cv2.distanceTransform(M,cv2.DIST_L2,5)*g
E=(D>.075).astype(np.uint8);L,k=nd.label(E);out=[]
for j in range(1,k+1):
    xy=np.argwhere(L==j).astype(np.float32)
    if len(xy)*g*g<.012:continue
    (cx,cy),(w,h),an=cv2.minAreaRect(xy);w=w*g+.15;h=h*g+.15
    if not(.24<min(w,h) and max(w,h)<.66):continue
    t=np.radians(an);u=np.array([np.cos(t),np.sin(t)]);v=np.array([-u[1],u[0]]);C=np.array([cx,cy])*g+lo+g/2
    near=np.array(KP.query_ball_point(C,.45));p=P[near];d=p[:,:2]-C;sm=(np.abs(d)<.15).all(1)&(p[:,2]>.34)&(p[:,2]<.56);z=np.median(p[sm,2]) if sm.any() else .44
    b=(p[:,2]>z+.17)&(p[:,2]<z+.46)&(nzp[near]<.6);best=(0,None)
    for ax in(u,-u,v,-v):
        o=np.array([-ax[1],ax[0]]);q=b&(d@ax>.1)&(d@ax<.36)&(np.abs(d@o)<.22)
        ext=np.ptp(d[q]@o) if q.sum()>50 else 0;sc=q.sum()*(ext>.25)
        # a backrest has free space above it, a wall doesn't
        if sc>best[0]:best=(sc,ax,q)
    x=dict(c=[*C.round(3).tolist(),round(float(z),3)],w=round(float(w),2),h=round(float(h),2),n=int(best[0]))
    if best[0]>350:
        ax=best[1];q=best[2];o=np.array([-ax[1],ax[0]]);x['yaw']=round(float(np.arctan2(ax[1],ax[0])),3);x['bd']=round(float(np.median(d[q]@ax)),3);x['bt']=round(float(np.percentile(p[q,2],97)),3);x['bo']=round(float(np.median(d[q]@o)),3)
        x['bc']=np.median(col(p[q]),0).astype(int).tolist()
    x['sc']=np.median(col(p[sm]),0).astype(int).tolist() if sm.any() else None
    out.append(x)
print(len(out),'seats',sum('yaw' in x for x in out),'with back');json.dump(out,open('mp/chairs.json','w'))
im=np.full((*W,3),255,np.uint8);q=((P[:,:2]-lo)/g).astype(int);hh=P[:,2]<1.1;im[q[hh,0],q[hh,1]]=(205,205,205);im[M>0]=(150,170,230)
for x in out:
    p0=((np.array(x['c'][:2])-lo)/g).astype(int)
    if 'yaw' in x:
        a_=np.array([np.cos(x['yaw']),np.sin(x['yaw'])]);cv2.circle(im,(int(p0[1]),int(p0[0])),13,x['sc'],-1);p1=p0+(a_*18).astype(int);cv2.line(im,(int(p0[1]),int(p0[0])),(int(p1[1]),int(p1[0])),(255,0,0),3)
    else:cv2.circle(im,(int(p0[1]),int(p0[0])),13,(255,160,0),2)
im=im.transpose(1,0,2)[::-1];print(im.shape);Image.fromarray(im).save('ca.png')
