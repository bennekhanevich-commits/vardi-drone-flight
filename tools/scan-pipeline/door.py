import sys,runpy
src=open('../slice2.py').read().split("if __name__")[0];exec(src)
ims=[sl(z,(3.8,-1.2,6.8,1.3),200,0) for z in(.7,1.0,1.16,1.3,1.6,1.9)]
import json
R=json.load(open('path.json'))['p']
for im in ims:
    D=ImageDraw.Draw(im);D.line([((x-3.8)*200,(1.3-y)*200) for x,y,_ in R[:110]],fill='#0080ff')
W=Image.new('RGB',(1800,1000))
for i,m in enumerate(ims):W.paste(m,(i%3*600,i//3*500))
W.save('door.png')
