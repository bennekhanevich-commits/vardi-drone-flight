import json,numpy as np,cv2,glob
from det import *
D=sorted(sum((json.load(open(f)) for f in glob.glob('det/[de]?.json')),[]),key=lambda d:-d[-1]);K=[]
for k,y,p,f,x,yy,w,h,s in D:
    d=dirs(y,p,f,640,640);c=lambda a,b:d[int(np.clip(b,0,639)),int(np.clip(a,0,639))]/np.linalg.norm(d[int(np.clip(b,0,639)),int(np.clip(a,0,639))])
    m=c(x+w/2,yy+h/2);r=np.degrees(np.arccos(np.clip(c(x,yy)@c(x+w,yy+h),-1,1)))
    if any(q['k']==k and np.degrees(np.arccos(np.clip(q['m']@m,-1,1)))<max(q['r'],r)*.45 for q in K):continue
    K.append(dict(k=k,m=m,r=r,s=s))
K.sort(key=lambda q:(q['k'],-q['s']));print(len(K));B=[];cur=None
for i,q in enumerate(K):
    if cur!=q['k']:im=faces(q['k']);cur=q['k']
    y=np.degrees(np.arctan2(q['m'][1],q['m'][0]));p=np.degrees(np.arcsin(q['m'][2]));q.update(y=float(y),p=float(p))
    o=look(q['k'],im,dirs(y,p,min(100,max(12,q['r']*1.9)),300,300)).copy();cv2.putText(o,f"{i}: p{q['k']} {q['s']}",(4,22),0,.6,(0,0,255),2);B.append(o)
while len(B)%7:B.append(np.zeros((300,300,3),np.uint8))
R=[np.hstack(B[i:i+7]) for i in range(0,len(B),7)]
for i in range(0,len(R),7):cv2.imwrite(f'det/c{i//7}.png',np.vstack(R[i:i+7]))
json.dump([{k:(v if not isinstance(v,np.ndarray) else v.tolist()) for k,v in q.items()} for q in K],open('det/k2.json','w'));print(len(R))
