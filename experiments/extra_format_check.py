"""Extra check, added AFTER seeing the replies. It is not part of the protocol.

The fixed reader rejects a reply when "open" or "close" has no target, or when the model
sends one action without the list around it. The prompt did not forbid the first case clearly.
This script accepts both, reruns only the unreadable replies with the position controller,
and writes results/extra_format_check.json. Every other reply keeps its main result.
"""
import json
import sys
import warnings
from pathlib import Path

warnings.filterwarnings("ignore")
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import pandas as pd

from executor.executor import ExecutionEngine
from experiments.tasks import LAYOUTS
from planner.models import ActionPlan
from planner.planner import read_plan
from simulator.environment import MetaWorldEnvironment


def read_loosely(text: str) -> ActionPlan:
    data = json.loads(text[text.index("{"):text.rindex("}") + 1])
    actions = data["actions"] if "actions" in data else [data]
    for a in actions:
        if a.get("action_type") in ("open", "close") and not a.get("target_object"):
            a["target_object"] = "red_block"  # the controller ignores the target of open and close
    return ActionPlan(actions=actions)


main = pd.concat([pd.read_csv(p, keep_default_na=False) for p in Path("results").glob("runs_*_position.csv")])
score = main.groupby(["model", "task", "instruction_id"])["success"].mean().to_dict()
sims, changed = {}, []
for line in Path("results/plans.jsonl").read_text(encoding="utf-8").splitlines():
    r = json.loads(line)
    try:
        read_plan(r["reply"])
        continue
    except ValueError:
        pass
    key = (r["model"], r["task"], r["instruction_id"])
    try:
        plan = read_loosely(r["reply"])
    except (ValueError, KeyError):
        changed.append([*key, None])
        continue
    sim = sims.setdefault(r["task"], None) or MetaWorldEnvironment(r["task"])
    sims[r["task"]] = sim
    wins = 0
    for layout in LAYOUTS:
        sim.reset(layout)
        wins += ExecutionEngine(sim).execute_plan(plan).success
    score[key] = wins / len(LAYOUTS)
    changed.append([*key, round(score[key], 3)])
s = pd.Series(score)
s.index.names = ["model", "task", "instruction_id"]
out = {"rate": s.groupby("model").mean().round(3).to_dict(), "by_task": {f"{m} | {t}": round(v, 3) for (m, t), v in s.groupby(["model", "task"]).mean().items()}, "replies_that_were_unreadable": changed}
Path("results/extra_format_check.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
print(json.dumps(out))
