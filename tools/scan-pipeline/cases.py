import json,numpy as np,cv2
from det import *
K=json.load(open('det/k.json'))
CASE={'a1':(1,K[0]['y'],K[0]['p'],24),'a24':(24,K[15]['y'],K[15]['p'],20),'a25':(25,K[19]['y'],K[19]['p'],16),'a17':(17,K[9]['y'],K[9]['p'],46),'a18':(18,K[12]['y'],K[12]['p'],50),'a27':(27,K[22]['y'],K[22]['p'],20),'a28r':(28,K[23]['y'],K[23]['p'],20),'a28d':(28,K[24]['y'],K[24]['p'],20),'a32w':(32,K[27]['y'],K[27]['p'],52),'a32f':(32,K[28]['y'],K[28]['p'],14)}
if __name__=='__main__':
    B=[]
    for n,(k,y,p,f) in CASE.items():
        o=look(k,faces(k),dirs(y,p,f,600,600)).copy()
        for g in range(100,600,100):
            for a in(0,1):
                cv2.line(o,(g,0) if a else (0,g),(g,600) if a else (600,g),(0,200,0),1)
        cv2.putText(o,f'{n} yaw{y:.1f} p{p:.1f} f{f}',(5,25),0,.7,(0,0,255),2);B.append(o)
    for i in(0,1):cv2.imwrite(f'det/v{i}.png',np.vstack([np.hstack(B[i*6+j:i*6+j+3]+[np.zeros((600,600,3),np.uint8)]*(3-len(B[i*6+j:i*6+j+3]))) for j in(0,3)]))
