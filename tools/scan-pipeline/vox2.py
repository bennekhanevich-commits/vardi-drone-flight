import pickle,numpy as np
from scipy import ndimage as nd
from PIL import Image,ImageDraw
T=np.concatenate([pickle.load(open('hdcut.pkl','rb')),np.concatenate([P[F] for _,_,P,U,F in pickle.load(open('mesh.pkl','rb'))])]).astype(float)
O=np.array([-4.,-25.,-.1]);S=.05;N=(740,640,60)
G=np.zeros(N,bool)
e=np.linalg.norm(np.stack([T[:,1]-T[:,0],T[:,2]-T[:,1],T[:,0]-T[:,2]],1),axis=2).max(1)
k=np.ceil(e/.035).astype(int).clip(1,400)
for m in np.unique(k):
    t=T[k==m];a,b=np.meshgrid(np.arange(m+1),np.arange(m+1));o=a+b<=m;a=a[o]/m;b=b[o]/m
    for i in range(0,len(t),2000):
        q=t[i:i+2000];p=q[:,None,0]+a[None,:,None]*(q[:,1]-q[:,0])[:,None]+b[None,:,None]*(q[:,2]-q[:,0])[:,None]
        j=((p.reshape(-1,3)-O)/S).astype(int);g=((j>=0)&(j<N)).all(1);G[tuple(j[g].T)]=1
np.save('G.npy',G)
def sl(a,b):return G[:,:,int((a+.1)/S):int((b+.1)/S)].any(2)
for nm,a,b in(('hi',1.05,1.6),('lo',.45,.95)):
    B=sl(a,b);D=nd.distance_transform_edt(~B)*S;np.save(nm+'.npy',D)
    I=Image.fromarray((np.clip(D/.8,0,1)*255).astype(np.uint8).T[::-1]).convert('RGB').resize((1480,1280),0);dr=ImageDraw.Draw(I)
    for g in range(-4,33,2):dr.line([((g+4)*40,0),((g+4)*40,1280)],fill='#a22');dr.text(((g+4)*40+2,2),str(g),fill='yellow')
    for g in range(-24,7,2):dr.line([(0,1280-(g+25)*40),(1480,1280-(g+25)*40)],fill='#a22');dr.text((2,1280-(g+25)*40),str(g),fill='yellow')
    I.save(nm+'.png')
