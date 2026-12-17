const W=canvas.width;let H=canvas.height;
const allowedKinds=['tree','building','bench','lamp','car','pond','rock','sign','house','crate','npc'];
const defaults={x:0,y:0,speed:3.4,paused:false,environment:'city',weather:'clear',markers:[],title:'PST Interactive World',objects:[],dayTime:15,zoom:1,showGrid:false,collisions:true};
const state={...defaults};
const player={x:0,y:0,vx:0,vy:0,facing:0,walk:0};
const camera={x:0,y:0};
const keys=new Set();
let selectedId=null,editMode=false,frame=0,last=performance.now(),fps=0,fpsFrames=0,fpsStart=last,elapsed=0,lastSync='',saveTimer=null,placingKind='tree',userOverrides=new Set(),ambient=[];
const pointer={x:0,y:0,down:false};
const clamp=(v,a,b)=>Math.max(a,Math.min(b,v));
const rnd=(n)=>{const x=Math.sin(n*127.1+311.7)*43758.5453;return x-Math.floor(x);};
const hash=(x,y,s=0)=>rnd(x*374761393+y*668265263+s*1442695041);
const safeColor=(v,fallback='#64e6ee')=>/^#[0-9a-f]{3,8}$/i.test(String(v||''))?String(v):fallback;
const objectById=id=>state.objects.find(o=>o.id===id);
function markManual(key){userOverrides.add(key);state.overrides=Array.from(userOverrides);$('pst-sync-mode').textContent='Modifications locales prioritaires';}
function resizeCanvas(){
  const dpr=Math.min(window.devicePixelRatio||1,2);
  const rect=canvas.getBoundingClientRect();
  if(rect.width<1)return;
  const targetHeight=Math.max(rect.width*(620/1200),Math.min((window.innerHeight||720)*.78,1050));
  canvas.style.height=targetHeight+'px';
  const bw=Math.max(1,Math.round(rect.width*dpr));
  const bh=Math.max(1,Math.round(targetHeight*dpr));
  const scale=bw/W;
  H=Math.max(620,bh/scale);
  if(canvas.width!==bw||canvas.height!==bh){canvas.width=bw;canvas.height=bh;}
  ctx.setTransform(scale,0,0,scale,0,0);
}
window.addEventListener('resize',resizeCanvas);resizeCanvas();
function worldToScreen(x,y){return {x:W/2+(x-camera.x)*state.zoom,y:H/2+(y-camera.y)*state.zoom};}
function screenToWorld(x,y){return {x:camera.x+(x-W/2)/state.zoom,y:camera.y+(y-H/2)/state.zoom};}
function makeObject(kind,x,y,origin='user',properties={}){const defaultsByKind={tree:['Arbre','#39865b',1.0,true],building:['Bâtiment','#59758c',1.2,true],bench:['Banc','#bd9567',1,true],lamp:['Lampadaire','#e9cf85',1,true],car:['Véhicule','#d96c58',1,true],pond:['Étang','#3d9ab6',1.3,true],rock:['Rocher','#808c98',1,true],sign:['Panneau','#f0c967',1,true],house:['Maison','#c58c69',1.1,true],crate:['Caisse','#ad8b61',1,true],npc:['Personnage','#4aaac0',1,false]};const d=defaultsByKind[kind]||defaultsByKind.tree;return {id:(origin==='pst'?'pst-':'obj-')+Math.random().toString(36).slice(2,10),kind,x,y,name:d[0],color:d[1],scale:d[2],solid:d[3],origin,...properties};}
function normalizeObject(o,origin='pst'){if(!o||!allowedKinds.includes(o.kind||o.type))return null;const kind=o.kind||o.type;return makeObject(kind,clamp(Number(o.x)||0,-4900,4900),clamp(Number(o.y)||0,-4900,4900),origin,{id:String(o.id||('pst-'+Math.random().toString(36).slice(2,10))),name:String(o.name||kind).slice(0,40),color:safeColor(o.color),scale:clamp(Number(o.scale)||1,.4,2.5),solid:o.solid!==false});}
function setText(id,value){const el=$(id);if(el)el.textContent=String(value);}
function setStateToControls(){ $('environment').value=state.environment; $('weather').value=state.weather; $('speed').value=state.speed; $('scene-name').value=state.title; $('day-time').value=state.dayTime; $('zoom').value=state.zoom; $('grid-toggle').checked=!!state.showGrid; $('collision-toggle').checked=!!state.collisions; setText('scene-title',state.title);setText('weather-label',state.weather);setText('time-label',formatTime(state.dayTime)); }
function formatTime(t){const hh=Math.floor(t)%24,mm=Math.floor((t%1)*60);return String(hh).padStart(2,'0')+':'+String(mm).padStart(2,'0');}
function drawSky(){const night=state.weather==='night'||state.environment==='space';const daylight=clamp(Math.sin((state.dayTime-6)/12*Math.PI),0,1);const top=state.environment==='space'?'#080d25':night?'#09162b':`rgb(${Math.round(19+90*daylight)},${Math.round(48+130*daylight)},${Math.round(76+140*daylight)})`;const bottom=state.environment==='nature'?(night?'#102a30':'#5a9d72'):(night?'#16243a':'#7196a8');const g=ctx.createLinearGradient(0,0,0,H);g.addColorStop(0,top);g.addColorStop(.65,bottom);g.addColorStop(1,state.environment==='space'?'#090e20':'#253b40');ctx.fillStyle=g;ctx.fillRect(0,0,W,H);if(state.environment!=='space'){const sx=state.environment==='nature'?920:1050;const sy=85+Math.sin(elapsed*.05)*10;ctx.beginPath();ctx.arc(sx,sy,26+daylight*9,0,Math.PI*2);ctx.fillStyle=night?'#d8e5ff':'#ffe6a0';ctx.shadowColor=night?'#a9c9ff':'#ffd46c';ctx.shadowBlur=night?20:36;ctx.fill();ctx.shadowBlur=0;}else{for(let i=0;i<150;i++){const x=(i*131)%W,y=(i*71)%H;ctx.fillStyle=`rgba(255,255,255,${.25+(i%7)*.1})`;ctx.fillRect(x,y,1+(i%3),1+(i%2));}}}
function drawCity(){ctx.fillStyle='#40545a';ctx.fillRect(0,0,W,H);const left=camera.x-W/state.zoom/2-900,right=camera.x+W/state.zoom/2+900,top=camera.y-H/state.zoom/2-750,bottom=camera.y+H/state.zoom/2+750;const sx=Math.floor(left/760),ex=Math.ceil(right/760),sy=Math.floor(top/650),ey=Math.ceil(bottom/650);ctx.save();ctx.scale(state.zoom,state.zoom);ctx.translate(W/(2*state.zoom)-camera.x,H/(2*state.zoom)-camera.y);for(let ix=sx;ix<=ex;ix++){const x=ix*760;ctx.fillStyle='#26343d';ctx.fillRect(x-54,top,108,bottom-top);ctx.fillStyle='#a5a49a';ctx.fillRect(x-66,top,12,bottom-top);ctx.fillRect(x+54,top,12,bottom-top);ctx.strokeStyle='#d5bd72';ctx.lineWidth=3;ctx.setLineDash([26,22]);ctx.beginPath();ctx.moveTo(x,top);ctx.lineTo(x,bottom);ctx.stroke();ctx.setLineDash([]);}for(let iy=sy;iy<=ey;iy++){const y=iy*650+195;ctx.fillStyle='#26343d';ctx.fillRect(left,y-43,right-left,86);ctx.fillStyle='#a5a49a';ctx.fillRect(left,y-54,right-left,11);ctx.fillRect(left,y+43,right-left,11);ctx.strokeStyle='#d5bd72';ctx.lineWidth=3;ctx.setLineDash([26,22]);ctx.beginPath();ctx.moveTo(left,y);ctx.lineTo(right,y);ctx.stroke();ctx.setLineDash([]);}for(let ix=sx;ix<=ex;ix++)for(let iy=sy;iy<=ey;iy++){const bx=ix*760+112,by=iy*650+78;for(let n=0;n<3;n++){const x=bx+(n%2)*235,y=by+Math.floor(n/2)*245,w=145+hash(ix,iy,n)*55,h=95+hash(ix+n,iy-n,n+5)*120;ctx.fillStyle=['#596f7e','#6e7880','#586b66','#866f62'][Math.floor(hash(ix,iy,n+8)*4)];ctx.fillRect(x,y,w,h);ctx.fillStyle='#d8c69a';for(let wx=x+13;wx<x+w-7;wx+=25)for(let wy=y+14;wy<y+h-7;wy+=25){ctx.fillStyle=hash(Math.round(wx),Math.round(wy))>.17?'#e5ce91':'#415b68';ctx.fillRect(wx,wy,10,13);}}}ctx.restore();}
function drawNature(){ctx.fillStyle='#37734f';ctx.fillRect(0,0,W,H);ctx.save();ctx.scale(state.zoom,state.zoom);ctx.translate(W/(2*state.zoom)-camera.x,H/(2*state.zoom)-camera.y);const left=camera.x-W/state.zoom/2-200,right=camera.x+W/state.zoom/2+200,top=camera.y-H/state.zoom/2-200,bottom=camera.y+H/state.zoom/2+200;const cell=220;for(let ix=Math.floor(left/cell);ix<=Math.ceil(right/cell);ix++)for(let iy=Math.floor(top/cell);iy<=Math.ceil(bottom/cell);iy++){const x=ix*cell,y=iy*cell;if(hash(ix,iy,2)>.55){ctx.fillStyle='#42845a';ctx.beginPath();ctx.ellipse(x+110,y+105,95,42,hash(ix,iy)*Math.PI,0,Math.PI*2);ctx.fill();}if(hash(ix,iy,7)>.87){ctx.fillStyle='#3b92a3';ctx.beginPath();ctx.ellipse(x+100,y+100,52,33,0,0,Math.PI*2);ctx.fill();ctx.strokeStyle='#8cc8bf';ctx.lineWidth=3;ctx.stroke();}}ctx.restore();}
function drawSpace(){ctx.fillStyle='#0b1029';ctx.fillRect(0,0,W,H);for(let i=0;i<110;i++){const x=(i*137-camera.x*.08+W*5)%W,y=(i*79-camera.y*.08+H*5)%H;ctx.fillStyle=`rgba(220,235,255,${.25+(i%5)*.13})`;ctx.fillRect(x,y,1+(i%3),1+(i%2));}ctx.save();ctx.translate(W*.77,H*.25);const r=72;const g=ctx.createRadialGradient(-25,-25,8,0,0,r);g.addColorStop(0,'#ffe9c7');g.addColorStop(.55,'#bc8bce');g.addColorStop(1,'#4a3b85');ctx.fillStyle=g;ctx.beginPath();ctx.arc(0,0,r,0,Math.PI*2);ctx.fill();ctx.strokeStyle='#c7b3e9';ctx.lineWidth=13;ctx.beginPath();ctx.ellipse(0,0,112,30,-.25,0,Math.PI*2);ctx.stroke();ctx.restore();}
function drawStudio(){ctx.fillStyle='#1c3145';ctx.fillRect(0,0,W,H);ctx.save();ctx.translate(W/2,H/2);ctx.strokeStyle='#38536c';ctx.lineWidth=1;for(let x=-W;x<W;x+=44){ctx.beginPath();ctx.moveTo(x,-H);ctx.lineTo(x,H);ctx.stroke();}for(let y=-H;y<H;y+=44){ctx.beginPath();ctx.moveTo(-W,y);ctx.lineTo(W,y);ctx.stroke();}ctx.restore();}
function drawGround(){if(state.environment==='city')drawCity();else if(state.environment==='nature')drawNature();else if(state.environment==='space')drawSpace();else drawStudio();}
function drawObject(o,screen=false){const p=screen?{x:o.x,y:o.y}:worldToScreen(o.x,o.y);const scale=o.scale*state.zoom;ctx.save();ctx.translate(p.x,p.y);ctx.scale(scale,scale);ctx.fillStyle=o.color;ctx.strokeStyle='#14232b';ctx.lineWidth=2;switch(o.kind){case'tree':ctx.fillStyle='#705540';ctx.fillRect(-5,0,10,24);ctx.fillStyle=o.color;ctx.beginPath();ctx.arc(0,-8,20,0,Math.PI*2);ctx.fill();ctx.beginPath();ctx.arc(-12,-2,13,0,Math.PI*2);ctx.fill();ctx.beginPath();ctx.arc(12,-1,13,0,Math.PI*2);ctx.fill();break;case'building':case'house':ctx.fillRect(-24,-34,48,55);ctx.fillStyle='#f4d99a';for(let x=-15;x<16;x+=15)for(let y=-24;y<10;y+=15)ctx.fillRect(x,y,7,8);ctx.fillStyle='#503f39';ctx.fillRect(-8,4,16,17);ctx.beginPath();ctx.moveTo(-30,-34);ctx.lineTo(0,-55);ctx.lineTo(30,-34);ctx.closePath();ctx.fillStyle=o.kind==='house'?'#9a5a4b':'#394d5a';ctx.fill();break;case'bench':ctx.fillRect(-22,-4,44,7);ctx.fillRect(-19,4,5,13);ctx.fillRect(14,4,5,13);ctx.fillRect(-22,-13,44,7);break;case'lamp':ctx.fillStyle='#25323b';ctx.fillRect(-3,-32,6,52);ctx.fillStyle='#fff1b1';ctx.beginPath();ctx.arc(0,-35,7,0,Math.PI*2);ctx.fill();ctx.shadowColor='#ffe4a1';ctx.shadowBlur=15;ctx.fill();break;case'car':ctx.fillRect(-25,-10,50,19);ctx.fillStyle='#a9d9e9';ctx.fillRect(-12,-19,24,12);ctx.fillStyle='#111a24';ctx.beginPath();ctx.arc(-15,10,6,0,Math.PI*2);ctx.arc(15,10,6,0,Math.PI*2);ctx.fill();break;case'pond':ctx.beginPath();ctx.ellipse(0,0,32,20,0,0,Math.PI*2);ctx.fill();ctx.strokeStyle='#a5e6ed';ctx.stroke();break;case'rock':ctx.beginPath();ctx.moveTo(-20,13);ctx.lineTo(-14,-8);ctx.lineTo(0,-20);ctx.lineTo(19,-7);ctx.lineTo(22,13);ctx.closePath();ctx.fill();break;case'sign':ctx.fillRect(-3,-10,6,30);ctx.fillRect(-21,-28,42,19);ctx.fillStyle='#1c2734';ctx.font='bold 8px system-ui';ctx.textAlign='center';ctx.fillText((o.name||'PST').slice(0,9),0,-16);break;case'npc':{const step=Math.sin(elapsed*5+((o.x||0)+(o.y||0))*.01)*3;const stride=Math.sin(elapsed*7+((o.x||0)-(o.y||0))*.02)*2;ctx.fillStyle='rgba(0,0,0,.22)';ctx.beginPath();ctx.ellipse(0,25,13,4,0,0,Math.PI*2);ctx.fill();ctx.strokeStyle='#263342';ctx.lineWidth=5;ctx.lineCap='round';ctx.beginPath();ctx.moveTo(-4,10+step);ctx.lineTo(-6+stride,25);ctx.moveTo(4,10+step);ctx.lineTo(6-stride,25);ctx.stroke();ctx.strokeStyle='#d5b49b';ctx.lineWidth=4;ctx.beginPath();ctx.moveTo(-8,-2+step);ctx.lineTo(-13-stride,-17);ctx.moveTo(8,-2+step);ctx.lineTo(13+stride,-17);ctx.stroke();ctx.fillStyle=o.color||'#69b5e8';ctx.beginPath();ctx.roundRect(-10,-8+step,20,22,5);ctx.fill();ctx.fillStyle='#d5a17e';ctx.beginPath();ctx.arc(0,-19,8,0,Math.PI*2);ctx.fill();ctx.fillStyle='#30313a';ctx.beginPath();ctx.arc(0,-22,8,Math.PI,Math.PI*2);ctx.fill();ctx.fillRect(-8,-20,3,4);ctx.fillRect(5,-20,3,4);ctx.fillStyle='#172330';ctx.fillRect(-3,-17,2,2);ctx.fillRect(3,-17,2,2);if(o.dialogueUntil>elapsed&&o.dialogue){ctx.save();ctx.scale(1/(scale||1),1/(scale||1));const bubble=String(o.dialogue).slice(0,54);ctx.font='bold 12px system-ui';const bw=Math.min(190,Math.max(92,ctx.measureText(bubble).width+22));ctx.fillStyle='#fffdf2';ctx.strokeStyle='#35495a';ctx.lineWidth=1.5;ctx.beginPath();ctx.roundRect(-bw/2,-72,bw,29,8);ctx.fill();ctx.stroke();ctx.fillStyle='#25354a';ctx.textAlign='center';ctx.fillText(bubble,0,-53);ctx.restore();}break;}default:ctx.fillRect(-12,-12,24,24);}if(o.id===selectedId){ctx.strokeStyle='#fff0a1';ctx.lineWidth=2;ctx.setLineDash([5,3]);ctx.strokeRect(-31,-57,62,82);ctx.setLineDash([]);}ctx.restore();}
function drawUserObjects(){for(const o of state.objects){const p=worldToScreen(o.x,o.y);if(p.x>-80&&p.x<W+80&&p.y>-90&&p.y<H+90)drawObject(o);}}
function drawAmbient(){if(state.environment==='city'){for(let i=-4;i<5;i++){const y=H/2+(i*240-camera.y*.5)%900;const x=((elapsed*34+i*230)% (W+120))-60;ctx.fillStyle=['#d75e51','#e0bf62','#8cb9c9'][Math.abs(i)%3];ctx.fillRect(x,y,38,17);ctx.fillStyle='#192735';ctx.fillRect(x+6,y+13,7,5);ctx.fillRect(x+25,y+13,7,5);}for(let i=0;i<10;i++){const wx=Math.floor(camera.x/260)*260+i*260;const py=H/2+(i*73-camera.y*.4)%H;const p=worldToScreen(wx,py);ctx.fillStyle='#f0cf98';ctx.beginPath();ctx.arc(p.x,p.y,4,0,Math.PI*2);ctx.fill();}}else if(state.environment==='nature'){for(let i=0;i<8;i++){const x=(i*149+elapsed*23)%W,y=90+(i*73)%260+Math.sin(elapsed*2+i)*14;ctx.strokeStyle='#f2f1d5';ctx.lineWidth=2;ctx.beginPath();ctx.moveTo(x-5,y);ctx.quadraticCurveTo(x,y-5,x+5,y);ctx.stroke();}}else if(state.environment==='space'){for(let i=0;i<4;i++){const x=(i*267+elapsed*18)%(W+50)-25,y=110+i*95+Math.sin(elapsed+i)*22;ctx.fillStyle='#8da8c8';ctx.beginPath();ctx.arc(x,y,8,0,Math.PI*2);ctx.fill();ctx.strokeStyle='#b9c9e7';ctx.stroke();}}}
function drawPlayer(){
  if(!ctx)return;
  const x=W/2,y=H/2,walk=Math.sin((player.walk||0)*10),stride=Math.min(1,Math.hypot(player.vx||0,player.vy||0)/90);
  ctx.save();ctx.translate(x,y);ctx.rotate(player.facing||0);
  ctx.fillStyle='rgba(0,0,0,.28)';ctx.beginPath();ctx.ellipse(0,19,17,6,0,0,Math.PI*2);ctx.fill();
  ctx.strokeStyle='#192637';ctx.lineWidth=7;ctx.lineCap='round';
  ctx.beginPath();ctx.moveTo(-5,8);ctx.lineTo(-7+walk*5*stride,22);ctx.moveTo(5,8);ctx.lineTo(7-walk*5*stride,22);ctx.stroke();
  ctx.strokeStyle='#314e68';ctx.lineWidth=5;ctx.beginPath();ctx.moveTo(-9,-4);ctx.lineTo(-15-walk*3*stride,8);ctx.moveTo(9,-4);ctx.lineTo(15+walk*3*stride,8);ctx.stroke();
  ctx.fillStyle='#263b50';ctx.beginPath();ctx.roundRect(-11,-8,22,22,7);ctx.fill();
  ctx.fillStyle='#d6e5ef';ctx.fillRect(-7,-3,14,3);ctx.fillStyle='#47cbd6';ctx.fillRect(-8,3,16,7);
  ctx.fillStyle='#c98f70';ctx.beginPath();ctx.arc(0,-17,9,0,Math.PI*2);ctx.fill();
  ctx.fillStyle='#28313b';ctx.beginPath();ctx.arc(0,-20,9,Math.PI,Math.PI*2);ctx.fill();
  ctx.fillStyle='#18283a';ctx.fillRect(2,-18,2,2);ctx.restore();
}
function drawWeather(){if(state.weather==='storm'){ctx.fillStyle='rgba(10,16,32,.18)';ctx.fillRect(0,0,W,H);if(Math.sin(elapsed*3.1)>.985){ctx.fillStyle='rgba(220,235,255,.22)';ctx.fillRect(0,0,W,H);}}if(state.weather==='rain'||state.weather==='storm'){ctx.strokeStyle='rgba(205,232,255,.42)';ctx.lineWidth=1;for(let i=0;i<150;i++){const x=(i*97+elapsed*280)%W,y=(i*53+elapsed*410)%H;ctx.beginPath();ctx.moveTo(x,y);ctx.lineTo(x-6,y+15);ctx.stroke();}}else if(state.weather==='snow'){for(let i=0;i<85;i++){const x=(i*83+Math.sin(elapsed+i)*25)%W,y=(i*47+elapsed*32)%H;ctx.fillStyle='rgba(255,255,255,.8)';ctx.beginPath();ctx.arc(x,y,1.5+(i%3),0,Math.PI*2);ctx.fill();}}else if(state.weather==='fog'){const g=ctx.createLinearGradient(0,0,0,H);g.addColorStop(0,'rgba(210,224,228,.05)');g.addColorStop(1,'rgba(210,224,228,.43)');ctx.fillStyle=g;ctx.fillRect(0,0,W,H);}if(state.weather==='night'){ctx.fillStyle='rgba(4,10,27,.26)';ctx.fillRect(0,0,W,H);}}
function drawHUD(){ctx.fillStyle='rgba(5,14,24,.72)';ctx.beginPath();ctx.roundRect(16,14,Math.min(390,W-32),62,12);ctx.fill();ctx.fillStyle='#f1f7ff';ctx.font='bold 18px system-ui';ctx.fillText(state.title.slice(0,42),29,39);ctx.fillStyle='#9fb8ce';ctx.font='12px system-ui';ctx.fillText(state.environment.toUpperCase()+'  ·  '+state.weather.toUpperCase()+'  ·  '+formatTime(state.dayTime),29,59);if(editMode){ctx.fillStyle='rgba(241,199,91,.93)';ctx.beginPath();ctx.roundRect(W-190,17,172,30,8);ctx.fill();ctx.fillStyle='#18202b';ctx.font='bold 12px system-ui';ctx.fillText('MODE ÉDITION · '+placingKind.toUpperCase(),W-179,37);}}
function draw(){drawSky();drawGround();drawAmbient();ctx.save();ctx.save();ctx.scale(state.zoom,state.zoom);ctx.translate(W/(2*state.zoom)-camera.x,H/(2*state.zoom)-camera.y);if(state.showGrid){ctx.strokeStyle='rgba(225,241,255,.12)';ctx.lineWidth=1/state.zoom;const step=100;const left=camera.x-W/state.zoom/2,right=camera.x+W/state.zoom/2,top=camera.y-H/state.zoom/2,bottom=camera.y+H/state.zoom/2;for(let x=Math.floor(left/step)*step;x<right;x+=step){ctx.beginPath();ctx.moveTo(x,top);ctx.lineTo(x,bottom);ctx.stroke();}for(let y=Math.floor(top/step)*step;y<bottom;y+=step){ctx.beginPath();ctx.moveTo(left,y);ctx.lineTo(right,y);ctx.stroke();}}ctx.restore();for(let i=0;i<state.markers.length;i++){const m=state.markers[i],p=worldToScreen(m.x,m.y);if(p.x< -30||p.x>W+30||p.y< -30||p.y>H+30)continue;ctx.strokeStyle='#ffdc76';ctx.lineWidth=2;ctx.beginPath();ctx.arc(p.x,p.y,10,0,Math.PI*2);ctx.stroke();ctx.fillStyle='#ffdc76';ctx.font='11px system-ui';ctx.fillText('GEO '+(i+1),p.x+13,p.y+4);}drawUserObjects();drawPlayer();drawWeather();drawHUD();ctx.restore();}
function isSolid(o){return o.solid!==false&&['building','house','pond','rock','crate'].includes(o.kind);}
function collides(nx,ny){if(!state.collisions)return false;if(Math.abs(nx)>4900||Math.abs(ny)>4900)return true;for(const o of state.objects){if(!isSolid(o))continue;const r=18*o.scale+10;if(Math.hypot(nx-o.x,ny-o.y)<r)return true;}return false;}
function update(dt){if(!state.paused){let dx=0,dy=0;if(keys.has('ArrowLeft')||keys.has('a')||keys.has('q'))dx--;if(keys.has('ArrowRight')||keys.has('d'))dx++;if(keys.has('ArrowUp')||keys.has('w')||keys.has('z'))dy--;if(keys.has('ArrowDown')||keys.has('s'))dy++;const magnitude=Math.hypot(dx,dy)||1;const sprint=keys.has('shift')?1.8:1;const targetX=dx/magnitude*state.speed*sprint*60,targetY=dy/magnitude*state.speed*sprint*60;const accel=Math.min(1,dt*9);player.vx+=(targetX-player.vx)*accel;player.vy+=(targetY-player.vy)*accel;if(!dx&&!dy){player.vx*=Math.pow(.002,dt);player.vy*=Math.pow(.002,dt);}const nx=player.x+player.vx*dt,ny=player.y+player.vy*dt;if(!collides(nx,player.y))player.x=nx;else player.vx=0;if(!collides(player.x,ny))player.y=ny;else player.vy=0;player.x=clamp(player.x,-4900,4900);player.y=clamp(player.y,-4900,4900);if(Math.hypot(player.vx,player.vy)>4){player.walk+=dt;player.facing=Math.atan2(player.vy,player.vx);if(!userOverrides.has('position')){markManual('position');scheduleSave();}else if(frame%90===0)scheduleSave();}elapsed+=dt;state.dayTime=(state.dayTime+dt*.025)%24;}camera.x+=(player.x-camera.x)*Math.min(1,dt*5);camera.y+=(player.y-camera.y)*Math.min(1,dt*5);}
function loop(now){const dt=Math.min(.05,(now-last)/1000);last=now;update(dt);draw();frame++;fpsFrames++;if(now-fpsStart>=500){fps=Math.round(fpsFrames*1000/(now-fpsStart));fpsFrames=0;fpsStart=now;setText('fps',fps);}setText('frame',frame);setText('geo',Math.round(player.x)+', '+Math.round(player.y));setText('entity-count',state.objects.length);setText('time-label',formatTime(state.dayTime));requestAnimationFrame(loop);}
function setMove(direction,on){const map={up:'ArrowUp',down:'ArrowDown',left:'ArrowLeft',right:'ArrowRight'};if(on)keys.add(map[direction]);else keys.delete(map[direction]);}
document.addEventListener('keydown',e=>{const key=e.key.toLowerCase();if(['arrowleft','arrowright','arrowup','arrowdown',' ','w','a','s','d','z','q','shift','e'].includes(key)){const editing=['INPUT','SELECT','TEXTAREA'].includes(document.activeElement?.tagName);if(!editing){e.preventDefault();keys.add(key);if(key==='e')interactNearby();}}});document.addEventListener('focusin',e=>{if(['INPUT','SELECT','TEXTAREA'].includes(e.target?.tagName))keys.clear();});
document.addEventListener('keyup',e=>keys.delete(e.key.toLowerCase()));window.addEventListener('blur',()=>keys.clear());
document.querySelectorAll('[data-move]').forEach(btn=>{const d=btn.dataset.move;btn.addEventListener('pointerdown',e=>{e.preventDefault();btn.setPointerCapture?.(e.pointerId);setMove(d,true);});['pointerup','pointercancel','lostpointercapture'].forEach(ev=>btn.addEventListener(ev,()=>setMove(d,false)));});
function selectObject(o){selectedId=o?.id||null;$('object-name').value=o?.name||'';$('object-color').value=safeColor(o?.color);$('object-scale').value=o?.scale||1;$('object-kind').value=o?.kind||placingKind;setText('selected-object',o?o.name+' · '+o.kind:'Aucun objet sélectionné');}
function addObjectAt(world){const o=makeObject(placingKind,world.x,world.y,'user');state.objects.push(o);selectObject(o);markManual('objects');scheduleSave();}
let draggingObjectId=null;
function canvasPoint(e){const r=canvas.getBoundingClientRect();return {x:(e.clientX-r.left)/r.width*W,y:(e.clientY-r.top)/r.height*H};}
canvas.addEventListener('pointerdown',e=>{const point=canvasPoint(e),world=screenToWorld(point.x,point.y);if(editMode){addObjectAt(world);return;}let best=null,bestDist=Infinity;for(const o of state.objects){const p=worldToScreen(o.x,o.y);const d=Math.hypot(p.x-point.x,p.y-point.y);if(d<Math.max(22,22*o.scale)&&d<bestDist){best=o;bestDist=d;}}if(best){selectObject(best);draggingObjectId=best.id;canvas.setPointerCapture?.(e.pointerId);}else{selectObject(null);draggingObjectId=null;}});
canvas.addEventListener('pointermove',e=>{if(!draggingObjectId||editMode)return;const o=objectById(draggingObjectId);if(!o)return;const point=canvasPoint(e),world=screenToWorld(point.x,point.y);o.x=clamp(world.x,-4900,4900);o.y=clamp(world.y,-4900,4900);markManual('objects');scheduleSave();});
function endObjectDrag(){draggingObjectId=null;}
canvas.addEventListener('pointerup',endObjectDrag);canvas.addEventListener('pointercancel',endObjectDrag);
$('pause-btn').onclick=()=>{state.paused=!state.paused;$('pause-btn').textContent=state.paused?'Reprendre':'Pause';};
$('edit-toggle').onclick=()=>{editMode=!editMode;$('edit-toggle').textContent=editMode?'Terminer l’édition':'Mode édition';canvas.style.cursor=editMode?'crosshair':'grab';};
$('object-kind').onchange=e=>{placingKind=e.target.value;markManual('objects');};
$('object-name').onchange=e=>{const o=objectById(selectedId);if(o){o.name=e.target.value.slice(0,40);markManual('objects');scheduleSave();selectObject(o);}};
$('object-color').onchange=e=>{const o=objectById(selectedId);if(o){o.color=safeColor(e.target.value);markManual('objects');scheduleSave();}};
$('object-scale').oninput=e=>{const o=objectById(selectedId);if(o){o.scale=Number(e.target.value);markManual('objects');scheduleSave();}};
$('delete-object').onclick=()=>{if(selectedId){state.objects=state.objects.filter(o=>o.id!==selectedId);selectedId=null;selectObject(null);markManual('objects');scheduleSave();}};
$('marker-btn').onclick=()=>{state.markers.push({x:player.x,y:player.y});markManual('markers');scheduleSave();};
$('clear-btn').onclick=()=>{state.markers=[];markManual('markers');scheduleSave();};
$('reset-btn').onclick=()=>{player.x=0;player.y=0;player.vx=0;player.vy=0;markManual('position');scheduleSave();};
$('environment').onchange=e=>{state.environment=e.target.value;markManual('environment');scheduleSave();};$('weather').onchange=e=>{state.weather=e.target.value;markManual('weather');scheduleSave();};$('speed').oninput=e=>{state.speed=Number(e.target.value);markManual('speed');scheduleSave();};$('scene-name').oninput=e=>{state.title=e.target.value||'PST Interactive World';$('scene-title').textContent=state.title;markManual('title');};$('day-time').oninput=e=>{state.dayTime=Number(e.target.value);markManual('dayTime');scheduleSave();};$('zoom').oninput=e=>{state.zoom=Number(e.target.value);markManual('zoom');scheduleSave();};$('grid-toggle').onchange=e=>{state.showGrid=e.target.checked;markManual('showGrid');scheduleSave();};$('collision-toggle').onchange=e=>{state.collisions=e.target.checked;markManual('collisions');scheduleSave();};
$('marker-btn').title='Place un repère à la position actuelle';
$('save-scene').onclick=()=>saveScene();
$('reset-pst-priority').onclick=()=>{userOverrides.clear();state.overrides=[];setText('pst-sync-mode','Priorité aux paramètres PST');saveScene().then(()=>syncPST(true));};
function scheduleSave(){clearTimeout(saveTimer);saveTimer=setTimeout(saveScene,350);}
async function saveScene(){state.x=player.x;state.y=player.y;state.title=$('scene-name').value||state.title;state.overrides=Array.from(userOverrides);const payload={...state,overrides:state.overrides,objects:state.objects.map(o=>({...o})),markers:state.markers.map(m=>({...m}))};setText('save-status','Enregistrement…');try{const r=await fetch('/api/scene',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(payload)});if(!r.ok)throw Error('HTTP '+r.status);setText('save-status','Scène sauvegardée');}catch(e){setText('save-status','Serveur indisponible : sauvegarde locale non transmise');}}
async function loadScene(){try{const r=await fetch('/api/scene');if(!r.ok)return;const s=await r.json();Object.assign(state,s);player.x=Number(s.x)||0;player.y=Number(s.y)||0;state.objects=(Array.isArray(s.objects)?s.objects:[]).map(o=>normalizeObject(o,o.origin||'user')).filter(Boolean);state.markers=Array.isArray(s.markers)?s.markers.slice(0,300):[];userOverrides=new Set(Array.isArray(s.overrides)?s.overrides:[]);setText('pst-sync-mode',userOverrides.size?'Modifications locales prioritaires':'Synchronisation PST active');setStateToControls();}catch(e){setText('save-status','Mode de démonstration local');}}
function mergePSTObjects(objects){if(!Array.isArray(objects))return;const user=state.objects.filter(o=>o.origin!=='pst');const incoming=objects.map(o=>normalizeObject(o,'pst')).filter(Boolean);state.objects=[...user,...incoming].slice(0,250);}
async function syncPST(force=false){try{const r=await fetch('/api/status',{cache:'no-store'});if(!r.ok)return;const d=await r.json();if(!d.analyzed_at||(!force&&d.analyzed_at===lastSync))return;lastSync=d.analyzed_at;const c=d.scene_config||{};if(c.title&&!userOverrides.has('title')){state.title=c.title;$('scene-name').value=c.title;setText('scene-title',c.title);}if(c.description)setText('scene-description',c.description);if(c.environment&&!userOverrides.has('environment')&&['city','nature','space','studio'].includes(c.environment.toLowerCase()))state.environment=c.environment.toLowerCase();if(c.weather&&!userOverrides.has('weather')&&['clear','rain','snow','fog','night','storm'].includes(c.weather))state.weather=c.weather;if(c.speed!==undefined&&!userOverrides.has('speed'))state.speed=clamp(Number(c.speed)||state.speed,1,9);if(c.dayTime!==undefined&&!userOverrides.has('dayTime'))state.dayTime=clamp(Number(c.dayTime)||0,0,24);if(c.zoom!==undefined&&!userOverrides.has('zoom'))state.zoom=clamp(Number(c.zoom)||1,.7,1.6);if(c.collisions!==undefined&&!userOverrides.has('collisions'))state.collisions=!!c.collisions;if(c.showGrid!==undefined&&!userOverrides.has('showGrid'))state.showGrid=!!c.showGrid;if(c.spawn&&!userOverrides.has('position')){player.x=clamp(Number(c.spawn.x)||0,-4900,4900);player.y=clamp(Number(c.spawn.y)||0,-4900,4900);}if(Array.isArray(c.markers)&&!userOverrides.has('markers'))state.markers=c.markers.slice(0,300);if(c.accent)canvas.style.setProperty('--scene-accent',safeColor(c.accent));if(c.background)canvas.style.setProperty('--scene-background',safeColor(c.background));if(Array.isArray(c.objects)&&!userOverrides.has('objects'))mergePSTObjects(c.objects);setStateToControls();setText('core-state',d.core_interpreter?.state||'ACTIF');setText('pst-sync-time',new Date(d.analyzed_at).toLocaleTimeString());setText('pst-sync-mode',userOverrides.size?'Modifications locales prioritaires':'Synchronisé PST');}catch(e){setText('pst-sync-mode','Connexion API en attente');}}
function interactNearby(){let nearest=null,dist=110;for(const o of state.objects){const d=Math.hypot(o.x-player.x,o.y-player.y);if(d<dist){nearest=o;dist=d;}}if(nearest){selectObject(nearest);setText('interaction-message','Interaction : '+nearest.name);}}
loadScene().then(()=>syncPST(true));setInterval(()=>syncPST(false),1000);setInterval(()=>{if(!state.paused&&state.dayTime>=24)state.dayTime=0;},1000);requestAnimationFrame(loop);
})();



