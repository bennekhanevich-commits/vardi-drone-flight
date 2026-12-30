import base64,json,io,cv2,numpy as np
from det import G
from PIL import Image
from embreex import rtcore_scene as rs
from embreex.mesh_construction import TriangleMesh
src=open('hdfill.py').read();exec(src[src.index('def load'):src.index('ix=json')])
def paint(V,img,A):
    ix=json.load(open('app/hd/index.json'));mj=json.load(open('app/mesh.json'));N=img.shape[0];J={}
    k,y,p,f=V;o=np.array(G[k]['c']);yy,pp=np.radians([y,p]);d=np.array([np.cos(pp)*np.cos(yy),np.cos(pp)*np.sin(yy),np.sin(pp)]);r=np.cross(d,[0,0,1]);r/=np.linalg.norm(r);u=np.cross(r,d);h=np.tan(np.radians(f/2))
    for nm,ch,S,D in(('hd',load([f'app/hd/g{i}.json' for i in range(8)],np.array(ix['lo']),ix['sc']),'det/hd2/t%d.jpg','app/hd/t%d.jpg'),('tex',load(['app/mesh.json'],np.array(mj['lo']),mj['sc']),'det/hd2/tex%d.jpg','app/tex%d.jpg')):
        sc=rs.EmbreeScene();TriangleMesh(sc,np.concatenate([c[1] for c in ch]).astype(np.float32));T={}
        for ti,X,U in ch:
            v=X-o;z=v@d;zz=np.maximum(z,1e-3);px=((v@r)/zz/h+1)/2*N;py=(1-(v@u)/zz/h)/2*N;hit=(z.min(1)>.2)&(z.max(1)<9)&(px.max(1)>0)&(px.min(1)<N)&(py.max(1)>0)&(py.min(1)<N)
            for a in np.nonzero(hit)[0]:
                x0,x1,y0,y1=int(px[a].min()),int(px[a].max())+2,int(py[a].min()),int(py[a].max())+2
                if not A[max(y0,0):y1,max(x0,0):x1].any():continue
                if ti not in T:T[ti]=[cv2.imread(S%ti),0]
                im=T[ti][0];H,W=im.shape[:2];uv=U[a]*[W,H]-.5;u0,v0=np.floor(uv.min(0)-1).astype(int).clip(0);u1,v1=np.ceil(uv.max(0)+2).astype(int);u1=min(u1,W);v1=min(v1,H)
                if u1<=u0 or v1<=v0:continue
                gx,gy=np.meshgrid(np.arange(u0,u1),np.arange(v0,v1));M=np.array([uv[1]-uv[0],uv[2]-uv[0]]).T
                if abs(np.linalg.det(M))<1e-9:continue
                bc=np.linalg.solve(M,np.stack([gx-uv[0,0],gy-uv[0,1]]).reshape(2,-1));e=1.5/max(1,min(np.linalg.norm(M[:,0]),np.linalg.norm(M[:,1])));ok=(bc[0]>-e)&(bc[1]>-e)&(bc.sum(0)<1+e)
                if not ok.any():continue
                gx,gy,bc=gx.ravel()[ok],gy.ravel()[ok],bc[:,ok];Y=X[a,0]+bc[0][:,None]*(X[a,1]-X[a,0])+bc[1][:,None]*(X[a,2]-X[a,0]);vv=Y-o;q=vv@d;xx=(((vv@r)/q/h+1)/2*N).round().astype(int);yy_=((1-(vv@u)/q/h)/2*N).round().astype(int)
                L=np.linalg.norm(vv,axis=1);t=np.asarray(sc.run(np.repeat(o[None],len(vv),0).astype(np.float32),(vv/L[:,None]).astype(np.float32),query='DISTANCE'))
                s=(xx>=0)&(xx<N)&(yy_>=0)&(yy_<N)&(t>L-.05);s[s]&=A[yy_[s],xx[s]]>0
                im[gy[s],gx[s]]=img[yy_[s],xx[s]];T[ti][1]+=s.sum()
        for ti,(im,c) in T.items():
            if c:print(nm,ti,c);Image.fromarray(im[...,::-1]).save(D%ti,quality=88,optimize=True);J[nm,ti]=im
    for i in range(8):
        b=json.load(open(f'det/hd2/b{i}.json'));ch=False
        for q in b:
            if('hd',q['i']) in J:
                z=Image.open(io.BytesIO(base64.b64decode(q['b']))).size;s=io.BytesIO();Image.fromarray(J['hd',q['i']][...,::-1]).resize(z,3).save(s,'JPEG',quality=75,optimize=True);q['b']=base64.b64encode(s.getvalue()).decode();ch=True
        if ch:json.dump(b,open(f'app/hd/b{i}.json','w'),separators=(',',':'));print('b',i)
