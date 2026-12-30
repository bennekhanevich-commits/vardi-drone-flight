# footprint of the floor: what the overview keeps
import numpy as np,json,base64,cv2
from scipy import ndimage as nd
ix=json.load(open('app/hd/index.json'));O=(-4,-25);C=.1;W,H=368,330;T=[]
for k in range(ix['geo']):
    f=json.load(open(f'app/hd/g{k}.json'));B=base64.b64decode(f['b'])
    for c in f['c']:
        P=np.frombuffer(B,np.uint16,c['n']*3,c['p']).reshape(-1,3)*ix['sc']+np.array(ix['lo']);T.append(P[np.frombuffer(B,np.uint16,c['m'],c['i'])].reshape(-1,3,3))
T=np.concatenate(T);n=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);A=np.linalg.norm(n,axis=1)/2;g=T.mean(1)
rng=np.random.default_rng(1)
def ras(S,a):
    k=np.repeat(np.arange(len(S)),np.ceil(a*900).astype(int)+1);u=rng.random((len(k),2));u[u.sum(1)>1]=1-u[u.sum(1)>1];p=S[k,0]+(S[k,1]-S[k,0])*u[:,:1]+(S[k,2]-S[k,0])*u[:,1:];i=((p[:,:2]-O)/C).astype(int);M=np.zeros((W,H),bool);ok=(i>=0).all(1)&(i[:,0]<W)&(i[:,1]<H);M[tuple(i[ok].T)]=1;return M
fl=(g[:,2]<.15)&(g[:,2]>-.25)&(n[:,2]>0);F=nd.binary_closing(ras(T[fl],A[fl]),iterations=5)
L,_=nd.label(F);R=np.array([q[:2] for q in json.load(open('app/route.json'))['p']]);ids=set(L[tuple(((R-O)/C).astype(int).T)])-{0};M=np.isin(L,list(ids));M=nd.binary_closing(np.pad(M,20),iterations=8)[20:-20,20:-20]
hole=nd.binary_fill_holes(M)&~M;hl,hn=nd.label(hole);print('holes m2',[round(float((hl==i).sum()*C*C),1) for i in range(1,hn+1)])
K=nd.binary_dilation(M,iterations=3)
gi=((g[:,:2]-O)/C).astype(int).clip(0,[W-1,H-1]);ins=K[tuple(gi.T)];print('area kept',A[ins].sum().round(),'cut',A[~ins].sum().round())
a=ras(T,A);im=np.full((W,H,3),255,np.uint8);im[a]=(120,120,120);im[K]=im[K]//2+np.array([110,60,0],np.uint8);im[M&~a]=(0,255,255)
im=np.flipud(im.transpose(1,0,2));cv2.imwrite('ca.png',cv2.resize(im,None,fx=4,fy=4,interpolation=0))
json.dump({'w':W,'h':H,'c':C,'o':O,'b':base64.b64encode(np.packbits(K,bitorder='little').tobytes()).decode()},open('app/ph/foot.json','w'))
