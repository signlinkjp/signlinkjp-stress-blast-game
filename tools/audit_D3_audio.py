from pathlib import Path
import subprocess,json,hashlib
from concurrent.futures import ThreadPoolExecutor
R=Path(__file__).resolve().parents[1];files=sorted((R/'assets/audio/kenney/Audio').glob('*.ogg'))
def check(p):
 cmd=['ffprobe','-v','error','-show_entries','format=duration:stream=codec_name,sample_rate,channels','-of','json',str(p)];r=subprocess.run(cmd,capture_output=True,text=True);return {'path':str(p.relative_to(R)),'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'probe_ok':r.returncode==0,'metadata':json.loads(r.stdout) if r.returncode==0 else r.stderr}
with ThreadPoolExecutor(max_workers=4) as ex: results=list(ex.map(check,files))
(R/'evidence/D3_audio_inventory.json').write_text(json.dumps({'count':len(results),'probe_ok':sum(x['probe_ok'] for x in results),'files':results},indent=2));print(len(results),sum(x['probe_ok'] for x in results))
