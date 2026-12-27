"""Step 2: run every plan in the simulator. Writes results/runs_<task>_<controller>.csv.

The simulator gives the same result for the same plan and layout, so identical plans are run once.
"""
import csv
import json
import sys
import warnings
from pathlib import Path

warnings.filterwarnings("ignore")
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from executor.executor import ExecutionEngine
from experiments.tasks import LAYOUTS, REFERENCE
from planner.models import ActionPlan
from planner.planner import read_plan
from simulator.environment import MetaWorldEnvironment


def main(task: str, controller: str) -> None:
    rows = [json.loads(x) for x in Path("results/plans.jsonl").read_text(encoding="utf-8").splitlines()]
    todo = [("hand-written", 0, ActionPlan(actions=REFERENCE[task]))]
    for r in rows:
        if r["task"] == task:
            try:
                plan = read_plan(r["reply"])
            except ValueError:
                plan = None  # an unreadable plan counts as a failure
            todo.append((r["model"], r["instruction_id"], plan))
    sim, seen, out = MetaWorldEnvironment(task), {}, []
    for model, i, plan in todo:
        for layout in LAYOUTS:
            if plan is None:
                res = (False, 0, "unreadable plan")
            else:
                key = (json.dumps([a.model_dump() for a in plan.actions]), layout)
                if key not in seen:
                    sim.reset(layout)
                    e = ExecutionEngine(sim, controller).execute_plan(plan)
                    seen[key] = (e.success, e.steps_taken, e.error or "")
                res = seen[key]
            out.append([model, task, controller, i, layout, int(res[0]), res[1], res[2]])
    with open(f"results/runs_{task}_{controller}.csv", "w", newline="", encoding="utf-8") as f:
        csv.writer(f).writerows([["model", "task", "controller", "instruction_id", "layout", "success", "steps", "error"], *out])
    print(task, controller, len(out), "runs,", len(seen), "different", flush=True)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
