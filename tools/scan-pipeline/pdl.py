import json,urllib.request,os,io,concurrent.futures as c,numpy as np
from PIL import Image
L=json.load(open('pano.json'))['data']['model']['locations']
def g(a):
    l,f=a;s=[s for s in l['pano']['skyboxes'] if s['resolution']=='2k' and s['status']=='available'][0];o=f"pn/{l['id'][:6]}_{f}.jpg"
    if not os.path.exists(o):
        d=urllib.request.urlopen(s['urlTemplate'].replace('<face>',str(f)),timeout=40).read();open(o,'wb').write(d)
    return os.path.getsize(o)
with c.ThreadPoolExecutor(12) as e:R=list(e.map(g,[(l,f) for l in L for f in range(6)]))
print(len(R),sum(R)/1e6)
# orientation of top/bottom faces from matching edges
i='0g2di5';F=[np.asarray(Image.open(f'pn/{i}_{k}.jpg').resize((256,256))).astype(float) for k in range(6)]
# cube c=(lx,lz,ly): top image wants u~+lx, v~+ly ; bottom u~+lx, v~-ly. side1=+x(right=-y) side2=-y(right=-x) side3=-x(right=+y) side4=+y(right=+x)
def edges(k,top):
    r=0 if top else -1;return {1:F[1][r],2:F[2][r],3:F[3][r],4:F[4][r]}[k]
for top,k in((1,0),(0,5)):
    for flip in(0,1):
        for rot in range(4):
            I=np.rot90(F[k][:,::-1] if flip else F[k],rot)
            if top: s={4:I[-1],2:I[0][::-1],1:I[:,-1][::-1],3:I[:,0]}
            else: s={4:I[0],2:I[-1][::-1],1:I[:,-1],3:I[:,0][::-1]}
            print('top' if top else 'bot','flip',flip,'rot',rot,round(np.mean([np.abs(s[q]-edges(q,top)).mean() for q in s]),1))
