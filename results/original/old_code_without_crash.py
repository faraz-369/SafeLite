# original simulator + original executor + original success rule; only the crash is avoided
import sys,io,contextlib;sys.path.insert(0,'.')
from simulator.environment import MetaWorldEnvironment
from executor.executor import ExecutionEngine
from planner.models import ActionPlan
A=lambda t,o,g:dict(action_type=t,target_object=o,gripper=g)
plan=ActionPlan(goal='g',actions=[A('move_to','red_block','open'),A('pick','red_block','closed'),A('move_to','green_platform','hold'),A('place','green_platform','open')])
task=sys.argv[1];lo,hi=int(sys.argv[2]),int(sys.argv[3]);claimed=real=0
for s in range(lo,hi):
    e=MetaWorldEnvironment(task,seed=42+s);e.initialize()
    with contextlib.redirect_stdout(io.StringIO()):r=ExecutionEngine(e).execute_plan(plan)
    claimed+=r.success;real+=e._env.evaluate_state(e._env._get_obs(),__import__('numpy').zeros(4))[1]['success'];e.close()
print(task,lo,hi,claimed,real)
