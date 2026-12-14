"""Separate post-launch, pre-inspection flow-control comparison."""
import contextlib
import hashlib
import json
import re
from pathlib import Path
import numpy as np
from source_loader import load

ROOT=Path(__file__).resolve().parent
class Quiet:
    def write(self,text):return len(text)
    def flush(self):pass

def main():
    for name,h in json.loads((ROOT/'mean-control-seal.json').read_text()).items():assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==h,name
    worlds=json.loads((ROOT/'data/worlds.json').read_text())
    Env,_,_,_=load()
    all_trace=[];scores=[]
    for wi,w in enumerate(worlds):
        trace=[];history=list(w['train']);orders=[]
        with contextlib.redirect_stdout(Quiet()):
            env=Env();env.add_item('x','inventory experiment',0,w['p'],w['h']);env.reset(num_days=50,initial_inventory_per_item=0)
            for t,(demand,lead) in enumerate(zip(w['demand'],w['lead'])):
                pid,obs=env.get_observation();assert pid==0
                board=[msg for _,msg,_ in obs if msg.startswith('PERIOD ')][-1]
                m=re.search(r'On-hand: (\d+), In-transit: (\d+) units',board);assert m
                on_hand,pending=map(int,m.groups())
                q=(sum(history)+len(history)-1)//len(history)
                env.update_item_config('x',lead_time=float('inf') if lead<0 else lead)
                env.step(json.dumps({'action':{'x':q}}));env.get_observation();env.step(json.dumps({'action':{'x':demand}}))
                log=env.daily_logs[-1]
                trace.append([on_hand,pending,pending,pending,sum(orders[-6:]),q,sum(qty for qty,_ in log['arrivals']['x']),demand,log['sales']['x'],log['ending_inventory']['x'],log['daily_reward']])
                history.append(demand);orders.append(q)
        arr=np.array(trace,dtype=np.float64);profit=arr[:,10].sum();ratio=profit/(w['p']*sum(w['demand']))
        all_trace.append(arr);scores.append([profit,ratio,max(0,ratio),arr[:,8].sum()/sum(w['demand'])])
    np.savez_compressed(ROOT/'analysis/mean-control.npz',trace=np.array(all_trace),score=np.array(scores))
    print('Completed768expanding-mean flow-control episodes')

if __name__=='__main__':main()
