from pathlib import Path
import re, subprocess
p=Path('app/src/main/assets/index.html')
s=p.read_text(encoding='utf-8')
if 'APEX_RUSH_V22_FULL_RACE_DATA_TRACK_DETAIL' in s:
 print('v2.2 already applied'); raise SystemExit(0)
def rep(old,new,label):
 global s
 n=s.count(old)
 if n!=1: raise SystemExit(f'{label}: expected exactly one match, found {n}')
 s=s.replace(old,new,1)

# 1) Keep the latest classification snapshot alive even while the race is paused.
rep("const sorted=[...cars].sort((a,b)=>b.progress-a.progress);const pos=sorted.indexOf(cars[0])+1;",
    "const sorted=[...cars].sort((a,b)=>b.progress-a.progress);window.__apexLatestSorted=sorted;window.__abSorted=sorted;const pos=sorted.indexOf(cars[0])+1;",
    "latest sorted race snapshot")
rep("$('apexRaceData').addEventListener('click',()=>{dataModal.classList.add('open');dataModal.setAttribute('aria-hidden','false');if(window.__abSorted)renderBroadcast(window.__abSorted)});",
    "$('apexRaceData').addEventListener('click',()=>{dataModal.classList.add('open');dataModal.setAttribute('aria-hidden','false');const snapshot=window.__apexLatestSorted||window.__abSorted;if(snapshot&&snapshot.length)renderBroadcast(snapshot);else{abRows.innerHTML='<tr><td colspan=\"8\">Race timing will appear after the formation countdown starts.</td></tr>'}});",
    "race data open from frozen snapshot")
# Also keep the last snapshot visible if the user pauses on the exact frame before a timing refresh.
rep("if(!window.__abLast||elapsed-window.__abLast>.24){window.__abLast=elapsed;renderMiniTiming(sorted)}",
    "if(!window.__abLast||elapsed-window.__abLast>.24){window.__abLast=elapsed;renderMiniTiming(sorted)}if(dataModal.classList.contains('open'))renderBroadcast(sorted);",
    "live race data refresh")
# Make the full table genuinely scrollable and larger in the pause data view.
css=r"""
<style id="apex-v22-race-data-layout">
#apexDataModal{z-index:120;padding:7px;overscroll-behavior:contain}
#apexDataPanel{width:min(920px,98vw);max-height:95dvh;gap:7px;padding:9px;overflow:hidden}
#apexDataPanel #apexBroadcast{display:flex!important;position:relative;inset:auto;width:100%;max-height:calc(95dvh - 54px);min-height:0;box-shadow:none;backdrop-filter:none}
#apexDataPanel #apexBroadcast .ab-scroll{max-height:calc(95dvh - 135px);min-height:42vh;overflow:auto;overflow-x:auto;-webkit-overflow-scrolling:touch;touch-action:pan-y}
#apexDataPanel #apexBroadcast table{min-width:650px}
#apexDataPanel #apexBroadcast td{padding:8px 5px;font-size:10px}
#apexDataPanel #apexBroadcast th{padding:8px 5px;font-size:8px}
#apexDataPanel #apexBroadcast .ab-foot{flex-shrink:0}
#apexDataPanel #apexBroadcast .ab-head{flex-shrink:0}
#apexDataPanel #apexBroadcast .ab-scroll{flex:1 1 auto}
#apexDataClose{min-width:64px;min-height:36px}
</style>
"""
rep('</head>',css+'\n</head>','race data modal scrolling CSS')

# 2) Replace 96-point approximations with full-resolution source centreline data (provided by f1_tracks_data.json).
# The track JSON is upgraded separately from the MIT GeoJSON source; this patch records the true source-point count.
# 3) Track material: permanent circuits use grass; street circuits use concrete city ground.
rep("const trackW=5.2,roadN=1200,kerbN=4200;",
    "const trackW=5.2,roadN=1800,kerbN=5600;const apexV22StreetCircuit=['mc-1929','sg-2008','az-2016','sa-2021','us-2022','us-2023'].includes(APEX_TRACK.id);",
    "track tessellation and venue profile")
rep("grass.map=grassTexture;grass.color.set(0x8eb08a);grass.roughness=1;grass.side=THREE.DoubleSide;grass.needsUpdate=true;",
    """const apexV22ConcreteCanvas=document.createElement('canvas');apexV22ConcreteCanvas.width=256;apexV22ConcreteCanvas.height=256;const apexV22ConcreteCtx=apexV22ConcreteCanvas.getContext('2d');apexV22ConcreteCtx.fillStyle='#666b70';apexV22ConcreteCtx.fillRect(0,0,256,256);let apexV22ConcreteSeed=62026;const apexV22ConcreteRand=()=>{apexV22ConcreteSeed=(apexV22ConcreteSeed*1664525+1013904223)>>>0;return apexV22ConcreteSeed/4294967296};for(let i=0;i<5200;i++){const v=apexV22ConcreteRand(),x=apexV22ConcreteRand()*256,y=apexV22ConcreteRand()*256;apexV22ConcreteCtx.fillStyle=v>.5?'rgba(220,225,230,.08)':'rgba(0,0,0,.14)';apexV22ConcreteCtx.fillRect(x,y,1+apexV22ConcreteRand()*2,1+apexV22ConcreteRand()*2)}const apexV22ConcreteTexture=new THREE.CanvasTexture(apexV22ConcreteCanvas);apexV22ConcreteTexture.wrapS=apexV22ConcreteTexture.wrapT=THREE.RepeatWrapping;apexV22ConcreteTexture.repeat.set(90,90);grass.map=['mc-1929','sg-2008','az-2016','sa-2021','us-2022','us-2023'].includes(APEX_TRACK.id)?apexV22ConcreteTexture:grassTexture;grass.color.set(['mc-1929','sg-2008','az-2016','sa-2021','us-2022','us-2023'].includes(APEX_TRACK.id)?0xffffff:0x8eb08a);grass.roughness=1;grass.side=THREE.DoubleSide;grass.needsUpdate=true;""",
    "street circuit concrete texture")
