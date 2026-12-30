from pr import *
from PIL import Image
import shutil
N=1200
R={'f12':[[(341,143),(464,101),(556,343),(431,391)],[(83,363),(231,313),(281,441),(132,493)]],
'f22':[[(332,186),(412,157),(474,317),(396,350)],[(140,335),(262,306),(297,388),(196,432)]],
'f34':[[(322,178),(386,150),(427,299),(365,333)],[(172,333),(269,297),(300,380),(211,433)]],
'p12':[[(285,106),(358,107),(362,195),(398,218),(398,268),(258,263),(260,225),(285,195)]],
'p22':[[(250,106),(345,106),(348,195),(403,210),(403,258),(214,256),(214,233),(250,198)]],
'p34':[[(250,115),(350,117),(350,205),(397,223),(398,269),(222,265),(224,238),(250,208)]],
'p28':[[(250,143),(350,146),(350,220),(386,233),(388,271),(230,269),(232,243),(250,223)]]}
S={'f12':(322,172),'f22':(322,215),'f34':(316,206)}
rng=np.random.default_rng(1)
def fill(n,o):
    g=o.copy().astype(np.float32);A=np.zeros((N,N),np.uint8)
    for q in R[n]:
        m=np.zeros((N,N),np.uint8);cv2.fillPoly(m,[np.array(q)*2],255);A|=m;ys,xs=np.nonzero(m)
        if n[0]=='f':
            x,y=np.array(S[n])*2;g[m>0]=np.median(o[y-8:y+8,x-8:x+8].reshape(-1,3),0)
        else:
            r=(cv2.dilate(m,np.ones((41,41),np.uint8))>0)&(cv2.dilate(m,np.ones((7,7),np.uint8))==0);ry,rx=np.nonzero(r);v=o[r].astype(float);f=lambda x,y:np.c_[np.ones(len(x)),x/600-1,y/600-1,(x/600-1)*(y/600-1)];w=np.abs(v-np.median(v,0)).max(1)<14
            for _ in range(4):
                c=np.linalg.lstsq(f(rx[w],ry[w]),v[w],rcond=None)[0];e=np.abs(v-f(rx,ry)@c).max(1);w=e<max(4,1.5*np.median(e))
            g[m>0]=f(xs,ys)@c
        no=cv2.GaussianBlur(rng.normal(0,1,(N,N)).astype(np.float32),(0,0),3);g[m>0]+=(no/no.std()*1.1)[m>0][:,None]
    al=cv2.GaussianBlur(A,(0,0),2).astype(np.float32)[...,None]/255
    return (o*(1-al)+g*al).clip(0,255).astype(np.uint8),A
def tocube(V_,img,s,interp):
    k,y,p,f=V_;yy,pp=np.radians([y,p]);d=np.array([np.cos(pp)*np.cos(yy),np.cos(pp)*np.sin(yy),np.sin(pp)]);r=np.cross(d,[0,0,1]);r/=np.linalg.norm(r);u=np.cross(r,d);h=np.tan(np.radians(f/2));Q=np.array(G[k]['r']).reshape(3,3);a=(np.arange(s)+.5)/s*2-1;X,Y=np.meshgrid(a,a);o=np.ones_like(X)
    for i,c in enumerate([(o,-Y,-X),(-o,-Y,X),(X,o,Y),(X,-o,-Y),(X,-Y,o),(-X,-Y,-o)]):
        w=np.stack([c[0],c[2],c[1]],-1)@Q.T;z=w@d;x=(w@r)/np.where(z>1e-6,z,1)/h;v=(w@u)/np.where(z>1e-6,z,1)/h;ok=(z>1e-6)&(abs(x)<1)&(abs(v)<1)
        if ok.any():yield i,cv2.remap(img,np.where(ok,(x+1)/2*N-.5,-9).astype(np.float32),np.where(ok,(1-v)/2*N-.5,-9).astype(np.float32),interp,borderMode=cv2.BORDER_CONSTANT,borderValue=0)
if __name__=='__main__':
    B=[]
    for k in(12,22,28,34):
        a=cv2.imread('det/orig/t28c.jpg' if k==28 else f'det/orig/t{k}.jpg');s=2048;F=[a[i//3*s:(i//3+1)*s,i%3*s:(i%3+1)*s] for i in range(6)]
        for n in V:
            if V[n][0]!=k:continue
            o=look(k,F,dirs(*V[n][1:],N,N));g,A=fill(n,o);al=cv2.GaussianBlur(cv2.dilate(A,np.ones((9,9),np.uint8)),(0,0),2);B.append(cv2.resize(g,(600,600)))
            ws=dict(tocube(V[n],al,s,cv2.INTER_LINEAR))
            for i,c in tocube(V[n],g,s,cv2.INTER_CUBIC):
                w=ws[i].astype(np.float32)[...,None]/255
                if w.max():F[i][:]=(F[i]*(1-w)+c*w+.5).clip(0,255).astype(np.uint8)
        im=Image.fromarray(a[...,::-1]);im.save(f'app/ph/t{k}.jpg',quality=88,optimize=True)
        for z,q,nm in((1024,84,f't{k}s'),(1536,82,f'p{k}'),(1024,78,f'p{k}s')):
            o=Image.new('RGB',(z*3,z*2))
            for i in range(6):o.paste(im.crop((i%3*s,i//3*s,(i%3+1)*s,(i//3+1)*s)).resize((z,z),3),(i%3*z,i//3*z))
            o.save(f'app/ph/{nm}.jpg',quality=q,optimize=True)
    B+=[B[0]*0]*2;cv2.imwrite('ca.png',np.vstack([np.hstack(B[i:i+3]) for i in(0,3,6)]))
