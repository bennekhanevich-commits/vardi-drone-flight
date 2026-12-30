import numpy as np,json
from PIL import Image,ImageDraw
A=np.array([8.0,0.0]);d=np.array([14.9,-17.3]);d/=np.hypot(*d);n=np.array([d[1],-d[0]])
im=np.asarray(Image.open('colorplan_000.jpg').convert('RGB')).astype(np.uint8);H=im.shape[0]
u=np.arange(-1,8.6,.006);v=np.arange(-.1,1.5,.006);U,V=np.meshgrid(u,v)
X=A[0]+U*d[0]+V*n[0];Y=A[1]+U*d[1]+V*n[1]
px=((X+3.78)*100).astype(int);py=(H-(Y+24.134)*100).astype(int)
R=im[py.clip(0,H-1),px.clip(0,im.shape[1]-1)]
# two strips
def strip(R,u0,u1):
    a=int((u0+1)/.006);b=int((u1+1)/.006);I=Image.fromarray(R[:,a:b]);I=I.resize((I.width*2,I.height*2));D=ImageDraw.Draw(I)
    for g in np.arange(u0,u1,.5):x=(g-u0)/.003;D.line([(x,0),(x,I.height)],fill='red');D.text((x+2,2),'%.1f'%g,fill='red')
    for g in (0,.5,1):y=(g+.1)/.003;D.line([(0,y),(I.width,y)],fill='red');D.text((2,y),str(g),fill='red')
    return I
a,b,c=strip(R,.5,3.5),strip(R,3.5,6.5),strip(R,6.0,8.5)
W=Image.new('RGB',(a.width,a.height*3));W.paste(a,(0,0));W.paste(b,(0,a.height));W.paste(c,(0,2*a.height));W.save('rect.png');print(W.size)
