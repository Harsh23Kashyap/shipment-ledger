"""Pinned source dynamics with history-only policy adapters and a labeled control."""
import contextlib
import hashlib
import json
import re
import time
from pathlib import Path
import numpy as np
from source_loader import load

ROOT=Path(__file__).resolve().parent
METHODS=['baseline','envelope6','rolling10','rolling10_envelope6','envelope12','helper_information']
COLUMNS=['on_hand','game_pending','reported_pending','effective_pending','recent_order_bound','order','arrivals','demand','sales','ending_inventory','reward']

class Quiet:
    def write(self,text):return len(text)
    def flush(self):pass

class Policy:
    """Only initial public metadata, visible history and own orders enter here."""
    def __init__(self,agent_type,method,history,p,h,promised):
        self.method=method
        self.history=list(history)
        self.orders=[]
        self.agent=agent_type({'x':dict(lead_time=promised,profit=p,holding_cost=h)}, {'x':list(history)},policy='capped')
    def decide(self,on_hand,reported_pending):
        samples=self.history[-10:] if self.method in ['rolling10','rolling10_envelope6'] else self.history
        self.agent.initial_samples={'x':list(samples)}
        self.agent.observed_demands={'x':[]}
        window=12 if self.method=='envelope12' else 6
        recent=sum(self.orders[-window:])
        effective=min(reported_pending,recent) if self.method in ['envelope6','rolling10_envelope6','envelope12'] else reported_pending
        result=self.agent._calculate_order('x',int(on_hand+effective))
        return result['order'],effective,recent
    def advance(self,demand,order):
        self.history.append(int(demand));self.orders.append(int(order))

def episode(world,method,Env,Agent):
    records=[]
    with contextlib.redirect_stdout(Quiet()):
        actor=Policy(Agent,method,world['train'],world['p'],world['h'],world['promised'])
        env=Env();env.add_item('x','inventory experiment',0,world['p'],world['h'])
        env.reset(num_days=len(world['demand']),initial_inventory_per_item=0)
        for t,(demand,lead) in enumerate(zip(world['demand'],world['lead'])):
            pid,observations=env.get_observation();assert pid==0
            board=[message for _,message,_ in observations if message.startswith('PERIOD ')][-1]
            match=re.search(r'On-hand: (\d+), In-transit: (\d+) units',board);assert match
            on_hand,pending=map(int,match.groups())
            reported=pending
            if method=='helper_information':
                # Deliberately privileged negative control. This never enters
                # a main policy's ordinary observations.
                reported=sum(order['quantity'] for order in env.pending_orders if np.isfinite(order['arrival_day']))
            order,effective,recent=actor.decide(on_hand,reported)
            assert isinstance(order,int) and order>=0
            env.update_item_config('x',lead_time=float('inf') if lead<0 else lead)
            env.step(json.dumps({'action':{'x':order}}))
            env.get_observation()
            env.step(json.dumps({'action':{'x':int(demand)}}))
            log=env.daily_logs[-1]
            arrivals=sum(qty for qty,_ in log['arrivals']['x'])
            records.append([on_hand,pending,reported,effective,recent,order,arrivals,demand,log['sales']['x'],log['ending_inventory']['x'],log['daily_reward']])
            actor.advance(demand,order)
    trace=np.array(records,dtype=np.float64)
    denominator=world['p']*sum(world['demand']);assert denominator>0
    reward=float(trace[:,10].sum())
    return trace,np.array([reward,reward/denominator,max(0,reward/denominator),trace[:,8].sum()/sum(world['demand'])])

def prefix_checks(Env,Agent):
    template=dict(train=[100]*5,p=4.,h=1.,promised=2,demand=[100]*5,lead=[3]*5)
    worlds=[template,{**template,'lead':[-1]*5},{**template,'demand':[100,100,100,999,0]}]
    rows=[]
    for method in METHODS:
        traces=[episode(w,method,Env,Agent)[0] for w in worlds]
        loss_equal=np.array_equal(traces[0][:4,5],traces[1][:4,5])
        demand_equal=np.array_equal(traces[0][:4,5],traces[2][:4,5])
        assert demand_equal,method
        if method!='helper_information':assert loss_equal,method
        else:assert not loss_equal
        rows.append(dict(method=method,hidden_loss_prefix_actions_equal=loss_equal,future_demand_prefix_actions_equal=demand_equal,finite_actions=traces[0][:4,5].astype(int).tolist(),lost_actions=traces[1][:4,5].astype(int).tolist()))
    return rows

