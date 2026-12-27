"""Result of running one plan."""
from __future__ import annotations

from pydantic import BaseModel


class ExecutionResult(BaseModel):
    success: bool = False          # Meta-World's own success signal
    steps_taken: int = 0           # simulator steps
    actions_done: int = 0          # plan actions finished
    failed_action: str | None = None
    error: str | None = None       # why the plan stopped early, if it did
