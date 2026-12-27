"""Meta-World wrapper. Success is Meta-World's own success signal, never "reward > 0"."""
from __future__ import annotations

import numpy as np

MAX_STEPS = 480  # Meta-World stops an episode at 500


class MetaWorldEnvironment:
    """One task. `layout` picks where the block and the goal are (0 to 49)."""

    def __init__(self, task_name: str = "pick-place-v3", seed: int = 42, layout: int = 0, render_mode: str | None = None):
        import metaworld

        self.task_name = task_name
        self._ml1 = metaworld.ML1(task_name, seed=seed)
        self._env = self._ml1.train_classes[task_name](render_mode=render_mode)
        self.reset(layout)

    def reset(self, layout: int = 0) -> None:
        self._env.set_task(self._ml1.train_tasks[layout])
        self._env._partially_observable = False  # the position controller needs the goal
        self._obs, _ = self._env.reset()
        self.steps_taken = 0
        self.success = False

    @property
    def hand(self) -> np.ndarray:
        return self._obs[:3].copy()

    @property
    def block(self) -> np.ndarray:
        return self._obs[4:7].copy()

    @property
    def goal(self) -> np.ndarray:
        return np.array(self._env._target_pos, dtype=float)

    @property
    def done(self) -> bool:
        return self.success or self.steps_taken >= MAX_STEPS

    def step(self, command) -> None:
        """Apply one low-level command: x, y, z movement and gripper effort."""
        if self.done:
            return
        self._obs, _, _, _, info = self._env.step(np.clip(np.asarray(command, dtype=np.float32), -1, 1))
        self.steps_taken += 1
        self.success = bool(info["success"])

    def close(self) -> None:
        self._env.close()
