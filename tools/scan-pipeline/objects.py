# torn upright flat things (doors, boards, cabinet sides, screens) -> clean panels; free-standing chairs -> removed here, modelled in the page
import numpy as np,cv2,json,time,trimesh
from scipy import ndimage as nd
from shapely.geometry import Polygon
from multiprocessing import Pool
t0=time.time();T=np.load('mp/R1.npy');cn=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);l=np.maximum(np.linalg.norm(cn,axis=1),1e-12);N=cn/l[:,None];A=l/2;C=T.mean(1)
drop=np.zeros(len(T),bool);keep=[]
R4=lambda c:(c[...,0]>28.03)&(c[...,0]<31.8)&(c[...,1]>-22.15)&(c[...,1]<-15.35)&~((c[...,0]<28.95)&(c[...,1]<-20.7))
src=[x for x in json.load(open('mp/chairs.json')) if not R4(np.array(x['c'][:2]))]
HID=[(1.6,-17.47),(1.6,-18.42),(1.58,-20.76),(2.45,-21.8)]
src=[x for x in src if min(np.hypot(x['c'][0]-a,x['c'][1]-b) for a,b in HID)>.2]
# room 4, placed by hand from the scan slice and the photos: x, y, direction of the backrest in degrees
H4=[(29.05,-16.12,90),(28.42,-16.05,90),(29.92,-15.68,90),(30.42,-15.77,90),(30.28,-17.15,-90),(29.25,-17.3,90),(29.8,-18.2,0),(30.42,-18.85,0),(30.42,-19.35,-90),(30.45,-20.02,0),(30.46,-20.53,-8),(30.83,-17.62,0),(31.42,-16.65,-8),(31.4,-17.85,12),(31.6,-19.5,0),(31.62,-20.03,0),(31.56,-20.53,14),(29.8,-20.78,20),(29.55,-19.4,180),(30.72,-21.72,-90),(31.35,-21.68,-90)]
src+=[dict(c=[x,y,.45],yaw=np.radians(a),w=.4,h=.4,n=9999,sc=[72,72,75],bc=[72,72,75],bd=.22,bt=.83,pale=1) for x,y,a in H4]
B3=[(1.68,-17.45,0),(1.68,-18.42,0),(1.68,-20.76,0),(2.4,-21.75,90),(2.75,-17.75,180),(2.87,-18.6,180),(2.87,-19.45,180),(2.87,-20.2,180),(3.9,-16.45,0),(4.,-18.42,0),(2.18,-16.33,-90)]
src+=[dict(c=[x,y,.45],yaw=np.radians(a),w=.4,h=.4,n=9999,sc=[28,66,170],bc=[28,66,170],bd=.22,bt=.83,pale=2) for x,y,a in B3]
src+=[dict(c=[x,y,.45],yaw=np.radians(a),w=.4,h=.4,n=9999,sc=[62,62,66],bc=[62,62,66],bd=.22,bt=.8,pale=2) for x,y,a in[(3.9,-19.5,0),(10.3,-19.85,90),(11.42,-20.05,90),(12.55,-20.05,90),(13.65,-20.05,90)]]
def UT(c):
    x,y=c[...,0],c[...,1];p=(x+2.)*.7577+(y-1.1)*.6526;q=-(x+2.)*.6526+(y-1.1)*.7577
    return (x>2.45)&(x<4.25)&(y>-20.8)&(y<-15.5)|(x>9.3)&(x<14.1)&(y>-21.05)&(y<-19.45)|(p>.1)&(p<3.75)&(q>-.05)&(q<.72)
for x in src:
    if 'yaw' not in x or not x['sc']:continue
    c=np.array(x['c']);sc=np.array(x['sc'],float);bc=np.array(x['bc'],float);uu=(c[:2]-[8,0])@[.6526,-.7577];vv=(c[:2]-[8,0])@[-.7577,-.6526]
    if -1<uu<12 and -1<vv<1.5:continue
    blue=max(sc[2]-sc[0],bc[2]-bc[0])>28;green=max(sc[1]-sc[0],bc[1]-bc[0])>25;dark=sc.max()<150 and np.ptp(sc)<26 and bc.max()<190
    if not(blue or green or dark) or x['n']<700 or not .38<c[2]<.52 or min(x['w'],x['h'])<.27:continue
    if not x.get('pale') and any(np.hypot(*(np.array(k['c'][:2])-c[:2]))<.42 for k in keep):continue
    # one clean colour per chair, taken from its more colourful part
    f=max((sc,bc),key=lambda q:np.ptp(q));x['col']=[int(v) for v in(f if blue or green else np.minimum(sc,bc))];keep.append(x)
    a=np.array([np.cos(x['yaw']),np.sin(x['yaw'])]);o=np.array([-a[1],a[0]]);d=C[:,:2]-c[:2];p=d@a;q=np.abs(d@o);z=C[:,2]
    low=(q<.3)&(p>-.3)&(p<.36)&(z<c[2]-.12)
    if not x.get('pale') and A[low&(z>.05)].sum()>.1:low[:]=False
    drop|=low|(q<.3)&(p>-.3)&(p<.36)&(z<c[2]+.05)&(z>=c[2]-.12)|(q<.29)&(p>x['bd']-.1)&(p<x['bd']+.12)&(z<x['bt']+.05)
print('chairs',len(keep),'tris removed',drop.sum());json.dump([dict(c=x['c'],y=x['yaw'],b=x['bd'],t=x['bt'],k=x['col'],**({'p':1} if x.get('pale')==1 else {})) for x in keep],open('app/ph/chairs.json','w'),separators=(',',':'))
T,N,A,C=T[~drop],N[~drop],A[~drop],C[~drop]

