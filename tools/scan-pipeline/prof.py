import re
s=open('zoom.py').read();exec(s[:s.index("S=np.load")])
A0=np.array([12.2,-8.4]);DU=np.array([.6526,-.7577]);DV=np.array([.7577,.6526])
u=(P[:,:2]-A0)@DU;v=(P[:,:2]-A0)@DV
print('u: vmin vmax ztop(95) z-hist')
for a in np.arange(-.3,7,.15):
    m=(u>a)&(u<a+.15)&(v>-.35)&(v<1.1)&(P[:,2]>.05)&(P[:,2]<1.6)
    if m.sum()<30:print(round(a,2),'-');continue
    p=P[m];print(round(a,2),np.percentile(v[m],[3,97]).round(2),np.percentile(p[:,2],[50,90,98]).round(2),np.histogram(p[:,2],np.arange(0,1.7,.1))[0])
for nm,b in dict(cart2=(1.85,3.1,-1.9,-.5),d1=(18.45,19.4,-17.95,-17.55),d2=(20.5,21.6,-18,-17.5)).items():
    m=(P[:,0]>b[0])&(P[:,0]<b[1])&(P[:,1]>b[2])&(P[:,1]<b[3])&(P[:,2]>.05);p=P[m];print(nm,m.sum(),np.percentile(p,[2,98],0).round(2).tolist(),np.histogram(p[:,2],np.arange(0,2.5,.1))[0]);print(cv2.minAreaRect(p[p[:,2]>.15][:,:2].astype(np.float32)))
