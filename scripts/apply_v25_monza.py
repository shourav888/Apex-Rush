#!/usr/bin/env python3
"""Integrate the Monza module into the Android WebView game without replacing existing tracks."""
from pathlib import Path
import os, re, subprocess
root = Path.cwd()
workspace = Path(os.environ.get('GITHUB_WORKSPACE', root))
html = root / "app/src/main/assets/index.html"
module_src = workspace / "circuits/monza_circuit.js"
if not html.is_file() or not module_src.is_file():
    raise SystemExit("Missing Android game index.html or circuits/monza_circuit.js")
s = html.read_text(encoding="utf-8")
module = module_src.read_text(encoding="utf-8")
marker = "APEX_RUSH_MONZA_V25_INTEGRATED"
if marker in s:
    print("Monza v2.5 integration already applied")
    raise SystemExit(0)
scripts = list(re.finditer(r"<script(?:\s[^>]*)?>(.*?)</script>", s, re.S))
game = next((m for m in reversed(scripts) if "const APEX_TRACKS" in m.group(1)), None)
if not game: raise SystemExit("Could not find the game script containing const APEX_TRACKS")
body = game.group(1)
m = re.search(r"\bconst\s+APEX_TRACKS\s*=\s*\[", body)
if not m: raise SystemExit("APEX_TRACKS array declaration not found")
start = m.end() - 1
depth=0; quote=None; escape=False; line_comment=False; block_comment=False; end=None; i=start
while i<len(body):
    c=body[i]; nxt=body[i+1] if i+1<len(body) else ""
    if line_comment:
        if c=="\n": line_comment=False
    elif block_comment:
        if c=="*" and nxt=="/": block_comment=False; i+=1
    elif quote:
        if escape: escape=False
        elif c=="\\": escape=True
        elif c==quote: quote=None
    elif c in ("'",'"',chr(96)): quote=c
    elif c=="/" and nxt=="/": line_comment=True; i+=1
    elif c=="/" and nxt=="*": block_comment=True; i+=1
    elif c=="[": depth+=1
    elif c=="]":
        depth-=1
        if depth==0: end=i; break
    i+=1
if end is None: raise SystemExit("Could not safely parse APEX_TRACKS array")
array_text=body[start:end+1]
if not array_text.strip().startswith("["):
    raise SystemExit("APEX_TRACKS is not an array")
injected="\n/* "+marker+" */\n"+module+"\n"
body=body[:m.start()]+injected+body[m.start():]
m2=re.search(r"\bconst\s+APEX_TRACKS\s*=\s*\[",body)
start2=m2.end()-1
depth=0; quote=None; escape=False; line_comment=False; block_comment=False; end2=None; i=start2
while i<len(body):
    c=body[i]; nxt=body[i+1] if i+1<len(body) else ""
    if line_comment:
        if c=="\n": line_comment=False
    elif block_comment:
        if c=="*" and nxt=="/": block_comment=False; i+=1
    elif quote:
        if escape: escape=False
        elif c=="\\": escape=True
        elif c==quote: quote=None
    elif c in ("'",'"',chr(96)): quote=c
    elif c=="/" and nxt=="/": line_comment=True; i+=1
    elif c=="/" and nxt=="*": block_comment=True; i+=1
    elif c=="[": depth+=1
    elif c=="]":
        depth-=1
        if depth==0: end2=i; break
    i+=1
if end2 is None: raise SystemExit("Could not reparse track catalogue")
register="\n;\nif (window.ApexRushMonza) { window.ApexRushMonza.register(APEX_TRACKS); }\n"
body=body[:end2+1]+register+body[end2+1:]
whole=s[game.start():game.end()]
new_whole=whole.replace(game.group(1),body,1)
s=s[:game.start()]+new_whole+s[game.end():]
html.write_text(s,encoding="utf-8")
scripts=list(re.finditer(r"<script(?:\s[^>]*)?>(.*?)</script>",s,re.S))
game2=next((x.group(1) for x in reversed(scripts) if marker in x.group(1)),None)
if not game2: raise SystemExit("Integrated game script not found after write")
check=root/"app/src/main/assets/.monza_v25_syntax_check.js"
check.write_text(game2,encoding="utf-8")
try: subprocess.run(["node","--check",str(check)],check=True)
finally: check.unlink(missing_ok=True)
if "window.ApexRushMonza.register(APEX_TRACKS)" not in game2: raise SystemExit("Monza registration call missing")
module_start=game2.index("/* "+marker+" */")
module_end=game2.index("const APEX_TRACKS=",module_start)
module_code=game2[module_start:module_end]
probe=r"""
const vm=require('vm'),fs=require('fs');
const window={};const ctx={window,globalThis:window,console,Math,Array,Float32Array,Float64Array,Error};
vm.createContext(ctx);vm.runInContext(fs.readFileSync(0,'utf8'),ctx,{timeout:10000});
const t=window.ApexRushMonza.track;
if(!t||t._turnFractions.length!==11||t._cornerDetails.length!==11)throw Error('Monza must expose exactly 11 ordered corners');
if(Math.abs(t._cornerDetails[0].progress*t.length-1194.4)>35)throw Error('Start/finish to T1 is not the official 1,194.4 m');
if(t._drsZones.length!==3||t._drsZones.some(z=>![z.start,z.end,z.detection].every(Number.isFinite)))throw Error('Three numeric DRS zones are required');
if(t.points.length<200)throw Error('Monza centreline export is not high enough resolution');
if(!Number.isFinite(t._pitLane.entry)||!Number.isFinite(t._pitLane.exit))throw Error('Pit lane entry/exit invalid');
console.log('Monza module runtime metadata passed: 11 corners, 3 DRS zones, 1,194.4 m start straight, '+t.points.length+' centreline points');
"""
subprocess.run(["node","-e",probe],input=module_code,text=True,check=True)
print("Monza v2.5 integrated; module runtime metadata, 11 corners, 3 DRS zones, start straight and JavaScript syntax passed")
