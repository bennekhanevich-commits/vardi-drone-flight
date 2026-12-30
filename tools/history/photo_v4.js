// Photo view: every surface is pre-painted from the best of the 35 360° photos, so nothing has to load during the flight.
function PhotoView(T,ren,scene,o){
  const grp=new T.Group(),mats=[];grp.visible=false;scene.add(grp);
  async function page(i){const r=await fetch('bk/b'+i+(o.small?'s':'')+'.jpg');if(!r.ok)throw Error('surface '+r.status);const im=await createImageBitmap(await r.blob()),t=new T.Texture(im);
    t.flipY=false;t.anisotropy=Math.min(8,ren.capabilities.getMaxAnisotropy());t.needsUpdate=true;ren.initTexture(t);im.close?.();mats[i]=new T.MeshBasicMaterial({map:t,side:T.DoubleSide})}
  return{grp,pts:[],async load(say){const r=await fetch('ph/geo2.json');if(!r.ok)throw Error('geo '+r.status);const j=await r.json(),bin=atob(j.b),B=new Uint8Array(bin.length);for(let i=0;i<bin.length;i++)B[i]=bin.charCodeAt(i);
      let n=0;say(0,j.pages);await Promise.all(Array.from({length:j.pages},(_,i)=>page(i).then(()=>say(++n,j.pages))));
      for(const c of j.c){const q=new Uint16Array(B.buffer,c.p,c.n*3),P=new Float32Array(c.n*3);for(let i=0;i<P.length;i++)P[i]=q[i]*j.sc+j.lo[i%3];const g=new T.BufferGeometry();g.setAttribute('position',new T.BufferAttribute(P,3));g.setAttribute('uv',new T.BufferAttribute(new Uint16Array(B.buffer,c.u,c.n*2),2,true));g.setIndex(new T.BufferAttribute(new Uint16Array(B.buffer,c.i,c.m),1));grp.add(new T.Mesh(g,mats[c.t]))}
      this.pts=j.pts.map(p=>({c:new T.Vector3(...p.c),r:new T.Matrix3().set(...p.r)}))
}}}

