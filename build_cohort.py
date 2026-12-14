"""Validate all pinned released synthetic inputs; create fixed late-arrival stresses."""
import csv
import hashlib
import json
from collections import Counter
from pathlib import Path

ROOT=Path(__file__).resolve().parent
SOURCE=ROOT/'sources/benchmark-checkout/benchmark/synthetic_trajectory'

def main():
    worlds=[];files=[]
    for path in sorted(SOURCE.rglob('test.csv')):
        folder=path.parent;rel=str(folder.relative_to(SOURCE))
        with path.open() as f:test=list(csv.DictReader(f))
        with (folder/'train.csv').open() as f:train=list(csv.DictReader(f))
        assert len(test)==50 and len(train)==5,rel
        columns=[c for c in test[0] if c.startswith('demand_')];assert len(columns)==1
        item=columns[0][len('demand_'):]
        demand=[int(float(r[f'demand_{item}'])) for r in test]
        history=[int(float(r[f'demand_{item}'])) for r in train]
        assert all(v>=0 for v in demand+history)
        p=[float(r[f'profit_{item}']) for r in test];h=[float(r[f'holding_cost_{item}']) for r in test]
        assert len(set(p))==len(set(h))==1 and p[0]>0 and h[0]>0
        lead=[-1 if str(r[f'lead_time_{item}']).lower()=='inf' else int(float(r[f'lead_time_{item}'])) for r in test]
        regime=rel.split('/')[0]
        promised={'lead_time_0':0,'lead_time_4':4,'lead_time_stochastic':2}[regime]
        assert set(lead)<=(set([promised]) if promised!=2 else set([1,2,3,-1]))
        cluster=hashlib.sha256(json.dumps([history,demand],separators=(',',':')).encode()).hexdigest()
        case=dict(id=f'B{len(worlds):03d}',kind='released_synthetic',source_case=rel,item_id=item,pattern=rel.split('/')[1],train=history,demand=demand,lead=lead,p=p[0],h=h[0],promised=promised,cluster=cluster)
        worlds.append(case)
        for raw in [folder/'train.csv',path]:files.append(dict(path=str(raw.relative_to(SOURCE)),bytes=raw.stat().st_size,sha256=hashlib.sha256(raw.read_bytes()).hexdigest()))
    assert len(worlds)==720
    counts=Counter(w['promised'] for w in worlds);assert counts=={0:240,2:240,4:240},counts
    stationary=[w for w in worlds if w['promised']==4 and w['pattern'].startswith('p01_')]
    assert len(stationary)==24
    for w in stationary:
        for delay in [8,12]:
            new={**w,'id':f'D{len(worlds)-720:02d}','kind':'authored_late_arrival_stress','lead':[delay]*50,'authored_modification':f'All realized lead times changed from4to{delay}; promised remains4. Other inputs unchanged.'}
            worlds.append(new)
    assert len(worlds)==768
    (ROOT/'data/worlds.json').write_text(json.dumps(worlds,indent=2)+'\n')
    meta=dict(pin='62b1f1162f19a41d428d47c6cd4ca431f098f6f3',released=720,authored_stress=48,source_csv_count=len(files),source_files=files,released_unique_demand_clusters=len(set(w['cluster'] for w in worlds[:720])),primary_stochastic_unique_clusters=len(set(w['cluster'] for w in worlds[:720] if w['promised']==2)))
    (ROOT/'data/input-manifest.json').write_text(json.dumps(meta,indent=2)+'\n')
    print({k:v for k,v in meta.items() if k!='source_files'})

if __name__=='__main__':main()
