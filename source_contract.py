"""Authored world-pair preflight against actual pinned source implementations."""
import hashlib
import contextlib
import io
import json
import re
from pathlib import Path
import pandas as pd
from source_loader import load

ROOT=Path(__file__).resolve().parent

class Observer:
    def __init__(self,size):self.size=size;self.rows=[]
    def get_order(self,**kwargs):
        self.rows.append(kwargs.copy())
        return self.size if kwargs['period']==1 else 0

def main():
    pin=json.loads((ROOT/'upstream/PIN.json').read_text())
    for row in pin['unmodified_files']:
        assert hashlib.sha256((ROOT/'upstream'/row['path']).read_bytes()).hexdigest()==row['sha256'],row['path']
    Env,helper,_,_=load()
    rows=[]
    for size in [1,7,25]:
        for pair in [(3,float('inf')),(3,4),(0,float('inf'))]:
            worlds=[]
            for lead in pair:
                df=pd.DataFrame({'demand_x':[0,0],'lead_time_x':[lead,0],'profit_x':[4,4],'holding_cost_x':[1,1],'exact_dates_x':['P1','P2']})
                observer=Observer(size)
                with contextlib.redirect_stdout(io.StringIO()):
                    helper.simulate_instance(observer,df,'x')
                    env=Env();env.add_item('x','same product',lead,4,1);env.reset(num_days=2,initial_inventory_per_item=0)
                    env.get_observation()
                    env.step(json.dumps({'action':{'x':size}}))
                    env.step(json.dumps({'action':{'x':0}}))
                    pid,obs=env.get_observation()
                assert pid==0
                board=[msg for _,msg,_ in obs if 'PERIOD 2 / 2' in msg][-1]
                match=re.search(r'On-hand: (\d+), In-transit: (\d+) units',board)
                assert match
                worlds.append(dict(hidden_lead='inf' if lead==float('inf') else lead,game_on_hand=int(match[1]),game_in_transit=int(match[2]),game_previous_arrivals=sum(v[0] for v in env.daily_logs[0]['arrivals']['x']),helper_observation=observer.rows[1]))
            same=pair[0]!=0
            comparable=['on_hand_inventory','previous_demand','previous_order','previous_arrivals','period','current_date','profit_per_unit','holding_cost_per_unit']
            if same:assert all(worlds[0]['helper_observation'][key]==worlds[1]['helper_observation'][key] for key in comparable)
            rows.append(dict(size=size,lead_pair=[w['hidden_lead'] for w in worlds],equal_visible_prefix=same,worlds=worlds,helper_pipeline_equal=worlds[0]['helper_observation']['in_transit_total']==worlds[1]['helper_observation']['in_transit_total'],game_pipeline_equal=worlds[0]['game_in_transit']==worlds[1]['game_in_transit']))
    # Separate balance identity: no arrival before t2 for leads3/4/inf.
    # A history-based pending ledger retains the complete first order until arrival.
    for row in rows:
        for w in row['worlds']:
            arrived=row['size'] if w['hidden_lead']==0 else 0
            assert w['game_on_hand']==arrived
            assert w['game_in_transit']==row['size']-arrived
            assert w['helper_observation']['in_transit_total']==(row['size'] if w['hidden_lead'] not in [0,'inf'] else 0)
    result=dict(pairs=9,equal_history_pairs=6,helper_unequal_pipeline_on_equal_history=sum(r['equal_visible_prefix'] and not r['helper_pipeline_equal'] for r in rows),game_unequal_pipeline_on_equal_history=sum(r['equal_visible_prefix'] and not r['game_pipeline_equal'] for r in rows),rows=rows,scope='Authored pinned-source interface preflight, not full benchmark or reported-paper reproduction')
    (ROOT/'analysis/source-contract.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k!='rows'},indent=2))

if __name__=='__main__':main()