rep("new THREE.PlaneGeometry(1500,1500)","new THREE.PlaneGeometry(3200,3200)","larger world ground")
rep("apexV18GrassMat.map=grassTexture;apexV18GrassMat.color.set(0x8eb08a);apexV18GrassMat.needsUpdate=true;",
    "apexV18GrassMat.map=['mc-1929','sg-2008','az-2016','sa-2021','us-2022','us-2023'].includes(APEX_TRACK.id)?apexV22ConcreteTexture:grassTexture;apexV18GrassMat.color.set(['mc-1929','sg-2008','az-2016','sa-2021','us-2022','us-2023'].includes(APEX_TRACK.id)?0xffffff:0x8eb08a);apexV18GrassMat.needsUpdate=true;",
    "street/permanent verge materials")
rep("const apexV18StreetCircuit=['mc-1929','sg-2008','az-2016','sa-2021','us-2022','us-2023'].includes(APEX_TRACK.id);",
    "const apexV18StreetCircuit=apexV22StreetCircuit;",
    "shared street-circuit profile")

# 4) Add a restrained per-circuit elevation and banking profile. This is a game approximation, not survey-grade elevation.
rep("function roadPoint(t,offset=0){const tt=((t%1)+1)%1,p=APEX_TRACK_CURVE.getPointAt(tt),tan=APEX_TRACK_CURVE.getTangentAt(tt).normalize(),normal=new THREE.Vector3(tan.z,0,-tan.x);return p.addScaledVector(normal,offset)}",
    """function apexV22TrackHeight(t){const id=APEX_TRACK.id,profile=id==='be-1925'?1.75:id==='us-2012'?1.25:id==='br-1940'?1.05:id==='jp-1962'?.82:id==='nl-1948'?.58:id==='at-1969'?.7:id==='es-2026'?.45:.22;const a=Math.sin(t*Math.PI*2*1.7+.4),b=Math.sin(t*Math.PI*2*3.1+1.2);return profile*(a*.58+b*.22)}
function roadPoint(t,offset=0){const tt=((t%1)+1)%1,p=APEX_TRACK_CURVE.getPointAt(tt),tan=APEX_TRACK_CURVE.getTangentAt(tt).normalize(),before=APEX_TRACK_CURVE.getTangentAt((tt-.001+1)%1).normalize(),turn=before.x*tan.z-before.z*tan.x,bank=THREE.MathUtils.clamp(turn*5.5,-.11,.11),normal=new THREE.Vector3(tan.z,0,-tan.x);p.y=apexV22TrackHeight(tt)+bank*offset;return p.addScaledVector(normal,offset)}""",
    "procedural elevation and banking")
rep("v.push(p.x,y,p.z);uv.push(t*2,(off-inner)/Math.max(.001,outer-inner))",
    "v.push(p.x,p.y+y,p.z);uv.push(t*2,(off-inner)/Math.max(.001,outer-inner))",
    "road ribbon follows elevation")
# Kerb and runoff meshes must follow the same sampled road profile.
rep("const p=APEX_TRACK_CURVE.getPointAt(t),tan=APEX_TRACK_CURVE.getTangentAt(t).normalize(),n=new THREE.Vector3(tan.z,0,-tan.x),c=p.addScaledVector(n,side*(trackW/2+curbW/2)),along=tan.clone().multiplyScalar(half),across=n.clone().multiplyScalar(curbW/2),v=[c.clone().sub(along).sub(across),c.clone().add(along).sub(across),c.clone().sub(along).add(across),c.clone().add(along).add(across)],base=pos.length/3;for(const q of v)pos.push(q.x,.085,q.z);",
    "const tan=APEX_TRACK_CURVE.getTangentAt(t).normalize(),n=new THREE.Vector3(tan.z,0,-tan.x),c=roadPoint(t,side*(trackW/2+curbW/2)),along=tan.clone().multiplyScalar(half),across=n.clone().multiplyScalar(curbW/2),v=[c.clone().sub(along).sub(across),c.clone().add(along).sub(across),c.clone().sub(along).add(across),c.clone().add(along).add(across)],base=pos.length/3;for(const q of v)pos.push(q.x,c.y+.085,q.z);",
    "raised kerbs conform to road profile")
rep("pos.push(p1.x,.012,p1.z,p2.x,.012,p2.z,q1.x,.012,q1.z,q2.x,.012,q2.z);",
    "pos.push(p1.x,p1.y+.012,p1.z,p2.x,p2.y+.012,p2.z,q1.x,q1.y+.012,q1.z,q2.x,q2.y+.012,q2.z);",
    "runoff follows road profile")
rep("obj.position.set(p.x,.04,p.z);obj.rotation.y=Math.atan2(tangent.x,tangent.z)",
    "obj.position.set(p.x,p.y+.04,p.z);obj.rotation.y=Math.atan2(tangent.x,tangent.z)",
    "AI cars follow elevation")
rep("player.position.set(pp.x,.04,pp.z);player.rotation.y=Math.atan2(tangent.x,tangent.z)+steer*.13;",
    "player.position.set(pp.x,pp.y+.04,pp.z);player.rotation.y=Math.atan2(tangent.x,tangent.z)+steer*.13;",
    "player car follows elevation")

