import json,struct,glob,os,urllib.request,concurrent.futures as c
tp=json.load(open('tiles.json'))['data']['model']['assets']['tilesets'][0]['urlTemplate']
def g(f):
    u=os.path.basename(f)[:-4]+'_000.ktx2';o='tiles/'+u
    if not os.path.exists(o):open(o,'wb').write(urllib.request.urlopen(tp.replace('<file>',f[7:].split('_')[0][4:] and f[10]+'/'+u if 0 else '4/'+u),timeout=40).read())
    b=open(o,'rb').read();return u,len(b),struct.unpack('<9I',b[12:48])
with c.ThreadPoolExecutor(10) as e:R=list(e.map(g,sorted(glob.glob('tiles/lod4*.glb'))))
print(sum(r[1] for r in R)/1e6);import collections;print(collections.Counter(r[2] for r in R))
