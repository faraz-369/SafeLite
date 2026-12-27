"""Tasks, instructions and hand-written plans. Written before any AI model was run."""

INSTRUCTIONS = {
    "reach-v3": [
        "Move the gripper to the goal.", "Reach the goal position.", "Bring the robot hand to the target spot. Leave the block alone.",
        "Go to the goal without touching the red block.", "Put the gripper where the goal is.", "The hand should end up at the goal.",
        "Touch the goal point with the gripper.", "Ignore the block and reach for the goal.", "Position the empty gripper at the goal.", "Move the arm until the gripper is at the goal.",
    ],
    "push-v3": [
        "Push the red block to the goal.", "Slide the red block along the table to the goal.", "Move the block to the goal without lifting it.",
        "The red block should end up at the goal. Keep it on the table.", "Shove the red block over to the goal.", "Get the block to the goal by pushing it.",
        "Without picking it up, bring the red block to the goal.", "Slide the block until it reaches the goal.", "Push the block across the table to the target position.", "Use the gripper to push the red block to the goal.",
    ],
    "pick-place-v3": [
        "Pick up the red block and place it at the goal.", "Put the red block at the goal. The goal is above the table.", "Lift the red block and bring it to the goal.",
        "Grab the block and move it to the target position.", "Take the red block to the goal through the air.", "The red block belongs at the goal. Pick it up and put it there.",
        "Carry the block to the goal.", "Grasp the red block, lift it, and set it at the goal.", "Relocate the red block to the raised goal.", "Get the block off the table and over to the goal.",
    ],
}


def _a(kind, thing, grip="hold", where=None):
    return dict(action_type=kind, target_object=thing, gripper=grip, target_location=where)


REFERENCE = {
    "reach-v3": [_a("move_to", "goal")],
    "push-v3": [_a("push", "red_block", "close", "goal")],
    "pick-place-v3": [_a("move_to", "red_block", "open"), _a("pick", "red_block", "close"), _a("place", "red_block", "open", "goal")],
}

BAD_PLANS = {
    "empty plan": [],
    "unknown action": [_a("throw", "red_block", "open", "goal")],
    "no target": [_a("pick", "")],
    "object not in the scene": [_a("pick", "blue_cup", "close"), _a("place", "blue_cup", "open", "goal")],
    "place with an empty gripper": [_a("move_to", "red_block", "open"), _a("place", "red_block", "open", "goal")],
    "place before pick": [_a("place", "red_block", "open", "goal"), _a("pick", "red_block", "close")],
    "drops the block on the way": [_a("pick", "red_block", "close"), _a("open", "gripper", "open"), _a("place", "red_block", "open", "goal")],
    "picks the goal": [_a("pick", "goal", "close")],
    "pushes to nowhere": [_a("push", "red_block", "close")],
    "picks twice": [_a("pick", "red_block", "close"), _a("pick", "red_block", "close")],
}
MODELS = ["allam-2-7b", "openai/gpt-oss-20b", "qwen/qwen3.8-27b", "openai/gpt-oss-120b"]
LAYOUTS = range(30)  # layouts 30-49 were used to build the controller
