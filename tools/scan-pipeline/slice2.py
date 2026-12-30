import pickle,numpy as np,sys
from PIL import Image,ImageDraw
T=np.concatenate([P[F] for _,P,U,F in pickle.load(open('hd.pkl','rb'))])
def sl(z,box,s,out):
    x0,y0,x1,y1=box;im=Image.new('RGB',(int((x1-x0)*s),int((y1-y0)*s)),'white');D=ImageDraw.Draw(im)
    d=T[:,:,2]-z;m=(d.min(1)<0)&(d.max(1)>=0)
    for t,e in zip(T[m],d[m]):
        p=[]
        for i,j in((0,1),(1,2),(2,0)):
            if (e[i]<0)!=(e[j]<0):
                k=e[i]/(e[i]-e[j]);q=t[i]+k*(t[j]-t[i]);p.append(((q[0]-x0)*s,(y1-q[1])*s))
        D.line(p,fill='black',width=2)
    for g in range(int(np.ceil(x0)),int(x1)+1): D.line([((g-x0)*s,0),((g-x0)*s,im.size[1])],fill='#cde');D.text(((g-x0)*s+2,2),str(g),fill='red')
    for g in range(int(np.ceil(y0)),int(y1)+1): D.line([(0,(y1-g)*s),(im.size[0],(y1-g)*s)],fill='#cde');D.text((2,(y1-g)*s),str(g),fill='red')
    D.text((30,20),'z=%.2f'%z,fill='blue');return im
if __name__=='__main__':
    b=(8.5,-7.5,14,-.5);ims=[sl(z,b,130,0) for z in(.9,1.1,1.3,1.5)]
    w,h=ims[0].size;W=Image.new('RGB',(w*2,h*2))
    for i,m in enumerate(ims):W.paste(m,(i%2*w,i//2*h))
    W.save('legs2.png')
    sl(1.3,(-4,-25,32,7),45,0).save('full2.png')
