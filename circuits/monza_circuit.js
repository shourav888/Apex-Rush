// MOBILE SCALE: Monoposto-style mobile proportions, not real-world metres.
/* Apex Rush — Monza circuit module. Three.js r160+, browser/WebView.
 * Isolated module: register with existing APEX_TRACKS; does not replace other tracks.
 * Runtime-specific race/HUD hooks are exposed through optional car/track state fields.
 */
(function(root){
'use strict';
const ID='it-1922',LENGTH=5793,TAU=Math.PI*2;
let THREE=null,scene=null,textureSet=null,raceStartState=null,audioCtx=null,audioNodes=null;
const C={road:0x2a2d33,line:0x34383f,grass:0x3f7a3f,forest:0x2f5a2f,red:0xd81e2c,white:0xf2f2f2,yellow:0xf2d81e,black:0x1a1a1a,gravel:0xc8b48a,wall:0xc2c6cc,armco:0x9a9a9a,bank:0x8a7a5a,villa:0xe8d8a0,pit:0xe8e8e8};
const clamp=(v,a,b)=>Math.max(a,Math.min(b,v)),fract=v=>((v%1)+1)%1;
const V=(x,y,z)=>new THREE.Vector3(x,y,z);
// Source centreline: SergioSediq/f1-circuits GeoJSON (MIT), resampled for smooth Three.js geometry.
const controls=[
[-25.1854,-29.8417],
[-21.961,8.0709],
[-20.4966,23.9653],
[-20.3385,24.614],
[-19.8847,24.9876],
[-19.321,25.076],
[-18.6266,24.9876],
[-17.9735,24.9384],
[-17.3685,24.9876],
[-16.956,25.3119],
[-16.6328,25.7739],
[-16.5503,26.1868],
[-16.5503,26.6488],
[-18.8329,35.3184],
[-19.156,37.6775],
[-19.2797,39.8105],
[-19.1147,42.1303],
[-18.2622,53.4343],
[-17.9322,55.2823],
[-17.5266,57.0024],
[-16.9147,58.8504],
[-16.1035,60.8458],
[-15.1684,62.792],
[-13.7866,64.9742],
[-12.3634,66.773],
[-10.4453,68.8176],
[-8.369,70.6262],
[-6.0521,72.2874],
[-3.5702,73.7225],
[-0.7652,75.1183],
[2.0467,76.0914],
[5.1405,76.9663],
[8.6399,77.5757],
[12.2218,77.9001],
[26.1781,79.0993],
[43.2695,80.1215],
[44.287,80.21],
[44.8164,80.4951],
[45.2633,80.9571],
[45.827,82.9525],
[46.0745,83.5029],
[46.4802,83.8764],
[47.1745,84.1025],
[49.4914,84.5252],
[52.0146,85.0756],
[55.5965,86.2355],
[71.5879,91.6123],
[72.9697,91.9367],
[74.276,91.9367],
[75.5341,91.7008],
[76.4279,91.3371],
[77.2873,90.8259],
[78.0985,90.2656],
[79.116,89.1549],
[79.6867,88.2801],
[80.0923,87.2087],
[80.2986,86.0094],
[80.9861,78.4112],
[82.2923,65.4362],
[82.2511,64.2763],
[82.0448,63.5293],
[81.7217,62.8805],
[81.1923,62.4185],
[80.216,61.7698],
[69.7591,56.1178],
[61.2547,51.3504],
[55.9609,48.4311],
[53.3965,46.9468],
[50.5089,44.9121],
[48.4327,43.3295],
[46.6452,41.7568],
[37.3638,33.785],
[30.7775,27.8086],
[16.8556,15.5807],
[8.4749,8.2085],
[7.3336,7.0486],
[6.8867,6.3114],
[6.8042,5.5742],
[6.8042,4.6895],
[7.093,2.7433],
[7.1755,1.6817],
[7.1755,0.1483],
[7.0517,-0.6872],
[6.7217,-1.7488],
[6.2336,-2.9972],
[5.4223,-4.2554],
[4.3223,-5.5529],
[3.0642,-6.6145],
[2.0467,-7.4008],
[1.5173,-8.0103],
[1.1117,-8.8359],
[0.7404,-10.3693],
[-0.1121,-17.368],
[-1.0058,-24.8286],
[-7.9221,-91.7286],
[-8.2109,-94.1368],
[-8.4928,-95.2574],
[-9.0634,-96.4075],
[-9.8403,-97.3413],
[-10.734,-98.1768],
[-11.9922,-99.0025],
[-13.3741,-99.5136],
[-14.9622,-99.7987],
[-16.3097,-99.7004],
[-17.5678,-99.4251],
[-19.0322,-98.8648],
[-20.4554,-98.2161],
[-21.5141,-97.4789],
[-22.7791,-96.5057],
[-24.2023,-94.9723],
[-25.1785,-93.5864],
[-26.031,-92.1021],
[-26.7667,-90.3426],
[-27.4542,-88.3964],
[-27.9835,-86.401],
[-28.231,-84.6906],
[-28.5129,-82.0956],
[-28.5542,-79.5006],
[-28.5954,-77.0432],
[-28.7192,-72.1776],
[-28.8017,-67.9116],
[-28.7192,-63.2818],
[-28.1898,-57.217],
[-26.196,-38.0297],
[-25.1854,-29.8417]
];
function cat(a,b,c,d,t){return .5*(2*b+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t*t*t)}
function makeCentreline(){const p=[];for(let i=0;i<controls.length-1;i++){const a=controls[Math.max(0,i-1)],b=controls[i],c=controls[i+1],d=controls[Math.min(controls.length-1,i+2)];for(let j=0;j<12;j++){let t=j/12;p.push({x:cat(a[0],b[0],c[0],d[0],t),z:cat(a[1],b[1],c[1],d[1],t)})}}p.push({...p[0]});let arc=[0];for(let i=1;i<p.length;i++)arc[i]=arc[i-1]+Math.hypot(p[i].x-p[i-1].x,p[i].z-p[i-1].z);const scale=LENGTH/arc[arc.length-1];for(const q of p){q.x*=scale;q.z*=scale}return p}
const raw=makeCentreline();
function arcTable(p){const a=new Float64Array(p.length);for(let i=1;i<p.length;i++)a[i]=a[i-1]+Math.hypot(p[i].x-p[i-1].x,p[i].z-p[i-1].z);return a}
function elev(s){const q=s/LENGTH*TAU;return .35*Math.sin(q-.4)+.18*Math.sin(2*q+.8)}
let pts=raw.map(p=>({...p,y:0})),arc=arcTable(pts),n=pts.length-1;
for(let i=0;i<pts.length;i++)pts[i].y=elev(arc[i]);
function curvature(){const a=new Float32Array(n);for(let i=0;i<n;i++){const p=pts[(i+n-1)%n],q=pts[i],r=pts[(i+1)%n],ux=q.x-p.x,uz=q.z-p.z,vx=r.x-q.x,vz=r.z-q.z,ds=(Math.hypot(ux,uz)+Math.hypot(vx,vz))/2;a[i]=Math.atan2(ux*vz-uz*vx,ux*vx+uz*vz)/Math.max(.01,ds)}return a}
let K=curvature();
function indexAt(t){const target=fract(t)*LENGTH;let lo=0,hi=n;while(lo<hi){const mid=(lo+hi)>>1;if(arc[mid]<target)lo=mid+1;else hi=mid}return Math.max(0,Math.min(n-1,lo-1))}
const cornerDefs=[['T1',.018,75],['T2',-.012,130],['T3',.004,290],['T4',.018,85],['T5',-.009,120],['T6',.011,180],['T7',.011,170],['T8',.022,95],['T9',-.009,130],['T10',.008,140],['T11',.007,250]];
// Curvature/speed envelopes are assigned around the documented turn sequence.
function detectTurnFractions(){const candidates=[];for(let i=1;i<n-1;i++){const k=Math.abs(K[i]);if(k>Math.abs(K[i-1])&&k>=Math.abs(K[i+1])&&k>.0004)candidates.push({t:arc[i]/LENGTH,s:arc[i],k})}candidates.sort((a,b)=>b.k-a.k);const picked=[];for(const q of candidates){if(picked.every(p=>Math.min(Math.abs(p.s-q.s),LENGTH-Math.abs(p.s-q.s))>65)){picked.push(q);if(picked.length===11)break}}return picked.sort((a,b)=>a.t-b.t).map(q=>q.t)}
let turnS=detectTurnFractions();
// Re-anchor progress at the official start/finish position: the Monza start straight is 1,194.4 m to T1.
const MONZA_SF_SHIFT=fract(turnS[0]-1194.4/LENGTH),shiftDistance=MONZA_SF_SHIFT*LENGTH;
let shiftIndex=0;while(shiftIndex<n-1&&arc[shiftIndex+1]<shiftDistance)shiftIndex++;
const shiftSpan=arc[shiftIndex+1]-arc[shiftIndex],shiftU=shiftSpan>0?(shiftDistance-arc[shiftIndex])/shiftSpan:0;
const startPoint={x:pts[shiftIndex].x+(pts[shiftIndex+1].x-pts[shiftIndex].x)*shiftU,y:pts[shiftIndex].y+(pts[shiftIndex+1].y-pts[shiftIndex].y)*shiftU,z:pts[shiftIndex].z+(pts[shiftIndex+1].z-pts[shiftIndex].z)*shiftU};
const rotated=[startPoint,...pts.slice(shiftIndex+1,n),...pts.slice(0,shiftIndex+1),{...startPoint}];
pts=rotated;arc=arcTable(pts);n=pts.length-1;K=curvature();turnS=detectTurnFractions();
function exportTrackPoints(count=240){const out=[];for(let i=0;i<count;i++){const target=i/count*LENGTH;let lo=0,hi=n;while(lo<hi){const mid=(lo+hi)>>1;if(arc[mid]<target)lo=mid+1;else hi=mid}const j=Math.max(0,Math.min(n-1,lo-1)),span=arc[j+1]-arc[j],u=span>0?(target-arc[j])/span:0;out.push([pts[j].x+(pts[j+1].x-pts[j].x)*u,pts[j].z+(pts[j+1].z-pts[j].z)*u])}return out}
function speedAt(t){const i=indexAt(t),k=Math.abs(K[i]);return clamp(Math.sqrt(8.5/Math.max(.00008,k))*3.6,85,360)}
const speed=new Float32Array(n),grip=new Float32Array(n),raceLine=new Float32Array(n*2);
for(let i=0;i<n;i++){const t=arc[i]/LENGTH,p=pts[i],q=pts[(i+1)%n],dx=q.x-p.x,dz=q.z-p.z,l=Math.hypot(dx,dz)||1,nx=dz/l,nz=-dx/l;speed[i]=speedAt(t);grip[i]=.95;let off=0;for(let j=0;j<turnS.length;j++){let d=Math.abs(t-turnS[j]);d=Math.min(d,1-d);if(d<.035)off+=(K[i]>=0?1:-1)*1.4*(1-d/.035)}raceLine[2*i]=p.x+nx*off;raceLine[2*i+1]=p.z+nz*off}
const track={id:ID,name:'Autodromo Nazionale Monza',location:'Monza, Italy',length:LENGTH,corners:11,direction:'clockwise',type:'permanent circuit',firstF1Race:1950,lapRecord:'1:21.046',lapRecordHolder:'Rubens Barrichello (2004)',points:exportTrackPoints(240),_pts:pts,_meshPts:pts,_arc:arc,_elev:Float32Array.from(pts,p=>p.y),_racingLine:raceLine,_sfPoint:0,_sfHeading:Math.atan2(pts[1].x-pts[0].x,pts[1].z-pts[0].z),_curvature:K,_speedTarget:speed,_drsPoints:[.42,.94],_drsDetection:[.385,.80],_brakingMarkers:[{t:.035,distance:260,corner:'T1'},{t:.205,distance:140,corner:'T4'},{t:.53,distance:190,corner:'T8'},{t:.80,distance:70,corner:'T11'}],_grip:grip,_bankingMesh:null,_pitLane:{width:15,length:150,speedLimit:80,entry:.80,exit:.035},_isSlipstreamTrack:true,_maxSpeed:360,_sectorDistances:[1909,1823,2061],_sectors:[1909/LENGTH,(1909+1823)/LENGTH,1],_drsZones:[{id:'DRS1',detection:'100 m before T7',activation:'160 m after T7'},{id:'DRS2',detection:'Entry T8',activation:'130 m after T10'},{id:'DRS3',detection:'Entry T11',activation:'20 m after T11'}],_cornerMap:cornerDefs};
function register(arr){if(!Array.isArray(arr))throw Error('APEX_TRACKS must be an array');const i=arr.findIndex(x=>x&&x.id===ID);if(i<0)arr.push(track);else arr[i]=track;return track}
function init(T,s){THREE=T;scene=s||null;return api}
function material(color,opts={}){return new THREE.MeshStandardMaterial({color,roughness:opts.roughness??.92,metalness:opts.metalness??0,side:opts.side??THREE.FrontSide})}
function pushQuad(P,I,a,b,c,d){let k=P.length/3;[a,b,c,d].forEach(p=>P.push(p.x,p.y,p.z));I.push(k,k+1,k+2,k+2,k+1,k+3)}
function mesh(group,P,I,mat){if(!P.length)return null;let g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(P,3));g.setIndex(I);g.computeVertexNormals();let m=new THREE.Mesh(g,mat);group.add(m);return m}
function sample(t,offset=0){const target=fract(t)*LENGTH;let lo=0,hi=n;while(lo<hi){const mid=(lo+hi)>>1;if(arc[mid]<target)lo=mid+1;else hi=mid}const i=Math.max(0,Math.min(n-1,lo-1)),a=pts[i],b=pts[i+1],seg=arc[i+1]-arc[i],u=seg>0?(target-arc[i])/seg:0,dx=b.x-a.x,dz=b.z-a.z,l=Math.hypot(dx,dz)||1,nx=dz/l,nz=-dx/l;return V(a.x+dx*u+nx*offset,a.y+(b.y-a.y)*u,a.z+dz*u+nz*offset)}
function buildTrackMeshes(tr=track){if(!THREE)throw Error('Call ApexRushMonza.init(THREE, scene) first');const g=new THREE.Group();g.name='MonzaTrack';const P=[[],[],[],[],[],[],[]],I=[[],[],[],[],[],[],[]],w=5.8;
for(let i=0;i<n;i++){let a=pts[i],b=pts[i+1],dx=b.x-a.x,dz=b.z-a.z,l=Math.hypot(dx,dz)||1,nx=dz/l,nz=-dx/l,y=a.y+.02;const quad=(idx,lo,hi,yoff=0)=>pushQuad(P[idx],I[idx],V(a.x+nx*lo,y+yoff,a.z+nz*lo),V(a.x+nx*hi,y+yoff,a.z+nz*hi),V(b.x+nx*lo,b.y-a.y+y+yoff,a.z+nz*lo),V(b.x+nx*hi,b.y-a.y+y+yoff,a.z+nz*hi));quad(0,-w,w);quad(4,-w-6,w+6,-.04);const k=1.35;if(Math.floor(arc[i]/4)%2===0){quad(1,-w-k,-w,.07);quad(1,w,w+k,.07)}else{quad(5,-w-k,-w,.07);quad(5,w,w+k,.07)}
const runoff=Math.abs(K[i])>.0015?2:6;quad(runoff,-w-10,-w-k,-.06);quad(runoff,w+k,w+10,-.06);
const wall=(side)=>{let lo=side*(w+21),hi=side*(w+22.2);quad(3,Math.min(lo,hi),Math.max(lo,hi),.75)};wall(-1);wall(1);
}
mesh(g,P[0],I[0],material(C.road));mesh(g,P[1],I[1],material(C.red));mesh(g,P[2],I[2],material(C.gravel));mesh(g,P[3],I[3],material(C.armco));mesh(g,P[4],I[4],material(C.grass));mesh(g,P[5],I[5],material(C.white));mesh(g,P[6],I[6],material(C.grass));
const lineP=[],lineI=[];for(let i=0;i<n;i++){let a=pts[i],b=pts[i+1],dx=b.x-a.x,dz=b.z-a.z,l=Math.hypot(dx,dz)||1,nx=dz/l,nz=-dx/l;pushQuad(lineP,lineI,V(raceLine[i*2]+nx*2,a.y+.045,raceLine[i*2+1]+nz*2),V(raceLine[i*2]-nx*2,a.y+.045,raceLine[i*2+1]-nz*2),V(raceLine[((i+1)%n)*2]+nx*2,b.y+.045,raceLine[((i+1)%n)*2+1]+nz*2),V(raceLine[((i+1)%n)*2]-nx*2,b.y+.045,raceLine[((i+1)%n)*2+1]-nz*2))}
mesh(g,lineP,lineI,material(C.line));
// Start/finish stripe and staggered F1 grid boxes on the main straight.
const markP=[],markI=[];
function roadMark(t,offset,along,width,length){
 const p=sample(t,offset),a=sample(t-.0005),b=sample(t+.0005),dx=b.x-a.x,dz=b.z-a.z,l=Math.hypot(dx,dz)||1,tx=dx/l,tz=dz/l,nx=dz/l,nz=-dx/l;
 const cx=p.x+tx*along,cz=p.z+tz*along,y=p.y+.09;
 const A=V(cx+nx*width/2-tx*length/2,y,cz+nz*width/2-tz*length/2);
 const B=V(cx-nx*width/2-tx*length/2,y,cz-nz*width/2-tz*length/2);
 const Cc=V(cx+nx*width/2+tx*length/2,y,cz+nz*width/2+tz*length/2);
 const D=V(cx-nx*width/2+tx*length/2,y,cz-nz*width/2+tz*length/2);
 pushQuad(markP,markI,A,B,Cc,D);
}
roadMark(.002,0,0,12.5,1.3);
for(let row=0;row<10;row++){
 const t=fract(.992+row*.0042),offset=row%2===0?-2.1:2.1;
 roadMark(t,offset,0,2.0,4.8);
}
mesh(g,markP,markI,material(C.white));
return g}
function buildTrackTextures(){if(!THREE)throw Error('Initialize Three.js first');const make=(draw)=>{let c=document.createElement('canvas');c.width=c.height=256;let x=c.getContext('2d');draw(x);let t=new THREE.CanvasTexture(c);t.wrapS=t.wrapT=THREE.RepeatWrapping;t.colorSpace=THREE.SRGBColorSpace;return t};
const noise=(ctx,base,count,colors)=>{ctx.fillStyle=base;ctx.fillRect(0,0,256,256);for(let i=0;i<count;i++){ctx.fillStyle=colors[i%colors.length];ctx.fillRect(Math.random()*256,Math.random()*256,1+Math.random()*2,1+Math.random()*2)}};
const asphalt=make(x=>noise(x,'#2a2d33',900,['#292c32','#30333a','#25282e'])),rubber=make(x=>{noise(x,'#34383f',350,['#2e3238','#292d33']);let g=x.createLinearGradient(0,0,256,0);g.addColorStop(0,'rgba(0,0,0,0)');g.addColorStop(.5,'rgba(0,0,0,.25)');g.addColorStop(1,'rgba(0,0,0,0)');x.fillStyle=g;x.fillRect(0,0,256,256)}),kerb=make(x=>{for(let i=0;i<8;i++){x.fillStyle=i%2?'#f2f2f2':'#d81e2c';x.fillRect(i*32,0,32,256)}x.strokeStyle='#222';x.lineWidth=2;x.strokeRect(0,0,256,256)}),apex=make(x=>{for(let i=0;i<8;i++){x.fillStyle=i%2?'#1a1a1a':'#f2d81e';x.fillRect(i*32,0,32,256)}}),gravel=make(x=>{noise(x,'#c8b48a',500,['#b8a070','#d8c8a0','#a89060'])}),grass=make(x=>{noise(x,'#3f7a3f',700,['#356e36','#4b8548','#315f31'])}),wall=make(x=>{x.fillStyle='#c2c6cc';x.fillRect(0,0,256,256);x.strokeStyle='#a6abb1';for(let i=0;i<4;i++){x.beginPath();x.moveTo(i*64,0);x.lineTo(i*64,256);x.stroke()}}),sky=make(x=>{let g=x.createLinearGradient(0,0,0,256);g.addColorStop(0,'#6a90b8');g.addColorStop(1,'#9fb8cc');x.fillStyle=g;x.fillRect(0,0,256,256)});
textureSet={asphalt,rubber,kerb,apex,gravel,grass,wall,sky};return textureSet}
function tangentYaw(t){const a=sample(t-.0005),b=sample(t+.0005);return Math.atan2(b.x-a.x,b.z-a.z)}
function buildTrackLandmarks(tr=track){if(!THREE)throw Error('Initialize Three.js first');let g=new THREE.Group();g.name='MonzaLandmarks';const TREE_COUNT=320;const treeGeo=new THREE.ConeGeometry(3.2,10,5),trunkGeo=new THREE.CylinderGeometry(.5,.7,2.5,5),treeMat=material(C.forest),trunkMat=material(0x4a3520),trees=new THREE.InstancedMesh(treeGeo,treeMat,TREE_COUNT),trunks=new THREE.InstancedMesh(trunkGeo,trunkMat,TREE_COUNT),dummy=new THREE.Object3D();
for(let i=0;i<TREE_COUNT;i++){let t=fract(i/TREE_COUNT+.015),side=i%2?1:-1,p=sample(t,side*(90+(i%7)*13));dummy.position.set(p.x,p.y+5,p.z);dummy.scale.setScalar(.8+(i%5)*.08);dummy.updateMatrix();trees.setMatrixAt(i,dummy.matrix);dummy.position.y=p.y+1.2;dummy.scale.set(1,1,1);dummy.updateMatrix();trunks.setMatrixAt(i,dummy.matrix)}g.add(trees,trunks);
const box=new THREE.BoxGeometry(1,1,1);function building(x,z,sx,sy,sz,col){let m=new THREE.Mesh(box,material(col));m.position.set(x,sy/2,z);m.scale.set(sx,sy,sz);g.add(m);return m}
let p=sample(.01,-24);building(p.x,p.z,180,16,25,C.pit);building(p.x,p.z+20,170,1,30,0xffffff);
for(let j=0;j<8;j++){let q=sample([.018,.045,.16,.21,.39,.53,.8,.9][j],j%2?24:-24);building(q.x,q.z,62,7+(j%3)*2,10,0xd8dce2)}
// Historical oval banking landmark: segmented elevated concrete arc, deliberately low-poly.
const bankP=[],bankI=[];for(let i=0;i<70;i++){let t=.02+i/70*.34,a=sample(t,180),b=sample(t,190),c=sample(t+.005,180),d=sample(t+.005,190);a.y+=6;b.y+=6;c.y+=6;d.y+=6;pushQuad(bankP,bankI,a,b,c,d)}mesh(g,bankP,bankI,material(C.bank));
const villa=sample(.62,180);building(villa.x,villa.z,40,20,18,C.villa);
// Grandstands: low-poly tiered seating, roofs and support columns around the start/finish and key corners.
const seatMat=material(0x263b58),seatAlt=material(0xc7d0d8),roofMat=material(0x454b52),supportMat=material(0x707780);
function grandstand(t,side,rows=8,bays=24,span=125){
 const center=sample(t,side*34),yaw=tangentYaw(t);
 const seats=new THREE.InstancedMesh(new THREE.BoxGeometry(2.5,.65,1.15),seatMat,rows*bays);
 const supports=new THREE.InstancedMesh(new THREE.BoxGeometry(1.2,8,1.2),supportMat,Math.max(2,Math.floor(bays/4)));
 const obj=new THREE.Object3D();let k=0;
 for(let r=0;r<rows;r++)for(let b=0;b<bays;b++){
  const along=(b-(bays-1)/2)*(span/bays),back=r*2.15;
  obj.position.set(center.x+Math.cos(yaw)*along+Math.sin(yaw)*back,center.y+3+r*1.15,center.z-Math.sin(yaw)*along+Math.cos(yaw)*back);
  obj.rotation.y=yaw;obj.updateMatrix();seats.setMatrixAt(k++,obj.matrix);
 }
 for(let i=0;i<supports.count;i++){
  const along=(i-(supports.count-1)/2)*(span/Math.max(1,supports.count-1));
  obj.position.set(center.x+Math.cos(yaw)*along,center.y+4,center.z-Math.sin(yaw)*along);obj.rotation.y=yaw;obj.updateMatrix();supports.setMatrixAt(i,obj.matrix);
 }
 const roof=new THREE.Mesh(new THREE.BoxGeometry(span+8,1,rows*2.2+12),roofMat);
 roof.position.set(center.x,center.y+rows*1.15+8,center.z+rows*1.0);roof.rotation.y=yaw;g.add(seats,supports,roof);
}
grandstand(.005,-1,10,34,175);grandstand(.035,1,7,22,115);
grandstand(.205,-1,7,20,105);grandstand(.53,1,8,22,120);grandstand(.80,-1,6,18,95);
// Trackside sponsor/sector boards and braking-distance boards; deliberately generic, no unlicensed logos.
function trackBoard(t,side,label,color=0xf2f2f2){
 const p=sample(t,side*18),board=new THREE.Mesh(new THREE.BoxGeometry(15,3.2,.45),material(color));
 board.position.set(p.x,p.y+2.2,p.z);board.rotation.y=tangentYaw(t);g.add(board);
 const canvas=document.createElement('canvas');canvas.width=512;canvas.height=128;const ctx=canvas.getContext('2d');
 ctx.fillStyle='#161b22';ctx.fillRect(0,0,512,128);ctx.fillStyle='#ffffff';ctx.font='bold 64px Arial';ctx.textAlign='center';ctx.textBaseline='middle';ctx.fillText(label,256,64);
 const tex=new THREE.CanvasTexture(canvas);tex.colorSpace=THREE.SRGBColorSpace;
 const face=new THREE.Mesh(new THREE.PlaneGeometry(14.5,2.8),new THREE.MeshBasicMaterial({map:tex,side:THREE.DoubleSide}));
 face.position.set(p.x,p.y+2.2,p.z);face.rotation.y=board.rotation.y;g.add(face);
}
for(const t of [.01,.12,.205,.39,.53,.80,.94])trackBoard(t,t%0.2>.1?1:-1,'APEX RUSH');
for(const t of [.025,.195,.515,.785])trackBoard(t,-1,'150 m',0xffffff);
// Catch-fence posts: instanced to keep draw calls and mobile GPU cost low.
const postCount=440,postGeo=new THREE.BoxGeometry(.22,5.5,.22),postMat=material(0x59616a);
const posts=new THREE.InstancedMesh(postGeo,postMat,postCount),postObj=new THREE.Object3D();
for(let i=0;i<postCount;i++){
 const t=Math.floor(i/2)/(postCount/2),side=i%2?1:-1,p=sample(t,side*23);
 postObj.position.set(p.x,p.y+2.8,p.z);postObj.updateMatrix();posts.setMatrixAt(i,postObj.matrix);
}
g.add(posts);
// Continuous catch-fence mesh and three horizontal rails, built as batched geometry for mobile GPUs.
const netP=[],netI=[],railP=[],fenceSegments=postCount/2;
for(let sideIndex=0;sideIndex<2;sideIndex++){
 const side=sideIndex===0?-1:1;
 for(let i=0;i<fenceSegments;i++){
  const t0=i/fenceSegments,t1=(i+1)/fenceSegments;
  const a=sample(t0,side*23),b=sample(t1,side*23);
  const A=V(a.x,a.y+.5,a.z),B=V(a.x,a.y+5.5,a.z),C=V(b.x,b.y+.5,b.z),D=V(b.x,b.y+5.5,b.z);
  pushQuad(netP,netI,A,C,B,D);
  for(const h of [1.2,3.2,5.3]){railP.push(a.x,a.y+h,a.z,b.x,b.y+h,b.z)}
 }
}
const netGeo=new THREE.BufferGeometry();netGeo.setAttribute('position',new THREE.Float32BufferAttribute(netP,3));netGeo.setIndex(netI);netGeo.computeVertexNormals();
const net=new THREE.Mesh(netGeo,new THREE.MeshStandardMaterial({color:0x77838b,roughness:1,metalness:0,side:THREE.DoubleSide,transparent:true,opacity:.20,depthWrite:false}));g.add(net);
const railGeo=new THREE.BufferGeometry();railGeo.setAttribute('position',new THREE.Float32BufferAttribute(railP,3));
g.add(new THREE.LineSegments(railGeo,new THREE.LineBasicMaterial({color:0x89939a,transparent:true,opacity:.75})));
// Braking-distance boards at the four major chicanes; each set is kept low-poly and instanced-friendly.
function distanceBoard(t,side,metres){
 const p=sample(t,side*15),board=new THREE.Mesh(new THREE.BoxGeometry(4.4,2.2,.35),material(0xf4f4f4));
 board.position.set(p.x,p.y+1.35,p.z);board.rotation.y=tangentYaw(t);g.add(board);
 const canvas=document.createElement('canvas');canvas.width=256;canvas.height=128;const ctx=canvas.getContext('2d');
 ctx.fillStyle='#f4f4f4';ctx.fillRect(0,0,256,128);ctx.strokeStyle='#161616';ctx.lineWidth=9;ctx.strokeRect(5,5,246,118);
 ctx.fillStyle='#171717';ctx.font='bold 86px Arial';ctx.textAlign='center';ctx.textBaseline='middle';ctx.fillText(String(metres),128,67);
 const tex=new THREE.CanvasTexture(canvas);tex.colorSpace=THREE.SRGBColorSpace;
 const face=new THREE.Mesh(new THREE.PlaneGeometry(4.1,2.0),new THREE.MeshBasicMaterial({map:tex,side:THREE.DoubleSide}));
 face.position.set(p.x,p.y+1.35,p.z);face.rotation.y=board.rotation.y;g.add(face);
}
for(const base of [.035,.205,.53,.80])for(const d of [200,150,100,50]){
 const t=fract(base-d/LENGTH);distanceBoard(t,-1,d);
}
return g}
function buildTrackLighting(tr=track){if(!THREE)throw Error('Initialize Three.js first');let ambient=new THREE.HemisphereLight(0xcbd9e8,0x3a4a2f,.65),sun=new THREE.DirectionalLight(0xfff4e8,1.15),fill=new THREE.DirectionalLight(0xa8c0e0,.35);sun.position.set(-65,95,30);fill.position.set(40,60,-50);return {sun,ambient,fill}}
function makeProgressFinder(tr=track){let last=0,p=tr._meshPts,a=tr._arc,N=p.length-1;return (x,z)=>{let best=Infinity,idx=last,uBest=0;for(let pass=0;pass<2;pass++){let lo=pass===0?Math.max(0,last-50):0,hi=pass===0?Math.min(N,last+50):N;if(pass===1&&best<100)break;for(let i=lo;i<hi;i++){let A=p[i],B=p[i+1],dx=B.x-A.x,dz=B.z-A.z,l2=dx*dx+dz*dz||1,u=clamp(((x-A.x)*dx+(z-A.z)*dz)/l2,0,1),ex=x-A.x-u*dx,ez=z-A.z-u*dz,d=ex*ex+ez*ez;if(d<best){best=d;idx=i;uBest=u}}}last=idx;let A=p[idx],B=p[idx+1],dx=B.x-A.x,dz=B.z-A.z,l=Math.hypot(dx,dz)||1,cross=(dx*(z-A.z-uBest*dz)-dz*(x-A.x-uBest*dx))/l;return {t:fract((a[idx]+uBest*l)/LENGTH),lateral:-cross}}}
const progressFinderCache=new WeakMap();
function getProgressFinder(tr=track){let finder=progressFinderCache.get(tr);if(!finder){finder=makeProgressFinder(tr);progressFinderCache.set(tr,finder)}return finder}
function handleSlipstream(car,cars){let factor=1;for(const other of cars||[]){if(other===car)continue;let dx=(other.x??other.position?.x??0)-(car.x??car.position?.x??0),dz=(other.z??other.position?.z??0)-(car.z??car.position?.z??0),d=Math.hypot(dx,dz),v=car.speed??0;if(d<25&&d>1&&v>200){factor=.94;car.slipstreamTarget=other;break}}car.dragMultiplier=factor;return factor}
function updateTyreModel(car,tr=track,dt=1/60){let tyre=car.tyre|| (car.tyre={compound:'MEDIUM',wear:0,temp:90});let c={SOFT:[1,2],MEDIUM:[.92,1.5],HARD:[.85,1]}[tyre.compound]||[.92,1.5];tyre.wear=clamp((tyre.wear||0)+dt*.00036*1.3*c[1]*Math.max(.2,(car.speed||0)/180),0,100);tyre.temp=clamp((tyre.temp||90)+(Math.abs(car.lateralSlip||0)*.9-(tyre.temp-90)*.015)*dt,60,120);let wearGrip=1-.4*tyre.wear/100,tempGrip=tyre.temp<70?.8:tyre.temp>110?.85:1;tyre.grip=c[0]*wearGrip*tempGrip;return tyre}
function stepTrackPhysics(car,input={},dt=1/60,tr=track){let p=getProgressFinder(tr)(car.x??car.position?.x??0,car.z??car.position?.z??0),i=indexAt(p.t),g=p.lateral;car.trackGrip= Math.abs(g)>9?.15:Math.abs(g)>7.5?.4:tr._grip[i];let gripFactor=car.trackGrip*(car.tyre?.grip??1);let target=tr._speedTarget[i],v=car.speed||0,throttle=clamp(input.throttle??0,0,1),brake=clamp(input.brake??0,0,1);car.speed=clamp(v+(throttle*24-brake*42-(v>target?Math.min(18,(v-target)*.35):0))*gripFactor*dt,0,360);car.drsOpen=!!input.drs&&tr._drsPoints.some(t=>Math.abs(p.t-t)<.11);const pitEntry=tr._pitLane.entry,pitExit=tr._pitLane.exit;car.pitLaneActive=!!car.pitLaneRequested&&(p.t>=pitEntry||p.t<=pitExit);if(car.pitLaneActive&&car.speed>tr._pitLane.speedLimit)car.speed=tr._pitLane.speedLimit;car.grip=gripFactor;car.progress=p.t;return {progress:p.t,lateral:g,speed:car.speed,grip:gripFactor,drs:car.drsOpen}}
function stepTrackAI(car,player,cars,dt=1/60,tr=track){let prog=getProgressFinder(tr)(car.x??0,car.z??0),i=indexAt(prog.t),target=tr._speedTarget[i],difficulty=car.difficulty==='easy'?.85:car.difficulty==='hard'?1:.95;let slip=handleSlipstream(car,cars);let rubber=player&&Math.hypot((player.x??0)-(car.x??0),(player.z??0)-(car.z??0))<200?1.03:1;car.aiTargetSpeed=target*difficulty*rubber;car.aiThrottle=clamp((car.aiTargetSpeed-(car.speed||0))/35,0,1);car.aiBrake=clamp(((car.speed||0)-car.aiTargetSpeed)/35,0,1);car.aiLookAhead=20;car.aiSlipstream=slip;car.aiDefending=!!player&&Math.hypot((player.x??0)-(car.x??0),(player.z??0)-(car.z??0))<6;return {targetSpeed:car.aiTargetSpeed,throttle:car.aiThrottle,brake:car.aiBrake,progress:prog.t}}
function updateTrackHUD(tr,player,cars=[]){let d=player||{},vals={position:'P'+(d.position||1),speed:Math.round(d.speed||0),gear:d.gear??'N',lap:'LAP '+(d.lap||1)+'/'+(d.totalLaps||3),tyre:d.tyre?.compound||'MEDIUM',fuel:Math.round(d.fuel??110),weather:d.weather||'SUNNY',flag:d.flag||'GREEN',drs:d.drsOpen?'DRS':'ERS'};if(typeof document!=='undefined'){for(let [k,v] of Object.entries(vals)){let el=document.querySelector('[data-apex-'+k+']');if(el)el.textContent=String(v)}let speedEl=document.querySelector('[data-apex-speed]');if(speedEl)speedEl.textContent=vals.speed+' km/h'}return vals}
function buildTrackAudio(){if(typeof AudioContext==='undefined'&&typeof webkitAudioContext==='undefined')return null;const AC=root.AudioContext||root.webkitAudioContext;audioCtx=audioCtx||new AC();let master=audioCtx.createGain();master.gain.value=.18;master.connect(audioCtx.destination);let osc=audioCtx.createOscillator(),gain=audioCtx.createGain();osc.type='sawtooth';osc.frequency.value=90;gain.gain.value=.0001;osc.connect(gain);gain.connect(master);osc.start();audioNodes={master,osc,gain};return {context:audioCtx,setRPM:r=>{osc.frequency.setTargetAtTime(60+clamp(r,0,15000)/15000*180,audioCtx.currentTime,.05);gain.gain.setTargetAtTime(.04,audioCtx.currentTime,.08)},stop:()=>{gain.gain.setTargetAtTime(.0001,audioCtx.currentTime,.1)},beep:(f=700,d=.12)=>{let o=audioCtx.createOscillator(),g=audioCtx.createGain();o.frequency.value=f;g.gain.value=.08;o.connect(g);g.connect(master);o.start();o.stop(audioCtx.currentTime+d)}}}
function buildTrackCamera(tr,car){if(!THREE||!car)return null;let cam=car.camera||new THREE.PerspectiveCamera(62,1,.1,1800),p=car.position||V(car.x||0,0,car.z||0),yaw=car.yaw||0;let mode=car.cameraMode||'chase';if(mode==='cockpit'){cam.position.copy(p).add(V(Math.sin(yaw)*.5,1.2,Math.cos(yaw)*.5));cam.fov=70}else{cam.position.copy(p).add(V(-Math.sin(yaw)*10,3.5,-Math.cos(yaw)*10));cam.fov=mode==='tv'?50:62}cam.lookAt(p.x+Math.sin(yaw)*100,p.y+1,p.z+Math.cos(yaw)*100);cam.updateProjectionMatrix();return cam}
function checkTrackLimits(car,tr=track){let p=getProgressFinder(tr)(car.x??car.position?.x??0,car.z??car.position?.z??0),off=Math.abs(p.lateral)>8.5;car.offTrack=off;if(off){car.trackLimitViolations=(car.trackLimitViolations||0)+(!car._limitWasOff?1:0);car._limitWasOff=true;if(car.trackLimitViolations===3)car.penalty=(car.penalty||0)+1;else if(car.trackLimitViolations===4)car.penalty=(car.penalty||0)+5}else car._limitWasOff=false;return {offTrack:off,lateral:p.lateral,violations:car.trackLimitViolations||0,penalty:car.penalty||0}}
function handleRaceStart(tr=track){if(!raceStartState)raceStartState={phase:'ready',lights:0,started:false,formation:false,penalty:0};if(raceStartState.phase==='ready'){raceStartState.phase='lights';raceStartState.started=false;raceStartState.lights=0;let i=0;const tick=()=>{if(!raceStartState||raceStartState.phase!=='lights')return;if(i<5){raceStartState.lights=++i;if(audioNodes)buildTrackAudio()?.beep(500,.08);setTimeout(tick,500)}else setTimeout(()=>{if(raceStartState.phase==='lights'){raceStartState.phase='green';raceStartState.started=true;raceStartState.lights=0}},1000+Math.random()*2000)};tick()}return raceStartState}
function initScene(s){scene=s;if(scene){scene.fog=new THREE.Fog(0x8a98a6,200,900);scene.background=new THREE.Color(0x8a98a6)}return scene}
const api={id:ID,track,init,initScene,register,buildTrackMeshes,buildTrackLandmarks,buildTrackTextures,buildTrackLighting,makeProgressFinder,getProgressFinder,stepTrackPhysics,stepTrackAI,updateTrackHUD,buildTrackAudio,buildTrackCamera,checkTrackLimits,updateTyreModel,handleRaceStart,handleSlipstream,colors:C};

// APEX_MONZA_OVERHAUL_V26.1 — track-specific geometry, F1 references and low-draw-call details.
(function(){
  const cornerNames=[
    'Prima Variante — T1','Prima Variante — T2','Curva Biassono — T3',
    'Variante della Roggia — T4','Variante della Roggia — T5',
    'Lesmo 1 — T6','Lesmo 2 — T7',
    'Variante Ascari — T8','Variante Ascari — T9','Variante Ascari — T10',
    'Curva Alboreto — T11'
  ];
  const targetSpeeds=[78,92,292,116,120,180,160,205,190,212,180];
  track._turnFractions=turnS.slice();
  track._cornerDetails=cornerNames.map((name,i)=>({
    number:i+1,name:name,progress:turnS[i]??0,
    targetSpeedKmh:targetSpeeds[i],complex:[0,1].includes(i)?'Prima Variante':
      [3,4].includes(i)?'Roggia':[5,6].includes(i)?'Lesmo':
      [7,8,9].includes(i)?'Ascari':i===10?'Alboreto':'Biassono'
  }));
  track._cornerMap=cornerNames.map((name,i)=>[name,turnS[i]??0,targetSpeeds[i]]);
  track._trackWidth={min:10,max:12,visualWidth:11.6};
  track._startFinishStraightMeters=1194.4;
  track._startLineOffsetMeters=309;
  track._sectorDistances=[1909,1823,2061];
  track._sectors=[1909/LENGTH,3732/LENGTH,1];
  track._speedTrapBeforeT1Meters=190;
  track._intermediatePoints=[
    {id:'S1',beforeCorner:4,distanceMeters:230},
    {id:'S2',beforeCorner:8,distanceMeters:210}
  ];
  const c7=turnS[6]??.47,c8=turnS[7]??.55,c10=turnS[9]??.76,c11=turnS[10]??.86,c1=turnS[0]??.035;
  const pos=(t,m)=>fract(t+m/LENGTH);
  const drs=[
    {id:'DRS1',detection:pos(c7,-100),start:pos(c7,160),end:pos(c8,-55),detectionNote:'100 m before T7',activationNote:'160 m after T7'},
    {id:'DRS2',detection:c8,start:pos(c10,130),end:pos(c11,-55),detectionNote:'Entry T8',activationNote:'130 m after T10'},
    {id:'DRS3',detection:c11,start:pos(c11,20),end:pos(c1,-85),detectionNote:'Entry T11',activationNote:'20 m after T11'}
  ];
  track._drsZones=drs;
  track._drsDetection=drs.map(z=>z.detection);
  track._drsPoints=drs.map(z=>z.start);
  track._drsZoneCount=3;
  track._brakingMarkers=[
    {t:pos(c1,-200),distance:200,corner:'T1'},
    {t:pos(turnS[3]??.20,-150),distance:150,corner:'T4'},
    {t:pos(turnS[7]??.55,-150),distance:150,corner:'T8'},
    {t:pos(c11,-150),distance:150,corner:'T11'}
  ];
  track._marshalPosts=Array.from({length:13},(_,i)=>fract(i/13));
  track._fiaLightPanels=Array.from({length:17},(_,i)=>fract(i/17));
  track._drsDetectionLabels=['D1 — 100 m before T7','D2 — T8 entry','D3 — T11 entry'];
  track._pitLane={width:15,length:150,speedLimit:80,entry:fract(c11+.012),exit:fract(c1-.02)};
  // Curvature-derived speed is retained as the base envelope, with F1-style corner speed caps.
  for(let i=0;i<n;i++){
    const t=arc[i]/LENGTH;
    for(let j=0;j<turnS.length;j++){
      let d=Math.abs(t-turnS[j]);d=Math.min(d,1-d);
      const radius= j===2?0.010:j===5||j===6?0.0065:j>=7&&j<=9?0.0045:0.0032;
      if(d<radius){
        const blend=1-d/radius;
        const cap=targetSpeeds[j]+(speed[i]-targetSpeeds[j])*(1-blend*blend);
        speed[i]=Math.min(speed[i],cap);
      }
    }
    track._speedTarget[i]=speed[i];
  }
  const inZone=(t,z)=>z.start<=z.end?(t>=z.start&&t<=z.end):(t>=z.start||t<=z.end);
  const baseTrackMeshes=api.buildTrackMeshes;
  api.buildTrackMeshes=function(tr=track){
    const g=baseTrackMeshes(tr);
    const detail=new THREE.Group();detail.name='MonzaF1SurfaceDetails';
    const edgeP=[],edgeI=[],redP=[],redI=[],whiteP=[],whiteI=[],yellowP=[],yellowI=[],blackP=[],blackI=[],gravelP=[],gravelI=[];
    const addStrip=(P,I,t0,t1,side,inner,width)=>{
      const a=sample(t0,side*inner),b=sample(t0,side*(inner+width));
      const c=sample(t1,side*inner),d=sample(t1,side*(inner+width));
      pushQuad(P,I,a,b,c,d);
    };
    // Continuous painted edge lines, segmented kerbs and broad corner-specific gravel aprons.
    for(let i=0;i<n;i++){
      const t0=arc[i]/LENGTH,t1=arc[i+1]/LENGTH;
      for(const side of [-1,1])addStrip(edgeP,edgeI,t0,t1,side,5.55,.16);
    }
    for(let j=0;j<turnS.length;j++){
      const center=turnS[j],complex=[0,1,3,4,7,8,9,10].includes(j);
      for(const side of [-1,1]){
        for(let m=-24;m<24;m+=4){
          const t0=fract(center+(m/LENGTH)),t1=fract(center+((m+4)/LENGTH));
          const index=Math.floor((m+24)/4);
          addStrip(index%2?whiteP:redP,index%2?whiteI:redI,t0,t1,side,5.85,1.25);
        }
        if(complex){
          for(let m=-20;m<20;m+=4){
            const t0=fract(center+(m/LENGTH)),t1=fract(center+((m+4)/LENGTH));
            addStrip(gravelP,gravelI,t0,t1,side,7.2,20);
          }
        }
      }
    }
    // Yellow/black raised sausage kerbs at the three major chicane complexes.
    for(const j of [0,3,7]){
      const center=turnS[j],side=(K[indexAt(center)]>=0?-1:1);
      for(let m=-10;m<10;m+=2.5){
        const t0=fract(center+m/LENGTH),t1=fract(center+(m+2.5)/LENGTH);
        const idx=Math.floor((m+10)/2.5);
        addStrip(idx%2?blackP:yellowP,idx%2?blackI:yellowI,t0,t1,side,7.25,.8);
      }
    }
    mesh(detail,gravelP,gravelI,material(C.gravel));
    mesh(detail,edgeP,edgeI,material(0xf4f4f4));
    mesh(detail,redP,redI,material(C.red));
    mesh(detail,whiteP,whiteI,material(C.white));
    mesh(detail,yellowP,yellowI,material(C.yellow));
    mesh(detail,blackP,blackI,material(C.black));
    // Checkered control line and start-line timing stripe.
    const checkP=[],checkI=[],stripeP=[],stripeI=[];
    for(let col=0;col<12;col++){
      const side=-5.5+col*.92,t0=sample(.002,side),t1=sample(.002,side+.92);
      const a=sample(.002-.00013,side),b=sample(.002-.00013,side+.92);
      const c=sample(.002+.00013,side),d=sample(.002+.00013,side+.92);
      pushQuad(checkP,checkI,a,b,c,d);
    }
    const sa=sample(.002,-5.8),sb=sample(.002,5.8),sc=sample(.002+.00022,-5.8),sd=sample(.002+.00022,5.8);
    pushQuad(stripeP,stripeI,sa,sb,sc,sd);
    mesh(detail,checkP,checkI,material(0xffffff));
    mesh(detail,stripeP,stripeI,material(0xf2f2f2));
    // Trackside DRS markers at all three official activation references.
    for(const z of drs){
      const p=sample(z.start,18),board=new THREE.Mesh(new THREE.BoxGeometry(7,2.2,.45),material(0x00a86b));
      board.position.set(p.x,p.y+2.3,p.z);board.rotation.y=tangentYaw(z.start);detail.add(board);
    }
    // Start/finish gantry with five red start lamps; all components are low-poly.
    const start=sample(.002,0),yaw=tangentYaw(.002),beam=new THREE.Mesh(new THREE.BoxGeometry(19,.75,.8),material(0x252a30));
    beam.position.set(start.x,start.y+10,start.z);beam.rotation.y=yaw+Math.PI/2;detail.add(beam);
    const legs=new THREE.InstancedMesh(new THREE.BoxGeometry(.65,10,.65),material(0x343a40),2),obj=new THREE.Object3D();
    for(let i=0;i<2;i++){const p=sample(.002,i?8.8:-8.8);obj.position.set(p.x,p.y+5,p.z);obj.updateMatrix();legs.setMatrixAt(i,obj.matrix)}
    detail.add(legs);
    const lamps=new THREE.InstancedMesh(new THREE.SphereGeometry(.48,6,5),material(0xe32636),5);
    for(let i=0;i<5;i++){const lp=sample(.002,-3.2+i*1.6);obj.position.set(lp.x,start.y+10.9,lp.z);obj.rotation.set(0,0,0);obj.scale.set(1,1,1);obj.updateMatrix();lamps.setMatrixAt(i,obj.matrix)}
    detail.add(lamps);
    g.add(detail);
    return g;
  };
  const baseLandmarks=api.buildTrackLandmarks;
  api.buildTrackLandmarks=function(tr=track){
    const g=baseLandmarks(tr);
    const detail=new THREE.Group();detail.name='MonzaCircuitInfrastructure';
    const box=new THREE.BoxGeometry(1,1,1);
    const mat=(color)=>material(color);
    const instanced=(geo,ma,count)=>new THREE.InstancedMesh(geo,ma,count);
    const obj=new THREE.Object3D();
    // FIA light panels: 17 yellow panels and matching red number plates in two batched meshes.
    const panels=instanced(new THREE.BoxGeometry(1.8,2.4,.55),mat(0xf0d51b),17);
    const panelFaces=instanced(new THREE.BoxGeometry(1.2,.55,.12),mat(0xc51f2b),17);
    for(let i=0;i<17;i++){
      const t=track._fiaLightPanels[i],side=i%2?1:-1,p=sample(t,side*16);
      obj.position.set(p.x,p.y+2.5,p.z);obj.rotation.y=tangentYaw(t);obj.updateMatrix();panels.setMatrixAt(i,obj.matrix);
      obj.position.set(p.x,p.y+3.0,p.z);obj.updateMatrix();panelFaces.setMatrixAt(i,obj.matrix);
    }
    detail.add(panels,panelFaces);
    // Marshal posts, radio cabinets and low safety barriers around the full lap.
    const marshal=instanced(new THREE.BoxGeometry(.8,2.2,.8),mat(0xf2a900),13);
    const cabinets=instanced(new THREE.BoxGeometry(1.2,1.1,.8),mat(0x59636d),13);
    for(let i=0;i<13;i++){
      const t=track._marshalPosts[i],p=sample(t,(i%2?1:-1)*16);
      obj.position.set(p.x,p.y+1.1,p.z);obj.rotation.set(0,0,0);obj.scale.set(1,1,1);obj.updateMatrix();marshal.setMatrixAt(i,obj.matrix);
      obj.position.set(p.x+1.5,p.y+.55,p.z);obj.rotation.set(0,0,0);obj.scale.set(1,1,1);obj.updateMatrix();cabinets.setMatrixAt(i,obj.matrix);
    }
    detail.add(marshal,cabinets);
    // Monza pit building façade: garage shutters, upper glass band and pit-wall modules.
    const pit=sample(.005,-24);
    const garage=instanced(new THREE.BoxGeometry(10,4.2,.5),mat(0x737d86),12);
    const windows=instanced(new THREE.BoxGeometry(10,2.2,.35),mat(0x9db5c5),12);
    for(let i=0;i<12;i++){
      const x=pit.x-55+i*10;
      obj.position.set(x,2.6,pit.z+12.8);obj.updateMatrix();garage.setMatrixAt(i,obj.matrix);
      obj.position.set(x,7.0,pit.z+12.8);obj.updateMatrix();windows.setMatrixAt(i,obj.matrix);
    }
    detail.add(garage,windows);
    // 500 low-poly spectator silhouettes in one draw call, distributed around existing grandstands.
    const crowd=instanced(new THREE.BoxGeometry(.42,.8,.38),mat(0x9aa4ad),500);
    const standTs=[.005,.035,.205,.53,.80];
    for(let i=0;i<500;i++){
      const s=Math.floor(i/100),j=i%100,t=standTs[s],side=s%2?1:-1,p=sample(t,side*(35+(j%4)*2));
      const along=(j-49.5)*1.15;
      obj.position.set(p.x+Math.cos(tangentYaw(t))*along,p.y+3+(j%3)*.18,p.z-Math.sin(tangentYaw(t))*along);
      obj.rotation.set(0,0,0);obj.scale.set(1,.8+(j%4)*.08,1);obj.updateMatrix();crowd.setMatrixAt(i,obj.matrix);
    }
    detail.add(crowd);
    // Historic Monza flyover bridge on the run toward Variante Ascari.
    const bridgeT=fract((turnS[7]??.55)-.018),bp=sample(bridgeT,0),bridgeYaw=tangentYaw(bridgeT);
    const deck=new THREE.Mesh(new THREE.BoxGeometry(34,1.5,4.5),mat(0x777f86));
    deck.position.set(bp.x,bp.y+10,bp.z);deck.rotation.y=bridgeYaw+Math.PI/2;detail.add(deck);
    const bridgeSupports=instanced(new THREE.BoxGeometry(1.5,10,2),mat(0x626a72),2);
    for(let i=0;i<2;i++){const p=sample(bridgeT,i?15:-15);obj.position.set(p.x,p.y+5,p.z);obj.rotation.set(0,0,0);obj.scale.set(1,1,1);obj.updateMatrix();bridgeSupports.setMatrixAt(i,obj.matrix)}
    detail.add(bridgeSupports);
    // Dense Monza park canopy: extra trees use instancing, not hundreds of separate meshes.
    const treeCount=220,trees=instanced(new THREE.ConeGeometry(2.8,9,5),mat(0x28552e),treeCount);
    for(let i=0;i<treeCount;i++){
      const t=fract(i/treeCount+.031),side=i%2?1:-1,p=sample(t,side*(115+(i%9)*9));
      obj.position.set(p.x,p.y+4.5,p.z);obj.rotation.set(0,0,0);obj.scale.setScalar(.75+(i%5)*.09);obj.updateMatrix();trees.setMatrixAt(i,obj.matrix);
    }
    detail.add(trees);
    // Tyre stacks at high-risk run-off edges; 96 stacks are batched into one mesh.
    const tyres=instanced(new THREE.CylinderGeometry(.55,.55,.42,8),mat(0x202326),96);
    for(let i=0;i<96;i++){
      const j=Math.floor(i/24),k=i%24,t=turnS[[0,3,7,10][j]],side=k%2?1:-1,p=sample(t+(Math.floor(k/2)-5)*8/LENGTH,side*20);
      obj.position.set(p.x,p.y+.42,p.z);obj.rotation.set(Math.PI/2,0,tangentYaw(t));obj.scale.set(1,1,1);obj.updateMatrix();tyres.setMatrixAt(i,obj.matrix);
    }
    detail.add(tyres);
    // Marshal light beacons and sector markers remain simple and readable at phone resolution.
    const beacons=instanced(new THREE.BoxGeometry(.45,4,.45),mat(0xe0b51a),22);
    for(let i=0;i<22;i++){
      const t=fract(i/22),p=sample(t,(i%2?1:-1)*13);
      obj.position.set(p.x,p.y+2,p.z);obj.rotation.set(0,0,0);obj.scale.set(1,1,1);obj.updateMatrix();beacons.setMatrixAt(i,obj.matrix);
    }
    detail.add(beacons);
    g.add(detail);
    return g;
  };
  const basePhysics=api.stepTrackPhysics;
  api.stepTrackPhysics=function(car,input={},dt=1/60,tr=track){
    const state=basePhysics(car,input,dt,tr),t=state.progress;
    const zone=(tr._drsZones||[]).find(z=>inZone(t,z));
    car.drsZone=zone?zone.id:null;
    car.drsOpen=!!input.drs&&!!zone;
    state.drs=car.drsOpen;state.drsZone=car.drsZone;
    return state;
  };
})();

root.ApexRushMonza=api;if(typeof module!=='undefined'&&module.exports)module.exports=api;
})(typeof window!=='undefined'?window:globalThis);