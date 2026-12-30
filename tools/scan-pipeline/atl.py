import os,json,glob,concurrent.futures as c
from PIL import Image
os.chdir('mp')
Lc=json.load(open('pano.json'))['data']['model']['locations'];pts=[]
def atlas(k):
    n=Lc[k]['id'][:6];F=[Image.open(f'pn/{n}_{f}.jpg').convert('RGB') for f in range(6)]
    # GL order +x -x +y -y +z -z  <- faces 1,3,top,bottom,4,2
    O=[F[1],F[3],F[0].rotate(90),F[5].rotate(270),F[4],F[2]]
    for z,q,s in((1536,82,''),(1024,78,'s')):
        A=Image.new('RGB',(z*3,z*2))
        for i,f in enumerate(O):A.paste(f if z==2048 else f.resize((z,z),3),(i%3*z,i//3*z))
        A.save(f'../app/ph/p{k}{s}.jpg',quality=q,optimize=True)
with c.ThreadPoolExecutor(4) as e:list(e.map(atlas,range(len(Lc))))
for p in('p*[0-9].jpg','p*s.jpg','geo.json'):print(p,round(sum(os.path.getsize(f) for f in glob.glob('../app/ph/'+p))/1e6,1))
