# torn upright flat things (doors, boards, cabinet sides, screens) -> clean panels; free-standing chairs -> removed here, modelled in the page
import numpy as np,cv2,json,time,trimesh
from scipy import ndimage as nd
from shapely.geometry import Polygon
from multiprocessing import Pool
t0=time.time();T=np.load('mp/R1.npy');cn=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);l=np.maximum(np.linalg.norm(cn,axis=1),1e-12);N=cn/l[:,None];A=l/2;C=T.mean(1)
drop=np.zeros(len(T),bool);keep=[]
for x in json.load(open('mp/chairs.json')):
    if 'yaw' not in x or not x['sc']:continue
    c=np.array(x['c']);sc=np.array(x['sc'],float);bc=np.array(x['bc'],float);uu=(c[:2]-[8,0])@[.6526,-.7577];vv=(c[:2]-[8,0])@[-.7577,-.6526]
    if -1<uu<12 and -1<vv<1.5:continue
    blue=max(sc[2]-sc[0],bc[2]-bc[0])>28;green=max(sc[1]-sc[0],bc[1]-bc[0])>25;dark=sc.max()<120 and bc.max()<135
    if not(blue or green or dark) or x['n']<700 or not .38<c[2]<.52 or min(x['w'],x['h'])<.27:continue
    if any(np.hypot(*(np.array(k['c'][:2])-c[:2]))<.42 for k in keep):continue
    # one clean colour per chair, taken from its more colourful part
    f=max((sc,bc),key=lambda q:np.ptp(q));x['col']=[int(v) for v in(f if blue or green else np.minimum(sc,bc))];keep.append(x)
    a=np.array([np.cos(x['yaw']),np.sin(x['yaw'])]);o=np.array([-a[1],a[0]]);d=C[:,:2]-c[:2];p=d@a;q=np.abs(d@o);z=C[:,2]
    drop|=(q<.3)&(p>-.3)&(p<.36)&(z<c[2]+.05)|(q<.29)&(p>x['bd']-.1)&(p<x['bd']+.12)&(z<x['bt']+.05)
print('chairs',len(keep),'tris removed',drop.sum());json.dump([dict(c=x['c'],y=x['yaw'],b=x['bd'],t=x['bt'],k=x['col']) for x in keep],open('app/ph/chairs.json','w'),separators=(',',':'))
T,N,A,C=T[~drop],N[~drop],A[~drop],C[~drop]
n=np.ceil(A/1e-4*1.3).astype(int)+2;ix=np.repeat(np.arange(len(T)),n);r=np.random.default_rng(0).random((len(ix),2));m=r.sum(1)>1;r[m]=1-r[m];a=T[ix];P=a[:,0]+r[:,:1]*(a[:,1]-a[:,0])+r[:,1:]*(a[:,2]-a[:,0]);PN=N[ix]
g=.015;cell=4.;K=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(11,11));K3=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(9,9))
def job(k):
    m=(np.floor(P[:,:2]/cell).astype(int)==k).all(1)&(np.abs(PN[:,2])<.35);p,pn=P[m],PN[m];used=np.zeros(len(p),bool);cand=[];o0=(k+.5)*cell
    if len(p)<2000:return []
    for h in range(60):
        t=np.pi*h/60;nn=np.array([np.cos(t),np.sin(t)]);al=np.abs(pn[:,:2]@nn)>.955;d=(p[:,:2]-o0)@nn;H=np.bincount(((d[al]+4)/.01).astype(int),minlength=802).astype(float);H=np.convolve(H,np.ones(5),'same')
        for _ in range(40):
            b=H.argmax()
            if H[b]<1800:break
            cand.append((H[b],h,b*.01-3.995));H[max(0,b-4):b+5]=0
    cand.sort(reverse=True);out=[]
    for _,h,o in cand[:500]:
        t=np.pi*h/60;nn=np.array([np.cos(t),np.sin(t)]);s=np.array([-nn[1],nn[0]]);d=(p[:,:2]-o0)@nn-o;w=(np.abs(d)<.024)&~used&(np.abs(pn[:,:2]@nn)>.93)
        if w.sum()<1500:continue
        S=(p[w,:2]-o0)@s;Z=p[w,2];M=np.zeros((420,240),np.uint8);M[((S+3.1)/g).astype(int).clip(0,419),(Z/g+5).astype(int).clip(0,239)]=1
        M=cv2.morphologyEx(cv2.morphologyEx(M,cv2.MORPH_CLOSE,K),cv2.MORPH_OPEN,K3);L,nl=nd.label(M)
        for j in range(1,nl+1):
            B=(L==j).astype(np.uint8);ar=B.sum()*g*g
            if ar<.1:continue
            cs,_=cv2.findContours(B,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE);ct=max(cs,key=cv2.contourArea);hull=cv2.contourArea(cv2.convexHull(ct))*g*g
            if ar/max(hull,1e-6)<.55:continue
            rc=cv2.minAreaRect(ct);ra=rc[1][0]*rc[1][1]*g*g
            poly=cv2.boxPoints(rc) if ar/ra>.86 else cv2.approxPolyDP(ct,2.2,True)[:,0]
            poly=poly.astype(float);S_=poly[:,1]*g-3.1+g/2;Z_=(poly[:,0]-5)*g+g/2;q=Polygon(np.c_[S_,Z_]).buffer(0)
            if q.area<.09 or q.geom_type!='Polygon':continue
            Bd=cv2.dilate(B,np.ones((5,5),np.uint8));sa=(p[:,:2]-o0)@s;hit=(np.abs(d)<.03)&(Bd[((sa+3.1)/g).astype(int).clip(0,419),(p[:,2]/g+5).astype(int).clip(0,239)]>0)
            if (hit&~used).sum()<900:continue
            used|=hit;x,y=q.exterior.xy;me=trimesh.creation.extrude_polygon(q,.02,engine='earcut');v=me.vertices;xy=o0+nn*(o+v[:,2:]-.01)+v[:,:1]*s;out.append((np.c_[xy,np.maximum(v[:,1],.003)][me.faces],Bd,nn,s,o,o0))
    return out
if __name__=='__main__':
    ks=np.unique(np.floor(P[:,:2]/cell).astype(int),axis=0)
    with Pool(4) as pool:res=[x for r in pool.map(job,ks,chunksize=1) for x in r]
    d2=np.zeros(len(T),bool)
    for q,Bd,nn,s,o,o0 in res:
        rel=T[:,:,:2]-o0;w=(np.abs(rel@nn-o)<.036).all(1)&(np.abs(C[:,:2]-o0)<2.05).all(1);i=np.nonzero(w)[0];sa=(C[i,:2]-o0)@s;d2[i]|=Bd[((sa+3.1)/g).astype(int).clip(0,419),(C[i,2]/g+5).astype(int).clip(0,239)]>0
    V=np.concatenate([x[0] for x in res]);print('panels',len(res),'tris',len(V),'area',round(sum(trimesh.Trimesh(*[x[0].reshape(-1,3),np.arange(len(x[0])*3).reshape(-1,3)]).area for x in res)/2),'scan tris replaced',d2.sum(),'of',len(T),round(time.time()-t0))
    np.save('mp/S2.npy',V);np.save('mp/R2.npy',T[~d2])
