from lib import *;os.makedirs(D+'orig',exist_ok=True)
from PIL import Image
import concurrent.futures as c
def at(k):
    F=[Image.open(D+f'mp/pn/{ID[k]}_{f}.jpg').convert('RGB') for f in range(6)];O=[F[1],F[3],F[0].rotate(90),F[5].rotate(270),F[4],F[2]];A=Image.new('RGB',(6144,4096))
    for i,f in enumerate(O):A.paste(f,(i%3*2048,i//3*2048))
    A.save(D+f'orig/t{k}.png',compress_level=1)
with c.ThreadPoolExecutor(4) as e:list(e.map(at,range(23)))
