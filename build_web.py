"""Project checked trajectories into case groups and source-bound aggregate views."""
import json
from pathlib import Path
import numpy as np

ROOT=Path(__file__).resolve().parent
OUT=ROOT/'web'
METHODS=['baseline','envelope6','rolling10','rolling10_envelope6','envelope12','helper_information','mean_flow']

def clean(x):
    if isinstance(x,dict):return {k:clean(v) for k,v in x.items()}
    if isinstance(x,list):return [clean(v) for v in x]
    if isinstance(x,float):return int(x) if x.is_integer() else float(format(x,'.12g'))
    return x

def main():
    OUT.mkdir(exist_ok=True)
    worlds=json.loads((ROOT/'data/worlds.json').read_text())
    with np.load(ROOT/'analysis/study.npz') as f:trace=f['trace'];score=f['score']
    with np.load(ROOT/'analysis/mean-control.npz') as f:mt=f['trace'];ms=f['score']
    traces=np.concatenate([trace,mt[:,None,:,:]],axis=1);scores=np.concatenate([score,ms[:,None,:]],axis=1)
    bags={};index=[]
    for i,w in enumerate(worlds):
        group='stress' if w['kind']!='released_synthetic' else w['pattern'].split('_')[0]
        row={**w,'methods':{name:dict(trace=traces[i,mi].tolist(),score=scores[i,mi].tolist()) for mi,name in enumerate(METHODS)}}
        bags.setdefault(group,[]).append(clean(row))
        index.append(dict(id=w['id'],group=group,pattern=w['pattern'],kind=w['kind'],promised=w['promised'],p=w['p'],h=w['h'],source_case=w['source_case'],delta=float(scores[i,1,2]-scores[i,0,2])))
    for name,rows in bags.items():(OUT/f'{name}.json').write_text(json.dumps(rows,separators=(',',':'))+'\n')
    sets=[('stochastic',[i for i in range(720) if worlds[i]['promised']==2]),('all_released',list(range(720))),('immediate',[i for i in range(720) if worlds[i]['promised']==0]),('fixed4',[i for i in range(720) if worlds[i]['promised']==4]),('late8',[i for i in range(720,768) if worlds[i]['lead'][0]==8]),('late12',[i for i in range(720,768) if worlds[i]['lead'][0]==12])]
    groups={name:dict(cases=len(ix),means={m:float(scores[ix,mi,2].mean()) for mi,m in enumerate(METHODS)},raw_profit={m:float(scores[ix,mi,0].mean()) for mi,m in enumerate(METHODS)}) for name,ix in sets}
    overview=dict(cases=index,methods=METHODS,groups=groups,primary=json.loads((ROOT/'analysis/summary.json').read_text())['primary'],bootstrap_interval=json.loads((ROOT/'analysis/summary.json').read_text())['descriptive_cluster_bootstrap_interval'],source_contract=json.loads((ROOT/'analysis/source-contract.json').read_text()),precision='12 significant digits; integer trace values preserved exactly; full float64 research arrays in repository',columns=json.loads((ROOT/'analysis/summary.json').read_text())['trace_columns'])
    (OUT/'overview.json').write_text(json.dumps(clean(overview),separators=(',',':'))+'\n')
    for group,rows in bags.items():
        projected=json.loads((OUT/f'{group}.json').read_text())
        for row in projected:
            wi=next(i for i,w in enumerate(worlds) if w['id']==row['id'])
            for mi,m in enumerate(METHODS):
                np.testing.assert_allclose(row['methods'][m]['trace'],traces[wi,mi],rtol=1e-10,atol=1e-10)
                np.testing.assert_allclose(row['methods'][m]['score'],scores[wi,mi],rtol=1e-10,atol=1e-10)
    report=dict(passed=True,worlds=768,arms=7,episodes=5376,period_rows=268800,group_files=len(bags),precision=overview['precision'])
    (ROOT/'analysis/web-projection-check.json').write_text(json.dumps(report,indent=2)+'\n')
    print(report)

if __name__=='__main__':main()
