#!/usr/bin/env python3
from pathlib import Path
import sys

target = Path(sys.argv[1])
if not target.is_file():
    raise SystemExit(f"Gamepad HTML not found: {target}")
s = target.read_text(encoding="utf-8")

# Keep the existing lower/larger face-button layout.
original = """  #faces{position:relative;width:min(40vh,26vw);height:min(40vh,26vw)}
  #faces .btn{position:absolute;width:34%;height:34%;border-radius:50%;font-size:4.2vh}
  .triangle{left:33%;top:0;color:#3ddc97}.cross{left:33%;bottom:0;color:#4da3ff}.square{left:0;top:33%;color:#ff7ad9}.circle{right:0;top:33%;color:#ff5c5c}"""
updated = """  #faces{position:relative;width:min(50vh,31vw);height:min(50vh,31vw);transform:translateY(10vh)}
  #faces .btn{position:absolute;width:36%;height:36%;border-radius:50%;font-size:5vh}
  .triangle{left:33%;top:0;color:#3ddc97}.cross{left:33%;bottom:0;color:#4da3ff}.square{left:0;top:33%;color:#ff7ad9}.circle{right:0;top:33%;color:#ff5c5c}
  @media (max-height:600px){#faces{width:min(50vh,31vw);height:min(50vh,31vw);transform:translateY(6vh)}#faces .btn{font-size:4.8vh}}"""
if updated not in s and original in s:
    s = s.replace(original, updated, 1)

