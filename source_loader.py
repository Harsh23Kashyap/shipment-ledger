"""Load reviewed, unmodified offline source modules without provider imports.

This bootstrap intentionally skips upstream package initialization/registration,
which imports unrelated provider classes. Real core/state/environment/helper
module bodies are unchanged; no framework methods are stubbed.
"""
import importlib.util
import sys
import types
from pathlib import Path

ROOT=Path(__file__).resolve().parent/'upstream'

def module(name,path):
    spec=importlib.util.spec_from_file_location(name,ROOT/path)
    obj=importlib.util.module_from_spec(spec)
    sys.modules[name]=obj
    spec.loader.exec_module(obj)
    return obj

def load():
    pkg=types.ModuleType('or_agent')
    pkg.__path__=[str(ROOT/'or_agent')]
    sys.modules['or_agent']=pkg
    core=module('or_agent.core','or_agent/core.py')
    for name in ['Env','State','Wrapper','ObservationWrapper','RenderWrapper','ActionWrapper','Agent','AgentWrapper','Message','Observations','Rewards','Info','GAME_ID','ObservationType']:
        setattr(pkg,name,getattr(core,name))
    state=module('or_agent.state','or_agent/state.py')
    env=module('reviewed_inventory_env','or_agent/envs/VendingMachine/env.py')
    helper=module('reviewed_submission_helper','eval/run_baseline_policy.py')
    scorer=module('reviewed_submission_scorer','eval/evaluate_results.py')
    baseline=module('reviewed_inventory_or','scripts/run_or.py')
    return env.VendingMachineEnv,helper,scorer,baseline.ORAgent
