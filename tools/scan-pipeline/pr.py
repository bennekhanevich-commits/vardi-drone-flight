from det import *
V={'f12':(12,31.5,-10.5,14),'f22':(22,7.2,-4.5,9),'f34':(34,-20.9,-6,12),'p12':(12,-135.7,5.4,14),'p22':(22,-96.3,6.8,18),'p34':(34,-106.3,4.5,12),'p28':(28,-102,3.2,10)}
if __name__=='__main__':
    # triangulate both objects, then find every photo with a clear line to them
    from embreex import rtcore_scene as rs
    from embreex.mesh_construction import TriangleMesh
    T=np.concatenate([np.load(f'mp/{f}.npy') for f in('PX','S1b','S2','F1')]).astype(np.float32);sc=rs.EmbreeScene();TriangleMesh(sc,T);C=np.array([g['c'] for g in G])
    for q in 'fp':
        A=np.zeros((3,3));b=np.zeros(3)
        for n,(k,y,p,f) in V.items():
            if n[0]!=q:continue
            d=dirs(y,p,1,1,1)[0,0];d/=np.linalg.norm(d);M=np.eye(3)-np.outer(d,d);A+=M;b+=M@C[k]
        X=np.linalg.solve(A,b);print(q,X.round(2))
        for k in range(35):
            v=X-C[k];L=np.linalg.norm(v);h=sc.run(C[k][None].astype(np.float32),(v/L)[None].astype(np.float32),query='DISTANCE')[0]
            if h>L-.25:print('  sees',k,round(L,1),'yaw',round(np.degrees(np.arctan2(v[1],v[0])),1),'p',round(np.degrees(np.arcsin(v[2]/L)),1))
    B=[]
    for n,(k,y,p,f) in V.items():
        o=look(k,faces(k),dirs(y,p,f,600,600)).copy()
        for g in range(100,600,100):cv2.line(o,(g,0),(g,600),(0,200,0),1);cv2.line(o,(0,g),(600,g),(0,200,0),1)
        cv2.putText(o,n,(5,30),0,1,(0,0,255),2);B.append(o)
    B+=[B[0]*0]*2;cv2.imwrite('ca.png',np.vstack([np.hstack(B[i:i+3]) for i in(0,3,6)]))
