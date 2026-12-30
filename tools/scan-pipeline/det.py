import numpy as np,json,cv2,sys,onnxruntime as ort
G=json.load(open('app/ph/geo2.json'))['pts']
def faces(k,pre='t'):
    a=cv2.imread(f'app/ph/{pre}{k}.jpg');s=a.shape[0]//2;return [a[i//3*s:(i//3+1)*s,i%3*s:(i%3+1)*s] for i in range(6)]
def dirs(yaw,pitch,f,W,H):
    y,p=np.radians([yaw,pitch]);d=np.array([np.cos(p)*np.cos(y),np.cos(p)*np.sin(y),np.sin(p)]);r=np.cross(d,[0,0,1]);r/=np.linalg.norm(r);u=np.cross(r,d);h=np.tan(np.radians(f/2))
    a,b=np.meshgrid(((np.arange(W)+.5)/W*2-1)*h,(1-(np.arange(H)+.5)/H*2)*h*H/W);return d+a[...,None]*r+b[...,None]*u
def cubemap(k,w):
    l=w@np.array(G[k]['r']).reshape(3,3);c=np.stack([l[...,0],l[...,2],l[...,1]],-1);a=np.abs(c);ax=a.argmax(-1);X,Y,Z=c[...,0],c[...,1],c[...,2];F=np.where(ax==0,np.where(X>0,0,1),np.where(ax==1,np.where(Y>0,2,3),np.where(Z>0,4,5)))
    M=a.max(-1);S=np.choose(F,[-Z,Z,X,X,X,-X])/M;T=np.choose(F,[-Y,-Y,Z,-Z,-Y,-Y])/M;return F,S,T
def look(k,im,w):
    F,S,T=cubemap(k,w);o=np.zeros((*F.shape,im[0].shape[2] if im[0].ndim>2 else 1),im[0].dtype)
    for i in range(6):
        m=F==i
        if m.any():
            s=im[i].shape[0];r=cv2.remap(im[i],((S+1)/2*s-.5).astype(np.float32),((T+1)/2*s-.5).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE);o[m]=(r if r.ndim>2 else r[...,None])[m]
    return o
VIEWS=[(y,-10,62) for y in range(0,360,40)]+[(y,-45,75) for y in range(0,360,90)]
if __name__=='__main__':
    q,n=int(sys.argv[1]),int(sys.argv[2]);so=ort.SessionOptions();so.intra_op_num_threads=1;S=ort.InferenceSession('det/yolox.onnx',so);nm=S.get_inputs()[0].name
    g=[];st=[]
    for s in(8,16,32):
        y,x=np.mgrid[:640//s,:640//s];g.append(np.stack([x,y],-1).reshape(-1,2));st.append(np.full(len(g[-1]),s))
    g=np.concatenate(g);st=np.concatenate(st)[:,None];out=[]
    for k in range(q,35,n):
        im=faces(k)
        for v in VIEWS:
            I=look(k,im,dirs(*v,640,640));p=S.run(None,{nm:I.transpose(2,0,1)[None].astype(np.float32)})[0][0];sc=p[:,4]*p[:,5];m=sc>.12
            if not m.any():continue
            c=(p[m,:2]+g[m])*st[m];wh=np.exp(p[m,2:4])*st[m];b=np.c_[c-wh/2,wh];i=cv2.dnn.NMSBoxes(b.tolist(),sc[m].tolist(),.12,.5)
            for j in np.array(i).ravel():out.append([k,*v,*b[j].round().tolist(),round(float(sc[m][j]),2)])
        print(k,len(out),flush=True)
    json.dump(out,open(f'det/d{q}.json','w'))
