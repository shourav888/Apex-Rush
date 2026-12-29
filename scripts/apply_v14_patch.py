from pathlib import Path
if 'APEX_RUSH_V14_REAL_TRACK_SURFACES' not in s:
 old="""const APEX_TRACK_CURVE=new THREE.CatmullRomCurve3(APEX_TRACK.points.map(p=>new THREE.Vector3(p[0],0,p[1])),true,'centripetal',.5);
APEX_TRACK_CURVE.arcLengthDivisions=2400;APEX_TRACK_CURVE.updateArcLengths();"""
 new="""const APEX_TRACK_POLY_LENGTH=APEX_TRACK.points.reduce((sum,p,i)=>{const q=APEX_TRACK.points[(i+1)%APEX_TRACK.points.length];return sum+Math.hypot(q[0]-p[0],q[1]-p[1])},0);
const APEX_TRACK_SCALE=APEX_TRACK.length*.4/APEX_TRACK_POLY_LENGTH;
const APEX_TRACK_CURVE=new THREE.CatmullRomCurve3(APEX_TRACK.points.map(p=>new THREE.Vector3(p[0]*APEX_TRACK_SCALE,0,p[1]*APEX_TRACK_SCALE)),true,'centripetal',.5);
APEX_TRACK_CURVE.arcLengthDivisions=6000;APEX_TRACK_CURVE.updateArcLengths();"""
 if s.count(old)!=1: raise SystemExit('v1.4 curve scale insertion mismatch')
 s=s.replace(old,new,1)
 start=s.index('const R=78, trackW=15, N=480;')
 end=s.index('// Procedural F1-like car mesh',start)
 block=r'''const trackW=5.2,roadN=1200,kerbN=4200;
function roadPoint(t,offset=0){const tt=((t%1)+1)%1,p=APEX_TRACK_CURVE.getPointAt(tt),tan=APEX_TRACK_CURVE.getTangentAt(tt).normalize(),normal=new THREE.Vector3(tan.z,0,-tan.x);return p.addScaledVector(normal,offset)}
function box(parent,w,h,d,material,x,y,z){const m=new THREE.Mesh(new THREE.BoxGeometry(w,h,d),material);m.position.set(x,y,z);m.castShadow=false;m.receiveShadow=true;parent.add(m);return m}
function trackRibbon(inner,outer,y,material,segments=roadN){const v=[],uv=[],ix=[];for(let i=0;i<=segments;i++){const t=i/segments;for(const off of [inner,outer]){const p=roadPoint(t,off);v.push(p.x,y,p.z);uv.push(t*2,(off-inner)/Math.max(.001,outer-inner))}}for(let i=0;i<segments;i++){const k=i*2;ix.push(k,k+1,k+2,k+1,k+3,k+2)}const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(v,3));g.setAttribute('uv',new THREE.Float32BufferAttribute(uv,2));g.setIndex(ix);g.computeVertexNormals();const m=new THREE.Mesh(g,material);m.receiveShadow=true;scene.add(m)}
trackRibbon(-trackW/2,trackW/2,.018,asphalt);
trackRibbon(-trackW/2-.16,-trackW/2-.08,.026,white);trackRibbon(trackW/2+.08,trackW/2+.16,.026,white);
trackRibbon(-trackW/2-.65,-trackW/2-.18,.008,mat(0x858b8e));trackRibbon(trackW/2+.18,trackW/2+.65,.008,mat(0x858b8e));
function buildKerbs(side){const pos=[],col=[],idx=[],total=APEX_TRACK.length*.4,step=total/kerbN,half=step*.52,curbW=.28;for(let i=0;i<kerbN;i++){const t=(i+.5)/kerbN,ta=(t-1/kerbN+1)%1,tb=(t+1/kerbN)%1,a=APEX_TRACK_CURVE.getTangentAt(ta).normalize(),b=APEX_TRACK_CURVE.getTangentAt(tb).normalize(),turn=Math.acos(THREE.MathUtils.clamp(a.dot(b),-1,1));if(turn<.00115)continue;const p=APEX_TRACK_CURVE.getPointAt(t),tan=APEX_TRACK_CURVE.getTangentAt(t).normalize(),n=new THREE.Vector3(tan.z,0,-tan.x),c=p.addScaledVector(n,side*(trackW/2+curbW/2)),along=tan.clone().multiplyScalar(half),across=n.clone().multiplyScalar(curbW/2),v=[c.clone().sub(along).sub(across),c.clone().add(along).sub(across),c.clone().sub(along).add(across),c.clone().add(along).add(across)],base=pos.length/3;for(const q of v)pos.push(q.x,.065,q.z);const red=Math.floor(i*step/.48)%2===0,clr=red?[.86,.035,.055]:[.94,.93,.86];for(let k=0;k<4;k++)col.push(...clr);idx.push(base,base+1,base+2,base+1,base+3,base+2)}const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(pos,3));g.setAttribute('color',new THREE.Float32BufferAttribute(col,3));g.setIndex(idx);g.computeVertexNormals();scene.add(new THREE.Mesh(g,new THREE.MeshStandardMaterial({vertexColors:true,roughness:.86,side:THREE.DoubleSide})))}
buildKerbs(-1);buildKerbs(1);
function buildRunoff(side){const pos=[],idx=[];for(let i=0;i<kerbN;i++){const ta=i/kerbN,tb=(i+1)/kerbN,tm=(ta+tb)/2,ca=(tm-1/kerbN+1)%1,cb=(tm+1/kerbN)%1,a=APEX_TRACK_CURVE.getTangentAt(ca).normalize(),b=APEX_TRACK_CURVE.getTangentAt(cb).normalize();if(Math.acos(THREE.MathUtils.clamp(a.dot(b),-1,1))<.0018)continue;const p1=roadPoint(ta,side*(trackW/2+.7)),p2=roadPoint(tb,side*(trackW/2+.7)),q1=roadPoint(ta,side*(trackW/2+4.2)),q2=roadPoint(tb,side*(trackW/2+4.2)),base=pos.length/3;pos.push(p1.x,.012,p1.z,p2.x,.012,p2.z,q1.x,.012,q1.z,q2.x,.012,q2.z);idx.push(base,base+1,base+2,base+1,base+3,base+2)}if(!pos.length)return;const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(pos,3));g.setIndex(idx);g.computeVertexNormals();const m=new THREE.Mesh(g,mat(0xb7aa8e));m.material.side=THREE.DoubleSide;scene.add(m)}
buildRunoff(-1);buildRunoff(1);
const startP=roadPoint(0,0),startTan=APEX_TRACK_CURVE.getTangentAt(0).normalize(),startNormal=new THREE.Vector3(startTan.z,0,-startTan.x),startYaw=Math.atan2(startTan.x,startTan.z);
for(let i=0;i<20;i++){const q=startP.clone().addScaledVector(startNormal,-trackW/2+(i+.5)*trackW/20),sq=box(scene,trackW/20,.035,1.15,i%2?rubber:white,q.x,.075,q.z);sq.rotation.y=startYaw}
const standMat=mat(0x8795a5),roofMat=mat(0x303b4b,.4,.25),fenceMat=mat(0x596675,.8,.35),poleMat=mat(0x303b46,.5,.55);
for(const t of [.018,.032,.052]){const p=roadPoint(t,trackW/2+12),tan=APEX_TRACK_CURVE.getTangentAt(t).normalize(),g=new THREE.Group();g.position.set(p.x,0,p.z);g.rotation.y=Math.atan2(tan.x,tan.z);box(g,25,5,8,standMat,0,2.5,0);box(g,26,.55,9,roofMat,0,5.25,0);for(let j=0;j<8;j++)box(g,2.6,.35,.3,mat([0xe52a40,0xe8e8e8,0x1e4e91][j%3]),-9+j*2.5,3.5,4.1);scene.add(g)}
for(let i=0;i<72;i++){const t=i/72,p=roadPoint(t,trackW/2+5.2),tan=APEX_TRACK_CURVE.getTangentAt(t).normalize(),yaw=Math.atan2(tan.x,tan.z),post=box(scene,.13,2.2,.13,poleMat,p.x,1.1,p.z);post.rotation.y=yaw;if(i%3===0){const rail=box(scene,2.2,.08,.08,fenceMat,p.x,1.95,p.z);rail.rotation.y=yaw}}
for(let i=0;i<14;i++){const t=i/14,p=roadPoint(t,trackW/2+15),tan=APEX_TRACK_CURVE.getTangentAt(t).normalize(),yaw=Math.atan2(tan.x,tan.z),mast=box(scene,.22,8,.22,poleMat,p.x,4,p.z);mast.rotation.y=yaw;const lamp=new THREE.Mesh(new THREE.BoxGeometry(.8,.1,.35),new THREE.MeshStandardMaterial({color:0xfff1c9,emissive:0xffd78a,emissiveIntensity:.9}));lamp.position.set(p.x+tan.z*1.5,7.6,p.z-tan.x*1.5);scene.add(lamp)}
for(let i=0;i<3;i++){const t=(.94+i*.012)%1,p=roadPoint(t,trackW/2+1.4),tan=APEX_TRACK_CURVE.getTangentAt(t).normalize(),yaw=Math.atan2(tan.x,tan.z),board=box(scene,1.4,.8,.12,white,p.x,.8,p.z);board.rotation.y=yaw}
const pitLine=mat(0xf3f0e8),pitDark=mat(0x202a35),pitCentre=startP.clone().addScaledVector(startNormal,-(trackW/2+5.5)).addScaledVector(startTan,10),pitYaw=startYaw;
const pitRoad=box(scene,4.2,.025,48,asphalt,pitCentre.x,.045,pitCentre.z);pitRoad.rotation.y=pitYaw;
const pitBuildingPos=pitCentre.clone().addScaledVector(startTan,-32),pit=box(scene,9,3.2,34,mat(0xb9c3cc),pitBuildingPos.x,1.6,pitBuildingPos.z);pit.rotation.y=pitYaw;
const pitRoof=box(scene,9.5,.45,35,roofMat,pitBuildingPos.x,3.45,pitBuildingPos.z);pitRoof.rotation.y=pitYaw;
for(let i=0;i<10;i++){const q=pitCentre.clone().addScaledVector(startTan,-18+i*3.6),bay=box(scene,2.7,.16,1.1,mat([0xe5263d,0x1266cf,0xe7e9ed,0x12a66a,0xffa51e][i%5]),q.x,3.05,q.z);bay.rotation.y=pitYaw}
for(let i=0;i<10;i++){const q=pitCentre.clone().addScaledVector(startTan,-18+i*3.6),stripe=box(scene,.12,.03,4.2,pitLine,q.x,.07,q.z);stripe.rotation.y=pitYaw}
const gantryPos=startP.clone().addScaledVector(startTan,-3.5),gantry=box(scene,trackW+2,.42,.55,pitDark,gantryPos.x,6.5,gantryPos.z);gantry.rotation.y=pitYaw;
for(let i=0;i<5;i++){const q=startP.clone().addScaledVector(startNormal,-trackW/2+i*trackW/4);box(scene,.55,.5,.55,pitDark,q.x,6.1,q.z);const lamp=new THREE.Mesh(new THREE.SphereGeometry(.17,8,6),new THREE.MeshStandardMaterial({color:0x240b0b,emissive:0xff172b,emissiveIntensity:.35}));lamp.position.set(q.x,6.1,q.z);scene.add(lamp)}
'''
 s=s[:start]+block+s[end:]
 s=s.replace('new THREE.PlaneGeometry(900,900)','new THREE.PlaneGeometry(1500,1500)',1)
 s=s.replace('g.scale.setScalar(isPlayer?1.08:1);','g.scale.set(.44,.85,.48);',1)
 s=s.replace('g.userData={wheels,number,color};scene.add(g);return g;','g.userData={wheels,number,color};g.scale.set(.44,.85,.48);scene.add(g);return g;',1)
 s=s.replace('THREE.MathUtils.clamp((player.userData.lateral||0)+lateral,-5.7,5.7)','THREE.MathUtils.clamp((player.userData.lateral||0)+lateral,-2.0,2.0)',1)
 s=s.replace('(i%2?2.6:-2.6)','(i%2?1.25:-1.25)')
 s=s.replace('c.lane>0?-2.8:2.8','c.lane>0?-1.25:1.25')
 s=s.replace('playerProgress+=(speed/3800)*dt;','playerProgress+=(speed/APEX_TRACK.length)*dt;',1)
 s=s.replace('new THREE.Fog(0x91b5cc,130,430)','new THREE.Fog(0x91b5cc,180,720)',1)
 s += '\n<!-- APEX_RUSH_V14_REAL_TRACK_SURFACES: true-length scaling, corner kerbs, run-off and trackside details -->\n'
 p.write_text(s,encoding='utf-8')
 print('Applied Apex Rush v1.4 realistic circuit surfaces')