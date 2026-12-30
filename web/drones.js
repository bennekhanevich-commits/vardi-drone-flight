// w: approximate flying width in cm with propellers. g: grams. v: cruise speed used indoors, m/s.
const GAP=48;
const DRONES=[
['DJI Neo',16,135,1.4,'small mini tiny guard safe beginner cheap camera selfie indoor quiet','#e9eaec',1],
['DJI Neo 2',17,151,1.5,'small mini guard safe beginner camera selfie indoor','#e9eaec',1],
['DJI Flip',28,249,1.5,'small mini guard safe beginner camera folding light','#d9dbe0',1],
['DJI Mini 3',36,248,1.5,'small light camera folding quiet','#c9ccd2',0],
['DJI Mini 4 Pro',37,249,1.6,'small light camera folding quiet','#c9ccd2',0],
['DJI Mini 5 Pro',38,250,1.6,'small light camera folding','#b9bcc4',0],
['DJI Air 3S',46,724,1.7,'camera folding medium pro','#8b8f98',0],
['DJI Mavic 3 Pro',52,958,1.7,'camera folding big pro cinema','#7c8088',0],
['DJI Mavic 4 Pro',57,1063,1.7,'camera folding big pro cinema','#7c8088',0],
['DJI Avata 2',21,377,2.3,'fpv guard cinewhoop fast indoor safe','#4b4f58',1],
['DJI FPV',38,795,2.6,'fpv racing fast','#4b4f58',0],
['DJI Phantom 4 Pro',51,1388,1.6,'camera big classic white','#f4f4f4',0],
['DJI Inspire 3',105,3995,1.5,'camera huge big cinema pro heavy','#50545c',0],
['Ryze Tello',18,80,1.2,'small tiny beginner cheap education school coding guard indoor kids','#ffffff',1],
['BetaFPV Meteor65',9,22,1.9,'tiny whoop fpv small cheap guard indoor racing fast quiet','#25b7d3',1],
['BetaFPV Cetus Pro',12,36,1.5,'tiny whoop fpv beginner small cheap guard indoor kids','#f2b632',1],
['Happymodel Mobula 6',9,20,2,'tiny whoop fpv small guard indoor racing fast','#e5484d',1],
['EMAX Tinyhawk 3',11,32,1.9,'tiny whoop fpv small beginner guard indoor racing','#35b36b',1],
['GEPRC CineLog35',20,350,2.3,'fpv cinewhoop guard camera cinema','#2c2e36',1],
['iFlight Nazgul 5 (5 inch)',31,650,2.8,'fpv racing freestyle fast 5" quad','#e5484d',0],
['Autel EVO Lite+',53,835,1.6,'camera folding big','#e8762c',0],
['Skydio 2+',39,800,1.8,'camera autonomous tracking smart obstacle','#2f6fd0',0],
['Parrot Anafi',36,320,1.6,'camera folding light quiet','#33353c',0],
['HoverAir X1',14,125,1.3,'small tiny selfie camera guard safe beginner indoor','#33353c',1],
['Potensic Atom',37,249,1.5,'small light camera cheap folding beginner','#8b8f98',0],
['Syma X5C',31,99,1.2,'cheap beginner toy kids','#f4f4f4',1]
].map(([name,w,g,v,tags,color,guard])=>({name,w,g,v,tags,color,guard}));
// Hebrew and everyday words mapped to tags
const WORDS={'קטן':'small','קטנה':'small','זעיר':'tiny','גדול':'big','מהיר':'fast','מהירה':'fast','שקט':'quiet','זול':'cheap','מצלמה':'camera','מתחיל':'beginner','מתחילים':'beginner','ילדים':'kids','מירוץ':'racing','מרוץ':'racing','בטוח':'safe','מקצועי':'pro','כבד':'heavy','מיני':'mini','נאו':'neo','מאביק':'mavic','מאוויק':'mavic','טלו':'tello','אוואטה':'avata','אוויר':'air','little':'small','large':'big','silent':'quiet','race':'racing','film':'cinema','video':'camera','photo':'camera','kid':'kids','easy':'beginner','quick':'fast','whoop':'tiny','budget':'cheap'};
const STOP=new Set('a an the i want to fly with my drone and or for of me something please one that is רחפן אני רוצה עם של'.split(' '));
function near(a,b){ // edit distance of at most 1
  if(Math.abs(a.length-b.length)>1||a.length<4)return false;
  let i=0;while(i<a.length&&a[i]===b[i])i++;
  return a.slice(i+1)===b.slice(i+1)||a.slice(i)===b.slice(i+1)||a.slice(i+1)===b.slice(i);
}
function fit(d){const s=(GAP-d.w)/2;
  if(d.w>75)return{c:'bad',t:'Too wide for the doorways',s,over:1};
  if(s<2)return{c:'bad',t:'Too wide, flies over the legs',s,over:1};
  const t=s.toFixed(s%1?1:0)+' cm spare each side';
  return s<7?{c:'mid',t:'Tight: '+t,s}:{c:'ok',t:'Fits: '+t,s};}
