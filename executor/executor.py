"""Two ways to turn a plan into robot movement.

fixed:    the 2026 paper's method. Each action type has one fixed push that ignores where things are.
position: moves the hand using the real positions of the block and the goal, read from the simulator.
"""
from __future__ import annotations

import numpy as np

from executor.models import ExecutionResult
from planner.models import Action, ActionPlan
from planner.scene import find

FIXED = {"move_to": [0.1, 0, 0, 0], "pick": [0, -0.1, 0, 1], "place": [0, 0.1, 0, -1]}


class ExecutionEngine:
    def __init__(self, simulator, controller: str = "position", hold_steps: int = 100):
        if controller not in ("fixed", "position"):
            raise ValueError(f"Unknown controller: {controller}")
        self.sim, self.controller, self.hold_steps = simulator, controller, hold_steps
        self.grip, self.holding = -1.0, False

    def execute_plan(self, plan: ActionPlan) -> ExecutionResult:
        done, error, failed = 0, None, None
        for action in plan.actions:
            if self.sim.done:
                break
            try:
                self._fixed(action) if self.controller == "fixed" else self._position(action)
            except ValueError as exc:  # the plan names something that is not in the scene
                error, failed = str(exc), action.action_type
                break
            done += 1
        return ExecutionResult(success=self.sim.success, steps_taken=self.sim.steps_taken, actions_done=done, error=error, failed_action=failed)

    def _fixed(self, a: Action) -> None:
        for _ in range(self.hold_steps):
            self.sim.step(FIXED.get(a.action_type, [0, 0, 0, 0]))

    # position controller
    def _go(self, target, limit: int = 150, near: float = 0.015) -> None:
        """Move the hand to a point. `target` is a function, so it follows a moving block."""
        for _ in range(limit):
            gap = target() - self.sim.hand
            if self.sim.done or np.linalg.norm(gap) < near:
                return
            self.sim.step([*(gap * 10), self.grip])

    def _wait(self, steps: int) -> None:
        for _ in range(steps):
            self.sim.step([0, 0, 0, self.grip])

    def _grasp(self) -> None:
        self.grip, self.holding = -1.0, False
        self._go(lambda: self.sim.block + [-0.005, 0, 0.1])
        self._go(lambda: self.sim.block + [-0.005, 0, 0.02], limit=60)
        self.grip = 1.0
        self._wait(25)
        self.holding = bool(np.linalg.norm(self.sim.hand - self.sim.block) < 0.07)

    def _carry_to_goal(self) -> None:
        offset = self.sim.hand - self.sim.block if self.holding else np.zeros(3)
        self._go(lambda: self.sim.goal + offset, limit=200, near=0.01)

    def _position(self, a: Action) -> None:
        kind = a.action_type
        where = find(a.target_location) if a.target_location else None
        thing = find(a.target_object)
        if kind == "move_to":
            if a.gripper != "hold":
                self.grip = 1.0 if a.gripper == "close" else -1.0
                self.holding = self.holding and self.grip > 0
            if (where or thing) == "goal":
                self._carry_to_goal()
            else:
                self._go(lambda: self.sim.block + [0, 0, 0.1])
        elif kind == "pick":
            if thing != "red_block":
                raise ValueError("Only the red block can be picked up")
            self._grasp()
            lift = self.sim.hand + [0, 0, 0.1]
            self._go(lambda: lift, limit=40)
        elif kind == "push":
            if thing != "red_block":
                raise ValueError("Only the red block can be pushed")
            if where != "goal":
                raise ValueError("Push needs the goal as its location")
            self._grasp()
            self._carry_to_goal()  # grip the block and slide it, like Meta-World's own expert
        elif kind == "place":
            if (where or thing) != "goal":
                raise ValueError("Place needs the goal as its location")
            self._carry_to_goal()
            self.grip, self.holding = -1.0, False
            self._wait(15)
        elif kind in ("open", "close"):
            self.grip = 1.0 if kind == "close" else -1.0
            self.holding = self.holding and self.grip > 0
            self._wait(15)
        else:
            raise ValueError(f"Unknown action: {kind}")
