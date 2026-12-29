from pathlib import Path
import re, shutil
p=Path('app/src/main/assets/index.html')
s=p.read_text(encoding='utf-8')
if 'APEX_RUSH_V17_LOCAL_ENGINE' in s:
 print('v1.7 already applied'); raise SystemExit(0)
# v1.3 and v1.4 both inserted pit-lane meshes; remove the obsolete v1.3 duplicate block.
old_block=r'// Pit lane, paddock and start gantry aligned.*?(?=// Particle pool for brake sparks)'
s,n=re.subn(old_block,'',s,count=1,flags=re.S)
if n!=1: raise SystemExit('Could not remove duplicate legacy pit-lane block')
# Bundle the MIT-licensed Three.js r149 classic build into Android assets.
vendor=Path(__file__).with_name('three.min.js')
if not vendor.exists(): raise SystemExit('Local Three.js vendor file missing')
asset_dir=p.parent
shutil.copyfile(vendor,asset_dir/'three.min.js')
# Populate all 24 circuit names before the 3D engine starts; the menu must never depend on WebGL.
static_tracks=[
('au-1953','Albert Park Circuit','Melbourne',5278),('cn-2004','Shanghai International Circuit','Shanghai',5451),
('jp-1962','Suzuka International Racing Course','Suzuka',5807),('bh-2002','Bahrain International Circuit','Sakhir',5412),
('sa-2021','Jeddah Corniche Circuit','Jeddah',6175),('us-2022','Miami International Autodrome','Miami',5412),
('ca-1978','Circuit Gilles-Villeneuve','Montreal',4361),('mc-1929','Circuit de Monaco','Monaco',3337),
('es-1991','Circuit de Barcelona-Catalunya','Barcelona',4655),('at-1969','Red Bull Ring','Spielberg',4318),
('gb-1948','Silverstone Circuit','Silverstone',5891),('be-1925','Circuit de Spa-Francorchamps','Spa Francorchamps',7004),
('hu-1986','Hungaroring','Budapest',4381),('nl-1948','Circuit Zandvoort','Zandvoort',4259),
('it-1922','Autodromo Nazionale Monza','Monza',5793),('es-2026','Circuito de Madring','Madrid',5474),
('az-2016','Baku City Circuit','Baku',6003),('sg-2008','Marina Bay Street Circuit','Singapore',4928),
('us-2012','Circuit of the Americas','Austin',5514),('mx-1962','Autódromo Hermanos Rodríguez','Mexico City',4304),
('br-1940','Autódromo José Carlos Pace - Interlagos','Sao Paulo',4309),('us-2023','Las Vegas Street Circuit','Las Vegas',6201),
('qa-2004','Losail International Circuit','Lusail',5380),('ae-2009','Yas Marina Circuit','Yas Marina',5281)]
import json
static_json=json.dumps(static_tracks,ensure_ascii=False,separators=(',',':'))
# Replace v1.6.1 external module import with local classic script. r149 retains WebGL1 support for older Android GPUs.
old='<script type="module">\nimport * as THREE from \'https://cdn.jsdelivr.net/npm/three@0.171.0/build/three.module.js\';'
new='<script src="three.min.js"></script>\n<script>\nconst THREE=window.THREE;'
if old not in s: raise SystemExit('Expected external Three.js module import was not found')
s=s.replace(old,new,1)
# Inject static track options at the beginning of the v1.6 menu fallback.
needle="const $=id=>document.getElementById(id),menu=$('menu'),select=$('trackSelect');if(!menu||!select)return;"
replacement=needle+"\n const APEX_STATIC_TRACKS="+static_json+";const wanted=(location.hash||'').slice(1)||'it-1922';if(!select.options.length){select.innerHTML=APEX_STATIC_TRACKS.map(t=>'<option data-length=\"'+t[3]+'\" value=\"'+t[0]+'\">'+t[1]+' · '+t[2]+' · '+(t[3]/1000).toFixed(3)+' km</option>').join('');select.value=wanted;}"
if needle not in s: raise SystemExit('v1.6 fallback insertion point missing')
s=s.replace(needle,replacement,1)
# Make circuit selection robust even if the engine has not finished booting.
oldclick="b.addEventListener('click',()=>{select.value=o.value;select.dispatchEvent(new Event('change',{bubbles:true}));$('apexGpCurrent').textContent=label;hide()});"
newclick="b.addEventListener('click',()=>{select.value=o.value;$('apexGpCurrent').textContent=label;hide();if(o.value!==(location.hash||'').slice(1)){location.hash=o.value;location.reload()}});"
if oldclick not in s: raise SystemExit('Circuit click handler not found')
s=s.replace(oldclick,newclick,1)
# Ensure WebGL setup errors are reported, while the circuit menu remains usable.
needle2="window.addEventListener('error',e=>{if(e.message)say('Game error: '+e.message.slice(0,100))});"
s=s.replace(needle2,needle2+"\n window.addEventListener('unhandledrejection',e=>say('Game engine error: '+String(e.reason||'unknown').slice(0,100)));",1)
s += '\n<!-- APEX_RUSH_V17_LOCAL_ENGINE: bundled Three.js r149, WebGL1 fallback, static 24-circuit selector -->\n'
p.write_text(s,encoding='utf-8')
# Fail the build if any JavaScript syntax error remains in the actual game script.
import subprocess
blocks=re.findall(r'<script(?:\\s[^>]*)?>(.*?)</script>',s,re.S)
game=next((b for b in reversed(blocks) if 'const APEX_TRACKS=' in b),None)
if game is None: raise SystemExit('Game script missing after patch')
check=asset_dir/'apexrush_game_syntax_check.js';check.write_text(game,encoding='utf-8')
subprocess.run(['node','--check',str(check)],check=True)
check.unlink()
print('Applied Apex Rush v1.7 local engine, independent circuit list and JS syntax validation')
