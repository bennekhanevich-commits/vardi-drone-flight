import numpy as np,json,cv2,sys
g=json.load(open('app/ph/geo2.json'))['pts'];L=json.load(open('mp/pano.json'))['data']['model']['locations'];rows=[]
for n in sys.argv[1:]:
    c=json.load(open(n+'.json'));I=cv2.imread(n+'_c.png');H,W=I.shape[:2];M=np.array(c['m']).reshape(4,4).T[:3,:3];h=np.tan(np.radians(c['f']/2));x,y=np.meshgrid((np.arange(W)+.5)/W*2-1,1-(np.arange(H)+.5)/H*2);d=np.stack([x*h*W/H,y*h,-np.ones_like(x)],-1)@M.T
    l=d@np.array(g[c['k']]['r']).reshape(3,3);C=np.stack([l[...,0],l[...,2],l[...,1]],-1);a=np.abs(C);ax=a.argmax(-1);X,Y,Z=C[...,0],C[...,1],C[...,2];o=np.zeros((H,W,3),np.float32);id=L[c['k']]['id'][:6]
    F=[cv2.imread(f'mp/pn/{id}_{f}.jpg') for f in range(6)];F=[F[1],F[3],cv2.rotate(F[0],cv2.ROTATE_90_COUNTERCLOCKWISE),cv2.rotate(F[5],cv2.ROTATE_90_CLOCKWISE),F[4],F[2]]
    for i,(m,S,T,q) in enumerate([((ax==0)&(X>0),-Z,-Y,a[...,0]),((ax==0)&(X<=0),Z,-Y,a[...,0]),((ax==1)&(Y>0),X,Z,a[...,1]),((ax==1)&(Y<=0),X,-Z,a[...,1]),((ax==2)&(Z>0),X,-Y,a[...,2]),((ax==2)&(Z<=0),-X,-Y,a[...,2])]):
        if not m.any():continue
        s=F[i].shape[0];r=cv2.remap(cv2.GaussianBlur(F[i],(0,0),.7),((S/q+1)/2*s-.5).astype(np.float32),((T/q+1)/2*s-.5).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE);o[m]=r[m]
    df=np.abs(o-I).max(2);print(n,'camera to scan point',round(float(np.linalg.norm(np.subtract(c['p'],c['o']))),4),'m; median diff',np.median(df),'of 255; pixels within 12:',round(100*(df<12).mean(),1),'%');rows.append(np.hstack([o.astype(np.uint8),I]))
cv2.imwrite('ca.png',np.vstack(rows))
