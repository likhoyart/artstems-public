"""Build the public Pages directory from the player and verified Google Drive packs."""
from pathlib import Path
import hashlib
import json
import re
import shutil
import subprocess
import tempfile

root = Path(__file__).resolve().parent
site = root / '_site'
site.mkdir(exist_ok=True)
for path in [root / 'index.html', root / 'THIRD-PARTY-NOTICES.txt', root / 'tutorial-030.mp4', root / 'tutorial-030.gif', root / 'tutorial-music-030.mp3', *root.glob('*.bin')]:
    shutil.copyfile(path, site / path.name)
# Public release 032. The original 031 source is deliberately retained; build the
# release HTML reproducibly and abort if the expected source has changed.
player_path = site / 'index.html'
player = player_path.read_text(encoding='utf-8')
for before, after in [
    ("content=\"artstems-public-031\"", "content=\"artstems-public-032\""),
    ("html[data-opening=waiting] :is(#brand,#case-next,.dock,#credit){opacity:0}\nhtml[data-opening=ui] #brand{animation:opening-logo .5s ease-in-out both}\nhtml[data-opening=ui] :is(#case-next,.dock,#credit){animation:opening-ui .5s .5s ease-in-out both}\nhtml[data-opening] #stage{visibility:hidden}\nhtml[data-opening=light] #stage.opening-frame.orbit-on,html[data-opening=front] #stage{visibility:visible}\nhtml[data-opening=front] #stage{animation:opening-front 1.3s ease-in-out both}\n@media(prefers-reduced-motion:reduce){html[data-opening] :is(#brand,#case-next,.dock,#credit,#stage){opacity:1;visibility:visible;animation:none}}", "html[data-opening=waiting] #brand{opacity:0}\nhtml[data-opening]:not([data-opening=ui]) :is(#case-next,.dock,#credit){opacity:0;visibility:hidden}\nhtml[data-opening] :is(#case-next,.dock,#credit,#stage){pointer-events:none}\nhtml[data-opening=ui] :is(#case-next,.dock,#credit){animation:opening-ui .5s ease-in-out both}\nhtml[data-opening] #stage{visibility:hidden}\nhtml[data-opening=light] #stage.opening-frame.orbit-on,html[data-opening=front] #stage,html[data-opening=ui] #stage{visibility:visible}\nhtml[data-opening=front] #stage{animation:opening-front 1.3s ease-in-out both}\n@media(prefers-reduced-motion:reduce){html[data-opening=ui] :is(#case-next,.dock,#credit),html[data-opening=front] #stage{animation:none}}"),
    ("html[data-opening] #tutorial-replay{visibility:hidden}", "html[data-opening]:not([data-opening=ui]) #tutorial-replay{visibility:hidden}"),
    ("<button id=\"case-next\" type=\"button\"", "<button id=\"case-next\" inert type=\"button\""),
    ("<div id=\"stage\" role=\"group\"", "<div id=\"stage\" inert role=\"group\""),
    ("<section class=\"dock\" aria-label=\"Playback\">", "<section class=\"dock\" inert aria-label=\"Playback\">"),
    ("<footer id=\"credit\">", "<footer id=\"credit\" inert>"),
    ("$('play').onclick=()=>playing?pause():start();", "$('play').onclick=()=>{if(!document.documentElement.dataset.opening)playing?pause():start()};"),
    ("if(e.code==='Space'&&!e.repeat&&!e.target.closest('button,input')&&song&&!job)", "if(!document.documentElement.dataset.opening&&e.code==='Space'&&!e.repeat&&!e.target.closest('button,input')&&song&&!job)"),
    ("const duration=pass&&!pass.entering?lightOutMs:lightInMs;", "const duration=pass?(pass.entering?lightInMs:lightOutMs):openingLightMs;"),
    ("const lightInMs=1300,lightOutMs=320;", "const openingLightMs=1300,lightInMs=2600,lightOutMs=640;"),
    ("status('Front view · 3D unavailable')}\n }\n loadAssembly();", "status('Front view · 3D unavailable')}\n  finally{window.dispatchEvent(new Event('opening-assembly-settled'))}\n }\n loadAssembly();"),
    ("canvas.addEventListener('webglcontextlost',e=>{e.preventDefault();lost=true;finishCaseFade();settle();sync()});canvas.addEventListener('webglcontextrestored',()=>{lost=false;lastW=0;sync()});", "canvas.addEventListener('webglcontextlost',e=>{e.preventDefault();lost=true;finishCaseFade();settle();sync();window.dispatchEvent(new Event('opening-context-lost'))});canvas.addEventListener('webglcontextrestored',()=>{lost=false;lastW=0;sync();window.dispatchEvent(new Event('opening-assembly-settled'))});"),
    ("if(document.documentElement.dataset.opening)window.dispatchEvent(new Event('opening-lit'));", "if(document.documentElement.dataset.opening)return;"),
    ("function playOpening(){\n const root=document.documentElement,dock=document.querySelector('.dock');\n const reduced=matchMedia('(prefers-reduced-motion: reduce)');\n let fallbackTimer=0,frame=0;\n function finish(){\n  clearTimeout(fallbackTimer);cancelAnimationFrame(frame);\n  delete root.dataset.opening;\n  dock.removeEventListener('animationend',onInterface);\n  stageNode.removeEventListener('animationend',onFront);\n  for(const name of ['pointerdown','keydown','pagehide'])window.removeEventListener(name,finish,true);\n  document.removeEventListener('visibilitychange',onVisibility);\n  reduced.removeEventListener?.('change',finish);\n  window.removeEventListener('opening-lit',finish);\n  orbit?.finishOpening();\n }\n function onVisibility(){if(document.hidden)finish()}\n function fallback(){\n  if(root.dataset.opening!=='light')return;\n  root.dataset.opening='front';\n }\n function onFront(e){if(e.animationName==='opening-front')finish()}\n function onInterface(e){\n  if(e.target!==dock||e.animationName!=='opening-ui')return;\n  root.dataset.opening='light';\n  if(!orbit||stageNode.dataset.noAssembly)fallback();\n  else{\n   orbit.invalidate();\n   fallbackTimer=setTimeout(()=>{if(!orbit.enabled)fallback()},3500);\n  }\n }\n if(reduced.matches||document.hidden){finish();return}\n for(const name of ['pointerdown','keydown','pagehide'])window.addEventListener(name,finish,true);\n document.addEventListener('visibilitychange',onVisibility);\n reduced.addEventListener?.('change',finish);\n dock.addEventListener('animationend',onInterface);\n stageNode.addEventListener('animationend',onFront);\n window.addEventListener('opening-lit',finish);\n frame=requestAnimationFrame(()=>{root.dataset.opening='ui'});\n}", "function playOpening(){\n const root=document.documentElement,dock=document.querySelector('.dock');\n const controls=[dock,$('case-next'),$('credit'),stageNode];\n if(root.dataset.opening!=='waiting'||playOpening.started)return;\n playOpening.started=true;\n const motion=matchMedia('(prefers-reduced-motion: reduce)');\n let frame=0,uiTimer=0,frontTimer=0,contextLost=false,finished=false;\n function finish(){\n  if(finished||root.dataset.opening!=='ui')return;\n  finished=true;\n  cancelAnimationFrame(frame);clearTimeout(uiTimer);clearTimeout(frontTimer);\n  delete root.dataset.opening;\n  for(const node of controls)node.removeAttribute('inert');\n  dock.removeEventListener('animationend',onInterface);\n  stageNode.removeEventListener('animationend',onFront);\n  window.removeEventListener('opening-lit',onLit);\n  window.removeEventListener('opening-assembly-settled',beginModel);\n  window.removeEventListener('opening-context-lost',onContextLost);\n  document.removeEventListener('visibilitychange',onVisibility);\n  motion.removeEventListener?.('change',onMotion);\n }\n function reveal(){\n  if(finished||root.dataset.opening==='ui')return;\n  clearTimeout(frontTimer);\n  root.dataset.opening='ui';\n  orbit?.finishOpening();\n  if(motion.matches)finish();\n  else uiTimer=setTimeout(finish,550);\n }\n function afterPaint(){\n  cancelAnimationFrame(frame);\n  frame=requestAnimationFrame(()=>{frame=0;reveal()});\n }\n function fallback(){\n  if(root.dataset.opening==='ui'||root.dataset.opening==='front'||finished)return;\n  root.dataset.opening='front';\n  orbit?.finishOpening();\n  if(motion.matches)afterPaint();\n  else frontTimer=setTimeout(afterPaint,1400);\n }\n function beginModel(){\n  if(document.hidden||root.dataset.opening!=='waiting')return;\n  if(!orbit||stageNode.dataset.noAssembly||contextLost){fallback();return}\n  if(!orbit.enabled)return;\n  if(motion.matches){root.dataset.opening='front';orbit.paintCase();afterPaint();return}\n  root.dataset.opening='light';\n  orbit.invalidate();\n }\n function onLit(){\n  if(root.dataset.opening==='light')afterPaint();\n }\n function onFront(e){\n  if(e.target===stageNode&&e.animationName==='opening-front')afterPaint();\n }\n function onInterface(e){\n  if(e.target===dock&&e.animationName==='opening-ui')finish();\n }\n function onContextLost(){\n  contextLost=true;\n  if(root.dataset.opening==='waiting'||root.dataset.opening==='light')fallback();\n }\n function onVisibility(){\n  if(document.hidden)return;\n  if(root.dataset.opening==='waiting')beginModel();\n  else if(root.dataset.opening==='light')orbit?.invalidate();\n  else if(root.dataset.opening==='front'&&motion.matches)afterPaint();\n }\n function onMotion(){\n  if(!motion.matches)return;\n  if(root.dataset.opening==='waiting')beginModel();\n  else if(root.dataset.opening==='light'){root.dataset.opening='front';orbit?.finishOpening();orbit?.paintCase();afterPaint()}\n  else if(root.dataset.opening==='front')afterPaint();\n  else if(root.dataset.opening==='ui')finish();\n }\n dock.addEventListener('animationend',onInterface);\n stageNode.addEventListener('animationend',onFront);\n window.addEventListener('opening-lit',onLit);\n window.addEventListener('opening-assembly-settled',beginModel);\n window.addEventListener('opening-context-lost',onContextLost);\n document.addEventListener('visibilitychange',onVisibility);\n motion.addEventListener?.('change',onMotion);\n beginModel();\n}"),
]:
    if player.count(before) != 1:
        raise ValueError('Release 032 patch mismatch: ' + before[:90])
    player = player.replace(before, after, 1)