# hand-measured things: two carts, two white cabinets, the folded glass doors
F0=np.array([12.2,-8.4]);DU=np.array([.6526,-.7577]);DV=np.array([.7577,.6526])
def box(O,U,V_,u0,u1,v0,v1,z0,z1):
    w=np.array([[*(O+U*a+V_*b),z] for a in(u0,u1) for b in(v0,v1) for z in(z0,z1)]);return w[np.array([(0,1,3),(0,3,2),(4,6,7),(4,7,5),(0,4,5),(0,5,1),(2,3,7),(2,7,6),(0,2,6),(0,6,4),(1,5,7),(1,7,3)])]
def prism(O,U,V_,u0,u1,vz):
    a=[np.array([*(O+U*u0+V_*v),z]) for v,z in vz];b=[np.array([*(O+U*u1+V_*v),z]) for v,z in vz];n=len(vz);t=[]
    for i in range(n):j=(i+1)%n;t+=[(a[i],a[j],b[j]),(a[i],b[j],b[i])]
    for i in range(1,n-1):t+=[(a[0],a[i+1],a[i]),(b[0],b[i],b[i+1])]
    return np.array(t)
def cut(O,U,V_,u0,u1,v0,v1,z0,z1):
    d=C[:,:2]-O;a=d@U;b=d@V_;return (a>u0)&(a<u1)&(b>v0)&(b<v1)&(C[:,2]>z0)&(C[:,2]<z1)
TB=[(28.7,-16.37,-6),(29.92,-16.5,-6),(29.33,-17.45,-4),(29.7,-18.35,90),(29.68,-19.55,90),(29.65,-21.05,90),(30.88,-16.9,90),(30.88,-18.12,90),(30.88,-19.34,90),(30.88,-20.45,90),(31.0,-21.36,-1)]+[(x,y,90) for x in(3.0,3.72) for y in(-16.25,-17.45,-18.65,-19.9)]+[(x,-20.45,0) for x in(9.95,11.15,12.35,13.5)]+[(-1.2+.7577*k+.6526*-.1,2.0+.6526*k,40.7) for k in(-.35,.95,2.2)]
json.dump([[x,y,round(float(np.radians(a)),3)] for x,y,a in TB],open('app/ph/tables.json','w'))
X=np.array([1.,0]);Y=np.array([0,1.]);Zr=np.zeros(2)
S2=[box(F0,DU,DV,1.1,1.86,-.18,.57,.11,1.135),prism(F0,DU,DV,1.95,3.06,[(-.13,.09),(.405,.09),(.405,.84),(.27,.975),(-.13,.975)]),box(Zr,X,Y,18.5,19.2,-17.91,-17.72,.01,2.48),box(Zr,X,Y,20.63,21.5,-17.93,-17.7,.01,2.48)]
d=cut(F0,DU,DV,-.08,1.1,-.24,.63,0,1.03)|cut(F0,DU,DV,1.04,1.92,-.24,.64,0,1.165)|cut(F0,DU,DV,1.88,3.14,-.2,.48,0,1.02)|cut(Zr,X,Y,18.42,19.4,-18.,-17.55,0,2.6)|cut(Zr,X,Y,20.55,21.6,-18.02,-17.55,0,2.6)
d|=(R4(C)|UT(C))&(C[:,2]<.67)
# best fit of a cart outline to the tray in room 2
m=(C[:,0]>1.7)&(C[:,0]<3.3)&(C[:,1]>-2.2)&(C[:,1]<-.3)&(C[:,2]>.6)&(C[:,2]<.85);p=C[m][:,:2];w=A[m];best=(-1,)
for t in np.radians(np.arange(10,60,2)):
    U=np.array([np.cos(t),np.sin(t)]);V_=np.array([-U[1],U[0]]);a=p@U;b=p@V_
    for u in np.arange(a.min(),a.max()-.9,.03):
        for v in np.arange(b.min(),b.max()-.55,.03):
            s_=w[(a>u)&(a<u+1.02)&(b>v)&(b<v+.68)].sum()
            if s_>best[0]:best=(s_,t,u,v,w.sum())
print('cart fit',best);t=best[1];U=np.array([np.cos(t),np.sin(t)]);V_=np.array([-U[1],U[0]]);O=U*best[2]+V_*best[3];d|=cut(O,U,V_,-.08,1.25,-.08,.76,0,1.1)
carts=[dict(o=O.round(3).tolist(),y=round(float(t),3),l=1.02,w=.68,h=1),dict(o=(F0+DV*-.17).round(3).tolist(),y=round(float(np.arctan2(DU[1],DU[0])),3),l=1.0,w=.71,h=1)]
json.dump(carts,open('app/ph/carts.json','w'));np.save('mp/S2.npy',np.concatenate(S2));np.save('mp/R2.npy',T[~d]);print('kept',(~d).sum(),'of',len(d))

S=np.load('mp/S1.npy');c=S.mean(1);bad=(R4(c)|UT(c))&(S[:,:,2].max(1)<.68)
for x in keep:
    a=np.array([np.cos(x['yaw']),np.sin(x['yaw'])]);q=c[:,:2]-x['c'][:2];bad|=(np.abs(q@a)<.3)&(np.abs(q@np.array([-a[1],a[0]]))<.3)&(c[:,2]>.25)&(c[:,2]<x['c'][2]+.07)
print('slab bits dropped',bad.sum());np.save('mp/S1b.npy',S[~bad])
