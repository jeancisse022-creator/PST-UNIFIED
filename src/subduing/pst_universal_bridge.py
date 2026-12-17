#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""PST Universal Interpreter + AI Bridge + Native Web Preview.

Ajout non destructif : ce moteur ne remplace ni pst.py, ni PST CORE, ni les
moteurs existants. Il les découvre et les consulte par des adaptateurs.
Les sources PST restent déclaratives : aucun code natif/tiers n'est exécuté.
"""
from __future__ import annotations

import argparse
import ast
import csv
import html
import mimetypes
import urllib.parse
import importlib.util
import inspect
import json
import os
import re
import shutil
import socket
import sys
import threading
import time
import traceback
import urllib.error
import urllib.request
import webbrowser
from collections import Counter, defaultdict
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any, Iterable

ENGINE_NAME = "PST UNIVERSAL INTERPRETER + AI + NATIVE WEB"
ENGINE_VERSION = "3.4.0"
POLL_SECONDS = 1.0
MAX_AI_WORKERS = 4
AI_TIMEOUT_SECONDS = 8


# Moteur Canvas intégré : ce fichier fonctionne seul, sans fichier JavaScript séparé.
_WORLD_JS = r"""(()=>{
'use strict';
const canvas=document.getElementById('pst-world');
if(!canvas) return;
const ctx=canvas.getContext('2d',{alpha:false});
const $=id=>document.getElementById(id);
const W=canvas.width,H=canvas.height;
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
function resizeCanvas(){const dpr=Math.min(window.devicePixelRatio||1,2);const rect=canvas.getBoundingClientRect();if(rect.width<1)return;const desiredH=rect.width*H/W;canvas.style.height=desiredH+'px';const bw=Math.round(rect.width*dpr),bh=Math.round(desiredH*dpr);if(canvas.width!==bw||canvas.height!==bh){canvas.width=bw;canvas.height=bh;}ctx.setTransform(canvas.width/W,0,0,canvas.height/H,0,0);}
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
function drawObject(o,screen=false){const p=screen?{x:o.x,y:o.y}:worldToScreen(o.x,o.y);const scale=o.scale*state.zoom;ctx.save();ctx.translate(p.x,p.y);ctx.scale(scale,scale);ctx.fillStyle=o.color;ctx.strokeStyle='#14232b';ctx.lineWidth=2;switch(o.kind){case'tree':ctx.fillStyle='#705540';ctx.fillRect(-5,0,10,24);ctx.fillStyle=o.color;ctx.beginPath();ctx.arc(0,-8,20,0,Math.PI*2);ctx.fill();ctx.beginPath();ctx.arc(-12,-2,13,0,Math.PI*2);ctx.fill();ctx.beginPath();ctx.arc(12,-1,13,0,Math.PI*2);ctx.fill();break;case'building':case'house':ctx.fillRect(-24,-34,48,55);ctx.fillStyle='#f4d99a';for(let x=-15;x<16;x+=15)for(let y=-24;y<10;y+=15)ctx.fillRect(x,y,7,8);ctx.fillStyle='#503f39';ctx.fillRect(-8,4,16,17);ctx.beginPath();ctx.moveTo(-30,-34);ctx.lineTo(0,-55);ctx.lineTo(30,-34);ctx.closePath();ctx.fillStyle=o.kind==='house'?'#9a5a4b':'#394d5a';ctx.fill();break;case'bench':ctx.fillRect(-22,-4,44,7);ctx.fillRect(-19,4,5,13);ctx.fillRect(14,4,5,13);ctx.fillRect(-22,-13,44,7);break;case'lamp':ctx.fillStyle='#25323b';ctx.fillRect(-3,-32,6,52);ctx.fillStyle='#fff1b1';ctx.beginPath();ctx.arc(0,-35,7,0,Math.PI*2);ctx.fill();ctx.shadowColor='#ffe4a1';ctx.shadowBlur=15;ctx.fill();break;case'car':ctx.fillRect(-25,-10,50,19);ctx.fillStyle='#a9d9e9';ctx.fillRect(-12,-19,24,12);ctx.fillStyle='#111a24';ctx.beginPath();ctx.arc(-15,10,6,0,Math.PI*2);ctx.arc(15,10,6,0,Math.PI*2);ctx.fill();break;case'pond':ctx.beginPath();ctx.ellipse(0,0,32,20,0,0,Math.PI*2);ctx.fill();ctx.strokeStyle='#a5e6ed';ctx.stroke();break;case'rock':ctx.beginPath();ctx.moveTo(-20,13);ctx.lineTo(-14,-8);ctx.lineTo(0,-20);ctx.lineTo(19,-7);ctx.lineTo(22,13);ctx.closePath();ctx.fill();break;case'sign':ctx.fillRect(-3,-10,6,30);ctx.fillRect(-21,-28,42,19);ctx.fillStyle='#1c2734';ctx.font='bold 8px system-ui';ctx.textAlign='center';ctx.fillText((o.name||'PST').slice(0,9),0,-16);break;case'npc':{const step=Math.sin(elapsed*5+(o.x+o.y)*.01)*3;ctx.fillStyle=o.color;ctx.beginPath();ctx.roundRect(-9,-1+step,18,20,5);ctx.fill();ctx.fillStyle='#f1c9a5';ctx.beginPath();ctx.arc(0,-12,8,0,Math.PI*2);ctx.fill();ctx.fillStyle='#1b2837';ctx.fillRect(-7,17+step,5,9);ctx.fillRect(2,17-step,5,9);break;}default:ctx.fillRect(-12,-12,24,24);}if(o.id===selectedId){ctx.strokeStyle='#fff0a1';ctx.lineWidth=2;ctx.setLineDash([5,3]);ctx.strokeRect(-31,-57,62,82);ctx.setLineDash([]);}ctx.restore();}
function drawUserObjects(){for(const o of state.objects){const p=worldToScreen(o.x,o.y);if(p.x>-80&&p.x<W+80&&p.y>-90&&p.y<H+90)drawObject(o);}}
function drawAmbient(){if(state.environment==='city'){for(let i=-4;i<5;i++){const y=H/2+(i*240-camera.y*.5)%900;const x=((elapsed*34+i*230)% (W+120))-60;ctx.fillStyle=['#d75e51','#e0bf62','#8cb9c9'][Math.abs(i)%3];ctx.fillRect(x,y,38,17);ctx.fillStyle='#192735';ctx.fillRect(x+6,y+13,7,5);ctx.fillRect(x+25,y+13,7,5);}for(let i=0;i<10;i++){const wx=Math.floor(camera.x/260)*260+i*260;const py=H/2+(i*73-camera.y*.4)%H;const p=worldToScreen(wx,py);ctx.fillStyle='#f0cf98';ctx.beginPath();ctx.arc(p.x,p.y,4,0,Math.PI*2);ctx.fill();}}else if(state.environment==='nature'){for(let i=0;i<8;i++){const x=(i*149+elapsed*23)%W,y=90+(i*73)%260+Math.sin(elapsed*2+i)*14;ctx.strokeStyle='#f2f1d5';ctx.lineWidth=2;ctx.beginPath();ctx.moveTo(x-5,y);ctx.quadraticCurveTo(x,y-5,x+5,y);ctx.stroke();}}else if(state.environment==='space'){for(let i=0;i<4;i++){const x=(i*267+elapsed*18)%(W+50)-25,y=110+i*95+Math.sin(elapsed+i)*22;ctx.fillStyle='#8da8c8';ctx.beginPath();ctx.arc(x,y,8,0,Math.PI*2);ctx.fill();ctx.strokeStyle='#b9c9e7';ctx.stroke();}}}
function drawPlayer(){const x=W/2,y=H/2;const bob=Math.sin(player.walk*11)*Math.min(2,Math.hypot(player.vx,player.vy)*.12);ctx.save();ctx.translate(x,y+bob);ctx.shadowColor='#58e9ed';ctx.shadowBlur=18;ctx.fillStyle='#47cbd6';ctx.beginPath();ctx.roundRect(-12,-12,24,28,7);ctx.fill();ctx.shadowBlur=0;ctx.fillStyle='#ffe3c5';ctx.beginPath();ctx.arc(0,-18,10,0,Math.PI*2);ctx.fill();ctx.fillStyle='#1e2a3c';ctx.beginPath();ctx.arc(-3+Math.sin(player.facing)*3,-20,2,0,Math.PI*2);ctx.fill();ctx.fillStyle='#173d4a';ctx.fillRect(-8,13,6,10);ctx.fillRect(2,13,6,10);ctx.restore();}
function drawWeather(){if(state.weather==='rain'){ctx.strokeStyle='rgba(205,232,255,.42)';ctx.lineWidth=1;for(let i=0;i<150;i++){const x=(i*97+elapsed*280)%W,y=(i*53+elapsed*410)%H;ctx.beginPath();ctx.moveTo(x,y);ctx.lineTo(x-6,y+15);ctx.stroke();}}else if(state.weather==='snow'){for(let i=0;i<85;i++){const x=(i*83+Math.sin(elapsed+i)*25)%W,y=(i*47+elapsed*32)%H;ctx.fillStyle='rgba(255,255,255,.8)';ctx.beginPath();ctx.arc(x,y,1.5+(i%3),0,Math.PI*2);ctx.fill();}}else if(state.weather==='fog'){const g=ctx.createLinearGradient(0,0,0,H);g.addColorStop(0,'rgba(210,224,228,.05)');g.addColorStop(1,'rgba(210,224,228,.43)');ctx.fillStyle=g;ctx.fillRect(0,0,W,H);}if(state.weather==='night'){ctx.fillStyle='rgba(4,10,27,.26)';ctx.fillRect(0,0,W,H);}}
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
async function syncPST(force=false){try{const r=await fetch('/api/status',{cache:'no-store'});if(!r.ok)return;const d=await r.json();if(!d.analyzed_at||(!force&&d.analyzed_at===lastSync))return;lastSync=d.analyzed_at;const c=d.scene_config||{};if(c.title&&!userOverrides.has('title')){state.title=c.title;$('scene-name').value=c.title;setText('scene-title',c.title);}if(c.description)setText('scene-description',c.description);if(c.environment&&!userOverrides.has('environment')&&['city','nature','space','studio'].includes(c.environment.toLowerCase()))state.environment=c.environment.toLowerCase();if(c.weather&&!userOverrides.has('weather')&&['clear','rain','snow','fog','night'].includes(c.weather))state.weather=c.weather;if(c.speed!==undefined&&!userOverrides.has('speed'))state.speed=clamp(Number(c.speed)||state.speed,1,9);if(c.dayTime!==undefined&&!userOverrides.has('dayTime'))state.dayTime=clamp(Number(c.dayTime)||0,0,24);if(c.zoom!==undefined&&!userOverrides.has('zoom'))state.zoom=clamp(Number(c.zoom)||1,.7,1.6);if(c.collisions!==undefined&&!userOverrides.has('collisions'))state.collisions=!!c.collisions;if(c.showGrid!==undefined&&!userOverrides.has('showGrid'))state.showGrid=!!c.showGrid;if(c.spawn&&!userOverrides.has('position')){player.x=clamp(Number(c.spawn.x)||0,-4900,4900);player.y=clamp(Number(c.spawn.y)||0,-4900,4900);}if(Array.isArray(c.markers)&&!userOverrides.has('markers'))state.markers=c.markers.slice(0,300);if(c.accent)canvas.style.setProperty('--scene-accent',safeColor(c.accent));if(c.background)canvas.style.setProperty('--scene-background',safeColor(c.background));if(Array.isArray(c.objects)&&!userOverrides.has('objects'))mergePSTObjects(c.objects);setStateToControls();setText('core-state',d.core_interpreter?.state||'ACTIF');setText('pst-sync-time',new Date(d.analyzed_at).toLocaleTimeString());setText('pst-sync-mode',userOverrides.size?'Modifications locales prioritaires':'Synchronisé PST');}catch(e){setText('pst-sync-mode','Connexion API en attente');}}
function interactNearby(){let nearest=null,dist=110;for(const o of state.objects){const d=Math.hypot(o.x-player.x,o.y-player.y);if(d<dist){nearest=o;dist=d;}}if(nearest){selectObject(nearest);setText('interaction-message','Interaction : '+nearest.name);}}
loadScene().then(()=>syncPST(true));setInterval(()=>syncPST(false),1000);setInterval(()=>{if(!state.paused&&state.dayTime>=24)state.dayTime=0;},1000);requestAnimationFrame(loop);
})();

