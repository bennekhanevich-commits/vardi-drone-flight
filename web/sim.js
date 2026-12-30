{
const $=i=>document.getElementById(i),T=THREE,V=(x,y,z)=>new T.Vector3(x,y,z),clamp=(x,a,b)=>Math.min(b,Math.max(a,x));
const ROOMS={r2:'חדר 2',legs:'Desk legs',shakuf:'חדר שקוף',art:'חדר אמנות',r4:'חדר 4',r3:'חדר 3',r1:'חדר 1'},STOPS=Object.keys(ROOMS);
const POLY={r2:[[-.2,-2.8],[3.8,-7.6],[8,-4],[4.7,.1]],r1:[[-3.1,.5],[3.1,5.8],[5.8,2.3],[5.1,1.8],[-.2,-2.7]],shakuf:[[17.7,-17.6],[22.2,-17.6],[23.8,-22.2],[17.7,-22.2]],art:[[6.1,-16.4],[16.1,-17.5],[16.1,-18.5],[17.4,-22.1],[6.1,-22.1]],r4:[[26.9,-15],[32,-15],[32,-22.2],[28.2,-22.2],[26.5,-17]],r3:[[1.2,-13.7],[5.8,-13.7],[5.8,-22.1],[1.2,-22.1]]};
const inside=(p,x,y)=>{let c=false;for(let i=0,j=p.length-1;i<p.length;j=i++)if((p[i][1]>y)!==(p[j][1]>y)&&x<(p[j][0]-p[i][0])*(y-p[i][1])/(p[j][1]-p[i][1])+p[i][0])c=!c;return c};
const touch=matchMedia('(pointer:coarse)').matches,mem=navigator.deviceMemory||8,small=touch||mem<8;
// photo size: full on computers, medium on phones and tablets, small on weak ones or after a flight that ended in a crash
let crashed=false;try{crashed=localStorage.getItem('vardi-run')==='1';localStorage.removeItem('vardi-run')}catch{}
const face=!small?2048:mem<4||crashed?1024:1536;
const lab=(id,wide,narrow=wide)=>{const e=$(id),l=e.querySelector('.lb');if(e.dataset.t===wide+narrow)return;e.dataset.t=wide+narrow;l.replaceChildren(...(wide===narrow?[wide]:[['w',wide],['n',narrow]].map(([c,t])=>{const s=document.createElement('span');s.className=c;s.textContent=t;return s})));e.setAttribute('aria-label',wide)};
const icon=(id,d)=>{const p=$(id).querySelector('path');if(p.getAttribute('d')!==d)p.setAttribute('d',d)};
const calm=matchMedia('(prefers-reduced-motion:reduce)').matches;
// desk row frame: u along the hallway wall, v away from it
const A=[8,0],DU=[.6526,-.7577],DV=[-.7577,-.6526],desk=(u,v,z)=>V(A[0]+u*DU[0]+v*DV[0],A[1]+u*DU[1]+v*DV[1],z);
const LEGS=[];for(const [a,b] of [[1.67,2.88],[2.88,4.1],[4.1,5.32],[5.32,6.55],[6.55,7.77]])LEGS.push([a+.06,1],[b-.06,-1]);
let ren,scene=new T.Scene(),cam=new T.PerspectiveCamera(70,1,.03,120),mats=[],drone,props=[],grid,route,ready=false;
const light=new T.Group(),hd=new T.Group(),legG=new T.Group();let PV=null,TV=null;const TS=[];scene.add(light,hd,legG);hd.visible=false;cam.up.set(0,0,1);scene.background=new T.Color(0x0d86ad);
scene.add(new T.HemisphereLight(0xffffff,0x99a0b0,1));const sun=new T.DirectionalLight(0xffffff,.5);sun.position.set(3,-5,9);scene.add(sun);
let S={mode:'menu',d:DRONES[4],s:0,t:0,cam:'tour',x1:1,paused:false,manual:false,done:{},hits:0,p:V(3.95,-3.5,.05),yaw:1.57,vel:V(0,0,0),trail:[]};
const seg=(a,b,r,m)=>{const L=a.distanceTo(b),o=new T.Mesh(new T.CylinderGeometry(r,r,L,32),m);o.position.copy(a).lerp(b,.5);o.quaternion.setFromUnitVectors(V(0,1,0),b.clone().sub(a).normalize());return o};
function legs(){const g=new T.MeshLambertMaterial({color:0xb4b7bb}),k=new T.MeshLambertMaterial({color:0x22242a}),c=new T.MeshLambertMaterial({color:0x74787f});
  for(const [u,s] of LEGS){for(const v of [.07,.6]){legG.add(seg(desk(u,v,.8),desk(u,v,1.48),.024,g),seg(desk(u,v,1.47),desk(u,v,1.51),.026,k));
      const f=v<.3?.24:.43;for(const t of[.14,.8])legG.add(seg(desk(u+s*.3*t,v+(f-v)*t,.83),desk(u+s*.3*(t+.13),v+(f-v)*(t+.13),.83),.027,c));legG.add(seg(desk(u,v,.8),desk(u,v,.86),.03,c))}
    const bend=new T.CurvePath(),q=[[0,.07],[.27,.223],[.3,.27],[.3,.4],[.27,.447],[0,.6]].map(([x,v])=>desk(u+s*x,v,.83));bend.add(new T.LineCurve3(q[0],q[1]));bend.add(new T.QuadraticBezierCurve3(q[1],desk(u+s*.3,.24,.83),q[2]));bend.add(new T.LineCurve3(q[2],q[3]));bend.add(new T.QuadraticBezierCurve3(q[3],desk(u+s*.3,.43,.83),q[4]));bend.add(new T.LineCurve3(q[4],q[5]));
    legG.add(new T.Mesh(new T.TubeGeometry(bend,90,.02,20),g))}}
// free-standing chairs are modelled: same place, direction, size and colour as in the scan
async function seats(to){const r=await fetch('ph/chairs.json');if(!r.ok)throw Error('chairs '+r.status);const L=await r.json(),bars=[],pads=[],tint=[];
  const pad=(w,h,t,bend)=>{const s=new T.Shape(),R=.07,x=w/2,y=h/2;s.moveTo(-x+R,-y);s.lineTo(x-R,-y);s.quadraticCurveTo(x,-y,x,-y+R);s.lineTo(x,y-R);s.quadraticCurveTo(x,y,x-R,y);s.lineTo(-x+R,y);s.quadraticCurveTo(-x,y,-x,y-R);s.lineTo(-x,-y+R);s.quadraticCurveTo(-x,-y,-x+R,-y);
    const g=new T.ExtrudeGeometry(s,{depth:t,bevelSize:.012,bevelThickness:.012,bevelSegments:3,curveSegments:6});g.translate(0,0,-t/2);const p=g.attributes.position;for(let i=0;i<p.count;i++)p.setZ(i,p.getZ(i)+bend*p.getX(i)*p.getX(i));g.computeVertexNormals();return g};
  const seat=pad(.42,.42,.028,.25),back=pad(.42,.27,.022,.7),Z=V(0,0,1);
  for(const{c,y,b,t,k,p:pale}of L){const n0=bars.length,a=V(Math.cos(y),Math.sin(y),0),o=V(-a.y,a.x,0),at=(p,q,z)=>V(c[0],c[1],0).addScaledVector(a,p).addScaledVector(o,q).setZ(z),z=c[2]-.02,bh=Math.min(t-.02,c[2]+.46);
    pads.push([seat,new T.Matrix4().makeBasis(o,a,Z.clone()).setPosition(at(0,0,z)),k]);
    const up=a.clone().multiplyScalar(.14).add(Z).normalize(),n=new T.Vector3().crossVectors(o,up).normalize();pads.push([back,new T.Matrix4().makeBasis(o,up,n.negate()).multiply(new T.Matrix4().makeScale(1,1,1)).setPosition(at(b,0,bh-.14)),k]);
    for(const q of[-.185,.185]){bars.push([at(-.17,q,z-.02),at(-.21,q*1.08,.005)],[at(.17,q,z-.02),at(.23,q*1.08,.005)],[at(-.17,q,z-.022),at(.17,q,z-.022)],[at(.17,q*.8,z-.022),at(b+.012,q*.8,z+.06)],[at(b+.012,q*.8,z+.06),at(b+.02,q*.8,bh-.1)])}bars.push([at(-.17,-.185,z-.022),at(-.17,.185,z-.022)]);if(pale)for(let i=n0;i<bars.length;i++)bars[i].pale=1}
  const tr=await fetch('ph/tables.json');if(tr.ok)for(const[x,y,w]of await tr.json()){const a=V(Math.cos(w),Math.sin(w),0),o=V(-a.y,a.x,0),at=(p,q,z)=>V(x,y,0).addScaledVector(a,p).addScaledVector(o,q).setZ(z);for(const e of[-.5,.5])for(const b of[[at(e,-.24,.02),at(e,.24,.02)],[at(e,.1,.02),at(e,.1,.69)],[at(e,.13,.02),at(e,.13,.69)]]){b.pale=1;b.w=1.6;bars.push(b)}const b=[at(-.5,.11,.66),at(.5,.11,.66)];b.pale=1;bars.push(b)}
  for(const g of[seat,back]){const l=pads.filter(p=>p[0]===g),I=new T.InstancedMesh(g,new T.MeshLambertMaterial({side:T.DoubleSide}),l.length);l.forEach((p,i)=>{I.setMatrixAt(i,p[1]);I.setColorAt(i,new T.Color(...p[2].map(v=>Math.min(1,v/255*1.05))))});I.frustumCulled=false;to.add(I)}
  const I=new T.InstancedMesh(new T.CylinderGeometry(.011,.011,1,8),new T.MeshLambertMaterial(),bars.length),dk=new T.Color(0x2b2d33),pl=new T.Color(0xa9abb0),M=new T.Matrix4(),Q=new T.Quaternion(),up=V(0,1,0);
  bars.forEach((x,i)=>{const[a,b]=x,k=x.w||1,d=b.clone().sub(a),l=d.length();M.compose(a.clone().add(b).multiplyScalar(.5),Q.setFromUnitVectors(up,d.normalize()),V(k,l,k));I.setMatrixAt(i,M);I.setColorAt(i,x.pale?pl:dk)});I.frustumCulled=false;to.add(I)}
// the two service carts: measured from the scan, built as solid shapes
async function carts(to){const r=await fetch('ph/carts.json');if(!r.ok)throw Error('carts '+r.status);const L=await r.json(),dk=new T.MeshLambertMaterial({color:0x4b4b50}),md=new T.MeshLambertMaterial({color:0x66666b}),lap=new T.MeshLambertMaterial({color:0x8b8b90});
  L.forEach((c,n)=>{const G=new T.Group(),l=c.l,w=c.w,bx=(x,y,z,a,b,h,m=dk)=>{const o=new T.Mesh(new T.BoxGeometry(a,b,h),m);o.position.set(x,y,z);G.add(o);return o};
    for(const[z,h]of[[.15,.09],[.69,.1]]){bx(l/2,w/2,z,l-.02,w-.02,.02,md);bx(l/2,.012,z+h/2-.02,l,.024,h);bx(l/2,w-.012,z+h/2-.02,l,.024,h);bx(.012,w/2,z+h/2-.02,.024,w,h);bx(l-.012,w/2,z+h/2-.02,.024,w,h)}
    for(const x of[.05,l-.05])for(const y of[.035,w-.035]){bx(x,y,.42,.085,.05,.5);const o=new T.Mesh(new T.CylinderGeometry(.05,.05,.03,20),md);o.position.set(x,y,.052);G.add(o)}
    const e=c.h>0?l:0,s=c.h>0?1:-1,cv=new T.CatmullRomCurve3([V(e,.07,.72),V(e+s*.07,.08,.86),V(e+s*.1,.16,.95),V(e+s*.11,w/2,.97),V(e+s*.1,w-.16,.95),V(e+s*.07,w-.08,.86),V(e,w-.07,.72)]);G.add(new T.Mesh(new T.TubeGeometry(cv,40,.02,10),dk));bx(e+s*.05,w/2,.84,.09,.07,.24);
    if(n===0){for(const[x,y,a,k]of[[.62,.3,.2,3],[.32,.4,-.12,2]])for(let i=0;i<k;i++)bx(x+i*.008,y-i*.006,.712+i*.021,.34,.24,.018,lap).rotation.z=a+i*.05}
    G.position.set(c.o[0],c.o[1],0);G.rotation.z=c.y;to.add(G)})}
function buildDrone(d){if(drone){scene.remove(drone);drone.traverse(o=>o.geometry?.dispose())}drone=new T.Group();props=[];const w=d.w/100,r=w*.235,o=w/2-r,h=w*.16;
  const body=new T.MeshPhongMaterial({color:d.color,shininess:55,specular:0x555555}),dark=new T.MeshPhongMaterial({color:0x24262d,shininess:40,specular:0x444444}),blur=new T.MeshBasicMaterial({color:0x30343c,transparent:true,opacity:.28,side:T.DoubleSide,depthWrite:false});
  const b=new T.Mesh(new T.SphereGeometry(.5,64,40),body);b.scale.set(w*.52,w*.25,h);drone.add(b);
  const top=new T.Mesh(new T.SphereGeometry(.5,48,32),dark);top.scale.set(w*.3,w*.16,h*.5);top.position.set(-w*.04,0,h*.34);drone.add(top);const lens=new T.Mesh(new T.CylinderGeometry(w*.03,w*.034,w*.03,40),new T.MeshPhongMaterial({color:0x0a0c14,shininess:120,specular:0x88aaff}));lens.rotation.z=-Math.PI/2;lens.position.set(w*.3,0,-h*.12);drone.add(lens);const c=new T.Mesh(new T.SphereGeometry(w*.055,32,24),dark);c.position.set(w*.25,0,-h*.12);drone.add(c);
  for(const x of[1,-1])for(const y of[1,-1]){const e=V(x*o,y*o,h*.25);drone.add(seg(V(x*w*.08,y*w*.05,0),e,w*.022,d.guard?dark:body),seg(V(x*o,y*o,-h*.25),V(x*o,y*o,h*.45),w*.035,dark));
    const P=new T.Group();P.position.set(x*o,y*o,h*.5);P.add(new T.Mesh(new T.CircleGeometry(r*.96,64),blur));for(const k of[1,-1]){const bl=new T.Mesh(new T.SphereGeometry(.5,32,12),dark);bl.scale.set(r*.92,r*.17,r*.03);bl.position.x=k*r*.47;bl.rotation.x=k*.2;P.add(bl)}P.add(new T.Mesh(new T.SphereGeometry(r*.09,24,16),dark));drone.add(P);props.push(P);
    if(d.guard){const G=new T.Mesh(new T.TorusGeometry(r*.97,w*.014,16,96),body);G.position.copy(P.position);drone.add(G)}
    const l=new T.Mesh(new T.SphereGeometry(w*.02,20,14),new T.MeshBasicMaterial({color:x>0?0xff3344:0x33ff77}));l.position.set(x*o,y*o,-h*.3);drone.add(l)}
  scene.add(drone)}
// collision grid, 8 cm, made from the scan's own triangles
const N=[460,370,36],C=.08,O=[-4,-25,-.12],cell=(x,y,z)=>{const i=(x-O[0])/C|0,j=(y-O[1])/C|0,k=(z-O[2])/C|0;return x<O[0]||y<O[1]||z<O[2]||i>=N[0]||j>=N[1]||k>=N[2]?-1:(i*N[1]+j)*N[2]+k};
function rasterise(P,I,grid){for(let t=0;t<I.length;t+=3){const a=I[t]*3,b=I[t+1]*3,c=I[t+2]*3,e=(p,q)=>Math.hypot(P[p]-P[q],P[p+1]-P[q+1],P[p+2]-P[q+2]),n=Math.max(1,Math.ceil(Math.max(e(a,b),e(b,c),e(a,c))/.06));
  for(let i=0;i<=n;i++)for(let j=0;i+j<=n;j++){const u=i/n,v=j/n,w=1-u-v,q=cell(P[a]*w+P[b]*u+P[c]*v,P[a+1]*w+P[b+1]*u+P[c+1]*v,P[a+2]*w+P[b+2]*u+P[c+2]*v);if(q>=0)grid[q]=1}}}
const WALLS=[[9.7,-5.65,12,-8.3],[10.2,-13.7,12.3,-13.7],[8.5,-4.3,9.4,-5.2],[14.3,-11.1,15,-11.8],[22.5,-17.1,26.2,-16.8]];
function wall(x0,y0,x1,y1){for(let i=0;i<=200;i++)for(let z=0;z<2.7;z+=.07){const q=cell(x0+(x1-x0)*i/200,y0+(y1-y0)*i/200,z);if(q>=0)grid[q]=1}}
function hit(p,d){const r=Math.max(.05,d.w/200);if(p.z<.06||p.z>2.52)return true;
  let floor=false;for(const[x,y]of[[0,0],[.4,0],[-.4,0],[0,.4],[0,-.4],[.8,0],[-.8,0],[0,.8],[0,-.8]])for(let z=-.1;z<.9;z+=C){const q=cell(p.x+x,p.y+y,z);if(q>=0&&grid[q])floor=true}
  if(!floor)return true;
  for(let x=-r;x<=r+.001;x+=r/Math.ceil(r/C))for(let y=-r;y<=r+.001;y+=r/Math.ceil(r/C))if(x*x+y*y<=r*r*1.02)for(const z of[-.03,.04]){const q=cell(p.x+x,p.y+y,p.z+z);if(q<0||grid[q])return true}
  if(p.z>.78&&p.z<1.55)for(const[u]of LEGS)for(const v of[.07,.6]){const l=desk(u,v,0);if(Math.hypot(p.x-l.x,p.y-l.y)<r+.025)return true}
  return false}
// the overview leaves out scraps the scanner caught outside the walls; collisions still use everything
let foot=null;function trim(P,I){if(!foot)return I;const o=[],f=foot;for(let t=0;t<I.length;t+=3){const a=I[t]*3,b=I[t+1]*3,c=I[t+2]*3,x=((P[a]+P[b]+P[c])/3-f.o[0])/f.c|0,y=((P[a+1]+P[b+1]+P[c+1])/3-f.o[1])/f.c|0,q=x*f.h+y;if(x>=0&&y>=0&&x<f.w&&y<f.h&&f.m[q>>3]>>(q&7)&1)o.push(I[t],I[t+1],I[t+2])}return new Uint16Array(o)}
async function load(){
  let done=0;const say=(t,p)=>{$('go').textContent=t;if(p>done){done=p;$('go').style.setProperty('--p',Math.round(p*100)+'%')}},r=await fetch('mesh.json');if(!r.ok)throw Error('mesh '+r.status);
  let raw;if(r.body){const rd=r.body.getReader(),bits=[];let n=0;for(;;){const{done,value}=await rd.read();if(done)break;bits.push(value);n+=value.length;say('Loading the scan… '+(n/1e6).toFixed(1)+' MB',.05+.35*Math.min(1,n/1.6e6))}raw=await new Blob(bits).text()}else raw=await r.text();
  const m=JSON.parse(raw);route=await(await fetch('route.json')).json();
  try{const f=await(await fetch('ph/foot.json')).json();f.m=Uint8Array.from(atob(f.b),c=>c.charCodeAt(0));foot=f}catch(e){console.error(e)}
  const bin=atob(m.b),B=new Uint8Array(bin.length);for(let i=0;i<bin.length;i++)B[i]=bin.charCodeAt(i);
  grid=new Uint8Array(N[0]*N[1]*N[2]);let left=6;const L=new T.TextureLoader();
  await Promise.all([0,1,2,3,4,5].map(i=>new Promise((ok,no)=>L.load('tex'+i+'.jpg',t=>{t.anisotropy=Math.min(8,ren.capabilities.getMaxAnisotropy());mats[i]=new T.MeshBasicMaterial({map:t,side:T.FrontSide});say('Loading textures… '+(--left)+' left',.7-left*.045);ok()},undefined,()=>no(Error('texture '+i))))));
  for(const c of m.c){const q=new Uint16Array(B.buffer,c.p,c.n*3),P=new Float32Array(c.n*3);for(let i=0;i<P.length;i++)P[i]=q[i]*m.sc+m.lo[i%3];
    const I=new Uint16Array(B.buffer,c.i,c.m),g=new T.BufferGeometry();g.setAttribute('position',new T.BufferAttribute(P,3));g.setAttribute('uv',new T.BufferAttribute(new Uint16Array(B.buffer,c.u,c.n*2),2,true));g.setIndex(new T.BufferAttribute(trim(P,I),1));light.add(new T.Mesh(g,mats[c.t]));rasterise(P,I,grid)}
  for(const w of WALLS)wall(...w);
  legs();plan();prep();
  try{PV=PhotoView(T,ren,scene,{small:small||ren.capabilities.maxTextureSize<4096});say('Loading the rooms…',.72);await PV.load();await Promise.all([seats(PV.grp),carts(PV.grp)]).catch(e=>console.error(e));
    try{const r=await fetch('ph/tour.json');if(!r.ok)throw Error('tour '+r.status);for(const[k,n]of await r.json())for(let i=0;i<n;i++)TS.push(k);say('Loading the first 360° photo…',.88);const v=TourView(T,ren,scene,PV,{small,face,calm,open:clear});if(!await v.warm(TS[0]))throw Error('no photo');TV=v}catch(e){console.error(e);TV=null;S.cam='chase';await PV.paint((n,m)=>say('Loading the rooms… '+n+' of '+m))}}catch(e){console.error(e);PV=null}
  ready=true;$('go').disabled=false;say('Take off from חדר 2',1);detail();high().catch(e=>{console.error(e);HD.state='off';detail()})}
// ---- high-polygon scan: loads behind the light one, then takes over
const BASE=small?512:1024;
const HD={state:'wait',tris:0,part:0,tiles:[],busy:0},tl=new T.TextureLoader(),rest=()=>new Promise(r=>setTimeout(r));
const blobs=[],setup=t=>{t.flipY=false;t.anisotropy=Math.min(8,ren.capabilities.getMaxAnisotropy());t.needsUpdate=true;return t};
const load1=u=>new Promise((ok,no)=>tl.load(u,t=>ok(setup(t)),undefined,()=>no(Error('texture'))));
// z 2048 is its own file; 1024 comes from the bundles; phones start from a 512 copy of that
async function tex(i,z){if(z===2048)return load1('hd/t'+i+'.jpg');const u=URL.createObjectURL(blobs[i]);try{const t=await load1(u);if(z===1024)return t;const c=document.createElement('canvas');c.width=c.height=z;c.getContext('2d').drawImage(t.image,0,0,z,z);return setup(new T.CanvasTexture(c))}finally{URL.revokeObjectURL(u)}}
async function high(){const get=async u=>{const r=await fetch(u);if(!r.ok)throw Error(u+' '+r.status);return r.json()},ix=await get('hd/index.json'),fresh=new Uint8Array(grid.length),all=ix.tiles+ix.geo;let n=0;const tickUp=()=>{HD.part=++n/all;detail()};
  HD.tris=ix.tris;const own=[];let next=0;
  const bytes=s=>{const b=atob(s),B=new Uint8Array(b.length);for(let i=0;i<b.length;i++)B[i]=b.charCodeAt(i);return B};
  await Promise.all([0,1].map(async()=>{while(next<8){const list=await get('hd/b'+next+++'.json');for(const q of list){const i=q.i;blobs[i]=new Blob([bytes(q.b)],{type:'image/jpeg'});const t=await tex(i,BASE);own[i]=new T.MeshBasicMaterial({map:t,side:T.FrontSide});HD.tiles[i]={m:own[i],base:t,near:null,lo:ix.box[i][0],hi:ix.box[i][1]};tickUp()}}}));
  for(let k=0;k<ix.geo;k++){const f=await get('hd/g'+k+'.json'),bin=atob(f.b),B=new Uint8Array(bin.length);for(let i=0;i<bin.length;i++)B[i]=bin.charCodeAt(i);
    for(const c of f.c){const q=new Uint16Array(B.buffer,c.p,c.n*3),P=new Float32Array(c.n*3);for(let i=0;i<P.length;i++)P[i]=q[i]*ix.sc+ix.lo[i%3];const I=new Uint16Array(B.buffer,c.i,c.m),g=new T.BufferGeometry();g.setAttribute('position',new T.BufferAttribute(P,3));g.setAttribute('uv',new T.BufferAttribute(new Uint16Array(B.buffer,c.u,c.n*2),2,true));g.setIndex(new T.BufferAttribute(trim(P,I),1));hd.add(new T.Mesh(g,own[c.t]));rasterise(P,I,fresh);await rest()}
    tickUp()}
  for(const m of own){ren.initTexture(m.map);await rest()}
  grid=fresh;for(const w of WALLS)wall(...w);plan();mats.push(...own);HD.state='on';detail()}
let photo=true;
function detail(){const tr=!!TV&&S.mode==='fly'&&(S.cam==='tour'||S.cam==='eyes');TV?.set(tr,[PV.grp,legG]);const on=HD.state==='on',p=!!PV&&(photo||tr)&&S.mode==='fly'&&S.cam!=='above';if(PV)PV.grp.visible=p;scene.background.set(p?0xd3cfc7:0x0d86ad);hd.visible=on&&!p;light.visible=!on&&!p;$('det').hidden=!PV||!!TV;$('mv').hidden=!tr||calm;lab('mv','Moves: '+(TV?.glide?'glide':'fade'));$('det').disabled=S.cam==='above'||tr;lab('det',photo?'View: photo':'View: 3D scan');$('poly').textContent=TV?'You see the original 360° photos, from the points where they were taken.':PV?'Rooms are drawn from the 360° photos taken at 35 points on this floor.':'The 360° photos didn’t load, so this shows the plain 3D scan.'}
$('det').onclick=()=>{photo=!photo;detail()};
// route with per-drone height and speed profile
let R=[];
function prep(){const d=S.d,over=fit(d).over,p=route.p.map(q=>V(q[0],q[1],q[2])),n=p.length,lift=route.t.map(t=>over&&t==='legs'?1:0);
  R=p.map((q,i)=>{let k=0,m=0;for(let j=-14;j<=14;j++){const w=15-Math.abs(j);k+=w*Math.max(...lift.slice(clamp(i+j-6,0,n),clamp(i+j+7,1,n)),0);m+=w}k/=m;q.z+=k*.84;q.x+=DV[0]*k*.14;q.y+=DV[1]*k*.14;return q});
  R.v=R.map((q,i)=>{const a=R[clamp(i-5,0,n-1)],b=R[clamp(i+5,0,n-1)],x=q.x-a.x,y=q.y-a.y,X=b.x-q.x,Y=b.y-q.y,c=(x*X+y*Y)/(Math.hypot(x,y)*Math.hypot(X,Y)||1);return d.v*(route.t[i]==='legs'?(over?.75:.5):1)*clamp(.35+.65*(c-.4)/.6,.35,1)*clamp(Math.min(i,n-1-i)/8,.2,1)});
  for(let i=1;i<n;i++)R.v[i]=Math.min(R.v[i],R.v[i-1]+.04);for(let i=n-2;i>=0;i--)R.v[i]=Math.min(R.v[i],R.v[i+1]+.05)}
const at=s=>{const i=clamp(s*10,0,R.length-1),k=Math.floor(i);return R[k].clone().lerp(R[Math.min(k+1,R.length-1)],i-k)},tagAt=s=>route.t[clamp(Math.round(s*10),0,R.length-1)];
// ---- menu
let picked=null,keep=null;
const gapPic=d=>{const s=1.6,x=58,g=GAP*s/2,w=Math.min(d.w*s/2,57),f=fit(d),y=20;return `<svg class="gap ${f.c}" viewBox="0 0 116 40" aria-hidden="true"><path d="M${x-g-2} 2V38M${x+g+2} 2V38" stroke="#9a9da5" stroke-width="4"/><path d="M${x-w} ${y-3}H${x-w*.12}M${x+w*.12} ${y-3}H${x+w}" stroke="currentColor" stroke-width="3" stroke-linecap="round"/><rect x="${x-w*.4}" y="${y-2}" width="${w*.8}" height="7" rx="3.5" fill="currentColor"/></svg>`};
function menu(){const r=suggest($('q').value);if(keep&&keep.q===$('q').value)r.list=keep.list;$('tip').textContent=r.tip;if(!r.list.some(d=>picked&&d.name===picked.name))picked=r.list[0];
  $('list').replaceChildren(...r.list.map(d=>{const li=document.createElement('li'),b=document.createElement('button'),f=fit(d),n=document.createElement('span'),s=document.createElement('small');b.type='button';b.innerHTML=gapPic(d);n.textContent=d.name;s.textContent=d.w+' cm wide'+(d.g?', '+d.g+' g':'')+'. ';const e=document.createElement('span');e.className=f.c;e.textContent=f.t;s.append(e);b.prepend(n,s);b.setAttribute('aria-pressed',d.name===picked.name);b.onclick=()=>{picked=d;menu()};li.append(b);return li}));
  $('ask').hidden=!(sample&&$('q').value.trim())}
let sample=null,ac=null;
$('q').oninput=()=>{picked=null;$('ans').hidden=true;ac?.abort();menu();save()};
$('q').onkeydown=e=>{if(e.key==='Enter'&&ready)launch()};
$('ask').onclick=async()=>{const q=$('q').value.trim();ac?.abort();const me=ac=new AbortController();$('ans').hidden=false;$('ans').textContent='Thinking…';$('ask').disabled=true;
  try{const r=await sample.json('A player is choosing a drone for an indoor school flight simulation. Route: hover at 70 cm, pass doorways about 80 cm wide, fly between rows of upturned desk legs with a clear gap of '+GAP+' cm, then tour classrooms. The player typed: '+JSON.stringify(q.slice(0,200))+'. Reply with JSON only: {"name":string,"width_cm":number (approximate width in flight including propellers),"weight_g":number or null,"advice":string}. "name" is the drone they mean, or the best one for what they describe. "advice" is at most 45 words, in the language they typed in: whether it suits the route and one alternative. Do not invent a model you do not recognise; say so in advice.',{signal:me.signal});
    if(me!==ac)return;const w=Number(r.width_cm);$('ans').textContent=String(r.advice||'');
    if(r.name&&w>=4&&w<=150){picked={name:String(r.name).slice(0,40),w:Math.round(w),g:Number(r.weight_g)||null,v:1.6,tags:'',color:'#0d86ad',guard:0};const known=DRONES.find(d=>d.name.toLowerCase()===picked.name.toLowerCase());if(known)picked=known;keep={q:$('q').value,list:[picked,...suggest(q).list.filter(d=>d.name!==picked.name)].slice(0,5)};menu()}}
  catch(e){if(e.name!=='AbortError'&&me===ac){$('ans').textContent=e.code==='rate_limited'?'Claude is busy. Try again in a minute; the list above still works.':'Claude can’t answer here. The list above still works.';if(e.code==='not_granted')sample=null}}
  finally{$('ask').disabled=false}};
(async()=>{try{sample=await window.claude?.use?.('sample')||null}catch{}menu()})();
// ---- flight
const msg=(t,ms=3500)=>{$('msg').textContent=t;$('msg').hidden=false;clearTimeout(msg.t);msg.t=setTimeout(()=>$('msg').hidden=true,ms)};
function launch(){S.d=picked||DRONES[4];prep();buildDrone(S.d);Object.assign(S,{mode:'fly',s:0,t:0,phase:'up',manual:false,done:{},hits:0,paused:false,yaw:1.57,trail:[],camP:null});S.p.copy(R[0]);S.p.z=.05;S.vel.set(0,0,0);
  $('start').hidden=true;$('hud').hidden=false;$('q').blur();S.look=null;S.zoom=1;more(false);awake(true);ui();detail();try{localStorage.setItem('vardi-run','1');if(!localStorage.getItem('vardi-hint'))setTimeout(()=>{if(S.mode==='fly'&&!S.manual){msg(touch?'Drag to look around. Pinch to zoom.':'Drag to look around. Scroll to zoom.',5000);localStorage.setItem('vardi-hint','1')}},5200)}catch{}const f=fit(S.d);msg(S.d.name+' taking off to 70 cm'+(S.d.w>75?'. It’s wider than the doorways, so it will clip the frames.':f.over?'. It’s too wide for the gap, so it will fly over the legs.':''),4500);save()}
$('go').onclick=launch;
$('new').onclick=()=>{S.mode='menu';$('hud').hidden=true;$('start').hidden=false;if(drone)scene.remove(drone);S.look=null;more(false);awake(false);detail();menu();if(!touch)$('q').focus()};
$('pause').onclick=()=>{if(S.phase==='end')return launch();S.paused=!S.paused;ui()};
$('mv').onclick=()=>{TV.glide=!TV.glide;detail()};
$('spd').onclick=()=>{S.x1=S.x1===1?2:S.x1===2?4:1;ui()};
$('cam').onclick=()=>{S.cam=(TV?{tour:'eyes',eyes:'above',above:'tour'}:{chase:'onboard',onboard:'above',above:'chase'})[S.cam]||'above';S.camP=null;S.look=null;S.zoom=1;ui();detail()};
$('take').onclick=()=>{if(S.phase==='end')return;S.manual=!S.manual;S.vel.set(0,0,0);if(S.manual){S.phase='go';if(S.p.z<.7)S.p.z=.7;S.paused=false;msg(touch?'Left: height and turn. Right: move.':'W A S D to move, ← → to turn, ↑ ↓ for height',6000)}
  else{let b=0,m=1e9;R.forEach((q,i)=>{const e=q.distanceTo(S.p)+(i<S.s*10-60?2:0)+Math.max(0,i-S.s*10-250)*.02;if(e<m){m=e;b=i}});S.s=b/10;S.join=S.p.clone().sub(R[b]);if(m>1.2)S.join=null;msg('Autopilot continues from here')}ui()};
$('stops').innerHTML=STOPS.map(k=>`<button data-k="${k}"><bdi>${ROOMS[k]}</bdi></button>`).join('');
const go=k=>{if(!k)return;S.look=null;S.manual=false;S.phase='go';S.paused=false;S.join=null;S.camP=null;S.trail=[];S.s=k==='r2'?0:Math.max(0,route.t.indexOf(k)/10-1.2);ui()};
$('stops').onclick=e=>go(e.target.closest('button')?.dataset.k);
function ui(){const end=S.phase==='end';lab('pause',end?'Fly again':S.paused?'Resume':'Pause',end?'Again':S.paused?'Resume':'Pause');icon('pause',end?'M4 12a8 8 0 1 0 3-6.2M4 4v5h5':S.paused?'M8 5l11 7-11 7z':'M8 5v14M16 5v14');
  const c={tour:'follow',eyes:'drone view'}[S.cam]||S.cam;lab('cam','Camera: '+c,{tour:'Follow',eyes:'Drone view',above:'Above'}[S.cam]||S.cam);lab('spd','Speed '+S.x1+'×',S.x1+'× speed');lab('take',S.manual?'Back to autopilot':'Take the controls',S.manual?'Autopilot':'Fly it');$('take').setAttribute('aria-pressed',S.manual);
  const t=touch&&S.manual;$('pl').hidden=$('pr').hidden=!t;$('hud').classList.toggle('touchfly',t)}
function more(v){$('xtra').classList.toggle('open',v);$('more').setAttribute('aria-expanded',v)}
$('more').onclick=()=>more(!$('xtra').classList.contains('open'));$('xtra').addEventListener('click',()=>more(false));
addEventListener('pointerdown',e=>{if(!e.target.closest('#ctl'))more(false);if(e.target!==$('map'))$('map').classList.remove('big')});
if(document.fullscreenEnabled){$('full').hidden=false;$('full').onclick=()=>document.fullscreenElement?document.exitFullscreen():document.documentElement.requestFullscreen().catch(()=>msg('Full screen is blocked here'));document.addEventListener('fullscreenchange',()=>lab('full',document.fullscreenElement?'Leave full screen':'Full screen'))}
// keep the screen on during a flight; a clean exit clears the crash mark
let lock=null;async function awake(v){try{if(v)lock=await navigator.wakeLock?.request('screen');else{lock?.release();lock=null}}catch{}}
document.addEventListener('visibilitychange',()=>{const f=S.mode==='fly';try{f&&!document.hidden?localStorage.setItem('vardi-run','1'):localStorage.removeItem('vardi-run')}catch{}if(f&&!document.hidden)awake(true)});addEventListener('pagehide',()=>{try{localStorage.removeItem('vardi-run')}catch{}});
// drag to look around, pinch or scroll to zoom; the view swings back to the drone after a moment
{const v=$('view'),P=new Map();let gap=0;const zoom=k=>{S.zoom=clamp((S.zoom||1)*k,.75,3)};
v.addEventListener('pointerdown',e=>{if(S.mode!=='fly')return;P.set(e.pointerId,[e.clientX,e.clientY]);try{v.setPointerCapture(e.pointerId)}catch{}v.classList.add('drag');gap=0});
v.addEventListener('pointermove',e=>{const o=P.get(e.pointerId);if(!o)return;const n=[e.clientX,e.clientY];P.set(e.pointerId,n);if(P.size===2){const[a,b]=[...P.values()],g=Math.hypot(a[0]-b[0],a[1]-b[1]);if(gap)zoom(g/gap);gap=g;return}
  const k=cam.fov/57.3/innerHeight,L=S.look||=({y:0,p:0,t:0});L.y+=(n[0]-o[0])*k;L.p=clamp(L.p+(n[1]-o[1])*k,-1.1,1.1);L.t=1.6});
const up=e=>{P.delete(e.pointerId);gap=0;if(!P.size)v.classList.remove('drag')};v.addEventListener('pointerup',up);v.addEventListener('pointercancel',up);
v.addEventListener('wheel',e=>{if(S.mode!=='fly')return;e.preventDefault();zoom(Math.exp(-e.deltaY*(e.deltaMode?.03:.0012)))},{passive:false});S.held=()=>P.size>0}
function look(dt){const L=S.look;if(S.zoom&&S.zoom!==1){cam.fov=clamp(cam.fov/S.zoom,18,105);cam.updateProjectionMatrix()}if(!L)return;
  if(!S.held()&&!S.paused&&(L.t-=dt)<0){L.y=turn(0,L.y);const k=Math.exp(-dt*2.5);L.y*=k;L.p*=k;if(Math.abs(L.y)+Math.abs(L.p)<.002){S.look=null;return}}
  if(S.cam==='above'){const e=cam.position.clone().sub(S.p).applyAxisAngle(V(0,0,1),-L.y);cam.position.copy(e.add(S.p));cam.lookAt(S.p)}else{cam.rotateOnWorldAxis(V(0,0,1),L.y);cam.rotateX(L.p)}}
const keys={},pads={pl:[0,0],pr:[0,0]};
addEventListener('keydown',e=>{if(S.mode!=='fly'||e.ctrlKey||e.metaKey)return;keys[e.code]=1;if(/^Arrow|Space/.test(e.code)&&(S.manual||e.target===document.body))e.preventDefault();if(e.repeat)return;if(e.code==='KeyC')$('cam').click();if(e.code==='KeyT')$('take').click();if(e.code==='KeyF'&&!$('full').hidden)$('full').click();if(e.code==='Escape'){more(false);$('map').classList.remove('big')}if(/^Digit[1-7]$/.test(e.code))go(STOPS[e.code.slice(5)-1]);if(e.code==='Space'&&e.target.tagName!=='BUTTON')$('pause').click()});
addEventListener('keyup',e=>keys[e.code]=0);addEventListener('blur',()=>{for(const k in keys)keys[k]=0});
for(const id of['pl','pr']){const el=$(id),i=el.firstElementChild,mv=e=>{const b=el.getBoundingClientRect();let x=(e.clientX-b.x)/b.width*2-1,y=(e.clientY-b.y)/b.height*2-1;const l=Math.hypot(x,y);if(l>1){x/=l;y/=l}const c=q=>{const a=Math.max(0,Math.abs(q)-.1)/.9;return Math.sign(q)*a*(.45+.55*a)};pads[id]=[c(x),-c(y)];i.style.transform=`translate(${x*40}px,${y*40}px)`},up=()=>{pads[id]=[0,0];i.style.transform=''};
  el.onpointerdown=e=>{el.setPointerCapture(e.pointerId);mv(e)};el.onpointermove=e=>{if(el.hasPointerCapture(e.pointerId))mv(e)};el.onpointerup=el.onpointercancel=up}
const turn=(a,b)=>Math.atan2(Math.sin(b-a),Math.cos(b-a));
function step(dt){
  const old=S.p.clone(),oy=S.yaw;
  if(S.manual){const k=c=>keys[c]||0,f=clamp(k('KeyW')-k('KeyS')+pads.pr[1],-1,1),r=clamp(k('KeyD')-k('KeyA')+pads.pr[0],-1,1),up=clamp(k('ArrowUp')-k('ArrowDown')+pads.pl[1],-1,1),y=clamp(k('ArrowLeft')-k('ArrowRight')-pads.pl[0],-1,1);
    S.yaw+=y*1.7*dt;const c=Math.cos(S.yaw),s=Math.sin(S.yaw),v=S.d.v;S.vel.lerp(V((c*f+s*r)*v,(s*f-c*r)*v,up*.8),1-Math.exp(-dt*4));
    let bump=false;for(const a of['x','y','z']){const q=S.p.clone();q[a]+=S.vel[a]*dt;if(hit(q,S.d)&&!hit(S.p,S.d)){S.vel[a]*=-.25;bump=true}else S.p.copy(q)}
    if(bump&&!S.bump){S.hits++;msg('Bump '+S.hits,900);navigator.vibrate?.(35)}S.bump=bump}
  else if(S.phase==='up'){S.t+=dt;const k=clamp(S.t/2.6,0,1);S.p.z=.05+(R[0].z-.05)*k*k*(3-2*k)+(k===1?Math.sin(S.t*3)*.006:0);if(S.t>4)S.phase='go'}
  else if(S.phase==='down'){S.p.z=Math.max(.05,S.p.z-dt*.45);if(S.p.z<=.05){S.phase='end';msg('Landed. All six rooms visited.',9000);ui()}}
  else if(S.phase==='go'){S.s+=R.v[clamp(Math.round(S.s*10),0,R.length-1)]*dt;const q=at(S.s);if(S.join){S.join.multiplyScalar(Math.exp(-dt*2));q.add(S.join)}S.p.copy(q);
    const a=at(S.s+.7),b=at(S.s+.1),L=Math.hypot(a.x-b.x,a.y-b.y);if(L>.15)S.yaw+=turn(S.yaw,Math.atan2(a.y-b.y,a.x-b.x))*(1-Math.exp(-dt*3.2));if(S.s*10>=R.length-1)S.phase='down'}
  const v=S.p.clone().sub(old).divideScalar(dt||1);S.speed=v.length();const c=Math.cos(S.yaw),s=Math.sin(S.yaw),fw=v.x*c+v.y*s,sd=-v.x*s+v.y*c;
  S.pitch=(S.pitch||0)+(clamp(fw*.09,-.3,.3)-(S.pitch||0))*Math.min(1,dt*5);S.roll=(S.roll||0)+(clamp(-sd*.12-turn(oy,S.yaw)/(dt||1)*.12,-.35,.35)-(S.roll||0))*Math.min(1,dt*5);
  const L=S.trail[S.trail.length-1];if(!L||L.distanceTo(S.p)>.04){S.trail.push(S.p.clone());if(S.trail.length>60)S.trail.shift()}
  const k=S.manual?where():/^(hall|.*x)$/.test(tagAt(S.s))?null:tagAt(S.s);if(k)S.done[k]=1;S.here=k}
function where(){for(const k in POLY)if(inside(POLY[k],S.p.x,S.p.y))return k;const u=(S.p.x-A[0])*DU[0]+(S.p.y-A[1])*DU[1],v=(S.p.x-A[0])*DV[0]+(S.p.y-A[1])*DV[1];return u>1.7&&u<7.8&&v>0&&v<.68&&S.p.z>.8&&S.p.z<1.5?'legs':null}
// photo tour: free flight picks the best point in sight, the autopilot follows the prepared list
const see=(a,b)=>{const L=a.distanceTo(b),n=Math.ceil(L/.07);let h=0;for(let i=0;i<=n;i++){const t=i/n;if(t*L<.35||(1-t)*L<.35)continue;const q=cell(a.x+(b.x-a.x)*t,a.y+(b.y-a.y)*t,a.z+(b.z-a.z)*t);if(q<0||grid[q])h++}return h<2};
// a glide needs a free path, 15 cm to each side; otherwise the camera fades
function clear(a,b){const L=a.distanceTo(b),n=Math.ceil(L/.05),x=(b.y-a.y)/L*.15,y=(a.x-b.x)/L*.15;for(let i=0;i<=n;i++)for(const s of[-1,0,1]){const t=i/n,q=cell(a.x+(b.x-a.x)*t+x*s,a.y+(b.y-a.y)*t+y*s,a.z+(b.z-a.z)*t);if(q<0||grid[q])return false}return true}
function spot(){const own=S.cam==='eyes';if(!own&&!S.manual&&!(S.join&&S.join.length()>.05)){const i=clamp(Math.round((S.s+.5)*10),0,TS.length-1),soon=[];for(let q=i;q<TS.length&&soon.length<3;q++)if(TS[q]!==TS[i]&&!soon.includes(TS[q]))soon.push(TS[q]);S.spot=TS[i];return[TS[i],soon]}
  if(!(S.spot>=0)||tick%15===0){const sc=TV.pts.map((q,k)=>{const d=Math.hypot(q.c.x-S.p.x,q.c.y-S.p.y);return[d*.7+(own?0:Math.max(0,1.2-d)*8)+(d<9&&see(q.c,S.p)?0:9)-(k===S.spot?1.5:0),k]}).sort((a,b)=>a[0]-b[0]);S.spot=sc[0][1];S.near=[sc[1][1],sc[2][1]]}return[S.spot,S.near||[]]}
// change of point: keep the old picture on top and fade it out
function cut(){S.tour=false;if(calm||S.paused)return;ren.render(scene,cam);const v=$('view'),f=$('fade');if(f.width!==v.width||f.height!==v.height){f.width=v.width;f.height=v.height}f.getContext('2d').drawImage(v,0,0);f.getAnimations().forEach(a=>a.cancel());f.animate([{opacity:1},{opacity:0}],{duration:260,easing:'ease-out'})}
function tour(dt){const w=S.d.w/100,[k,soon]=spot(),e=TV.update(k,soon,S.p,Math.max(.09,w*.55),dt,cut);if(!e)return;const d=e.distanceTo(S.p),pt=cam.aspect<1,f0=clamp(2*Math.atan(w*2.6/d)*57.3,pt?66:52,pt?86:68),q=calm||!S.camL||!S.tour?1:1-Math.exp(-dt*5);
  S.tour=true;let f=f0;const own=S.cam==='eyes',l=own?V(Math.cos(S.yaw)*3,Math.sin(S.yaw)*3,-.25).add(e):S.p.clone();if(own)f=pt?92:80;S.camL=S.camL&&q<1?S.camL.lerp(l,q):l;S.fov=S.fov&&q<1?S.fov+(f-S.fov)*(1-Math.exp(-dt*1.2)):f;S.camP=e;cam.fov=S.fov;cam.updateProjectionMatrix();cam.position.copy(e);cam.lookAt(S.camL);drone.visible=!own}
function camera(dt){drone.scale.setScalar(S.cam==='above'?3:1);if((S.cam==='tour'||S.cam==='eyes')&&TV)return tour(dt);S.tour=false;const c=Math.cos(S.yaw),s=Math.sin(S.yaw),w=S.d.w/100;let e,l,fov=72;const pt=cam.aspect<1;
  if(S.cam==='above'){for(const m of mats)m.side=T.FrontSide;const k=pt?2.7:1.9;e=V(S.p.x+1*k,S.p.y-6*k,9.5*k);l=V(S.p.x,S.p.y,.4);fov=50}
  else{for(const m of mats)m.side=T.DoubleSide;
    if(S.cam==='onboard'){e=S.p.clone().add(V(c*w*.3,s*w*.3,.02));l=e.clone().add(V(c,s,-.06));fov=pt?95:88}
    else{const need=.55+w*1.1;let b=null,q=S.p,L=0;for(let i=S.trail.length-1;i>=0;i--){L+=q.distanceTo(S.trail[i]);q=S.trail[i];if(L>=need){b=q;break}}
      if(!b)b=S.p.clone().add(V(-c*need,-s*need,0));e=b.clone();e.z=Math.min(2.45,Math.max(S.p.z,.45)+.2+w*.35);l=S.p.clone().add(V(c*.5,s*.5,0));fov=pt?84:70}}
  const k=S.cam==='onboard'||!S.camP||calm?1:1-Math.exp(-dt*6);S.camP=S.camP?S.camP.lerp(e,k):e.clone();S.camL=S.camL&&k<1?S.camL.lerp(l,k*1):l.clone();
  cam.fov=fov;cam.updateProjectionMatrix();cam.position.copy(S.camP);cam.lookAt(S.camL);if(S.cam==='onboard')cam.rotateZ(-S.roll*.7);drone.visible=S.cam!=='onboard'}
// ---- map
let base=null;const MS=[33.5,28.8];
function plan(){base=document.createElement('canvas');base.width=N[0];base.height=N[1];const x=base.getContext('2d'),im=x.createImageData(N[0],N[1]);for(let i=0;i<N[0];i++)for(let j=0;j<N[1];j++){let f=0,w=0;for(let k=0;k<3;k++)f|=grid[(i*N[1]+j)*N[2]+k];for(let k=21;k<28;k++)w|=grid[(i*N[1]+j)*N[2]+k];const o=((N[1]-1-j)*N[0]+i)*4;if(w||f)im.data.set(w?[75,72,190,255]:[13,134,173,60],o)}x.putImageData(im,0,0)}
function map(){const c=$('map'),r=Math.min(2,devicePixelRatio||1),W=c.clientWidth,H=c.clientHeight;if(!W)return;if(c.width!==Math.round(W*r)){c.width=W*r;c.height=H*r}const x=c.getContext('2d');x.setTransform(r,0,0,r,0,0);x.clearRect(0,0,W,H);
  const k=Math.min((W-10)/(N[0]*C),(H-10)/(N[1]*C)),ox=(W-N[0]*C*k)/2,oy=(H-N[1]*C*k)/2,X=p=>ox+(p.x-O[0])*k,Y=p=>H-oy-(p.y-O[1])*k;x.drawImage(base,ox,oy,N[0]*C*k,N[1]*C*k);
  if(W>250){x.font='700 13px Rubik,sans-serif';x.textAlign='center';x.textBaseline='middle';x.lineWidth=4;x.strokeStyle='#ffffffe6';x.fillStyle='#1d1a72';for(const q in POLY){const P=POLY[q],c={x:P.reduce((a,b)=>a+b[0],0)/P.length,y:P.reduce((a,b)=>a+b[1],0)/P.length};x.strokeText(ROOMS[q],X(c),Y(c));x.fillText(ROOMS[q],X(c),Y(c))}}
  x.lineWidth=2;x.strokeStyle='#ff5c39';x.beginPath();const n=S.s*10|0;for(let i=0;i<=n;i+=3)i?x.lineTo(X(R[i]),Y(R[i])):x.moveTo(X(R[i]),Y(R[i]));x.stroke();
  x.save();x.translate(X(S.p),Y(S.p));x.rotate(-S.yaw);x.fillStyle='#ff5c39';x.strokeStyle='#fff';x.lineWidth=1.5;x.beginPath();x.moveTo(8,0);x.lineTo(-5,5);x.lineTo(-5,-5);x.closePath();x.fill();x.stroke();x.restore()}
{const m=$('map'),act=e=>{const b=m.getBoundingClientRect();if(b.width<180){m.classList.add('big');return}const W=m.clientWidth,H=m.clientHeight,k=Math.min((W-10)/(N[0]*C),(H-10)/(N[1]*C)),x=O[0]+(e.clientX-b.x-(W-N[0]*C*k)/2)/k,y=O[1]+(H-(H-N[1]*C*k)/2-(e.clientY-b.y))/k,q=Object.keys(POLY).find(q=>inside(POLY[q],x,y));m.classList.remove('big');if(q){go(q);msg('Flying to '+ROOMS[q],2000)}};m.addEventListener('click',act);m.addEventListener('keydown',e=>{if(e.key==='Enter')m.classList.toggle('big')})}
let last=0,tick=0,shown='',slow=0,ratio=1;
// keep it smooth: if frames take too long, lower the resolution step by step
function pace(ms){if(document.hidden||ms>400)return;slow=slow*.95+ms*.05;if(tick%45||S.mode!=='fly')return;const top=Math.min(2,devicePixelRatio||1);
  if(slow>27){if(ratio>.7){ratio=Math.max(.7,ratio*.88);ren.setPixelRatio(top*ratio)}}else if(slow<13&&ratio<1){ratio=Math.min(1,ratio*1.1);ren.setPixelRatio(top*ratio)}}
function hud(){const k=S.here;const name=k?ROOMS[k]:'Hallway';if(name!==shown){$('room').textContent=shown=name;[...$('stops').children].forEach(b=>{b.setAttribute('aria-pressed',b.dataset.k===k);b.classList.toggle('done',!!S.done[b.dataset.k]);if(b.dataset.k===k){const p=$('stops');p.scrollLeft=b.offsetLeft-p.offsetLeft-p.clientWidth/2+b.clientWidth/2}});if(k==='legs'&&!S.manual)msg(fit(S.d).over?'Over the desk legs':'Between the desk legs, '+fit(S.d).s+' cm each side')}
  $('tele').textContent='';$('tele').append(S.d.name,document.createElement('br'),Math.round(S.p.z*100)+(innerWidth<760?' cm, ':' cm high, ')+(S.speed||0).toFixed(1)+' m/s')}
function frame(now){requestAnimationFrame(frame);if(last)pace(now-last);const dt=Math.min(.05,(now-last)/1000||.016);last=now;
  const w=innerWidth,h=innerHeight;if(frame.w!==w||frame.h!==h){frame.w=w;frame.h=h;ren.setSize(w,h,false);cam.aspect=w/h}
  if(S.mode==='menu'){for(const m of mats)if(m)m.side=T.FrontSide;const a=calm?.6:.6+Math.sin(now/9000)*.35,wide=w>640;cam.fov=42;if(wide)cam.setViewOffset(w,h,-Math.min(250,w/4),0,w,h);else cam.setViewOffset(w,h,0,h*.36,w,h);cam.updateProjectionMatrix();const k=wide?Math.max(1.2,1.5/((w-500)/h)):2.6;cam.position.set(14.5+Math.sin(a)*24*k,-9-Math.cos(a)*24*k,25*k);cam.lookAt(14.5,-9,0)}
  else{cam.clearViewOffset();if(!S.paused&&S.phase!=='end'){for(let i=0;i<S.x1;i++)step(dt)}
    drone.position.copy(S.p);drone.rotation.set(S.roll||0,S.pitch||0,S.yaw,'ZYX');if(!S.paused&&S.phase!=='end')props.forEach((p,i)=>p.rotation.z+=(i%2?1:-1)*dt*55);camera(dt);look(dt);if(++tick%4===0){hud();map()}if(tick%60===0)save()}
  ren.render(scene,cam)}
function save(){try{localStorage.setItem('vardi-drone',$('q').value)}catch{}}
window.claude?.hot?.snapshot?.(()=>({q:$('q').value,fly:S.mode==='fly',s:S.s,d:S.d}));
function boot(d){try{$('q').value=d?.q??localStorage.getItem('vardi-drone')??''}catch{}menu();
  try{ren=new T.WebGLRenderer({canvas:$('view'),antialias:true});ren.setPixelRatio(Math.min(2,devicePixelRatio||1))}catch{$('go').textContent='This browser has no 3D support';return}
  requestAnimationFrame(frame);load().then(()=>{if(d?.fly&&d.d){picked=d.d;launch();S.s=+d.s||0;S.phase='go'}}).catch(e=>{console.error(e);$('go').textContent='The scan didn’t load. Reload the page.'})}
window.claude?.hot?.ready?window.claude.hot.ready(boot):boot(window.claude?.hot?.data);
window.__sim={S,face,clear,TS,step,get R(){return R},hit,get route(){return route},HD,ren,cam,get PV(){return PV},get TV(){return TV},launch};
}
