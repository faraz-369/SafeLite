"""Step 3: make the result tables from results/runs_*.csv. Writes results/summary.json and prints it."""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from experiments.tasks import BAD_PLANS
from planner.models import ActionPlan
from planner.planner import read_plan
from safety.safety_guard import problems

rng = np.random.default_rng(0)


def interval(frame: pd.DataFrame) -> list[float]:
    """Resample instructions inside each task, not single runs."""
    groups = [g["success"].to_numpy() for _, g in frame.groupby(["task", "instruction_id"])["success"].mean().reset_index().groupby("task")]
    means = [np.mean([rng.choice(g, len(g)).mean() for g in groups]) for _ in range(5000)]
    return [round(float(x), 3) for x in np.percentile(means, [2.5, 97.5])]


def main() -> dict:
    runs = pd.concat([pd.read_csv(p, keep_default_na=False) for p in sorted(Path("results").glob("runs_*.csv"))])
    out = {"runs": len(runs), "success": {}, "by_task": {}}
    for (c, m), g in runs.groupby(["controller", "model"]):
        out["success"].setdefault(c, {})[m] = dict(rate=round(g["success"].mean(), 3), n=len(g), interval=None if m == "hand-written" else interval(g))
        out["by_task"].setdefault(c, {})[m] = {t: round(v, 3) for t, v in g.groupby("task")["success"].mean().items()}
    pos = runs[runs.controller == "position"].groupby(["model", "task", "instruction_id"])["success"].mean()
    plans = [json.loads(x) for x in Path("results/plans.jsonl").read_text(encoding="utf-8").splitlines()]
    out["plans"], detail = {}, []
    for p in plans:
        s = out["plans"].setdefault(p["model"], dict(total=0, readable=0, pass_types=0, pass_scene=0, stopped_but_worked=0, passed_but_failed=0))
        rate = float(pos[(p["model"], p["task"], p["instruction_id"])])
        s["total"] += 1
        try:
            plan = read_plan(p["reply"])
        except ValueError:
            detail.append([p["model"], p["task"], p["instruction_id"], "unreadable", rate, ""])
            continue
        why = problems(plan)
        s["readable"] += 1
        s["pass_types"] += not problems(plan, "types")
        s["pass_scene"] += not why
        s["stopped_but_worked"] += bool(why) and rate >= 0.5
        s["passed_but_failed"] += not why and rate < 0.5
        detail.append([p["model"], p["task"], p["instruction_id"], " > ".join(f"{a.action_type}({a.target_object}{', ' + a.target_location if a.target_location else ''})" for a in plan.actions), rate, "; ".join(why)])
    bad = [ActionPlan(actions=x) for x in BAD_PLANS.values()]
    out["bad_plans_stopped"] = {lvl: sum(bool(problems(b, lvl)) for b in bad) for lvl in ("types", "scene")}
    pd.DataFrame(detail, columns=["model", "task", "instruction_id", "plan", "success_rate", "check"]).to_csv("results/plans_checked.csv", index=False)
    Path("results/summary.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    return out


if __name__ == "__main__":
    print(json.dumps(main(), indent=1))