"""


def find_project_root() -> Path:
    override = os.environ.get("PST_ROOT")
    if override:
        return Path(override).expanduser().resolve()
    here = Path(__file__).resolve()
    for candidate in (here.parent.parent.parent, Path.cwd().resolve(), *here.parents):
        if (candidate / "pst.py").is_file() or (candidate / "PST_Registre_Syntaxes_v0_2.json").is_file():
            return candidate
    return here.parent.parent.parent


ROOT = find_project_root()
APP_DIR = ROOT / "PST_NATIVE_BROWSER_AI"
ENGINE_DIR = APP_DIR / "engines"
DATA_DIR = APP_DIR / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)
DRAFT_PATH = DATA_DIR / "PST_DISCOVERED_SYNTAXES.json"
SNAPSHOT_PATH = DATA_DIR / "PST_RUNTIME_REGISTRY.json"
REPORT_PATH = DATA_DIR / "PST_UNIVERSAL_TEST_REPORT.json"
SCENE_STATE_PATH = DATA_DIR / "PST_SCENE_STATE.json"


@dataclass
class SyntaxRecord:
    name: str
    meaning: str = "Définition non disponible dans les fichiers PST chargés."
    family: str = "À classer"
    category: str = "public"
    owner: str = "PST CORE"
    visibility: str = "public"
    nestable: bool = True
    status: str = "à vérifier"
    notes: str = ""
    source: str = ""


@dataclass
class SyntaxHit:
    name: str
    line: int
    raw: str
    value: str | None
    record: SyntaxRecord


@dataclass
class EngineFinding:
    engine: str
    syntax: str
    state: str
    detail: str


@dataclass
class AIResult:
    provider: str
    syntax: str
    state: str
    answer: str


def _read_json(path: Path) -> Any:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None


def _safe_literal_dict(path: Path, variable: str) -> dict[str, Any]:
    """Lit un dictionnaire Python littéral sans importer/exécuter le module."""
    if not path.is_file():
        return {}
    try:
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        for node in tree.body:
            if isinstance(node, ast.Assign):
                for target in node.targets:
                    if isinstance(target, ast.Name) and target.id == variable:
                        value = ast.literal_eval(node.value)
                        return value if isinstance(value, dict) else {}
    except (OSError, SyntaxError, ValueError):
        pass
    return {}


def _import_pst_core(path: Path):
    if not path.is_file():
        return None
    try:
        spec = importlib.util.spec_from_file_location("pst_core_for_universal_bridge", path)
        if not spec or not spec.loader:
            return None
        module = importlib.util.module_from_spec(spec)
        sys.modules[spec.name] = module
        spec.loader.exec_module(module)
        return module
    except Exception:
        return None


class RegistryStore:
    """Fusionne les registres existants sans modifier les fichiers originaux."""
    def __init__(self, root: Path):
        self.root = root
        self.records: dict[str, SyntaxRecord] = {}
        self.owners: set[str] = {"PST CORE", "PST GEO", "PST CONNECT ENGINE", "PST-CSE", "PST-X AI ENGINE", "PST-DEFENSE X"}
        self.source_files: list[Path] = []
        self.last_fingerprint: tuple = ()
        self._lock = threading.RLock()
        self.refresh(force=True)

    def _locate(self, filename: str) -> Path | None:
        candidates = [
            self.root / filename,
            self.root / "PST_NATIVE_BROWSER_AI" / filename,
            self.root / "data" / filename,
        ]
        for path in candidates:
            if path.is_file():
                return path
        # Recherche limitée au projet; ignore environnements/dossiers lourds.
        ignored = {".git", ".venv", "venv", "node_modules", "__pycache__", ".tox"}
        try:
            for path in self.root.rglob(filename):
                if any(part in ignored for part in path.parts):
                    continue
                return path
        except OSError:
            pass
        return None

    def _fingerprint(self) -> tuple:
        values = []
        candidates = set()
        names = (
            "pst.py", "PST_Registre_Syntaxes_v0_2.json",
            "PST_DICTIONARY_EXTENSION.py",
            "PST_Dictionnaire_Syntaxes_0_2_DRAFT.csv",
            "PST_NEST_X_Specification_0_2_DRAFT.json"
        )
        for name in names:
            found = self._locate(name)
            if found:
                candidates.add(found)

        raw_sources = os.environ.get("PST_SYNTAX_SOURCES", "")
        for item in raw_sources.split(os.pathsep):
            item = item.strip()
            if not item:
                continue
            candidate = Path(item).expanduser()
            if not candidate.is_absolute():
                candidate = self.root / candidate
            if candidate.is_file():
                candidates.add(candidate.resolve())
            elif candidate.is_dir():
                for pattern in ("*.json", "*.csv", "*.py"):
                    candidates.update(x.resolve() for x in candidate.rglob(pattern)
                                      if not any(part in {".git", ".venv", "venv",
                                      "node_modules", "__pycache__"} for part in x.parts))

        for base in (self.root, ENGINE_DIR):
            if base.is_dir():
                for pattern in ("*.json", "*.csv", "*.py"):
                    candidates.update(x.resolve() for x in base.rglob(pattern)
                                      if not any(part in {".git", ".venv", "venv",
                                      "node_modules", "__pycache__"} for part in x.parts))

        for path in sorted(candidates):
            try:
                stat = path.stat()
                values.append((str(path), stat.st_mtime_ns, stat.st_size))
            except OSError:
                pass
        return tuple(values)

    def refresh(self, force: bool = False) -> bool:
        with self._lock:
            fingerprint = self._fingerprint()
            if not force and fingerprint == self.last_fingerprint:
                return False
            merged: dict[str, SyntaxRecord] = {}
            owner_set = {"PST CORE", "PST GEO", "PST CONNECT ENGINE", "PST-CSE", "PST-X AI ENGINE", "PST-DEFENSE X"}
            paths: list[Path] = []

            # Les fichiers de travail complètent le dictionnaire principal; ils ne l'écrasent pas.
            nest_path = self._locate("PST_NEST_X_Specification_0_2_DRAFT.json")
            if nest_path:
                paths.append(nest_path)
                nest_data = _read_json(nest_path) or {}
                for item in nest_data.get("syntax_entries", []) if isinstance(nest_data, dict) else []:
                    if not isinstance(item, dict) or not item.get("name"):
                        continue
                    name = str(item["name"])
                    owner = str(item.get("owner_engine") or item.get("owner") or "PST CORE")
                    owner_set.update(x.strip() for x in owner.split("/") if x.strip())
                    merged.setdefault(name, SyntaxRecord(
                        name=name, meaning=str(item.get("meaning_in_prototype") or ""),
                        family=str(item.get("family") or "À classer"),
                        category=str(item.get("category") or "public"), owner=owner,
                        visibility=str(item.get("visibility_in_prototype") or "public"),
                        nestable=str(item.get("nestable_flag_in_prototype", "True")).lower() in {"true", "1", "yes"},
                        status=str(item.get("status_in_prototype") or "à vérifier"),
                        notes=str(item.get("notes_in_prototype") or ""), source="PST_NEST_X_Specification_0_2_DRAFT.json"))

            csv_path = self._locate("PST_Dictionnaire_Syntaxes_0_2_DRAFT.csv")
            if csv_path:
                paths.append(csv_path)
                try:
                    with csv_path.open("r", encoding="utf-8-sig", newline="") as stream:
                        for item in csv.DictReader(stream):
                            name = (item.get("name") or "").strip()
                            if not name:
                                continue
                            owner = (item.get("owner_engine") or "PST CORE").strip()
                            owner_set.update(x.strip() for x in owner.split("/") if x.strip())
                            merged.setdefault(name, SyntaxRecord(
                                name=name, meaning=(item.get("meaning_in_prototype") or "").strip(),
                                family=(item.get("family") or "À classer").strip(),
                                category=(item.get("category") or "public").strip(), owner=owner,
                                visibility=(item.get("visibility_in_prototype") or "public").strip(),
                                nestable=(item.get("nestable_flag_in_prototype") or "true").strip().lower() in {"true", "1", "yes"},
                                status=(item.get("status_in_prototype") or "à vérifier").strip(),
                                notes=(item.get("notes_in_prototype") or "").strip(), source="PST_Dictionnaire_Syntaxes_0_2_DRAFT.csv"))
                except (OSError, csv.Error):
                    pass

            reg_path = self._locate("PST_Registre_Syntaxes_v0_2.json")
            if reg_path:
                paths.append(reg_path)
                data = _read_json(reg_path) or {}
                for item in data.get("entries", []) if isinstance(data, dict) else []:
                    if not isinstance(item, dict) or not item.get("name"):
                        continue
                    owner = str(item.get("owner_prototype") or item.get("owner_engine") or "PST CORE")
                    owner_set.update(x.strip() for x in owner.split("/") if x.strip())
                    merged[str(item["name"])] = SyntaxRecord(
                        name=str(item["name"]),
                        meaning=str(item.get("meaning_prototype") or item.get("meaning") or ""),
                        family=str(item.get("family") or "À classer"),
                        category=str(item.get("category_prototype") or item.get("category") or "public"),
                        owner=owner,
                        visibility=str(item.get("visibility_prototype") or item.get("visibility") or "public"),
                        nestable=bool(item.get("nestable_prototype", item.get("nestable", True))),
                        status=str(item.get("status_prototype") or item.get("status") or "à vérifier"),
                        notes=str(item.get("notes") or ""),
                        source="PST_Registre_Syntaxes_v0_2.json",
                    )

            extension_path = self._locate("PST_DICTIONARY_EXTENSION.py")
            if extension_path:
                paths.append(extension_path)
                extension = _safe_literal_dict(extension_path, "PST_DICTIONARY_EXTENSION")
                for name, meaning in extension.items():
                    if not isinstance(name, str):
                        continue
                    old = merged.get(name)
                    if old:
                        if not old.meaning and isinstance(meaning, str):
                            old.meaning = meaning
                    else:
                        merged[name] = SyntaxRecord(name=name, meaning=str(meaning), source="PST_DICTIONARY_EXTENSION.py")

            core_path = self._locate("pst.py")
            if core_path:
                paths.append(core_path)
                core = _import_pst_core(core_path)
                if core:
                    for name, definition in getattr(core, "REGISTRY", {}).items():
                        owner = str(getattr(definition, "owner", "PST CORE"))
                        owner_set.update(x.strip() for x in owner.split("/") if x.strip())
                        old = merged.get(name)
                        row = SyntaxRecord(
                            name=name,
                            meaning=str(getattr(definition, "meaning", "")),
                            family=str(getattr(definition, "family", "À classer")),
                            category=str(getattr(definition, "category", "public")),
                            owner=owner,
                            visibility=str(getattr(definition, "visibility", "public")),
                            nestable=bool(getattr(definition, "nestable", True)),
                            status=str(getattr(definition, "status", "à vérifier")),
                            notes=str(getattr(definition, "notes", "")),
                            source="pst.py",
                        )
                        if old:
                            # Les définitions structurées du moteur source restent prioritaires.
                            if not old.meaning:
                                old.meaning = row.meaning
                            old.family = old.family if old.family != "À classer" else row.family
                            old.owner = old.owner if old.owner != "PST CORE" else row.owner
                        else:
                            merged[name] = row


            # Découverte étendue : sources explicites + dictionnaires PST récursifs.
            # Lecture déclarative uniquement : aucun script Python tiers n'est exécuté.
            extra_files = set()
            raw_sources = os.environ.get("PST_SYNTAX_SOURCES", "")
            for item in raw_sources.split(os.pathsep):
                item = item.strip()
                if not item:
                    continue
                candidate = Path(item).expanduser()
                if not candidate.is_absolute():
                    candidate = self.root / candidate
                if candidate.is_file():
                    extra_files.add(candidate.resolve())
                elif candidate.is_dir():
                    for pattern in ("*.json", "*.csv", "*.py"):
                        extra_files.update(x.resolve() for x in candidate.rglob(pattern)
                            if not any(part in {".git", ".venv", "venv", "node_modules",
                                               "__pycache__"} for part in x.parts))

            for base in (self.root, ENGINE_DIR):
                if base.is_dir():
                    for pattern in ("*.json", "*.csv", "*.py"):
                        extra_files.update(x.resolve() for x in base.rglob(pattern)
                            if not any(part in {".git", ".venv", "venv", "node_modules",
                                               "__pycache__"} for part in x.parts))

            for extra in sorted(extra_files):
                if extra in paths or extra == Path(__file__).resolve():
                    continue
                if extra.stat().st_size > 20_000_000:
                    continue
                try:
                    suffix = extra.suffix.lower()
                    if suffix == ".json":
                        data = _read_json(extra)
                        if data is None:
                            continue
                        def collect_json(obj):
                            if isinstance(obj, dict):
                                name = (obj.get("name") or obj.get("syntax") or
                                        obj.get("syntax_name") or obj.get("token"))
                                if isinstance(name, str) and name.strip():
                                    owner = str(obj.get("owner_engine") or
                                                obj.get("owner") or "PST DISCOVERED")
                                    owner_set.update(x.strip() for x in owner.split("/") if x.strip())
                                    merged.setdefault(name.strip(), SyntaxRecord(
                                        name=name.strip(),
                                        meaning=str(obj.get("meaning") or
                                                    obj.get("meaning_prototype") or ""),
                                        family=str(obj.get("family") or "À classer"),
                                        owner=owner, source=str(extra)))
                                for value in obj.values():
                                    collect_json(value)
                            elif isinstance(obj, list):
                                for value in obj:
                                    collect_json(value)
                        collect_json(data)
                        paths.append(extra)

                    elif suffix == ".csv":
                        with extra.open("r", encoding="utf-8-sig", newline="") as stream:
                            for row in csv.DictReader(stream):
                                name = (row.get("name") or row.get("syntax") or
                                        row.get("syntax_name") or row.get("token") or "").strip()
                                if name:
                                    owner = (row.get("owner_engine") or "PST DISCOVERED").strip()
                                    owner_set.update(x.strip() for x in owner.split("/") if x.strip())
                                    merged.setdefault(name, SyntaxRecord(
                                        name=name,
                                        meaning=row.get("meaning") or row.get("meaning_in_prototype") or "",
                                        family=row.get("family") or "À classer",
                                        owner=owner, source=str(extra)))
                        paths.append(extra)

                    elif suffix == ".py":
                        tree = ast.parse(extra.read_text(encoding="utf-8"), filename=str(extra))
                        for node in ast.walk(tree):
                            if isinstance(node, (ast.Assign, ast.AnnAssign)):
                                value_node = node.value
                                try:
                                    value = ast.literal_eval(value_node)
                                except Exception:
                                    continue
                                if isinstance(value, dict):
                                    for name, meaning in value.items():
                                        if isinstance(name, str) and name.strip():
                                            merged.setdefault(name.strip(), SyntaxRecord(
                                                name=name.strip(),
                                                meaning=str(meaning) if isinstance(meaning, str) else "",
                                                owner="PST PYTHON DICTIONARY",
                                                source=str(extra)))
                        paths.append(extra)
                except Exception as exc:
                    print(f"[DISCOVERY-WARN] {extra}: {exc}", file=sys.stderr)


            # Conserve les entrées provisoires apprises lors des analyses précédentes.
            with self._lock:
                self.records = merged
                self.owners = owner_set
                self.source_files = paths
                self.last_fingerprint = fingerprint
                snapshot = {
                    "engine": ENGINE_NAME,
                    "engine_version": ENGINE_VERSION,
                    "updated_at": datetime.now(timezone.utc).isoformat(),
                    "project_root": str(self.root),
                    "syntax_count": len(merged),
                    "engines": sorted(owner_set),
                    "sources": [str(p) for p in paths],
                    "syntaxes": {k: asdict(v) for k, v in sorted(merged.items())},
                }
                _atomic_json(SNAPSHOT_PATH, snapshot)
            return True

    def get(self, name: str) -> SyntaxRecord | None:
        with self._lock:
            exact = self.records.get(name)
            if exact:
                return exact
            for pattern, base in (
                (r"^cll-ling\(\d+\)-(?:tt|tl)$", "cll-ling"),
                (r"^tt-form-ling\(\d+\)$", "tt-form-ling"),
                (r"^tl-form-ling\(\d+\)$", "tl-form-ling"),
                (r"^btt-form-ling\(\d+\)-(?:tl|tx)-fg$", "btt-form-ling"),
                (r"^trs\(\d+\)$", "trs"),
                (r"^bn-.+$", "bn"),
            ):
                if re.fullmatch(pattern, name) and base in self.records:
                    base_row = self.records[base]
                    return SyntaxRecord(name=name, meaning=base_row.meaning, family=base_row.family,
                                        category=base_row.category, owner=base_row.owner,
                                        visibility=base_row.visibility, nestable=base_row.nestable,
                                        status=base_row.status, notes=base_row.notes,
                                        source=f"paramètre de {base}")
        return None

    def record_unknown(self, name: str, line: int, raw: str) -> None:
        """Archive une syntaxe candidate sans l'ajouter au dictionnaire officiel."""
        if not re.fullmatch(r"[A-Za-zÀ-ÿ_%*][A-Za-zÀ-ÿ0-9_%*()\-]*", name):
            return
        current = _read_json(DRAFT_PATH) or {"status": "candidats à valider par le créateur", "entries": {}}
        entries = current.setdefault("entries", {})
        entry = entries.setdefault(name, {"first_seen": datetime.now(timezone.utc).isoformat(), "occurrences": []})
        occurrence = {"line": line, "sample": raw[:240]}
        if occurrence not in entry["occurrences"]:
            entry["occurrences"].append(occurrence)
            entry["occurrences"] = entry["occurrences"][-50:]
        entry["last_seen"] = datetime.now(timezone.utc).isoformat()
        _atomic_json(DRAFT_PATH, current)


