import sys;from prfill import *
import base64,json,io
from embreex import rtcore_scene as rs
from embreex.mesh_construction import TriangleMesh
def load(files,lo,sc):
    out=[]
    for fn in files:
        j=json.load(open(fn));B=base64.b64decode(j['b'])
        for c in j['c']:
            P=np.frombuffer(B,np.uint16,c['n']*3,c['p']).reshape(-1,3)*sc+lo;U=np.frombuffer(B,np.uint16,c['n']*2,c['u']).reshape(-1,2)/65535;I=np.frombuffer(B,np.uint16,c['m'],c['i']).reshape(-1,3);out.append((c['t'],P[I],U[I]))
    return out
ix=json.load(open('app/hd/index.json'));m=json.load(open('app/mesh.json'))
SETS={'hd':(load([f'app/hd/g{i}.json' for i in range(8)],np.array(ix['lo']),ix['sc']),'det/hd_orig/t%d.jpg','app/hd/t%d.jpg'),'tex':(load(['app/mesh.json'],np.array(m['lo']),m['sc']),'det/hd_orig/tex%d.jpg','app/tex%d.jpg')}
OUT=[];J={}
for nm,(ch,src,dst) in SETS.items():
    sc=rs.EmbreeScene();allT=np.concatenate([c[1] for c in ch]).astype(np.float32);TriangleMesh(sc,allT);tex={}
    for n in('f12','p22'):
        k,y,p,f=V[n];o=np.array(G[k]['c']);yy,pp=np.radians([y,p]);d=np.array([np.cos(pp)*np.cos(yy),np.cos(pp)*np.sin(yy),np.sin(pp)]);r=np.cross(d,[0,0,1]);r/=np.linalg.norm(r);u=np.cross(r,d);h=np.tan(np.radians(f/2))
        w=dirs(y,p,f,60,60).reshape(-1,3);w/=np.linalg.norm(w,axis=1,keepdims=True);t=np.asarray(sc.run(np.repeat(o[None],len(w),0).astype(np.float32),w.astype(np.float32),query='DISTANCE'));D=np.median(t)
        A=np.zeros((N,N),np.uint8)
        for q in R[n]:cv2.fillPoly(A,[np.array(q)*2],255)
        A=cv2.dilate(A,np.ones((9,9),np.uint8));RG=cv2.dilate(A,np.ones((61,61),np.uint8));RG[A>0]=0;dif={};put=[];img=look(k,faces(k),dirs(y,p,f,N,N))   # already cleaned photo
        for ti,X,U in ch:
            v=X-o;z=v@d;px=((v@r)/z/h+1)/2*N;py=(1-(v@u)/z/h)/2*N;L=np.linalg.norm(v,axis=2);hit=(z.min(1)>0)&(px.max(1)>0)&(px.min(1)<N)&(py.max(1)>0)&(py.min(1)<N)&(np.abs(L-D).min(1)<.35)
            for a in np.nonzero(hit)[0]:
                if ti not in tex:tex[ti]=[cv2.imread(src%ti),0];tex[ti].append(np.zeros(tex[ti][0].shape[:2],np.uint8))
                im,_,M=tex[ti];H,W=M.shape;uv=U[a]*[W,H]-.5;x0,y0=np.floor(uv.min(0)-1).astype(int).clip(0);x1,y1=np.ceil(uv.max(0)+2).astype(int);x1=min(x1,W);y1=min(y1,H)
                if x1<=x0 or y1<=y0 or (x1-x0)*(y1-y0)>4e6:continue
                gx,gy=np.meshgrid(np.arange(x0,x1),np.arange(y0,y1));T2=np.array([uv[1]-uv[0],uv[2]-uv[0]]).T
                if abs(np.linalg.det(T2))<1e-9:continue
                bc=np.linalg.solve(T2,np.stack([gx-uv[0,0],gy-uv[0,1]]).reshape(2,-1));ok=(bc[0]>-.02)&(bc[1]>-.02)&(bc.sum(0)<1.02)
                e=1.5/max(1,min(np.linalg.norm(T2[:,0]),np.linalg.norm(T2[:,1])));ok=(bc[0]>-e)&(bc[1]>-e)&(bc.sum(0)<1+e)
                Y=X[a,0]+bc[0][:,None]*(X[a,1]-X[a,0])+bc[1][:,None]*(X[a,2]-X[a,0]);vv=Y-o;zz=vv@d;xx=((vv@r)/zz/h+1)/2*N;yy_=(1-(vv@u)/zz/h)/2*N
                s=cv2.remap(A,xx.astype(np.float32).reshape(gx.shape),yy_.astype(np.float32).reshape(gx.shape),0,borderValue=0).ravel();rg=ok&(cv2.remap(RG,xx.astype(np.float32).reshape(gx.shape),yy_.astype(np.float32).reshape(gx.shape),0,borderValue=0).ravel()>0);ok&=s>0
                c=cv2.remap(img,xx.astype(np.float32).reshape(gx.shape),yy_.astype(np.float32).reshape(gx.shape),1).reshape(-1,3);dif.setdefault(ti,[]).append(im[gy.ravel()[rg],gx.ravel()[rg]].astype(float)-c[rg])
                if ok.any():put.append((ti,gx.ravel()[ok],gy.ravel()[ok],c[ok]))
        for ti,X_,Y_,c in put:
            q=np.concatenate(dif[ti]);e=np.median(q,0) if n[0]=='p' and len(q)>20 else 0;im,_,M=tex[ti];im[Y_,X_]=(c+e).clip(0,255).astype(np.uint8);M[Y_,X_]=255;tex[ti][1]+=1
        print(nm,n,[(p[0],len(p[1])) for p in put])
    for ti,(im,c,M) in tex.items():
        if not c:continue
        print(nm,ti,'tris',c,'texels',(M>0).sum(),im.shape);Image.fromarray(im[...,::-1]).save(dst%ti,quality=88,optimize=True);J[(nm,ti)]=im
for i in range(8):
    b=json.load(open(f'det/hd_orig/b{i}.json'));ch=False
    for q in b:
        if('hd',q['i']) in J:
            z=Image.open(io.BytesIO(base64.b64decode(q['b']))).size;s=io.BytesIO();Image.fromarray(J[('hd',q['i'])][...,::-1]).resize(z,3).save(s,'JPEG',quality=75,optimize=True);q['b']=base64.b64encode(s.getvalue()).decode();ch=True
    if ch:json.dump(b,open(f'app/hd/b{i}.json','w'),separators=(',',':'));print('b',i)
