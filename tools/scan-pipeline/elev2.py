import hdlib as H,cv2,numpy as np
r=cv2.resize(cv2.imread('det/el_before.jpg'),(1280,1280),interpolation=cv2.INTER_CUBIC).astype(np.float32)
P=np.array([(408,142),(450,142),(455,195),(468,290),(461,380),(456,440),(440,444),(390,460),(352,460),(362,380),(380,300),(400,240)])*2
m=np.zeros((1280,1280),np.uint8);cv2.fillPoly(m,[P],255);g=r.copy();L=np.zeros((1280,3),np.float32);R=L.copy();E=np.zeros((1280,2),int)
ys=np.nonzero(m.any(1))[0]
for y in ys:
    x=np.nonzero(m[y])[0];E[y]=x[0],x[-1];L[y]=r[y,x[0]-14:x[0]-2].mean(0);R[y]=r[y,x[-1]+2:x[-1]+8].mean(0)
y0,y1=ys[0],ys[-1]+1
L[y0:y1]=cv2.GaussianBlur(L[y0:y1][:,None],(1,9),0)[:,0];R[y0:y1]=cv2.GaussianBlur(R[y0:y1][:,None],(1,41),0)[:,0]
n=cv2.GaussianBlur(np.random.default_rng(1).normal(0,1,m.shape).astype(np.float32),(0,0),2)*7
for y in ys:
    a,b=E[y];t=np.linspace(0,1,b-a+1)[:,None];t=np.clip(t,0,1);g[y,a:b+1]=L[y]*(1-t)+R[y]*t+n[y,a:b+1,None]
al=cv2.GaussianBlur(m,(0,0),4).astype(np.float32)[...,None]/255;o=(r*(1-al)+g*al).clip(0,255).astype(np.uint8)
H.paint((33,-128,-15,60),o,cv2.dilate(m,np.ones((21,21),np.uint8)))
