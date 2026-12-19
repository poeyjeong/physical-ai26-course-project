# Technical Report: Robot Learning from Evaluation Feedback

**Team:** Group 6  
**Task:** Cup Stacking (`HCIS-CupStacking-SingleArm-v0`)  
**Level:** Entry Level Only  
**Primary verification axis:** Object Poses  
**Secondary verification axis:** Image Augmentations

---

## 1. Task Description

### 1.1 Selected manipulation task

**Cup Stacking** was selected as an Entry Level, single-arm manipulation task in which the Franka arm must place the blue cup on the pink cup. Each episode lasts 20 seconds. The environment task description is `pick up the blue cup and place it on the pink cup.`, and the task identifier for the recorded Cup Stacking environment is `HCIS-CupStacking-SingleArm-v0`.

The repository and simulator configuration define the following task objects:

| Item | Definition |
|---|---|
| Blue cup | Tracked rigid object `blue_cup`; initial position `(8.90, 6.48, 1.0) m` |
| Pink cup | Tracked rigid object `pink_cup`; initial position `(9.10, 6.48, 1.0) m` |
| Robot | Franka Panda arm on the right side of the kitchen workspace |
| Episode length | 20 simulated seconds |

### 1.2 Initial state

The unmodified graded evaluator sets the blue-cup initial position to `(8.90, 6.48, 1.0) m` and the pink-cup initial position to `(9.10, 6.48, 1.0) m` in the environment-local frame. Each cup position is randomized independently with x and y jitter from `-0.1` to `0.1 m`; z jitter is zero. The evaluator resamples when the cups land closer than `0.11 m`, because overlapping or nearly overlapping cup starting poses are not valid. The pink and blue cups therefore start approximately `0.20 m` apart before independent jitter.

The robot initial base position is `(9.0, 6.0, 0.9) m` with quaternion `(0.707, 0.0, 0.0, 0.707)`. Its initial joint positions are:

| Joint | Initial position |
|---|---:|
| `panda_joint1` | `0.0 rad` |
| `panda_joint2` | `-pi/4 rad` |
| `panda_joint3` | `0.0 rad` |
| `panda_joint4` | `-3*pi/4 rad` |
| `panda_joint5` | `0.0 rad` |
| `panda_joint6` | `pi/2 rad` |
| `panda_joint7` | `pi/4 rad` |
| `panda_finger_joint1` | `0.04 m` |
| `panda_finger_joint2` | `0.04 m` |

The graded environment also uses a front RGB camera and a wrist RGB camera. Both cameras capture `640 x 480` RGB images. The front camera is positioned at `(7.80362, 6.78599, 1.1197)` in the task camera frame and looks toward the cup workspace. The scene RectLight is randomized independently over intensity `2500-8000 USD units` and colour temperature `3000-6500 K`.

### 1.3 Goal state

The goal is for the blue cup to be centred on the pink cup and stacked with the required vertical offset. Success requires all of the following simultaneously:

- Absolute horizontal x offset no greater than `0.02 m`
- Absolute horizontal y offset no greater than `0.02 m`
- Vertical offset from `0.08 m` to `0.10 m`

The same goal predicate is used in the cup-stacking task configuration and in [`eval/cup_stacking_eval.py`](../eval/cup_stacking_eval.py).

### 1.4 State and action spaces

The policy input is a combination of the Franka robot observations and two RGB camera views. The shared task configuration exposes the following state terms:

- Seven arm joint positions
- Seven arm joint velocities
- Seven relative joint positions
- Seven relative joint velocities
- The previous action
- Joint-position targets
- Wrist RGB image
- Front RGB image

The recorded LeRobot state is the seven-joint `observation.state` vector plus two finger values, giving **9 state values**. The recorded action vector has **8 values**: seven absolute arm-joint-position targets and one gripper command, represented by the 8-dimensional LeRobot action in the recorded datasets. The arm action uses absolute joint-position targets with scale `1.0` and no default offset. The gripper action is a binary joint-position command: open at `0.04 m` and close at `0.0 m` for each finger.

The observation images are front and wrist RGB frames at `640 x 480`.

---

## 2. Data Collection

### 2.1 Collection protocol

All four experiments used the **scripted state-machine collector**; no keyboard teleoperation was used at any point (100% of collected episodes came from the state machine). The recorder wrote only successful attempts to the LeRobot dataset (`--use_lerobot_recorder`), so attempted and saved episode counts differ.

| Experiment | Collection run(s) | Environments | Collection seed | Attempts | Saved demonstrations | Save rate | Total frames | Dataset |
|---|---|---:|---:|---:|---:|---:|---:|---|
| 1 | `exp01-collect-40` | 1 | 42 | 40 | 24 | 60.0% | 14,280 | `cup-stacking-entry` |
| 2 | `exp02-diffusion-160` (collect stage) | 4 | 101 | 160 | 84 | 52.5% | 49,980 | `cup-stacking-entry-v2` |
| 3 | Reused Experiment 2 dataset | - | - | - | - | - | - | `cup-stacking-entry-v2` |
| 4 | `exp04-collect-left-probe`, `exp04-collect-left`, `exp04-collect-right` | 4 | 201, 202, 203 | 60 + 60 + 40 = 160 | 17 + 24 = 41 added (125 total) | 25.6% of added attempts | 74,375 | `cup-stacking-entry-v3` |

Collection timing: Experiment 1 took 46 minutes 12 seconds in one environment; Experiment 4's three collection passes took about 2 hours 30 minutes in total at four environments.

Experiment 4 started from a copy of `cup-stacking-entry-v2` (84 episodes) and added demonstrations from two collection-only blue-cup profiles. The `top_left` probe (60 attempts, seed 201) and its top-up (60 attempts, seed 202) together yielded 17 valid demonstrations; the `top_right` pass (40 attempts, seed 203) yielded 24. The resulting `cup-stacking-entry-v3` has 125 episodes.

