# touch.py: small hand repairs on cur/: (k,yaw,pitch,fov,poly 0-1000), filled at that view
import sys;from pano import *;from lama import *
torch.set_num_threads(3)
J=json.loads(sys.argv[1]);by={}
for j in J:by.setdefault(j[0],[]).append(j[1:])
for k,L in by.items():
    F=[x.copy() for x in faces(k,'cur')]
    for y,p,f,poly in L:
        N=768;v=(y,p,f);im=look(k,F,dirs(*v,N,N)).copy();m=np.zeros((N,N),np.uint8);cv2.fillPoly(m,[(np.array(poly)*N/1000).astype(np.int32)],255);o=lama(im,m);bl=cv2.GaussianBlur(o,(0,0),1.2);o=np.clip(o.astype(np.float32)*1.35-bl.astype(np.float32)*.35,0,255).astype(np.uint8);al=cv2.GaussianBlur(cv2.dilate(m,np.ones((5,5))),(0,0),2.);A=dict(tocube(k,v,al))
        for i,c in tocube(k,v,o,interp=cv2.INTER_CUBIC):
            t=A[i].astype(np.float32)[...,None]/255
            if t.max():F[i][:]=(F[i]*(1-t)+c*t+.5).clip(0,255).astype(np.uint8)
    cv2.imwrite(f'cur/t{k}.png',np.vstack([np.hstack(F[:3]),np.hstack(F[3:])]),[cv2.IMWRITE_PNG_COMPRESSION,1])
