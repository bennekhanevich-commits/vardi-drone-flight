# clean.py <k..> : people masks -> inpaint -> cur/t{k}.png.  Extra hand masks in extra.json {k:[[yaw,pitch,fov,[[x,y]..(0-1000)]],..]}
import sys,pickle,glob;from pano import *;from lama import *
torch.set_num_threads(2)
SRC=os.environ.get('SRC','orig');DET=os.environ.get('DET','det_orig_');DIL=int(os.environ.get('DIL','11'))
skip=json.load(open('skip.json'));EX=json.load(open('extra.json')) if os.path.exists('extra.json') else {}
L=[]
for f in sorted(glob.glob(DET+'?.pkl')):L+=pickle.load(open(f,'rb'))
def near(k,v,b):  # is this detection in a skip zone (yaw,pitch,radius)?
    x=(b[0]+b[2])/2;y=(b[1]+b[3])/2;h=np.tan(np.radians(v[2]/2));w=dirs(*v,736,736)[min(735,int(y)),min(735,int(x))];ya=np.degrees(np.arctan2(w[1],w[0]));p=np.degrees(np.arctan2(w[2],np.hypot(w[0],w[1])))
    return any(abs((ya-a+180)%360-180)<r and abs(p-c)<r for a,c,r in skip.get(str(k),[]))
for k in map(int,sys.argv[1:]):
    s=1024;M=[np.zeros((s,s),np.uint8) for _ in range(6)];n=0
    for kk,v,b,c,m in L:
        if kk!=k or near(k,v,b):continue
        q=(np.unpackbits(m)[:736*736].reshape(736,736)*255).astype(np.uint8);q=cv2.dilate(q,cv2.getStructuringElement(2,(DIL,DIL)))
        # a hand-width more below: shoes' shadows
        q[6:]=np.maximum(q[6:],q[:-6]);n+=1
        for i,a in tocube(k,v,q,s):M[i]=np.maximum(M[i],a)
    for y,p,f,poly in EX.get(str(k),[]):
        q=np.zeros((1000,1000),np.uint8);cv2.fillPoly(q,[np.array(poly,np.int32)],255);n+=1
        for i,a in tocube(k,(y,p,f),q,s):M[i]=np.maximum(M[i],a)
    F=[x.copy() for x in faces(k,SRC)]
    if n:
        # clusters on a lat-long map
        H,W=360,720;ya=np.radians(np.arange(W)/W*360-180+.25);pi=np.radians(90-(np.arange(H)+.5)/H*180);Y,Pp=np.meshgrid(ya,pi);w=np.stack([np.cos(Pp)*np.cos(Y),np.cos(Pp)*np.sin(Y),np.sin(Pp)],-1);E=look(k,[np.repeat(x[...,None],3,2) for x in M],w)[...,0]>60
        g=cv2.dilate(E.astype(np.uint8),np.ones((9,9)));g2=np.hstack([g,g]);c,lb,st,_=cv2.connectedComponentsWithStats(g2);seen=[]
        for j in range(1,c):
            x,y,ww,hh,ar=st[j]
            if x==0 and g[y:y+hh,-1].any() or x>=W or any(abs(x-a)<2 and abs(y-b)<2 for a,b in seen):continue
            seen.append((x,y));yaw=(x+ww/2)/2-180;pit=90-(y+hh/2)/2;f=max(ww,hh)/2;fov=float(np.clip(f*1.9+14,30,105));N=1024 if fov<60 else 1280
            v=(yaw,float(np.clip(pit,-60,60)),fov);im=look(k,F,dirs(*v,N,N));m=look(k,[np.repeat(z[...,None],3,2) for z in M],dirs(*v,N,N))[...,0]
            m=(m>60).astype(np.uint8)*255;small=768;a=cv2.resize(im,(small,small),interpolation=3);mm=cv2.dilate(cv2.resize(m,(small,small),interpolation=3),np.ones((3,3)));o=lama(a,(mm>20).astype(np.uint8)*255);o=cv2.resize(o,(N,N),interpolation=cv2.INTER_CUBIC)
            # sharpen lightly and match grain
            bl=cv2.GaussianBlur(o,(0,0),1.2);o=np.clip(o.astype(np.float32)*1.45-bl.astype(np.float32)*.45,0,255)
            al=cv2.GaussianBlur(cv2.dilate(m,np.ones((5,5))),(0,0),2.2);A=dict(tocube(k,v,al));print(k,'view',[round(z) for z in v],flush=True)
            for i,c2 in tocube(k,v,o.astype(np.uint8),interp=cv2.INTER_CUBIC):
                t=A[i].astype(np.float32)[...,None]/255
                if t.max():F[i][:]=(F[i]*(1-t)+c2*t+.5).clip(0,255).astype(np.uint8)
    a=np.vstack([np.hstack(F[:3]),np.hstack(F[3:])]);cv2.imwrite(f'cur/t{k}.png',a,[cv2.IMWRITE_PNG_COMPRESSION,1]);b=np.vstack([np.hstack(M[:3]),np.hstack(M[3:])]);os.makedirs('mask',exist_ok=True);cv2.imwrite(f'mask/m{k}.png',b)
