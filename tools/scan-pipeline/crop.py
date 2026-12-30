from PIL import Image
W=Image.new('RGB',(1920,1800))
for i,n in enumerate(['a1','a2','a7','a4','a5','a6']):W.paste(Image.open(n+'.png'),(i%2*960,i//2*600))
W.save('ca.png')
