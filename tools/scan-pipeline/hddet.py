import cv2,numpy as np,glob,onnxruntime as ort,sys,os,pickle
q=int(sys.argv[1]);so=ort.SessionOptions();so.intra_op_num_threads=1;S=ort.InferenceSession('det/yolox.onnx',so);nm=S.get_inputs()[0].name;g=[];st=[]
for s in(8,16,32):
    y,x=np.mgrid[:640//s,:640//s];g.append(np.stack([x,y],-1).reshape(-1,2));st.append(np.full(len(g[-1]),s))
g=np.concatenate(g);st=np.concatenate(st)[:,None];C=[]
for f in sorted(glob.glob('det/hd/*.jpg'))[q::4]:
    I=cv2.imread(f);p=S.run(None,{nm:I.transpose(2,0,1)[None].astype(np.float32)})[0][0];sc=p[:,4]*p[:,5]
    b=np.c_[(p[:,:2]+g)*st-np.exp(p[:,2:4])*st/2,np.exp(p[:,2:4])*st]
    for i in np.array(cv2.dnn.NMSBoxes(b.tolist(),sc.tolist(),.12,.5)).ravel():
        c=b[i,:2]+b[i,2:]/2;r=int(max(b[i,2:])*.7)+20;x0,y0=(c-r).astype(int).clip(0);o=cv2.resize(I[y0:y0+2*r,x0:x0+2*r],(300,300));cv2.putText(o,os.path.basename(f)[:-4]+' %.2f'%sc[i],(4,22),0,.6,(0,0,255),2);C.append(o)
pickle.dump(C,open(f'det/h{q}.pkl','wb'))
