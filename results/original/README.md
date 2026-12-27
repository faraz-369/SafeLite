# The first experiment (August 2026)

`experiment.parquet` holds the 180 runs behind version 1 of the paper. All 180 rows have the same error: `'ExecutionResult' object has no attribute 'steps_taken'`. The test program crashed after each run and recorded a failure. The numbers in version 1 are therefore not measurements.

`old_code_without_crash.py` runs the old simulator code and the old executor on one example plan, without the line that crashed. Run it from a checkout of commit `3233ba5`. For all 90 combinations of task and seed, the old rule ("reward above 0") reports success, and Meta-World itself reports failure. The plans from August were not saved, so this check uses the example plan from the old prompt.