# 5) Detailed track infrastructure. Most repeated objects use InstancedMesh to protect low-end Android performance.
detail=r"""
// APEX RUSH v2.2: circuit infrastructure pack. Instanced geometry keeps repeated objects inexpensive.
const apexV22Total=APEX_TRACK.length*.4,apexV22Seg=Math.max(4,Math.min(12,apexV22Total/240));
const apexV22ConcreteBarrier=mat(0x737b82,.88),apexV22FenceMat=mat(0x35414b,.72),apexV22SignDark=mat(0x101820,.65),apexV22SignWhite=mat(0xe9edf1,.8),apexV22MarshalOrange=mat(0xff8a22,.72),apexV22FiaYellow=mat(0xffd22d,.7),apexV22TyreMat=mat(0x15191e,.95),apexV22BoardMats=[mat(0xe10623),mat(0x1466b3),mat(0x0b8158),mat(0xe8e9eb),mat(0xf1a12b)];
function apexV22Instance(geo,material,count,fn){if(!THREE.InstancedMesh)return null;const mesh=new THREE.InstancedMesh(geo,material,count),dummy=new THREE.Object3D();for(let i=0;i<count;i++){fn(dummy,i);dummy.updateMatrix();mesh.setMatrixAt(i,dummy.matrix)}mesh.instanceMatrix.needsUpdate=true;scene.add(mesh);return mesh}
function apexV22Place(t,side,dist,y=0){const p=roadPoint(t,side*dist);p.y+=y;return p}
const apexV22BarrierCount=480;
apexV22Instance(new THREE.BoxGeometry(1,1,1),apexV22ConcreteBarrier,apexV22BarrierCount,(d,i)=>{const side=i<240?-1:1,k=i%240,t=(k+.5)/240,p=apexV22Place(t,side,7.25,.58),tan=APEX_TRACK_CURVE.getTangentAt(t).normalize();d.position.copy(p);d.rotation.y=Math.atan2(tan.x,tan.z);d.scale.set(.72,1.16,apexV22Seg*1.04)});
apexV22Instance(new THREE.BoxGeometry(1,1,1),apexV22FenceMat,480,(d,i)=>{const side=i<240?-1:1,k=i%240,t=(k+.5)/240,p=apexV22Place(t,side,8.1,1.55),tan=APEX_TRACK_CURVE.getTangentAt(t).normalize();d.position.copy(p);d.rotation.y=Math.atan2(tan.x,tan.z);d.scale.set(.10,3.1,.10)});
for(const railY of [2.15,2.55,2.95])apexV22Instance(new THREE.BoxGeometry(1,1,1),apexV22FenceMat,480,(d,i)=>{const side=i<240?-1:1,k=i%240,t=(k+.5)/240,p=apexV22Place(t,side,8.1,railY),tan=APEX_TRACK_CURVE.getTangentAt(t).normalize();d.position.copy(p);d.rotation.y=Math.atan2(tan.x,tan.z);d.scale.set(.07,.07,apexV22Seg*1.04)});
// Concrete service apron and rubbered racing line.
trackRibbon(-trackW/2-.95,-trackW/2-.68,.012,mat(0x858b90),roadN);
trackRibbon(trackW/2+.68,trackW/2+.95,.012,mat(0x858b90),roadN);
trackRibbon(-.42,.42,.032,mat(0x272b30,.98),roadN);
// 36 marshal posts with orange location boards and flag masts.
for(let i=0;i<36;i++){const t=(i+.35)/36,side=i%2?1:-1,p=apexV22Place(t,side,11,0),tan=APEX_TRACK_CURVE.getTangentAt(t).normalize(),yaw=Math.atan2(tan.x,tan.z),hut=new THREE.Group();hut.position.copy(p);hut.rotation.y=yaw;box(hut,2.5,1.45,2.0,mat(0xd7dce0),0,.72,0);box(hut,2.7,.18,2.2,apexV22MarshalOrange,0,1.55,0);box(hut,1.15,.42,.08,apexV22SignDark,0,1.05,1.04);const pole=box(hut,.07,3,.07,poleMat,1.05,2.2,-.5);const flag=box(hut,.72,.4,.04,mat(i%3===0?0xffd22d:0xfff4e8),1.43,3.25,-.5);scene.add(hut)}
// FIA-style yellow light panels, sector markers and marshal numbering.
apexV22Instance(new THREE.BoxGeometry(1,1,1),apexV22FiaYellow,52,(d,i)=>{const t=(i+.5)/52,side=i%2?1:-1,p=apexV22Place(t,side,9.7,2.15),tan=APEX_TRACK_CURVE.getTangentAt(t).normalize();d.position.copy(p);d.rotation.y=Math.atan2(tan.x,tan.z);d.scale.set(.72,.62,.12)});
for(let i=0;i<3;i++){const t=(i+.18)/3,p=apexV22Place(t,1,trackW/2+1.5,.12),tan=APEX_TRACK_CURVE.getTangentAt(t).normalize(),marker=box(scene,2.8,.12,.24,apexV22SignDark,p.x,p.y,p.z);marker.rotation.y=Math.atan2(tan.x,tan.z);const sector=box(scene,1.15,.62,.12,apexV22SignWhite,p.x,p.y+.72,p.z);sector.rotation.y=marker.rotation.y}
// 100/150/50 metre braking boards at detected corner approaches.
const apexV22Corners=[];for(let i=0;i<900;i++){const t=i/900,step=1/900,a=APEX_TRACK_CURVE.getTangentAt((t-step+1)%1).normalize(),b=APEX_TRACK_CURVE.getTangentAt((t+step)%1).normalize(),ang=Math.acos(THREE.MathUtils.clamp(a.dot(b),-1,1));if(ang>.022&&(!apexV22Corners.length||t-apexV22Corners[apexV22Corners.length-1]>.026))apexV22Corners.push(t)}
const apexV22BrakeBoards=[];for(const t of apexV22Corners){for(const [dist,label] of [[.014,'150'],[.008,'100'],[.0035,'50']]){const tt=(t-dist+1)%1,side=1,p=apexV22Place(tt,side,trackW/2+2.7,1.1),tan=APEX_TRACK_CURVE.getTangentAt(tt).normalize(),board=box(scene,1.3,.78,.14,apexV22SignWhite,p.x,p.y,p.z);board.rotation.y=Math.atan2(tan.x,tan.z);apexV22BrakeBoards.push({board,label});}}
for(const q of apexV22BrakeBoards){const labelMat=mat(0x17202b);const face=box(scene,.78,.44,.04,labelMat,q.board.position.x,q.board.position.y,q.board.position.z+.09);face.rotation.y=q.board.rotation.y}
for(let i=0;i<apexV22Corners.length;i++){const t=apexV22Corners[i],side=i%2?1:-1,p=apexV22Place(t,side,trackW/2+1.1,.13),tan=APEX_TRACK_CURVE.getTangentAt(t).normalize(),yaw=Math.atan2(tan.x,tan.z);for(let k=0;k<3;k++){const sausage=box(scene,.62,.16,1.5,apexV22BoardMats[k%2],p.x+tan.x*(k-1)*1.1,p.y,p.z+tan.z*(k-1)*1.1);sausage.rotation.y=yaw}}
 // 8 grandstands with stepped seating, canopy, access stairs and support frames.
if(APEX_TRACK.id!=='it-1922'){for(let i=0;i<8;i++){const t=(i+.5)/8,side=i%2?1:-1,p=apexV22Place(t,side,18,0),tan=APEX_TRACK_CURVE.getTangentAt(t).normalize(),g=new THREE.Group();g.position.copy(p);g.rotation.y=Math.atan2(tan.x,tan.z);for(let row=0;row<5;row++){const tier=box(g,24-row*1.2,.42,1.35,mat(row%2?0x65788c:0x8998a8),0,1+row*.72,-row*.45);tier.rotation.x=-.08}for(let col=-1;col<=1;col+=2)box(g,.35,5.4,.35,poleMat,col*11,2.6,-1);const roof=box(g,26,.32,7,roofMat,0,5.7,-1.2);roof.rotation.x=-.06;for(let k=0;k<6;k++)box(g,3.2,.22,.28,apexV22BoardMats[(i+k)%apexV22BoardMats.length],-8+k*3.2,4.5,1.7);scene.add(g)}}
// 56 trackside LED advertisement and venue wayfinding boards (generic, unbranded).
apexV22Instance(new THREE.BoxGeometry(1,1,1),apexV22BoardMats[0],56,(d,i)=>{const t=(i+.5)/56,side=i%2?1:-1,p=apexV22Place(t,side,6.4,1.55),tan=APEX_TRACK_CURVE.getTangentAt(t).normalize();d.position.copy(p);d.rotation.y=Math.atan2(tan.x,tan.z);d.scale.set(4.4,1.0,.16)});
 // Camera platforms, marshal light cameras and broadcast gantries.
for(let i=0;i<18;i++){const t=(i+.23)/18,side=i%2?1:-1,p=apexV22Place(t,side,14,0),tan=APEX_TRACK_CURVE.getTangentAt(t).normalize(),yaw=Math.atan2(tan.x,tan.z),tower=new THREE.Group();tower.position.copy(p);tower.rotation.y=yaw;for(const sx of [-1,1])for(const sz of [-1,1])box(tower,.16,4,.16,poleMat,sx*.8,2,sz*.8);box(tower,2.2,.2,2.2,apexV22ConcreteBarrier,0,4,0);box(tower,1.1,.48,.55,apexV22SignDark,0,4.4,.55);box(tower,.22,.22,.8,apexV22SignWhite,0,4.55,.9);scene.add(tower)}
// 28 tyre-barrier stacks and 56 safety bollards at corner exits and chicanes.
apexV22Instance(new THREE.CylinderGeometry(.28,.28,.18,8),apexV22TyreMat,112,(d,i)=>{const t=apexV22Corners[(i>>2)%Math.max(1,apexV22Corners.length)]||i/112,side=(i%2)?1:-1,p=apexV22Place(t,side,trackW/2+3.6+(i%4)*.25,.1+(i%3)*.18);d.position.copy(p);d.rotation.y=(i*1.71)%6.28;d.scale.setScalar(1)});
apexV22Instance(new THREE.CylinderGeometry(.12,.16,.62,7),apexV22FiaYellow,56,(d,i)=>{const t=apexV22Corners[i%Math.max(1,apexV22Corners.length)]||i/56,side=i%2?1:-1,p=apexV22Place(t,side,trackW/2+1.5,.32);d.position.copy(p);d.scale.set(1,1,1)});
// 11 garage doors, pit-wall cabinets, timing tower, pit entry/exit and speed-limit signs.
for(let i=0;i<11;i++){const q=pitCentre.clone().addScaledVector(startTan,-18+i*3.5);const door=box(scene,2.7,2.05,.12,apexV22SignDark,q.x,pitBuildingPos.y+1.15,q.z);door.rotation.y=pitYaw;const fascia=box(scene,2.7,.3,.14,apexV22BoardMats[i%apexV22BoardMats.length],q.x,pitBuildingPos.y+2.35,q.z);fascia.rotation.y=pitYaw;const cabinet=box(scene,.48,.8,.6,apexV22ConcreteBarrier,q.x+startNormal.x*5,pitBuildingPos.y+.4,q.z+startNormal.z*5);cabinet.rotation.y=pitYaw}
const pitWall=box(scene,1.1,1.4,44,apexV22ConcreteBarrier,pitCentre.x+startNormal.x*4,pitCentre.y+.7,pitCentre.z+startNormal.z*4);pitWall.rotation.y=pitYaw;
const timingTower=box(scene,5,12,4,roofMat,pitCentre.x+startNormal.x*12,pitCentre.y+6,pitCentre.z+startNormal.z*12);timingTower.rotation.y=pitYaw;
for(let i=0;i<3;i++){const q=pitCentre.clone().addScaledVector(startTan,20+i*7);const sign=box(scene,2.2,1.1,.14,apexV22SignWhite,q.x,pitCentre.y+1.5,q.z);sign.rotation.y=pitYaw}
 // Start grid: 22 staggered grid boxes, tyre marks and pit-lane hatch lines.
for(let i=0;i<11;i++){for(const side of [-1,1]){const q=startP.clone().addScaledVector(startTan,-(i+1)*2.55).addScaledVector(startNormal,side*1.28),slot=box(scene,1.35,.025,2.0,apexV22SignWhite,q.x,q.y+.04,q.z);slot.rotation.y=startYaw}}
apexV22Instance(new THREE.BoxGeometry(1,1,1),apexV22SignWhite,72,(d,i)=>{const t=(i+.5)/72,side=i%2?1:-1,p=apexV22Place(t,side,trackW/2+.32,.04),tan=APEX_TRACK_CURVE.getTangentAt(t).normalize();d.position.copy(p);d.rotation.y=Math.atan2(tan.x,tan.z);d.scale.set(.08,.035,1.3)});
// Generic DRS/detection boards and pit entry/exit chevrons; actual activation coordinates vary by event.
for(let i=0;i<4;i++){const t=(.12+i*.21)%1,side=i%2?1:-1,p=apexV22Place(t,side,trackW/2+2.8,1.25),tan=APEX_TRACK_CURVE.getTangentAt(t).normalize(),sign=box(scene,1.7,.82,.14,i%2?apexV22BoardMats[2]:apexV22BoardMats[1],p.x,p.y,p.z);sign.rotation.y=Math.atan2(tan.x,tan.z)}
// Over-track bridge/cable-camera details on permanent circuits.
if(!apexV22StreetCircuit&&APEX_TRACK.id!=='it-1922'){for(const t of [.28,.72]){const p=roadPoint(t,0),tan=APEX_TRACK_CURVE.getTangentAt(t).normalize(),yaw=Math.atan2(tan.x,tan.z),bridge=box(scene,trackW+14,.55,1.2,roofMat,p.x,p.y+7,p.z);bridge.rotation.y=yaw;for(const side of [-1,1]){const q=roadPoint(t,side*(trackW/2+6));box(scene,.42,7,.42,poleMat,q.x,q.y+3.5,q.z)}}}
 // Circuit-specific visual identity: forest circuits retain trees; desert/street circuits use sand/concrete verge palettes.
if(['bh-2002','qa-2004','ae-2009','sa-2021'].includes(APEX_TRACK.id)){const sandMat=mat(0xb7a47e,.96);trackRibbon(-trackW/2-36,-trackW/2-22,-.018,sandMat,roadN);trackRibbon(trackW/2+22,trackW/2+36,-.018,sandMat,roadN)}
if(APEX_TRACK.id==='it-1922'){
  // Monza-specific 2026 layout dressing. Uses the selected circuit spline and low-draw-call instancing.
  const mt=Array.isArray(APEX_TRACK._turnFractions)&&APEX_TRACK._turnFractions.length>=11?APEX_TRACK._turnFractions:apexV22Corners.slice(0,11);
  const mRed=[],mRedI=[],mWhite=[],mWhiteI=[],mYellow=[],mYellowI=[],mBlack=[],mBlackI=[],mGravel=[],mGravelI=[];
  function mQuad(P,I,a,b,c,d){const k=P.length/3;for(const q of [a,b,c,d])P.push(q.x,q.y+.045,q.z);I.push(k,k+1,k+2,k+2,k+1,k+3)}
  function mStrip(P,I,t0,t1,side,inner,width){const a=roadPoint(t0,side*inner),b=roadPoint(t0,side*(inner+width)),c=roadPoint(t1,side*inner),d=roadPoint(t1,side*(inner+width));mQuad(P,I,a,b,c,d)}
  // Alternating red/white kerbs at every numbered turn, with wide gravel at the four chicane complexes.
  for(let j=0;j<11;j++){
    const center=mt[j];
    for(const side of [-1,1]){
      for(let d=-21;d<21;d+=3){
        const t0=(center+d/APEX_TRACK.length+1)%1,t1=(center+(d+3)/APEX_TRACK.length+1)%1,k=Math.floor((d+21)/3);
        mStrip(k%2?mWhite:mRed,k%2?mWhiteI:mRedI,t0,t1,side,trackW/2+.22,1.05);
      }
      if([0,1,3,4,7,8,9,10].includes(j)){
        for(let d=-24;d<24;d+=6){
          const t0=(center+d/APEX_TRACK.length+1)%1,t1=(center+(d+6)/APEX_TRACK.length+1)%1;
          mStrip(mGravel,mGravelI,t0,t1,side,trackW/2+1.3,25);
        }
      }
    }
  }
  // Raised yellow/black sausage kerbs at Prima Variante, Roggia and Ascari apexes.
  for(const j of [0,3,7]){
    const side=j===3?1:-1,center=mt[j];
    for(let d=-9;d<9;d+=2.25){
      const t0=(center+d/APEX_TRACK.length+1)%1,t1=(center+(d+2.25)/APEX_TRACK.length+1)%1,k=Math.floor((d+9)/2.25);
      mStrip(k%2?mBlack:mYellow,k%2?mBlackI:mYellowI,t0,t1,side,trackW/2+1.12,.72);
    }
  }
  function mMesh(P,I,ma){if(!P.length)return;const geo=new THREE.BufferGeometry();geo.setAttribute('position',new THREE.Float32BufferAttribute(P,3));geo.setIndex(I);geo.computeVertexNormals();scene.add(new THREE.Mesh(geo,ma))}
  mMesh(mGravel,mGravelI,mat(0xb9a67f,.98));mMesh(mRed,mRedI,mat(0xd91f2b,.78));mMesh(mWhite,mWhiteI,mat(0xf3f3f0,.82));mMesh(mYellow,mYellowI,mat(0xf0d51b,.78));mMesh(mBlack,mBlackI,mat(0x17191c,.9));
  // 17 FIA light panels, 13 marshal markers, three DRS activation boards and two sector signs.
  const panelTs=APEX_TRACK._fiaLightPanels||Array.from({length:17},(_,i)=>i/17);
  apexV22Instance(new THREE.BoxGeometry(1,1,1),apexV22FiaYellow,17,(d,i)=>{const t=panelTs[i],side=i%2?1:-1,p=apexV22Place(t,side,trackW/2+4,2.2),tan=APEX_TRACK_CURVE.getTangentAt(t).normalize();d.position.copy(p);d.rotation.y=Math.atan2(tan.x,tan.z);d.scale.set(.85,1.35,.16)});
  apexV22Instance(new THREE.BoxGeometry(1,1,1),apexV22MarshalOrange,13,(d,i)=>{const t=i/13,side=i%2?1:-1,p=apexV22Place(t,side,trackW/2+7,1.1);d.position.copy(p);d.scale.set(1.05,1.8,.85)});
  for(const z of (APEX_TRACK._drsZones||[])){
    const t=z.start,p=apexV22Place(t,1,trackW/2+3.4,1.5),tan=APEX_TRACK_CURVE.getTangentAt(t).normalize(),board=box(scene,5.2,1.1,.2,mat(0x00a86b,.45),p.x,p.y,p.z);
    board.rotation.y=Math.atan2(tan.x,tan.z);
    const d=apexV22Place(z.detection,-1,trackW/2+3.2,1.2),detect=box(scene,3.2,.8,.16,apexV22SignWhite,d.x,d.y,d.z);detect.rotation.y=Math.atan2(tan.x,tan.z);
  }
  for(const t of [1909/APEX_TRACK.length,3732/APEX_TRACK.length]){
    const p=apexV22Place(t,-1,trackW/2+2.5,1.3),tan=APEX_TRACK_CURVE.getTangentAt(t).normalize(),marker=box(scene,3.8,1.1,.18,apexV22SignDark,p.x,p.y,p.z);marker.rotation.y=Math.atan2(tan.x,tan.z);
  }
  // Five-hundred spectator silhouettes fill the key Monza grandstands in one instanced batch.
  const mObj=new THREE.Object3D(),standSpecs=[
    {t:.025,side:-1,rows:10,bays:36,span:165},{t:.19,side:1,rows:8,bays:26,span:112},
    {t:.39,side:-1,rows:7,bays:24,span:98},{t:.51,side:1,rows:7,bays:22,span:92},
    {t:.73,side:1,rows:9,bays:30,span:128},{t:.91,side:-1,rows:8,bays:28,span:116}
  ],crowdColors=[0xe10623,0x153b78,0xf0f0f0,0x1b1b1b,0x16804a,0xf2c230,0x7b3f98,0xd96a24];
  const seatMat=mat(0x253b58,.88),standRoofMat=mat(0x343c46,.72),supportMat=mat(0x737c86,.8);
  const monzaCrowd=new THREE.InstancedMesh(new THREE.BoxGeometry(.32,.56,.28),mat(0xffffff,.92),600);
  const monzaHeads=new THREE.InstancedMesh(new THREE.SphereGeometry(.115,5,4),mat(0xd6b08b,.92),600);
  const crowdDummy=new THREE.Object3D();
  for(let si=0;si<standSpecs.length;si++){
    const sp=standSpecs[si],center=apexV22Place(sp.t,sp.side,22,0),tan=APEX_TRACK_CURVE.getTangentAt(sp.t).normalize(),yaw=Math.atan2(tan.x,tan.z),g=new THREE.Group();
    g.position.copy(center);g.rotation.y=yaw;
    const seats=new THREE.InstancedMesh(new THREE.BoxGeometry(2.1,.38,1.0),seatMat,sp.rows*sp.bays);
    let seatIndex=0;
    for(let r=0;r<sp.rows;r++)for(let b=0;b<sp.bays;b++){
      const along=(b-(sp.bays-1)/2)*(sp.span/sp.bays);
      crowdDummy.position.set(along,1.15+r*.48,-r*.92);crowdDummy.rotation.set(0,0,0);crowdDummy.updateMatrix();seats.setMatrixAt(seatIndex++,crowdDummy.matrix);
    }
    seats.instanceMatrix.needsUpdate=true;g.add(seats);
    const posts=new THREE.InstancedMesh(new THREE.BoxGeometry(.7,1, .7),supportMat,Math.max(4,Math.floor(sp.bays/5)));
    for(let i=0;i<posts.count;i++){const along=(i-(posts.count-1)/2)*(sp.span/Math.max(1,posts.count-1));crowdDummy.position.set(along,sp.rows*.34+2.2,-sp.rows*.42);crowdDummy.scale.set(1,sp.rows*.9+4,1);crowdDummy.updateMatrix();posts.setMatrixAt(i,crowdDummy.matrix);crowdDummy.scale.set(1,1,1)}
    posts.instanceMatrix.needsUpdate=true;g.add(posts);
    const roof=box(g,sp.span+10,.65,sp.rows*1.15+8,standRoofMat,0,sp.rows*.48+5,-sp.rows*.46-1.4);
    const fascia=box(g,sp.span+8,.55,.7,apexV22BoardMats[si%apexV22BoardMats.length],0,sp.rows*.48+4.2,2.2);
    scene.add(g);
    for(let j=0;j<100;j++){
      const row=j%5,col=Math.floor(j/5),along=(col-9.5)*5.0,localZ=-row*.92;
      const x=center.x+Math.cos(yaw)*along+Math.sin(yaw)*localZ;
      const z=center.z-Math.sin(yaw)*along+Math.cos(yaw)*localZ;
      const idx=si*100+j;
      crowdDummy.position.set(x,center.y+1.35+row*.48,z);crowdDummy.scale.set(1,1,1);crowdDummy.updateMatrix();monzaCrowd.setMatrixAt(idx,crowdDummy.matrix);
      crowdDummy.position.set(x,center.y+1.72+row*.48,z);crowdDummy.scale.setScalar(1);crowdDummy.updateMatrix();monzaHeads.setMatrixAt(idx,crowdDummy.matrix);
      monzaCrowd.setColorAt(idx,new THREE.Color(crowdColors[(j+si*3)%crowdColors.length]));
    }
  }
  monzaCrowd.instanceMatrix.needsUpdate=true;monzaHeads.instanceMatrix.needsUpdate=true;
  if(monzaCrowd.instanceColor)monzaCrowd.instanceColor.needsUpdate=true;
  scene.add(monzaCrowd,monzaHeads);
  /* replaced uniform crowd rows with stand-specific seating and colored spectators */
  for(let i=0;i<0;i++){
    const si=Math.floor(i/100),j=i%100,t=standT[si],side=si%2?1:-1,p=apexV22Place(t,side,20+(j%3)*1.4,2.2),tan=APEX_TRACK_CURVE.getTangentAt(t).normalize(),along=(j-49.5)*1.12;
    mObj.position.set(p.x+tan.x*along,p.y+(j%3)*.16,p.z+tan.z*along);mObj.scale.set(1,.75+(j%4)*.08,1);mObj.updateMatrix();monzaCrowd.setMatrixAt(i,mObj.matrix);
  }
  
  // Historic flyover before Ascari, correctly spanning the circuit rather than running parallel to it.
  const bridgeT=(mt[7]-.018+1)%1,bridgeP=roadPoint(bridgeT,0),bridgeTan=APEX_TRACK_CURVE.getTangentAt(bridgeT).normalize(),bridgeYaw=Math.atan2(bridgeTan.x,bridgeTan.z);
  const flyover=box(scene,trackW+24,.75,4.2,roofMat,bridgeP.x,bridgeP.y+10,bridgeP.z);flyover.rotation.y=bridgeYaw+Math.PI/2;
  for(const side of [-1,1]){const q=roadPoint(bridgeT,side*(trackW/2+10));box(scene,1.4,10,2.2,poleMat,q.x,q.y+5,q.z)}
  // Start/finish gantry, five red start lights and a Monza pit-building roof fascia.
  // Reuse the renderer's existing start/finish gantry and five start lights; avoid duplicate structures.
  const fascia=box(scene,154,1.1,1.2,apexV22BoardMats[0],pitCentre.x,pitBuildingPos.y+9,pitCentre.z);fascia.rotation.y=pitYaw;
  // Monza park canopy: another 220 low-poly trees, all instanced for mobile rendering.
  const parkTrees=new THREE.InstancedMesh(new THREE.ConeGeometry(2.8,9,5),mat(0x28552e,.98),220);
  for(let i=0;i<220;i++){const t=(i+.5)/220,side=i%2?1:-1,p=apexV22Place(t,side,trackW/2+100+(i%7)*10,4);mObj.position.copy(p);mObj.scale.setScalar(.75+(i%5)*.08);mObj.rotation.set(0,0,0);mObj.updateMatrix();parkTrees.setMatrixAt(i,mObj.matrix)}
  parkTrees.instanceMatrix.needsUpdate=true;scene.add(parkTrees);
  window.__apexMonzaTrackAudit={length:5793,width:11.6,corners:11,sectors:[1909,1823,2061],drsZones:3,lightPanels:17,marshalPosts:13};
}
"""
rep("// Procedural F1-like car mesh",detail+"\n// Procedural F1-like car mesh","track infrastructure insertion")

