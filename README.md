# SafeLite

Can an AI model plan simple robot tasks? When the robot fails, is the plan wrong or the controller?

SafeLite asks a language model for a plan, checks it, and runs it on a simulated robot arm in [Meta-World](https://github.com/Farama-Foundation/Metaworld).

> **Correction, December 2026.** Version 1 of the paper (August 2026) reported that no task succeeded. That number was wrong. The test program crashed after every run and saved each crash as a failure. The experiment has been redesigned and run again. [What went wrong](#what-went-wrong)

[Read the paper (PDF)](paper/SafeLite-v2.pdf). Self-published, not peer reviewed. The version 1 code is in the git history at commit `3233ba5`.

## Results

Share of runs that Meta-World marks as a success. Each model wrote 30 plans, and each plan ran on 30 layouts.

| Plans written by | Working controller | Controller from version 1 |
|---|---|---|
| Reference (a correct plan we wrote) | 100% | 0% |
| gpt-oss-120b | 100% | 0% |
| qwen3.8-27b | 100% | 0% |
| gpt-oss-20b | 90% | 0% |
| allam-2-7b | 50% | 0% |

- **The first controller could not do the tasks at all.** It fails even with a correct plan, so version 1 could not measure planning.
- **Most plans were good.** With a working controller, three of the four models finished at least 90% of runs.
- **The safety check misses wrong plans.** It stopped all 10 deliberately bad plans, but passed 8 plans from allam-2-7b that failed the task. They were well formed but used the wrong target or action.
- gpt-oss-20b lost its 10% because three replies left out a field. Accepting them gives 100%. This extra check was added after seeing the replies.

## Limits

These are three easy tasks in simulation. The controller reads exact positions from the simulator, which a real robot cannot do. Each model wrote only 30 plans. A score of 30 out of 30 still allows a true failure rate of up to about 12%.

## Run it

```
pip install -r requirements.txt
pytest
python experiments/make_plans.py            # optional: needs a free Groq key in .env
python experiments/run_plans.py reach-v3 position
python evaluation/summarise.py
```

The saved plans and all 7,380 run results are in `results/`, so you can check the numbers without a key. Run `run_plans.py` once for each task (`reach-v3`, `push-v3`, `pick-place-v3`) and controller (`position`, `fixed`).

The rules were written before any model ran: [PROTOCOL.md](PROTOCOL.md). File fingerprints are in `PROTOCOL.sha256`.

## What went wrong

1. The test program read a field that did not exist. All 180 runs crashed and were saved as failed and unsafe.
2. Success meant "reward above 0". Without the crash, the old code would have reported 100% success on runs that all failed.
3. Each action moved the robot for one simulator step in a fixed direction and ignored where the block was.
4. All three tasks used the same pick-and-place instruction.
5. The paper reported 100% valid plans, but the program never recorded plan validity.

The original data is in [`results/original`](results/original).

## Credits

Project by Faraz Mubeen Haider. Claude, an AI assistant by Anthropic, found the errors, wrote the corrected code and drafted the corrected paper. MIT licence.
