/* Apex Rush — Albert Park Circuit drop-in module
 * Circuit data: existing SergioSediq/f1-circuits GeoJSON-derived centreline (MIT).
 * Units: metres; XZ plane; north = -Z; Y up.
 * Three.js r160-compatible; no external assets, no shadows, no post-processing.
 * Load after THREE is available. Call ApexRushAlbertPark.register(APEX_TRACKS),
 * then use buildTrackMeshes(track), buildTrackLandmarks(track), buildTrackLighting(track),
 * and makeProgressFinder(track) from the normal track lifecycle.
 */
(function(root){
'use strict';
const ID='au-1953', LENGTH=5278, WIDTH=12, KERB=1.2;
const RAW_POINTS=[[-13.235,-37.2873],[-21.1286,-29.4925],[-32.8176,-17.5692],[-33.4929,-16.8811],[-33.7801,-15.9375],[-33.7335,-15.5247],[-33.5394,-15.1413],[-33.1436,-14.178],[-32.4839,-13.0083],[-32.0725,-11.5142],[-31.8396,-9.6761],[-31.7931,-8.3294],[-32.2044,-5.7049],[-32.7167,-4.3681],[-33.5162,-2.9723],[-34.4553,-1.8518],[-36.5354,0.2223],[-39.0036,2.4831],[-42.4809,5.8448],[-46.7187,10.3664],[-48.4185,12.1849],[-52.9358,17.8565],[-55.1789,20.8545],[-57.4996,24.5013],[-61.9626,32.3158],[-63.0647,34.5078],[-63.7322,36.1493],[-63.6468,37.0635],[-63.2665,37.7122],[-62.3274,38.184],[-59.1761,38.7345],[-53.2152,39.9534],[-52.5244,40.2286],[-52.0898,40.5136],[-51.7948,40.9265],[-51.3602,42.2141],[-51.2748,43.5706],[-51.6784,55.2088],[-51.8181,59.4748],[-51.7172,59.8385],[-50.4521,61.313],[-49.2956,62.1878],[-40.4318,68.5868],[-38.4681,69.7172],[-29.3171,73.4525],[-25.8632,74.7008],[-22.7352,76.5881],[-20.3602,78.0331],[-19.2968,78.2198],[-18.4508,78.2296],[-17.6669,77.7677],[-16.6346,76.5488],[-15.385,75.4479],[-13.6774,74.2388],[-11.5042,73.423],[-8.6867,73.079],[-6.1409,72.961],[-3.9831,72.6366],[-1.577,71.8011],[0.5497,70.7887],[2.8937,69.0488],[4.4771,67.6334],[6.0527,65.579],[7.5274,63.0233],[8.3579,60.4185],[8.8779,58.4034],[9.1418,56.7127],[11.284,45.0057],[11.2995,43.5411],[11.0667,41.7816],[10.4923,39.9828],[9.8171,38.4494],[8.614,36.7391],[7.5041,35.3826],[6.2855,33.7312],[5.6724,32.532],[5.1368,31.1756],[4.7332,29.6323],[2.3038,16.7458],[2.1175,15.173],[2.0166,13.3054],[2.0166,11.5951],[2.1641,8.4889],[2.5211,6.0807],[3.1809,3.3186],[3.9958,0.645],[5.0514,-1.6552],[6.1536,-3.7882],[7.9853,-6.6584],[9.2117,-8.467],[11.6643,-11.0719],[19.7752,-18.2868],[21.0559,-19.2796],[22.259,-19.9381],[23.1438,-20.3608],[24.8591,-20.8818],[26.5046,-21.0194],[28.5071,-20.9407],[30.3156,-20.9309],[32.0697,-20.8621],[33.5599,-20.9113],[34.8328,-21.2258],[36.1057,-21.8451],[36.975,-22.3365],[38.5196,-23.7127],[47.4843,-31.3502],[50.8218,-34.1418],[52.4517,-36.0979],[53.6626,-37.5036],[54.982,-39.5972],[56.317,-42.7034],[57.652,-46.5959],[61.1913,-58.8435],[63.3103,-66.6285],[63.7139,-68.791],[63.939,-69.8821],[63.9623,-70.5505],[63.4034,-70.8454],[61.7424,-71.4843],[53.7635,-74.7084],[45.5439,-77.9817],[44.9074,-78.1586],[43.8829,-78.2667],[42.6333,-78.1783],[41.3448,-77.6475],[40.0409,-76.7726],[39.2725,-76.0649],[38.5351,-74.9148],[33.6608,-65.9208],[30.7114,-61.1436],[30.3156,-60.5047],[29.9042,-60.1312],[29.4928,-59.9739],[28.7865,-59.9444],[28.2898,-60.2295],[22.9963,-66.2255],[22.259,-66.9627],[21.4673,-67.4247],[20.4738,-67.8179],[19.589,-68.0243],[18.7973,-68.0145],[17.8504,-67.8277],[16.5386,-67.3657],[15.5684,-66.6777],[15.1881,-66.3041],[-13.235,-37.2873]];
const CORNERS=[
 ['T1','R',85],['T2','L',140],['T3','R',120],['T4','L',130],
 ['T5','R',125],['T6','L',180],['T7','R',140],['T8','L',135],
 ['T9','R',90],['T10','L',130],['T11','R',125],['T12','L',140],
 ['T13','R',80],['T14','L',160]
];
const COLORS={road:0x2a2d33,line:0x34383f,grass:0x4a7a3a,red:0xd81e2c,
 white:0xf2f2f2,wall:0xb8bcc2,lake:0x3a6b7a,skyline:0x5a6472,pit:0xe8e8e8};
let THREE_REF=null, SCENE=null;
const V=(x,y,z)=>new THREE_REF.Vector3(x,y,z);
const clamp=(v,a,b)=>Math.max(a,Math.min(b,v));
const fract=v=>((v%1)+1)%1;
function cumulative(points){const c=new Float64Array(points.length);for(let i=1;i<points.length;i++)c[i]=c[i-1]+Math.hypot(points[i].x-points[i-1].x,points[i].z-points[i-1].z);return c}
function catmull(a,b,c,d,t){return .5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t*t*t)}
function resample(raw,factor){const out=[];for(let i=0;i<raw.length-1;i++){const p0=raw[(i-1+raw.length-1)%(raw.length-1)],p1=raw[i],p2=raw[i+1],p3=raw[(i+2)%(raw.length-1)];for(let j=0;j<factor;j++){const t=j/factor;out.push({x:catmull(p0.x,p1.x,p2.x,p3.x,t),z:catmull(p0.z,p1.z,p2.z,p3.z,t)})}}out.push({...out[0]});return out}
function signedCurvature(points){const n=points.length-1,out=new Float32Array(n);for(let i=0;i<n;i++){const a=points[(i-1+n)%n],b=points[i],c=points[(i+1)%n],uX=b.x-a.x,uZ=b.z-a.z,vX=c.x-b.x,vZ=c.z-b.z,lu=Math.hypot(uX,uZ)||1,lv=Math.hypot(vX,vZ)||1,cross=uX*vZ-uZ*vX,dot=uX*vX+uZ*vZ,angle=Math.atan2(cross,dot),ds=(lu+lv)*.5;out[i]=angle/Math.max(.01,ds)}return out}
function cornerAnchors(track){const p=track._meshPts,c=track._curvature,n=c.length,L=track.length,step=L/n,candidates=[];for(let i=0;i<n;i++){const a=Math.abs(c[(i+n-1)%n]),b=Math.abs(c[i]),d=Math.abs(c[(i+1)%n]);if(b>=a&&b>d&&b>.00045)candidates.push({i,k:b,s:track._arc[i]})}
 candidates.sort((a,b)=>b.k-a.k);const picked=[];for(const q of candidates){if(picked.every(x=>Math.min(Math.abs(x.s-q.s),L-Math.abs(x.s-q.s))>170)){picked.push(q);if(picked.length===14)break}}picked.sort((a,b)=>a.s-b.s);
 if(picked.length!==14){picked.length=0;for(let j=0;j<14;j++){const s=L*(.035+j/14);let i=0;while(i<n-1&&track._arc[i]<s)i++;picked.push({i,s,k:Math.abs(c[i])})}}
 return picked.map((q,i)=>({...q,name:CORNERS[i][0],direction:CORNERS[i][1],speed:CORNERS[i][2]}))}
function elevationAt(s,L){const q=s/L* Math.PI*2;let y=.72*Math.sin(q-.85)+.28*Math.sin(2*q+.65);return y}
function createTrack(){const raw=RAW_POINTS.map(p=>({x:p[0],z:p[1]}));let rawLen=0;for(let i=1;i<raw.length;i++)rawLen+=Math.hypot(raw[i].x-raw[i-1].x,raw[i].z-raw[i-1].z);const scale=LENGTH/rawLen;
 const cx=raw.reduce((a,p)=>a+p.x,0)/raw.length,cz=raw.reduce((a,p)=>a+p.z,0)/raw.length;
 const points=RAW_POINTS.map(p=>[p[0],p[1]]);
 const _pts=raw.map(p=>({x:(p.x-cx)*scale,z:-(p.z-cz)*scale}));
 const _meshPts=resample(_pts,4),arc=cumulative(_meshPts),total=arc[arc.length-1],factor=LENGTH/total;
 for(let i=0;i<_meshPts.length;i++){_meshPts[i].x*=factor;_meshPts[i].z*=factor}
 const _arc=cumulative(_meshPts),_elev=new Float32Array(_meshPts.length);
 let emin=Infinity,emax=-Infinity;for(let i=0;i<_elev.length;i++){const y=elevationAt(_arc[i],LENGTH);_elev[i]=y;emin=Math.min(emin,y);emax=Math.max(emax,y)}
 const es=4/(emax-emin);for(let i=0;i<_elev.length;i++)_elev[i]=(_elev[i]-(emin+emax)/2)*es;
 for(let i=0;i<_meshPts.length;i++)_meshPts[i].y=_elev[i];
 const _curvature=signedCurvature(_meshPts),track={id:ID,name:'Albert Park Circuit',location:'Melbourne, Australia',length:LENGTH,altitude:10,corners:14,direction:'clockwise',type:'semi-permanent street circuit',firstF1Race:1996,lapRecord:'1:19.813',lapRecordHolder:'Charles Leclerc (2024)',points,_pts,_meshPts,_elev,_arc,_curvature,_racingLine:new Float32Array(_meshPts.length*2),_speedTarget:new Float32Array(_meshPts.length),_sfPoint:0,_sfHeading:0,_drsPoints:[],_brakingMarkers:[],_sectors:[0,0,0]};
 const anchors=cornerAnchors(track);track._cornerAnchors=anchors;
 // Smoothly interpolated target speeds, circular at the start/finish seam.
 for(let i=0;i<_meshPts.length-1;i++){const s=_arc[i];let prev=anchors[anchors.length-1],next=anchors[0],ps=prev.s-LENGTH,ns=next.s;for(let j=0;j<anchors.length;j++){if(anchors[j].s<=s){prev=anchors[j];ps=prev.s}if(anchors[j].s>s){next=anchors[j];ns=next.s;break}}if(s<anchors[0].s){prev=anchors[anchors.length-1];ps=prev.s-LENGTH}const ss=s<ps?s+LENGTH:s,u=clamp((ss-ps)/Math.max(1,ns-ps),0,1);track._speedTarget[i]=prev.speed+(next.speed-prev.speed)*u}
 for(let i=0;i<_meshPts.length-1;i++){const p=_meshPts[i],q=_meshPts[(i+_meshPts.length-1)%(_meshPts.length-1)],r=_meshPts[(i+1)%(_meshPts.length-1)],tx=r.x-q.x,tz=r.z-q.z,len=Math.hypot(tx,tz)||1,nx=tz/len,nz=-tx/len,inside=_curvature[i]>=0?1:-1,apex=anchors.reduce((best,a)=>Math.abs(a.i-i)<Math.abs(best.i-i)?a:best,anchors[0]),d=apex?Math.min(1,Math.abs(_arc[i]-apex.s)/85):1,offset=inside*(1.05*(1-d));track._racingLine[i*2]=p.x+nx*offset;track._racingLine[i*2+1]=p.z+nz*offset}
 track._racingLine.set(track._racingLine.slice(0,2),(_meshPts.length-1)*2);track._speedTarget[_meshPts.length-1]=track._speedTarget[0];
 const t1=anchors[0],t9=anchors[8],t12=anchors[11],t13=anchors[12],t14=anchors[13];
 track._drsPoints=[fract((t12.s+100)/LENGTH),fract((t14.s+100)/LENGTH)]; // T14 is the final corner; supplied "T16" label is not present in the 14-corner map.
 track._brakingMarkers=[(t1.s-100+LENGTH)%LENGTH/LENGTH,(t9.s-100+LENGTH)%LENGTH/LENGTH,(t13.s-100+LENGTH)%LENGTH/LENGTH];
 track._sectors=[0,t1.s?anchors[5].s/LENGTH:0,anchors[11].s/LENGTH,1];
 track._sfPoint=0;const h=_meshPts[1];track._sfHeading=Math.atan2(h.x-_meshPts[0].x,h.z-_meshPts[0].z);
 track._cornerSpeeds=CORNERS.map(c=>({name:c[0],direction:c[1],speed:c[2]}));
 return track}
const ALBERT_PARK=createTrack();
function register(tracks){if(!Array.isArray(tracks))throw new TypeError('APEX_TRACKS must be an array');const i=tracks.findIndex(t=>t.id===ID);if(i>=0)tracks[i]=ALBERT_PARK;else tracks.push(ALBERT_PARK);return ALBERT_PARK}
function mat(color,roughness=.9,metalness=0){return new THREE_REF.MeshStandardMaterial({color,roughness,metalness,vertexColors:false})}
function addMesh(group,positions,indices,material){const g=new THREE_REF.BufferGeometry();g.setAttribute('position',new THREE_REF.Float32BufferAttribute(positions,3));g.setIndex(indices);g.computeVertexNormals();const m=new THREE_REF.Mesh(g,material);m.frustumCulled=true;group.add(m);return m}
function pushQuad(P,I,a,b,c,d){const k=P.length/3;for(const p of [a,b,c,d])P.push(p.x,p.y,p.z);I.push(k,k+1,k+2,k+2,k+1,k+3)}
function sample(track,t,offset=0){const n=track._meshPts.length-1,q=fract(t)*n,i=Math.floor(q),u=q-i,a=track._meshPts[i],b=track._meshPts[i+1],tx=b.x-a.x,tz=b.z-a.z,l=Math.hypot(tx,tz)||1,nx=tz/l,nz=-tx/l,y=a.y+(b.y-a.y)*u;return V(a.x+tx*u+nx*offset,y,a.z+tz*u+nz*offset)}
function buildTrackMeshes(track){if(!THREE_REF)throw new Error('Call init(THREE, scene) first');const group=new THREE_REF.Group(),n=track._meshPts.length-1;
 const roadP=[],roadI=[],kerbP=[],kerbI=[],wallP=[],wallI=[],runP=[],runI=[],grassP=[],grassI=[];
 const roadMat=mat(COLORS.road,.92),kerbMat=new THREE_REF.MeshStandardMaterial({vertexColors:true,roughness:.82}),wallMat=mat(COLORS.wall,.78),runMat=mat(0x45494f,.96),grassMat=mat(COLORS.grass,1);
 const addRibbon=(P,I,inner,outer,y)=>{for(let i=0;i<n;i++){const a=track._meshPts[i],b=track._meshPts[i+1],dx=b.x-a.x,dz=b.z-a.z,l=Math.hypot(dx,dz)||1,nx=dz/l,nz=-dx/l;const v=(p,o)=>V(p.x+nx*o,p.y+y,p.z+nz*o);pushQuad(P,I,v(a,inner),v(b,inner),v(a,outer),v(b,outer))}};
 addRibbon(roadP,roadI,-WIDTH/2,WIDTH/2,.025);
 // Runoff: 8m asphalt at heavy-braking corners, 2.5m verge on straights and 4m elsewhere.
 for(let i=0;i<n;i++){const t=track._arc[i]/LENGTH,curv=Math.abs(track._curvature[i]),brake=track._cornerAnchors.some(a=>Math.abs(a.s-track._arc[i])<125&&['T1','T3','T9','T13'].includes(a.name)),outer=brake?WIDTH/2+8:WIDTH/2+(curv<.00035?2.5:4);for(const side of [-1,1]){const a=track._meshPts[i],b=track._meshPts[i+1],dx=b.x-a.x,dz=b.z-a.z,l=Math.hypot(dx,dz)||1,nx=dz/l*side,nz=-dx/l*side;const q=(p,o)=>V(p.x+nx*o,p.y-.005,p.z+nz*o);pushQuad(brake?runP:grassP,brake?runI:grassI,q(a,WIDTH/2),q(b,WIDTH/2),q(a,outer),q(b,outer))}}
 // Kerbs only at apex inside; red/white alternating 1.2m wide, 4cm high.
 const colors=[];for(let i=0;i<n;i++){const curv=track._curvature[i];if(Math.abs(curv)<.00042)continue;const side=curv>0?1:-1,a=track._meshPts[i],b=track._meshPts[i+1],dx=b.x-a.x,dz=b.z-a.z,l=Math.hypot(dx,dz)||1,nx=dz/l*side,nz=-dx/l*side;const start=track._arc[i],red=Math.floor(start/3.2)%2===0?0xd81e2c:0xf2f2f2;const base=kerbP.length/3;const p0=V(a.x+nx*6,a.y+.04,a.z+nz*6),p1=V(b.x+nx*6,b.y+.04,b.z+nz*6),p2=V(a.x+nx*7.2,a.y+.04,a.z+nz*7.2),p3=V(b.x+nx*7.2,b.y+.04,b.z+nz*7.2);pushQuad(kerbP,kerbI,p0,p1,p2,p3);const c=new THREE_REF.Color(red);for(let k=0;k<4;k++)colors.push(c.r,c.g,c.b)}
 // Barrier walls: straight offsets 12m beyond track edge; braking-zone offset 8m.
 for(let i=0;i<n;i++){const a=track._meshPts[i],b=track._meshPts[i+1],dx=b.x-a.x,dz=b.z-a.z,l=Math.hypot(dx,dz)||1,nx=dz/l,nz=-dx/l,brake=track._cornerAnchors.some(q=>Math.abs(q.s-track._arc[i])<130&&['T1','T3','T9','T13'].includes(q.name)),dist=WIDTH/2+(brake?8:12);for(const side of [-1,1]){const x=side*nx*dist,z=side*nz*dist,p0=V(a.x+x,a.y,a.z+z),p1=V(b.x+x,b.y,b.z+z),p2=V(a.x+x,a.y+1.15,a.z+z),p3=V(b.x+x,b.y+1.15,b.z+z);pushQuad(wallP,wallI,p0,p1,p2,p3)}}
 addMesh(group,roadP,roadI,roadMat);addMesh(group,runP,runI,runMat);addMesh(group,grassP,grassI,grassMat);
 const km=addMesh(group,kerbP,kerbI,kerbMat);if(kerbP.length){const attr=[];for(let i=0;i<kerbP.length/3;i++){const seg=Math.floor(i/4),c=Math.floor(track._arc[Math.min(n-1,seg)]/3.2)%2===0?new THREE_REF.Color(COLORS.red):new THREE_REF.Color(COLORS.white);attr.push(c.r,c.g,c.b)}km.geometry.setAttribute('color',new THREE_REF.Float32BufferAttribute(attr,3))}
 addMesh(group,wallP,wallI,wallMat);
 // Centreline racing line, one merged strip, darker worn rubber.
 const lineP=[],lineI=[];for(let i=0;i<n;i++){const x=track._racingLine[i*2],z=track._racingLine[i*2+1],nx=track._meshPts[i+1].z-track._meshPts[i].z,nz=-(track._meshPts[i+1].x-track._meshPts[i].x),l=Math.hypot(nx,nz)||1;pushQuad(lineP,lineI,V(x-nx/l*.42,.052,z-nz/l*.42),V(track._racingLine[(i+1)*2]-nx/l*.42,.052,track._racingLine[(i+1)*2+1]-nz/l*.42),V(x+nx/l*.42,.052,z+nz/l*.42),V(track._racingLine[(i+1)*2]+nx/l*.42,.052,track._racingLine[(i+1)*2+1]+nz/l*.42))}
 // Racing line, start/finish stripe and 20 staggered grid slots share one vertex-colour mesh.
 const markP=[],markI=[],sf=sample(track,0);const tangent=sample(track,.001).sub(sf).normalize(),normal=V(tangent.z,0,-tangent.x);pushQuad(markP,markI,sf.clone().addScaledVector(normal,-6),sf.clone().addScaledVector(normal,6),sf.clone().addScaledVector(normal,-6).addScaledVector(tangent,.5),sf.clone().addScaledVector(normal,6).addScaledVector(tangent,.5));
 for(let i=0;i<20;i++){const q=sample(track,fract(1-(i+1)*8/LENGTH),0),tan=sample(track,fract(1-(i+1)*8/LENGTH+.0002)).sub(q).normalize(),norm=V(tan.z,0,-tan.x),side=i%2?1:-1,c=q.addScaledVector(tan,-4).addScaledVector(norm,side*2.5);pushQuad(markP,markI,c.clone().addScaledVector(norm,-.85),c.clone().addScaledVector(norm,.85),c.clone().addScaledVector(norm,-.85).addScaledVector(tan,4),c.clone().addScaledVector(norm,.85).addScaledVector(tan,4))}
 const mergedP=lineP.concat(markP),offset=lineP.length/3,mergedI=lineI.concat(markI.map(i=>i+offset)),colour=[];for(let i=0;i<lineP.length/3;i++)colour.push(.205,.22,.247);for(let i=0;i<markP.length/3;i++)colour.push(1,1,1);const merged=addMesh(group,mergedP,mergedI,new THREE_REF.MeshStandardMaterial({vertexColors:true,roughness:.96}));merged.geometry.setAttribute('color',new THREE_REF.Float32BufferAttribute(colour,3));return group}
function makeInstanced(group,geometry,material,items){if(!items.length)return null;const m=new THREE_REF.InstancedMesh(geometry,material,items.length),o=new THREE_REF.Object3D();for(let i=0;i<items.length;i++){const q=items[i];o.position.copy(q.p);o.rotation.set(q.rx||0,q.ry||0,q.rz||0);o.scale.set(q.sx||1,q.sy||1,q.sz||1);o.updateMatrix();m.setMatrixAt(i,o.matrix);if(q.color&&m.setColorAt)m.setColorAt(i,new THREE_REF.Color(q.color))}m.instanceMatrix.needsUpdate=true;if(m.instanceColor)m.instanceColor.needsUpdate=true;group.add(m);return m}
function canvasTexture(draw){const c=document.createElement('canvas');c.width=256;c.height=128;const x=c.getContext('2d');draw(x,c.width,c.height);const t=new THREE_REF.CanvasTexture(c);t.colorSpace=THREE_REF.SRGBColorSpace;t.anisotropy=1;return t}
function buildTrackLandmarks(track){if(!THREE_REF)throw new Error('Call init(THREE, scene) first');const g=new THREE_REF.Group(),box=new THREE_REF.BoxGeometry(1,1,1),cyl=new THREE_REF.CylinderGeometry(.5,.5,1,6),cone=new THREE_REF.ConeGeometry(.5,1,7);
 const grey=mat(COLORS.skyline,.95),windowMat=new THREE_REF.MeshBasicMaterial({color:0xc6d4dc}),white=mat(COLORS.white),red=mat(COLORS.red),green=mat(COLORS.grass),water= new THREE_REF.MeshBasicMaterial({color:COLORS.lake});
 // Lake 600 x 400 m with CPU-generated, subtle two-sine ripple; no shader.
 const lakeGeo=new THREE_REF.PlaneGeometry(600,400,48,32),pos=lakeGeo.attributes.position;for(let i=0;i<pos.count;i++){const x=pos.getX(i),y=pos.getY(i);pos.setZ(i,.16*Math.sin(x*.018)+.09*Math.sin(y*.025+x*.009))}lakeGeo.computeVertexNormals();const lake=new THREE_REF.Mesh(lakeGeo,water);lake.rotation.x=-Math.PI/2;const centre=V(0,-.08,0);lake.position.set(centre.x,-.16,centre.z);g.add(lake);
 // Skyline: 14 buildings and emissive window strips, kept on the north-east horizon.
 const buildings=[],windows=[];for(let i=0;i<14;i++){const h=60+(i*37)%161,w=18+(i*7)%19,d=18+(i*11)%24,x=360+(i%5)*48,z=-410-Math.floor(i/5)*48;buildings.push({p:V(x,h/2,z),sx:w,sy:h,sz:d});for(let j=0;j<Math.min(9,Math.floor(h/18));j++)windows.push({p:V(x,h*.18+j*17,z+d/2+.15),sx:w*.72,sy:.65,sz:.12})}
 makeInstanced(g,box,grey,buildings);makeInstanced(g,box,windowMat,windows);
 // Pit building 180m long, ten garage bays, roof, pit wall and sponsor fascia.
 const pitP=sample(track,0,18),pitTan=sample(track,.003).sub(pitP).normalize(),pitYaw=Math.atan2(pitTan.x,pitTan.z),pit=new THREE_REF.Group();pit.position.copy(pitP);pit.rotation.y=pitYaw;
 const pitMain=new THREE_REF.Mesh(box,white);pitMain.scale.set(180,12,18);pitMain.position.set(0,6,0);pit.add(pitMain);
 const roof=new THREE_REF.Mesh(box,mat(COLORS.pit));roof.scale.set(184,.8,20);roof.position.set(0,12.4,0);pit.add(roof);
 const doors=new THREE_REF.InstancedMesh(box,mat(0x17212b),10),dummy=new THREE_REF.Object3D();for(let i=0;i<10;i++){dummy.position.set(-81+i*18,3,9.12);dummy.scale.set(12,5,.2);dummy.updateMatrix();doors.setMatrixAt(i,dummy.matrix)}doors.instanceMatrix.needsUpdate=true;pit.add(doors);
 const pitWall=new THREE_REF.Mesh(box,red);pitWall.scale.set(180,1.2,1);pitWall.position.set(0,1,-13);pit.add(pitWall);g.add(pit);
 // Six stepped grandstands near T1/T3/T9/T13 and the final two bends.
 const standT=[.025,.16,.47,.69,.86,.94],tiers=[];for(let j=0;j<6;j++){const p=sample(track,standT[j],j%2? -23:23),tan=sample(track,standT[j]+.001).sub(sample(track,standT[j]-.001)).normalize(),yaw=Math.atan2(tan.x,tan.z),base=new THREE_REF.Group();base.position.copy(p);base.rotation.y=yaw;for(let row=0;row<5;row++)tiers.push({p:V(p.x-Math.sin(yaw)*row*1.8,p.y+1+row*.8,p.z-Math.cos(yaw)*row*1.8),sx:30-row*2,sy:.65,sz:2.1,ry:yaw})}
 makeInstanced(g,box,mat(0x697b8d),tiers);
 const crowdTex=canvasTexture((x)=>{x.fillStyle='#455363';x.fillRect(0,0,256,128);for(let yy=5;yy<128;yy+=9)for(let xx=4;xx<256;xx+=8){x.fillStyle=['#d7dce2','#d9a441','#b84d54','#6fa2b6'][((xx+yy)>>2)%4];x.fillRect(xx,yy,3,3)}});
 const crowdMat=new THREE_REF.MeshBasicMaterial({map:crowdTex});const crowd=[];for(let i=0;i<6;i++){const p=sample(track,standT[i],i%2?-23:23);crowd.push({p:p.add(V(0,4.4,0)),sx:28,sy:1.1,sz:1.5,ry:0})}makeInstanced(g,new THREE_REF.PlaneGeometry(1,1),crowdMat,crowd);
 // 80 low-poly trees, three distance tiers; positions distributed around the park verge.
 const treesNear=[],treesMid=[],treesFar=[];let seed=1953;const rnd=()=>{seed=(seed*1664525+1013904223)>>>0;return seed/4294967296};
 for(let i=0;i<80;i++){const t=rnd(),side=rnd()<.5?-1:1,dist=25+rnd()*92,p=sample(track,t,side*dist);p.y-=.1;const h=5+rnd()*8,q={p,sx:1.4+rnd()*1.3,sy:h,sz:1.4+rnd()*1.3,ry:rnd()*Math.PI*2};(i%3===0?treesNear:i%3===1?treesMid:treesFar).push(q)}
 const trunk=mat(0x594c3c),leaf=mat(0x315d35),leaf2=mat(0x477b43);
 makeInstanced(g,cyl,trunk,treesNear.map(q=>({...q,sy:q.sy*.18})));
 makeInstanced(g,cone,leaf,treesNear.map(q=>({...q,p:q.p.clone().add(V(0,q.sy*.35,0)),sy:q.sy*.9})));
 makeInstanced(g,cyl,trunk,treesMid.map(q=>({...q,sx:q.sx*.65,sy:q.sy*.12,sz:q.sz*.65})));
 makeInstanced(g,cone,leaf2,treesMid.map(q=>({...q,sx:q.sx*.75,sz:q.sz*.75,sy:q.sy*.7,p:q.p.clone().add(V(0,q.sy*.32,0))})));
 makeInstanced(g,cone,leaf,treesFar.map(q=>({...q,sx:q.sx*.8,sz:q.sz*.8,sy:q.sy*.48,p:q.p.clone().add(V(0,q.sy*.22,0))})));
 // Sponsor boards, two messages, instanced by face material.
 const boardTex=canvasTexture((x)=>{x.fillStyle='#d81e2c';x.fillRect(0,0,256,128);x.fillStyle='#fff';x.font='bold 25px Arial';x.textAlign='center';x.fillText('APEX RUSH',128,48);x.font='bold 18px Arial';x.fillText('MELBOURNE GRAND PRIX',128,88)});
 const boardMat=new THREE_REF.MeshBasicMaterial({map:boardTex}),boards=[];for(let i=0;i<24;i++){const t=(i+.5)/24,p=sample(track,t, i%2?9:-9);p.y+=2.1;const tan=sample(track,t+.001).sub(sample(track,t-.001)).normalize();boards.push({p,sx:7,sy:1.5,sz:.18,ry:Math.atan2(tan.x,tan.z)})}makeInstanced(g,box,boardMat,boards);
 // Start/finish gantry with red LED strip and Melbourne plate.
 const sf=sample(track,0),tan=sample(track,.002).sub(sf).normalize(),yaw=Math.atan2(tan.x,tan.z),gantry=new THREE_REF.Group();gantry.position.copy(sf);gantry.rotation.y=yaw;
 const archMat=mat(0x111820),arch1=new THREE_REF.Mesh(box,archMat);arch1.scale.set(.65,8,.65);arch1.position.set(-7,4,0);gantry.add(arch1);const arch2=arch1.clone();arch2.position.x=7;gantry.add(arch2);const beam=new THREE_REF.Mesh(box,archMat);beam.scale.set(14,.7,.7);beam.position.set(0,8,0);gantry.add(beam);
 const led=new THREE_REF.Mesh(box,red);led.scale.set(13,.22,.8);led.position.set(0,7.5,.4);gantry.add(led);
 const plateTex=canvasTexture(x=>{x.fillStyle='#080d14';x.fillRect(0,0,256,128);x.fillStyle='#fff';x.font='bold 38px Arial';x.textAlign='center';x.fillText('MELBOURNE',128,78)});const plate=new THREE_REF.Mesh(new THREE_REF.PlaneGeometry(5,.9),new THREE_REF.MeshBasicMaterial({map:plateTex}));plate.position.set(0,6.2,.42);gantry.add(plate);g.add(gantry);
 // Marshal posts every 100m, InstancedMesh.
 const marshal=[];for(let s=0;s<LENGTH;s+=100){const p=sample(track,s/LENGTH,8.8);p.y+=.65;marshal.push({p,sx:.5,sy:1.3,sz:.5})}makeInstanced(g,box,white,marshal);
 // 100m/50m braking markers at T1/T9/T13, two merged batches.
 const markers=[];for(const a of [track._cornerAnchors[0],track._cornerAnchors[8],track._cornerAnchors[12]])for(const d of [100,50]){const p=sample(track,(a.s-d+LENGTH)/LENGTH,9);p.y+=1.1;markers.push({p,sx:1.5,sy:.9,sz:.16,ry:0})}makeInstanced(g,box,white,markers);
 const marker100=[],marker50=[];for(let i=0;i<markers.length;i++){const q=markers[i],item={p:q.p.clone().add(V(0,0,.095)),sx:1.1,sy:.5,sz:1,ry:q.ry||0};(i%2===0?marker100:marker50).push(item)}
 const markerTexture=(label)=>canvasTexture(x=>{x.fillStyle='#f5f5f5';x.fillRect(0,0,256,128);x.fillStyle='#111820';x.font='900 82px Arial';x.textAlign='center';x.textBaseline='middle';x.fillText(label,128,66)});
 makeInstanced(g,new THREE_REF.PlaneGeometry(1,1),new THREE_REF.MeshBasicMaterial({map:markerTexture('100')}),marker100);
 makeInstanced(g,new THREE_REF.PlaneGeometry(1,1),new THREE_REF.MeshBasicMaterial({map:markerTexture('50')}),marker50);
 return g}
function buildTrackLighting(track){if(!THREE_REF)throw new Error('Call init(THREE, scene) first');const ambient=new THREE_REF.HemisphereLight(0xcbd9e8,0x34412f,.62),directional=new THREE_REF.DirectionalLight(0xfff4e8,1.05);directional.position.set(-65,95,30);directional.castShadow=false;if(SCENE){SCENE.background=new THREE_REF.Color(0x91b5cc);SCENE.fog=new THREE_REF.Fog(0x8797a5,220,880)}return {ambient,directional}}
function makeProgressFinder(track){const pts=track._meshPts,arc=track._arc,n=pts.length-1;let last=0;return function(x,z){let best=Infinity,index=last;const search=(i)=>{const a=pts[i],b=pts[i+1],dx=b.x-a.x,dz=b.z-a.z,l2=dx*dx+dz*dz||1,u=clamp(((x-a.x)*dx+(z-a.z)*dz)/l2,0,1),px=a.x+u*dx,pz=a.z+u*dz,ex=x-px,ez=z-pz,d=ex*ex+ez*ez;if(d<best){best=d;index=i;const len=Math.sqrt(l2),cross=(dx*ez-dz*ex)/len;return {t:(arc[i]+u*len)/track.length,lateral:-cross}}};
 for(let k=-28;k<=28;k++){const i=(last+k+n)%n;search(i)}if(best>2500){for(let i=0;i<n;i++)search(i)}last=index;const a=pts[index],b=pts[index+1],dx=b.x-a.x,dz=b.z-a.z,l=Math.hypot(dx,dz)||1,u=clamp(((x-a.x)*dx+(z-a.z)*dz)/(l*l),0,1),cross=(dx*(z-(a.z+u*dz))-dz*(x-(a.x+u*dx)))/l;return {t:fract((arc[index]+u*l)/track.length),lateral:-cross}}}
function init(THREE,scene){THREE_REF=THREE;SCENE=scene||null;return ALBERT_PARK}
const api={id:ID,track:ALBERT_PARK,init,register,buildTrackMeshes,buildTrackLandmarks,buildTrackLighting,makeProgressFinder,cornerMap:CORNERS,colors:COLORS};
root.ApexRushAlbertPark=api;
if(typeof module!=='undefined'&&module.exports)module.exports=api;
})(typeof window!=='undefined'?window:globalThis);
