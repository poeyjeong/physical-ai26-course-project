# Experiment 3 · Cup Stacking, longer training with per-checkpoint rollout

**Branch:** `exp/cup-stack-3` (from `main` @ `e157160` with Experiment 2 code merged) · Prepared 2026-12-18 · **Run completed 2026-12-18; see [`results.md`](results.md).**

Experiment 2 reached **21/50 rollout success (42%)** with a 30,000-update Diffusion Policy on
`cup-stacking-entry-v2`. Its checkpoint sweep found 0/50 at 7,500, 15,000 and 22,500 updates and
then 21/50 only at 30,000, when the cosine learning rate reached zero. Training had covered only
4.8 passes over the 84 demonstrations (49,980 frames). Experiment 3 asks whether extending the
same recipe to 60,000 updates (9.6 passes) raises accuracy, and evaluates each saved checkpoint
independently.

## What changes from Experiment 2

| Setting | Experiment 2 | Experiment 3 |
|---|---|---|
| Dataset | `cup-stacking-entry-v2` (84 graded-valid demos) | Same, unchanged |
| Policy | Diffusion Policy, ResNet-18, batch 8, seed 1000 | Same |
| Training steps | 30,000 | **60,000** |
| Checkpoints saved | 7,500 / 15,000 / 22,500 / 30,000 | **15,000 / 30,000 / 45,000 / 60,000** |
| Checkpoint rollout | final only, others at 0/50 | **each checkpoint on the same seed-42 starts** |
| Rollout | 50 episodes, 4 envs, seed 42 | Same, then the selected checkpoint on seed 43 |

No collection change, no policy change and no new dataset. `--push` is deliberately omitted
from training: the policy repo name is derived from the dataset name, so pushing would overwrite
Experiment 2's `cup-stacking-entry-v2-diffusion` repository. Upload the selected checkpoint
manually as `Sunnyshineshow/cup-stacking-entry-v2-diffusion-60k` if wanted.

## Why this is the next lever

- Experiment 2 changed dataset size, demonstration validity and training steps together, and its
  last usable checkpoint was reached at the end of the cosine schedule. Success was never observed
  at a plateau: 22,500 updates scored 0/50 while 30,000 scored 21/50.
- The 30,000-update run saw 240,000 training samples (4.8 passes). Experiment 1's 20,000-update
  run on the smaller v1 dataset saw 11.2 passes and scored 22%. Experiment 3 brings the v2 run to
  480,000 samples (9.6 passes) while keeping data, policy and evaluation fixed.
- Joint start-space density is still thin (median nearest demo about 3.6 cm in the worst
  coordinate while the stack tolerance is 2 cm), so an improvement would support either the
  longer-training hypothesis or the data as the remaining ceiling. A negative result means the
  data limit should be addressed next.

## Run command (60,000 updates)

```bash
HF_USER=Sunnyshineshow bash team_docs/run_entry_cup_stack.sh \
  --stage train --dataset-name cup-stacking-entry-v2 \
  --run-name exp03-diffusion-60k \
  --policy diffusion --steps 60000 --batch 8 --steps-eval --train-seed 1000 \
  --no-wandb
```

Checkpoints are written under
`outputs/train/exp03-diffusion-60k/checkpoints/{015000,030000,045000,060000}`.

## Checkpoint rollouts and comparison

`--checkpoint` now accepts a comma-separated list or `all`. Every (checkpoint, seed) pair writes
its own rollout log, receives its own stage log, and is recorded in `rollout_logs.tsv`; compare
results are recorded in `compare_results.tsv` and both tables are rendered in `summary.md`. This
makes individual checkpoint rollout a first-class operation and prevents an intermediate check
from overwriting the final run's `rollout.log` / `compare.log`.

```bash
# Every checkpoint, same 50 seed-42 starts
bash team_docs/run_entry_cup_stack.sh \
  --stage rollout --dataset-name cup-stacking-entry-v2 --run-name exp03-diffusion-60k \
  --rollout-num-envs 4 --eval-rounds 50 --seed 42 --checkpoint all

bash team_docs/run_entry_cup_stack.sh \
  --stage compare --dataset-name cup-stacking-entry-v2 --run-name exp03-diffusion-60k \
  --seed 42 --checkpoint all
```

Then evaluate the selected checkpoint on 50 new starting conditions (seed 43):

```bash
bash team_docs/run_entry_cup_stack.sh \
  --stage rollout --dataset-name cup-stacking-entry-v2 --run-name exp03-diffusion-60k \
  --rollout-num-envs 4 --eval-rounds 50 --seed 43 --checkpoint 060000

bash team_docs/run_entry_cup_stack.sh \
  --stage compare --dataset-name cup-stacking-entry-v2 --run-name exp03-diffusion-60k \
  --seed 43 --checkpoint 060000
```

A single checkpoint can be rolled out directly with `--checkpoint 045000`; the log tag contains
both the checkpoint name and seed, so separate runs never collide. The script checks that each
checkpoint's `pretrained_model` directory exists before launching Isaac Sim and fails with the
missing path if it does not. Experiment 2's all-zero intermediate results were confirmed to be
model behaviour rather than a loading bug (the correct checkpoint path was loaded; file set,
normalizer hash and finite weights matched). A 0/50 checkpoint is therefore recorded honestly
and the loop continues to the next checkpoint; the pipeline never substitutes `last` for a named
checkpoint. Each rollout's stage log, JSONL path and final success count go to `rollout_logs.tsv`.

## Cost and wall clock

| Stage | Estimate | Basis |
|---|---:|---|
| Train 60,000 updates, batch 8 | ~2 h 30 min | Experiment 2: 75 min for 30,000 |
| Rollout one checkpoint, 50 episodes, 4 envs | ~38 min | Experiment 2: 37 min 45 s |
| All four checkpoints, seed 42 | ~2 h 30 min | 4 x 38 min |
| Seed 43, one checkpoint | ~38 min | |
| Compare (CPU) | under 1 min | |

About 5.5 GPU hours and 2.7 credits if all checkpoint and seed rollouts are done.

## Success criteria

- Primary: rollout success of `060000` on the seed-42 50 starts versus Experiment 2's 21/50 (42%).
- Secondary: the per-checkpoint curve at 15,000 / 30,000 / 45,000 / 60,000 on the same starts,
  plus `060000` on seed 43.
- If accuracy stays around 42%, the report treats data sparsity/skew as the remaining ceiling
  and future work targets the under-covered regions rather than more training.
