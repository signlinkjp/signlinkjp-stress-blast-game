"""Re-fetch known original assets with SHA-256 validation; no speculative license inference."""
from pathlib import Path
import json,hashlib,urllib.request
R=Path(__file__).resolve().parents[1]
extra={
'assets/originals/hand-ply.7z':'https://prod-cdn.artec3d.com/content-hub-3dmodels/hand-ply.7z?VersionId=dpiGMk34fv5g.2GjC3Ug__Rwflh3B12W',
'assets/originals/kenney_scifi.zip':'https://opengameart.org/sites/default/files/sci-fi_sounds.zip'}
for row in json.loads((R/'licenses/asset-manifest.json').read_text()):
 if not row['file'].startswith('assets/originals/') or row['status']!='downloaded':continue
 target=R/row['file'];expected=row['sha256']
 if target.exists() and hashlib.sha256(target.read_bytes()).hexdigest()==expected:print('verified',target.name);continue
 url=row.get('url') or extra[row['file']]
 data=urllib.request.urlopen(url,timeout=90).read()
 if hashlib.sha256(data).hexdigest()!=expected:raise RuntimeError('Source changed; review license/content before accepting '+target.name)
 target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(data);print('downloaded and verified',target.name)
