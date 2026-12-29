from pathlib import Path
import re, subprocess
p=Path('app/src/main/assets/index.html')
s=p.read_text(encoding='utf-8')
if 'APEX_RUSH_V19_1_MATERIAL_FALLBACK_FIX' in s:
 print('v1.9.1 material fallback fix already applied'); raise SystemExit(0)
# Root cause of the white world: excessive light energy with NoToneMapping.
old="scene.add(new THREE.HemisphereLight(0xe4f2ff,0x46523a,2.1));"
new="scene.add(new THREE.HemisphereLight(0xcbd9e8,0x34412f,.62));"
if s.count(old)!=1: raise SystemExit('Expected original hemisphere light not found')
s=s.replace(old,new,1)
old="const sun=new THREE.DirectionalLight(0xfff0d7,3.0);"
new="const sun=new THREE.DirectionalLight(0xfff4e8,1.05);"
if s.count(old)!=1: raise SystemExit('Expected original directional light not found')
s=s.replace(old,new,1)
# Ground/grass uses a dedicated low-contrast procedural texture rather than a flat overlit colour.
needle="const ground=new THREE.Mesh(new THREE.PlaneGeometry(1500,1500),grass);"
inject=r"""const grassCanvas=document.createElement('canvas');grassCanvas.width=256;grassCanvas.height=256;
const grassCtx=grassCanvas.getContext('2d');grassCtx.fillStyle='#315b36';grassCtx.fillRect(0,0,256,256);
let grassSeed=481516;const grassRand=()=>{grassSeed=(grassSeed*1664525+1013904223)>>>0;return grassSeed/4294967296};
for(let i=0;i<9000;i++){const v=grassRand(),x=grassRand()*256,y=grassRand()*256;grassCtx.fillStyle=v>.5?'rgba(112,145,79,.14)':'rgba(8,28,14,.20)';grassCtx.fillRect(x,y,1+grassRand()*2,1+grassRand()*3)}
const grassTexture=new THREE.CanvasTexture(grassCanvas);grassTexture.wrapS=grassTexture.wrapT=THREE.RepeatWrapping;grassTexture.repeat.set(70,70);grassTexture.colorSpace=THREE.SRGBColorSpace;
grass.map=grassTexture;grass.color.set(0x8eb08a);grass.roughness=1;grass.side=THREE.DoubleSide;grass.needsUpdate=true;
const ground=new THREE.Mesh(new THREE.PlaneGeometry(1500,1500),grass);"""
if s.count(needle)!=1: raise SystemExit('Ground mesh insertion point not found')
s=s.replace(needle,inject,1)
# Apply the same texture to the wide verge ribbons added in v1.8.
needle2="const apexV18GrassMat=new THREE.MeshStandardMaterial({color:0x3b6943,roughness:1,metalness:0,side:THREE.DoubleSide});"
replacement=needle2+"\napexV18GrassMat.map=grassTexture;apexV18GrassMat.color.set(0x8eb08a);apexV18GrassMat.needsUpdate=true;"
if s.count(needle2)!=1: raise SystemExit('v1.8 grass material not found')
s=s.replace(needle2,replacement,1)
# Keep neutral asphalt dark under the corrected light energy and avoid blue-white haze.
s=s.replace('new THREE.Fog(0x9aafbd,240,900)','new THREE.Fog(0x8797a5,300,1050)',1)
# Darken asphalt albedo slightly and prevent an old fallback tint from washing it out.
needle3="asphalt.map=apexV18Texture;asphalt.color.set(0xffffff);asphalt.roughness=.96;"
replacement3="asphalt.map=apexV18Texture;asphalt.color.set(0x747a80);asphalt.roughness=.96;"
if s.count(needle3)!=1: raise SystemExit('v1.8 asphalt material assignment not found')
s=s.replace(needle3,replacement3,1)
# Ensure the renderer remains conservative on mobile but restores sensible exposure.
s=s.replace('renderer.toneMapping=THREE.NoToneMapping;','renderer.toneMapping=THREE.ACESFilmicToneMapping;renderer.toneMappingExposure=.82;',1)
s += '\n<!-- APEX_RUSH_V19_1_MATERIAL_FALLBACK_FIX: non-white fallback albedo for grass and asphalt if CanvasTexture upload fails on older WebView GPUs -->\n'
p.write_text(s,encoding='utf-8')
blocks=re.findall(r'<script(?:\s[^>]*)?>(.*?)</script>',s,re.S)
game=next((b for b in reversed(blocks) if 'const APEX_TRACKS=' in b),None)
if game is None: raise SystemExit('Game script missing after v1.9.1 patch')
check=p.parent/'apexrush_v19_syntax.js';check.write_text(game,encoding='utf-8')
subprocess.run(['node','--check',str(check)],check=True);check.unlink()
print('Applied v1.9.1 material fallback fix; JavaScript syntax validation passed')
