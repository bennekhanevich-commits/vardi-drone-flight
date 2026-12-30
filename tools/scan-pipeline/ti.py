import json,struct,glob,collections,urllib.request
tp=json.load(open('tiles.json'))['data']['model']['assets']['tilesets'][0]['urlTemplate']
C={}
for f in glob.glob('tiles/lod4*.glb')+glob.glob('tiles/lod3*.glb')[:3]:
    b=open(f,'rb').read();n=struct.unpack('<I',b[12:16])[0];j=json.loads(b[20:20+n]);l=f[6:10]
    for i in j.get('images',[]):C.setdefault(l,collections.Counter())[i.get('uri')]+=1
for l in C:print(l,len(C[l]),list(C[l].items())[:4])
print(j['materials'][0],j.get('extensionsUsed'),j['textures'][0],j['nodes'][:2])
print([ (p['attributes'],p.get('extensions')) for m in j['meshes'] for p in m['primitives']][:1])
tot=0
for u in C['lod4']:
    p=u.replace('../','')
    try:
        d=urllib.request.urlopen(tp.replace('<file>',p),timeout=40).read();open('tiles/'+p.split('/')[-1],'wb').write(d);tot+=len(d);print(p,len(d),struct.unpack('<IIIII',d[12+0:32]),d[12+32-0:0])
    except Exception as e:print(p,e)
print(tot)
