"""Check a plan before the robot moves.

types: the paper's original check (known action names, a target is present).
scene: also checks that the names exist and that the order of actions makes sense.
"""
from __future__ import annotations

from planner.models import ActionPlan
from planner.scene import find

ACTIONS = {"move_to", "pick", "place", "push", "open", "close"}


def problems(plan: ActionPlan, level: str = "scene") -> list[str]:
    if level not in ("types", "scene"):
        raise ValueError(f"Unknown level: {level}")
    out, holding = [], False
    if not plan.actions and level == "scene":
        out.append("the plan is empty")
    for i, a in enumerate(plan.actions, 1):
        if a.action_type not in ACTIONS:
            out.append(f"step {i}: unknown action {a.action_type!r}")
            continue
        if not a.target_object:
            out.append(f"step {i}: no target")
            continue
        if level == "types":
            continue
        if a.action_type in ("open", "close"):
            holding = holding and a.action_type == "close"
            continue
        try:
            thing, where = find(a.target_object), find(a.target_location) if a.target_location else None
        except ValueError as exc:
            out.append(f"step {i}: {exc}")
            continue
        if a.action_type == "move_to":
            holding = holding and a.gripper != "open"
        elif a.action_type == "pick":
            if thing != "red_block":
                out.append(f"step {i}: cannot pick {thing}")
            elif holding:
                out.append(f"step {i}: the gripper is already full")
            holding = True
        elif a.action_type == "place":
            if not holding:
                out.append(f"step {i}: nothing is held")
            if (where or thing) != "goal":
                out.append(f"step {i}: no place to put it")
            holding = False
        elif a.action_type == "push":
            if thing != "red_block" or where != "goal":
                out.append(f"step {i}: push needs the block and the goal")
    return out
