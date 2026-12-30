import glob,struct,numpy as np,json,urllib.request
from PIL import Image
def var(b,i):
    r=s=0
    while 1:
        c=b[i];i+=1;r|=(c&127)<<s;s+=7
        if c<128:return r,i
def msg(b):
    i=0;o=[]
    while i<len(b):
        k,i=var(b,i);n,i=var(b,i);assert k&7==2;o.append((k>>3,b[i:i+n]));i+=n
    return o
def varr(b):
    a=np.frombuffer(b,np.uint8);e=np.flatnonzero(a<128);out=np.zeros(len(e),np.int64);st=np.r_[0,e[:-1]+1]
    for k in range(5):
        p=st+k;ok=p<=e;out[ok]|=(a[p[ok]].astype(np.int64)&127)<<(7*k)
    return out
ch=[]
for _,c in msg(open(glob.glob('*_50k.dam')[0],'rb').read()):
    d=dict(msg(c));v=dict(msg(d[1]));f=dict(msg(d[2]))
    P=np.frombuffer(v[1],'<f4').reshape(-1,3);U=np.frombuffer(v[2],'<f4').reshape(-1,2);F=varr(f[1]).reshape(-1,3)
    ch.append((d[3].decode(),int(d[4].decode().replace('.jpg','')[-3:]),P,U,F))
    print(d[3].decode(),d[4].decode()[-3:],len(P),len(F),P.min(0).round(1),P.max(0).round(1),U.min(),U.max())
import pickle;pickle.dump(ch,open('mesh.pkl','wb'))
t=json.load(open('tex.json'))['data']['model']['assets']['textures'][1]['urlTemplate']