### 2.2 Dataset parameters

| Parameter | `cup-stacking-entry` (Experiment 1) | `cup-stacking-entry-v2` (Experiments 2, 3) | `cup-stacking-entry-v3` (Experiment 4) |
|---|---|---|---|
| Episode count | 24 | 84 | 125 |
| Total frames | 14,280 | 49,980 | 74,375 |
| Frames per episode | 595 | 595 | 595 |
| Frame rate | 60 Hz | 60 Hz | 60 Hz |
| State dimension | 9 values | 9 values | 9 values |
| Action dimension | 8 values | 8 values | 8 values |
| Observation cameras | Front RGB and wrist RGB | Front RGB and wrist RGB | Front RGB and wrist RGB |
| Camera resolution | `640 x 480` per view | `640 x 480` per view | `640 x 480` per view |
| Collector | Scripted state machine | Scripted state machine | Scripted state machine |
| Teleoperation | Not used | Not used | Not used |
| Episode length | 20 simulated seconds | 20 simulated seconds | 20 simulated seconds |

The report's main results use **`cup-stacking-entry-v2`** (84 episodes, 49,980 frames, 595 frames per 20-second episode at 60 Hz), recorded in Experiment 2 and reused unchanged in Experiment 3. Its recorded observation dimension is the 9-value state vector plus two `640 x 480 x 3` RGB camera streams; its action is the 8-value vector defined in Section 1.4.

### 2.3 Collection-side configuration

The collection environment applied the declared collection-side modifications to align recording with the graded rollout. The rollout itself used the unmodified course evaluation file, and its SHA-256 matched the evaluation file at code revision `31d0c66` (`5e9afa822474f600885af7c8a79fa6d0b5988bf34450e8aca6e582d06f6b83cf`).

| Setting | Collection value |
|---|---|
| Blue-cup centre | `(8.90, 6.48, 1.0) m` |
| Pink-cup centre | `(9.10, 6.48, 1.0) m` |
| Cup x/y jitter | `-0.1` to `0.1 m` for both cups |
| Minimum cup distance | `0.11 m` |
| RectLight intensity | `2500-8000` |
| RectLight colour temperature | `3000-6500 K` |
| Object reference weights | Name `0.5`, color `0.5` |

Two further collection-side declarations took effect in later experiments:

- **Graded success criterion for recording (Experiment 2 onward).** The state machine's `success_mask` was aligned with the graded criterion from Experiment 2 onward: `|dx|, |dy| <= 0.02 m` and `0.08 <= dz <= 0.10 m`. Experiment 1 used the shipped test (blue within `±0.05 m` in x/y with no height check), so its 24 demonstrations were not guaranteed to satisfy the graded criterion and were not audited against it. A CPU audit (`team_docs/tools/audit_cup_stack_demos.py`, `--strict`) checks each demonstration's last-frame `object_position` against the graded criterion.
- **Collection-only start-range profiles (Experiment 4).** An environment variable `CUP_STACKING_COLLECTION_PROFILE` restricted the blue-cup spawn range to `top_left` (blue x `8.80-8.90 m`, y `6.48-6.58 m`) or `top_right` (blue x `8.90-9.00 m`, y `6.48-6.58 m`) for targeted collection passes. The pink-cup ranges and lighting ranges were unchanged, and the graded rollout still uses the full `±0.1 m` start box in `eval/`.

The blue-cup and pink-cup area boxes used by verification are:

- Blue cup: x `8.80-9.00 m`, y `6.38-6.58 m`
- Pink cup: x `9.00-9.20 m`, y `6.38-6.58 m`

### 2.4 Dataset publication

