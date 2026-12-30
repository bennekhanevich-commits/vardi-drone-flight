import json,urllib.request,io,sys,concurrent.futures as c
from PIL import Image
L={l['id'][:6]:l['pano'] for l in json.load(open('pano.json'))['data']['model']['locations']}
def get(a):
    i,f=a;u=[s for s in L[i]['skyboxes'] if s['resolution']=='2k' and s['status']=='available'] or [s for s in L[i]['skyboxes'] if s['resolution']=='high']
    try:
        d=urllib.request.urlopen(u[0]['urlTemplate'].replace('<face>',str(f)),timeout=30).read();open(f'pan_{i}_{f}.jpg','wb').write(d);return i,f,Image.open(io.BytesIO(d)).size
    except Exception as e:return i,f,str(e)
ids=['0g2di5','38m457','gr38g9','urktn4']
with c.ThreadPoolExecutor(8) as p:print(list(p.map(get,[(i,f) for i in ids for f in range(6)])))
for i in ids:print(i,L[i]['position'],L[i]['rotation'])
W=Image.new('RGB',(1800,1800))
for r,i in enumerate(ids):
    for k in range(4):W.paste(Image.open(f'pan_{i}_{k+1}.jpg').resize((450,450)),(k*450,r*450))
W.save('pans2.png')
