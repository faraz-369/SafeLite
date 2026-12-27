import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from executor.executor import ExecutionEngine
from executor.models import ExecutionResult
from experiments.tasks import BAD_PLANS, INSTRUCTIONS, REFERENCE
from planner.models import ActionPlan
from planner.planner import read_plan
from planner.scene import find
from safety.safety_guard import problems


class FakeSim:
    """Never succeeds, and records what it was told to do."""
    done = success = False
    steps_taken = 0

    def step(self, command):
        self.steps_taken += 1


def test_result_has_the_fields_the_old_runner_needed():
    r = ExecutionResult()
    assert (r.steps_taken, r.error, r.success) == (0, None, False)


def test_finishing_every_action_is_not_success():
    r = ExecutionEngine(FakeSim(), "fixed", hold_steps=2).execute_plan(ActionPlan(actions=REFERENCE["pick-place-v3"]))
    assert not r.success and r.actions_done == 3 and r.steps_taken == 6 and r.error is None


def test_unknown_object_stops_the_plan_with_a_reason():
    r = ExecutionEngine(FakeSim()).execute_plan(ActionPlan(actions=[dict(action_type="move_to", target_object="blue cup")]))
    assert not r.success and "Not in the scene" in r.error


@pytest.mark.parametrize("name", BAD_PLANS)
def test_scene_check_stops_bad_plans(name):
    assert problems(ActionPlan(actions=BAD_PLANS[name]))


@pytest.mark.parametrize("task", REFERENCE)
def test_good_plans_pass(task):
    assert problems(ActionPlan(actions=REFERENCE[task])) == []
    assert len(set(INSTRUCTIONS[task])) == 10


def test_read_plan():
    good = '<think>{"actions": "no"}</think> Sure: {"goal": "g", "actions": [{"action_type": "pick", "target_object": "red_block", "gripper": "closed"}]} done'
    assert read_plan(good).actions[0].gripper == "close"
    for bad in ("", "no json", '{"goal": "x"}', '{"actions": [{"target_object": "a"}]}'):
        with pytest.raises(ValueError):
            read_plan(bad)


def test_names():
    assert find("The red-block") == "red_block" and find(" Goal ") == "goal"
    with pytest.raises(ValueError):
        find(None)


@pytest.mark.parametrize("task", REFERENCE)
def test_reward_is_not_success(task):
    pytest.importorskip("metaworld")
    from simulator.environment import MetaWorldEnvironment
    sim = MetaWorldEnvironment(task)
    sim.step([0.1, 0, 0, 0])  # the old rule called this a success, because the reward is above 0
    assert not sim.success
    sim.reset(1)
    assert ExecutionEngine(sim).execute_plan(ActionPlan(actions=REFERENCE[task])).success
    sim.close()
