// Room shape. Only if the 360° photos can't load are its surfaces painted from the prepared pictures (paint).
function PhotoView(T,ren,scene,o){
  const grp=new T.Group(),mats=[];grp.visible=false;scene.add(grp);
  async function page(i){const r=await fetch('bk/b'+i+(o.small?'s':'')+'.jpg');if(!r.ok)throw Error('surface '+r.status);const im=await createImageBitmap(await r.blob()),t=new T.Texture(im);
    t.flipY=false;t.anisotropy=Math.min(8,ren.capabilities.getMaxAnisotropy());t.needsUpdate=true;ren.initTexture(t);im.close?.();mats[i].map=t;mats[i].color.set(0xffffff);mats[i].needsUpdate=true}
  return{grp,pts:[],async paint(say){let n=0;say(0,mats.length);await Promise.all(mats.map((_,i)=>page(i).then(()=>say(++n,mats.length))))},async load(){const r=await fetch('ph/geo2.json');if(!r.ok)throw Error('geo '+r.status);const j=await r.json(),bin=atob(j.b),B=new Uint8Array(bin.length);for(let i=0;i<bin.length;i++)B[i]=bin.charCodeAt(i);
      for(let i=0;i<j.pages;i++)mats[i]=new T.MeshBasicMaterial({color:0xd3cfc7,side:T.DoubleSide});
      for(const c of j.c){const q=new Uint16Array(B.buffer,c.p,c.n*3),P=new Float32Array(c.n*3);for(let i=0;i<P.length;i++)P[i]=q[i]*j.sc+j.lo[i%3];const g=new T.BufferGeometry();g.setAttribute('position',new T.BufferAttribute(P,3));g.setAttribute('uv',new T.BufferAttribute(new Uint16Array(B.buffer,c.u,c.n*2),2,true));g.setIndex(new T.BufferAttribute(new Uint16Array(B.buffer,c.i,c.m),1));grp.add(new T.Mesh(g,mats[c.t]))}
      this.pts=j.pts.map(p=>({c:new T.Vector3(...p.c),r:new T.Matrix3().set(...p.r)}))
}}}

