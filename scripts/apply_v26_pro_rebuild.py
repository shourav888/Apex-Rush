#!/usr/bin/env python3
"""Apex Rush v2.6: coherent circuit surface and instanced motorsport venue rebuild."""
from pathlib import Path
import re, subprocess

html = Path("app/src/main/assets/index.html")
if not html.is_file():
    raise SystemExit("Android WebView game index.html is missing")
source = html.read_text(encoding="utf-8")
marker = "APEX_RUSH_V26_PRO_CIRCUIT_REBUILD"
if marker in source:
    print("v2.6 pro circuit rebuild already applied")
    raise SystemExit(0)

blocks = list(re.finditer(r"<script(?:\s[^>]*)?>(.*?)</script>", source, re.S))
game = next((m for m in reversed(blocks) if "const APEX_TRACKS" in m.group(1)), None)
if game is None:
    raise SystemExit("Could not locate the main game script")

# The injected renderer uses the existing circuit spline and scene. It deliberately
# avoids a second independent track path: all road furniture is sampled from the
# same centreline so barriers, kerbs and venue assets remain registered to the road.
upgrade = r"""
/* APEX_RUSH_V26_PRO_CIRCUIT_REBUILD */
(()=> {
 'use strict';
 if (window.__apexV26Built) return;
 window.__apexV26Built = true;
 const curve = (typeof APEX_TRACK_CURVE !== 'undefined') ? APEX_TRACK_CURVE : null;
 if (!curve || typeof scene === 'undefined' || typeof THREE === 'undefined') {
   console.warn('[Apex v2.6] Circuit spline unavailable; visual rebuild skipped safely.');
   return;
 }
 const trackWidth = (typeof trackW !== 'undefined' ? trackW : 10.4);
 const samples = Math.max(420, Math.min(900, Math.floor(curve.getLength()*1.25)));
 const roadHalf = trackWidth * .5;
 const vec = new THREE.Vector3();
 const sideAt = (t) => {
   const tangent = curve.getTangentAt((t%1+1)%1).normalize();
   return new THREE.Vector3(tangent.z, 0, -tangent.x).normalize();
 };
 const pointAt = (t, lateral=0, lift=0) => {
   const p = curve.getPointAt((t%1+1)%1);
   const n = sideAt(t);
   p.addScaledVector(n,lateral);
   p.y += lift;
   return p;
 };
 const makeRibbon = (inner, outer, lift, material, segments=samples) => {
   const positions=[],uv=[],indices=[];
   for(let i=0;i<=segments;i++){
     const t=i/segments;
     for(const lateral of [inner,outer]){
       const p=pointAt(t,lateral,lift);
       positions.push(p.x,p.y,p.z);
       uv.push(t*curve.getLength()/8,(lateral-inner)/Math.max(.001,outer-inner));
     }
     if(i<segments){const a=i*2;indices.push(a,a+2,a+1,a+1,a+2,a+3);}
   }
   const geo=new THREE.BufferGeometry();
   geo.setAttribute('position',new THREE.Float32BufferAttribute(positions,3));
   geo.setAttribute('uv',new THREE.Float32BufferAttribute(uv,2));
   geo.setIndex(indices);geo.computeVertexNormals();
   const mesh=new THREE.Mesh(geo,material);mesh.frustumCulled=true;scene.add(mesh);return mesh;
 };
 const asphalt = new THREE.MeshStandardMaterial({color:0x252a30,roughness:.96,metalness:0});
 const runoff = new THREE.MeshStandardMaterial({color:0x777c80,roughness:1,metalness:0});
 const kerbRed = new THREE.MeshStandardMaterial({color:0xd51e32,roughness:.82});
 const kerbWhite = new THREE.MeshStandardMaterial({color:0xe7e8e8,roughness:.82});
 const wallMat = new THREE.MeshStandardMaterial({color:0x777f87,roughness:.9,metalness:.12});
 const fenceMat = new THREE.MeshStandardMaterial({color:0x34414c,roughness:.72,metalness:.35});
 const darkMat = new THREE.MeshStandardMaterial({color:0x111820,roughness:.7,metalness:.25});
 const grassMat = new THREE.MeshStandardMaterial({color:0x52764a,roughness:1});
 // Replace the flat visual impression with a smooth asphalt crown and broad, continuous verges.
 makeRibbon(-roadHalf,roadHalf,.028,asphalt,samples);
 makeRibbon(-roadHalf-2.4,-roadHalf-.12,.012,runoff,samples);
 makeRibbon(roadHalf+.12,roadHalf+2.4,.012,runoff,samples);
 // Continuous alternating kerb blocks are baked into one indexed ribbon per side.
 const makeKerb=(side)=>{
   const pos=[],idx=[],colors=[];
   const count=samples;
   for(let i=0;i<=count;i++){
     const t=i/count,base=pointAt(t,side*(roadHalf+.22),.065),normal=sideAt(t);
     const p0=base.clone().addScaledVector(normal,-.18),p1=base.clone().addScaledVector(normal,.18);
     pos.push(p0.x,p0.y,p0.z,p1.x,p1.y,p1.z);
     const stripe=(Math.floor(i/Math.max(1,Math.floor(count/80)))%2===0)?[.78,.035,.07]:[.92,.92,.9];
     colors.push(...stripe,...stripe);
     if(i<count){const a=i*2;idx.push(a,a+2,a+1,a+1,a+2,a+3);}
   }
   const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(pos,3));
   g.setAttribute('color',new THREE.Float32BufferAttribute(colors,3));g.setIndex(idx);g.computeVertexNormals();
   const m=new THREE.Mesh(g,new THREE.MeshStandardMaterial({vertexColors:true,roughness:.8,side:THREE.DoubleSide}));
   scene.add(m);
 };
 makeKerb(-1);makeKerb(1);
 // Continuous Armco safety rails: a swept wall surface, not disconnected cubes.
 const makeRail=(side,height,offset,thickness,material)=>{
   const pos=[],idx=[];
   for(let i=0;i<=samples;i++){
     const t=i/samples;
     for(const y of [0,height]){
       const p=pointAt(t,side*offset,y);
       pos.push(p.x,p.y,p.z);
     }
     if(i<samples){const a=i*2;idx.push(a,a+2,a+1,a+1,a+2,a+3);}
   }
   const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(pos,3));g.setIndex(idx);g.computeVertexNormals();
   const m=new THREE.Mesh(g,material);m.material.side=THREE.DoubleSide;scene.add(m);
   // Top rail strip gives a readable highlight without real-time shadows.
   makeRibbon(side*(offset-thickness),side*(offset+thickness),height,material,Math.min(samples,560));
 };
 makeRail(-1,1.05,roadHalf+4.1,.09,wallMat);
 makeRail(1,1.05,roadHalf+4.1,.09,wallMat);
 // Instanced fence uprights and rails keep the draw-call budget bounded.
 const postCount=Math.min(360,Math.floor(samples*.42));
 const postGeo=new THREE.BoxGeometry(.075,2.5,.075);
 for(const side of [-1,1]){
   const posts=new THREE.InstancedMesh(postGeo,fenceMat,postCount);
   const dummy=new THREE.Object3D();
   for(let i=0;i<postCount;i++){
     const t=(i+.5)/postCount,p=pointAt(t,side*(roadHalf+5.05),2.05);
     const tangent=curve.getTangentAt(t).normalize();
     dummy.position.copy(p);dummy.rotation.y=Math.atan2(tangent.x,tangent.z);
     dummy.updateMatrix();posts.setMatrixAt(i,dummy.matrix);
   }
   posts.instanceMatrix.needsUpdate=true;scene.add(posts);
   for(const y of [1.0,1.75,2.5]){
     const rail=makeRibbon(side*(roadHalf+4.98),side*(roadHalf+5.12),y,fenceMat,Math.min(samples,560));
   }
 }
 // Trackside boards use merged instancing; each has a restrained generic racing colour.
 const boardColors=[0xe10623,0x1466b3,0x00a078,0xf1f2f3,0xf4b000];
 const boardGeo=new THREE.BoxGeometry(3.6,.68,.12);
 for(let c=0;c<boardColors.length;c++){
   const material=new THREE.MeshStandardMaterial({color:boardColors[c],roughness:.65,metalness:.12});
   const count=18,boards=new THREE.InstancedMesh(boardGeo,material,count),dummy=new THREE.Object3D();
   for(let i=0;i<count;i++){
     const t=(i*boardColors.length+c)/(count*boardColors.length),side=(i%2===0)?-1:1;
     const p=pointAt(t,side*(roadHalf+2.85),1.25),tan=curve.getTangentAt(t).normalize();
     dummy.position.copy(p);dummy.rotation.y=Math.atan2(tan.x,tan.z);dummy.updateMatrix();boards.setMatrixAt(i,dummy.matrix);
   }
   boards.instanceMatrix.needsUpdate=true;scene.add(boards);
 }
 // Grandstand shells are tapered stepped geometry generated from track-facing tangent frames.
 const standMat=new THREE.MeshStandardMaterial({color:0x7c8996,roughness:.9});
 const seatMat=new THREE.MeshStandardMaterial({color:0xc5cbd1,roughness:.85});
 for(let i=0;i<6;i++){
   const t=(i+.5)/6,side=i%2?1:-1,p=pointAt(t,side*(roadHalf+17),0),tan=curve.getTangentAt(t).normalize();
   const yaw=Math.atan2(tan.x,tan.z),group=new THREE.Group();group.position.copy(p);group.rotation.y=yaw;
   for(let row=0;row<5;row++){
     const width=18-row*1.1;
     const tier=new THREE.Mesh(new THREE.BoxGeometry(width,.38,1.35),row%2?standMat:seatMat);
     tier.position.set(0,.45+row*.63,-row*.28);group.add(tier);
   }
   const roof=new THREE.Mesh(new THREE.BoxGeometry(20,.32,7),darkMat);roof.position.set(0,4.25,-1.2);group.add(roof);
   for(const x of [-8.5,8.5]){
     const support=new THREE.Mesh(new THREE.BoxGeometry(.22,4.3,.22),wallMat);support.position.set(x,2.1,-1.4);group.add(support);
   }
   scene.add(group);
 }
 // Low-cost terrain shoulder ribbons soften the edge between asphalt and the infield.
 const earthMat=new THREE.MeshStandardMaterial({color:0x68765b,roughness:1});
 makeRibbon(-roadHalf-13,-roadHalf-2.5,-.035,earthMat,Math.min(samples,600));
 makeRibbon(roadHalf+2.5,roadHalf+13,-.035,earthMat,Math.min(samples,600));
 // Camera shake and renderer load are constrained for low-power Android WebView.
 if(typeof renderer!=='undefined'){
   renderer.shadowMap.enabled=false;
   renderer.setPixelRatio(Math.min(window.devicePixelRatio||1,1.0));
   renderer.info.autoReset=true;
 }
 console.info('[Apex v2.6] Pro circuit surface, kerbs, continuous safety rails, fences, venue boards and grandstands built from shared spline.');
})();
"""
body=game.group(1)
# Append inside the same lexical game scope so the spline and scene remain accessible.
body = body.rstrip() + "\n" + upgrade + "\n"
replacement = source[game.start():game.end()].replace(game.group(1),body,1)
source = source[:game.start()] + replacement + source[game.end():]
html.write_text(source,encoding="utf-8")

blocks=list(re.finditer(r"<script(?:\s[^>]*)?>(.*?)</script>",source,re.S))
game_body=next((m.group(1) for m in reversed(blocks) if marker in m.group(1)),None)
if game_body is None: raise SystemExit("v2.6 insertion verification failed")
check=html.parent/".apex_v26_syntax_check.js"
check.write_text(game_body,encoding="utf-8")
try:
    subprocess.run(["node","--check",str(check)],check=True)
finally:
    check.unlink(missing_ok=True)
print("v2.6 pro circuit rebuild injected; main game script syntax passed")
