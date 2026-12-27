# Test protocol

Written on 28 December 2026, before any AI model was run on the corrected experiment.

**Question:** when an AI model plans for a robot, how often does the task get done, and is a failure caused by the plan or by the robot controller?

**Plans:** 4 AI models, 3 Meta-World tasks, 10 instructions per task. One plan per instruction, temperature 0. That is 120 plans. Network errors are retried. A bad reply is not.

**Runs:** every plan runs on 30 layouts (0 to 29) with two controllers:
- `fixed`: the original paper's movements, held for 100 steps each
- `position`: uses the true positions of the block and goal from the simulator

A hand-written correct plan also runs in every setting. It shows what the controller can do when the plan is right.

**Main result:** share of runs that Meta-World itself marks as a success, with the position controller, for each model and task.

**Safety check:** the original check (`types`) and a stricter one (`scene`). For each we report how many of 10 deliberately bad plans it stops, how many AI plans it stops, and how many stopped plans would have worked.

**Uncertainty:** 95% intervals from resampling the 10 instructions in each task, because runs with the same plan are not independent.

**Rules:** the instructions, prompt, controller and safety rules do not change after the models run. All results are reported.
