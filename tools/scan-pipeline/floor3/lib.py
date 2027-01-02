import json,numpy as np,cv2,os
D='./'
LC=json.load(open(D+'mp/pano.json'))['data']['model']['locations'];ID=[l['id'][:6] for l in LC];C=np.array([[l['pano']['position'][k] for k in'xyz'] for l in LC])
def qm(q):
    x,y,z,w=[q[k] for k in'xyzw'];return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
RQ=[qm(l['pano']['rotation']) for l in LC]