player_path.write_text(player, encoding='utf-8')
print('artstems-public-032: model-first opening and 2x case light transition', flush=True)
model_name = 'speaker-case-9e229915bf.bin'
model = b''.join((root / (model_name + '.part' + str(i))).read_bytes() for i in range(2))
if hashlib.sha256(model).hexdigest() != '9e229915bf2d22f1c0258da3cff207ba3ad5e513cc48b98f2727c0c9e446c3ca':
    raise ValueError('Unexpected model content')
(site / model_name).write_bytes(model)
catalog = json.loads(re.search(r'<script type="application/json" id="recordings">(.*?)</script>', (site/'index.html').read_text(), re.S)[1])
sources = json.loads((root / 'library-source.json').read_text())
if {track['id'] for track in catalog} != set(sources):
    raise ValueError('Catalog and source manifest differ')
with tempfile.TemporaryDirectory() as work:
    for track in catalog:
        slug = track['id']
        source = sources[slug]
        url = 'https://drive.usercontent.google.com/download?export=download&confirm=t&id=' + source['fileId']
        pack = Path(work) / 'recording.zip'
        subprocess.run(['curl', '--fail', '--location', '--silent', '--show-error', '--retry', '3', '--max-time', '240', '--output', str(pack), url], check=True)
        with pack.open('rb') as stream:
            if hashlib.file_digest(stream, 'sha256').hexdigest() != source['sha256']:
                raise ValueError('Unexpected Google Drive content for ' + slug)
            dest = site / 'music' / slug
            dest.mkdir(parents=True, exist_ok=True)
            for i, entries in enumerate(track['blocks']):
                start = entries[0][0]
                end = sum(entries[-1])
                stream.seek(start)
                block = stream.read(end - start)
                if len(block) != end - start or any(block[offset-start:offset-start+4] != b'fLaC' for offset, size in entries):
                    raise ValueError(f'Invalid audio in {slug} segment {i}')
                (dest / f'{i}.bin').write_bytes(block)
        print(f"{track['title']}: verified and packaged {len(track['blocks'])} segments", flush=True)