if 'id="layoutEditor"' not in s:
    css = """
  [data-custom-id]{translate:var(--move-x,0px) var(--move-y,0px);scale:var(--custom-scale,1)}
  #layoutEditor{position:fixed;inset:0 0 auto;z-index:30;display:none;flex-direction:column;align-items:center;justify-content:center;gap:.5vh;padding:1vh 3vw;height:29vh;background:linear-gradient(180deg,rgba(5,5,13,.98),rgba(5,5,13,.88),transparent);text-align:center;pointer-events:none}
  #layoutEditor.show{display:flex}
  #layoutEditor h2{margin:0;color:#b98aff;font-size:2.1vh;pointer-events:auto}
  #layoutEditor p{margin:0;color:#aeb2d4;font-size:1.45vh;pointer-events:auto}
  #layoutEditor select,#layoutEditor input{max-width:80vw;accent-color:var(--violet);pointer-events:auto}
  #layoutEditor select{background:#111127;color:#eee;border:2px solid var(--violet);border-radius:10px;padding:.45vh 1vw;font-size:1.6vh}
  #layoutEditor .editor-actions{display:flex;gap:1.5vw;flex-wrap:wrap;justify-content:center;pointer-events:auto}
  #layoutEditor .editor-btn{padding:.55vh 2vw;border:2px solid var(--violet);border-radius:12px;background:#111127;color:#eee;font-weight:800;font-size:1.55vh}
  #layoutEditor .editor-btn.primary{background:linear-gradient(100deg,#176dcc,#812bce)}
  body.editing [data-custom-id]{outline:2px dashed rgba(185,138,255,.85);outline-offset:3px;cursor:move}
  body.editing [data-custom-id].editing-selected{outline:3px solid #4da3ff;filter:drop-shadow(0 0 9px #4da3ff)}
"""
    s = s.replace('  #portrait{', css + '  #portrait{', 1)

    attrs = {
      '<div class="btn" data-b="l">':'<div class="btn" data-b="l" data-custom-id="l">',
      '<div class="btn" data-b="r">':'<div class="btn" data-b="r" data-custom-id="r">',
      '<div id="dpad">':'<div id="dpad" data-custom-id="dpad">',
      '<div id="stick">':'<div id="stick" data-custom-id="stick">',
      '<div class="btn" data-b="select">':'<div class="btn" data-b="select" data-custom-id="select">',
      '<div class="btn" data-b="start">':'<div class="btn" data-b="start" data-custom-id="start">',
      '<div class="btn" data-b="menu"':'<div class="btn" data-b="menu" data-custom-id="menu"',
      '<div id="faces">':'<div id="faces" data-custom-id="faces">',
      '<div class="btn triangle" data-b="triangle">':'<div class="btn triangle" data-b="triangle" data-custom-id="triangle">',
      '<div class="btn cross" data-b="cross">':'<div class="btn cross" data-b="cross" data-custom-id="cross">',
      '<div class="btn square" data-b="square">':'<div class="btn square" data-b="square" data-custom-id="square">',
      '<div class="btn circle" data-b="circle">':'<div class="btn circle" data-b="circle" data-custom-id="circle">'
    }
    for a,b in attrs.items():
        s=s.replace(a,b,1)

    s=s.replace('''    <div id="status">Connexion…</div>
    <div class="mid">''','''    <div id="status">Connexion…</div>
    <button id="openLayoutEditor" class="btn" type="button" aria-label="Personnaliser les touches" style="height:6vh;min-width:9vh;padding:0 2vw;border-radius:16px;font-size:2.6vh;color:#b98aff">⚙</button>
    <div class="mid">''',1)
    s=s.replace('<div id="portrait">Tournez votre iPhone en mode paysage pour utiliser la manette CHANO.</div>','''<div id="portrait">Tournez votre iPhone en mode paysage pour utiliser la manette CHANO.</div>
<div id="layoutEditor" aria-hidden="true">
  <h2>PERSONNALISER LES TOUCHES</h2>
  <p>Choisis une touche, puis fais-la glisser sur l’écran. Modifie sa taille avec le curseur.</p>
  <label for="layoutTarget">Touche à régler</label>
  <select id="layoutTarget">
    <option value="l">L</option><option value="r">R</option><option value="dpad">Croix directionnelle</option><option value="stick">Joystick</option>
    <option value="select">SELECT</option><option value="start">START</option><option value="menu">MENU · SAUVEGARDES</option>
    <option value="faces">Groupe des 4 boutons</option><option value="triangle">Triangle</option><option value="cross">Croix</option><option value="square">Carré</option><option value="circle">Rond</option>
  </select>
  <label for="layoutSize">Taille : <span id="layoutSizeValue">100 %</span></label>
  <input id="layoutSize" type="range" min="60" max="160" value="100">
  <div class="editor-actions"><button class="editor-btn primary" id="saveLayout" type="button">ENREGISTRER</button><button class="editor-btn" id="resetLayout" type="button">RÉINITIALISER</button><button class="editor-btn" id="closeLayout" type="button">RETOUR</button></div>
</div>''',1)

    js = """
  var editMode=false, selectedCustom=null, dragCustom=null, dragStart=null;
  var editor=document.getElementById('layoutEditor'), targetSelect=document.getElementById('layoutTarget'), sizeRange=document.getElementById('layoutSize'), sizeValue=document.getElementById('layoutSizeValue');
  var customElements=Array.from(document.querySelectorAll('[data-custom-id]')), customState={};
  try{customState=JSON.parse(localStorage.getItem('chano-gamepad-layout-v1')||'{}')||{};}catch(e){customState={};}
  function applyCustomState(){customElements.forEach(function(el){var v=customState[el.dataset.customId]||{x:0,y:0,size:1};el.style.setProperty('--move-x',(v.x||0)+'px');el.style.setProperty('--move-y',(v.y||0)+'px');el.style.setProperty('--custom-scale',String(v.size||1));});}
  function saveCustomState(){try{localStorage.setItem('chano-gamepad-layout-v1',JSON.stringify(customState));}catch(e){}}
  function selectCustom(id){selectedCustom=id;targetSelect.value=id;customElements.forEach(function(el){el.classList.toggle('editing-selected',el.dataset.customId===id);});var v=customState[id]||{x:0,y:0,size:1};sizeRange.value=Math.round((v.size||1)*100);sizeValue.textContent=sizeRange.value+' %';}
  function openEditor(){editMode=true;document.body.classList.add('editing');editor.classList.add('show');editor.setAttribute('aria-hidden','false');selectCustom(targetSelect.value||'dpad');}
  function closeEditor(){editMode=false;dragCustom=null;document.body.classList.remove('editing');editor.classList.remove('show');editor.setAttribute('aria-hidden','true');customElements.forEach(function(el){el.classList.remove('editing-selected');});saveCustomState();}
  document.getElementById('openLayoutEditor').addEventListener('click',openEditor);
  document.getElementById('saveLayout').addEventListener('click',function(){saveCustomState();closeEditor();});
  document.getElementById('closeLayout').addEventListener('click',closeEditor);
  document.getElementById('resetLayout').addEventListener('click',function(){customState={};applyCustomState();saveCustomState();selectCustom(selectedCustom||'dpad');});
  targetSelect.addEventListener('change',function(){selectCustom(targetSelect.value);});
  sizeRange.addEventListener('input',function(){if(!selectedCustom)return;var v=customState[selectedCustom]||{x:0,y:0,size:1};v.size=Number(sizeRange.value)/100;customState[selectedCustom]=v;sizeValue.textContent=sizeRange.value+' %';applyCustomState();});
  customElements.forEach(function(el){
    el.addEventListener('pointerdown',function(e){if(!editMode)return;e.preventDefault();e.stopImmediatePropagation();selectCustom(el.dataset.customId);dragCustom=el;dragStart={x:e.clientX,y:e.clientY,base:customState[el.dataset.customId]||{x:0,y:0,size:1}};el.setPointerCapture(e.pointerId);});
    el.addEventListener('pointermove',function(e){if(!editMode||dragCustom!==el||!dragStart)return;e.preventDefault();var v=customState[el.dataset.customId]||{x:0,y:0,size:1};v.x=dragStart.base.x+(e.clientX-dragStart.x);v.y=dragStart.base.y+(e.clientY-dragStart.y);customState[el.dataset.customId]=v;applyCustomState();});
    function endDrag(){if(dragCustom===el){dragCustom=null;dragStart=null;saveCustomState();}}
    el.addEventListener('pointerup',endDrag);el.addEventListener('pointercancel',endDrag);el.addEventListener('lostpointercapture',endDrag);
  });
  applyCustomState();
"""
    s=s.replace('  function press(name, on){',js+'\n  function press(name, on){',1)
    s=s.replace("el.addEventListener('pointerdown', function(e){ e.preventDefault(); pid = e.pointerId;", "el.addEventListener('pointerdown', function(e){ if(editMode)return; e.preventDefault(); pid = e.pointerId;",1)
    s=s.replace("dpad.addEventListener('pointerdown', function(e){ e.preventDefault();", "dpad.addEventListener('pointerdown', function(e){ if(editMode)return; e.preventDefault();",1)
    s=s.replace("dpad.addEventListener('pointermove', function(e){ if (e.pointerId === dpid) dpadUpdate(e); });", "dpad.addEventListener('pointermove', function(e){ if (!editMode && e.pointerId === dpid) dpadUpdate(e); });",1)
    s=s.replace("stick.addEventListener('pointerdown', function(e){ e.preventDefault();", "stick.addEventListener('pointerdown', function(e){ if(editMode)return; e.preventDefault();",1)
    s=s.replace("stick.addEventListener('pointermove', function(e){ if (e.pointerId === spid) {", "stick.addEventListener('pointermove', function(e){ if (!editMode && e.pointerId === spid) {",1)

target.write_text(s, encoding="utf-8")
print("Gamepad customizer applied.")
