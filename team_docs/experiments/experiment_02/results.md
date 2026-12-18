# Experiment 2 · Cup Stacking with graded-valid demonstrations

**17 December 2026 · Group 6 · GlowsAI L40S · [Code at 31d0c66](https://github.com/poeyjeong/physical-ai26-course-project/tree/31d0c66)**

The trained Diffusion Policy stacked the cups in **21 of 50 trials (42%)**, up from
11 of 50 (22%) in Experiment 1. The scripted collector produced **84 successful
demonstrations in 160 attempts (52.5%)**. Every saved demonstration satisfies the graded
stack criterion, and both coverage specs were met.

The run changed dataset size, demonstration validity and training length together. The
success rate nearly doubled (20 percentage points), with a 95% confidence interval of
29–56% against 13–35% in Experiment 1. A two-sided Fisher exact test gives p = 0.053
(0.026 one-sided), so the improvement is borderline at the usual 0.05 threshold and
cannot be credited to one factor.

[Training loss](#training-loss) · [Coverage and outcomes](#coverage-and-outcomes) · [Comparison with Experiment 1](#comparison-with-experiment-1) · [Difficulties and resolutions](#difficulties-and-resolutions) · [Follow-up](#follow-up)

## What we ran

| Setting | Recorded value |
|---|---|
| Task | `HCIS-CupStacking-SingleArm-v0`, Entry Level, one simulated Franka arm |
| Platform | One NVIDIA L40S, driver 580.126.09, Isaac Sim 5.1.0, LeRobot 0.4.4, PyTorch 2.7.0 |
| Data collection | Scripted state machine, four parallel environments, seed 101. The recorder kept 84 successes and discarded 76 failures. No teleoperation. |
| Dataset | `cup-stacking-entry-v2`, 49,980 frames at 60 Hz (595 per episode). Front and wrist RGB cameras at 640 × 480, 9 state values, 8 action values. |
| Policy | Diffusion Policy with ResNet-18 and DDPM. Two observations condition a 16-step prediction. The controller executes eight actions per chunk. |
| Optimization | Adam, learning rate 0.0001, weight decay 0.000001, cosine schedule, 500 warm-up steps |
| Training | Seed **1000**, batch size 8, 30,000 updates, approximately 4.80 epoch equivalents |
| Evaluation | Final checkpoint `030000`, four environments, seed **42**, 50 trials, 20 simulated seconds per trial |

For collection, the team used the same task-configuration changes as Experiment 1 and the
stricter state-machine success check from the [collection settings](../../AGENTS.md#6-collection-side-changes-course-spec-section-543):
|dx|, |dy| ≤ 0.02 m and 0.08 ≤ dz ≤ 0.10 m, matching the graded criterion. The rollout
used the [unmodified course evaluation](../../../eval/cup_stacking_eval.py). Its SHA-256
matched the file at `31d0c66` (`5e9afa822474f600885af7c8a79fa6d0b5988bf34450e8aca6e582d06f6b83cf`).
A trial succeeds when the blue cup is within 2 cm of the pink cup along each horizontal
axis and 8–10 cm above it.

## Training loss

![Training loss falls from 0.797 at step 200 to 0.004 at step 30,000 on a logarithmic scale.](training_loss.png)

The curve uses all 150 interval averages in `train.log`, rounded to three decimals and
logged every 200 steps. Loss fell to 0.023 at step 5,000, 0.012 at step 15,000 and 0.004
at step 30,000. W&B logging was disabled for this run (`--no-wandb`), so these values come
from `train.log`. Training loss measures the model's fit to demonstrations.

The intermediate checkpoints saved every 7,500 updates were rolled out on the same 50
seed-42 starts: success was 0/50 at 7,500, 15,000 and 22,500 steps, then 21/50 at
30,000. Loss at 22,500 updates was already 0.006 yet no trial succeeded, so loss alone
did not indicate when the policy became usable.

| Checkpoint | Rollout success |
|---|---:|
| `007500` | 0/50 |
| `015000` | 0/50 |
| `022500` | 0/50 |
| `030000` (`last`) | 21/50 |

## Coverage and outcomes

Each [cup position grid](../../../my_specs/cup_stacking/object_pose.ttl) has four
10 × 10 cm cells. The [lighting grid](../../../my_specs/cup_stacking/image_augmentation.ttl)
splits intensity at 5,250 and temperature at 4,750 K. Each cell requires at least two
successful demonstrations. A rollout counts as covered when both cup cells and the
lighting cell meet the threshold.

Four demonstrations placed the blue cup and four placed the pink cup a few millimetres
outside its area (8 warnings across 7 episodes), so each position grid counted 80 of 84
demonstrations. Those demonstrations remained in training, and both specs still passed.

| Check | Training cells meeting the minimum | Covered trials | Successes within coverage | Successes outside coverage |
|---|---:|---:|---:|---:|
| Blue cup | 4/4 | 50/50 | 21/50 | No trials |
| Pink cup | 4/4 | 50/50 | 21/50 | No trials |
| Lighting | 4/4 | 50/50 | 21/50 | No trials |
| **Combined** | | **50/50 (100%)** | **21/50 (42.0%)** | **No trials** |

The comparison reported `RESULT: the dataset covers every rollout run on every axis`.
With full coverage there are no outside trials, so this run cannot compare success inside
and outside coverage. Experiment 1 had 14 outside trials and a 0.79 pp gap with no
statistical power.

### Blue cup

![Blue-cup demonstration coverage and rollout success rates by initial position.](blue_cup_coverage.png)

The left panel shows recorded demonstrations and the right panel shows policy success
rate. The table gives the counts behind the colours. Cell indices increase from left to
right and bottom to top.

| Blue-cup cell (x, y) | Demonstrations | Successful trials | Success rate |
|---|---:|---:|---:|
| (0, 0) lower left | 18 | 13/20 | 65.0% |
| (1, 0) lower right | 43 | 1/8 | 12.5% |
| (0, 1) upper left | 5 | 4/14 | 28.6% |
| (1, 1) upper right | 14 | 3/8 | 37.5% |

The lower-right cell still had the most demonstrations and almost no successful trials:
1/8 with 43 demonstrations, compared with 0/8 with 11 demonstrations in Experiment 1.
The lower-left cell improved from 7/20 (35.0%) to 13/20 (65.0%). The cell counts alone
still do not explain the failures.

### Pink cup and lighting

![Pink-cup demonstration coverage and rollout success by starting position.](pink_cup_coverage.png)

The policy succeeded in 15/28 trials with the pink cup starting at y ≥ 6.48 m and 6/22
below that boundary (53.6% vs 27.3%). Experiment 1 showed the same direction (10/28 vs
1/22). This exploratory split again suggests a position to investigate; it does not
isolate the effect of the pink cup.

![Lighting coverage and rollout success by intensity and colour temperature.](lighting_coverage.png)

All four lighting bins met the minimum. Successes ranged from 3/9 in the brighter,
higher-temperature bin to 10/19 in the dimmer, lower-temperature bin.

## Comparison with Experiment 1

| Metric | Experiment 1 | Experiment 2 |
|---|---:|---:|
| Collection attempts | 40 | 160 |
| Saved demonstrations | 24 (60%) | 84 (52.5%) |
| Recorded frames | 14,280 | 49,980 |
| Pose coverage | blue 3/4 cells, pink 4/4 | blue 4/4, pink 4/4 |
| Lighting coverage | 4/4 | 4/4 |
| Training updates | 20,000 | 30,000 |
| Epoch equivalents | 11.20 | 4.80 |
| Final training loss | 0.006 | 0.004 |
| Rollout success | 11/50 (22.0%) | 21/50 (42.0%) |
| 95% confidence interval | 12.8–35.2% | 29.4–55.8% |

Experiment 2 had a 3.5× larger dataset, judged demonstrations by the graded criterion
instead of the looser one, and trained for 50% more updates. These changes happened
together; the data cannot separate their effects.

## Difficulties and resolutions

| Stage | What happened | Action and evidence | Status |
|---|---|---|---|
| Setup | The fresh instance had an active `env_isaaclab` Conda environment, and FFmpeg and both virtual environments were missing. | Deactivated Conda, installed FFmpeg and let the setup stage build `.venv` and `.venv-sim`; it exited 0. | Resolved |
| W&B logging | A W&B account could not be created (signup failed). | Ran with `--no-wandb`; the loss was written to `train.log` every 200 steps and plotted from there. | Resolved without dashboard |
| Boundary warnings | Eight warnings across seven episodes placed a cup a few millimetres outside its area (e.g. episode 16 blue x = 9.001541, episode 80 pink x = 9.202944). | Each position grid counted 80 of 84 demonstrations; both cups remained in training and both specs passed. | Open at the boundary |
| Hub account | The dataset and policy were uploaded to the `Sunnyshineshow` account, not the team's `poeyjeong` account. | Record the URLs in the report and confirm both repositories are visible to graders. | Open |
| Evaluation video | The headless rollout saved outcomes but no video. | The dataset videos show the 84 scripted demonstrations from both cameras; capture policy rollout screenshots separately if needed. | Open |
| Intermediate checkpoints | Checkpoints were saved every 7,500 updates; only `last` (30,000) was rolled out. | Roll out `007500`, `015000` and `022500` with `--checkpoint` to answer which step is best. | Open |

## Follow-up

1. Repeat one intermediate-checkpoint rollout with a second seed to confirm the sharp jump
   between 22,500 and 30,000 updates.
2. Run the strict demo audit on the archived Experiment 1 dataset to measure how many of its
   24 demonstrations were graded-valid (needs the downloaded archive).
3. The blue lower-right cell (1, 0) and the pink y < 6.48 split still fail disproportionately.
   Investigate per-trial end positions instead of collecting more volume.

### Evidence for the report

Keep raw logs, recordings and checkpoints outside Git.

| Evidence | Location |
|---|---|
| Run logs and final summary | `outputs/entry_cup_stack/exp02-diffusion-160/` (`summary.md`, `collect.log`, `verify.log`, `audit.log`, `train.log`, `rollout.log`, `compare.log`) |
| Dataset | `datasets/Sunnyshineshow/cup-stacking-entry-v2/` and https://huggingface.co/datasets/Sunnyshineshow/cup-stacking-entry-v2 |
| Policy | https://huggingface.co/Sunnyshineshow/cup-stacking-entry-v2-diffusion |
| Outcome and starting conditions for each trial | `outputs/rollout/20261217-123211.jsonl` |
| Training configuration | [`train_config.json`](train_config.json) (copy of `outputs/train/exp02-diffusion-160/checkpoints/last/pretrained_model/train_config.json`) |
| Cell counts and figures | `stores/cup-stacking-entry-v2/` |

**Still needed for the report** — Record the operator, GlowsAI credit usage from billing,
rollout screenshots or a policy video if wanted, and the Hub revision (commit hash) of the
dataset and the policy. The Hub URLs above were printed by the run; confirm both
repositories are visible to graders.