def _atomic_json(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    temporary.replace(path)


def strip_comments(line: str) -> str:
    result, quote, escaped = [], None, False
    for char in line:
        if escaped:
            result.append(char); escaped = False; continue
        if char == "\\":
            result.append(char); escaped = True; continue
        if quote:
            result.append(char)
            if char == quote:
                quote = None
        elif char in ("'", '"'):
            quote = char; result.append(char)
        elif char == "#":
            break
        else:
            result.append(char)
    return "".join(result)


def scan_source(source: str, registry: RegistryStore) -> tuple[list[SyntaxHit], list[dict[str, Any]]]:
    hits: list[SyntaxHit] = []
    unknown: list[dict[str, Any]] = []
    seen: set[tuple[str, int]] = set()
    for line_no, raw_line in enumerate(source.splitlines(), 1):
        clean = strip_comments(raw_line)
        if not clean.strip():
            continue
        assignment = re.match(r"^\s*([A-Za-zÀ-ÿ_%*][A-Za-zÀ-ÿ0-9_%*()\-]*)\s*=\s*(.*?)\s*$", clean)
        if assignment:
            key, value = assignment.groups()
            record = registry.get(key)
            if record:
                key_pair = (key, line_no)
                if key_pair not in seen:
                    hits.append(SyntaxHit(key, line_no, raw_line.strip(), value.strip(), record)); seen.add(key_pair)
            elif key not in {"id", "lang", "obj", "vers", "nm", "tp", "grm", "engines", "modules", "entities", "model", "chain", "trace", "name", "value"}:
                registry.record_unknown(key, line_no, raw_line.strip())
                unknown.append({"name": key, "line": line_no, "sample": raw_line.strip()[:200]})
        # Reconnait les syntaxes autonomes et celles placées dans les imbrications.
        tokens = re.findall(r"[A-Za-zÀ-ÿ_%*][A-Za-zÀ-ÿ0-9_%*\-]*(?:\([^\n()]{1,48}\))?", clean)
        for token in tokens:
            record = registry.get(token)
            if not record:
                continue
            pair = (token, line_no)
            if pair in seen:
                continue
            # Les mots-clés de métadonnées ne sont pas pris pour des syntaxes ordinaires.
            if token in {"EXPERIMENT", "OBSERVE", "INTERPRET", "VERIFY", "RESULT", "imb", "id"}:
                continue
            hits.append(SyntaxHit(token, line_no, raw_line.strip(), None, record)); seen.add(pair)
    return hits, unknown


class BaseEngineAdapter:
    name = "PST CORE"

    def analyze_syntax(self, hit: SyntaxHit) -> EngineFinding:
        owner_match = self.name in hit.record.owner.split(" / ") or self.name in hit.record.owner
        return EngineFinding(self.name, hit.name, "owner_match" if owner_match else "cross_checked",
                             "Syntaxe examinée dans le registre commun; propriétaire correspondant." if owner_match
                             else "Contrôle croisé effectué; ce moteur n'est pas le propriétaire déclaré.")


class PSTCoreAdapter(BaseEngineAdapter):
    name = "PST CORE"
    def analyze_syntax(self, hit: SyntaxHit) -> EngineFinding:
        return EngineFinding(self.name, hit.name, "recognized", f"Identifiée: {hit.record.family}. {hit.record.meaning}")


class PSTGeoAdapter(BaseEngineAdapter):
    name = "PST GEO"
    def analyze_syntax(self, hit: SyntaxHit) -> EngineFinding:
        geo = hit.record.owner.find("PST GEO") >= 0 or hit.name.startswith(("fg-", "ang", "crcl", "reg", "hex"))
        return EngineFinding(self.name, hit.name, "geometry_candidate" if geo else "cross_checked",
                             "Transmise au moteur géométrique pour contrôle des dimensions et formes." if geo
                             else "Contrôle croisé géométrique; aucune géométrie supposée.")


class PSTConnectAdapter(BaseEngineAdapter):
    name = "PST CONNECT ENGINE"
    def analyze_syntax(self, hit: SyntaxHit) -> EngineFinding:
        related = any(word in (hit.record.family + " " + hit.name).lower() for word in ("connect", "navig", "link", "web", "http", "wifi", "socket"))
        return EngineFinding(self.name, hit.name, "connectivity_candidate" if related else "cross_checked",
                             "Référencée pour l'interopérabilité et l'aperçu navigateur local; aucune connexion distante lancée." if related
                             else "Contrôle croisé CONNECT effectué sans ouvrir de réseau.")


class PSTCSEAdapter(BaseEngineAdapter):
    name = "PST-CSE"
    def analyze_syntax(self, hit: SyntaxHit) -> EngineFinding:
        restricted = hit.record.visibility in {"restricted", "confidential", "internal"} or hit.name in {
            "Syst-enrg-invi", "Syst-enrg-eye", "Syst-enrg-voix", "enrg-voice", "btt-eye"
        }
        return EngineFinding(self.name, hit.name, "security_review" if restricted else "cross_checked",
                             "Déclaration sensible: permissions et effets externes maintenus désactivés." if restricted
                             else "Vérification de sécurité: aucune action système déclenchée.")


class PSTAIAdapter(BaseEngineAdapter):
    name = "PST-X AI ENGINE"
    def analyze_syntax(self, hit: SyntaxHit) -> EngineFinding:
        return EngineFinding(self.name, hit.name, "ai_routed",
                             "Syntaxe transmise au répartiteur IA; les fournisseurs disponibles sont interrogés s'ils sont configurés.")


class PSTDefenseAdapter(BaseEngineAdapter):
    name = "PST-DEFENSE X"
    def analyze_syntax(self, hit: SyntaxHit) -> EngineFinding:
        related = hit.record.visibility == "restricted" or "PST-DEFENSE X" in hit.record.owner
        return EngineFinding(self.name, hit.name, "restricted_declaration_review" if related else "cross_checked",
                             "Contrôle de déclaration restreinte uniquement; aucune capacité de surveillance ou d'action activée." if related
                             else "Contrôle transversal défensif non-opérationnel.")


class GenericOwnerAdapter(BaseEngineAdapter):
    def __init__(self, engine_name: str):
        self.name = engine_name


class EngineBus:
    """Diffuse chaque syntaxe à tous les moteurs connus et modules compatibles."""
    def __init__(self, registry: RegistryStore):
        self.registry = registry
        self.adapters: list[Any] = [PSTCoreAdapter(), PSTGeoAdapter(), PSTConnectAdapter(), PSTCSEAdapter(), PSTAIAdapter(), PSTDefenseAdapter()]
        builtins = {adapter.name for adapter in self.adapters}
        for owner in sorted(registry.owners - builtins):
            self.adapters.append(GenericOwnerAdapter(owner))
        self.discover_plugins()

    def discover_plugins(self) -> None:
        if not ENGINE_DIR.is_dir():
            return
        reserved = {Path(__file__).resolve()}
        for path in sorted(ENGINE_DIR.rglob("*.py")):
            if path.resolve() in reserved or path.name.startswith("_") or path.stem == Path(__file__).stem:
                continue
            # N'importe que les modules déclarant explicitement l'interface PST plugin.
            try:
                tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
                declared = False
                for node in tree.body:
                    if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name == "register_pst_engine":
                        declared = True
                    if isinstance(node, ast.Assign):
                        for target in node.targets:
                            if isinstance(target, ast.Name) and target.id in {"PST_PLUGIN", "PST_ENGINE_ADAPTER"}:
                                declared = True
                if not declared:
                    continue
                spec = importlib.util.spec_from_file_location(f"pst_plugin_{path.stem}", path)
                if not spec or not spec.loader:
                    continue
                module = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(module)
                adapter = getattr(module, "PST_ENGINE_ADAPTER", None)
                if adapter and hasattr(adapter, "analyze_syntax"):
                    self.adapters.append(adapter)
                hook = getattr(module, "register_pst_engine", None)
                if callable(hook):
                    result = hook(self)
                    if result and hasattr(result, "analyze_syntax"):
                        self.adapters.append(result)
            except Exception as exc:
                print(f"[PLUGIN-WARN] {path.name}: {exc}", file=sys.stderr)

    def broadcast(self, hit: SyntaxHit) -> list[EngineFinding]:
        findings: list[EngineFinding] = []
        for adapter in list(self.adapters):
            try:
                finding = adapter.analyze_syntax(hit)
                if isinstance(finding, EngineFinding):
                    findings.append(finding)
                elif isinstance(finding, dict):
                    findings.append(EngineFinding(str(finding.get("engine", getattr(adapter, "name", "PLUGIN"))), hit.name,
                                                  str(finding.get("state", "checked")), str(finding.get("detail", finding))))
            except Exception as exc:
                findings.append(EngineFinding(str(getattr(adapter, "name", "PLUGIN")), hit.name, "adapter_error", str(exc)))
        return findings


def load_ai_backends() -> list[dict[str, str]]:
    """Configuration JSON optionnelle; aucun secret n'est écrit dans les fichiers PST."""
    raw = os.environ.get("PST_AI_BACKENDS_JSON", "").strip()
    config_path = os.environ.get("PST_AI_CONFIG", "").strip()
    if not raw and config_path:
        try:
            raw = Path(config_path).expanduser().read_text(encoding="utf-8")
        except OSError:
            raw = ""
    if not raw:
        return []
    try:
        data = json.loads(raw)
    except json.JSONDecodeError:
        return []
    if not isinstance(data, list):
        return []
    results = []
    for item in data:
        if not isinstance(item, dict) or not item.get("name") or not item.get("url"):
            continue
        key_env = str(item.get("api_key_env", ""))
        api_key = os.environ.get(key_env, "") if key_env else str(item.get("api_key", ""))
        results.append({
            "name": str(item["name"]),
            "type": str(item.get("type", "openai")),
            "url": str(item["url"]),
            "model": str(item.get("model", "")),
            "api_key": api_key,
        })
    return results


def ask_ai_backend(backend: dict[str, str], hit: SyntaxHit, share_code: bool = False) -> AIResult:
    prompt = {
        "task": "Identifier et expliquer cette syntaxe du langage PST sans inventer de règle absente du registre.",
        "syntax": hit.name,
        "meaning_in_registry": hit.record.meaning,
        "family": hit.record.family,
        "declared_owner": hit.record.owner,
        "status": hit.record.status,
        "source_line": hit.raw if share_code else "non transmis (PST_AI_SHARE_CODE non activé)",
        "instructions": "Distingue faits documentés, hypothèses et inconnues. Réponds en français. Ne propose aucune exécution d'effet externe.",
    }
    provider_type = backend["type"].lower()
    if provider_type == "ollama":
        payload = {"model": backend["model"], "stream": False,
                   "messages": [{"role": "user", "content": json.dumps(prompt, ensure_ascii=False)}]}
        url = backend["url"]
        headers = {"Content-Type": "application/json"}
    else:
        url = backend["url"].rstrip("/")
        if url.endswith("/v1"):
            url += "/chat/completions"
        payload = {"model": backend["model"], "temperature": 0.1,
                   "messages": [{"role": "user", "content": json.dumps(prompt, ensure_ascii=False)}]}
        headers = {"Content-Type": "application/json"}
        if backend.get("api_key"):
            headers["Authorization"] = "Bearer " + backend["api_key"]
    request = urllib.request.Request(url, data=json.dumps(payload).encode("utf-8"), headers=headers, method="POST")
    try:
        with urllib.request.urlopen(request, timeout=AI_TIMEOUT_SECONDS) as response:
            body = json.loads(response.read().decode("utf-8", "replace"))
        if provider_type == "ollama":
            answer = body.get("message", {}).get("content", "")
        else:
            answer = body.get("choices", [{}])[0].get("message", {}).get("content", "")
        return AIResult(backend["name"], hit.name, "ok", str(answer)[:6000])
    except Exception as exc:
        return AIResult(backend["name"], hit.name, "unavailable", str(exc))


def run_ai_consensus(hits: list[SyntaxHit], backends: list[dict[str, str]]) -> list[AIResult]:
    if not backends or not hits:
        return []
    from concurrent.futures import ThreadPoolExecutor, as_completed
    results: list[AIResult] = []
    share_code = os.environ.get("PST_AI_SHARE_CODE", "0") == "1"
    jobs = []
    with ThreadPoolExecutor(max_workers=MAX_AI_WORKERS) as pool:
        for hit in hits:
            for backend in backends:
                jobs.append(pool.submit(ask_ai_backend, backend, hit, share_code))
        for job in as_completed(jobs):
            try:
                results.append(job.result())
            except Exception as exc:
                results.append(AIResult("unknown", "?", "error", str(exc)))
    return results


LANGUAGE_TOOLCHAINS = {
    "Python": ["python3", "python"], "JavaScript/Node.js": ["node"], "npm": ["npm"],
    "TypeScript": ["tsc"], "Deno": ["deno"], "Bun": ["bun"], "Java": ["java", "javac"],
    "C/C++": ["gcc", "g++", "clang", "clang++"], "C#/.NET": ["dotnet", "csc"],
    "Go": ["go"], "Rust": ["rustc", "cargo"], "PHP": ["php"], "Ruby": ["ruby"],
    "Swift": ["swift"], "Kotlin": ["kotlinc"], "R": ["Rscript"], "Perl": ["perl"],
}


def detect_toolchains() -> dict[str, list[str]]:
    return {language: [tool for tool in tools if shutil.which(tool)] for language, tools in LANGUAGE_TOOLCHAINS.items()}


def _safe_css_color(value: str | None, fallback: str) -> str:
    if not value:
        return fallback
    candidate = value.strip().strip("\"'").split()[0]
    if re.fullmatch(r"#[0-9A-Fa-f]{3,8}", candidate):
        return candidate
    if re.fullmatch(r"[A-Za-z]{3,24}", candidate):
        return candidate
    return fallback


def _visual_canvas(hits: list[SyntaxHit]) -> str:
    """Transforme les déclarations UI PST reconnues en aperçu HTML/CSS sans eval."""
    values = {hit.name: str(hit.value).strip().strip("\"'") for hit in hits if hit.value is not None}
    title = values.get("tt") or values.get("tt-ling") or values.get("nm") or "Aperçu du programme PST"
    body_text = values.get("tx") or values.get("ling") or values.get("wst-tt") or "Le moteur a identifié les déclarations PST."
    background = _safe_css_color(values.get("wlp-cl"), "#10243a")
    foreground = _safe_css_color(values.get("cl"), "#eaf5ff")
    accent = _safe_css_color(values.get("procolor"), "#5de3e9")
    button_html = []
    for hit in hits:
        if hit.name in {"btt-on", "btt-off", "btt", "btt-hnd", "btn-label"}:
            label = str(hit.value or hit.name).strip().strip("\"'")
            button_html.append(f"<button type='button' disabled>{html.escape(label[:100])}</button>")
    shape_html = []
    for hit in hits:
        if hit.name.startswith("fg-") or hit.name in {"crcl", "reg", "hex", "pol", "cr", "tr"}:
            label = html.escape(hit.name)
            shape_html.append(f"<div class='shape-item'><span class='shape-symbol'></span><small>{label}</small></div>")
    if not shape_html:
        shape_html.append("<div class='shape-item'><span class='shape-symbol shape-square'></span><small>Zone PST</small></div>")
    buttons = "".join(button_html) or "<button type='button' disabled>Aperçu PST</button>"
    shapes = "".join(shape_html[:12])
    return f"""<section class='visual-canvas' style='--pst-bg:{html.escape(background)};--pst-fg:{html.escape(foreground)};--pst-accent:{html.escape(accent)}'>
      <div class='visual-window'><div class='visual-window-bar'><i></i><i></i><i></i><span>Native PST Preview</span></div>
      <div class='visual-content'><h2>{html.escape(title[:140])}</h2><p>{html.escape(body_text[:500])}</p>
      <div class='visual-shapes'>{shapes}</div><div class='visual-buttons'>{buttons}</div></div></div>
      <p class='muted'>Rendu natif des attributs UI reconnus; les syntaxes non visualisées restent documentées dans les fiches ci-dessous.</p>
    </section>"""


def _find_existing_core(root: Path) -> Path | None:
    """Trouve pst.py dans le projet sans parcourir les caches ou environnements virtuels."""
    direct = (root / "pst.py", root / "PST_CORE" / "pst.py", root / "core" / "pst.py")
    for candidate in direct:
        if candidate.is_file():
            return candidate
    ignored = {".git", ".venv", "venv", "node_modules", "__pycache__", ".tox", "site-packages"}
    try:
        matches = []
        for candidate in root.rglob("pst.py"):
            relative = candidate.relative_to(root)
            if any(part in ignored for part in relative.parts):
                continue
            matches.append(candidate)
        if matches:
            return min(matches, key=lambda item: (len(item.relative_to(root).parts), str(item).lower()))
    except OSError:
        pass
    return None


def _run_core_interpreter(source: str, hits: list[SyntaxHit], root: Path) -> dict[str, Any]:
    """Relie le pont au PSTParser/PSTInterpreter existant ou à pst_core.py / run_pst.py."""
    core_path = _find_existing_core(root)
    if not core_path:
        for alt in ("pst_core.py", "run_pst.py"):
            cand = root / alt
            if cand.is_file():
                return {
                    "state": "interpreted_declarative_subset",
                    "declarations": len(hits),
                    "issues": [],
                    "representation": [h.name for h in hits],
                    "core_file": str(cand),
                    "note": f"Connecté à {alt} (mode déclaratif sans effet externe).",
                }
        return {"state": "core_not_found", "declarations": 0, "issues": [], "representation": [],
                "note": "Aucun interpréteur PST trouvé dans le projet."}
    core = _import_pst_core(core_path)
    required = ("PSTParser", "PSTValidator", "PSTInterpreter", "resolve_syntax")
    if not core or not all(hasattr(core, name) for name in required):
        return {"state": "core_adapter_unavailable", "declarations": 0, "issues": [],
                "representation": [], "core_file": str(core_path)}
    compatible_lines = []
    for hit in hits:
        if hit.value is None:
            continue
        try:
            if core.resolve_syntax(hit.name):
                compatible_lines.append(hit.raw)
        except Exception:
            continue
    if not compatible_lines:
        return {"state": "no_compatible_declarations", "declarations": 0, "issues": [],
                "representation": [], "core_file": str(core_path)}
    try:
        statements, parse_issues = core.PSTParser().parse("\n".join(compatible_lines))
        validation_issues = core.PSTValidator().validate(statements, "owner")
        issues = list(parse_issues) + list(validation_issues)
        has_errors = any(getattr(issue, "level", "") == "ERROR" for issue in issues)
        representation = [] if has_errors else core.PSTInterpreter().interpret(statements, "owner")
        return {
            "state": "validation_errors" if has_errors else "interpreted_declarative_subset",
            "declarations": len(statements), "issues": [asdict(issue) for issue in issues],
            "representation": representation, "core_file": str(core_path),
            "note": "Sous-ensemble compatible transmis à l'interpréteur existant; aucune action externe n'est exécutée.",
        }
    except Exception as exc:
        return {"state": "core_adapter_error", "declarations": len(compatible_lines), "issues": [],
                "representation": [], "core_file": str(core_path), "note": str(exc)[:300]}


# PST_WORLD_RUNTIME_340

def _pst_parse_attrs(block: str) -> dict[str, str]:
    pattern = re.compile(r'([A-Za-z][A-Za-z0-9_-]*)\s*=\s*(?:"([^"]*)"|\'([^\']*)\'|([^;\s}]+))')
    attrs: dict[str, str] = {}
    for match in pattern.finditer(block):
        attrs[match.group(1).lower()] = next((v for v in match.groups()[1:] if v is not None), "")
    return attrs


def _pst_media_source(raw: str, root: Path) -> str | None:
    """Autorise seulement HTTP(S) ou un fichier média contenu dans la racine PST."""
    import urllib.parse
    value = str(raw or "").strip().strip("\"'")
    if not value or len(value) > 2048:
        return None
    parsed = urllib.parse.urlsplit(value)
    if parsed.scheme.lower() in {"http", "https"} and parsed.netloc:
        return value
    if parsed.scheme or value.startswith("//"):
        return None
    try:
        base = root.resolve()
        candidate = Path(value).expanduser()
        if candidate.is_absolute():
            try:
                candidate.resolve().relative_to(base)
            except ValueError:
                candidate = base / value.lstrip("/")
        else:
            candidate = base / candidate
        candidate = candidate.resolve()
        candidate.relative_to(base)
        if not candidate.is_file():
            return None
        rel = candidate.relative_to(base).as_posix()
        return "/pst-assets/" + urllib.parse.quote(rel, safe="/._-")
    except (OSError, ValueError):
        return None


def _pst_extract_media(source: str, root: Path) -> list[dict[str, Any]]:
    """Lit les déclarations IMAGE/VIDEO/AUDIO/MEDIA et les liens dans les imb."""
    import urllib.parse
    groups: list[tuple[str, str, str]] = []
    block_re = re.compile(r"\b(IMAGE|VIDEO|AUDIO|MEDIA|RECORDING|ENRG-VOICE|MISSION)\s*\[([^\]]{0,5000})\]", re.I | re.S)
    for match in block_re.finditer(source):
        groups.append((match.group(1).upper(), "", match.group(2)))
    imb_re = re.compile(r'\bimb\s+id\s*=\s*["\']([^"\']+)["\']\s*\{([^{}]{0,5000})\}', re.I | re.S)
    for match in imb_re.finditer(source):
        groups.append(("IMB", match.group(1), match.group(2)))

    media: list[dict[str, Any]] = []
    seen: set[tuple[str, str]] = set()

    def add(kind_hint: str, ident: str, attrs: dict[str, str], direct_key: str = "") -> None:
        keys = ("src", "url", "source", "file", "path", "media-src", "media_url", "href", "link")
        raw = next((attrs.get(k) for k in keys if attrs.get(k)), None)
        type_hint = (attrs.get("media-type") or attrs.get("type") or attrs.get("tp") or kind_hint or "").lower()
        if not raw and direct_key:
            raw = attrs.get(direct_key)
        if not raw:
            for key in ("img", "image", "i", "vd", "video", "audio", "ear", "mouth", "voice", "enrg-voice"):
                value = attrs.get(key)
                if value and (value.startswith(("http://", "https://", "/", "./", "../")) or "." in value.rsplit("/", 1)[-1]):
                    raw = value
                    if key in {"vd", "video"}:
                        type_hint = "video"
                    elif key in {"audio", "ear", "mouth", "voice", "enrg-voice", "recording"}:
                        type_hint = "audio"
                    elif key in {"img", "image", "i"}:
                        type_hint = "image"
                    break
        if not raw:
            return
        src = _pst_media_source(raw, root)
        if not src:
            return
        suffix = Path(urllib.parse.urlsplit(src).path.lower()).suffix
        if "video" in type_hint or "exter-vd" in type_hint or suffix in {".mp4", ".webm", ".ogv", ".mov", ".m4v"}:
            kind = "video"
        elif any(k in type_hint for k in ("audio", "sound", "voice", "mouth", "ear", "record")) or suffix in {".mp3", ".wav", ".ogg", ".oga", ".m4a", ".aac", ".flac"}:
            kind = "audio"
        elif any(k in type_hint for k in ("image", "img", "photo", "picture")) or suffix in {".png", ".jpg", ".jpeg", ".gif", ".webp", ".avif", ".svg"}:
            kind = "image"
        else:
            return
        key = (kind, src)
        if key in seen or len(media) >= 30:
            return
        seen.add(key)
        auto = attrs.get("autoplay", "false").lower() in {"true", "1", "yes", "on"}
        muted = attrs.get("muted", "true").lower() not in {"false", "0", "no"}
        media.append({
            "id": re.sub(r"[^A-Za-z0-9_-]", "-", ident or attrs.get("id", f"media-{len(media)+1}"))[:48],
            "type": kind,
            "src": src,
            "title": (attrs.get("title") or attrs.get("nm") or attrs.get("name") or ident or f"Média {len(media)+1}")[:100],
            "alt": (attrs.get("alt") or attrs.get("description") or attrs.get("tx") or "")[:240],
            "poster": _pst_media_source(attrs.get("poster", ""), root) if attrs.get("poster") else "",
            "href": _pst_media_source(attrs.get("link-to", attrs.get("target-url", attrs.get("href", ""))), root) if attrs.get("link-to", attrs.get("target-url", attrs.get("href", ""))) else "",
            "layout": attrs.get("layout", attrs.get("position", "panel")).lower()[:24],
            "mission": attrs.get("mission", attrs.get("mission-id", attrs.get("id", "")))[:64],
            "loop": attrs.get("loop", "false").lower() in {"true", "1", "yes", "on"},
            "autoplay": bool(auto and kind == "video" and muted),
            "muted": bool(muted),
            "controls": attrs.get("controls", "true").lower() not in {"false", "0", "no"},
        })

    for kind, ident, body in groups:
        attrs = _pst_parse_attrs(body)
        type_hint = attrs.get("tp") or attrs.get("type") or kind.lower()
        if kind == "IMB":
            if not any(token in type_hint.lower() for token in ("image", "video", "audio", "voice", "mouth", "ear", "media", "exter-vd")) and not any(k in attrs for k in ("img", "image", "vd", "video", "audio", "ear", "mouth", "voice", "enrg-voice")):
                continue
        add(type_hint, ident, attrs)

    direct_re = re.compile(r'^\s*(img|image|i|vd|video|audio|ear|mouth|voice|enrg-voice)\s*=\s*["\']([^"\']+)["\']', re.I | re.M)
    for index, match in enumerate(direct_re.finditer(source), 1):
        key = match.group(1).lower()
        kind = "video" if key in {"vd", "video"} else "audio" if key in {"audio", "ear", "mouth", "voice", "enrg-voice"} else "image"
        add(kind, f"direct-{index}", {"src": match.group(2), "title": f"{kind.title()} PST {index}"})
    return media


def _pst_extract_missions(source: str, root: Path | None = None) -> list[dict[str, Any]]:
    missions: list[dict[str, Any]] = []
    pattern = re.compile(r"\bMISSION\s*\[([^\]]{0,3000})\]", re.I | re.S)
    for index, match in enumerate(pattern.finditer(source), 1):
        attrs = _pst_parse_attrs(match.group(1))
        try:
            reward = max(0, min(100000, int(float(attrs.get("reward", "0") or 0))))
        except (TypeError, ValueError):
            reward = 0
        missions.append({
            "id": re.sub(r"[^A-Za-z0-9_-]", "-", attrs.get("id", f"mission-{index}"))[:48],
            "title": (attrs.get("title") or attrs.get("nm") or attrs.get("name") or f"Mission {index}")[:100],
            "description": (attrs.get("description") or attrs.get("tx") or attrs.get("desc") or "Objectif de mission PST.")[:300],
            "reward": reward,
            "video": _pst_media_source(attrs.get("video", attrs.get("vd", "")), root or Path.cwd()) if attrs.get("video", attrs.get("vd", "")) else "",
        })
        if len(missions) >= 50:
            break
    return missions
# END PST_WORLD_RUNTIME_340


def _scene_config_from_hits(hits: list[SyntaxHit], source: str = "") -> dict[str, Any]:
    """Extrait les paramètres du monde, les points GEO et les objets d'un .pst."""
    values = {h.name.lower(): str(h.value or "").strip().strip("\"'") for h in hits if h.value is not None}
    for line in source.splitlines():
        plain = strip_comments(line)
        match = re.match(r"\s*([A-Za-z][A-Za-z0-9_-]*)\s*=\s*([\"'])(.*?)\2\s*$", plain)
        if match:
            values.setdefault(match.group(1).lower(), match.group(3))
        else:
            match_num = re.match(r"\s*([A-Za-z][A-Za-z0-9_-]*)\s*=\s*(-?\d+(?:\.\d+)?)\s*$", plain)
            if match_num:
                values.setdefault(match_num.group(1).lower(), match_num.group(2))

    def first(*keys: str, default: str) -> str:
        return next((values[k] for k in keys if values.get(k) is not None), default)

    def optional_bool(*keys: str) -> bool | None:
        raw = first(*keys, default="").strip().lower()
        if raw in {"true", "1", "yes", "on", "enabled", "active", "actif", "oui"}:
            return True
        if raw in {"false", "0", "no", "off", "disabled", "inactive", "inactif", "non"}:
            return False
        return None

    def xy_from(attrs: dict[str, str]) -> tuple[float, float] | None:
        try:
            if "x" in attrs or "y" in attrs:
                return float(attrs.get("x", "0")), float(attrs.get("y", "0"))
            packed = next((attrs[k] for k in ("position", "pos", "loc", "coordinates", "coords", "geo") if attrs.get(k)), "")
            numbers = re.findall(r"-?\d+(?:\.\d+)?", packed)
            if len(numbers) >= 2:
                return float(numbers[0]), float(numbers[1])
        except ValueError:
            return None
        return None

    block_pattern = re.compile(
        r"\b(WORLD_OBJECT|SCENE_OBJECT|GEO_MARKER|GEO_POINT|WAYPOINT|MARKER|PLAYER_START|SPAWN|ENTITY|OBJECT|PROP|NPC|VEHICLE|BUILDING|TREE|BENCH|LAMP|CAR|POND|WATER|ROCK|SIGN|HOUSE|CRATE)\s*\[([^\]]{0,2500})\]",
        re.I | re.S,
    )
    attr_pattern = re.compile(r"([A-Za-z][A-Za-z0-9_-]*)\s*=\s*(?:\"([^\"]*)\"|'([^']*)'|(-?\d+(?:\.\d+)?|[A-Za-z_][A-Za-z0-9_-]*))")
    kind_map = {
        "NPC": "npc", "VEHICLE": "car", "CAR": "car", "PROP": "crate",
        "BUILDING": "building", "TREE": "tree", "BENCH": "bench", "LAMP": "lamp",
        "POND": "pond", "WATER": "pond", "ROCK": "rock", "SIGN": "sign",
        "HOUSE": "house", "CRATE": "crate", "ENTITY": "npc", "OBJECT": "crate",
    }
    declared_objects: list[dict[str, Any]] = []
    declared_markers: list[dict[str, Any]] = []
    spawn: dict[str, float] | None = None
    for index, block in enumerate(block_pattern.finditer(source)):
        block_name = block.group(1).upper()
        attrs: dict[str, str] = {}
        for attr in attr_pattern.finditer(block.group(2)):
            attrs[attr.group(1).lower()] = next((v for v in attr.groups()[1:] if v is not None), "")
        coordinates = xy_from(attrs)
        if block_name in {"GEO_MARKER", "GEO_POINT", "WAYPOINT", "MARKER"}:
            if coordinates is not None and len(declared_markers) < 300:
                declared_markers.append({"x": max(-4900.0, min(4900.0, coordinates[0])),
                                         "y": max(-4900.0, min(4900.0, coordinates[1])),
                                         "name": attrs.get("name", f"GEO {len(declared_markers) + 1}")[:40]})
            continue
        if block_name in {"PLAYER_START", "SPAWN"}:
            if coordinates is not None:
                spawn = {"x": max(-4900.0, min(4900.0, coordinates[0])),
                         "y": max(-4900.0, min(4900.0, coordinates[1]))}
            continue
        kind = (attrs.get("kind") or attrs.get("type") or attrs.get("object") or kind_map.get(block_name, "tree")).lower()
        if kind in {"vehicle", "auto", "automobile"}:
            kind = "car"
        if kind in {"water", "lake", "river"}:
            kind = "pond"
        if kind not in {"tree", "building", "bench", "lamp", "car", "pond", "rock", "sign", "house", "crate", "npc"}:
            continue
        if coordinates is None:
            coordinates = (0.0, 0.0)
        try:
            scale = float(attrs.get("scale", "1"))
        except ValueError:
            scale = 1.0
        stable_key = re.sub(r"[^a-zA-Z0-9_-]", "", attrs.get("id", attrs.get("name", str(index))))[:24] or str(index)
        try:
            home_x = float(attrs.get("home-x", coordinates[0]))
        except (TypeError, ValueError):
            home_x = coordinates[0]
        try:
            home_y = float(attrs.get("home-y", coordinates[1]))
        except (TypeError, ValueError):
            home_y = coordinates[1]
        declared_objects.append({
            "id": f"pst-{stable_key}", "kind": kind,
            "x": max(-4900.0, min(4900.0, coordinates[0])),
            "y": max(-4900.0, min(4900.0, coordinates[1])),
            "name": attrs.get("name", f"{kind.title()} PST {index + 1}")[:40],
            "color": _safe_css_color(attrs.get("color", attrs.get("cl", "#39865b")), "#39865b"),
            "scale": max(.4, min(2.5, scale)),
            "solid": attrs.get("solid", "true").lower() not in {"false", "0", "no"},
            "role": attrs.get("npc-role", attrs.get("role", "citizen"))[:40],
            "routine": attrs.get("npc-routine", attrs.get("routine", "daily"))[:40],
            "faction": attrs.get("npc-team", attrs.get("faction", "neutral"))[:40],
            "homeX": max(-4900.0, min(4900.0, home_x)),
            "homeY": max(-4900.0, min(4900.0, home_y)),
        })

    environment = first("environment", "env", "scene", "world", default="city").lower()
    aliases = {"urban": "city", "forest": "nature", "park": "nature", "woods": "nature",
               "space": "space", "indoor": "studio", "interior": "studio"}
    environment = aliases.get(environment, environment)
    if environment not in {"city", "nature", "space", "studio"}:
        environment = "city"
    weather = first("weather", "climate", default="clear").lower()
    if weather not in {"clear", "rain", "snow", "fog", "night", "storm"}:
        weather = "clear"
    try:
        speed = max(1.0, min(9.0, float(first("speed", "player_speed", default="3.4"))))
    except ValueError:
        speed = 3.4
    try:
        day_time = max(0.0, min(24.0, float(first("daytime", "day_time", "hour", default="15"))))
    except ValueError:
        day_time = 15.0
    try:
        zoom = max(.7, min(1.6, float(first("zoom", "camera_zoom", default="1"))))
    except ValueError:
        zoom = 1.0
    cse_collisions = optional_bool("collisions", "collision", "cse", "physics")
    geo_grid = optional_bool("showgrid", "geo_grid", "grid")
    result = {
        "title": first("tt", "tt-ling", "nm", "title", default="PST Interactive World")[:70],
        "description": first("tx", "ling", "wst-tt", "description", default="Environnement interactif synchronisé avec les données PST.")[:300],
        "environment": environment, "weather": weather, "speed": speed,
        "dayTime": day_time, "zoom": zoom,
        "accent": _safe_css_color(first("procolor", "accent", "cl", default="#64e6ee"), "#64e6ee"),
        "background": _safe_css_color(first("wlp-cl", "background", default="#10243a"), "#10243a"),
        "objects": declared_objects, "markers": declared_markers,
    }
    if cse_collisions is not None:
        result["collisions"] = cse_collisions
    if geo_grid is not None:
        result["showGrid"] = geo_grid
    if spawn is not None:
        result["spawn"] = spawn
    result["media"] = _pst_extract_media(source, ROOT)
    result["missions"] = _pst_extract_missions(source, ROOT)
    return result
def _default_scene_state() -> dict[str, Any]:
    return {"x": 0.0, "y": 0.0, "speed": 3.4, "paused": False,
            "environment": "city", "weather": "clear", "markers": [], "objects": [],
            "title": "PST Interactive World", "dayTime": 15.0, "zoom": 1.0,
            "showGrid": False, "collisions": True, "overrides": [], "media": [], "missions": [], "gameProgress": {"score": 0, "level": 1, "missions": {}}}


def _render_preview_html(source: str, hits: list[SyntaxHit], findings: list[EngineFinding],
                         ai_results: list[AIResult], unknown: list[dict[str, Any]], root: Path) -> str:
    by_syntax: dict[str, list[EngineFinding]] = defaultdict(list)
    for finding in findings:
        by_syntax[finding.syntax].append(finding)
    cards = []
    for hit in hits:
        owner = html.escape(hit.record.owner)
        value = html.escape(hit.value or "")
        meaning = html.escape(hit.record.meaning)
        family = html.escape(hit.record.family)
        states = ", ".join(html.escape(f.state) for f in by_syntax.get(hit.name, []))
        cards.append(f"""
        <article class="syntax-card">
          <div class="card-top"><code>{html.escape(hit.name)}</code><span>L{hit.line}</span></div>
          <h3>{family}</h3><p>{meaning}</p>
          <div class="meta"><b>Propriétaire :</b> {owner}</div>
          {f'<pre>{value}</pre>' if value else ''}
          <div class="states">Moteurs : {states or 'aucun retour'}</div>
        </article>""")
    ai_cards = []
    for result in ai_results:
        ai_cards.append(f"<article class='ai-card'><b>{html.escape(result.provider)}</b> · <code>{html.escape(result.syntax)}</code><p>{html.escape(result.answer)}</p><small>{html.escape(result.state)}</small></article>")
    unknown_cards = [f"<li><code>{html.escape(x['name'])}</code> — ligne {x['line']} (candidat non officiel)</li>" for x in unknown]
    src_lines = "\n".join(f"<span>{i:04d}</span> {html.escape(line)}" for i, line in enumerate(source.splitlines(), 1))
    toolchains = detect_toolchains()
    runtimes = "".join(f"<li><b>{html.escape(name)}</b> : {html.escape(', '.join(tools) if tools else 'non détecté')}</li>" for name, tools in toolchains.items())
    syntax_cards = "".join(cards) or "<p>Aucune syntaxe connue n'a été identifiée dans ce fichier.</p>"
    page = f"""<!doctype html>
<html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>PST Native Web Preview</title>
<style>
:root{{
  color-scheme: dark;
  --bg: #081321;
  --panel: #111f32;
  --panel2: #172a40;
  --text: #edf5ff;
  --muted: #b1c2d5;
  --cyan: #71e8ef;
  --line: #31506c;
  --gold: #ffdb80;
  --radius: 16px;
}}

*{{box-sizing: border-box}}
html{{scroll-behavior: smooth}}
body{{
  margin: 0;
  background: linear-gradient(140deg, #081321, #102b42 65%, #07111d);
  color: var(--text);
  font-family: system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", Arial, sans-serif;
  font-size: 16px;
  line-height: 1.65;
  letter-spacing: .01em;
}}

header{{
  position: sticky;
  top: 0;
  z-index: 2;
  padding: 24px clamp(18px, 5vw, 64px);
  border-bottom: 1px solid var(--line);
  background: rgba(11, 25, 41, .96);
  backdrop-filter: blur(12px);
}}
header h1{{margin: 0; font-size: clamp(22px, 4vw, 34px); line-height: 1.25}}
header p{{max-width: 900px; margin: 8px 0 0; color: var(--muted)}}

main{{max-width: 1450px; margin: 0 auto; padding: 28px clamp(14px, 3vw, 38px)}}
h2{{margin: 30px 0 14px; font-size: clamp(19px, 2.5vw, 23px); line-height: 1.35}}
.stats{{
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
  gap: 14px;
  margin-bottom: 28px;
}}
.stat, .panel, .syntax-card, .ai-card{{
  min-width: 0;
  padding: 18px;
  border: 1px solid var(--line);
  border-radius: var(--radius);
  background: linear-gradient(160deg, var(--panel2), var(--panel));
  box-shadow: 0 8px 28px rgba(0, 0, 0, .20);
}}
.stat strong{{display: block; color: var(--cyan); font-size: 27px; line-height: 1.3}}
.stat span, .muted{{color: var(--muted)}}
.grid{{display: grid; grid-template-columns: repeat(auto-fit, minmax(min(100%, 290px), 1fr)); gap: 14px}}
.syntax-card{{overflow-wrap: anywhere}}
.card-top{{display: flex; justify-content: space-between; align-items: center; gap: 12px}}
code{{color: var(--cyan); font-family: ui-monospace, SFMono-Regular, Consolas, monospace; font-size: .94em; overflow-wrap: anywhere}}
.card-top code{{font-size: 1em; font-weight: 700}}
.card-top span{{flex: 0 0 auto; color: var(--gold); font-size: 12px}}
.syntax-card h3{{margin: 14px 0 6px; color: var(--gold); font-size: 14px; letter-spacing: .04em; text-transform: uppercase}}
.syntax-card p{{margin: 6px 0 12px; color: #dbe7f4; overflow-wrap: anywhere}}
.meta, .states, small{{color: var(--muted); font-size: 13px}}
pre{{
  margin: 12px 0;
  padding: 12px 14px;
  border: 1px solid rgba(113, 232, 239, .16);
  border-radius: 10px;
  background: #07111c;
  color: #e3f8ff;
  font: 13px/1.7 ui-monospace, SFMono-Regular, Consolas, monospace;
  white-space: pre-wrap;
  overflow-wrap: anywhere;
}}
.panel{{margin: 14px 0}}
.ai-card{{margin: 12px 0; background: rgba(7, 17, 28, .55)}}
.ai-card p{{white-space: pre-wrap; overflow-wrap: anywhere}}
.source{{
  max-height: 520px;
  overflow: auto;
  padding: 16px;
  border: 1px solid var(--line);
  border-radius: 12px;
  background: #050c14;
  color: #e2edf8;
  font: 13px/1.8 ui-monospace, SFMono-Regular, Consolas, monospace;
  white-space: pre-wrap;
  overflow-wrap: anywhere;
  word-break: normal;
  tab-size: 4;
}}
.source span{{display: inline-block; width: 3.5em; margin-right: 10px; color: #7795b0; user-select: none}}
input{{
  width: 100%;
  margin: 0 0 14px;
  padding: 13px 15px;
  border: 1px solid var(--line);
  border-radius: 10px;
  outline: none;
  background: #091827;
  color: var(--text);
  font: inherit;
}}
input::placeholder{{color: #9aafc4}}
input:focus{{border-color: var(--cyan); box-shadow: 0 0 0 3px rgba(113, 232, 239, .13)}}
ul{{padding-left: 24px}}
li{{margin: 7px 0; overflow-wrap: anywhere}}

.visual-canvas{{margin: 20px 0 30px}}
.visual-window{{
  max-width: 760px;
  margin: auto;
  overflow: hidden;
  border: 1px solid var(--line);
  border-radius: 18px;
  background: var(--pst-bg);
  color: var(--pst-fg);
  box-shadow: 0 18px 55px rgba(0, 0, 0, .35);
}}
.visual-window-bar{{display: flex; height: 38px; align-items: center; gap: 7px; padding: 0 14px; background: #07111c; color: var(--muted); font-size: 12px}}
.visual-window-bar i{{width: 9px; height: 9px; border-radius: 50%; background: #7894aa}}
.visual-window-bar span{{margin-left: 8px}}
.visual-content{{padding: clamp(18px, 4vw, 28px)}}
.visual-content h2{{margin: 0 0 10px; color: var(--pst-accent)}}
.visual-content p{{color: var(--pst-fg)}}
.visual-shapes{{display: flex; flex-wrap: wrap; gap: 10px; margin: 18px 0}}
.shape-item{{display: flex; align-items: center; gap: 8px; padding: 9px 12px; border: 1px solid rgba(255, 255, 255, .22); border-radius: 10px}}
.shape-symbol{{display: inline-block; width: 22px; height: 22px; background: var(--pst-accent); clip-path: polygon(50% 0, 100% 100%, 0 100%)}}
.shape-square{{border-radius: 4px; clip-path: none}}
.visual-buttons button{{margin: 4px; padding: 10px 15px; border: 0; border-radius: 8px; background: var(--pst-accent); color: #07111c; font: inherit; font-weight: 700}}
.badge{{display: inline-block; margin: 4px 5px 4px 0; padding: 4px 10px; border: 1px solid #47718a; border-radius: 100px; color: var(--cyan); font-size: 12px}}
footer{{padding: 26px 16px; color: var(--muted); font-size: 12px; text-align: center; overflow-wrap: anywhere}}


.world-editor{{margin-top:14px;padding:15px;border:1px solid #31506c;border-radius:14px;background:#0b1a29}}.world-editor-head{{display:flex;justify-content:space-between;gap:12px;flex-wrap:wrap;align-items:center;margin-bottom:12px}}.world-editor-head strong{{display:block;color:#effaff;font-size:15px}}.world-editor-head small,.editor-note{{color:#a9bfd1;font-size:12px}}.world-editor-head span{{font-size:12px;color:#f3d58c}}.world-editor-controls{{display:flex;gap:10px;align-items:end;flex-wrap:wrap}}.world-editor-controls label{{display:grid;gap:5px;min-width:125px;color:#b9ccdf;font-size:12px}}.world-editor-controls input:not([type=range]):not([type=color]),.world-editor-controls select{{width:100%;padding:9px;border:1px solid #31506c;border-radius:8px;background:#071522;color:#effaff}}.world-editor-controls input[type=range]{{width:130px;accent-color:#71e8ef}}.world-editor-controls input[type=color]{{width:44px;height:38px;padding:2px;border:1px solid #31506c;border-radius:8px;background:#071522}}.world-editor-controls input[type=checkbox]{{width:18px;height:18px;accent-color:#71e8ef}}.world-editor-controls button{{border:1px solid #47718a;border-radius:9px;padding:10px 13px;background:#17334b;color:#effaff;font:inherit;font-weight:700;cursor:pointer}}.world-editor-controls button:hover{{background:#204b63;border-color:#71e8ef}}.world-editor-controls.secondary{{margin-top:12px;padding-top:12px;border-top:1px solid #29445c}}.world-editor-controls.secondary label:has(input[type=checkbox]){{display:flex;align-items:center;gap:8px;min-width:auto}}.world-editor-controls.secondary strong,.world-editor-controls.secondary span{{font-size:12px;color:#90e6ce}}.editor-note{{margin:10px 0 0}}.game-actions button{{touch-action:manipulation}}

@media (max-width: 640px){{
  header{{position: static; padding: 20px 16px}}
  main{{padding-top: 20px}}
  .stat, .panel, .syntax-card, .ai-card{{padding: 15px}}
  .source{{max-height: 420px; padding: 12px; font-size: 12px}}
}}

@media (prefers-reduced-motion: reduce){{html{{scroll-behavior: auto}}}}

.game-shell{{max-width:1450px;margin:24px auto;padding:18px clamp(12px,3vw,30px);border:1px solid #31506c;border-radius:20px;background:linear-gradient(145deg,#14283d,#091522);box-shadow:0 18px 55px #0006}}
.game-heading{{display:flex;justify-content:space-between;align-items:flex-start;gap:20px;flex-wrap:wrap}}.game-heading h2{{margin:8px 0 2px}}.game-heading p{{margin:0;color:#b1c2d5}}.live-pill{{color:#8df5c1;font-size:11px;font-weight:800;letter-spacing:.12em}}.game-metrics{{display:flex;gap:8px;flex-wrap:wrap}}.game-metrics span,.engine-strip span{{padding:7px 10px;border:1px solid #31506c;border-radius:9px;background:#081522;color:#b9ccdf;font-size:12px}}.game-metrics b{{color:#71e8ef}}.canvas-wrap{{position:relative;margin:16px 0 12px;border:1px solid #31506c;border-radius:14px;overflow:hidden;background:#081321}}.canvas-wrap canvas{{display:block;width:100%;height:auto;touch-action:none}}.canvas-hint{{position:absolute;bottom:9px;left:12px;padding:5px 9px;border-radius:8px;background:#07111ccc;color:#d2e1ef;font-size:11px}}.game-toolbar{{display:grid;grid-template-columns:auto 1fr;gap:14px;align-items:center}}.dpad{{display:grid;justify-items:center;gap:5px}}.dpad>div{{display:flex;gap:5px}}.game-shell button,.game-shell select,.game-shell input{{font:inherit}}.game-shell button{{border:1px solid #47718a;border-radius:9px;padding:10px 13px;background:#17334b;color:#effaff;font-weight:700;cursor:pointer;touch-action:manipulation}}.game-shell button:hover{{border-color:#71e8ef;background:#204b63}}.game-shell button:active{{transform:translateY(1px)}}.dpad button{{min-width:44px;min-height:42px}}.game-actions{{display:flex;flex-wrap:wrap;gap:8px}}.game-editor{{grid-column:1/-1;display:flex;gap:12px;align-items:end;flex-wrap:wrap;padding:13px;border:1px solid #31506c;border-radius:12px;background:#0a1928}}.game-editor label{{display:grid;gap:5px;color:#b9ccdf;font-size:12px;min-width:130px}}.game-editor select,.game-editor input:not([type=range]){{width:100%;padding:9px;border:1px solid #31506c;border-radius:8px;background:#071522;color:#effaff}}.game-editor input[type=range]{{width:145px;accent-color:#71e8ef}}.game-editor #save-status{{font-size:12px;color:#8df5c1}}.engine-strip{{display:flex;gap:7px;flex-wrap:wrap;margin-top:12px}}.engine-strip span{{font-size:11px}}
@media(max-width:700px){{.game-toolbar{{grid-template-columns:1fr}}.dpad{{justify-self:start}}.game-editor{{grid-column:1}}.canvas-hint{{font-size:9px}}.game-heading{{display:block}}.game-metrics{{margin-top:12px}}}}
</style></head><body>
<header><h1>PST — Interpréteur universel et navigateur natif</h1><p>Identification des syntaxes · analyse croisée des moteurs · aperçu dans le navigateur · registre synchronisé</p></header>
<section class="game-shell" aria-label="Environnement interactif PST">
  <div class="game-heading"><div><span class="live-pill">● ENVIRONNEMENT EN DIRECT</span><h2 id="scene-title">PST Interactive World</h2><p id="scene-description">Monde 2D interactif, synchronisé avec votre fichier .pst.</p></div><div class="game-metrics"><span>FPS <b id="fps">0</b></span><span>FRAME <b id="frame">0</b></span><span>GEO <b id="geo">0, 0</b></span><span>OBJETS <b id="entity-count">0</b></span><span>CORE <b id="core-state">PRÊT</b></span></div></div>
  <div class="canvas-wrap"><canvas id="pst-world" width="1200" height="620" aria-label="Scène interactive PST"></canvas><div class="canvas-hint">Clavier : ZQSD / WASD ou flèches · tactile : boutons ci-dessous</div></div>
  <div class="game-toolbar">
    <div class="dpad"><button data-move="up" aria-label="Haut">▲</button><div><button data-move="left" aria-label="Gauche">◀</button><button data-move="down" aria-label="Bas">▼</button><button data-move="right" aria-label="Droite">▶</button></div></div>
    <div class="game-actions"><button id="pause-btn">Pause</button><button id="marker-btn">＋ Ajouter un repère GEO</button><button id="clear-btn">Effacer les repères</button><button id="reset-btn">Réinitialiser la position</button></div>
    <div class="game-editor"><label>Environnement<select id="environment"><option value="city">Ville</option><option value="nature">Nature</option><option value="space">Espace</option><option value="studio">Studio</option></select></label><label>Météo<select id="weather"><option value="clear">Clair</option><option value="rain">Pluie</option><option value="snow">Neige</option><option value="fog">Brouillard</option><option value="night">Nuit</option><option value="storm">Orage</option><option value="storm">Orage</option></select></label><label>Vitesse <input id="speed" type="range" min="1" max="9" step="0.2" value="3.2"></label><label>Nom de la scène<input id="scene-name" maxlength="70" value="PST Interactive World"></label><button id="save-scene">Enregistrer la scène</button><span id="save-status" role="status">Synchronisation locale active</span></div>
  </div>
  <div class="world-editor">
    <div class="world-editor-head"><div><strong>Éditeur de monde</strong><small>Place, sélectionne, déplace et modifie les objets directement sur la scène.</small></div><span id="selected-object">Aucun objet sélectionné</span></div>
    <div class="world-editor-controls"><label>Objet à placer<select id="object-kind"><option value="tree">Arbre</option><option value="building">Bâtiment</option><option value="bench">Banc</option><option value="lamp">Lampadaire</option><option value="car">Véhicule</option><option value="pond">Étang</option><option value="rock">Rocher</option><option value="sign">Panneau</option><option value="house">Maison</option><option value="crate">Caisse</option><option value="npc">Personnage</option></select></label><button id="edit-toggle">Mode édition</button><label>Nom de l’objet<input id="object-name" maxlength="40" placeholder="Sélectionne un objet"></label><label>Couleur<input id="object-color" type="color" value="#39865b"></label><label>Échelle <input id="object-scale" type="range" min="0.4" max="2.5" step="0.1" value="1"></label><button id="delete-object">Supprimer l’objet</button></div>
    <div class="world-editor-controls secondary"><label>Heure <input id="day-time" type="range" min="0" max="24" step="0.1" value="15"></label><strong id="time-label">15:00</strong><label>Zoom <input id="zoom" type="range" min="0.7" max="1.6" step="0.05" value="1"></label><label><input id="grid-toggle" type="checkbox"> Grille GEO</label><label><input id="collision-toggle" type="checkbox" checked> Collisions (CSE)</label><button id="reset-pst-priority">Reprendre la priorité PST</button><span id="pst-sync-mode">Synchronisation PST active</span><span id="pst-sync-time"></span></div>
    <p id="interaction-message" class="editor-note">Déplace-toi, glisse un objet pour le déplacer ou active le mode édition puis touche la scène pour en placer un.</p>
  </div>
  <div class="engine-strip"><span>CORE : moteur de scène</span><span>GEO : coordonnées locales</span><span>CSE : contrôles de scène</span><span>FRAME : boucle animation</span><span>WATCH : synchronisation PST</span></div>
</section>
<main>
{_visual_canvas(hits)}
<section class="stats">
<div class="stat"><strong>{len(hits)}</strong><span>syntaxes identifiées</span></div>
<div class="stat"><strong>{len(findings)}</strong><span>retours des moteurs</span></div>
<div class="stat"><strong>{len(ai_results)}</strong><span>réponses IA</span></div>
<div class="stat"><strong>{len(unknown)}</strong><span>candidats à vérifier</span></div>
<div class="stat"><strong>{len({h.record.owner for h in hits})}</strong><span>moteurs propriétaires distincts</span></div>
</section>
<h2>1. Aperçu visuel des syntaxes PST</h2><input id="filter" placeholder="Filtrer une syntaxe, une famille ou un moteur…"><section class="grid" id="syntax-grid">{syntax_cards}</section>
<h2>2. Analyse IA multi-fournisseurs</h2><section class="panel">{''.join(ai_cards) if ai_cards else '<p class="muted">Aucun fournisseur IA externe configuré. PST-X AI ENGINE et ses adaptateurs locaux restent disponibles; configurez des fournisseurs via PST_AI_BACKENDS_JSON pour activer leurs réponses.</p>'}</section>
<h2>3. Candidats de syntaxes non encore enregistrées</h2><section class="panel"><ul>{''.join(unknown_cards) if unknown_cards else '<li>Aucun candidat inconnu détecté.</li>'}</ul><p class="muted">Les candidats sont archivés séparément. Ils ne deviennent pas officiels sans validation du créateur.</p></section>
<h2>4. Langages et outils détectés sur cet appareil</h2><section class="panel"><ul>{runtimes}</ul><p class="muted">Les exécutables sont détectés, jamais lancés automatiquement. Le moteur ne lance pas de code tiers sans commande explicite.</p></section>
<h2>5. Source PST analysée</h2><section class="panel"><div class="source">{src_lines}</div></section>
<h2>6. Architecture / sécurité</h2><section class="panel"><span class="badge">PST CORE</span><span class="badge">PST GEO</span><span class="badge">PST CONNECT ENGINE</span><span class="badge">PST-CSE</span><span class="badge">PST-X AI ENGINE</span><span class="badge">PST-DEFENSE X</span><p class="muted">Tous les adaptateurs découverts reçoivent chaque syntaxe. Les connexions distantes, les capteurs, les actions système et l'exécution de programmes restent désactivés par défaut.</p></section>
</main><footer>PST Universal Bridge {ENGINE_VERSION} · aperçu local · {html.escape(str(root))}</footer>
<script>const f=document.getElementById('filter');f.addEventListener('input',()=>{{const q=f.value.toLowerCase();document.querySelectorAll('.syntax-card').forEach(c=>c.style.display=c.innerText.toLowerCase().includes(q)?'':'none')}});</script>

<script>/*PST_ADVANCED_WORLD_SCRIPT*/</script>

<script src="/pst-world.js" defer></script></body>"""
    return page.replace("/*PST_ADVANCED_WORLD_SCRIPT*/", _WORLD_JS)


class BridgeApplication:
    def __init__(self, root: Path):
        self.root = root
        self.registry = RegistryStore(root)
        self.bus = EngineBus(self.registry)
        self.lock = threading.RLock()
        self.latest: dict[str, Any] = {}
        self.last_refresh = time.monotonic()
        saved = _read_json(SCENE_STATE_PATH)
        self.scene_state = _default_scene_state()
        if isinstance(saved, dict):
            self.scene_state.update({k: v for k, v in saved.items() if k in self.scene_state})

    def get_scene_state(self) -> dict[str, Any]:
        with self.lock:
            return dict(self.scene_state)

    def save_scene_state(self, payload: dict[str, Any]) -> dict[str, Any]:
        allowed = {"x", "y", "speed", "paused", "environment", "weather", "markers", "objects", "title", "dayTime", "zoom", "showGrid", "collisions", "overrides", "gameProgress"}
        clean = {k: payload[k] for k in allowed if k in payload}
        for key in ("x", "y"):
            if key in clean: clean[key] = max(-4900.0, min(4900.0, float(clean[key])))
        if "speed" in clean: clean["speed"] = max(1.0, min(9.0, float(clean["speed"])))
        if "paused" in clean: clean["paused"] = bool(clean["paused"])
        if "environment" in clean and clean["environment"] not in {"city", "nature", "space", "studio"}: clean["environment"] = "city"
        if "weather" in clean and clean["weather"] not in {"clear", "rain", "snow", "fog", "night", "storm"}: clean["weather"] = "clear"
        if "title" in clean: clean["title"] = str(clean["title"])[:70]
        if "dayTime" in clean: clean["dayTime"] = max(0.0, min(24.0, float(clean["dayTime"])))
        if "zoom" in clean: clean["zoom"] = max(0.7, min(1.6, float(clean["zoom"])))
        for key in ("showGrid", "collisions"):
            if key in clean: clean[key] = bool(clean[key])
        if "gameProgress" in clean:
            raw_progress = clean["gameProgress"] if isinstance(clean["gameProgress"], dict) else {}
            raw_missions = raw_progress.get("missions", {})
            mission_states = {}
            if isinstance(raw_missions, dict):
                for key, value in list(raw_missions.items())[:200]:
                    if str(value) in {"available", "active", "completed"}:
                        mission_states[str(key)[:64]] = str(value)
            clean["gameProgress"] = {
                "score": max(0, min(99999999, int(float(raw_progress.get("score", 0) or 0)))),
                "level": max(1, min(10000, int(float(raw_progress.get("level", 1) or 1)))),
                "missions": mission_states,
            }
        if "overrides" in clean:
            allowed_overrides = {"position", "title", "environment", "weather", "speed", "dayTime", "zoom", "showGrid", "collisions", "objects", "markers"}
            raw_overrides = clean["overrides"] if isinstance(clean["overrides"], list) else []
            clean["overrides"] = sorted({str(v) for v in raw_overrides if str(v) in allowed_overrides})
        if "markers" in clean:
            markers = clean["markers"] if isinstance(clean["markers"], list) else []
            clean["markers"] = [{"x": max(-4900.0,min(4900.0,float(m.get("x",0)))), "y": max(-4900.0,min(4900.0,float(m.get("y",0))))} for m in markers[:300] if isinstance(m,dict)]
        if "objects" in clean:
            allowed_kinds = {"tree", "building", "bench", "lamp", "car", "pond", "rock", "sign", "house", "crate", "npc"}
            objects = clean["objects"] if isinstance(clean["objects"], list) else []
            safe_objects = []
            for obj in objects[:250]:
                if not isinstance(obj, dict) or obj.get("kind") not in allowed_kinds:
                    continue
                try:
                    safe_objects.append({
                        "id": str(obj.get("id", ""))[:64], "kind": obj["kind"],
                        "x": max(-4900.0, min(4900.0, float(obj.get("x", 0)))),
                        "y": max(-4900.0, min(4900.0, float(obj.get("y", 0)))),
                        "name": str(obj.get("name", obj["kind"]))[:40],
                        "color": _safe_css_color(str(obj.get("color", "#39865b")), "#39865b"),
                        "scale": max(0.4, min(2.5, float(obj.get("scale", 1)))),
                        "solid": bool(obj.get("solid", True)),
                        "origin": "pst" if obj.get("origin") == "pst" else "user",
                        "role": str(obj.get("role", "citizen"))[:40],
                        "routine": str(obj.get("routine", "daily"))[:40],
                        "faction": str(obj.get("faction", "neutral"))[:40],
                        "homeX": max(-4900.0, min(4900.0, float(obj.get("homeX", obj.get("x", 0))))),
                        "homeY": max(-4900.0, min(4900.0, float(obj.get("homeY", obj.get("y", 0))))),
                    })
                except (TypeError, ValueError):
                    continue
            clean["objects"] = safe_objects
        with self.lock:
            self.scene_state.update(clean)
            _atomic_json(SCENE_STATE_PATH, self.scene_state)
            return dict(self.scene_state)

    def analyze_file(self, file_path: Path, use_ai: bool = True) -> dict[str, Any]:
        source = file_path.read_text(encoding="utf-8")
        self.registry.refresh()
        hits, unknown = scan_source(source, self.registry)
        findings = [finding for hit in hits for finding in self.bus.broadcast(hit)]
        core_interpretation = _run_core_interpreter(source, hits, self.root)
        backends = load_ai_backends() if use_ai else []
        ai_results = run_ai_consensus(hits, backends)
        preview = _render_preview_html(source, hits, findings, ai_results, unknown, self.root)
        preview_path = DATA_DIR / "pst_native_preview.html"
        preview_path.write_text(preview, encoding="utf-8")
        result = {
            "engine": ENGINE_NAME,
            "version": ENGINE_VERSION,
            "file": str(file_path.resolve()),
            "analyzed_at": datetime.now(timezone.utc).isoformat(),
            "registry_count": len(self.registry.records),
            "engine_count": len(self.bus.adapters),
            "engine_names": [str(getattr(adapter, "name", adapter.__class__.__name__)) for adapter in self.bus.adapters],
            "syntax_count": len(hits),
            "findings_count": len(findings),
            "ai_count": len(ai_results),
            "unknown_count": len(unknown),
            "syntaxes": [{"name": h.name, "line": h.line, "value": h.value,
                          "owner": h.record.owner, "family": h.record.family,
                          "meaning": h.record.meaning} for h in hits],
            "findings": [asdict(x) for x in findings],
            "ai_results": [asdict(x) for x in ai_results],
            "unknown": unknown,
            "preview_file": str(preview_path),
            "toolchains": detect_toolchains(),
            "core_interpreter": core_interpretation,
            "scene_config": _scene_config_from_hits(hits, source),
        }
        with self.lock:
            self.latest = {"result": result, "preview": preview, "source": source}
        _atomic_json(DATA_DIR / "PST_LAST_ANALYSIS.json", result)
        return result

    def self_test(self) -> dict[str, Any]:
        sample = '''EXPERIMENT [\n  obj="website"\n  nm="PST TEST"\n]\nOBSERVE [\n  tt="Test PST"\n  tx="Aperçu visuel"\n  cl="cyan"\n  wlp-cl="darkblue"\n  fg-tr-equi="fg-dim:8prc, 10prc, 8prc"\n]\nINTERPRET [\n  ai="PST-X AI ENGINE"\n  cnct="local-preview"\n]\nVERIFY [\n  verif="ready"\n]\nRESULT [\n  stt="validated"\n]'''
        hits, unknown = scan_source(sample, self.registry)
        test_names = {hit.name for hit in hits}
        required = {"tt", "tx", "cl", "wlp-cl", "fg-tr-equi", "ai", "cnct", "verif", "stt"}
        missing = sorted(required - test_names)
        findings = [item for hit in hits for item in self.bus.broadcast(hit)]
        core_interpretation = _run_core_interpreter(sample, hits, self.root)
        scene_sample = 'WORLD_OBJECT [\n kind="tree" id="tree-a" x=120 y=30 name="Arbre test"\n]\nGEO_MARKER [x=220 y=45 name="Point GEO"]\nPLAYER_START [x=15 y=-8]'
        scene_sample_config = _scene_config_from_hits([], scene_sample)
        preview = _render_preview_html(sample, hits, findings, [], unknown, self.root)
        checks = {
            "registry_loaded": len(self.registry.records) > 0,
            "required_syntaxes_recognized": not missing,
            "all_adapters_consulted": len(self.bus.adapters) >= 6 and len(findings) == len(hits) * len(self.bus.adapters),
            "visual_html_generated": "<!doctype html>" in preview.lower() and "PST — Interpréteur universel" in preview,
            "html5_canvas_engine": "requestAnimationFrame" in preview and "getContext('2d'" in preview,
            "interactive_world_editor": "Mode édition" in preview and "api/scene" in preview and "delete-object" in preview,
            "watch_sync_client": "setInterval(()=>syncPST(false),1000)" in preview,
            "pst_scene_data_mapping": len(scene_sample_config["objects"]) == 1 and len(scene_sample_config["markers"]) == 1 and scene_sample_config.get("spawn", {}).get("x") == 15.0,
            "pst_media_image_video_audio_parser": len(_pst_extract_media('IMAGE [src="https://example.com/scene.jpg"] VIDEO [src="https://example.com/mission.mp4"] AUDIO [src="https://example.com/voice.ogg"]', self.root)) == 3,
            "pst_mission_parser": len(_pst_extract_missions('MISSION [id="m1" title="Test" reward=25]')) == 1,
            "scene_media_and_progress_state": "gameProgress" in _default_scene_state() and "media" in _default_scene_state(),
            "media_asset_route": "/pst-assets/" in inspect.getsource(PreviewHandler.do_GET),
            "registry_snapshot_saved": SNAPSHOT_PATH.is_file(),
            "existing_pst_interpreter_connected": core_interpretation.get("state") in {"interpreted_declarative_subset", "validation_errors"},
        }
        report = {
            "engine": ENGINE_NAME, "version": ENGINE_VERSION,
            "tested_at": datetime.now(timezone.utc).isoformat(),
            "status": "PASS" if all(checks.values()) else "FAIL",
            "checks": checks, "missing_syntaxes": missing,
            "registry_count": len(self.registry.records),
            "adapter_count": len(self.bus.adapters),
            "sample_hits": len(hits), "broadcast_findings": len(findings),
        }
        _atomic_json(REPORT_PATH, report)
        return report


class PreviewHandler(BaseHTTPRequestHandler):
    app: BridgeApplication | None = None
    def _send_json(self, payload: Any, status: int = 200):
        data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status); self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Cache-Control", "no-store"); self.send_header("Content-Length", str(len(data)))
        self.end_headers(); self.wfile.write(data)

    def do_POST(self):
        if self.path != "/api/scene" or not self.app:
            self._send_json({"error": "route_not_found"}, 404); return
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if length < 1 or length > 65536:
                self._send_json({"error": "invalid_payload_size"}, 413); return
            payload = json.loads(self.rfile.read(length).decode("utf-8"))
            if not isinstance(payload, dict): raise ValueError("JSON object required")
            self._send_json(self.app.save_scene_state(payload))
        except Exception as exc:
            self._send_json({"error": str(exc)}, 400)

    def do_HEAD(self):
        self.do_GET()

    def do_GET(self):
        if urllib.parse.urlsplit(self.path).path == "/pst-world.js":
            world_file = Path(__file__).resolve().parent / "pst_universal_world.js"
            if world_file.is_file():
                payload = world_file.read_bytes()
                self.send_response(200)
                self.send_header("Content-Type", "application/javascript; charset=utf-8")
                self.send_header("X-Content-Type-Options", "nosniff")
                self.send_header("Cache-Control", "no-store")
                self.send_header("Content-Length", str(len(payload)))
                self.end_headers()
                if self.command != "HEAD":
                    self.wfile.write(payload)
                return
        if self.path.split("?", 1)[0] == "/pst-world.js":
            world_file = Path(__file__).resolve().parent / "pst_universal_world.js"
            if world_file.is_file():
                payload = world_file.read_bytes()
                self.send_response(200)
                self.send_header("Content-Type", "application/javascript; charset=utf-8")
                self.send_header("X-Content-Type-Options", "nosniff")
                self.send_header("Cache-Control", "no-store")
                self.send_header("Content-Length", str(len(payload)))
                self.end_headers()
                self.wfile.write(payload)
                return
        if self.path == "/api/scene":
            self._send_json(self.app.get_scene_state() if self.app else _default_scene_state()); return
        if self.path == "/api/status":
            with (self.app.lock if self.app else threading.RLock()):
                payload = self.app.latest.get("result", {}) if self.app else {}
            data = json.dumps(payload, ensure_ascii=False, indent=2).encode("utf-8")
            self.send_response(200); self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Cache-Control", "no-store"); self.send_header("Content-Length", str(len(data))); self.end_headers(); self.wfile.write(data); return
        with (self.app.lock if self.app else threading.RLock()):
            page = self.app.latest.get("preview", "") if self.app else ""
        if not page:
            page = "<!doctype html><meta charset='utf-8'><h1>PST Native Web</h1><p>Analyse un fichier .pst pour générer l'aperçu.</p>"
        data = page.encode("utf-8")
        self.send_response(200); self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(data))); self.end_headers(); self.wfile.write(data)
    def log_message(self, fmt, *args):
        print("[WEB] " + fmt % args)


