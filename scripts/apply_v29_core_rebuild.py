#!/usr/bin/env python3
"""Apex Rush v2.9: replace the patch-stacked prototype with a coherent mobile F1 core."""
from pathlib import Path
import json, re, subprocess, os

root=Path(".")
data_path=Path(os.environ.get("GITHUB_WORKSPACE","."))/"scripts/f1_tracks_data.json"
html_path=next(iter(root.rglob("index.html")),None)
if not data_path.is_file() or html_path is None:
    raise SystemExit("Required circuit data or Android WebView index.html missing")
tracks=json.loads(data_path.read_text(encoding="utf-8"))["tracks"]
# Keep the complete track catalogue and its surveyed centreline points in the new runtime.
embedded=json.dumps(tracks,separators=(",",":"),ensure_ascii=False).replace("</","<\\/")
template=r'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,maximum-scale=1,user-scalable=no,viewport-fit=cover"><meta name="theme-color" content="#090d13"><title>Apex Rush</title>
<style>
:root{--red:#e5253e;--white:#f4f5f7;--muted:#a9b0ba;--panel:rgba(8,12,18,.86);--line:rgba(255,255,255,.16)}
*{box-sizing:border-box}html,body{margin:0;width:100%;height:100%;overflow:hidden;background:#10151b;color:var(--white);font-family:Arial,Roboto,sans-serif;touch-action:none}canvas{display:block}
#scene{position:fixed;inset:0}#ui{position:fixed;inset:0;pointer-events:none}
.panel{background:var(--panel);border:1px solid var(--line);border-radius:5px;box-shadow:0 8px 26px #0005;backdrop-filter:blur(8px)}
#raceTop{position:absolute;left:10px;right:10px;top:env(safe-area-inset-top,8px);display:flex;justify-content:space-between;align-items:flex-start;gap:7px}
#raceTop .panel{padding:7px 10px;min-width:66px} .eyebrow{font-size:9px;letter-spacing:1.7px;color:var(--muted);font-weight:800}.big{font-size:clamp(18px,4vw,26px);font-weight:900;line-height:1.15;font-style:italic}.red{color:var(--red)}
#classification{position:absolute;top:70px;left:10px;width:clamp(130px,34vw,185px);padding:8px 9px}
#classification .row{display:grid;grid-template-columns:19px 1fr auto;gap:5px;align-items:center;font-size:10px;padding:3px 0;border-bottom:1px solid #ffffff12}
#classification .row.me{color:#fff;background:#e5253e36}#classification .pos{font-weight:900;color:#cbd3dd}
#timing{position:absolute;top:70px;right:10px;padding:8px 10px;text-align:right;min-width:112px;font-size:10px;line-height:1.65}
#trackmap{position:absolute;right:12px;top:145px;width:70px;height:86px;opacity:.92}
#centerCall{position:absolute;top:15%;left:50%;transform:translateX(-50%);padding:8px 16px;text-align:center;font-size:clamp(16px,4vw,24px);font-weight:900;letter-spacing:2px;white-space:nowrap;border-top:2px solid var(--red)}
#bottomLeft{position:absolute;left:12px;bottom:14px;display:flex;gap:8px;align-items:end}
#speedBox{padding:8px 12px;min-width:116px}#speed{font-size:32px;font-weight:900;font-style:italic;line-height:1}#gear{font-size:24px;font-weight:900;color:var(--red)}#rpm{height:4px;background:#303943;margin-top:6px;overflow:hidden}#rpm>i{display:block;height:100%;width:0;background:var(--red)}
#controls{position:absolute;right:12px;bottom:14px;display:flex;gap:8px;align-items:end;pointer-events:auto}
.ctrl{width:clamp(52px,14vw,70px);height:clamp(52px,14vw,70px);border:1px solid #ffffff55;background:#101923b8;color:#fff;border-radius:50%;font-size:19px;font-weight:900;touch-action:none;user-select:none}
.ctrl:active,.ctrl.active{background:#e5253eaa}.pedals{display:flex;gap:6px}.pedals .ctrl{height:clamp(62px,18vw,88px);border-radius:9px}.ctrl.brake{background:#a52b38a8}.ctrl.gas{background:#207e64a8}
#tools{position:absolute;right:12px;top:50%;display:grid;gap:7px;pointer-events:auto}.tool{padding:7px 10px;background:#0a111dcc;color:#fff;border:1px solid var(--line);border-radius:4px;font-size:10px;font-weight:800}
#menu{position:fixed;inset:0;z-index:5;background:linear-gradient(110deg,#090e16f2,#090e16c9),radial-gradient(ellipse at 75% 35%,#263c51,#0b1119 70%);display:flex;align-items:center;justify-content:center;padding:18px;overflow:auto}
#menuCard{width:min(920px,100%);display:grid;grid-template-columns:1.05fr .95fr;gap:18px;padding:clamp(16px,3vw,30px);background:#0a111beF;border:1px solid #ffffff20;border-radius:7px;box-shadow:0 20px 70px #0009}
#brand{grid-column:1/-1;display:flex;justify-content:space-between;align-items:end;border-bottom:1px solid var(--line);padding-bottom:13px}
#brand strong{font-size:clamp(27px,7vw,48px);font-style:italic;letter-spacing:-2px}#brand strong span{color:var(--red)}#brand small{color:var(--muted);letter-spacing:2px;font-size:9px}
.sectionTitle{font-size:10px;letter-spacing:2px;color:#b4beca;font-weight:900;margin:5px 0 9px}
.choiceGrid{display:grid;grid-template-columns:1fr 1fr;gap:7px}.choice{border:1px solid #ffffff22;background:#151e29;color:#fff;padding:12px 10px;text-align:left;border-radius:4px;font-weight:800}.choice.active{border-color:var(--red);background:#5b1724}
select,input{width:100%;background:#151e29;color:#fff;border:1px solid #ffffff28;padding:12px;border-radius:4px;font-size:13px;margin-bottom:9px}
#start{grid-column:1/-1;background:var(--red);color:#fff;border:0;border-radius:4px;padding:16px;font-size:15px;font-weight:900;letter-spacing:2px}
#menuHint{grid-column:1/-1;color:#9da8b4;font-size:10px;line-height:1.5}
#pause{position:fixed;inset:0;z-index:8;display:none;place-items:center;background:#0009;pointer-events:auto}
#pauseCard{width:min(320px,90vw);padding:20px;text-align:center}#pauseCard button{width:100%;margin-top:8px;padding:12px;background:#1b2633;border:1px solid var(--line);color:#fff;border-radius:4px;font-weight:800}
.hidden{display:none!important}
@media(max-width:600px){#menuCard{grid-template-columns:1fr;gap:10px;padding:15px}#brand{grid-column:1}#start,#menuHint{grid-column:1}#classification{top:66px;width:124px;padding:6px}#classification .row{font-size:9px}#timing{top:66px;min-width:98px;padding:6px}#trackmap{top:138px;width:54px;height:68px}#centerCall{top:23%}#bottomLeft{bottom:12px;left:9px}#controls{bottom:12px;right:9px;gap:5px}#speedBox{min-width:92px;padding:7px}#speed{font-size:27px}}
</style></head><body>
<div id="scene"></div><div id="ui" class="hidden">
<div id="raceTop"><div class="panel"><div class="eyebrow">POSITION</div><div class="big"><span id="position">P 01</span><small style="font-size:12px;color:#aeb8c5">/ 22</small></div></div><div class="panel"><div class="eyebrow">LAP</div><div class="big" id="lap">01 / 05</div></div><div class="panel"><div class="eyebrow">SESSION</div><div class="big" id="session">RACE</div></div></div>
<div id="classification" class="panel"><div class="eyebrow">LIVE CLASSIFICATION</div><div id="classRows"></div></div>
<div id="timing" class="panel"><div class="eyebrow">LAP TIME</div><b id="time">00:00.000</b><br><span style="color:#9da8b4">BEST </span><b id="best">--:--.---</b><br><span style="color:#9da8b4">GAP </span><b id="gap">+0.000</b></div>
<svg id="trackmap" viewBox="0 0 100 120"><path id="mapPath" d="" fill="none" stroke="#d6dde5" stroke-width="4" stroke-linejoin="round"/><circle id="mapDot" cx="50" cy="60" r="5" fill="#e5253e"/></svg>
<div id="centerCall" class="panel hidden">LIGHTS OUT</div>
<div id="bottomLeft"><div id="speedBox" class="panel"><div><span id="speed">0</span> <small>KM/H</small></div><div><span id="gear">N</span> <small>GEAR</small></div><div id="rpm"><i id="rpmFill"></i></div></div></div>
<div id="tools"><button class="tool" id="camera">CAM · TV</button><button class="tool" id="drs">DRS OFF</button><button class="tool" id="ers">ERS 100%</button><button class="tool" id="pauseBtn">Ⅱ</button></div>
<div id="controls"><button class="ctrl" id="left">◀</button><button class="ctrl" id="right">▶</button><div class="pedals"><button class="ctrl brake" id="brake">BRAKE</button><button class="ctrl gas" id="gas">GAS</button></div></div>
</div>
<div id="menu"><div id="menuCard"><div id="brand"><div><strong>APEX <span>RUSH</span></strong><br><small>OPEN-WHEEL MOTORSPORT · MOBILE</small></div><small>CORE REBUILD 2.9</small></div>
<div><div class="sectionTitle">RACE WEEKEND</div><div class="choiceGrid" id="modes"><button class="choice active" data-mode="QUICK RACE">QUICK RACE</button><button class="choice" data-mode="TIME TRIAL">TIME TRIAL</button><button class="choice" data-mode="CHAMPIONSHIP">CHAMPIONSHIP</button><button class="choice" data-mode="SINGLE RACE">SINGLE RACE</button></div><div class="sectionTitle" style="margin-top:16px">CIRCUIT</div><select id="track"></select></div>
<div><div class="sectionTitle">RACE SETTINGS</div><select id="laps"><option value="3">3 LAPS</option><option value="5" selected>5 LAPS</option><option value="10">10 LAPS</option><option value="25">25 LAPS</option></select><select id="opponents"><option value="21" selected>22 CARS · FULL GRID</option><option value="11">12 CARS</option><option value="5">6 CARS</option></select><select id="cameraMode"><option value="tv">TV CHASE CAMERA</option><option value="cockpit">COCKPIT CAMERA</option><option value="nose">NOSE CAMERA</option></select><select id="difficulty"><option value="normal">AI · NORMAL</option><option value="hard">AI · HARD</option><option value="easy">AI · EASY</option></select></div>
<button id="start">START GRAND PRIX</button><div id="menuHint">Designed for touch controls and low-power Android WebView. Original Apex Rush models and rendering; inspired by the compact race presentation of open-wheel mobile simulators.</div></div></div>
<div id="pause"><div id="pauseCard" class="panel"><h2>PAUSED</h2><button id="resume">RESUME RACE</button><button id="restart">RESTART SESSION</button><button id="exit">EXIT TO GARAGE</button></div></div>
<script src="three.min.js"></script><script>
'use strict';
const TRACKS=__TRACKS__;
const $=id=>document.getElementById(id),clamp=(v,a,b)=>Math.max(a,Math.min(b,v)),lerp=(a,b,t)=>a+(b-a)*t;
let mode='QUICK RACE',track,curve,scene,camera,renderer,player,cars=[],clock,raf=0,running=false,paused=false,elapsed=0,progress=0,speed=0,steer=0,throttle=0,braking=0,ers=100,ersOn=false,drsOn=false,best=Infinity,lastLapStart=0,lastLap=0,lapCount=0,cam='tv',lastFrame=0;
const V=(x,y,z)=>new THREE.Vector3(x,y,z);
const mat=(color,roughness=.8,metalness=0)=>new THREE.MeshStandardMaterial({color,roughness,metalness});
const asphalt=mat(0x25292f,.96),runoff=mat(0x858b8f,1),grass=mat(0x426844,1),wall=mat(0x77818a,.85,.2),carbon=mat(0x111820,.65,.25),rubber=mat(0x101114,.95),white=mat(0xf1f2f3,.72),red=mat(0xe5253e,.55,.18);
function initThree(){scene=new THREE.Scene();scene.background=new THREE.Color(0x9eb4c3);scene.fog=new THREE.Fog(0x9eb4c3,240,1250);camera=new THREE.PerspectiveCamera(61,innerWidth/innerHeight,.1,2600);renderer=new THREE.WebGLRenderer({antialias:false,alpha:false,powerPreference:'low-power',stencil:false});renderer.setPixelRatio(Math.min(devicePixelRatio||1,1));renderer.setSize(innerWidth,innerHeight);renderer.outputColorSpace=THREE.SRGBColorSpace;renderer.toneMapping=THREE.ACESFilmicToneMapping;renderer.toneMappingExposure=1.05;$('scene').appendChild(renderer.domElement);scene.add(new THREE.HemisphereLight(0xe8f1ff,0x43513d,1.55));const sun=new THREE.DirectionalLight(0xfff1d7,1.55);sun.position.set(-220,320,180);scene.add(sun);clock=new THREE.Clock();}
function getTrack(id){return TRACKS.find(t=>t.id===id)||TRACKS[0]}
function makeCurve(t){let pts=t.points.map(p=>new THREE.Vector3(p[0],0,p[1]));return new THREE.CatmullRomCurve3(pts,true,'catmullrom',.22)}
function basis(t){const p=curve.getPointAt((t%1+1)%1),tan=curve.getTangentAt((t%1+1)%1).normalize(),side=V(tan.z,0,-tan.x).normalize();return {p,tan,side}}
function at(t,lateral=0,height=0){const b=basis(t);return b.p.addScaledVector(b.side,lateral).add(V(0,height,0))}
function ribbon(inner,outer,y,material,segments=900){const pos=[],uv=[],idx=[];for(let i=0;i<=segments;i++){const t=i/segments;for(const x of [inner,outer]){const p=at(t,x,y);pos.push(p.x,p.y,p.z);uv.push(t*track.length/12,(x-inner)/Math.max(.01,outer-inner))}if(i<segments){const a=i*2;idx.push(a,a+2,a+1,a+1,a+2,a+3)}}const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(pos,3));g.setAttribute('uv',new THREE.Float32BufferAttribute(uv,2));g.setIndex(idx);g.computeVertexNormals();const m=new THREE.Mesh(g,material);m.material.side=THREE.DoubleSide;scene.add(m);return m}
function buildCircuit(){const road=10.8;ribbon(-road/2,road/2,.03,asphalt,1000);ribbon(-road/2-4,-road/2-.1,.015,runoff,1000);ribbon(road/2+.1,road/2+4,.015,runoff,1000);ribbon(-road/2-85,-road/2-4,-.1,grass,1000);ribbon(road/2+4,road/2+85,-.1,grass,1000);
for(const side of [-1,1]){const kerbGeo=new THREE.BoxGeometry(.48,.12,.8),kerbs=new THREE.InstancedMesh(kerbGeo,red,500),dummy=new THREE.Object3D();for(let i=0;i<500;i++){const t=i/500,p=at(t,side*(road/2+.34),.08),q=at((t+.001)%1,side*(road/2+.34),.08),d=q.clone().sub(p);dummy.position.copy(p.clone().add(q).multiplyScalar(.5));dummy.rotation.y=Math.atan2(d.x,d.z);dummy.updateMatrix();kerbs.setMatrixAt(i,dummy.matrix)}scene.add(kerbs);
const rail=ribbon(side*(road/2+5.5),side*(road/2+5.72),1.05,wall,700);rail.material.side=THREE.DoubleSide;
const postGeo=new THREE.CylinderGeometry(.045,.06,2.6,5),posts=new THREE.InstancedMesh(postGeo,carbon,180),dummy=new THREE.Object3D();for(let i=0;i<180;i++){const t=i/180,p=at(t,side*(road/2+6),2.1);dummy.position.copy(p);dummy.rotation.y=basis(t).tan.x;dummy.updateMatrix();posts.setMatrixAt(i,dummy.matrix)}scene.add(posts);
ribbon(side*(road/2+5.9),side*(road/2+6.05),2.7,carbon,500)}
// Paddock-side pit building and repeated grandstand modules, placed relative to the circuit.
for(let i=0;i<5;i++){const t=(i+.5)/5,side=i%2?1:-1,p=at(t,side*25,0),b=basis(t),g=new THREE.Group();g.position.copy(p);g.rotation.y=Math.atan2(b.tan.x,b.tan.z);for(let r=0;r<5;r++){const tier=new THREE.Mesh(new THREE.BoxGeometry(22-r*.8,.55,1.5),mat(r%2?0x8b969e:0xc1c8cc));tier.position.set(0,.5+r*.72,-r*.3);g.add(tier)}const roof=new THREE.Mesh(new THREE.BoxGeometry(23,.35,8),carbon);roof.position.set(0,4.5,-1.3);g.add(roof);scene.add(g)}
const start=at(.005,0,.05),line=new THREE.Mesh(new THREE.BoxGeometry(10.8,.035,.28),white);line.position.copy(start);line.rotation.y=Math.atan2(basis(.005).tan.x,basis(.005).tan.z);scene.add(line);
}
function loft(group,stations,material,radial=18){const pos=[],idx=[];for(const [z,w,y,h] of stations)for(let k=0;k<radial;k++){const a=k/radial*Math.PI*2;pos.push(Math.cos(a)*w,y+Math.sin(a)*h,z)}for(let r=0;r<stations.length-1;r++)for(let k=0;k<radial;k++){const a=r*radial+k,b=r*radial+(k+1)%radial,c=(r+1)*radial+k,d=(r+1)*radial+(k+1)%radial;idx.push(a,b,c,b,d,c)}const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(pos,3));g.setIndex(idx);g.computeVertexNormals();const m=new THREE.Mesh(g,material);m.material.side=THREE.DoubleSide;group.add(m);return m}
function wing(group,width,z,chord,y,material){const shape=new THREE.Shape();shape.moveTo(-width/2,z);shape.quadraticCurveTo(-width*.3,z-chord*.25,0,z-chord*.2);shape.quadraticCurveTo(width*.3,z-chord*.25,width/2,z);shape.lineTo(width/2,z+chord*.28);shape.quadraticCurveTo(0,z+chord*.42,-width/2,z+chord*.28);shape.closePath();const m=new THREE.Mesh(new THREE.ShapeGeometry(shape,12),material);m.rotation.x=Math.PI/2;m.position.y=y;group.add(m)}
function makeF1Car(color=0xe5253e,number=1){const g=new THREE.Group(),paint=mat(color,.38,.32),dark=carbon,glass= new THREE.MeshStandardMaterial({color:0x253d50,metalness:.2,roughness:.2});loft(g,[[2.8,.025,.48,.025],[2.35,.11,.5,.075],[1.65,.23,.53,.12],[.9,.42,.59,.18],[.1,.55,.62,.23],[-.7,.52,.61,.22],[-1.35,.39,.55,.16],[-1.85,.15,.52,.08]],paint,24);loft(g,[[.95,.09,.78,.06],[.55,.26,.84,.2],[-.35,.29,.84,.21],[-1.05,.13,.76,.1]],paint,20);
for(const s of [-1,1]){loft(g,[[.75,.05,.46,.04],[.35,.2,.51,.14],[-.45,.28,.53,.17],[-1.1,.17,.48,.11],[-1.35,.05,.43,.04]],paint,16);for(const z of [-1.25,1.35]){const a=V(s*.42,.58,z),b=V(s*.88,.4,z+.18),d=b.clone().sub(a),link=new THREE.Mesh(new THREE.CylinderGeometry(.018,.025,d.length(),6),dark);link.position.copy(a.add(b).multiplyScalar(.5));link.quaternion.setFromUnitVectors(V(0,1,0),d.normalize());g.add(link)}}
wing(g,2.55,2.18,.52,.34,dark);wing(g,2.25,-1.72,.6,.58,dark);
for(const x of [-.9,.9])for(const z of [-1.25,1.35]){const tire=new THREE.Mesh(new THREE.CylinderGeometry(.43,.43,.3,24),rubber);tire.rotation.z=Math.PI/2;tire.position.set(x,.43,z);g.add(tire);const rim=new THREE.Mesh(new THREE.CylinderGeometry(.2,.2,.31,18),mat(0xabb5be,.24,.85));rim.rotation.z=Math.PI/2;rim.position.copy(tire.position);g.add(rim)}
const tub=new THREE.Mesh(new THREE.SphereGeometry(.4,20,14),glass);tub.scale.set(.78,.48,1.15);tub.position.set(0,1.02,.25);g.add(tub);const helmet=new THREE.Mesh(new THREE.SphereGeometry(.2,16,12),mat(0xe8e8e4,.4));helmet.position.set(0,1.29,.08);g.add(helmet);const halo=new THREE.Mesh(new THREE.TorusGeometry(.46,.038,8,24,Math.PI),mat(0xc0c5ca,.28,.8));halo.rotation.z=Math.PI;halo.position.set(0,1.18,.25);g.add(halo);const intake=new THREE.Mesh(new THREE.TorusGeometry(.16,.045,8,16),dark);intake.rotation.x=Math.PI/2;intake.position.set(0,1.4,-.52);g.add(intake);const fin=new THREE.Mesh(new THREE.BoxGeometry(.045,.5,.38),paint);fin.position.set(0,.98,-1.25);g.add(fin);g.userData={color,number};return g}
const teamColors=[0xe5253e,0x1689d4,0x20a77a,0xf1f1ef,0xe5ad28,0x7c54b8,0x252a32,0xff7b24,0x3d9ec7,0xd7dbe0,0x7aa34d];
function placeCar(car,t,lane=0){const b=basis(t),p=b.p.clone().addScaledVector(b.side,lane);car.position.set(p.x,p.y+.02,p.z);car.rotation.y=Math.atan2(b.tan.x,b.tan.z)}
function makeGrid(count){cars=[];player=makeF1Car(0xe5253e,1);scene.add(player);const start=-.003;for(let i=0;i<count;i++){const isPlayer=i===0,c=isPlayer?player:makeF1Car(teamColors[(i+1)%teamColors.length],i+1);if(!isPlayer)scene.add(c);const row=Math.floor(i/2),lane=i%2===0?-1.45:1.45,t=(start-row*.0034+1)%1;cars.push({mesh:c,isPlayer,progress:t,lane,speed:0,skill:.82+(i%5)*.035,team:i%11})}cars.sort((a,b)=>a.isPlayer?-1:b.isPlayer?1:0);cars.forEach(c=>placeCar(c.mesh,c.progress,c.lane))}
function buildMap(){const pts=curve.getPoints(240),xs=pts.map(p=>p.x),zs=pts.map(p=>p.z),minx=Math.min(...xs),maxx=Math.max(...xs),minz=Math.min(...zs),maxz=Math.max(...zs);const d=pts.map((p,i)=>(i?'L':'M')+((p.x-minx)/(maxx-minx)*90+5).toFixed(1)+' '+((p.z-minz)/(maxz-minz)*110+5).toFixed(1)).join(' ');$('mapPath').setAttribute('d',d);return {pts,minx,maxx,minz,maxz}}
let mapData;
function startRace(){mode=document.querySelector('[data-mode].active').dataset.mode;track=getTrack($('track').value);curve=makeCurve(track);initThree();buildCircuit();mapData=buildMap();makeGrid(+$('opponents').value+1);cam=$('cameraMode').value;elapsed=0;progress=0;lastLapStart=0;speed=0;steer=0;ers=100;ersOn=false;drsOn=false;best=Infinity;lastLap=0;lapCount=0;lastLapStart=0;running=false;paused=false;$('menu').classList.add('hidden');$('pause').style.display='none';$('ui').classList.remove('hidden');$('session').textContent=mode==='TIME TRIAL'?'TIME TRIAL':'RACE';$('lap').textContent='01 / '+$('laps').value;$('centerCall').classList.remove('hidden');$('centerCall').textContent='GET READY';startLights=0;startClock=0;clock.start();lastFrame=0;raf=requestAnimationFrame(frame)}
let startClock=0,startLights=0;
function fmt(t){const m=Math.floor(t/60),s=(t%60).toFixed(3).padStart(6,'0');return String(m).padStart(2,'0')+':'+s}
function update(dt){if(!running){startClock+=dt;startLights=Math.min(5,Math.floor(startClock/.72)+1);$('centerCall').textContent='● '.repeat(Math.min(5,startLights));if(startClock>=4.2){running=true;lastLapStart=elapsed;$('centerCall').textContent='LIGHTS OUT';setTimeout(()=>$('centerCall').classList.add('hidden'),900)}return}
elapsed+=dt;const max=320,accel=throttle?105:0,brake=braking?190:0;speed=clamp(speed+(accel-brake-(throttle?0:8))*dt,0,max);const b=basis(progress),curveK=Math.abs(basis((progress+.002)%1).tan.clone().sub(b.tan).length())/.002;const cornerLimit=clamp(265/(1+curveK*5.5),82,320);speed=Math.min(speed,cornerLimit+(drsOn?18:0));const steering=steer*(.18+speed/92*.58);progress=(progress+(speed/3.6)/curve.getLength()*dt)%1;const lateral=steer*clamp(speed/260,0,1)*2.4;player.position.lerp(at(progress,lateral,.02),Math.min(1,dt*8));player.rotation.y=Math.atan2(b.tan.x,b.tan.z)-steering*.22;
for(let i=1;i<cars.length;i++){const c=cars[i],gap=(progress-c.progress+1)%1,target=265*c.skill+(gap<.015?-18:0);c.speed=lerp(c.speed,target,dt*.65);c.progress=(c.progress+(c.speed/3.6)/curve.getLength()*dt)%1;placeCar(c.mesh,c.progress,c.lane)}
// Basic proximity response: cars separate laterally rather than passing through each other.
for(let i=0;i<cars.length;i++)for(let j=i+1;j<cars.length;j++){const a=cars[i],bcar=cars[j],d=(a.progress-bcar.progress+1)%1;if(d<.0018||d>.9982){const dx=a.mesh.position.x-bcar.mesh.position.x,dz=a.mesh.position.z-bcar.mesh.position.z;if(dx*dx+dz*dz<8){a.lane=clamp(a.lane+(a.lane<=bcar.lane?-1:1)*.12,-3.8,3.8);bcar.lane=clamp(bcar.lane+(bcar.lane<a.lane?-1:1)*.12,-3.8,3.8)}}}
const lap=Math.floor(progress);$('time').textContent=fmt(elapsed);$('speed').textContent=Math.round(speed*3.6);$('gear').textContent=speed<1?'N':Math.min(8,Math.floor(speed/11)+1);$('rpmFill').style.width=(20+speed/92*80)+'%';$('lap').textContent=String(Math.min(+$('laps').value,Math.floor(progress*+$('laps').value)+1)).padStart(2,'0')+' / '+$('laps').value;$('best').textContent=Number.isFinite(best)?fmt(best):'--:--.---';$('gap').textContent='+'+(cars.slice(1).length?Math.max(0,(cars[1].progress-progress+1)%1*curve.getLength()/Math.max(speed/3.6,1)).toFixed(3):'0.000');$('drs').textContent=drsOn?'DRS ON':'DRS OFF';$('ers').textContent='ERS '+Math.round(ers)+'%';$('position').textContent='P '+String(1+cars.filter(c=>!c.isPlayer&&c.progress>progress).length).padStart(2,'0');
const rows=cars.map(c=>({n:c.mesh.userData.number,t:c.progress,me:c.isPlayer})).sort((a,b)=>b.t-a.t).slice(0,8);$('classRows').innerHTML=rows.map((r,i)=>'<div class="row '+(r.me?'me':'')+'"><span class="pos">'+String(i+1).padStart(2,'0')+'</span><b>'+(r.me?'YOU':'R'+String(r.n).padStart(2,'0'))+'</b><span>'+(r.me?'':(Math.abs(r.t-progress)*curve.getLength()/Math.max(speed/3.6,10)).toFixed(1)+'s')+'</span></div>').join('');
const camTarget=at(progress,cam==='cockpit'?0:cam==='nose'?0:0,cam==='cockpit'?1.48:cam==='nose'?1.0:4.5),look=at((progress+.008)%1,0,.8);if(cam==='tv'){const p=at(progress-.012,-7,4.1);camera.position.lerp(p,1-Math.exp(-dt*4));camera.lookAt(look)}else if(cam==='cockpit'){const p=at(progress+.001,0,1.55);camera.position.copy(p);camera.lookAt(look)}else{const p=at(progress+.003,0,1.1);camera.position.copy(p);camera.lookAt(look)}
const dot=at(progress,0,0);$('mapDot').setAttribute('cx',((dot.x-mapData.minx)/(mapData.maxx-mapData.minx)*90+5).toFixed(1));$('mapDot').setAttribute('cy',((dot.z-mapData.minz)/(mapData.maxz-mapData.minz)*110+5).toFixed(1));
if(progress<.001&&elapsed>12&&lastLapStart>0&&lapCount<+$('laps').value){lastLap=elapsed-lastLapStart;best=Math.min(best,lastLap);lastLapStart=elapsed;lapCount++;if(lapCount>=+$('laps').value){running=false;$('centerCall').classList.remove('hidden');$('centerCall').textContent='CHEQUERED FLAG';}}
}
function frame(now){if(now-lastFrame<32){raf=requestAnimationFrame(frame);return}const dt=Math.min(.05,(now-(lastFrame||now))/1000);lastFrame=now;if(!paused){update(dt);renderer.render(scene,camera)}raf=requestAnimationFrame(frame)}
function bindHold(id,set){const el=$(id),on=e=>{e.preventDefault();set(1);el.classList.add('active')},off=e=>{e.preventDefault();set(0);el.classList.remove('active')};el.addEventListener('pointerdown',on);['pointerup','pointercancel','pointerleave'].forEach(ev=>el.addEventListener(ev,off))}
bindHold('gas',v=>throttle=v);bindHold('brake',v=>braking=v);bindHold('left',v=>steer=v? -1:steer===-1?0:steer);bindHold('right',v=>steer=v?1:steer===1?0:steer);
$('camera').onclick=()=>{cam=cam==='tv'?'cockpit':cam==='cockpit'?'nose':'tv';$('camera').textContent='CAM · '+cam.toUpperCase()};$('drs').onclick=()=>drsOn=!drsOn;$('ers').onclick=()=>{ersOn=!ersOn};$('pauseBtn').onclick=()=>{paused=true;$('pause').style.display='grid'};$('resume').onclick=()=>{paused=false;$('pause').style.display='none'};$('restart').onclick=()=>{cleanup();startRace()};$('exit').onclick=()=>{cleanup();$('ui').classList.add('hidden');$('menu').classList.remove('hidden');$('pause').style.display='none'};
function cleanup(){cancelAnimationFrame(raf);running=false;paused=false;if(renderer){renderer.dispose();$('scene').innerHTML=''} }
window.addEventListener('resize',()=>{if(renderer&&camera){camera.aspect=innerWidth/innerHeight;camera.updateProjectionMatrix();renderer.setSize(innerWidth,innerHeight);renderer.setPixelRatio(Math.min(devicePixelRatio||1,1))}});
TRACKS.forEach(t=>{const o=document.createElement('option');o.value=t.id;o.textContent=t.name+' · '+t.location;$('track').appendChild(o)});$('track').value=TRACKS.find(t=>t.id==='it-1922')?'it-1922':TRACKS[0].id;
document.querySelectorAll('[data-mode]').forEach(b=>b.onclick=()=>{document.querySelectorAll('[data-mode]').forEach(x=>x.classList.remove('active'));b.classList.add('active')});$('start').onclick=startRace;
</script></body></html>'''
html=template.replace("__TRACKS__",embedded)
# Validate generated JavaScript before replacing the Android asset.
scripts=re.findall(r"<script>(.*?)</script>",html,re.S)
if not scripts: raise SystemExit("Generated runtime script missing")
tmp=Path("/tmp/apexrush-v29-check.js");tmp.write_text(scripts[-1],encoding="utf-8")
subprocess.run(["node","--check",str(tmp)],check=True)
html_path.write_text(html,encoding="utf-8")
print("Apex Rush v2.9 core replacement written:",html_path,"bytes",html_path.stat().st_size,"tracks",len(tracks))
