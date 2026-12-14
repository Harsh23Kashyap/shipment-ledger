"""Separate arrival ledger, score replay and released-helper compatibility."""
import contextlib
import json
import math
import statistics
from pathlib import Path
import numpy as np
import pandas as pd
from source_loader import load

ROOT=Path(__file__).resolve().parent
METHODS=['baseline','envelope6','rolling10','rolling10_envelope6','envelope12','helper_information']

class Quiet:
    def write(self,text):return len(text)
    def flush(self):pass

class HelperBaseline:
    def __init__(self,Agent,w):
        self.history=list(w['train'])
        self.agent=Agent({'x':dict(lead_time=w['promised'],profit=w['p'],holding_cost=w['h'])},{'x':list(self.history)},policy='capped')
    def get_order(self,**state):
        if state['period']>1:self.history.append(int(state['previous_demand']))
        self.agent.initial_samples={'x':list(self.history)}
        self.agent.observed_demands={'x':[]}
        return self.agent._calculate_order('x',int(state['on_hand_inventory']+state['in_transit_total']))['order']

def frame(world):
    return pd.DataFrame({'demand_x':world['demand'],'lead_time_x':[float('inf') if x<0 else x for x in world['lead']],'profit_x':[world['p']]*50,'holding_cost_x':[world['h']]*50,'exact_dates_x':[f'P{i+1}' for i in range(50)]})

