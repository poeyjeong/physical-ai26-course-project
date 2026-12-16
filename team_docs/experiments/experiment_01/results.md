# Experiment 1 · Cup Stacking baseline

**16 December 2026 · Group 6 · GlowsAI L40S · [Code at aaa5267](https://github.com/poeyjeong/physical-ai26-course-project/tree/aaa5267)**

The trained Diffusion Policy stacked the cups in **11 of 50 trials (22%)**. The scripted
collector produced **24 successful demonstrations in 40 attempts (60%)**. These percentages
describe different controllers and serve different purposes.

The question for this baseline was whether the learned policy succeeded more often when
the starting conditions met our dataset coverage requirements. The observed difference
was **0.79 percentage points**. With only 14 trials outside coverage, this run gives
little evidence that crossing the coverage threshold predicts success.

[Training loss](#training-loss) · [Coverage and outcomes](#coverage-and-outcomes) · [Difficulties and resolutions](#difficulties-and-resolutions) · [Follow-up](#follow-up)

## What we ran

| Setting | Recorded value |
|---|---|
| Task | `HCIS-CupStacking-SingleArm-v0`, Entry Level, one simulated Franka arm |
| Platform | One NVIDIA L40S, driver 580.126.09, Isaac Sim 5.1.0, LeRobot 0.4.4, PyTorch 2.7.0 |
| Data collection | Scripted state machine, one environment, seed 42. The recorder kept 24 successes and discarded 16 failures. No teleoperation. |
| Dataset | `cup-stacking-entry`, 14,280 frames at 60 Hz. Front and wrist RGB cameras at 640 × 480, 9 state values, 8 action values. |
| Policy | Diffusion Policy with ResNet-18 and DDPM. Two observations condition a 16-step prediction. The controller executes eight actions per chunk. |
| Optimization | Adam, learning rate 0.0001, weight decay 0.000001, cosine schedule, 500 warm-up steps |
| Training | Seed **1000** from the saved training configuration, batch size 8, 20,000 updates, approximately 11.20 epoch equivalents |
| Evaluation | Final checkpoint `020000`, one environment, seed **42**, 50 trials, 20 simulated seconds per trial |

For collection, the team changed the cup spawn centres and jitter, lighting ranges and
instruction sampling weights as documented in the [collection settings](../../AGENTS.md#6-collection-side-changes-course-spec-section-543).
The rollout used the [unmodified course evaluation](../../../eval/cup_stacking_eval.py).
Its SHA-256 matched the file at `aaa5267`. A trial succeeds when the blue cup is within
2 cm of the pink cup along each horizontal axis and 8–10 cm above it.

## Training loss

![Training loss falls from 0.800 at step 200 to 0.006 at step 20,000 on a logarithmic scale.](training_loss.png)

The curve uses all 100 interval averages in `train.log`, rounded to three decimals and
logged every 200 steps. Loss fell to 0.024 at step 5,000 and 0.014 at step 10,000.
The [W&B run](https://wandb.ai/physical-ai-team-6-nthu-115/lerobot/runs/tkcfuwvk)
recorded a final interval loss of 0.00582 in its local summary. Team access may be required.
Training loss measures the model's fit to demonstrations. We evaluated only the final
checkpoint, so we cannot tell which training step yielded the highest stacking success.

## Coverage and outcomes

Each [cup position grid](../../../my_specs/cup_stacking/object_pose.ttl) has four
10 × 10 cm cells. The [lighting grid](../../../my_specs/cup_stacking/image_augmentation.ttl)
splits intensity at 5,250 and temperature at 4,750 K. Each cell requires at least two
successful demonstrations. A rollout counts as covered when both cup cells and the
lighting cell meet the threshold.

| Check | Training cells meeting the minimum | Covered trials | Successes within coverage | Successes outside coverage |
|---|---:|---:|---:|---:|
| Blue cup | 3/4 | 36/50 | 8/36 | 3/14 |
| Pink cup | 4/4 | 50/50 | 11/50 | No trials |
| Lighting | 4/4 | 50/50 | 11/50 | No trials |
| **Combined** | | **36/50 (72%)** | **8/36 (22.22%)** | **3/14 (21.43%)** |

All 14 uncovered trials began in the same blue-cup cell. Of the 39 failed trials,
28 began in covered conditions. Full lighting coverage leaves no outside group for a
lighting comparison.

### Blue cup

![Blue-cup demonstration coverage and rollout success rates by initial position.](blue_cup_coverage.png)

The left panel shows recorded demonstrations and the right panel shows policy success
rate. The table gives the counts behind the colours. Cell indices increase from left to
right and bottom to top.

| Blue-cup cell (x, y) | Demonstrations | Successful trials | Success rate |
|---|---:|---:|---:|
| (0, 0) lower left | 5 | 7/20 | 35.0% |
| (1, 0) lower right | 11 | 0/8 | 0.0% |
| (0, 1) upper left | 1 | 3/14 | 21.4% |
| (1, 1) upper right | 6 | 1/8 | 12.5% |

The lower-right cell had the most demonstrations and no successful trials. The
upper-left cell fell short of the requirement yet produced three successes.
The cell counts alone cannot explain the failures. Other factors varied in each trial.

### Pink cup and lighting

![Pink-cup demonstration coverage and rollout success by starting position.](pink_cup_coverage.png)

The policy succeeded in 10/28 trials with the pink cup starting at y ≥ 6.48 m
and 1/22 below that boundary. This exploratory split suggests a position to investigate
in a second run. It does not isolate the effect of the pink cup.

![Lighting coverage and rollout success by intensity and colour temperature.](lighting_coverage.png)

All four lighting bins met the minimum. Successes ranged from 1/9 in the brighter,
higher-temperature bin to 5/19 in the dimmer, lower-temperature bin.

## Difficulties and resolutions

The first three rows come from the operator's setup and smoke-test observations.
The remaining rows use the saved experiment files. A completed stage can still leave
an unresolved data-quality issue.

| Stage | What happened | Action and evidence | Status |
|---|---|---|---|
| Local authentication | Hugging Face returned HTTP 401 during Windows setup. | The GPU run used local data and saved the model locally. Confirm access before publishing the dataset and checkpoint. | Upload unverified |
| Setup | The VM lacked FFmpeg and uv. The active `env_isaaclab` Conda environment then stopped preflight. | Installed the tools and deactivated Conda in the SSH shell. The next smoke run completed all stages. | Resolved |
| Smoke rollout | The terminal appeared to stop after the policy loaded. | All three smoke trials ultimately finished. For future runs, use `PYTHONUNBUFFERED=1` and check the JSONL after each round. The delay's cause was not confirmed. | Completed |
| Dataset verification | The blue cell (0, 1) had one demonstration. The pose check returned exit code 1. Lighting passed. | Training ran as a separate stage on the original 24 demonstrations. We retained the failed verification as baseline evidence. | Open |
| Boundary warnings | Episode 0 had pink y = 6.582119 m and episode 6 had blue x = 9.002318 m. Each exceeded its grid by about 2 mm. | The verifier excluded each affected cup position from its grid. Each grid therefore counts 23 positions. Both demonstrations remained in training. Recheck the boundary warnings after collection. | Open |
| Model loading | The training configuration contained five fields unsupported by the inference environment. | The course loader removed them before loading the model. The original is preserved in `config-before-rollout.json`. The model completed 50 trials. | Handled by loader |
| First comparison | The command used the literal filename `YOUR_TIMESTAMP.jsonl` and exited 1. | Retried with the path from the rollout log, `outputs/rollout/20261216-104455.jsonl`. The comparison exited 0 and produced three figures. Both attempts appear in `stages.tsv`. | Resolved |
| Run summary | The comparison summary said the verification log was unavailable. Each stage invocation rewrites the summary for its run name. | Found the original verdict in `exp01-verify-40/verify.log`. The six-second final summary covers comparison only. The saved `rollout-summary.md` describes the first comparison attempt, so its timestamps cannot establish rollout duration. | Evidence recovered |
| Failure diagnosis | The headless rollout saved trial outcomes but no evaluation video. | The two dataset videos show the same 24 scripted demonstrations from different cameras. Capture policy rollout screenshots separately before attributing failures to grasping, transport or placement. | Open |

## Follow-up

1. Keep the baseline dataset and checkpoint unchanged. Collect a second dataset under a
   new name. The proposed budget is 80 attempts. Check the actual number saved.
2. Verify that at least two demonstrations cover blue x = 8.80–8.90 m, y = 6.48–6.58 m.
   Also inspect lower-right starts, where the baseline failed all eight trials.
3. Keep the training budget, model and evaluation seed fixed. Compare outcomes on the
   same 50 starts and inspect the pink-cup split again. Record any changed collection
   seed, since a fresh dataset changes which examples the model sees.

### Evidence for the report

The local archive `exp01-cup-stacking-results.tar.gz` contains the following records.
Keep the archive and raw logs outside Git.

| Evidence | Location inside the archive |
|---|---|
| Collection, 46 min 12 s | `outputs/entry_cup_stack/exp01-collect-40/` |
| Ingest and verification, 9 s | `outputs/entry_cup_stack/exp01-verify-40/` |
| Training, 51 min 7 s, and evaluation logs | `outputs/entry_cup_stack/exp01-diffusion-40/` |
| Training configuration and weights | `outputs/train/exp01-diffusion-40/checkpoints/020000/pretrained_model/` |
| Outcome and starting conditions for each trial | `outputs/rollout/20261216-104455.jsonl` |
| Dataset metadata and recordings | `datasets/poeyjeong/cup-stacking-entry/` |
| Cell counts and figures | `stores/cup-stacking-entry/` |

**Still needed for the report** — Record the operator, GlowsAI credit usage from billing,
rollout screenshots and the published dataset and model URLs with their Hub revisions.
Automatic Hub upload was disabled. The repository names printed by the runner do not
confirm publication.