// Photo tour: the camera stands where the 360° photos were taken, so a still view is the original photo itself.
// Changing point is a quick fade between two such views, or a glide that blends both photos over the room shape, as Matterport does. The room shape only hides the drone behind furniture.
function TourView(T,ren,scene,PV,o){
  const FACE=o.face,FILE=FACE===2048?['t','']:FACE===1536?['m','']:['t','s'],KEEP=o.small?3:4,cache=new Map(),pts=PV.pts,cube=()=>{const t=new T.CubeTexture([0,0,0,0,0,0].map(()=>{const c=document.createElement('canvas');c.width=c.height=2;return c}));t.needsUpdate=true;return t},blank=cube();
  const U={A:{value:blank},a:{value:new T.Vector3()},Ra:{value:new T.Matrix3()},B:{value:blank},b:{value:new T.Vector3()},Rb:{value:new T.Matrix3()},m:{value:0},s:{value:new T.Vector4(0,0,0,.2)}};
  const mat=new T.ShaderMaterial({uniforms:U,side:T.DoubleSide,vertexShader:`varying vec3 w;void main(){vec4 p=vec4(position,1.);
#ifdef USE_INSTANCING
p=instanceMatrix*p;
#endif
p=modelMatrix*p;w=p.xyz;gl_Position=projectionMatrix*viewMatrix*p;}`,fragmentShader:`precision highp float;varying vec3 w;uniform samplerCube A,B;uniform vec3 a,b;uniform mat3 Ra,Rb;uniform float m;uniform vec4 s;
vec3 at(samplerCube t,vec3 c,mat3 R){vec3 l=(w-c)*R;return textureCube(t,vec3(l.x,l.z,l.y)).rgb;}
void main(){vec3 c=at(A,a,Ra);if(m>0.)c=mix(c,at(B,b,Rb),smoothstep(.15,.85,m));float z=s.z-w.z,d=length(w.xy-s.xy)/(s.w*(1.+z*.35));
if(z>.04)c*=1.-.34*exp(-d*d*1.6)*exp(-z*.55);gl_FragColor=vec4(c,1.);}`});
  const shell=new T.Mesh(new T.SphereGeometry(55,48,32),mat);shell.position.set(14,-9,1);shell.visible=false;scene.add(shell);
  let on=false,need=-1,cur=-1,clock=0,held=0,next=-1,m=0,dur=1;const old=new Map();
  async function upload(im){const g=ren.getContext(),C=g.TEXTURE_CUBE_MAP,x=g.createTexture(),st=ren.state,t=new T.CubeTexture(),bind=()=>{st.activeTexture(g.TEXTURE0);st.bindTexture(C,x);g.pixelStorei(g.UNPACK_FLIP_Y_WEBGL,false);g.pixelStorei(g.UNPACK_PREMULTIPLY_ALPHA_WEBGL,false);g.pixelStorei(g.UNPACK_ALIGNMENT,4)};
    bind();g.texStorage2D(C,Math.floor(Math.log2(FACE))+1,g.RGBA8,FACE,FACE);g.texParameteri(C,g.TEXTURE_MIN_FILTER,g.LINEAR_MIPMAP_LINEAR);g.texParameteri(C,g.TEXTURE_MAG_FILTER,g.LINEAR);g.texParameteri(C,g.TEXTURE_WRAP_S,g.CLAMP_TO_EDGE);g.texParameteri(C,g.TEXTURE_WRAP_T,g.CLAMP_TO_EDGE);
    for(let i=0;i<6;i++){bind();g.texSubImage2D(g.TEXTURE_CUBE_MAP_POSITIVE_X+i,0,0,0,g.RGBA,g.UNSIGNED_BYTE,im[i]);im[i].close?.();await new Promise(r=>setTimeout(r,16))}
    bind();g.generateMipmap(C);const p=ren.properties.get(t);p.__webglTexture=x;p.__webglInit=true;return t}
  function get(k){let E=cache.get(k);if(E){E.used=clock;return E}E={used:clock,t:null};cache.set(k,E);
    E.go=(async()=>{const r=await fetch('ph/'+FILE[0]+k+FILE[1]+'.jpg');if(!r.ok)throw Error('photo '+r.status);const f=await createImageBitmap(await r.blob()),im=await Promise.all([0,1,2,3,4,5].map(i=>createImageBitmap(f,i%3*FACE,(i/3|0)*FACE,FACE,FACE)));f.close?.();E.t=await upload(im)})().catch(e=>{console.error(e);setTimeout(()=>cache.delete(k),3000)});
    for(const[q,e]of[...cache].sort((x,y)=>x[1].used-y[1].used)){if(cache.size<=KEEP)break;if(!e.t||q===cur||q===next||q===need||q===k)continue;ren.getContext().deleteTexture(ren.properties.get(e.t).__webglTexture);ren.properties.remove(e.t);cache.delete(q)}
    return E}
  const put=k=>{U.A.value=cache.get(k).t;U.a.value.copy(pts[k].c);U.Ra.value.copy(pts[k].r);cur=k;held=0;next=-1;U.m.value=0};
  return{pts,cache,get cur(){return cur},get moving(){return next>=0},glide:false,async warm(k){await get(k).go;return !!cache.get(k)?.t},
    // Elevator door: the two panels slide apart carrying their own piece of the photo, and a plain steel cab shows behind them.
    // P: lower corner, X: along the wall, N: out of the wall, W and H: size, S: where the panels meet.
    gate(P,X,N,W,H,S){const p=P.clone().addScaledVector(N,.004),q=[p,p.clone().addScaledVector(X,W),p.clone().addScaledVector(X,W).setZ(P.z+H),p.clone().setZ(P.z+H)],G=new T.BufferGeometry().setFromPoints([q[0],q[1],q[2],q[0],q[2],q[3]]),
      M=new T.ShaderMaterial({side:T.DoubleSide,depthFunc:T.AlwaysDepth,extensions:{fragDepth:true},uniforms:{A:U.A,a:U.a,Ra:U.Ra,o:{value:0},P:{value:p},X:{value:X},N:{value:N},W:{value:new T.Vector3(W,H,S)}},vertexShader:'varying vec3 w;void main(){w=position;gl_Position=projectionMatrix*viewMatrix*vec4(position,1.);}',fragmentShader:`precision highp float;varying vec3 w;uniform samplerCube A;uniform vec3 a,P,X,N,W;uniform mat3 Ra;uniform float o;
vec3 at(vec3 q){vec3 l=(q-a)*Ra;return textureCube(A,vec3(l.x,l.z,l.y)).rgb;}
void main(){float x=dot(w-P,X),l=W.z,r=W.x-W.z;gl_FragDepthEXT=gl_FragCoord.z;if(x<=l*(1.-o)){gl_FragColor=vec4(at(w+X*(l*o)),1.);return;}if(x>=l+r*o){gl_FragColor=vec4(at(w-X*(r*o)),1.);return;}
vec3 d=w-cameraPosition,e=vec3(x,w.z-P.z,0.),v=vec3(dot(d,X),d.z,-dot(d,N));float D=1.45,g=.28;
float tx=v.x>0.?(W.x+g-e.x)/v.x:(-g-e.x)/min(v.x,-1e-4),ty=v.y>0.?(2.3-e.y)/v.y:-e.y/min(v.y,-1e-4),tz=D/max(v.z,1e-4),t=min(min(tx,ty),tz);vec3 h=e+v*t;vec3 c;
float lit=.62+.38*smoothstep(0.,2.3,h.y);float ao=smoothstep(0.,.35,h.y)*.25+.75;
if(t==ty){c=v.y>0.?vec3(.97,.97,.94)*(.55+.6*smoothstep(.55,.2,abs(h.x-W.x*.5))):vec3(.30,.30,.31)*(.75+.25*smoothstep(0.,D,h.z));}
else{float s=t==tz?h.x:h.z;float n=fract(sin(floor(s*420.)*12.99)*43758.5);c=vec3(.70,.71,.72)*(t==tz?1.:.86)*lit*ao*(.97+.05*n);float b=abs(h.y-.92);if(b<.022)c=vec3(.88)-b*14.;else if(h.y<.92&&h.y>.84)c*=.82;float j=abs(fract(s/.62+.5)-.5)*.62;c*=.72+.28*smoothstep(.003,.012,j);}
c*=.93;gl_FragDepthEXT=.99999;gl_FragColor=vec4(c,1.);}`}),m=new T.Mesh(G,M);m.renderOrder=1;m.visible=false;m.frustumCulled=false;scene.add(m);return m},
    // swap every surface between its painted look and the live photo
    set(v,groups){if(v===on&&!v)return;on=v;shell.visible=v;for(const g of groups)g.traverse(x=>{if(!x.isMesh)return;if(v){if(x.material!==mat){old.set(x,x.material);x.material=mat}}else if(old.has(x))x.material=old.get(x)});if(!v){old.clear();cur=next=-1;U.m.value=0}},
    // want: the point to stand at; soon: points needed next. cut() runs just before a change of point, while the old view is still set up.
    // Returns the camera position, or null while the first photo loads.
    update(want,soon,p,size,dt,cut){clock++;held+=dt;need=want;U.s.value.set(p.x,p.y,p.z,size);const W=get(want);if(W.t||cur<0)for(const k of soon.slice(0,KEEP-2))get(k);
      if(cur>=0)get(cur);if(cur<0){if(!W.t)return null;put(want)}else if(next<0&&want!==cur&&W.t&&held>1.1){if(this.glide&&!o.calm&&o.open(pts[cur].c,pts[want].c)){next=want;m=0;dur=Math.min(1.3,.6+.12*pts[cur].c.distanceTo(pts[next].c));U.B.value=W.t;U.b.value.copy(pts[next].c);U.Rb.value.copy(pts[next].r)}else{cut();put(want)}}
      if(next>=0){get(next);m=Math.min(1,m+dt/dur);if(m>=1)put(next);else{const e=m*m*(3-2*m);U.m.value=e;return pts[cur].c.clone().lerp(pts[next].c,e)}}
      return pts[cur].c.clone()}}}
