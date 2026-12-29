#!/usr/bin/env python3
"""Apex Rush v2.4: rebuild the car as a coherent, team-liveried F1-style 3D model."""
from pathlib import Path
import re, subprocess

p=Path("app/src/main/assets/index.html")
s=p.read_text(encoding="utf-8")
if "APEX_RUSH_V24_CAR_REBUILD" in s:
    print("v2.4 already applied")
    raise SystemExit(0)

# Team paint pairings: primary colours remain sourced from the 2026 grid;
# these secondary colours provide recognisable contrast rather than a single flat paint colour.
car = r"""
function makeAICar(color,number){
 const raw=new THREE.Color(color),hex=raw.getHex();
 const palette={
  0xff8700:0x111820,0xe8002d:0xf2cf52,0x3671c6:0xe31b36,0x27f4d2:0xe9edf2,
  0x229971:0xc6d62b,0xb6babd:0xe10623,0x6692ff:0xffffff,0x1868db:0xffffff,
  0xff87bc:0x1686bd,0xf50537:0xd9dce2,0xb4a77e:0xe10623
 };
 const isCadillac=hex===0xb4a77e;
 const primary=new THREE.MeshStandardMaterial({color:isCadillac?0x171c24:hex,metalness:.22,roughness:.34});
 const secondary=new THREE.MeshStandardMaterial({color:palette[hex]||0xf1f3f5,metalness:.2,roughness:.38});
 const carbonMat=new THREE.MeshStandardMaterial({color:0x10151c,metalness:.48,roughness:.48});
 const carbonEdge=new THREE.MeshStandardMaterial({color:0x252d36,metalness:.38,roughness:.42});
 const metalMat=new THREE.MeshStandardMaterial({color:0xaeb8c2,metalness:.82,roughness:.24});
 const rubberMat=new THREE.MeshStandardMaterial({color:0x111214,roughness:.94});
 const rimMat=new THREE.MeshStandardMaterial({color:0x8f9aa5,metalness:.86,roughness:.25});
 const glassMat=new THREE.MeshPhysicalMaterial({color:0x142b3a,metalness:.38,roughness:.16,clearcoat:.8,transparent:true,opacity:.92});
 const g=new THREE.Group(),wheels=[];
 const add=(geo,mat,x,y,z,rx=0,ry=0,rz=0,sx=1,sy=1,sz=1)=>{const m=new THREE.Mesh(geo,mat);m.position.set(x,y,z);m.rotation.set(rx,ry,rz);m.scale.set(sx,sy,sz);m.castShadow=true;m.receiveShadow=true;g.add(m);return m};
 const cube=(x,y,z,sx,sy,sz,mat,rx=0,ry=0,rz=0)=>add(new THREE.BoxGeometry(sx,sy,sz),mat,x,y,z,rx,ry,rz);
 const tube=(points,r,mat)=>{const curve=new THREE.CatmullRomCurve3(points.map(v=>new THREE.Vector3(v[0],v[1],v[2])));return add(new THREE.TubeGeometry(curve,32,r,8,false),mat,0,0,0)};
 // Continuous sculpted survival cell / central body, with bevelled edges.
 const tubShape=new THREE.Shape();
 tubShape.moveTo(-.22,.35);tubShape.quadraticCurveTo(-.34,.39,-.34,.53);
 tubShape.lineTo(-.25,.83);tubShape.quadraticCurveTo(0,.96,.25,.83);
 tubShape.lineTo(.34,.53);tubShape.quadraticCurveTo(.34,.39,.22,.35);tubShape.closePath();
 const tubGeo=new THREE.ExtrudeGeometry(tubShape,{depth:2.45,steps:1,bevelEnabled:true,bevelSegments:3,bevelSize:.035,bevelThickness:.035,curveSegments:12});
 add(tubGeo,primary,0,0,-.92);
 // Tapered nose, front impact structure and nose-top livery spine.
 add(new THREE.CylinderGeometry(.045,.285,1.68,12,1,false),primary,0,.49,1.52,Math.PI/2);
 cube(0,.34,2.19,.34,.13,.16,carbonMat);
 cube(0,.57,1.47,.085,.018,1.22,secondary);
 // Front wing: main plane, two flap elements, adjusters and endplates.
 cube(0,.285,2.13,2.58,.075,.25,carbonMat);
 cube(0,.355,2.22,2.43,.045,.16,secondary);
 cube(0,.405,2.29,2.28,.035,.13,carbonMat);
 for(const side of [-1,1]){
  cube(side*1.22,.43,2.13,.12,.37,.32,carbonMat,0,0,side*.04);
  cube(side*1.1,.32,2.23,.2,.025,.12,metalMat);
  // Winglet strakes and front brake ducts.
  for(let k=0;k<3;k++)cube(side*(.72+k*.15),.39,2.08-k*.055,.025,.11,.22,secondary,0,side*.08,0);
 }
 // Sidepods with rounded outer surfaces, undercut floor and deep cooling inlets.
 for(const side of [-1,1]){
  add(new THREE.SphereGeometry(1,20,14),primary,side*.69,.51,-.34,0,0,0,.47,.285,.78);
  add(new THREE.TorusGeometry(.19,.055,8,18),carbonMat,side*.99,.58,-.03,0,Math.PI/2,0,1,.78,1.22);
  cube(side*.72,.285,-.32,.46,.075,1.34,carbonMat,0,0,side*.025);
  cube(side*.78,.74,-.28,.27,.045,.92,secondary,0,0,side*.06);
  // Sidepod louvers, cooling slots and aerodynamic fence blades.
  for(let k=0;k<7;k++)cube(side*(.91+(k%2)*.025),.68,-.68+k*.17,.022,.018,.095,carbonMat,0,side*.13,side*.12);
  for(let k=0;k<5;k++)cube(side*(.49+k*.012),.31,-.72+k*.18,.025,.12,.075,carbonEdge,0,side*.05,0);
  cube(side*.99,.51,-.28,.025,.16,.58,secondary,0,side*.04,0);
  // Mirror stalks and aerodynamic mirrors.
  tube([[side*.38,.91,.37],[side*.67,1.02,.48],[side*.83,.96,.5]],.025,carbonMat);
  add(new THREE.SphereGeometry(1,12,8),secondary,side*.86,.98,.5,0,0,0,.16,.075,.11);
 }
 // Engine cover, airbox, cooling gills, shark fin and T-cam.
 add(new THREE.SphereGeometry(1,18,12),primary,0,.83,-.76,0,0,0,.34,.43,.83);
 add(new THREE.CylinderGeometry(.11,.22,.34,12),carbonMat,0,1.19,-.57,0,0,0,1,1,.85);
 add(new THREE.TorusGeometry(.16,.045,8,16),secondary,0,1.25,-.57,Math.PI/2,0,0,1,1,.85);
 cube(0,1.13,-.9,.055,.45,1.02,secondary);
 for(let k=0;k<7;k++)cube(-.16+k*.053,1.06,-.83,.022,.018,.25,carbonMat);
 cube(0,1.47,-.7,.09,.12,.2,carbonMat);
 // Rear wing: swan-neck supports, main plane, upper flap and endplates.
 cube(0,.91,-1.77,2.12,.085,.29,carbonMat);
 cube(0,1.045,-1.79,2.02,.055,.22,secondary);
 cube(0,1.12,-1.84,1.92,.035,.18,carbonMat);
 for(const side of [-1,1]){
  cube(side*1.02,.99,-1.77,.11,.67,.3,carbonMat,0,0,side*.025);
  for(let k=0;k<4;k++)cube(side*1.025,.92+k*.105,-1.7,.018,.045,.19,secondary,0,0,0);
  tube([[side*.35,.83,-1.52],[side*.36,1.12,-1.72],[side*.36,1.14,-1.84]],.035,carbonMat);
 }
 // Diffuser, floor plank, skid blocks and longitudinal floor-edge fences.
 cube(0,.235,-.68,.84,.045,2.52,carbonMat);
 for(let k=-3;k<=3;k++)cube(k*.105,.25,-1.89,.035,.2,.42,carbonEdge,0,k*.012,0);
 for(let side of [-1,1])for(let k=0;k<5;k++)cube(side*(.48+k*.095),.22,-.82,.025,.09,1.9,carbonMat,0,side*.03,0);
 // Cockpit opening, seat, driver, helmet and complete halo safety structure.
 add(new THREE.SphereGeometry(1,18,12),glassMat,0,.91,.25,0,0,0,.28,.12,.39);
 cube(0,.86,.15,.35,.055,.55,carbonMat);
 add(new THREE.SphereGeometry(1,16,12),secondary,0,1.08,.18,0,0,0,.17,.18,.17);
 add(new THREE.SphereGeometry(1,16,10),glassMat,0,1.105,.285,0,0,0,.176,.09,.11);
 tube([[-.43,1.02,.08],[-.39,1.27,.12],[0,1.34,.13],[.39,1.27,.12],[.43,1.02,.08]],.045,carbonMat);
 tube([[0,1.33,.13],[0,1.06,.48]],.04,carbonMat);
 cube(0,1.36,.13,.09,.055,.16,secondary);
 // Suspension arms, pushrods, hubs, brake discs, rims, tyre sidewalls and fasteners.
 for(const side of [-1,1])for(const z of [-1.27,1.34]){
  const wx=side*.91,wy=.43;
  tube([[side*.27,.57,z+(z>0?-.16:.16)],[side*.7,.57,z],[wx,wy,z]],.026,metalMat);
  tube([[side*.3,.72,z+(z>0?-.2:.2)],[side*.74,.68,z],[wx,wy+.03,z]],.022,carbonMat);
  tube([[side*.32,.48,z+(z>0?-.15:.15)],[side*.7,.48,z],[wx,wy-.03,z]],.02,carbonEdge);
  const tyre=add(new THREE.CylinderGeometry(.405,.405,.31,24,1),rubberMat,wx,wy,z,0,0,Math.PI/2);
  wheels.push(tyre);
  add(new THREE.CylinderGeometry(.245,.245,.325,24),rimMat,wx,wy,z,0,0,Math.PI/2);
  add(new THREE.CylinderGeometry(.115,.115,.34,16),carbonMat,wx,wy,z,0,0,Math.PI/2);
  add(new THREE.TorusGeometry(.285,.026,7,24),secondary,wx+side*.164,wy,z,0,Math.PI/2,0);
  add(new THREE.TorusGeometry(.35,.018,6,24),carbonEdge,wx+side*.17,wy,z,0,Math.PI/2,0);
  add(new THREE.CylinderGeometry(.035,.035,.35,10),metalMat,wx+side*.18,wy,z,0,0,Math.PI/2);
  for(let bolt=0;bolt<10;bolt++){const a=bolt*Math.PI/5;add(new THREE.SphereGeometry(.018,6,5),metalMat,wx+side*.184,wy+Math.cos(a)*.19,z+Math.sin(a)*.19)}
  // Brake duct scoop and caliper detail.
  cube(wx+side*.19,wy+.16,z,.12,.12,.17,carbonMat);
 }
 // Front/rear camera pods, antenna, rain light and team-colour floor edge.
 cube(0,1.35,-1.05,.13,.09,.12,carbonMat);
 cube(0,.52,-2.12,.13,.12,.08,new THREE.MeshStandardMaterial({color:0xff1838,emissive:0xff1838,emissiveIntensity:1.2}));
 cube(0,.26,.52,.08,.06,.42,secondary);
 // Driver number panel and sidepod team flashes, legible at racing camera distance.
 const cv=document.createElement('canvas');cv.width=256;cv.height=128;
 const cx=cv.getContext('2d');cx.clearRect(0,0,256,128);cx.fillStyle='#f4f6f8';cx.font='900 82px Arial';cx.textAlign='center';cx.textBaseline='middle';cx.fillText(String(number),128,66);
 const numTex=new THREE.CanvasTexture(cv);numTex.colorSpace=THREE.SRGBColorSpace;
 const numMat=new THREE.MeshBasicMaterial({map:numTex,transparent:true,side:THREE.DoubleSide,depthWrite:false});
 add(new THREE.PlaneGeometry(.31,.16),numMat,0,1.005,-.43,0,0,0);
 for(const side of [-1,1]){
  add(new THREE.PlaneGeometry(.34,.14),numMat,side*.94,.64,-.35,0,side*Math.PI/2,0);
  cube(side*.68,.79,-.34,.055,.025,.9,secondary,0,0,side*.05);
 }
 g.scale.set(.44,.85,.48);
 g.userData={wheels,number,color:hex,apexV24Model:'sculpted-open-wheel',apexV24Parts:g.children.length};
 scene.add(g);return g;
}
"""
pattern=r"function makeAICar\(color,number\)\{.*?(?=const APEX_2026_GRID=)"
s,n=re.subn(pattern,car,s,count=1,flags=re.S)
if n!=1: raise SystemExit(f"could not replace old AI car function: {n}")
# The chassis replacement spans to the grid declaration and therefore removes
# the wrapper inserted by v2.3. Restore the player factory after the replacement.
grid_anchor="const APEX_2026_GRID="
if s.count(grid_anchor)!=1: raise SystemExit("2026 grid insertion anchor missing")
s=s.replace(grid_anchor,"function makeCar(color,number,isPlayer){return makeAICar(isPlayer?0xb4a77e:color,number)}\\n"+grid_anchor,1)
# Add a subtle high-contrast body finish and avoid the previous floating micro-detail overlays.
s += "\n<!-- APEX_RUSH_V24_CAR_REBUILD: sculpted chassis, layered aero, suspension/wheels, halo, cockpit and team-specific contrast liveries -->\n"
p.write_text(s,encoding="utf-8")
blocks=re.findall(r"<script(?:\s[^>]*)?>(.*?)</script>",s,re.S)
game=next((b for b in reversed(blocks) if "const APEX_TRACKS=" in b),None)
if game is None: raise SystemExit("game script missing after v2.4 patch")
check=p.parent/"apexrush_v24_syntax_check.js";check.write_text(game,encoding="utf-8")
subprocess.run(["node","--check",str(check)],check=True);check.unlink()
print("Applied v2.4 sculpted F1-style chassis; layered aero, sidepods, cockpit/halo, suspension, detailed wheels and contrasting team liveries; JS syntax passed")
