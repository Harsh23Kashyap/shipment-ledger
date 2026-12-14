"""Fingerprint browser code and bind the served runtime files."""
import hashlib,json,re
from pathlib import Path
root=Path(__file__).resolve().parent
app=root/'web/app.js'
s=app.read_text();h=hashlib.sha256((root/'web/replay.mjs').read_bytes()).hexdigest()[:12]
s=re.sub(r'replay\.mjs(?:\?v=[a-f0-9]+)?',f'replay.mjs?v={h}',s);app.write_text(s)
p=root/'web/index.html';s=p.read_text()
for name in ['app.js','style.css']:
 h=hashlib.sha256((root/'web'/name).read_bytes()).hexdigest()[:12]
 s=re.sub(re.escape(name)+r'(?:\?v=[a-f0-9]+)?',f'{name}?v={h}',s)
p.write_text(s)
(root/'WEBSITE_RELEASE.json').write_text(json.dumps({str(p.relative_to(root)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted((root/'web').rglob('*')) if p.is_file()},indent=2)+'\n')
