#!/usr/bin/env python3
"""Apex Rush v3.0 UI-only rebuild: premium motorsport garage and race HUD."""
from pathlib import Path
import re

root = Path(".")
html_path = next(iter(root.rglob("index.html")), None)
if html_path is None:
    raise SystemExit("Android WebView index.html not found")
html = html_path.read_text(encoding="utf-8")

start = html.find('<div id="menu">')
end = html.find('<div id="pause">', start)
if start < 0 or end < 0:
    raise SystemExit("Expected menu/pause UI anchors not found")

menu = r'''<div id="menu"><div id="menuCard" class="garageShell">
<aside class="garageRail">
  <div class="railBrand">APEX<span>RUSH</span><small>MOTORSPORT</small></div>
  <div class="railSection">RACE CONTROL</div>
  <div class="railItem active"><i>01</i><span>Race weekend</span><b>●</b></div>
  <div class="railItem"><i>02</i><span>Driver profile</span></div>
  <div class="railItem"><i>03</i><span>Car & setup</span></div>
  <div class="railItem"><i>04</i><span>Championship</span></div>
  <div class="railBottom"><span class="statusDot"></span> SYSTEM READY <small>V3.0 · MOBILE</small></div>
</aside>
<main class="garageMain">
  <header id="brand" class="garageHeader">
    <div><div class="eyebrow">APEX RACING SERIES · 2026</div><strong>RACE <span>CONTROL</span></strong></div>
    <div class="headerRight"><span class="onlineDot"></span><small>RACE SYSTEM<br><b>STANDBY</b></small><div class="driverBadge">AR</div></div>
  </header>
  <section class="garageHero">
    <div class="heroCopy"><div class="heroKicker"><span></span> NEXT SESSION</div><h1>MAKE<br>YOUR <em>MOVE.</em></h1><p>Configure your weekend. Choose the circuit, set the grid and take your place on the starting line.</p>
      <div class="heroMeta"><div><small>SEASON</small><b>2026</b></div><div><small>GRID CAPACITY</small><b>22 CARS</b></div><div><small>RACE FORMAT</small><b>GRAND PRIX</b></div></div>
    </div>
    <div class="heroArt" aria-hidden="true">
      <div class="artGlow"></div><div class="artNumber">01</div>
      <svg viewBox="0 0 420 220" role="presentation"><defs><linearGradient id="trackStroke" x1="0" x2="1"><stop stop-color="#f2f4f6"/><stop offset="1" stop-color="#e52a43"/></linearGradient></defs><path d="M40 145 C55 85 115 52 168 80 S245 145 280 95 S355 36 380 82 S365 174 300 169 S215 125 180 170 S80 195 40 145Z" fill="none" stroke="#ffffff" stroke-opacity=".12" stroke-width="22"/><path d="M40 145 C55 85 115 52 168 80 S245 145 280 95 S355 36 380 82 S365 174 300 169 S215 125 180 170 S80 195 40 145Z" fill="none" stroke="url(#trackStroke)" stroke-width="3.5" stroke-linecap="round" stroke-dasharray="2 2"/><path d="M40 145 L24 137 M380 82 L395 72" stroke="#e52a43" stroke-width="5"/><circle cx="40" cy="145" r="6" fill="#fff"/><circle cx="300" cy="169" r="5" fill="#e52a43"/></svg>
      <div class="artCaption"><b>01 / CIRCUIT</b><span>SELECT YOUR BATTLEFIELD</span></div>
    </div>
  </section>
  <div class="garageGrid">
    <section class="garagePanel eventPanel"><div class="panelHead"><div><div class="sectionTitle">01 / EVENT FORMAT</div><h2>Choose your session</h2></div><span class="panelIndex">01</span></div>
      <div class="choiceGrid" id="modes"><button class="choice active" data-mode="QUICK RACE"><b>01</b><span>QUICK RACE</span><small>Jump straight to the grid</small></button><button class="choice" data-mode="TIME TRIAL"><b>02</b><span>TIME TRIAL</span><small>Chase the perfect lap</small></button><button class="choice" data-mode="CHAMPIONSHIP"><b>03</b><span>CHAMPIONSHIP</span><small>Fight for the title</small></button><button class="choice" data-mode="SINGLE RACE"><b>04</b><span>SINGLE RACE</span><small>Build a race weekend</small></button></div>
      <div class="fieldBlock"><label for="track">CIRCUIT SELECTION</label><select id="track"></select></div>
    </section>
    <section class="garagePanel setupPanel"><div class="panelHead"><div><div class="sectionTitle">02 / SESSION PARAMETERS</div><h2>Grid configuration</h2></div><span class="panelIndex">02</span></div>
      <div class="fieldBlock"><label for="laps">RACE DISTANCE</label><select id="laps"><option value="3">SPRINT · 3 LAPS</option><option value="5" selected>STANDARD · 5 LAPS</option><option value="10">FEATURE · 10 LAPS</option><option value="25">GRAND PRIX · 25 LAPS</option></select></div>
      <div class="fieldBlock"><label for="opponents">COMPETITOR FIELD</label><select id="opponents"><option value="21" selected>FULL GRID · 22 CARS</option><option value="11">MIDFIELD · 12 CARS</option><option value="5">TEST SESSION · 6 CARS</option></select></div>
      <div class="fieldBlock"><label for="cameraMode">STARTING CAMERA</label><select id="cameraMode"><option value="tv">TV CHASE</option><option value="cockpit">COCKPIT / HALO</option><option value="nose">T-CAM / NOSE</option></select></div>
      <div class="fieldBlock"><label for="difficulty">AI COMPETITIVENESS</label><select id="difficulty"><option value="normal">BALANCED</option><option value="hard">EXPERT</option><option value="easy">ROOKIE</option></select></div>
    </section>
  </div>
  <footer class="garageFooter"><div id="menuHint"><span class="footerMark">AR</span><span><b>APEX RUSH RACE CONTROL</b><small>Touch optimised · Original motorsport interface</small></span></div><button id="start"><span>ENTER THE GRID</span><b>→</b></button></footer>
</main>
</div></div>
'''
html = html[:start] + menu + html[end:]

