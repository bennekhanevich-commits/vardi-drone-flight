import pickle,numpy as np,json,base64,glob,re,concurrent.futures as c,os
from PIL import Image
H=pickle.load(open('mp/hd.pkl','rb'));KT=[];T=sorted({h[0] for h in H});I={t:i for i,t in enumerate(T)}
os.makedirs('app/hd',exist_ok=True)
def tex(t):
    f=glob.glob(f'raw/{t}_*x*.rgba')[0];w,h=map(int,re.findall(r'_(\d+)x(\d+)\.',f)[0]);im=Image.frombytes('RGBA',(w,h),open(f,'rb').read()).convert('RGB');s=0
    for q,z in((82,2048),(80,1024),(76,512)):
        k=im if w<=z else im.resize((z,z),3);k.save(f'app/hd/t{I[t]}_{z}.jpg',quality=q,optimize=True)
if not os.path.exists('app/hd/t60_512.jpg'):
    with c.ThreadPoolExecutor(4) as e:list(e.map(tex,T))
A=np.array([8,0]);DU=np.array([.6526,-.7577]);DV=np.array([-.7577,-.6526])
L=np.array([A+u*DU+v*DV for u in(1.73,2.82,2.94,4.04,4.16,5.26,5.38,6.49,6.61,7.71) for v in(.07,.6)])
V=np.concatenate([h[1] for h in H]);lo=V.min(0);sc=float((V.max(0)-lo).max()/65535);cut=0;G=[[] for _ in range(8)];sz=[0]*8
for t,P,U,F in H:
    C=P[F].mean(1);d=np.min(np.hypot(C[:,None,0]-L[None,:,0],C[:,None,1]-L[None,:,1]),1);k=~((d<.12)&(C[:,2]>.86)&(C[:,2]<1.6)&((C[:,:2]-A)@DV>.12));J=C[:,:2]-np.array([5.22,-.4]);ju=J@DU;jv=J@DV;k&=~((ju<-.04)&(ju>-.95)&(jv>-.3)&(jv<.4)&(C[:,2]>.12)&(C[:,2]<2.0)&~((ju<-.8)));cut+=(~k).sum();F=F[k];KT.append(P[F])
    g=int(np.argmin(sz));sz[g]+=len(P)*10+F.size*2;G[g].append((I[t],P,U,F))
n=0
pickle.dump(np.concatenate(KT),open('mp/hdcut.pkl','wb'))
for g,q in enumerate(G):
    b=b'';o=[]
    for t,P,U,F in q:
        e=dict(t=t,p=len(b),n=len(P));b+=np.round((P-lo)/sc).astype('<u2').tobytes();e['u']=len(b);b+=np.round(U*65535).astype('<u2').tobytes();e['i']=len(b);e['m']=int(F.size);b+=F.astype('<u2').tobytes()+(b'\0\0' if F.size%2 else b'');o.append(e);n+=len(F)
    json.dump(dict(c=o,b=base64.b64encode(b).decode()),open(f'app/hd/g{g}.json','w'))
box=[[P.min(0).tolist(),P.max(0).tolist()] for t in T for P in [np.concatenate([h[1] for h in H if h[0]==t])]]
json.dump(dict(lo=lo.tolist(),sc=sc,tiles=len(T),geo=8,tris=n,box=[[[round(x,2) for x in y] for y in b] for b in box]),open('app/hd/index.json','w'))
print('cut',cut,'tris',n,'tiles',len(T));
for p in('g*.json','*_2048.jpg','*_1024.jpg','*_512.jpg'):print(p,round(sum(os.path.getsize(f) for f in glob.glob('app/hd/'+p))/1e6,1))
