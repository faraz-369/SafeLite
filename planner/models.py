"""A plan: a goal and a list of actions."""
from __future__ import annotations

from pydantic import BaseModel, field_validator


class Action(BaseModel):
    action_type: str
    target_object: str
    target_location: str | None = None
    gripper: str = "hold"

    @field_validator("gripper", mode="before")
    @classmethod
    def _gripper(cls, v):
        v = {"closed": "close", None: "hold", "": "hold"}.get(v, v)
        if v not in ("open", "close", "hold"):
            raise ValueError("gripper must be open, close or hold")
        return v


class ActionPlan(BaseModel):
    goal: str = ""
    actions: list[Action]