function custom(text){ // sizes such as 5 inch, 5", 25 cm, 300 mm
  const m=text.match(/(\d+(?:\.\d+)?)\s*(inch|in\b|"|”|אינץ|cm|ס"מ|סמ|mm|מ"מ)/i);if(!m)return null;
  let n=+m[1],w=/^(cm|ס)/i.test(m[2])?n:/^(mm|מ)/i.test(m[2])?n/10:n*6.2;
  if(!(w>=4&&w<=150))return null;
  return{name:'Your '+m[1]+(/^(cm|ס)/i.test(m[2])?' cm':/^(mm|מ)/i.test(m[2])?' mm':'-inch')+' drone',w:Math.round(w),g:null,v:1.7,tags:'',color:'#0d86ad',guard:0};}
function suggest(text){
  const words=text.toLowerCase().replace(/[^\p{L}\p{N}"+. ]/gu,' ').split(/\s+/).filter(x=>x&&!STOP.has(x)).map(x=>WORDS[x]||x);
  const same=DRONES.some(d=>d.name.toLowerCase()===text.trim().toLowerCase()),own=same?null:custom(text);
  if(!words.length)return{list:['Ryze Tello','DJI Neo','DJI Avata 2','DJI Mini 4 Pro','DJI Mavic 3 Pro'].map(n=>DRONES.find(d=>d.name===n)),tip:'Small drones with propeller guards suit this route. Start typing and the list follows you.'};
  const R=DRONES.map(d=>{const nm=d.name.toLowerCase().split(/[\s()]+/),tg=d.tags.split(' ');let s=0,hit=0,nh=0,num=0;
    for(const q of words){let k=0;
      if(/^\d+$/.test(q)&&words.length>1){if(nm.includes(q))num=1;hit++;continue}
      if(nm.includes(q)){k=5;nh++}else if(q.length>1&&nm.some(x=>x.startsWith(q))){k=3.5;nh++}else if(nm.some(x=>near(q,x))){k=2.5;nh++}
      else if(tg.includes(q))k=2;else if(q.length>2&&tg.some(x=>x.startsWith(q)||near(q,x)))k=1.4;
      if(k)hit++;s+=k}
    if(!s)hit=0;return{d,s:s*hit/words.length+num*2-(nh?nm.length*.05:0)+(fit(d).over?0:.3),hit,nh}}).filter(r=>r.hit).sort((a,b)=>b.s-a.s||a.d.w-b.d.w);
  let list=R.slice(0,5).map(r=>r.d),tip,top=R[0];
  if(own){list=[own,...DRONES.filter(d=>Math.abs(d.w-own.w)<8).sort((a,b)=>Math.abs(a.w-own.w)-Math.abs(b.w-own.w)).slice(0,4)];
    const f=fit(own);tip='About '+own.w+' cm across. '+(f.over?f.t+'.':f.t+' between the legs.');return{list,tip};}
  if(!top)return{list:[{name:text.trim().slice(0,40),w:25,g:null,v:1.6,tags:'',color:'#0d86ad',guard:0,guess:1}],unknown:1,tip:'I don’t have that model. I’ll assume 25 cm across, or add a size such as “18 cm”.'};
  const d=top.d,f=fit(d);
  if(top.nh&&f.over){const kin=DRONES.filter(x=>!fit(x).over&&x.name.split(' ')[0]===d.name.split(' ')[0]).concat(DRONES.filter(x=>!fit(x).over)).sort((a,b)=>score(b,d)-score(a,d));
    list=[...new Set([d,...kin.slice(0,2),...list])].slice(0,5);
    tip=d.name+' is about '+d.w+' cm wide and the gap is '+GAP+' cm. '+kin[0].name+' would go through.';}
  else if(top.nh)tip=d.name+': '+(f.c==='mid'?'it goes through, with only '+f.s+' cm each side. Expect a slow pass.':'plenty of room between the legs'+(d.guard?', and its propeller guards help in the doorways.':', but its propellers have no guards.'));
  else tip='For “'+text.trim().slice(0,40)+'”, '+d.name+' is the best match for this route.';
  return{list,tip};}
function score(x,d){const t=d.tags.split(' ');return x.tags.split(' ').filter(q=>t.includes(q)).length+(x.name.split(' ')[0]===d.name.split(' ')[0]?1.5:0)+x.w/100}
