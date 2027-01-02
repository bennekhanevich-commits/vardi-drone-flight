import pickle,glob,sys;from pano import *
d=sys.argv[1];z=sys.argv[2] if len(sys.argv)>2 else '';L=[]
for f in sorted(glob.glob(f'det_{d}{z}_?.pkl')):L+=pickle.load(open(f,'rb'))
# crops with box+mask for review
L=[l for l in L if l[3]>=.1];L.sort(key=lambda l:(l[0],l[1]));R=[];ca={};idx=[]
for i,(k,v,b,c,m) in enumerate(L):
    if k not in ca:ca={k:faces(k,d)}
    I=look(k,ca[k],dirs(*v,736,736)).copy();M=np.unpackbits(m)[:736*736].reshape(736,736).astype(bool);e=cv2.morphologyEx(M.astype(np.uint8),cv2.MORPH_GRADIENT,np.ones((3,3)))>0;I[e]=(0,0,255)
    x0,y0,x1,y1=b;s=max(x1-x0,y1-y0)*1.5+20;cx,cy=(x0+x1)/2,(y0+y1)/2;q=cv2.getRectSubPix(I,(int(min(s,735)),)*2,(cx,cy));q=cv2.resize(q,(200,200));cv2.putText(q,f'{i}:{k} {c}',(3,14),0,.48,(0,0,255),1);R.append(q)
print(len(R));pickle.dump(L,open(f'list_{d}{z}.pkl','wb'))
for p in range(0,len(R),70):
    q=R[p:p+70];q+=[R[0]*0]*(-len(q)%10);cv2.imwrite(f'box{p//70}.jpg',np.vstack([np.hstack(q[i:i+10]) for i in range(0,len(q),10)]),[1,88])
