"""Independent source-scored controls for the browser's pure arithmetic module."""
import json
from pathlib import Path
import numpy as np
import pandas as pd
from source_loader import load

ROOT=Path(__file__).resolve().parent

def main():
    worlds=json.loads((ROOT/'data/worlds.json').read_text())
    with np.load(ROOT/'analysis/study.npz') as f:trace=f['trace']
    _,_,scorer,_=load()
    # Fixed first and last cases per released pattern and all three regimes,
    # plus first/last stress. Selection depends on metadata, never profit.
    chosen=[]
    for pattern in sorted(set(w['pattern'] for w in worlds[:720])):
        for lead in [0,2,4]:
            ix=[i for i in range(720) if worlds[i]['pattern']==pattern and worlds[i]['promised']==lead]
            chosen.extend([ix[0],ix[-1]])
    chosen.extend([720,767])
    fixtures=[]
    for i in chosen:
        w=worlds[i]
        for method in [0,1]:
            original=trace[i,method,:,5].astype(int).tolist()
            for period in [0,24,49]:
                for quantity in [0,original[period]+7]:
                    orders=original.copy();orders[period]=quantity
                    test=pd.DataFrame({'demand_x':w['demand'],'lead_time_x':[float('inf') if lead<0 else lead for lead in w['lead']],'profit_x':[w['p']]*50,'holding_cost_x':[w['h']]*50})
                    result=scorer.simulate_and_score(pd.DataFrame({'period':range(1,51),'order_quantity':orders}),test,'x')
                    fixtures.append(dict(world=dict(demand=w['demand'],lead=w['lead'],p=w['p'],h=w['h']),orders=orders,profit=result['total_reward'],normalized_reward=result['normalized_reward'],service=result['service_level']))
    (ROOT/'analysis/replay-fixtures.json').write_text(json.dumps(fixtures,separators=(',',':'))+'\n')
    print('Source-scored retrospective fixtures',len(fixtures))

if __name__=='__main__':main()