function updateNPCs(dt){
  if(!Array.isArray(state.objects))return;
  const npcs=state.objects.filter(o=>o.kind==='npc');
  const hour=Number(state.dayTime)||12;
  for(const o of npcs){
    if(!o.brain)o.brain={dx:0,dy:0,remaining:0,seed:Math.abs(((o.x||0)*31+(o.y||0)*17)|0)%997,mode:'wander',socialCooldown:0,think:0};
    const b=o.brain;b.remaining-=dt;b.socialCooldown=Math.max(0,b.socialCooldown-dt);b.think-=dt;
    const role=String(o.role||o['npc-role']||'citizen').toLowerCase();
    const routine=String(o.routine||o['npc-routine']||'daily').toLowerCase();
    const homeX=Number.isFinite(o.homeX)?o.homeX:(o.homeX=Number(o.x)||0);
    const homeY=Number.isFinite(o.homeY)?o.homeY:(o.homeY=Number(o.y)||0);
    const toPlayer=Math.hypot((player.x||0)-(o.x||0),(player.y||0)-(o.y||0));
    if(toPlayer<72&&b.socialCooldown<=0&&Math.random()<dt*.11){
      const greetings=['Bonjour ! Vous cherchez quelque chose ?','La circulation est dense aujourd’hui.','Bienvenue dans le quartier.','Je connais un endroit intéressant plus loin.'];
      o.dialogue=greetings[Math.floor(Math.random()*greetings.length)];o.dialogueUntil=elapsed+3.8;b.socialCooldown=10;b.mode='greet';
    }
    let targetX=o.x||0,targetY=o.y||0;
    const workHours=hour>=7&&hour<19;
    if(b.think<=0){
      b.think=2.2+hash(b.seed,Math.floor(elapsed),12)*2.4;
      if(role.includes('guard')||routine.includes('patrol'))b.mode='patrol';
      else if(role.includes('worker')||routine.includes('work'))b.mode=workHours?'work':'rest';
      else if(role.includes('vendor')||routine.includes('shop'))b.mode=workHours?'social':'rest';
      else if(role.includes('resident')||routine.includes('home'))b.mode=workHours?'commute':'rest';
      else b.mode='wander';
      const angle=hash(b.seed,Math.floor(elapsed*1.3),Math.floor(frame/90))*Math.PI*2;
      const radius=b.mode==='patrol'?115:b.mode==='wander'?78:b.mode==='commute'?155:22;
      b.targetX=homeX+Math.cos(angle)*radius;b.targetY=homeY+Math.sin(angle)*radius;
      if(b.mode==='rest'||b.mode==='social'){b.targetX=homeX;b.targetY=homeY;}
    }
    if(b.mode==='greet'&&toPlayer<110){targetX=o.x||0;targetY=o.y||0;}
    else {targetX=Number(b.targetX)||homeX;targetY=Number(b.targetY)||homeY;}
    const vx=targetX-(o.x||0),vy=targetY-(o.y||0),dist=Math.hypot(vx,vy);
    if(dist>7&&b.mode!=='greet'){
      const pace=b.mode==='commute'?25:b.mode==='patrol'?17:b.mode==='wander'?12:5;
      const nx=(o.x||0)+(vx/(dist||1))*pace*dt,ny=(o.y||0)+(vy/(dist||1))*pace*dt;
      if(!collides(nx,o.y||0)&&!collides(o.x||0,ny)){o.x=nx;o.y=ny;}else{b.think=0;b.targetX=homeX;b.targetY=homeY;}
    }
    if(b.socialCooldown<=0){
      const other=npcs.find(n=>n!==o&&Math.hypot((n.x||0)-(o.x||0),(n.y||0)-(o.y||0))<34);
      if(other&&Math.random()<dt*.08){o.dialogue='Bonjour, comment va le quartier ?';o.dialogueUntil=elapsed+2.8;other.dialogue='Tout va bien, merci !';other.dialogueUntil=elapsed+2.8;b.socialCooldown=12;if(other.brain)other.brain.socialCooldown=12;}
    }
  }
}


