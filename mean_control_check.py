"""Independent rational order rule and ledger, plus unchanged upstream scorer."""
import json
from pathlib import Path
import numpy as np
import pandas as pd
from source_loader import load

ROOT=Path(__file__).resolve().parent

def main():
    worlds=json.loads((ROOT/'data/worlds.json').read_text())
    with np.load(ROOT/'analysis/mean-control.npz') as f:traces=f['trace'];scores=f['score']
    assert traces.shape==(768,50,11) and scores.shape==(768,4)
    _,_,scorer,_=load()
    for i,w in enumerate(worlds):
        on=0;scheduled={};lost=0;previous=[]
        for t,r in enumerate(traces[i]):
            hist=w['train']+w['demand'][:t]
            quotient,remainder=divmod(sum(hist),len(hist));q=quotient+bool(remainder)
            assert q==r[5]
            pending=sum(scheduled.values())+lost
            np.testing.assert_array_equal(r[:5],[on,pending,pending,pending,sum(previous[-6:])])
            lead=w['lead'][t]
            if lead<0:lost+=q
            else:scheduled[t+lead]=scheduled.get(t+lead,0)+q
            arrived=scheduled.pop(t,0);sales=min(on+arrived,w['demand'][t]);on+=arrived-sales
            reward=w['p']*sales-w['h']*on
            np.testing.assert_allclose(r[6:],[arrived,w['demand'][t],sales,on,reward],rtol=1e-9,atol=1e-9)
            previous.append(q)
        df=pd.DataFrame({'demand_x':w['demand'],'lead_time_x':[float('inf') if x<0 else x for x in w['lead']],'profit_x':[w['p']]*50,'holding_cost_x':[w['h']]*50})
        orders=pd.DataFrame({'period':range(1,51),'order_quantity':traces[i,:,5]})
        actual=scorer.simulate_and_score(orders,df,'x')
        np.testing.assert_allclose(scores[i],[actual['total_reward'],actual['total_reward']/actual['perfect_foresight'],actual['normalized_reward'],actual['service_level']],rtol=1e-9,atol=1e-9)
    (ROOT/'analysis/mean-control-check.json').write_text(json.dumps(dict(passed=True,episodes=768,periods=38400,source_score_replays=768,scope='Separate pre-inspection flow control; does not modify original primary'),indent=2)+'\n')
    print('Independentflowcontrolcheckpassed')

if __name__=='__main__':main()
