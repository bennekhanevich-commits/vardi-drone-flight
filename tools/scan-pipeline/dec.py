import json,struct,glob,DracoPy,numpy as np,pickle
out=[]
for f in sorted(glob.glob('tiles/lod4*.glb')):
    b=open(f,'rb').read();n=struct.unpack('<I',b[12:16])[0];j=json.loads(b[20:20+n]);B=b[28+n:]
    assert all('matrix' not in q and 'translation' not in q and 'scale' not in q for q in j['nodes'])
    for m in j['meshes']:
        for p in m['primitives']:
            e=p['extensions']['KHR_draco_mesh_compression'];v=j['bufferViews'][e['bufferView']];o=v.get('byteOffset',0)
            d=DracoPy.decode(B[o:o+v['byteLength']]);P=np.asarray(d.points,np.float32).reshape(-1,3);U=None
            U=np.asarray(d.tex_coord,np.float32).reshape(-1,2)
            out.append((f[6:-4],np.c_[P[:,0],-P[:,2],P[:,1]],U,np.asarray(d.faces).reshape(-1,3)))
pickle.dump(out,open('hd.pkl','wb'))
V=np.concatenate([o[1] for o in out]);print(len(out),V.min(0),V.max(0),sum(len(o[3]) for o in out),min(o[2].min() for o in out),max(o[2].max() for o in out),max(len(o[1]) for o in out))