def main():
    for name,h in json.loads((ROOT/'seal.json').read_text()).items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==h,name
    Env,_,_,Agent=load()
    prefix=prefix_checks(Env,Agent)
    (ROOT/'analysis/prefix-check.json').write_text(json.dumps(prefix,indent=2)+'\n')
    worlds=json.loads((ROOT/'data/worlds.json').read_text())
    traces=[];scores=[];start=time.perf_counter()
    for index,world in enumerate(worlds):
        runs=[episode(world,m,Env,Agent) for m in METHODS]
        traces.append([r[0] for r in runs]);scores.append([r[1] for r in runs])
        if (index+1)%128==0:print('Collected',index+1,'of',len(worlds),'worlds',flush=True)
    traces=np.array(traces);scores=np.array(scores)
    np.savez_compressed(ROOT/'analysis/study.npz',trace=traces,score=scores)
    primary=[i for i,w in enumerate(worlds) if w['kind']=='released_synthetic' and w['promised']==2]
    delta=scores[primary,1,2]-scores[primary,0,2]
    clusters=sorted(set(worlds[i]['cluster'] for i in primary))
    means=np.array([np.mean([scores[i,1,2]-scores[i,0,2] for i in primary if worlds[i]['cluster']==cluster]) for cluster in clusters])
    rng=np.random.default_rng(887)
    bootstrap=means[rng.integers(0,len(means),size=(5000,len(means)))].mean(axis=1)
    interval=np.quantile(bootstrap,[.025,.975]).tolist()
    def group(indices,label):
        differences=scores[indices,1,2]-scores[indices,0,2]
        return dict(label=label,cases=len(indices),mean_normalized_reward={m:float(scores[indices,mi,2].mean()) for mi,m in enumerate(METHODS)},candidate_mean_change=float(differences.mean()),wins=int((differences>1e-12).sum()),ties=int((np.abs(differences)<=1e-12).sum()),losses=int((differences<-1e-12).sum()),raw_profit_change=float(np.mean(scores[indices,1,0]-scores[indices,0,0])))
    groups=[group(list(range(720)),'all_released_synthetic')]
    for promised in [0,2,4]:groups.append(group([i for i in range(720) if worlds[i]['promised']==promised],f'released_promised_{promised}'))
    for delay in [8,12]:groups.append(group([i for i in range(720,768) if worlds[i]['lead'][0]==delay],f'authored_actual_delay_{delay}'))
    for pattern in sorted(set(w['pattern'] for w in worlds[:720])):
        for promised in [0,2,4]:groups.append(group([i for i in range(720) if worlds[i]['pattern']==pattern and worlds[i]['promised']==promised],f'{pattern}_promised_{promised}'))
    for p in sorted(set(w['p'] for w in worlds[:720])):
        groups.append(group([i for i in range(720) if worlds[i]['p']==p],f'released_profit_{p}'))
    summary=dict(worlds=768,episodes=4608,period_decisions=230400,methods=METHODS,trace_columns=COLUMNS,score_columns=['raw_profit','unclipped_ratio','clipped_normalized_reward','service_level'],primary=group(primary,'released_stochastic_primary'),primary_cluster_count=len(clusters),descriptive_cluster_bootstrap_interval=interval,bootstrap_replicates=5000,groups=groups,scope='Pinned synthetic operational extension, not frontier-model/human/full-paper reproduction; helper_information is privileged and not deployable.')
    (ROOT/'analysis/summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    (ROOT/'analysis/timing.json').write_text(json.dumps(dict(seconds=time.perf_counter()-start,scope='Local descriptive collection runtime; excluded from reproduction comparisons'),indent=2)+'\n')
    print(json.dumps(summary['primary'],indent=2));print('Descriptive cluster interval',interval)

if __name__=='__main__':main()