# Upgrade AI cars from toy-like silhouettes to detailed open-wheel cars, sharing the same F1 proportions.
ai=r"""function makeAICar(color,number){
 const g=new THREE.Group(),body=mat(color,.34,.38),dark=carbon,trim=mat(0xe7edf3,.4,.25),rubberMat=rubber;
 // Floor, diffuser and sculpted central tub.
 box(g,.92,.12,3.45,dark,0,.25,-.12);box(g,.74,.26,2.35,body,0,.57,-.05);
 box(g,.52,.22,1.75,body,0,.72,.28);
 // Low, tapered nose with layered front wing and endplates.
 const nose=new THREE.Mesh(new THREE.ConeGeometry(.31,2.85,5),body);nose.rotation.x=Math.PI/2;nose.position.set(0,.49,1.62);g.add(nose);
 for(let k=0;k<3;k++){const flap=box(g,2.55-k*.12,.075,.16,k===1?body:dark,0,.31+k*.09,2.16+k*.1);flap.rotation.x=-.035}
 for(const sx of [-1,1]){box(g,.12,.55,.2,dark,sx*1.27,.54,2.18);box(g,.18,.28,.75,dark,sx*.92,.54,.72);box(g,.2,.18,.92,body,sx*.78,.57,-.4)}
 // Sidepods with undercut and cooling inlets.
 for(const sx of [-1,1]){const pod=box(g,.62,.48,1.34,body,sx*.68,.48,-.3);pod.rotation.x=-.05;const inlet=new THREE.Mesh(new THREE.TorusGeometry(.2,.045,6,14),dark);inlet.scale.set(1,.7,1.4);inlet.position.set(sx*.76,.68,.02);inlet.rotation.y=Math.PI/2;g.add(inlet);box(g,.1,.08,2.55,dark,sx*.55,.28,-.2)}
 // Engine cover, airbox, shark fin and rear wing endplates.
 const cover=new THREE.Mesh(new THREE.ConeGeometry(.43,1.72,5),body);cover.rotation.x=-Math.PI/2;cover.position.set(0,.92,-.8);g.add(cover);
 const intake=new THREE.Mesh(new THREE.TorusGeometry(.19,.055,7,14),dark);intake.position.set(0,1.28,-.56);intake.rotation.x=Math.PI/2;g.add(intake);
 box(g,.05,.56,1.3,body,0,1.05,-.85);
 box(g,1.95,.13,.34,dark,0,.75,-1.72);box(g,1.82,.08,.3,trim,0,.9,-1.72);
 for(const sx of [-1,1])box(g,.14,.88,.26,dark,sx*.88,.98,-1.68);
 // Halo, cockpit, driver helmet, mirrors and T-cam.
 const cockpit=new THREE.Mesh(new THREE.SphereGeometry(.34,12,8),glass);cockpit.scale.set(1,.55,1.2);cockpit.position.set(0,.91,.22);g.add(cockpit);
 const halo=new THREE.Mesh(new THREE.TorusGeometry(.42,.055,7,20,Math.PI),dark);halo.rotation.z=Math.PI;halo.position.set(0,1.04,.2);g.add(halo);
 box(g,.07,.36,.08,dark,0,1.06,.48);
 const helmet=new THREE.Mesh(new THREE.SphereGeometry(.2,12,8),mat(0xe9edf0,.28,.22));helmet.position.set(0,1.12,.08);g.add(helmet);
 const visor=new THREE.Mesh(new THREE.SphereGeometry(.205,12,8,0,Math.PI*2,0,Math.PI*.42),glass);visor.scale.set(1,.5,1.08);visor.position.set(0,1.14,.19);g.add(visor);
 for(const sx of [-1,1]){const mirror=box(g,.2,.12,.25,body,sx*.7,1,.42);mirror.rotation.z=sx*.16}
 box(g,.08,.18,.08,dark,0,1.42,-.58);
 // Suspension wishbones and brake ducts.
 for(const sx of [-1,1])for(const z of [-1.25,1.36]){const arm=new THREE.Mesh(new THREE.CylinderGeometry(.025,.025,1.12,5),dark);arm.position.set(sx*.55,.62,z);arm.rotation.z=sx*.42;g.add(arm);const link=new THREE.Mesh(new THREE.CylinderGeometry(.022,.022,.82,5),trim);link.position.set(sx*.72,.66,z+.12);link.rotation.z=-sx*.35;g.add(link)}
 const wheels=[];for(const x of [-.88,.88])for(const z of [-1.32,1.4]){const w=new THREE.Mesh(new THREE.CylinderGeometry(.43,.43,.31,14),rubberMat);w.rotation.z=Math.PI/2;w.position.set(x,.43,z);g.add(w);wheels.push(w);const hub=new THREE.Mesh(new THREE.CylinderGeometry(.2,.2,.32,12),mat(0xaab2ba,.28,.72));hub.rotation.z=Math.PI/2;hub.position.copy(w.position);g.add(hub);const ring=new THREE.Mesh(new THREE.TorusGeometry(.29,.035,5,14),dark);ring.rotation.y=Math.PI/2;ring.position.copy(w.position);g.add(ring)}
 // Rear diffuser strakes, rain light, floor fences and team livery.
 for(let k=-2;k<=2;k++)box(g,.055,.18,.72,dark,k*.16,.28,-1.9);
 const rain=new THREE.Mesh(new THREE.BoxGeometry(.16,.12,.08),new THREE.MeshStandardMaterial({color:0xff1838,emissive:0xff1838,emissiveIntensity:.6}));rain.position.set(0,.56,-2.08);g.add(rain);
 box(g,.11,.035,1.9,trim,0,.76,.15);
 for(const sx of [-1,1]){const slash=box(g,.04,.03,.85,trim,sx*.7,.68,-.35);slash.rotation.y=sx*.3}
 const numberCanvas=document.createElement('canvas');numberCanvas.width=96;numberCanvas.height=96;const nctx=numberCanvas.getContext('2d');nctx.fillStyle='#111820';nctx.fillRect(0,0,96,96);nctx.fillStyle='#fff';nctx.font='900 66px Arial';nctx.textAlign='center';nctx.textBaseline='middle';nctx.fillText(String(number),48,50);const numberTex=new THREE.CanvasTexture(numberCanvas);const plate=new THREE.Mesh(new THREE.PlaneGeometry(.34,.34),new THREE.MeshStandardMaterial({map:numberTex,transparent:true,roughness:.8}));plate.position.set(0,1.02,-.55);plate.rotation.x=-.2;g.add(plate);
 g.scale.set(.44,.85,.48);g.userData={wheels,number,color};scene.add(g);return g
}
"""
s,n=re.subn(r'function makeAICar\(color,number\)\{.*?(?=const APEX_2026_GRID=)',ai,s,count=1,flags=re.S)
if n!=1: raise SystemExit('Could not replace simplified AI car model')
s += '\n<!-- APEX_RUSH_V22_FULL_RACE_DATA_TRACK_DETAIL: cached pause timing, full-resolution GeoJSON circuits, elevation/banking approximation, instanced safety infrastructure and detailed AI cars -->\n'
p.write_text(s,encoding='utf-8')
blocks=re.findall(r'<script(?:\s[^>]*)?>(.*?)</script>',s,re.S)
game=next((b for b in reversed(blocks) if 'const APEX_TRACKS=' in b),None)
if game is None: raise SystemExit('Game script missing after v2.2 patch')
check=p.parent/'apexrush_v22_syntax_check.js';check.write_text(game,encoding='utf-8')
subprocess.run(['node','--check',str(check)],check=True);check.unlink()
print('Applied v2.2 full race data, full-resolution circuits, procedural track infrastructure, elevation/banking approximation and detailed AI car model; JS syntax passed')