**Hugging Face dataset URL (Experiments 2 and 3):** [Sunnyshineshow/cup-stacking-entry-v2](https://huggingface.co/datasets/Sunnyshineshow/cup-stacking-entry-v2)

**Hugging Face dataset revision:** `7db39277cc1620741aa8288bc4c8868bb584df4d` (public, ungated, `main`)

The Experiment 1 dataset `cup-stacking-entry` was not uploaded: automatic Hub upload was disabled in Experiment 1 and the dataset remains a local archive. The Experiment 4 dataset `cup-stacking-entry-v3` and its checkpoint were also not uploaded; they remained on the GlowsAI instance.

![LeRobot dataset visualizer showing Episode 0 of Sunnyshineshow/cup-stacking-entry-v2.](experiments/experiment_02/lerobot_visualizer_v2.png)

*Figure 1. LeRobot dataset visualizer for `Sunnyshineshow/cup-stacking-entry-v2`, Episode 0 (49,980 frames, 84 episodes, 60 fps; frame 289/594 shown). The front and wrist camera streams, the task instruction, and the action and observation.state plots are visible. Captured from the provided LeRobot visualizer at `huggingface.co/spaces/lerobot/visualize_dataset?dataset=Sunnyshineshow/cup-stacking-entry-v2&episode=0` on dataset revision `7db39277cc1620741aa8288bc4c8868bb584df4d`.*

**Collection operator:** [TBD]
<!-- Pull the operator name from the GlowsAI run operator notes or experiment log. -->

---

## 3. Policy Training

### 3.1 Model architecture

All four experiments used **Diffusion Policy** with a **ResNet-18** visual encoder and **DDPM**. The policy conditions on two observations and predicts a 16-step action chunk. The controller executes eight actions per chunk. The architecture was not modified between experiments.

### 3.2 Isaac Sim setup

| Parameter | Value |
|---|---|
| Platform | GlowsAI, one NVIDIA L40S |
| Driver | 580.126.09 |
| Isaac Sim | 5.1.0 |
| LeRobot | 0.4.4 |
| PyTorch | 2.7.0 |
| Policy | Diffusion Policy |
| Visual encoder | ResNet-18 |
| Diffusion method | DDPM |
| Observations conditioned | 2 |
| Prediction horizon | 16 steps |
| Actions executed per chunk | 8 |

### 3.3 Training procedure and hyperparameters

| Hyperparameter | Value |
|---|---:|
| Optimizer | Adam |
| Learning rate | `0.0001` |
| Weight decay | `0.000001` |
| Schedule | Cosine |
| Warm-up steps | 500 |
| Training seed | 1000 |
| Batch size | 8 |

| Experiment | Dataset | Training updates | Epoch equivalents | Evaluated checkpoints | Wall-clock time | Final training loss |
|---|---|---:|---:|---|---:|---:|
| 1 | `cup-stacking-entry` (24 episodes) | 20,000 | 11.20 | `020000` | 51 min 7 s | 0.006 |
| 2 | `cup-stacking-entry-v2` (84 episodes) | 30,000 | 4.80 | `007500`, `015000`, `022500`, `030000` | 1 h 15 min | 0.004 |
| 3 | `cup-stacking-entry-v2` (84 episodes) | 60,000 | 9.60 | `015000`, `030000`, `045000`, `060000` | 2 h 30 min 27 s | 0.003 |
| 4 | `cup-stacking-entry-v3` (125 episodes) | 30,000 | 3.20 | `030000` | 1 h 14 min 36 s | 0.004-0.005 |

Checkpoints were saved every 7,500 updates in Experiments 2 and 4 and every 15,000 updates in Experiment 3; Experiment 1 kept the final `020000` checkpoint. The optimizer settings, batch size, training seed and model configuration were held fixed; only the dataset, number of updates and checkpoint interval changed. The best measured model is Experiment 3's `060000` checkpoint on `cup-stacking-entry-v2`.

### 3.4 Model publication and compute usage

**Published Hugging Face model URL (best checkpoint, Experiment 3 `060000`):** [Sunnyshineshow/exp03-diffusion-60k](https://huggingface.co/Sunnyshineshow/exp03-diffusion-60k)

**Hugging Face model revision:** `3117e5dab5f7f2b705808cc1477d5c59d704ff3b` (public)

Experiment 2's 30,000-update policy is also public: [Sunnyshineshow/cup-stacking-entry-v2-diffusion](https://huggingface.co/Sunnyshineshow/cup-stacking-entry-v2-diffusion), revision `cb1531f467f10851571d4ab5acab9b8bfdc5e7ca`. The Experiment 4 policy was not uploaded; it stayed on the GlowsAI instance.

**GlowsAI credit usage:** The complete Experiment 2 pipeline run (4 h 35 min, collection through compare) used approximately 2.3 of the team's 50 credits. Per-run billing totals for Experiments 1, 3 and 4 were not recorded. The instance was released after the final run.

---

## 4. Experimental Results

The four experiments build on one another. Experiment 1 established the baseline; Experiment 2 changed data quantity, demonstration validity and training length together; Experiment 3 tested a longer training schedule on the established dataset; Experiment 4 tested whether targeted collection in the weakest start region would raise accuracy.

| Experiment | Main change | Dataset | Training updates | Headline rollout result |
|---|---|---|---:|---|
| 1 | Baseline (24 demos, shipped success check) | `cup-stacking-entry` | 20,000 | 11/50 (22%), seed 42 |
| 2 | Graded-valid demonstrations, 4-env collection, 30,000 updates | `cup-stacking-entry-v2` | 30,000 | 21/50 (42%), seed 42 |
| 3 | Longer training, 60,000 updates | `cup-stacking-entry-v2` | 60,000 | 23/50 (46%), seed 42; 22/50 (44%), seed 43 |
| 4 | Targeted top-band collection into v3, 30,000 updates | `cup-stacking-entry-v3` | 30,000 | 20/50 (40%), seed 42; 19/50 (38%), seed 43 |

Unless stated otherwise, the policy referred to in this section is Experiment 3's final `060000` checkpoint, trained on `cup-stacking-entry-v2`.

### 4.1 Data Quality Analysis

#### 4.1.1 Selected generalization axes

The report's primary measurement axis is **Object Poses**. The secondary quality gate is **Image Augmentations**. Both specifications are checked from the recorded dataset in the same verification run.

The selected Knowledge Representation specifications are:

- [Object Poses specification](../my_specs/cup_stacking/object_pose.ttl)
- [Image Augmentations specification](../my_specs/cup_stacking/image_augmentation.ttl)

The specification areas follow the graded evaluator's start box: each cup is spawned at centre `(8.90, 6.48)` (blue) or `(9.10, 6.48)` (pink) with independent `-0.1` to `0.1 m` x/y jitter, giving the blue-cup box x `8.80-9.00 m` / y `6.38-6.58 m` and the pink-cup box x `9.00-9.20 m` / y `6.38-6.58 m`. Each box is split at its midpoint into a `2 x 2` grid of `10 cm x 10 cm` cells (blue midpoint x `8.90`, pink midpoint x `9.10`; y midpoint `6.48`), with a minimum of two successful demonstrations per cell. Two episodes per cell is the smallest threshold that prevents one lucky recording from covering a cell while keeping the minimum total (16 episodes across eight cells) achievable in one collection run.

The lighting specification covers the evaluator's RectLight range: intensity `2500-8000` split at `5250` and colour temperature `3000-6500 K` split at `4750 K`, also for a `2 x 2` grid with a minimum of two successful episodes per cell. The shipped recording defaults covered only intensity 4500-5500 and 5300-5900 K, so the collection configuration was widened to make the lighting specification reachable.

| Object | Area | Grid | Minimum episodes per cell |
|---|---|---|---:|
| Blue cup | x `8.80-9.00 m`, y `6.38-6.58 m` | `2 x 2` | 2 |
| Pink cup | x `9.00-9.20 m`, y `6.38-6.58 m` | `2 x 2` | 2 |

#### 4.1.2 Dataset verification results

In Experiment 1, the verification stage took 9 seconds. Lighting passed fully at **4/4 cells**. The blue-cup pose requirement fell short at **3/4 cells** because the upper-left blue-cup cell contained only one successful demonstration. The pink-cup pose requirement passed at **4/4 cells**.

`scripts/store.py verify` was run after every dataset ingest; the strict audit (`team_docs/tools/audit_cup_stack_demos.py --strict`) checks each demonstration's final frame against the graded criterion.

| Experiment | Dataset | Blue cup | Pink cup | RectLight | Strict demo audit |
|---|---|---:|---:|---:|---:|
| 1 | `cup-stacking-entry` | 3/4 | 4/4 | 4/4 | Not run |
| 2 | `cup-stacking-entry-v2` | 4/4 | 4/4 | 4/4 | 84/84 |
| 3 | `cup-stacking-entry-v2` (reused) | 4/4 | 4/4 | 4/4 | 84/84 |
| 4 | `cup-stacking-entry-v3` | 4/4 | 4/4 | 4/4 | 125/125 |

Experiment 1's pose verification returned exit code `1`; the lighting check passed. Training was a separate stage and ran on the original 24 demonstrations despite this failed pose verification. The failed result was retained as baseline evidence rather than silently corrected.

Two boundary warnings also occurred in Experiment 1: episode 0 had pink-cup y `6.582119 m`, and episode 6 had blue-cup x `9.002318 m`. Each exceeded its nominal grid area by approximately `2 mm`; the verifier excluded those cup positions from their grids. Both demonstrations remained in training. The affected grids therefore counted 23 positions rather than 24.

Experiment 2 had eight boundary warnings across seven episodes (four blue-cup and four pink-cup positions a few millimetres outside their areas, for example episode 16 blue x = `9.001541 m` and episode 80 pink x = `9.202944 m`). Each position grid counted 80 of 84 demonstrations; the affected demonstrations remained in training and both specifications still passed. Experiment 3 reused the same dataset and verification result. Experiment 4's `cup-stacking-entry-v3` passed both specifications at 4/4 cells each, and its strict audit was **125/125** graded-valid.

Verification logs are preserved in each run's `verify.log` and `audit.log` (for example `outputs/entry_cup_stack/exp02-diffusion-160/verify.log`, `outputs/entry_cup_stack/exp03-diffusion-60k/verify.log` and `outputs/entry_cup_stack/exp04-diffusion-v3/verify.log`).

#### 4.1.3 Coverage figures

![Blue-cup demonstration coverage and rollout success rates by initial position.](experiments/experiment_03/blue_cup_coverage.png)

*Figure 2. Blue-cup coverage in the 2 x 2 pose grid (left) and Experiment 3 checkpoint `060000` rollout success rate per cell on rollout seed 43 (right).*

![Pink-cup demonstration coverage and rollout success by starting position.](experiments/experiment_03/pink_cup_coverage.png)

*Figure 3. Pink-cup coverage and rollout success in the 2 x 2 pose grid for Experiment 3 checkpoint `060000`, rollout seed 43.*

![Lighting coverage and rollout success by intensity and colour temperature.](experiments/experiment_03/lighting_coverage.png)

*Figure 4. RectLight coverage and rollout outcomes across four intensity and colour-temperature cells for Experiment 3 checkpoint `060000`, rollout seed 43.*

The left panel of each figure shows recorded demonstrations per cell against the minimum of two; the right panel shows policy success rate per cell. The figures were generated by the `store.py compare` stage for the `060000` checkpoint on rollout seed 43 (`outputs/rollout/20261218-140757.jsonl`).

#### 4.1.4 Rollout success within and beyond dataset coverage

In Experiment 1, the coverage gap in the blue-cup grid split the rollout into `36/50` covered trials (combined across both specifications) and `14/50` outside trials, all in the same blue-cup cell.

| Check (Experiment 1) | Covered trials | Successes within coverage | Successes outside coverage |
|---|---:|---:|---:|
| Blue cup | 36/50 | 8/36 (22.22%) | 3/14 (21.43%) |
| Pink cup | 50/50 | 11/50 (22.0%) | No trials |
| Lighting | 50/50 | 11/50 (22.0%) | No trials |
| **Combined** | **36/50 (72%)** | **8/36 (22.22%)** | **3/14 (21.43%)** |

The difference in success rate was **0.79 percentage points**: 22.22% in covered conditions versus 21.43% outside coverage (Fisher exact p = 1.0). There were only 14 trials outside coverage, all in the same blue-cup cell. This run provides no evidence that crossing the coverage threshold predicts success.

From Experiment 2 onward the dataset covered every rollout start on both axes. Each 50-trial rollout reported `50/50 runs (100%)` in distribution on both `object_pose` and `image_augmentation`, and the combined block reported `RESULT: the dataset covers every rollout run on every axis`, with `success N/50 covered vs 0/0 not covered`. With no outside-coverage trials remaining, the inside-versus-outside comparison is undefined for Experiments 2-4.

| Run (checkpoint, seed) | Trials | Covered on both axes | Success within coverage | Success outside coverage |
|---|---:|---:|---:|---:|
| Exp 1 (`020000`, seed 42) | 50 | 36/50 (72%) | 8/36 (22.22%) | 3/14 (21.43%) |
| Exp 2 (`030000`, seed 42) | 50 | 50/50 (100%) | 21/50 (42.0%) | No trials |
| Exp 3 (`060000`, seed 42) | 50 | 50/50 (100%) | 23/50 (46%) | No trials |
| Exp 3 (`060000`, seed 43) | 50 | 50/50 (100%) | 22/50 (44%) | No trials |
| Exp 4 (`030000`, seed 42) | 50 | 50/50 (100%) | 20/50 (40%) | No trials |
| Exp 4 (`030000`, seed 43) | 50 | 50/50 (100%) | 19/50 (38%) | No trials |

#### 4.1.5 Data sufficiency assessment

Experiment 1's dataset was not sufficient: it missed a blue-cup pose cell and left 14 trials outside coverage.

Experiments 2 and 3 used `cup-stacking-entry-v2`, which met every coverage requirement and covered every rollout start, yet success was 21/50 (42.0%) in Experiment 2 and 23/50 (46%) on seed 42 in Experiment 3 (22/50, 44%, on seed 43). Complete coverage is therefore not sufficient for high success: failures occur inside covered cells. The clearest concentration is the blue top band, which succeeded at 11/51 (22%) versus 34/49 (69%) in the bottom band in Experiment 3, while the blue lower-right cell received the most demonstrations (46 in v2) and reached 14/16 (88%).

Experiment 4 tested whether adding demonstration volume to the weak top band closes the gap. `cup-stacking-entry-v3` raised the top-band share of training data from 24% (20/84) to 49% (61/125), but the retrained 30,000-update model's top-band success stayed at 10/51 (20%) and overall success fell to 39/100 (39%) from Experiment 3's 45/100 (45%; two-sided Fisher p ≈ 0.47). The Experiment 4 run saw 3.2 training passes over v3 at 30,000 updates versus 9.6 passes for Experiment 3 at 60,000 updates on v2, so under-training is a caveat; a longer v3 run was not completed before the deadline. Experiment 3's 60,000-update checkpoint on v2 remains the best measured model.

#### 4.1.6 Changes in subsequent collection iterations

1. **Experiment 1 to Experiment 2.** Collection increased from 40 attempts in one environment to 160 attempts in four environments (collection seed 101), and the state-machine success check was aligned with the graded criterion. Training rose from 20,000 to 30,000 updates with checkpoints every 7,500. Result: 84 graded-valid demonstrations, both specifications passed, and rollout success rose from 11/50 (22%) to 21/50 (42%).
2. **Experiment 2 to Experiment 3.** No new collection; the same v2 dataset was kept, and training doubled to 60,000 updates with checkpoints every 15,000 and a seed-43 confirmation run. Result: 23/50 (46%) on seed 42 and 22/50 (44%) on seed 43. The checkpoint curve was non-monotonic, and the per-cell analysis identified the blue top band as the weak region (11/51 successes versus 34/49 in the bottom band).
3. **Experiment 3 to Experiment 4.** Targeted top-band collection built `cup-stacking-entry-v3`: 17 demonstrations were added from the `top_left` profile (120 attempts) and 24 from `top_right` (40 attempts), for 125 total episodes. A 30,000-update retrain on v3 scored 20/50 (40%) on seed 42 and 19/50 (38%) on seed 43, a negative result; the top band stayed at 20%.
4. **Remaining follow-up.** A 45,000-60,000 update run on v3, ideally with balanced sampling across start cells, would separate under-training from data composition. It was not run before the submission deadline, and the best measured model remains Experiment 3's `060000` checkpoint on v2.

### 4.2 Quantitative and Qualitative Results of Policy Models

#### 4.2.1 Training loss

![Training loss falls from 0.797 at step 200 to 0.003 at step 60,000 on a logarithmic scale.](experiments/experiment_03/training_loss.png)

*Figure 5. Diffusion Policy training loss in Experiment 3 at every 200 updates, on a logarithmic scale.*

All four runs used the same training objective and showed a smooth fall in mean loss. Experiment 1's loss fell from `0.800` at step 200 to `0.024` at step 5000, `0.014` at step 10000, `0.00582` in the final W&B local summary, and `0.006` at step 20000 in the rounded interval log; its W&B run is [tkcfuwvk](https://wandb.ai/physical-ai-team-6-nthu-115/lerobot/runs/tkcfuwvk). Experiment 2's loss fell from `0.797` to `0.023` at step 5000, `0.012` at step 15000 and `0.004` at step 30000. Experiment 3's loss fell to `0.003` at step 60000 (Figure 5; annotated 0.797, 0.023, 0.015 and 0.003), and Experiment 4 reached `0.004-0.005` at step 30000. Experiments 2-4 logged loss to `train.log` every 200 steps with W&B disabled (`--no-wandb`).

Low loss did not imply a working policy: in Experiment 2, success was 0/50 at 22,500 updates even though loss was already 0.006, and success appeared only at 30,000 updates as the cosine learning-rate schedule reached zero. In Experiment 3 the checkpoint success curve was non-monotonic (Section 4.2.2). Training loss measures fit to demonstrations, not closed-loop stacking performance.

#### 4.2.2 Rollout success rate

Each evaluation used the unmodified `eval/cup_stacking_eval.py`, 50 trials at fixed start seeds and 20 simulated seconds per trial. A trial counted as successful when the blue cup satisfied the goal state defined in Section 1.3 (within 2 cm in x and y, and 8-10 cm above the pink cup). Experiments 2-4 ran four parallel environments per 50-trial evaluation; Experiment 1 used one environment.

| Experiment | Checkpoint | Rollout seed | Trials | Successes | Success rate (Wilson 95% CI) |
|---|---|---|---:|---:|---:|
| 1 | `020000` | 42 | 50 | 11 | 22.0% (12.8-35.2%) |
| 2 | `030000` | 42 | 50 | 21 | 42.0% (29.4-55.8%) |
| 3 | `060000` | 42 | 50 | 23 | 46% (33-60%) |
| 3 | `060000` | 43 | 50 | 22 | 44% |
| 3 | `060000` | 42 + 43 | 100 | 45 | 45% (36-55%) |
| 4 | `030000` | 42 | 50 | 20 | 40% |
| 4 | `030000` | 43 | 50 | 19 | 38% |
| 4 | `030000` | 42 + 43 | 100 | 39 | 39% (30-49%) |

Experiment 2 nearly doubled Experiment 1's success (21/50 vs 11/50; two-sided Fisher exact p = 0.053, one-sided 0.026), with dataset size, demonstration validity and training length changing together. Experiment 3's gain over Experiment 2 was not statistically meaningful (23/50 vs 21/50 on the same starts; two-sided Fisher p ≈ 0.84), and its two seeds agreed at 46% and 44%. Experiment 4's pooled rate (39/100) was below Experiment 3's (45/100) but not distinguishable with two seeds (two-sided Fisher p ≈ 0.47).

| Checkpoint | Experiment 2, seed 42 | Experiment 3, seed 42 |
|---|---:|---:|
| `007500` | 0/50 | not evaluated |
| `015000` | 0/50 | 0/50 |
| `022500` | 0/50 | not evaluated |
| `030000` | 21/50 | 19/50 |
| `045000` | not evaluated | 6/50 |
| `060000` | not evaluated | 23/50 |

The checkpoint sweep shows a sharp late jump rather than a monotonic learning curve: Experiment 2 succeeded only at 30,000 updates; Experiment 3 varied from 0% at 15,000 to 38% at 30,000, 12% at 45,000 and 46% at 60,000. Its final checkpoint is the only one also evaluated on seed 43 (22/50, 44%).

#### 4.2.3 Rollout screenshots

![Experiment 3 policy rollout in Isaac Sim.](experiments/experiment_03/rollout_vnc_seed42.png)

*Figure 6. Non-headless rollout of the Experiment 3 policy (`060000` checkpoint, seed 42) on the VNC desktop: the blue cup is held above the pink cup during placement. Both captured episodes succeeded (`outputs/rollout/20261219-014819.jsonl`).*

The screenshot was captured from the Isaac Sim viewport while `scripts/rollout.py` ran without `--headless` for two episodes on the VNC display (`DISPLAY=:1`) with seed 42; both episodes completed successfully. The 50-trial evaluation runs reported above are headless: they save trial outcomes and start conditions in their rollout JSONL files but no video. This desktop screenshot is therefore the policy-rollout visual evidence; the camera views in Figure 1 show the scripted demonstrations, not the learned policy.

#### 4.2.4 Rollout store comparison

`scripts/store.py compare` was run against the two specification files for every rollout log. For the best model, both seed-42 and seed-43 comparisons report all 50 runs in distribution on `object_pose` and on `image_augmentation`; the combined block reports 50/50 runs in distribution with 23/50 (seed 42) and 22/50 (seed 43) successes. The seed-42 comparison for the `060000` checkpoint reads:

```text
Store   : stores/cup-stacking-entry-v2
Spec    : object_pose
Rollout : 20261218-132945  (eval/cup_stacking_eval.py, seed 42)
Runs    : 50 finished, 23 succeeded

[blue_cup] your area x=8.800..9.000 y=6.380..6.580, cell 0.1 x 0.1, 2x2 cells, >= 2 episodes each
  covered: 4/4 sampled cells, 50/50 runs (100%)
  success: 23/50 covered vs 0/0 not covered

[pink_cup] your area x=9.000..9.200 y=6.380..6.580, cell 0.1 x 0.1, 2x2 cells, >= 2 episodes each
  covered: 4/4 sampled cells, 50/50 runs (100%)
  success: 23/50 covered vs 0/0 not covered

In distribution (covered on every axis: object_pose): 50/50 runs (100%)
  success 23/50 in distribution vs 0/0 outside

RESULT: the dataset covers every rollout run
```

The combined block for the same rollout reads:

```text
COMBINED (all spec files together)
Rollout : 20261218-132945
Specs   : object_pose, image_augmentation

In distribution on every axis (object_pose, image_augmentation): 50/50 runs (100%)
  success 23/50 in distribution vs 0/0 outside

RESULT: the dataset covers every rollout run on every axis
```

The other comparisons reported: Experiment 2 seed 42, 50/50 in distribution, 21/50; Experiment 3 seed 43 (rollout `20261218-140757`), 50/50, 22/50; Experiment 4 seed 42 and seed 43, 50/50 each, 20/50 and 19/50. The compare logs are `outputs/entry_cup_stack/exp02-diffusion-160/compare.log`, `outputs/entry_cup_stack/exp03-diffusion-60k/compare_060000_seed42.log` and `compare_060000_seed43.log`, and `outputs/entry_cup_stack/exp04-diffusion-v3/compare_030000_seed42.log` and `compare_030000_seed43.log`.

#### 4.2.5 Per-cell outcomes and failure analysis

Pooling each experiment's two seeds (100 trials each), the per-blue-cup-cell results are:

| Blue-cup cell (x, y) | v2 demos | Exp 3 success (100 trials) | v3 demos | Exp 4 success (100 trials) |
|---|---:|---:|---:|---:|
| RB (x >= 8.90, y < 6.48) | 46 | 14/16 (88%) | 46 | 8/16 (50%) |
| LB (x < 8.90, y < 6.48) | 18 | 20/33 (61%) | 18 | 21/33 (64%) |
| RT (x >= 8.90, y >= 6.48) | 15 | 8/19 (42%) | 41 | 6/19 (32%) |
| LT (x < 8.90, y >= 6.48) | 5 | 3/32 (9%) | 20 | 4/32 (13%) |
| Top band (RT + LT) | 20 (24%) | 11/51 (22%) | 61 (49%) | 10/51 (20%) |
| Bottom band (RB + LB) | 64 (76%) | 34/49 (69%) | 64 (51%) | 29/49 (59%) |

In Experiment 3 the top band succeeded at 11/51 (22%) and the bottom band at 34/49 (69%); the least-covered cell LT (5 demonstrations in v2) succeeded 3/32 (9%). Experiment 4 tripled the top-band demonstration count (20 to 61) but top-band success remained 10/51 (20%) and overall success fell from 45/100 to 39/100. The pooled changes in individual cells are based on only 16-33 trials per cell and are not individually significant. Experiment 2's single seed-42 evaluation had already shown the same skew: the lower-right blue cell had 43 demonstrations but succeeded 1/8 (12.5%), while the lower-left cell succeeded 13/20 (65.0%). Its exploratory pink-cup split (y >= 6.48 m: 15/28, 53.6%; y < 6.48 m: 6/22, 27.3%; Experiment 1: 10/28 vs 1/22) and lighting-bin range (3/9 to 10/19) were not controlled and should be treated as hypotheses.

---

## 5. Discussion and Lessons Learned

### 5.1 Failure cases

Experiment 1's policy achieved 11/50 successes. The failures include all eight trials in the blue-cup lower-right cell, although this cell had the most demonstrations in the dataset. Only 1/8 trials succeeded in the upper-right blue-cup cell and 3/14 succeeded in the uncovered upper-left cell. The exploratory pink-cup y split is also not conclusive. The headless rollout saved trial outcomes and starting conditions but no evaluation video, so no video evidence is available to attribute failures to grasping, transport or placement.

Experiment 2 reached 21/50. The lower-right cell still had the most demonstrations (43) and almost no successful trials (1/8, compared with 0/8 with 11 demonstrations in Experiment 1). The lower-left cell improved from 7/20 (35.0%) to 13/20 (65.0%). The pink-cup split persisted (15/28 vs 6/22) and lighting-bin success ranged from 3/9 to 10/19. Cell counts alone still did not explain the failures.

Experiment 3 reached 23/50 on seed 42 and 22/50 on seed 43. Failures concentrated in the blue top band: 11/51 (22%) success versus 34/49 (69%) in the bottom band, with the least-covered cell (LT, 5 demonstrations) at 3/32 (9%). The checkpoint curve was non-monotonic (0/50 at 15,000, 19/50 at 30,000, 6/50 at 45,000, 23/50 at 60,000 on seed 42), so an intermediate checkpoint was not a usable substitute for the final model.

Experiment 4 reached 20/50 and 19/50 after targeted top-band collection; its top band stayed at 10/51 (20%) despite top-band demonstrations rising from 20 to 61 of 125. The pooled overall success fell from 45/100 to 39/100, though the difference is not statistically distinguishable (two-sided Fisher p ≈ 0.47). Across all experiments the rollout logs record each trial's outcome and starting conditions, not its final pose or failure stage, so these explanations remain at the level of start-cell associations rather than identified failure phases.

### 5.2 The impact of data coverage

The two specifications were chosen so that a reachable, verifiable target exists at recording time, which first required aligning the recording-side spawn centres and light ranges with `eval/` (Section 2.3). That alignment made the recording distribution comparable with the graded starts and lighting; without it, most evaluation conditions would have fallen outside the recorded support.

Coverage acted as a quality gate, not as a performance predictor. In Experiment 1 the dataset missed one pose cell and coverage was partial (36/50 trials); success inside versus outside coverage differed by 0.79 percentage points (8/36 vs 3/14) and was uninformative because only 14 outside trials existed. In Experiments 2-4 both specifications covered 100% of rollout starts on every axis, so the comparison has no outside-coverage group and every trial is in distribution. Success in those covered, in-distribution conditions was 42%, 46%/44%, and 40%/38%, respectively. The remaining failures are therefore not caused by unseen start poses or lighting; they are policy errors inside the sampled distribution.

The per-cell results show that coverage counts alone do not explain success. The blue lower-right cell had the most demonstrations in v2 yet succeeded 1/8 in Experiment 2, and the targeted Experiment 4 increase in the top band did not raise top-band success. The strict audit also separates coverage of the initial pose from validity of the final stack: Experiment 1 used the looser state-machine success test, while 84/84 demonstrations of v2 and 125/125 of v3 met the graded criterion at the last frame.

### 5.3 Technical and platform limitations

- **Instance setup.** The fresh GlowsAI instance had an active `env_isaaclab` Conda environment, which stopped preflight, and was missing FFmpeg and both virtual environments. Deactivating Conda and letting the setup stage install them resolved this.
- **W&B logging.** An account could not be created (signup failed), so Experiments 2-4 ran with W&B disabled (`--no-wandb`); loss was written to `train.log` every 200 steps and plotted from there. Experiment 1 has a W&B run (tkcfuwvk).
- **Training configuration loader.** The loader removed five training-config fields unsupported by the inference environment while preserving the original configuration in `config-before-rollout.json`.
- **Verification JSON defect.** `scripts/store.py verify --json` and `compare --json` fail with `TypeError: Object of type Decimal is not JSON serializable` whenever the Image Augmentations specification is included in the run. Verification and comparison were read from the plain-text reports; the course script was not modified.
- **Headless rollout video.** `scripts/rollout.py` has no video flag and `--headless` saves no video. The only policy rollout screenshot is the two-episode VNC desktop capture in Figure 6; rollout logs also carry no final pose or failure stage, which limits failure attribution.
- **Hub account and uploads.** The public repositories are on the `Sunnyshineshow` Hugging Face account rather than the team's `poeyjeong` account. The Experiment 1 dataset was not uploaded (automatic upload disabled), and the Experiment 4 dataset and checkpoint were not uploaded (they remained on the released GlowsAI instance).
- **Experimental power.** Each comparison uses 50 trials per seed and at most two seeds; differences of a few episodes (for example 45/100 vs 39/100, p ≈ 0.47) are not statistically distinguishable.

### 5.4 Future improvements

- Complete the longer v3 training run (45,000-60,000 updates, optionally with cell-balanced sampling) to separate under-training (3.2 passes at 30,000 updates) from data composition.
- Add per-trial final-pose and failure-stage logging, and capture policy rollout video, so failures can be attributed to grasping, transport or placement rather than associated with start cells.
- Use more rollout seeds or larger trial counts when comparing recipes; a single 50-trial seed leaves modest differences unresolved.
- Publish every reported dataset and checkpoint with its recorded revision, and use the team's `poeyjeong` Hugging Face account if the grader requires team-account repositories.
- If a run is executed without W&B, keep the `train.log` loss-interval recording convention so training curves remain reproducible.

### 5.5 Key lessons and insights

- Recording around the graded evaluation's start and lighting ranges makes the pose and lighting specifications reachable and comparable with rollout conditions; with the shipping defaults the specifications could not be met.
- Judge demonstrations by the graded criterion at the final frame, not only by the state machine's success bit: the shipped success check is looser than the graded success condition.
- Coverage is a gate, not a guarantee: full coverage on every axis removed the inside-versus-outside contrast and success still plateaued around 45%.
- Training loss is not a reliable indicator of rollout success: in Experiment 2 a checkpoint at 22,500 updates had loss 0.006 and 0/50 success, and Experiment 3's checkpoint curve varied from 0% to 46%. Evaluate checkpoints on the rollout task.
- Targeted data can produce a clean negative result: adding 41 top-band demonstrations and raising the top-band share from 24% to 49% did not raise top-band success. Report the negative result and name the confound (training passes) rather than repeating the same recipe.

---

## 6. Work Distribution

The following contribution percentages must sum to exactly 100%:

| Team member | Responsibilities | Contribution |
|---|---|---:|
| [TBD] | [TBD] | [TBD]% |
| [TBD] | [TBD] | [TBD]% |
| [TBD] | [TBD] | [TBD]% |
| [TBD] | [TBD] | [TBD]% |
| [TBD] | [TBD] | [TBD]% |
| [TBD] | [TBD] | [TBD]% |

<!-- Replace each `[TBD]` name and responsibility with the six-member contribution list agreed
by the team. Replace each `[TBD]%` with a numeric percentage; verify the six values sum to 100%.
Use the team membership and contribution records as the source. -->

---

## 7. Resources and References

### Team resources

- Team GitHub repository: [poeyjeong/physical-ai26-course-project](https://github.com/poeyjeong/physical-ai26-course-project)
- Experiment 1 code revision: [`aaa5267`](https://github.com/poeyjeong/physical-ai26-course-project/tree/aaa5267)
- Experiment 2 code revision: [`31d0c66`](https://github.com/poeyjeong/physical-ai26-course-project/tree/31d0c66)
- Experiment 3 code revision: [`c6c32b7`](https://github.com/poeyjeong/physical-ai26-course-project/tree/c6c32b7)
- Experiment 4 code revision: [`60fdeb6`](https://github.com/poeyjeong/physical-ai26-course-project/tree/60fdeb6)
- Experiment 1 W&B run: [tkcfuwvk](https://wandb.ai/physical-ai-team-6-nthu-115/lerobot/runs/tkcfuwvk)

### Hugging Face resources

| Resource | URL | Revision |
|---|---|---|
| Dataset, Experiments 2 and 3 (`cup-stacking-entry-v2`) | [Sunnyshineshow/cup-stacking-entry-v2](https://huggingface.co/datasets/Sunnyshineshow/cup-stacking-entry-v2) | `7db39277cc1620741aa8288bc4c8868bb584df4d` |
| Best checkpoint, Experiment 3 (`060000`) | [Sunnyshineshow/exp03-diffusion-60k](https://huggingface.co/Sunnyshineshow/exp03-diffusion-60k) | `3117e5dab5f7f2b705808cc1477d5c59d704ff3b` |
| Experiment 2 policy (`030000`) | [Sunnyshineshow/cup-stacking-entry-v2-diffusion](https://huggingface.co/Sunnyshineshow/cup-stacking-entry-v2-diffusion) | `cb1531f467f10851571d4ab5acab9b8bfdc5e7ca` |

All three repositories are public. The Experiment 1 dataset and the Experiment 4 dataset and checkpoint were not published.

### Experimental evidence

| Experiment | Run logs | Rollout logs | Record |
|---|---|---|---|
| 1 | `outputs/entry_cup_stack/exp01-{collect-40,verify-40,diffusion-40}/` | `outputs/rollout/20261216-104455.jsonl` | [results](experiments/experiment_01/results.md) |
| 2 | `outputs/entry_cup_stack/exp02-diffusion-160/` | `outputs/rollout/20261217-123211.jsonl` | [results](experiments/experiment_02/results.md) |
| 3 | `outputs/entry_cup_stack/exp03-diffusion-60k/` | `20261218-114003.jsonl` (`015000`, seed 42), `20261218-121519.jsonl` (`030000`, seed 42), `20261218-125103.jsonl` (`045000`, seed 42), `20261218-132945.jsonl` (`060000`, seed 42), `20261218-140757.jsonl` (`060000`, seed 43) | [results](experiments/experiment_03/results.md) |
| 4 | `outputs/entry_cup_stack/exp04-collect-left-probe/`, `exp04-collect-left/`, `exp04-collect-right/`, `exp04-diffusion-v3/` | `outputs/rollout/20261218-200405.jsonl` (seed 42), `outputs/rollout/20261218-204942.jsonl` (seed 43) | [results](experiments/experiment_04/results.md) |

Each experiment folder also holds `plan.md`, `results.md`, the saved figures (`training_loss.png`, `blue_cup_coverage.png`, `pink_cup_coverage.png`, `lighting_coverage.png`) and `train_config.json` (Experiment 1 excepted, which has the four figures). Raw logs, recordings and checkpoints are kept outside Git; the repository holds the summaries, figures and configurations.

### External libraries

The report used the following verified software components:

- NVIDIA Isaac Sim 5.1.0
- Isaac Lab
- LeRobot 0.4.4
- PyTorch 2.7.0
- Gymnasium
- Hugging Face Hub
- Weights & Biases

**External library citation URLs and paper citations:** [TBD]
<!-- Add official citation URLs and bibliography entries for Isaac Sim, Isaac Lab, LeRobot,
PyTorch and Gymnasium from package metadata or official documentation. Add any relevant policy
or training paper citations used in the final report. Do not cite without a verified URL or stable
bibliographic details. -->
