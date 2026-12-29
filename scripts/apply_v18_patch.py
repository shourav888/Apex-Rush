from pathlib import Path
import re
p=Path('app/src/main/assets/index.html')
s=p.read_text(encoding='utf-8')
if 'APEX_RUSH_V18_TRACK_SURFACE_REBUILD' in s:
 print('v1.8 already applied'); raise SystemExit(0)
# The v1.4 road ribbon used clockwise-facing triangles: its normals pointed below the road.
old="ix.push(k,k+1,k+2,k+1,k+3,k+2)"
new="ix.push(k,k+2,k+1,k+1,k+2,k+3)"
if s.count(old)!=1: raise SystemExit('Could not locate the single track ribbon winding bug')
s=s.replace(old,new,1)
# Explicitly render the road from above and use a subtle procedural asphalt texture.
needle="const trackW=5.2,roadN=1200,kerbN=4200;"
inject=r"""const trackW=5.2,roadN=1200,kerbN=4200;
const apexV18Canvas=document.createElement('canvas');apexV18Canvas.width=256;apexV18Canvas.height=256;
const apexV18Ctx=apexV18Canvas.getContext('2d');apexV18Ctx.fillStyle='#30353b';apexV18Ctx.fillRect(0,0,256,256);
let apexV18Seed=1922;const apexV18Rand=()=>{apexV18Seed=(apexV18Seed*1664525+1013904223)>>>0;return apexV18Seed/4294967296};
for(let i=0;i<6200;i++){const v=apexV18Rand(),x=apexV18Rand()*256,y=apexV18Rand()*256;apexV18Ctx.fillStyle=v>.5?'rgba(220,225,230,.055)':'rgba(0,0,0,.12)';apexV18Ctx.fillRect(x,y,1+apexV18Rand()*2,1+apexV18Rand()*2)}
for(let i=0;i<24;i++){apexV18Ctx.strokeStyle='rgba(210,215,220,.025)';apexV18Ctx.lineWidth=1;apexV18Ctx.beginPath();apexV18Ctx.moveTo(apexV18Rand()*256,0);apexV18Ctx.lineTo(apexV18Rand()*256,256);apexV18Ctx.stroke()}
const apexV18Texture=new THREE.CanvasTexture(apexV18Canvas);apexV18Texture.wrapS=THREE.RepeatWrapping;apexV18Texture.wrapT=THREE.RepeatWrapping;apexV18Texture.repeat.set(18,2);apexV18Texture.anisotropy=2;
asphalt.map=apexV18Texture;asphalt.color.set(0xffffff);asphalt.roughness=.96;asphalt.metalness=.015;asphalt.side=THREE.DoubleSide;asphalt.needsUpdate=true;
const apexV18GrassMat=new THREE.MeshStandardMaterial({color:0x3b6943,roughness:1,metalness:0,side:THREE.DoubleSide});
const apexV18GravelMat=new THREE.MeshStandardMaterial({color:0x827f78,roughness:1,metalness:0,side:THREE.DoubleSide});
"""
if s.count(needle)!=1: raise SystemExit('v1.4 track renderer insertion point mismatch')
s=s.replace(needle,inject,1)
# Paint continuous grass verges outside the asphalt; corner runoff sits above this base layer.
needle2="trackRibbon(-trackW/2,trackW/2,.018,asphalt);"
replace2=needle2+"""
trackRibbon(-trackW/2-22,-trackW/2-.72,-.012,apexV18GrassMat,roadN);
trackRibbon(trackW/2+.72,trackW/2+22,-.012,apexV18GrassMat,roadN);
"""
if s.count(needle2)!=1: raise SystemExit('asphalt ribbon call mismatch')
s=s.replace(needle2,replace2,1)
# Wider, raised kerb profile, alternating red/white blocks remain clipped to turn zones.
s=s.replace('half=step*.52,curbW=.28','half=step*.50,curbW=.48',1)
s=s.replace('pos.push(q.x,.065,q.z)','pos.push(q.x,.085,q.z)',1)
s=s.replace('const m=new THREE.Mesh(g,mat(0xb7aa8e));m.material.side=THREE.DoubleSide;scene.add(m)','const m=new THREE.Mesh(g,apexV18GravelMat);m.material.side=THREE.DoubleSide;scene.add(m)',1)
# Add compact instanced trees outside the grass verge on permanent circuits only.
marker="const pitLine=mat(0xf3f0e8),pitDark=mat(0x202a35),pitCentre="
trees=r"""// Low-cost trackside vegetation: instanced meshes keep draw calls low on entry-level Android.
const apexV18StreetCircuit=['mc-1929','sg-2008','az-2016','sa-2021','us-2022','us-2023'].includes(APEX_TRACK.id);
if(!apexV18StreetCircuit&&THREE.InstancedMesh){
 const apexV18TrunkMat=mat(0x59452f),apexV18LeafMat=mat(0x315d39),apexV18TrunkGeo=new THREE.CylinderGeometry(.16,.23,2.2,5),apexV18LeafGeo=new THREE.ConeGeometry(1.15,3.8,6);
 const apexV18TreeCount=96,apexV18Trunks=new THREE.InstancedMesh(apexV18TrunkGeo,apexV18TrunkMat,apexV18TreeCount),apexV18Leaves=new THREE.InstancedMesh(apexV18LeafGeo,apexV18LeafMat,apexV18TreeCount),apexV18Dummy=new THREE.Object3D();
 for(let i=0;i<apexV18TreeCount;i++){
  const t=((i+.37)/apexV18TreeCount)%1,side=i%2?1:-1,dist=27+(i%5)*3.1,p=roadPoint(t,side*dist),tan=APEX_TRACK_CURVE.getTangentAt(t).normalize();
  const jitter=((i*17)%11-5)*.55,x=p.x+jitter*tan.z,z=p.z-jitter*tan.x,h=3.2+(i%7)*.18,scale=.82+(i%5)*.09;
  apexV18Dummy.position.set(x,1.1,z);apexV18Dummy.rotation.set(0,(i*2.399)%6.28,0);apexV18Dummy.scale.setScalar(scale);apexV18Dummy.updateMatrix();apexV18Trunks.setMatrixAt(i,apexV18Dummy.matrix);
  apexV18Dummy.position.set(x,3.8*scale,z);apexV18Dummy.scale.set(scale,h/3.8*scale,scale);apexV18Dummy.updateMatrix();apexV18Leaves.setMatrixAt(i,apexV18Dummy.matrix);
 }
 apexV18Trunks.instanceMatrix.needsUpdate=true;apexV18Leaves.instanceMatrix.needsUpdate=true;scene.add(apexV18Trunks,apexV18Leaves);
}
"""
if s.count(marker)!=1: raise SystemExit('v1.8 scenery insertion point mismatch')
s=s.replace(marker,trees+marker,1)
# Make the fog less washed-out; retain distance haze without bleaching the asphalt.
s=s.replace('new THREE.Fog(0x91b5cc,180,720)','new THREE.Fog(0x9aafbd,240,900)',1)
s += '\n<!-- APEX_RUSH_V18_TRACK_SURFACE_REBUILD: corrected upward road normals, textured asphalt, green verges, raised kerbs, instanced scenery -->\n'
p.write_text(s,encoding='utf-8')
# Confirm the generated main game script is syntactically valid.
import subprocess
blocks=re.findall(r'<script(?:\s[^>]*)?>(.*?)</script>',s,re.S)
game=next((b for b in reversed(blocks) if 'const APEX_TRACKS=' in b),None)
if game is None: raise SystemExit('Game script missing after v1.8 patch')
check=p.parent/'apexrush_v18_syntapexV18Ctx.js';check.write_text(game,encoding='utf-8')
subprocess.run(['node','--check',str(check)],check=True);check.unlink()
print('Applied v1.8 track surface rebuild; JS syntax validation passed')