css = r'''
/* v3.0 premium motorsport UI layer — presentation only; gameplay runtime untouched */
:root{--red:#e52a43;--white:#f3f5f7;--muted:#929ca8;--panel:rgba(9,14,21,.88);--line:rgba(255,255,255,.13);--ink:#080c12}
html,body{font-family:Inter,Roboto,"Arial Narrow",Arial,sans-serif;background:#080c12;color:var(--white)}
button,select{font:inherit}
.panel{background:linear-gradient(145deg,rgba(13,20,29,.92),rgba(6,10,16,.88));border:1px solid rgba(255,255,255,.14);border-radius:3px;box-shadow:0 12px 32px #0006;backdrop-filter:blur(12px)}
#menu{z-index:5;align-items:center;justify-content:center;padding:clamp(8px,2.2vw,26px);background:radial-gradient(ellipse at 72% 12%,#293746 0%,#111b27 38%,#070b11 78%);overflow:auto}
#menu:before{content:"";position:fixed;inset:0;pointer-events:none;opacity:.18;background:repeating-linear-gradient(135deg,transparent 0 42px,#ffffff0a 43px 44px)}
#menuCard.garageShell{position:relative;width:min(1160px,100%);min-height:min(720px,94vh);max-height:96vh;display:grid;grid-template-columns:190px minmax(0,1fr);gap:0;padding:0;overflow:hidden;border:1px solid #ffffff24;border-radius:8px;background:linear-gradient(135deg,#101923 0%,#0b1119 58%,#101923 100%);box-shadow:0 28px 90px #000b}
.garageRail{display:flex;flex-direction:column;padding:25px 14px 18px;background:linear-gradient(180deg,#0b1119,#080d13);border-right:1px solid #ffffff16}
.railBrand{font-size:23px;font-weight:1000;font-style:italic;letter-spacing:-1.5px;color:#fff;line-height:.9;padding:0 9px 30px}.railBrand span{color:var(--red)}.railBrand small{display:block;font-size:8px;letter-spacing:3px;color:#84909c;font-style:normal;margin-top:9px}
.railSection{font-size:8px;letter-spacing:1.8px;font-weight:900;color:#65717e;padding:0 9px 12px}
.railItem{display:flex;align-items:center;gap:10px;padding:13px 9px;margin:2px 0;color:#9ba6b2;font-size:11px;font-weight:800;border-left:2px solid transparent}.railItem i{font-size:9px;color:#64717f;font-style:normal}.railItem b{margin-left:auto;color:var(--red);font-size:9px}.railItem.active{background:linear-gradient(90deg,#e52a4324,transparent);border-left-color:var(--red);color:#fff}
.railBottom{margin-top:auto;border-top:1px solid #ffffff17;padding:15px 8px 0;font-size:8px;letter-spacing:1.2px;color:#aeb8c2}.railBottom small{display:block;margin:7px 0 0 13px;color:#65717e;font-size:8px}.statusDot,.onlineDot{display:inline-block;width:6px;height:6px;border-radius:50%;background:#45c48a;box-shadow:0 0 10px #45c48a;margin-right:6px}
.garageMain{min-width:0;display:flex;flex-direction:column;padding:22px clamp(15px,2.6vw,32px) 18px;overflow:auto}
#brand.garageHeader{grid-column:auto;display:flex;align-items:center;justify-content:space-between;border:0;border-bottom:1px solid #ffffff18;padding:0 0 15px;margin:0 0 15px}
.garageHeader .eyebrow{font-size:8px;letter-spacing:2.3px;color:#8793a0;margin-bottom:5px}.garageHeader strong{font-size:23px;letter-spacing:-1px;font-style:italic}.garageHeader strong span{color:var(--red)}
.headerRight{display:flex;align-items:center;gap:9px;color:#a5b0bb}.headerRight small{font-size:8px;line-height:1.5;letter-spacing:1px}.headerRight small b{color:#fff}.driverBadge{display:grid;place-items:center;width:34px;height:34px;background:#e52a43;color:#fff;font-size:11px;font-weight:1000;font-style:italic;transform:skew(-8deg)}
.garageHero{position:relative;min-height:175px;display:flex;align-items:center;justify-content:space-between;overflow:hidden;padding:20px 25px;margin-bottom:14px;border:1px solid #ffffff18;background:linear-gradient(105deg,#192532 0%,#101a25 52%,#1b2632 100%)}
.garageHero:after{content:"";position:absolute;inset:0;background:linear-gradient(90deg,transparent 55%,#e52a430b);pointer-events:none}
.heroCopy{position:relative;z-index:1;max-width:55%}.heroKicker{font-size:8px;font-weight:900;letter-spacing:2px;color:#d7dce1}.heroKicker span{display:inline-block;width:17px;height:2px;background:var(--red);vertical-align:middle;margin-right:7px}
.heroCopy h1{font-size:clamp(32px,5vw,54px);line-height:.82;letter-spacing:-2px;margin:13px 0 10px;font-weight:1000;font-style:italic}.heroCopy h1 em{color:var(--red);font-style:italic}.heroCopy p{max-width:390px;font-size:10px;line-height:1.55;color:#aab4bf;margin:0}
.heroMeta{display:flex;gap:22px;margin-top:15px}.heroMeta div{display:grid;gap:4px}.heroMeta small{font-size:7px;letter-spacing:1.3px;color:#7d8996}.heroMeta b{font-size:10px;letter-spacing:.5px}
.heroArt{position:relative;width:43%;height:150px;display:flex;align-items:center;justify-content:center}.heroArt svg{position:relative;z-index:1;width:100%;max-width:420px;filter:drop-shadow(0 8px 20px #0008)}.artGlow{position:absolute;width:190px;height:130px;background:#e52a4320;filter:blur(35px);border-radius:50%}.artNumber{position:absolute;right:2px;top:-22px;font-size:115px;font-weight:1000;font-style:italic;color:#ffffff08;line-height:1}.artCaption{position:absolute;bottom:-2px;right:4px;display:grid;text-align:right;gap:3px}.artCaption b{font-size:8px;letter-spacing:1.5px;color:#e9edf1}.artCaption span{font-size:7px;letter-spacing:1px;color:#7e8a96}
.garageGrid{display:grid;grid-template-columns:1.08fr .92fr;gap:12px}.garagePanel{padding:15px 16px;background:linear-gradient(145deg,#131d28,#0c131c);border:1px solid #ffffff17}
.panelHead{display:flex;justify-content:space-between;align-items:flex-start;margin-bottom:12px}.sectionTitle{font-size:8px;letter-spacing:1.8px;color:#929eaa;font-weight:900;margin:0 0 5px}.panelHead h2{font-size:15px;letter-spacing:-.2px;margin:0;font-weight:850}.panelIndex{font-size:24px;line-height:1;font-weight:1000;font-style:italic;color:#ffffff16}
.choiceGrid{display:grid;grid-template-columns:1fr 1fr;gap:6px}.choice{position:relative;display:grid;grid-template-columns:22px 1fr;align-items:center;gap:2px 7px;min-height:49px;padding:8px 9px;border:1px solid #ffffff18;background:#192431;color:#fff;text-align:left;border-radius:2px;font-weight:800}.choice b{grid-row:span 2;font-size:9px;color:#73808d}.choice span{font-size:9px;letter-spacing:.5px}.choice small{font-size:7px;color:#8995a1;font-weight:500}.choice.active{border-color:#e52a43;background:linear-gradient(105deg,#70202d,#251b24);box-shadow:inset 2px 0 var(--red)}.choice.active b{color:#ff6577}
.fieldBlock{margin-top:11px}.fieldBlock label{display:block;margin:0 0 5px;font-size:7px;letter-spacing:1.5px;font-weight:900;color:#8e9aa7}
.fieldBlock select{display:block;width:100%;height:35px;margin:0;padding:0 30px 0 10px;border:1px solid #ffffff1e;border-radius:2px;background:#101a25;color:#f3f5f7;font-size:9px;font-weight:800;letter-spacing:.35px;appearance:none;background-image:linear-gradient(45deg,transparent 50%,#aeb8c3 50%),linear-gradient(135deg,#aeb8c3 50%,transparent 50%);background-position:calc(100% - 14px) 14px,calc(100% - 10px) 14px;background-size:4px 4px;background-repeat:no-repeat}
.garageFooter{display:flex;align-items:center;justify-content:space-between;gap:12px;margin-top:auto;padding-top:14px}
#menuHint{display:flex;align-items:center;gap:9px;grid-column:auto;color:#a4afba;font-size:8px;line-height:1.4}#menuHint b,#menuHint small{display:block}#menuHint b{font-size:8px;letter-spacing:1px;color:#dfe4e9}#menuHint small{color:#7c8996;font-size:7px;margin-top:3px}.footerMark{display:grid;place-items:center;width:29px;height:29px;background:#202d3a;border-left:2px solid var(--red);font-size:8px;font-weight:1000;font-style:italic}
#start{display:flex;align-items:center;justify-content:space-between;gap:30px;min-width:205px;padding:13px 15px;border:0;border-radius:2px;background:linear-gradient(105deg,#e52a43,#b9162c);color:white;font-size:10px;font-weight:1000;letter-spacing:1.4px;box-shadow:0 7px 22px #e52a4330}#start b{font-size:19px;line-height:10px}
#pause{background:#03070bc9;backdrop-filter:blur(9px)}#pauseCard{width:min(340px,90vw);padding:24px;background:linear-gradient(145deg,#182431,#0a1119);border:1px solid #ffffff25;border-top:2px solid var(--red);border-radius:3px}#pauseCard h2{font-size:24px;font-style:italic;letter-spacing:1px;margin:0 0 15px}#pauseCard button{width:100%;margin-top:8px;padding:13px;background:#1a2734;border:1px solid #ffffff1e;color:#fff;border-radius:2px;font-size:10px;letter-spacing:1px;font-weight:900}#pauseCard button:first-of-type{background:#e52a43;border-color:#e52a43}
#ui{font-family:Inter,Roboto,Arial,sans-serif}
#raceTop{left:9px;right:9px;top:max(env(safe-area-inset-top),8px);gap:5px;align-items:stretch}
#raceTop .panel{padding:7px 10px;min-width:65px;border-radius:2px;border-top:2px solid var(--red);background:linear-gradient(145deg,#0a111bdc,#060b12d9)}
.eyebrow{font-size:7px;letter-spacing:1.6px;color:#9aa6b2}.big{font-size:clamp(17px,4vw,23px);font-style:italic;font-weight:1000}
#classification{top:66px;left:9px;width:clamp(120px,31vw,168px);padding:8px 9px;border-radius:2px;border-left:2px solid var(--red);background:linear-gradient(100deg,#09111be8,#09111bbf)}
#classification .row{grid-template-columns:18px 1fr auto;gap:5px;padding:4px 2px;font-size:9px;border-bottom:1px solid #ffffff13}
#classification .row.me{background:#e52a432b;color:#fff}.pos{font-variant-numeric:tabular-nums}
#timing{top:66px;right:9px;min-width:100px;padding:8px 10px;border-radius:2px;border-right:2px solid #e52a43;background:#09111be8;font-size:9px;line-height:1.75}
#timing b{font-variant-numeric:tabular-nums}
#trackmap{top:147px;right:12px;width:57px;height:70px;filter:drop-shadow(0 2px 5px #000)}
#centerCall{top:19%;padding:10px 18px;border:1px solid #ffffff25;border-top:2px solid var(--red);border-radius:2px;background:#07101bdc;font-style:italic;letter-spacing:2px;box-shadow:0 8px 28px #0007}
#bottomLeft{left:9px;bottom:12px;gap:6px}#speedBox{min-width:100px;padding:8px 10px;border-radius:2px;border-left:2px solid var(--red);background:#07101be8}#speed{font-size:29px;font-style:italic;font-weight:1000}#gear{font-size:20px}#rpm{height:3px;background:#3c4651}#rpm>i{background:linear-gradient(90deg,#e52a43,#f0a13a)}
#controls{right:9px;bottom:12px;gap:5px}#controls .ctrl{width:clamp(45px,12vw,62px);height:clamp(45px,12vw,62px);border:1px solid #ffffff45;border-radius:3px;background:#101c2bd9;font-size:15px;box-shadow:0 4px 14px #0005}#controls .ctrl:active,#controls .ctrl.active{background:#e52a43}#controls .pedals .ctrl{height:clamp(55px,15vw,74px);border-radius:3px;font-size:9px;letter-spacing:.5px}#controls .ctrl.brake{background:#862637d9}#controls .ctrl.gas{background:#17664fd9}
#tools{right:9px;top:48%;gap:5px}#tools .tool{padding:6px 8px;border:1px solid #ffffff22;border-radius:2px;background:#09121de8;font-size:8px;letter-spacing:.6px}
@media(max-width:700px){
 #menu{align-items:flex-start;padding:7px}
 #menuCard.garageShell{display:block;width:100%;min-height:0;max-height:none;overflow:visible;border-radius:5px}
 .garageRail{display:none}
 .garageMain{padding:13px 12px 12px;overflow:visible}
 #brand.garageHeader{padding-bottom:10px;margin-bottom:10px}
 .garageHeader strong{font-size:19px}
 .garageHero{min-height:143px;padding:15px 13px;margin-bottom:9px}
 .heroCopy{max-width:66%}.heroCopy h1{font-size:37px;margin:10px 0 7px}.heroCopy p{font-size:8px;max-width:240px}
 .heroMeta{gap:12px;margin-top:10px}.heroMeta small{font-size:6px}.heroMeta b{font-size:8px}
 .heroArt{position:absolute;right:0;width:43%;height:130px;opacity:.75}.artNumber{font-size:75px;top:0}
 .artCaption{display:none}
 .garageGrid{grid-template-columns:1fr;gap:8px}
 .garagePanel{padding:11px 11px}
 .panelHead{margin-bottom:8px}.panelHead h2{font-size:13px}
 .choice{min-height:43px;padding:6px 7px}.choice span{font-size:8px}.choice small{font-size:6px}
 .fieldBlock{margin-top:8px}.fieldBlock select{height:33px}
 .garageFooter{padding-top:10px;gap:7px}#start{min-width:146px;padding:12px 10px;gap:12px;font-size:8px}
 #menuHint{font-size:7px}.footerMark{width:25px;height:25px}
}
@media(max-width:390px){
 .heroCopy h1{font-size:32px}.heroCopy p{max-width:205px}
 .heroMeta{gap:8px}.heroMeta b{font-size:7px}
 #classification{width:112px}#classification .row{font-size:8px}
 #timing{min-width:88px;font-size:8px}
 #trackmap{top:140px;width:48px;height:60px}
 #controls .ctrl{width:43px;height:43px}#controls .pedals .ctrl{height:54px}
}
'''
if "</style>" not in html:
    raise SystemExit("Style closing tag missing")
html = html.replace("</style>", css + "\n</style>", 1)

# Ensure all UI hooks expected by the existing game controller remain present exactly once.
for required in ("id=\"modes\"", "id=\"track\"", "id=\"laps\"", "id=\"opponents\"", "id=\"cameraMode\"", "id=\"difficulty\"", "id=\"start\"", "id=\"menuHint\""):
    if html.count(required) != 1:
        raise SystemExit(f"UI contract failed: {required} count={html.count(required)}")

html_path.write_text(html, encoding="utf-8")
print(f"Apex Rush v3.0 UI layer applied to {html_path} ({html_path.stat().st_size} bytes)")