/* PST_WORLD_RUNTIME_340 */
(()=>{
'use strict';
if(window.__PST_WORLD_RUNTIME_340__) return;
window.__PST_WORLD_RUNTIME_340__=true;
const canvas=document.getElementById('pst-world');
if(!canvas) return;
const wrap=canvas.closest('.canvas-wrap');
const toolbar=document.querySelector('.game-toolbar');
const worldEditor=document.querySelector('.world-editor');
const gameEditor=toolbar?.querySelector('.game-editor');
const $=id=>document.getElementById(id);

const css=document.createElement('style');
css.textContent=`
.canvas-wrap{position:relative!important;width:100%;min-height:clamp(430px,72dvh,1050px);isolation:isolate;background:#08131f}
.canvas-wrap canvas{display:block;width:100%;max-width:none;height:auto;min-height:430px;object-fit:fill}
.game-shell{width:min(100%,1920px);max-width:none;margin:12px auto;padding:clamp(8px,1.5vw,20px)}
.game-heading h2,.game-heading p,header h1{animation:pstIntro .95s cubic-bezier(.2,.8,.2,1) both}
.game-heading p{animation-delay:.16s}header h1{animation-delay:.05s}
@keyframes pstIntro{from{opacity:0;transform:translateY(24px);filter:blur(5px)}to{opacity:1;transform:translateY(0);filter:blur(0)}}
.game-toolbar{position:absolute!important;z-index:20;left:10px;right:10px;bottom:10px;display:grid!important;grid-template-columns:auto minmax(0,1fr);gap:8px;padding:9px;border:1px solid #8dbbd066;border-radius:16px;background:linear-gradient(180deg,#07111dcc,#06101df2);backdrop-filter:blur(14px);box-shadow:0 10px 35px #0008;max-height:44%;overflow:auto;overscroll-behavior:contain;padding-bottom:max(9px,env(safe-area-inset-bottom))}
.game-toolbar .dpad{grid-row:1;align-self:center}.game-toolbar .game-actions{grid-row:1;align-content:center;gap:6px}.game-toolbar .game-actions button{min-height:38px;padding:7px 10px;font-size:12px}
.pst-world-settings{grid-column:1/-1;border-top:1px solid #53738b66;padding-top:6px}.pst-world-settings>summary{cursor:pointer;list-style:none;font-weight:800;color:#9af0e8;padding:7px 8px}.pst-world-settings>summary::-webkit-details-marker{display:none}.pst-world-settings>summary:after{content:'＋';float:right}.pst-world-settings[open]>summary:after{content:'−'}
.pst-world-settings .game-editor,.pst-world-settings .world-editor{position:static!important;display:flex;max-height:none;width:100%;margin:6px 0 0;overflow:visible;grid-column:auto;background:#091827ef}
.pst-world-settings .world-editor{display:block}.pst-world-settings .world-editor-controls{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,145px),1fr))}
.pst-media-overlay{position:absolute;z-index:12;top:12px;right:12px;width:min(38%,440px);max-height:43%;display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,150px),1fr));gap:8px;overflow:auto;padding:8px;border-radius:14px;background:#07111dbb;border:1px solid #a6d4e344;backdrop-filter:blur(10px);pointer-events:auto}
.pst-media-overlay:empty{display:none}.pst-media-card{min-width:0;overflow:hidden;border:1px solid #7599b055;border-radius:11px;background:#0b1b2b;color:#eaf5ff}.pst-media-card strong{display:block;padding:6px 8px;font-size:11px;overflow-wrap:anywhere}.pst-media-card img,.pst-media-card video{display:block;width:100%;max-height:210px;object-fit:cover;background:#02080e}.pst-media-card audio{display:block;width:calc(100% - 12px);margin:6px}.pst-media-card a{color:inherit;text-decoration:none}
.pst-mission-panel{grid-column:1/-1;padding:8px;border-top:1px solid #53738b66}.pst-mission-panel h3{margin:3px 0 8px;font-size:13px;color:#ffd98c}.pst-mission-list{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,200px),1fr));gap:7px}.pst-mission-card{padding:8px;border:1px solid #42647e;border-radius:9px;background:#0a1928}.pst-mission-card p{margin:4px 0;color:#bdd0df;font-size:11px}.pst-mission-card button{margin:3px 4px 0 0;padding:6px 9px;font-size:11px}
.pst-runtime-badge{position:absolute;z-index:13;left:12px;top:12px;padding:7px 10px;border:1px solid #77d8c855;border-radius:10px;background:#07111dc7;color:#c9fff1;font-size:11px;pointer-events:none}
@media(max-width:700px){.canvas-wrap{min-height:clamp(500px,76dvh,980px)}.game-toolbar{left:5px;right:5px;bottom:5px;max-height:48%;padding:6px;grid-template-columns:88px minmax(0,1fr)}.game-toolbar .game-actions button{flex:1 1 90px;font-size:11px;padding:6px}.pst-media-overlay{top:7px;right:7px;width:min(55%,300px);max-height:38%;grid-template-columns:1fr}.pst-media-card img,.pst-media-card video{max-height:125px}.dpad button{min-width:38px!important;min-height:38px!important}}
@media(max-width:420px){.game-toolbar{grid-template-columns:78px 1fr}.game-toolbar .game-actions button{flex:1 1 75px;font-size:10px}.pst-world-settings .world-editor-controls{grid-template-columns:1fr}}
@media(prefers-reduced-motion:reduce){header h1,.game-heading h2,.game-heading p{animation:none!important}}
`;
document.head.appendChild(css);

if(wrap&&toolbar){
  if(worldEditor){
    const settings=document.createElement('details');settings.className='pst-world-settings';
    const summary=document.createElement('summary');summary.textContent='Paramètres, éditeur et progression';
    settings.appendChild(summary);
    if(gameEditor)settings.appendChild(gameEditor);
    settings.appendChild(worldEditor);
    toolbar.appendChild(settings);
  }
  wrap.appendChild(toolbar);
}
const badge=document.createElement('div');badge.className='pst-runtime-badge';badge.textContent='PST WORLD RUNTIME 3.4 · synchronisation active';wrap?.appendChild(badge);
const mediaLayer=document.createElement('div');mediaLayer.className='pst-media-overlay';mediaLayer.id='pst-media-overlay';wrap?.appendChild(mediaLayer);
const missionPanel=document.createElement('section');missionPanel.className='pst-mission-panel';missionPanel.innerHTML='<h3>MISSIONS DU MONDE</h3><div class="pst-mission-list" id="pst-mission-list"></div><small id="pst-progress-score">Progression sauvegardée localement sur le serveur.</small>';
toolbar?.querySelector('.pst-world-settings')?.appendChild(missionPanel);

function safeMediaSource(src){try{const u=new URL(String(src||''),location.href);return['http:','https:'].includes(u.protocol)?u.href:'';}catch(_){return '';}}
function renderMedia(items){
  if(!mediaLayer)return;
  const signature=JSON.stringify(items||[]);
  if(mediaLayer.dataset.signature===signature)return;
  mediaLayer.dataset.signature=signature;mediaLayer.replaceChildren();
  for(const item of (Array.isArray(items)?items:[]).slice(0,30)){
    const src=safeMediaSource(item.src);if(!src)continue;
    const card=document.createElement('article');card.className='pst-media-card';
    const title=document.createElement('strong');title.textContent=item.title||'Média PST';card.appendChild(title);
    if(item.type==='image'){
      const node=document.createElement('img');node.src=src;node.alt=item.alt||item.title||'Image';node.loading='lazy';node.decoding='async';
      const link=document.createElement('a');link.href=safeMediaSource(item.href)||src;link.target='_blank';link.rel='noopener noreferrer';link.appendChild(node);card.appendChild(link);
    }else if(item.type==='video'){
      const node=document.createElement('video');node.src=src;node.controls=item.controls!==false;node.playsInline=true;node.preload='metadata';node.loop=!!item.loop;node.muted=item.muted!==false;if(item.poster)node.poster=safeMediaSource(item.poster);if(item.autoplay&&node.muted)node.autoplay=true;card.appendChild(node);
    }else if(item.type==='audio'){
      const node=document.createElement('audio');node.src=src;node.controls=item.controls!==false;node.preload='metadata';node.loop=!!item.loop;card.appendChild(node);
    }else continue;
    mediaLayer.appendChild(card);
  }
}

let missions=[],mediaItems=[],inFlight=false;let progress={score:0,level:1,missions:{}};let lastStatusStamp='';
function renderMissions(){
 const host=$('pst-mission-list');if(!host)return;host.replaceChildren();
 for(const mission of missions){
  const id=String(mission.id||'mission').slice(0,48);const status=progress.missions?.[id]||'available';
  const card=document.createElement('article');card.className='pst-mission-card';
  const title=document.createElement('strong');title.textContent=mission.title||id;card.appendChild(title);
  const desc=document.createElement('p');desc.textContent=mission.description||'Objectif.';card.appendChild(desc);
  const action=document.createElement('button');action.type='button';action.dataset.mission=id;
  action.textContent=status==='completed'?'Terminée':status==='active'?'Terminer':'Démarrer';action.disabled=status==='completed';card.appendChild(action);
  host.appendChild(card);
 }
 const score=$('pst-progress-score');if(score)score.textContent='Score : '+(progress.score||0)+' · Niveau : '+(progress.level||1);
}
async function saveProgress(){
 try{const r=await fetch('/api/scene',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({gameProgress:progress})});if(!r.ok)throw Error('HTTP '+r.status);}
 catch(_){try{localStorage.setItem('pst-world-progress-v340',JSON.stringify(progress));}catch(__){}}
 renderMissions();
}
missionPanel.addEventListener('click',e=>{
 const button=e.target.closest('button[data-mission]');if(!button)return;
 const id=button.dataset.mission;const item=missions.find(m=>String(m.id||'mission')===id);if(!item)return;
 const old=progress.missions[id]||'available';
 if(old==='available')progress.missions[id]='active';
 else if(old==='active'){progress.missions[id]='completed';progress.score=Math.min(99999999,(Number(progress.score)||0)+(Number(item.reward)||0));}
 saveProgress();
});

async function refreshRuntime(){
 if(inFlight) return;
 inFlight=true;
 try{
  const [statusResponse,sceneResponse]=await Promise.all([fetch('/api/status',{cache:'no-store'}),fetch('/api/scene',{cache:'no-store'})]);
  if(statusResponse.ok){
   const data=await statusResponse.json();const config=data.scene_config||{};
   const stamp=String(data.analyzed_at||'')+'|'+JSON.stringify(config.media||[])+JSON.stringify(config.missions||[]);
   if(stamp!==lastStatusStamp){lastStatusStamp=stamp;mediaItems=Array.isArray(config.media)?config.media:[];renderMedia(mediaItems);missions=Array.isArray(config.missions)?config.missions:[];renderMissions();}
  }
  if(sceneResponse.ok){const saved=await sceneResponse.json();if(saved.gameProgress&&typeof saved.gameProgress==='object'){progress={score:Number(saved.gameProgress.score)||0,level:Number(saved.gameProgress.level)||1,missions:saved.gameProgress.missions||{}};renderMissions();}}
 }catch(_){}finally{inFlight=false;}
}
refreshRuntime();setInterval(refreshRuntime,1200);
window.addEventListener('beforeunload',()=>{try{mediaLayer.querySelectorAll('video,audio').forEach(m=>m.pause());}catch(_){}});
})();

