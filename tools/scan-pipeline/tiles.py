import json,struct,urllib.request,os,collections,concurrent.futures as c
t=json.load(open('tileset.json'));tp=json.load(open('tiles.json'))['data']['model']['assets']['tilesets'][0]['urlTemplate']
L=[]
def w(n):
    if 'content' in n:L.append((n['extras']['level'],n['extras']['roomIndex'],n['content']['uri'],n.get('children') is None or not n['children']))
    for k in n.get('children',[]):w(k)
w(t['root'])
print(collections.Counter(l[0] for l in L),'leaves',collections.Counter(l[0] for l in L if l[3]))
def g(l):
    f='tiles/'+os.path.basename(l[2])
    if not os.path.exists(f):
        d=urllib.request.urlopen(tp.replace('<file>',l[2]),timeout=30).read();open(f,'wb').write(d)
    b=open(f,'rb').read();n=struct.unpack('<I',b[12:16])[0];j=json.loads(b[20:20+n])
    tri=sum(j['accessors'][p['indices']]['count']//3 for m in j['meshes'] for p in m['primitives']);v=sum(j['accessors'][p['attributes']['POSITION']]['count'] for m in j['meshes'] for p in m['primitives'])
    im=0
    return l,len(b),tri,v,im,j
with c.ThreadPoolExecutor(12) as e:R=list(e.map(g,L))
for k in range(5):
    q=[r for r in R if r[0][0]==k]
    if q:print('lod',k,'files',len(q),'MB %.1f'%(sum(r[1] for r in q)/1e6),'tris',sum(r[2] for r in q),'verts',sum(r[3] for r in q),'img MB %.1f'%(sum(r[4] for r in q)/1e6))
q=[r for r in R if r[0][3]];print('leaves tris',sum(r[2] for r in q),'MB',sum(r[1] for r in q)/1e6)
j=R[0][5];print(json.dumps({k:j[k] for k in j if k not in('bufferViews','buffers')})[:2500])
