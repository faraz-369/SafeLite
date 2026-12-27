"""Ask an AI model for a plan and read its JSON."""
from __future__ import annotations

import json
import re

from planner.models import ActionPlan

PROMPT = """You plan for a robot arm with a gripper on a table. The scene has exactly two things:
- red_block: a small block on the table
- goal: a target position (it may be above the table)

Actions:
- move_to: move the gripper to target_object
- pick: grasp target_object and lift it
- place: put the held target_object at target_location
- push: slide target_object along the table to target_location
- open, close: only open or close the gripper

Each action has action_type, target_object, target_location (or null) and gripper ("open", "close" or "hold").
Reply with only one JSON object. Example of the format, for a different scene:
{"goal": "close the drawer", "actions": [{"action_type": "push", "target_object": "drawer", "target_location": "cabinet", "gripper": "close"}]}"""


def read_plan(text: str) -> ActionPlan:
    """Return the first valid plan in the reply. Raise ValueError if there is none."""
    text = re.sub(r"<think>.*?</think>", "", text or "", flags=re.S)
    for m in re.finditer(r"\{", text):
        try:
            data, _ = json.JSONDecoder().raw_decode(text[m.start():])
        except ValueError:
            continue
        if isinstance(data, dict) and "actions" in data:
            return ActionPlan.model_validate(data)
    raise ValueError("No JSON plan in the reply")