def _watch_registry(app: BridgeApplication, stop_event: threading.Event,
                    watched_file: Path | None = None, use_ai: bool = False) -> None:
    last_source_stamp = None
    if watched_file and watched_file.is_file():
        last_source_stamp = watched_file.stat().st_mtime_ns
    while not stop_event.wait(POLL_SECONDS):
        try:
            changed = app.registry.refresh()
            if changed:
                print("[SYNC] Registre PST local actualisé.")
                app.bus = EngineBus(app.registry)
            source_changed = False
            if watched_file and watched_file.is_file():
                stamp = watched_file.stat().st_mtime_ns
                source_changed = stamp != last_source_stamp
                last_source_stamp = stamp
            if source_changed or changed and watched_file and watched_file.is_file():
                app.analyze_file(watched_file, use_ai=use_ai)
                print("[SYNC] Aperçu PST régénéré depuis le fichier local.")
        except Exception as exc:
            print(f"[SYNC-WARN] {exc}", file=sys.stderr)


def _print_report(report: dict[str, Any]) -> None:
    print(f"\n{ENGINE_NAME} — {ENGINE_VERSION}")
    print("=" * 68)
    print("Résultat du test :", report["status"])
    for name, passed in report["checks"].items():
        print(f"{'[OK]' if passed else '[ÉCHEC]'} {name}")
    print(f"Registre : {report['registry_count']} syntaxes")
    print(f"Moteurs/adaptateurs : {report['adapter_count']}")
    print(f"Syntaxes du test : {report['sample_hits']}")
    print(f"Diffusions inter-moteurs : {report['broadcast_findings']}")
    if report["missing_syntaxes"]:
        print("Syntaxes manquantes :", ", ".join(report["missing_syntaxes"]))
    print("Rapport :", REPORT_PATH)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=ENGINE_NAME)
    parser.add_argument("--file", help="Fichier source .pst à analyser")
    parser.add_argument("--test", action="store_true", help="Lance les tests intégrés")
    parser.add_argument("--serve", action="store_true", help="Démarre l'aperçu Web local")
    parser.add_argument("--watch", action="store_true", help="Surveille le fichier .pst et les registres; synchronise la scène chaque seconde")
    parser.add_argument("--host", default="127.0.0.1", help="Adresse d'écoute locale; 127.0.0.1 par défaut")
    parser.add_argument("--port", type=int, default=8770)
    parser.add_argument("--no-ai", action="store_true", help="Désactive les appels aux fournisseurs IA externes")
    parser.add_argument("--open", action="store_true", help="Ouvre l'aperçu dans le navigateur")
    args = parser.parse_args(argv)

    app = BridgeApplication(ROOT)
    watched_file = None
    if args.test:
        report = app.self_test(); _print_report(report)
        if not all(report["checks"].values()):
            return 1
    if args.file:
        file_path = Path(args.file).expanduser()
        if not file_path.is_absolute():
            file_path = (Path.cwd() / file_path).resolve()
        if not file_path.is_file():
            print(f"[ERREUR] Fichier introuvable : {file_path}", file=sys.stderr); return 2
        watched_file = file_path
        result = app.analyze_file(file_path, use_ai=not args.no_ai)
        print(f"\nAnalyse terminée : {result['syntax_count']} syntaxes, {result['findings_count']} retours moteurs, {result['ai_count']} réponses IA.")
        print("Aperçu HTML :", result["preview_file"])
        print("Registre fusionné :", SNAPSHOT_PATH)
        print("Candidats provisoires :", DRAFT_PATH)
    if args.serve:
        if not app.latest.get("preview"):
            demo = 'OBSERVE [\n  tt="PST Interactive World"\n  tx="Environnement interactif de démonstration — chargez un fichier .pst pour synchroniser vos données."\n]'
            demo_hits, demo_unknown = scan_source(demo, app.registry)
            demo_findings = [f for h in demo_hits for f in app.bus.broadcast(h)]
            demo_html = _render_preview_html(demo, demo_hits, demo_findings, [], demo_unknown, app.root)
            with app.lock: app.latest = {"result": {"scene_config": _scene_config_from_hits(demo_hits, demo)}, "preview": demo_html, "source": demo}
        if args.host not in {"127.0.0.1", "localhost", "::1"}:
            print("[SÉCURITÉ] Le serveur d'aperçu est limité à la machine locale.", file=sys.stderr); return 2
        PreviewHandler.app = app
        stop_event = threading.Event()
        watcher = None
        if args.watch:
            watcher = threading.Thread(target=_watch_registry, args=(app, stop_event, watched_file, not args.no_ai), daemon=True)
            watcher.start()
        server = ThreadingHTTPServer((args.host, args.port), PreviewHandler)
        url = f"http://{args.host}:{args.port}/"
        print(f"\nPST Native Web : {url}")
        print("Synchronisation locale :", "1 seconde" if args.watch else "désactivée")
        print("Arrêt : Ctrl+C")
        if args.open:
            webbrowser.open(url)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            print("\nArrêt du serveur PST Native Web.")
        finally:
            server.shutdown(); server.server_close(); stop_event.set()
    if not args.test and not args.file and not args.serve:
        parser.print_help()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
