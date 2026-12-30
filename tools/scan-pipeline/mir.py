import hdlib as H
from prfill import *
from embreex import rtcore_scene as rs
from embreex.mesh_construction import TriangleMesh
import base64,json,io
def rowfill(o,polys,cols,keep=None):
    s=o.shape[0]/900;m=np.zeros(o.shape[:2],np.uint8)
    for q in polys:cv2.fillPoly(m,[np.round(np.array(q)*s).astype(np.int32)],255)
    if keep:cv2.fillPoly(m,[np.round(np.array(keep)*s).astype(np.int32)],0)
    a,b=[int(c*s) for c in cols];r=np.median(o[:,a:b].astype(np.float32),1);g=np.repeat(r[:,None],o.shape[1],1)
    g+=cv2.GaussianBlur(rng.normal(0,1,m.shape).astype(np.float32),(0,0),2)[...,None]*4
    al=cv2.GaussianBlur(m,(0,0),1.5*s).astype(np.float32)[...,None]/255
    return (o*(1-al)+g*al).clip(0,255).astype(np.uint8),m
v=(21,-139,-4,8);s=2048;a=cv2.imread('det/orig/t21.jpg');F=[a[i//3*s:(i//3+1)*s,i%3*s:(i%3+1)*s] for i in range(6)]
o=look(21,F,dirs(*v[1:],N,N));g,m=rowfill(o,[[(487,96),(740,96),(740,175),(665,300),(660,640),(494,640),(487,180)],[(622,285),(648,285),(800,632),(800,643),(772,643),(622,340)]],(806,892),[(655,556),(722,556),(722,660),(655,660)])
al=cv2.GaussianBlur(cv2.dilate(m,np.ones((9,9),np.uint8)),(0,0),2);W=dict(tocube(v,al,s,1))
for i,c in tocube(v,g,s,cv2.INTER_CUBIC):
    w=W[i].astype(np.float32)[...,None]/255
    if w.max():F[i][:]=(F[i]*(1-w)+c*w+.5).clip(0,255).astype(np.uint8)
im=Image.fromarray(a[...,::-1]);im.save('app/ph/t21.jpg',quality=88,optimize=True)
for z,q,nm in((1024,84,'t21s'),(1536,82,'p21'),(1024,78,'p21s')):
    O=Image.new('RGB',(z*3,z*2))
    for i in range(6):O.paste(im.crop((i%3*s,i//3*s,(i%3+1)*s,(i//3+1)*s)).resize((z,z),3),(i%3*z,i//3*z))
    O.save(f'app/ph/{nm}.jpg',quality=q,optimize=True)
r=cv2.resize(cv2.imread('det/mir_before.jpg'),(900,900),interpolation=cv2.INTER_CUBIC)
g2,m2=rowfill(r,[[(474,342),(532,342),(570,440),(570,560),(575,700),(575,752),(476,752)],[(540,555),(562,555),(650,742),(650,752),(622,752),(540,600)]],(658,704),[(576,690),(606,690),(606,752),(576,752)])
cv2.imwrite('ca.png',np.hstack([cv2.resize(g,(900,900)),g2]))
H.paint((21,-139,-1,14),g2,cv2.dilate(m2,np.ones((5,5),np.uint8)))
