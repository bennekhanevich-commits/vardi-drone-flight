import sys;from pano import *
cv2.setNumThreads(2)
import torch,pickle;torch.set_num_threads(2)
from ultralytics import YOLO
d=sys.argv[1];q,n=int(sys.argv[2]),int(sys.argv[3]);z=len(sys.argv)>4;M=YOLO('../ai/yolo11m-seg.onnx',task='segment');out=[]
V=[(y,-4,30) for y in range(0,360,24)] if z else [(y,-8,65) for y in range(0,360,45)]+[(y,-50,75) for y in range(0,360,90)]
for k in range(q,23,n):
    im=faces(k,d)
    for v in V:
        I=look(k,im,dirs(*v,736,736));r=M.predict(I,imgsz=736,conf=.1,classes=[0],verbose=False,retina_masks=True)[0]
        if r.masks is None:continue
        for b,c,m in zip(r.boxes.xyxy.tolist(),r.boxes.conf.tolist(),r.masks.data.cpu().numpy()):out.append((k,v,[round(x) for x in b],round(c,2),np.packbits(m>.5)))
    pickle.dump(out,open(D+f'det_{d}{"z" if z else ""}_{q}.pkl','wb'));print(k,len(out),flush=True)
