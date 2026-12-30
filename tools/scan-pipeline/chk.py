import pickle,numpy as np,json
from PIL import Image,ImageDraw
T=np.concatenate([P[F] for _,_,P,U,F in pickle.load(open('mesh.pkl','rb'))])
A=np.array([8.0,0.0]);d=np.array([14.9,-17.3]);d/=np.hypot(*d);n=np.array([d[1],-d[0]])
def w(u,v):return A+u*d+v*n
def down(p,zt=2.0):
    a,b,c=T[:,0],T[:,1],T[:,2];D=(b[:,1]-c[:,1])*(a[:,0]-c[:,0])+(c[:,0]-b[:,0])*(a[:,1]-c[:,1])
    with np.errstate(all='ignore'):
        l=((b[:,1]-c[:,1])*(p[0]-c[:,0])+(c[:,0]-b[:,0])*(p[1]-c[:,1]))/D;m=((c[:,1]-a[:,1])*(p[0]-c[:,0])+(a[:,0]-c[:,0])*(p[1]-c[:,1]))/D
    k=(l>=0)&(m>=0)&(l+m<=1);z=l*a[:,2]+m*b[:,2]+(1-l-m)*c[:,2];return sorted(z[k].round(2))
for u in(1,2.2,3.5,4.7,6,7.2,8):print(u,down(w(u,.3)),down(w(u,1.2)))
for nm,p in dict(r2=(3.7,-3.2),r1=(1,1.5),glass=(20.5,-19.5),r3=(4.8,-18),art=(11,-18.2),r4=(28.5,-18)).items():print(nm,down(p))
L={l['id'][:6]:l['pano'] for l in json.load(open('pano.json'))['data']['model']['locations']}
def R(q):
    x,y,z,s=(q[k] for k in'xyzw');return np.array([[1-2*(y*y+z*z),2*(x*y-z*s),2*(x*z+y*s)],[2*(x*y+z*s),1-2*(x*x+z*z),2*(y*z-x*s)],[2*(x*z-y*s),2*(y*z+x*s),1-2*(x*x+y*y)]])
out=Image.new('RGB',(2400,1200))
for r,i in enumerate(('6sna9c','wbbnte')):
    faces=[Image.open(f'pan_{i}_{k}.jpg').resize((600,600)) for k in(1,2,3,4)];
    C=np.array([L[i]['position'][k] for k in'xyz']);M=R(L[i]['rotation'])
    S=Image.new('RGB',(2400,600));[S.paste(f,(600*k,0)) for k,f in enumerate(faces)];D=ImageDraw.Draw(S)
    # try yaw convention: face k centre at local angle base - 90k
    for base,col in((90,'red'),(0,'lime'),(180,'cyan'),(-90,'magenta')):
      for j in(1.72,2.86,2.95,4.06,4.15,5.28,5.37,6.5,6.6,7.72):
        for v in(.07,.6):
          q=[]
          for z in(.8,1.5):
            l=M.T@(np.r_[w(j,v),z]-C);a=np.degrees(np.arctan2(l[1],l[0]));t=(base-a+45)%360;k=int(t//90);o=np.radians(t%90-45);h=np.hypot(l[0],l[1])*np.cos(o)
            q.append((600*k+300+300*np.tan(o),300-300*l[2]/h))
          D.line(q,fill=col,width=1)
    out.paste(S,(0,600*r))
out.save('proj.png')