def main():
    worlds=json.loads((ROOT/'data/worlds.json').read_text())
    with np.load(ROOT/'analysis/study.npz') as archive:
        trace=archive['trace'];score=archive['score']
    assert trace.shape==(768,6,50,11) and score.shape==(768,6,4)
    assert np.isfinite(trace).all() and np.isfinite(score).all()
    assert np.all(trace[:,:,:,5]>=0) and np.all(trace[:,:,:,5]==np.floor(trace[:,:,:,5]))
    _,helper,scorer,Agent=load()
    phi=statistics.NormalDist()
    max_state_error=0.;max_score_error=0.;boundary_ties=[]
    for wi,w in enumerate(worlds):
        df=frame(w)
        for mi,method in enumerate(METHODS):
            on_hand=0.;scheduled={};lost=0.;own_orders=[]
            rewards=[];sold=[]
            for t,row in enumerate(trace[wi,mi]):
                period=t+1
                pending=sum(scheduled.values())+lost
                reported=sum(scheduled.values()) if method=='helper_information' else pending
                width=12 if method=='envelope12' else 6
                recent=sum(own_orders[-width:])
                effective=min(reported,recent) if method in ['envelope6','rolling10_envelope6','envelope12'] else reported
                np.testing.assert_allclose(row[:5],[on_hand,pending,reported,effective,recent],rtol=1e-9,atol=1e-9)
                history=w['train']+w['demand'][:t]
                if method in ['rolling10','rolling10_envelope6']:history=history[-10:]
                mean=statistics.mean(history);sd=statistics.stdev(history)
                target=(1+w['promised'])*mean+phi.inv_cdf(w['p']/(w['p']+w['h']))*math.sqrt(1+w['promised'])*sd
                cap=mean+phi.inv_cdf(.95)*sd
                unclipped=target-on_hand-effective
                expected=max(0,min(math.ceil(unclipped),math.ceil(cap)))
                q=int(row[5])
                if q!=expected:
                    # Separate stdlib and NumPy/SciPy rounding can straddle an
                    # exact integer ceiling. Retain every such boundary case.
                    distance=min(abs(unclipped-round(unclipped)),abs(cap-round(cap)))
                    assert abs(q-expected)<=1 and distance<1e-9,(wi,mi,t,q,expected)
                    boundary_ties.append(dict(world=w['id'],method=method,period=period,source_order=q,stdlib_order=expected,distance=distance))
                lead=w['lead'][t]
                if lead<0:lost+=q
                else:scheduled[period+lead]=scheduled.get(period+lead,0)+q
                arrival=scheduled.pop(period,0)
                demand=w['demand'][t]
                sales=min(on_hand+arrival,demand)
                on_hand=on_hand+arrival-sales
                reward=w['p']*sales-w['h']*on_hand
                values=[arrival,demand,sales,on_hand,reward]
                max_state_error=max(max_state_error,float(np.max(np.abs(row[6:]-values))))
                np.testing.assert_allclose(row[6:],values,rtol=1e-9,atol=1e-9)
                own_orders.append(q);rewards.append(reward);sold.append(sales)
            reward=sum(rewards);ratio=reward/(w['p']*sum(w['demand']))
            expected_score=[reward,ratio,max(0,ratio),sum(sold)/sum(w['demand'])]
            np.testing.assert_allclose(score[wi,mi],expected_score,rtol=1e-9,atol=1e-9)
            # Actual upstream fixed-action scoring is a third physical path.
            orders=pd.DataFrame({'period':range(1,51),'order_quantity':trace[wi,mi,:,5]})
            actual=scorer.simulate_and_score(orders,df,'x')
            source_score=[actual['total_reward'],actual['total_reward']/actual['perfect_foresight'],actual['normalized_reward'],actual['service_level']]
            max_score_error=max(max_score_error,float(np.max(np.abs(score[wi,mi]-source_score))))
            np.testing.assert_allclose(score[wi,mi],source_score,rtol=1e-9,atol=1e-9)
        # Unmodified helper must produce exactly the labeled privileged control.
        with contextlib.redirect_stdout(Quiet()):
            policy=HelperBaseline(Agent,w)
            result=helper.simulate_instance(policy,df,'x')
        np.testing.assert_array_equal(result['order_quantity'].to_numpy(),trace[wi,5,:,5])
        if wi<720 and w['promised'] in [0,4]:
            np.testing.assert_array_equal(trace[wi,0,:,5],trace[wi,1,:,5])
            np.testing.assert_array_equal(trace[wi,0,:,5],trace[wi,4,:,5])
        if (wi+1)%128==0:print('Checked',wi+1,'worlds',flush=True)
    summary=json.loads((ROOT/'analysis/summary.json').read_text())
    primary=[i for i,w in enumerate(worlds) if i<720 and w['promised']==2]
    delta=score[primary,1,2]-score[primary,0,2]
    assert abs(summary['primary']['candidate_mean_change']-float(delta.mean()))<1e-12
    for name,condition in [('wins',delta>1e-12),('ties',np.abs(delta)<=1e-12),('losses',delta<-1e-12)]:assert summary['primary'][name]==int(condition.sum())
    clusters=sorted(set(worlds[i]['cluster'] for i in primary))
    values=np.array([np.mean([score[i,1,2]-score[i,0,2] for i in primary if worlds[i]['cluster']==c]) for c in clusters])
    rng=np.random.default_rng(887)
    boot=np.array([values[rng.integers(0,80,size=80)].mean() for _ in range(5000)])
    np.testing.assert_allclose(np.quantile(boot,[.025,.975]),summary['descriptive_cluster_bootstrap_interval'],rtol=1e-10,atol=1e-10)
    prefixes=json.loads((ROOT/'analysis/prefix-check.json').read_text())
    assert all(r['future_demand_prefix_actions_equal'] for r in prefixes)
    assert all(r['hidden_loss_prefix_actions_equal'] for r in prefixes if r['method']!='helper_information')
    assert not next(r for r in prefixes if r['method']=='helper_information')['hidden_loss_prefix_actions_equal']
    report=dict(passed=True,worlds=768,episodes=4608,period_steps=230400,official_score_replays=4608,official_helper_action_matches=768,deterministic_envelope_controls=480,max_state_error=max_state_error,max_score_error=max_score_error,ceil_boundary_count=len(boundary_ties),ceil_boundary_cases=boundary_ties,scope='Independent ledger/decision formula, unmodified scoring/helper, grouped bootstrap and stored prefix evidence; no full paper or human/LLM reproduction.')
    (ROOT/'analysis/independent-check.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({k:v for k,v in report.items() if k!='ceil_boundary_cases'},indent=2))

if __name__=='__main__':main()
