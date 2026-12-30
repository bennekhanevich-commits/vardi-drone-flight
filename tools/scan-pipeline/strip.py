from det import *
W,H=2400,330
yaw=np.radians(180-(np.arange(W)+.5)/W*360);pit=np.radians(20-(np.arange(H)+.5)/H*49.5)
Y,P=np.meshgrid(yaw,pit);w=np.stack([np.cos(P)*np.cos(Y),np.cos(P)*np.sin(Y),np.sin(P)],-1)
for s in range(6):
    R=[]
    for k in range(s*6,min(35,s*6+6)):
        o=look(k,faces(k),w).copy();cv2.putText(o,str(k),(5,40),0,1.3,(0,0,255),3);R.append(o)
    cv2.imwrite(f'det/st{s}.png',np.vstack(R))
