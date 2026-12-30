src=open('../slice.py').read().split("if __name__")[0].replace('mesh.pkl','tess.pkl');exec(src)
import json
R=json.load(open('path.json'))['p'];W=Image.new('RGB',(1620,2880))
for i,z in enumerate((1.3,2.35)):
    m=sl(z,(-4,-25,32,7),45,0);D=ImageDraw.Draw(m);D.line([((x+4)*45,(7-y)*45) for x,y,_ in R],fill='#f04',width=2);W.paste(m,(0,1440*i))
W.save('tess.png')
