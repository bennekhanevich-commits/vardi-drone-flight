import base64,sys;from pano import *;from PIL import Image;import concurrent.futures as cf
W='../../../web/'
X=json.load(open('xf.json'));R=np.array(X['R']);o=np.array(X['o']);Z=np.load('kept.npz');T=Z['T']@R.T+o;UV=Z['UV'];TI=Z['TI']
g=Z['T'].mean(1)
# scraps the scanner caught outside the building or through windows
keep=(g[:,1]<2.75)|(g[:,2]<-.9);keep&=g[:,0]<29;T,UV,TI=T[keep],UV[keep],TI[keep]
lo=T.reshape(-1,3).min(0);sc=float((T.reshape(-1,3).max(0)-lo).max()/65535);B=b'';L=[]
def add(a):
    global B
    B+=b'\0'*(-len(B)%4);p=len(B);B+=a.tobytes();return p
for t in range(6):
    s=np.nonzero(TI==t)[0];q=np.c_[np.round((T[s].reshape(-1,3)-lo)/sc),np.round(UV[s].reshape(-1,2)*65535)].clip(0,65535).astype(np.uint16);V,inv=np.unique(q,axis=0,return_inverse=True);F=inv.reshape(-1,3);F=F[(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2])&(F[:,0]!=F[:,2])];assert len(V)<65536,len(V)
    L.append(dict(t=t,n=len(V),m=len(F)*3,p=add(V[:,:3].copy()),u=add(V[:,3:].copy()),i=add(F.astype(np.uint16))))
NN=[k for k in range(23) if k!=4];pts=[dict(c=(R@C[k]+o).round(4).tolist(),r=(R@RQ[k]).round(6).ravel().tolist()) for k in NN]
P=json.load(open('paths.json'));json.dump(dict(lo=lo.tolist(),sc=sc,c=L,pts=pts,**P,b=base64.b64encode(B).decode()),open(W+'f3/level.json','w'),separators=(',',':'));print('level',os.path.getsize(W+'f3/level.json')/1e6,[l['n'] for l in L])
json.dump(json.load(open('route2.json')),open(W+'route.json','w'),separators=(',',':'))
def at(a):
    i,k=a;f=D+f'cur/t{k}.png';im=Image.open(f).convert('RGB');im.save(W+f'ph/t{35+i}.jpg',quality=88,optimize=True)
    for z,q,nm in((1536,82,'m%d.jpg'),(1024,84,'t%ds.jpg')):
        O=Image.new('RGB',(z*3,z*2))
        for j in range(6):O.paste(im.crop((j%3*2048,j//3*2048,(j%3+1)*2048,(j//3+1)*2048)).resize((z,z),3),(j%3*z,j//3*z))
        O.save(W+'ph/'+nm%(35+i),quality=q,optimize=True)
with cf.ThreadPoolExecutor(3) as e:list(e.map(at,[a for a in enumerate(NN) if len(sys.argv)<2 or str(a[1]) in sys.argv[1:]]))
