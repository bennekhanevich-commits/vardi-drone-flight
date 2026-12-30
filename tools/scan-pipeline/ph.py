import json,sys,io,urllib.request,concurrent.futures as c
from PIL import Image,ImageDraw
P=json.load(open('media.json'))['data']['model']['assets']['photos']
P.sort(key=lambda p:(p['label'][0]!='P',int(p['label'].split()[-1]) if p['label'][0]=='P' else 0))
def g(p):
    d=urllib.request.urlopen(p['url'],timeout=30).read(); im=Image.open(io.BytesIO(d)).convert('RGB'); s=im.size
    im.save('photos/'+p['label'].replace(' ','_')+'.jpg'); im.thumbnail((640,480)); return p['label'],s,im
with c.ThreadPoolExecutor(8) as e: R=list(e.map(g,P))
print([(a,b) for a,b,_ in R])
W=Image.new('RGB',(2560,1600)); D=ImageDraw.Draw(W)
for i,(l,s,im) in enumerate(R):
    x,y=i%4*640,i//4*400; W.paste(im.resize((640,400)),(x,y)); D.rectangle((x,y,x+130,y+16),fill='black'); D.text((x+3,y+2),l,fill='yellow')
W.save('sheet.png')
