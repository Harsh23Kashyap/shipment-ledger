"""Check seals and reproduce in isolation without replacing saved science."""
import hashlib,json,shutil,subprocess,sys,tempfile
from pathlib import Path
import numpy as np
root=Path(__file__).resolve().parent
for seal in ['seal.json','mean-control-seal.json']:
 for name,h in json.loads((root/seal).read_text()).items():assert hashlib.sha256((root/name).read_bytes()).hexdigest()==h,name
with tempfile.TemporaryDirectory() as tmp:
 target=Path(tmp)
 for name in ['data','upstream']:shutil.copytree(root/name,target/name)
 (target/'analysis').mkdir()
 for name in ['study.py','check.py','mean_control.py','mean_control_check.py','source_loader.py','source_contract.py','seal.json','mean-control-seal.json','PROTOCOL.md','SOURCE_CONTRACT_PROTOCOL.md','MEAN_CONTROL_PROTOCOL.md','requirements.txt','build_cohort.py','build_web.py']:
  shutil.copy2(root/name,target/name)
 for name in ['source_contract.py','study.py','check.py','mean_control.py','mean_control_check.py']:
  subprocess.run([sys.executable,name],cwd=target,check=True)
 diffs={}
 for filename in ['study.npz','mean-control.npz']:
  with np.load(root/'analysis'/filename) as first,np.load(target/'analysis'/filename) as fresh:
   for key in first.files:
    np.testing.assert_allclose(first[key],fresh[key],rtol=1e-10,atol=1e-10)
    diffs[f'{filename}:{key}']=float(np.max(np.abs(first[key]-fresh[key])))
 subprocess.run([sys.executable,'build_web.py'],cwd=target,check=True)
for name,h in json.loads((root/'WEBSITE_RELEASE.json').read_text()).items():assert hashlib.sha256((root/name).read_bytes()).hexdigest()==h,name
report=dict(passed=True,array_max_differences=diffs,rtol=1e-10,atol=1e-10,original_seals_and_assets_unchanged=True)
(root/'PORTABILITY_REPORT.json').write_text(json.dumps(report,indent=2)+'\n')
print(report)
