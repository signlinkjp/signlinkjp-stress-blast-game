"""Build offline HTML and synchronize both native shells. No external runtime requests."""
from pathlib import Path
import base64,json,subprocess,shutil,hashlib
from refine_D7_digits import refine_assets
R=Path(__file__).resolve().parents[1];A=R/'assets'
# Regenerate every platform icon from the approved D8.1 starfield artwork before embedding web assets.
subprocess.run(['python3',str(R/'tools/icons.py')],check=True)
def data(name,mime='image/jpeg'):return 'data:'+mime+';base64,'+base64.b64encode((A/name).read_bytes()).decode()
ffmpeg=shutil.which('ffmpeg')
audio={}
for name,src in [('impact','lowFrequency_explosion_000.ogg'),('tail','laserLarge_001.ogg'),('debris','explosionCrunch_002.ogg'),('charge','forceField_001.ogg'),('launch','laserLarge_003.ogg'),('impact2','lowFrequency_explosion_001.ogg'),('crunch','explosionCrunch_004.ogg'),('metal','impactMetal_003.ogg'),('release','spaceEngineLow_002.ogg'),('surge','forceField_004.ogg'),('shatter','explosionCrunch_001.ogg'),('plasma','laserLarge_004.ogg')]:
 p=A/'audio'/f'{name}.wav'
 if ffmpeg:
  subprocess.run([ffmpeg,'-y','-loglevel','error','-i',str(A/'audio/kenney/Audio'/src),'-ac','1','-ar','48000','-af','afade=t=out:st=1.8:d=0.2','-t','2',str(p)],check=True)
 elif not p.exists():
  raise SystemExit(f'{p} is missing and ffmpeg is not installed: unpack the WAV assets or install ffmpeg')
 audio[name]=base64.b64encode(p.read_bytes()).decode()
# The beam SFX pack the user supplied (2026-12-14): a curated, mono 44.1 kHz subset, already
# encoded, so it is embedded as-is. The rest of the 20 files stays in the workspace.
for name in ['cannon_charge','cannon_fire','cannon_fire2','cannon_blast','laser','beam_gun','thunder']:
 p=A/'audio'/f'{name}.mp3'
 if not p.exists():
  raise SystemExit(f'{p} is missing: restore the supplied SFX pack')
 audio[name]=base64.b64encode(p.read_bytes()).decode()
refined_mesh, refined_fallback, refinement_report = refine_assets(A/'hand_d7_mesh.json')
print('D7 digit refinement',json.dumps(refinement_report,sort_keys=True))
assets=dict(atlas=data('planet_atlas_d5.jpg'),sky=data('sky_d7.jpg'),clouds=data('clouds_d4.jpg'),night=data('night_d4.jpg'),earth=data('earth_real.png','image/png'),handFallback='data:image/png;base64,'+base64.b64encode(refined_fallback).decode(),handMesh=refined_mesh,handPhoto=data('hand_d8.webp','image/webp'),audio=audio,
 icons={'192':data('icon-192.png','image/png'),'180':data('icon-180.png','image/png')})
s=(R/'src/index.template.html').read_text().replace('/* ASSETS_C */','const C_ASSETS='+json.dumps(assets,separators=(',',':'))+';')
for marker,name in [('PLANET_MESH_D','planet-mesh.js'),('CRAFT_MESH_D','craft-mesh.js'),('HAND_BAKE_D','hand-bake.js'),('RENDERER_C','renderer.js'),('HAND_SHADER_C','hand-shader.glsl'),('AUDIO_EXTRA_C','audio-extra.js')]:s=s.replace('/* '+marker+' */',(R/'src'/name).read_text())
s=s.replace('/* HAND_SHADER_C */',(R/'src/hand-shader.glsl').read_text())
s=s.replace('追加音源の出典は同梱ライセンス一覧参照。','Sci-fi Sounds by Kenney — CC0 1.0<br>https://kenney.nl/assets/sci-fi-sounds<br>https://creativecommons.org/publicdomain/zero/1.0/<br>WAV化・長さ調整・立体定位追加。')
(R/'index.html').write_text(s)
subprocess.run(['python3',str(R/'native/sync_assets.py')],check=True)
print('Built',len(s.encode()),'bytes SHA256',hashlib.sha256(s.encode()).hexdigest())
