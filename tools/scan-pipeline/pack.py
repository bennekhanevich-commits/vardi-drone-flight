import pickle,numpy as np,base64,json,shutil
ch=pickle.load(open('mesh.pkl','rb'));V=np.concatenate([c[2] for c in ch]);lo=V.min(0);sc=(V.max(0)-lo).max()/65535
ix=open('../parse.py').read()
b=b'';out=[]
import glob,re
# texture ids per chunk in file order
raw=open(glob.glob('*_50k.dam')[0],'rb').read();tx=[int(m) for m in re.findall(rb'_50k_(\d\d\d)',raw)]
assert len(tx)==len(ch),(len(tx),len(ch))
for (n,_,P,U,F),t in zip(ch,tx):
    e=dict(t=t,p=len(b),n=len(P));b+=np.round((P-lo)/sc).astype('<u2').tobytes();e['u']=len(b);b+=np.round(U.clip(0,1)*65535).astype('<u2').tobytes();e['i']=len(b);e['m']=F.size;b+=F.astype('<u2').tobytes()+(b'\0\0' if F.size%2 else b'');out.append(e)
json.dump(dict(lo=lo.tolist(),sc=float(sc),c=out,b=base64.b64encode(b).decode()),open('../app/mesh.json','w'))
p=json.load(open('path.json'));json.dump(p,open('../app/route.json','w'),separators=(',',':'))
for i in range(6):shutil.copy(f'hi{i}.jpg',f'../app/tex{i}.jpg')
print(tx)
