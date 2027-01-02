import sys;from pano import *
# view.py out k,yaw,pitch,fov ...
def sheet(out,L,d='cur',n=700,c=3):
    R=[];ca={}
    for k,y,p,f in L:
        k=int(k);ca.setdefault(k,faces(k,d));o=look(k,ca[k],dirs(y,p,f,n,n)).copy();cv2.putText(o,f'{k} y{y:g} p{p:g} f{f:g}',(8,24),0,.7,(0,0,255),2);R.append(o)
    while len(R)%c:R.append(R[0]*0)
    cv2.imwrite(out,np.vstack([np.hstack(R[i:i+c]) for i in range(0,len(R),c)]),[1,90])
if __name__=='__main__':sheet(sys.argv[1],[tuple(map(float,a.split(','))) for a in sys.argv[3:]],sys.argv[2])