// Photo tour: the camera stands where the 360° photos were taken, so a still view is the original photo itself.
// Moving between two points blends their photos across the room shape. The room shape also hides the drone behind furniture.
function TourView(T,ren,scene,PV,o){
  const FACE=o.small?1024:2048,KEEP=o.small?3:5,cache=new Map(),pts=PV.pts,cube=()=>{const t=new T.CubeTexture([0,0,0,0,0,0].map(()=>{const c=document.createElement('canvas');c.width=c.height=2;return c}));t.needsUpdate=true;return t},blank=cube();
  const U={A:{value:blank},B:{value:blank},a:{value:new T.Vector3()},b:{value:new T.Vector3()},Ra:{value:new T.Matrix3()},Rb:{value:new T.Matrix3()},m:{value:0},s:{value:new T.Vector4(0,0,0,.2)}};
  const mat=new T.ShaderMaterial({uniforms:U,side:T.DoubleSide,vertexShader:`varying vec3 w;void main(){vec4 p=vec4(position,1.);
#ifdef USE_INSTANCING
p=instanceMatrix*p;
#endif
p=modelMatrix*p;w=p.xyz;gl_Position=projectionMatrix*viewMatrix*p;}`,fragmentShader:`precision highp float;varying vec3 w;uniform samplerCube A,B;uniform vec3 a,b;uniform mat3 Ra,Rb;uniform float m;uniform vec4 s;
vec3 at(samplerCube t,vec3 c,mat3 R){vec3 l=(w-c)*R;return textureCube(t,vec3(l.x,l.z,l.y)).rgb;}
void main(){vec3 c=m<=0.?at(A,a,Ra):m>=1.?at(B,b,Rb):mix(at(A,a,Ra),at(B,b,Rb),m);float z=s.z-w.z,d=length(w.xy-s.xy)/(s.w*(1.+z*.35));
if(z>.04)c*=1.-.34*exp(-d*d*1.6)*exp(-z*.55);gl_FragColor=vec4(c,1.);}`});
  const shell=new T.Mesh(new T.SphereGeometry(55,48,32),mat);shell.position.set(14,-9,1);shell.visible=false;scene.add(shell);
  let on=false,need=-1,cur=-1,next=-1,m=0,dur=1,clock=0;const old=new Map();
  async function upload(im){const g=ren.getContext(),C=g.TEXTURE_CUBE_MAP,x=g.createTexture(),st=ren.state,t=new T.CubeTexture(),bind=()=>{st.activeTexture(g.TEXTURE0);st.bindTexture(C,x);g.pixelStorei(g.UNPACK_FLIP_Y_WEBGL,false);g.pixelStorei(g.UNPACK_PREMULTIPLY_ALPHA_WEBGL,false);g.pixelStorei(g.UNPACK_ALIGNMENT,4)};
    bind();g.texStorage2D(C,Math.log2(FACE)+1,g.RGBA8,FACE,FACE);g.texParameteri(C,g.TEXTURE_MIN_FILTER,g.LINEAR_MIPMAP_LINEAR);g.texParameteri(C,g.TEXTURE_MAG_FILTER,g.LINEAR);g.texParameteri(C,g.TEXTURE_WRAP_S,g.CLAMP_TO_EDGE);g.texParameteri(C,g.TEXTURE_WRAP_T,g.CLAMP_TO_EDGE);
    for(let i=0;i<6;i++){bind();g.texSubImage2D(g.TEXTURE_CUBE_MAP_POSITIVE_X+i,0,0,0,g.RGBA,g.UNSIGNED_BYTE,im[i]);im[i].close?.();await new Promise(r=>setTimeout(r,16))}
    bind();g.generateMipmap(C);const p=ren.properties.get(t);p.__webglTexture=x;p.__webglInit=true;return t}
  function get(k){let E=cache.get(k);if(E){E.used=clock;return E}E={used:clock,t:null};cache.set(k,E);
    E.go=(async()=>{const r=await fetch('ph/t'+k+(o.small?'s':'')+'.jpg');if(!r.ok)throw Error('photo '+r.status);const f=await createImageBitmap(await r.blob()),im=await Promise.all([0,1,2,3,4,5].map(i=>createImageBitmap(f,i%3*FACE,(i/3|0)*FACE,FACE,FACE)));f.close?.();E.t=await upload(im)})().catch(e=>{console.error(e);setTimeout(()=>cache.delete(k),3000)});
    for(const[q,e]of[...cache].sort((x,y)=>x[1].used-y[1].used)){if(cache.size<=KEEP)break;if(!e.t||q===cur||q===next||q===need||q===k)continue;ren.getContext().deleteTexture(ren.properties.get(e.t).__webglTexture);ren.properties.remove(e.t);cache.delete(q)}
    return E}
  const put=(L,k)=>{const E=cache.get(k),p=pts[k];U[L].value=E.t;U[L.toLowerCase()].value.copy(p.c);U['R'+L.toLowerCase()].value.copy(p.r)};
  return{pts,cache,get cur(){return cur},get still(){return next<0},async warm(k){await get(k).go;return !!cache.get(k)?.t},
    // swap every surface between its painted look and the live photo
    set(v,groups){if(v===on)return;on=v;shell.visible=v;for(const g of groups)g.traverse(x=>{if(!x.isMesh)return;if(v){old.set(x,x.material);x.material=mat}else if(old.has(x))x.material=old.get(x)});if(!v){old.clear();cur=next=-1}},
    // want: the point to stand at; soon: points needed next. Returns the camera position, or null while the first photo loads.
    update(want,soon,p,size,dt){clock++;need=want;U.s.value.set(p.x,p.y,p.z,size);const W=get(want);if(W.t||cur<0)for(const k of soon.slice(0,KEEP-2))get(k);
      if(cur>=0)get(cur);if(cur<0){if(!W.t)return null;cur=want;put('A',cur);U.m.value=0}
      if(next<0&&want!==cur&&W.t){next=want;put('B',next);m=0;dur=o.calm?.01:Math.min(1.5,.65+.14*pts[cur].c.distanceTo(pts[next].c))}
      if(next>=0){get(next);m=Math.min(this.freeze||1,m+dt/dur);this.half=this.freeze&&m>=this.freeze;const e=m*m*(3-2*m);U.m.value=e;const q=pts[cur].c.clone().lerp(pts[next].c,e);if(m>=1){cur=next;next=-1;put('A',cur);U.m.value=0}return q}
      return pts[cur].c.clone()}}}
