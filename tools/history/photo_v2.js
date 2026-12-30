// Photo view: the 360° photos taken at each scan point are projected onto the room geometry.
// Three photos are live at once. Each pixel uses the one that saw that spot from the most similar direction and wasn't blocked.
function PhotoView(T,ren,scene,o){
  const N=3,FACE=o.small?1024:1536,DEP=o.small?512:768,CACHE=o.small?4:5,grp=new T.Group(),occ=new T.Group(),pts=[],cache=new Map(),slots=[];
  let depthCam=null,clock=0;grp.visible=false;scene.add(grp,occ);occ.visible=false;
  const white=new T.CubeTexture([0,0,0,0,0,0].map(()=>{const c=document.createElement('canvas');c.width=c.height=2;return c}));white.needsUpdate=true;
  const U={eye:{value:new T.Vector3()}};
  for(let i=0;i<N;i++){U['P'+i]={value:white};U['D'+i]={value:white};U['C'+i]={value:new T.Vector3()};U['R'+i]={value:new T.Matrix3()};U['F'+i]={value:0};slots.push({k:-1,f:0})}
  const each=f=>Array.from({length:N},(_,i)=>f(i)).join('\n');
  const mat=new T.ShaderMaterial({uniforms:U,side:T.DoubleSide,vertexShader:`attribute vec4 tint;varying vec3 w,vc;void main(){w=position;vc=tint.rgb;gl_Position=projectionMatrix*viewMatrix*vec4(position,1.);}`,
    fragmentShader:`precision highp float;varying vec3 w,vc;uniform vec3 eye;
${each(i=>`uniform samplerCube P${i},D${i};uniform vec3 C${i};uniform mat3 R${i};uniform float F${i};`)}
float far(vec4 c){return dot(c.rgb,vec3(1.,1./255.,1./65025.))*50.;}
vec4 one(samplerCube P,samplerCube D,vec3 C,mat3 R,float F,vec3 e,float de){vec3 v=w-C;float r=length(v);vec3 n=v/r;float d=far(textureCube(D,n));
  float s=1.-smoothstep(.05,.13,r-d-.012*r);vec3 l=v*R;float a=1.-dot(e,n);float c=a*5.+.05*max(0.,r/max(de,.3)-1.)+.004*r+.004;
  float k=F*(s+.0012)/(c*c*c);return vec4(textureCube(P,vec3(l.x,l.z,l.y)).rgb*k,k);}
void main(){vec3 e=w-eye;float de=length(e);e/=de;vec4 s=vec4(vc*.03,.03);
${each(i=>`if(F${i}>0.)s+=one(P${i},D${i},C${i},R${i},F${i},e,de);`)}
gl_FragColor=vec4(s.rgb/s.a,1.);}`});
  const depth=new T.ShaderMaterial({side:T.DoubleSide,uniforms:{C:{value:new T.Vector3()}},vertexShader:'varying vec3 w;void main(){vec4 p=modelMatrix*vec4(position,1.);w=p.xyz;gl_Position=projectionMatrix*viewMatrix*p;}',
    fragmentShader:'precision highp float;varying vec3 w;uniform vec3 C;void main(){float d=min(length(w-C)/50.,.99999);vec3 e=fract(d*vec3(1.,255.,65025.));e.xy-=e.yz/255.;gl_FragColor=vec4(e,1.);}'});
  function bakeDepth(P){const rt=new T.WebGLCubeRenderTarget(DEP,{minFilter:T.NearestFilter,magFilter:T.NearestFilter,generateMipmaps:false,format:T.RGBAFormat});depthCam=new T.CubeCamera(.03,60,rt);depthCam.position.copy(P.c);
    const bg=scene.background,was=scene.children.map(c=>c.visible);scene.children.forEach(c=>c.visible=c===grp||c===o.legs||c===occ);scene.background=null;const cc=ren.getClearColor(new T.Color()),ca=ren.getClearAlpha();ren.setClearColor(0xffffff,1);
    depth.uniforms.C.value.copy(P.c);scene.overrideMaterial=depth;depthCam.update(ren,scene);scene.overrideMaterial=null;ren.setClearColor(cc,ca);scene.background=bg;scene.children.forEach((c,i)=>c.visible=was[i]);return rt}
  // one face per frame, so a new photo never stalls the flight
  async function upload(im){const g=ren.getContext(),C=g.TEXTURE_CUBE_MAP,x=g.createTexture(),st=ren.state,t=new T.CubeTexture(),v=Math.floor(Math.log2(FACE))+1,bind=()=>{st.activeTexture(g.TEXTURE0);st.bindTexture(C,x);g.pixelStorei(g.UNPACK_FLIP_Y_WEBGL,false);g.pixelStorei(g.UNPACK_PREMULTIPLY_ALPHA_WEBGL,false);g.pixelStorei(g.UNPACK_ALIGNMENT,4)};
    bind();g.texStorage2D(C,v,g.RGBA8,FACE,FACE);g.texParameteri(C,g.TEXTURE_MIN_FILTER,g.LINEAR_MIPMAP_LINEAR);g.texParameteri(C,g.TEXTURE_MAG_FILTER,g.LINEAR);g.texParameteri(C,g.TEXTURE_WRAP_S,g.CLAMP_TO_EDGE);g.texParameteri(C,g.TEXTURE_WRAP_T,g.CLAMP_TO_EDGE);
    for(let i=0;i<6;i++){bind();g.texSubImage2D(g.TEXTURE_CUBE_MAP_POSITIVE_X+i,0,0,0,g.RGBA,g.UNSIGNED_BYTE,im[i]);im[i].close?.();await new Promise(r=>setTimeout(r,16))}
    bind();g.generateMipmap(C);const p=ren.properties.get(t);p.__webglTexture=x;p.__webglInit=true;return t}
  function fetchPano(k){if(cache.has(k))return cache.get(k);const E={k,used:clock,ready:false};cache.set(k,E);
    E.go=(async()=>{const r=await fetch('ph/p'+k+(o.small?'s':'')+'.jpg');if(!r.ok)throw Error('photo '+r.status);const b=await r.blob();
      const full=await createImageBitmap(b),im=await Promise.all([0,1,2,3,4,5].map(i=>createImageBitmap(full,i%3*FACE,(i/3|0)*FACE,FACE,FACE)));
      full.close?.();E.t=await upload(im);E.d=bakeDepth(pts[k]);E.ready=true})().catch(e=>{console.error(e);cache.delete(k)});
    return E}
  function rank(p){return pts.map((q,k)=>[q.c.distanceTo(p)+(o.blocked(p,q.c)?7:0),k]).sort((a,b)=>a[0]-b[0])}
  function trim(){if(cache.size<=CACHE)return;for(const[k,E]of[...cache].sort((a,b)=>a[1].used-b[1].used)){if(cache.size<=CACHE)break;if(!E.ready||slots.some(s=>s.k===k)||clock-E.used<(cache.size>CACHE+2?8:40))continue;ren.getContext().deleteTexture(E.gl=ren.properties.get(E.t).__webglTexture);ren.properties.remove(E.t);E.d.dispose();cache.delete(k)}}
  function put(i,k){const E=cache.get(k),P=pts[k];slots[i].k=k;U['P'+i].value=E.t;U['D'+i].value=E.d.texture;U['C'+i].value.copy(P.c);U['R'+i].value.copy(P.r)}
  return{grp,occ,mat,pts,slots,cache,
    async load(say){const r=await fetch('ph/geo.json');if(!r.ok)throw Error('geo '+r.status);const j=await r.json(),bin=atob(j.b),B=new Uint8Array(bin.length);for(let i=0;i<bin.length;i++)B[i]=bin.charCodeAt(i);
      for(const c of j.c){const q=new Uint16Array(B.buffer,c.p,c.n*3),P=new Float32Array(c.n*3);for(let i=0;i<P.length;i++)P[i]=q[i]*j.sc+j.lo[i%3];const g=new T.BufferGeometry();g.setAttribute('position',new T.BufferAttribute(P,3));g.setAttribute('tint',new T.BufferAttribute(new Uint8Array(B.buffer,c.c,c.n*4),4,true));g.setIndex(new T.BufferAttribute(new Uint16Array(B.buffer,c.i,c.m),1));grp.add(new T.Mesh(g,mat))}
      // a far shell behind everything: any crack in the geometry shows the photo, not empty space
      const sk=new T.SphereGeometry(45,48,32);sk.translate(14,-9,1);sk.setAttribute('tint',new T.BufferAttribute(new Uint8Array(sk.attributes.position.count*4).fill(225),4,true));grp.add(new T.Mesh(sk,mat));
      for(const p of j.pts)pts.push({c:new T.Vector3(...p.c),r:new T.Matrix3().set(...p.r)});say()},
    async warm(p,say){const w=rank(p).slice(0,N).map(x=>x[1]);let n=0;for(const k of w){await fetchPano(k).go;say(++n)}w.forEach((k,i)=>{if(cache.get(k)?.ready){put(i,k);slots[i].f=1;U['F'+i].value=1}})},
    // e: camera, ahead: where the drone will be soon
    // true when the best photo for this spot is on screen
    ok(e){const b=rank(e)[0][1];return slots.some(s=>s.k===b&&s.f>.6)||!pts.length||(cache.get(b)?.fails>2)},
    update(e,ahead,dt){clock++;U.eye.value.copy(e);const want=rank(e).slice(0,N).map(x=>x[1]),next=ahead?rank(ahead).slice(0,2).map(x=>x[1]):[];
      if(clock%6===0){let busy=0;for(const E of cache.values())if(!E.ready)busy++;for(const k of[...want,...next]){const E=cache.get(k);if(E)E.used=clock;else if(busy<2){busy++;fetchPano(k)}}trim()}
      const have=want.filter(k=>cache.get(k)?.ready);
      slots.forEach((s,i)=>{const keep=s.k>=0&&(have.includes(s.k)||have.length<N&&!have.some(k=>!slots.some(q=>q.k===k)));if(keep)s.f=Math.min(1,s.f+dt*2.5);else{s.f=Math.max(0,s.f-dt*4);if(s.f===0){const k=have.find(k=>!slots.some(q=>q.k===k));if(k!==undefined)put(i,k)}}
        if(s.k>=0&&cache.get(s.k))cache.get(s.k).used=clock;U['F'+i].value=s.f*s.f*(3-2*s.f)})}}}
