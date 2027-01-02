# Packs web/ into one offline page: python3 tools/build_single.py -> dist/vardi-drone-flight.html
import re,base64,glob,os,urllib.request
H=os.path.dirname(os.path.abspath(__file__))+'/';A=H+'../web/';b64=lambda p:base64.b64encode(open(p,'rb').read()).decode()
h=open(A+'index.html',encoding='utf8').read()
css=open(H+'rubik.css').read();out=[];seen={}
for sub,blk in re.findall(r'/\* ([\w-]+) \*/\s*(@font-face \{.*?\})',css,re.S):
    if sub not in('latin','hebrew'):continue
    u=re.search(r'url\((.*?)\)',blk)[1]
    if u not in seen:seen[u]=base64.b64encode(urllib.request.urlopen(u).read()).decode()
    out.append((sub,re.search(r'font-weight: (\d+)',blk)[1],u,blk))
uniq={}
for sub,w,u,blk in out:uniq.setdefault((sub,u),[]).append(int(w))
faces=''
for (sub,u),ws in uniq.items():
    blk=[b for s,w,x,b in out if s==sub and x==u][0];blk=re.sub(r'font-weight: \d+',f'font-weight: {min(ws)} {max(ws)}' if len(ws)>1 else f'font-weight: {ws[0]}',blk);faces+=blk.replace(u,'data:font/woff2;base64,'+seen[u])
h=re.sub(r'<link rel="stylesheet"[^>]*>\n',lambda m:'<style>'+faces+'</style>\n',h);h=re.sub(r'<link rel="manifest".*\n','',h);h=re.sub(r'<meta name="claude:search"[^>]*>\n','',h)
fs=['mesh.json','route.json']+[f'tex{i}.jpg' for i in range(6)]+[f'ph/{n}.json' for n in('geo2','chairs','tables','carts','foot','tour')]+[f'ph/t{k}.jpg' for k in range(57)]+['f3/level.json']+[f'f3/tex{i}.jpg' for i in range(6)]+['hd/index.json']+[f'hd/{c}{i}.json' for c in'bg' for i in range(8)]+[f'hd/t{i}.jpg' for i in range(61)]
data='\n'.join(f'<script type="text/plain" data-f="{f}">{b64(A+f)}</script>' for f in fs)
shim='''(()=>{const real=window.fetch?.bind(window),urls={},el=f=>document.querySelector('script[data-f="'+f+'"]');
const blob=f=>{const e=el(f);if(!e)return null;const s=e.textContent;let B;if(Uint8Array.fromBase64)B=Uint8Array.fromBase64(s);else{const b=atob(s);B=new Uint8Array(b.length);for(let i=0;i<b.length;i++)B[i]=b.charCodeAt(i)}return new Blob([B],{type:f.endsWith('.jpg')?'image/jpeg':'application/json'})};
window.fetch=async(u,o)=>{if(typeof u!=='string'||/^[a-z]+:/i.test(u))return real(u,o);const b=blob(u);return b?new Response(b):new Response('',{status:404})};
THREE.DefaultLoadingManager.setURLModifier(u=>{if(/^(blob|data):/.test(u))return u;return urls[u]||=URL.createObjectURL(blob(u)||new Blob)})})();'''
P=open(A+'photo.js',encoding='utf8').read()
a="fetch('ph/'+FILE[0]+k+FILE[1]+'.jpg')";b="createImageBitmap(await r.blob()),im=";assert P.count(a)==1 and P.count(b)==1
P=P.replace(a,"fetch('ph/t'+k+'.jpg')").replace(b,"createImageBitmap(await r.blob(),...(FACE<2048?[{resizeWidth:FACE*3,resizeHeight:FACE*2,resizeQuality:'high'}]:[])),im=")
js=[open(H+'../tests/three.min.js',encoding='utf8').read(),shim,open(A+'drones.js',encoding='utf8').read(),P,open(A+'sim.js',encoding='utf8').read()]
i=h.index('<script src="https://cdnjs');h=h[:i]+data+'\n'+'\n'.join('<script>'+j.replace('</script','<\\/script')+'</script>' for j in js)+'\n</body></html>\n'
os.makedirs(H+'../dist',exist_ok=True);open(H+'../dist/vardi-drone-flight.html','w',encoding='utf8').write(h);print(len(h)/1e6,'MB',[x for x in re.findall(r'(?:src|href)="[^"]{1,80}',h)][:5],list(uniq.values()))
