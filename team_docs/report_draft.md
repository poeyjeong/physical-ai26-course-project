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

The recorded LeRobot state is the seven-joint `observation.state` vector plus two finger values, giving **9 state values**. The recorded action vector has **8 values**: seven absolute arm-joint-position targets and one gripper command, represented by the 8-dimensional LeRobot action in the Experiment 1 dataset. The arm action uses absolute joint-position targets with scale `1.0` and no default offset. The gripper action is a binary joint-position command: open at `0.04 m` and close at `0.0 m` for each finger.

The observation images are front and wrist RGB frames at `640 x 480`.

---

## 2. Data Collection

### 2.1 Collection protocol

Experiment 1 used the **scripted state-machine collector** in one Isaac Sim environment. No keyboard teleoperation was used. The run used collection seed `42`. The collector attempted 40 episodes and retained 24 successful demonstrations; 16 attempts failed, giving a collection success rate of **60%**.

The Experiment 1 pipeline used the collection run `exp01-collect-40`. Collection took **46 minutes 12 seconds**. The resulting dataset is named `cup-stacking-entry` and contains **14,280 frames at 60 Hz**. The two observation cameras are front and wrist RGB cameras, each with dimensions `640 x 480`.

### 2.2 Dataset parameters

| Parameter | Experiment 1 value |
|---|---|
| Task | `HCIS-CupStacking-SingleArm-v0` |
| Episode count | 24 successful episodes retained from 40 attempts |
| Frame rate | 60 Hz |
| Frame count | 14,280 |
| State dimension | 9 values |
| Action dimension | 8 values |
| Observation cameras | Front RGB and wrist RGB |
| Camera resolution | 640 x 480 per view |
| Collector | Scripted state machine |
| Teleoperation | Not used |
| Collection seed | 42 |
| Episode length | 20 simulated seconds |

### 2.3 Collection-side configuration

The collection environment applied the declared collection-side modifications to align recording with the graded rollout. The rollout itself used the unmodified course evaluation file, and its SHA-256 matched the evaluation file at code revision `aaa5267`.

| Setting | Collection value |
|---|---|
| Blue-cup centre | `(8.90, 6.48, 1.0) m` |
| Pink-cup centre | `(9.10, 6.48, 1.0) m` |
| Cup x/y jitter | `-0.1` to `0.1 m` for both cups |
| Minimum cup distance | `0.11 m` |
| RectLight intensity | `2500-8000` |
| RectLight colour temperature | `3000-6500 K` |
| Object reference weights | Name `0.5`, color `0.5` |

The blue-cup and pink-cup area boxes used by verification are:

- Blue cup: x `8.80-9.00 m`, y `6.38-6.58 m`
- Pink cup: x `9.00-9.20 m`, y `6.38-6.58 m`

### 2.4 Dataset publication

**Hugging Face dataset URL:** [TBD]
<!-- Add the published dataset URL from `hf upload` output or the Hugging Face repository page. -->

**Hugging Face dataset revision:** [TBD]
<!-- Pull the exact commit/revision hash from the Hugging Face dataset repository settings or API. -->

Automatic Hub upload was disabled in Experiment 1. The local dataset is `datasets/poeyjeong/cup-stacking-entry/`. The repository names printed by the runner are not publication evidence.

**LeRobot dataset visualizer screenshots:** [TBD]
<!-- Add screenshots exported from the LeRobot dataset visualizer for the local or published
`poeyjeong/cup-stacking-entry` dataset. Record the dataset URL and revision used for visualization. -->

**Collection operator:** [TBD]
<!-- Pull the operator name from the GlowsAI run operator notes or experiment log. -->

---

## 3. Policy Training

### 3.1 Model architecture

Experiment 1 selected **Diffusion Policy** with a **ResNet-18** visual encoder and **DDPM**. The policy conditions on two observations and predicts a 16-step action chunk. The controller executes eight actions per chunk.

### 3.2 Isaac Sim setup

| Parameter | Experiment 1 value |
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
| Training updates | 20,000 |
| Epoch equivalents | Approximately 11.20 |
| Final checkpoint | `020000` |

Training ran for **51 minutes 7 seconds**. The saved checkpoint was `outputs/train/exp01-diffusion-40/checkpoints/020000/pretrained_model/`.

### 3.4 Model publication and compute usage

**Published Hugging Face model URL:** [TBD]
<!-- Add the Hugging Face model repository URL from the final published checkpoint. -->

**Hugging Face model revision:** [TBD]
<!-- Pull the exact model commit/revision hash for checkpoint `020000` from the Hugging Face
model repository or local checkpoint metadata. -->

**GlowsAI credit usage:** [TBD]
<!-- Pull the consumed credit value from the GlowsAI billing or usage page for the Experiment 1
instance. Confirm the instance was released after the run. -->

---

## 4. Experimental Results

This section reports the data quality analysis and the policy evaluation results for Experiment 1, together with the placeholders reserved for Experiment 2.

### 4.1 Data Quality Analysis

#### 4.1.1 Selected generalization axes

The report's primary measurement axis is **Object Poses**. The secondary quality gate is **Image Augmentations**. Both specifications are checked from the recorded dataset in the same verification run.

The selected Knowledge Representation specifications are:

- [Object Poses specification](../my_specs/cup_stacking/object_pose.ttl)
- [Image Augmentations specification](../my_specs/cup_stacking/image_augmentation.ttl)

The pose grid for each cup uses a `2 x 2` grid of `10 cm x 10 cm` cells. A pose cell is covered when it contains at least two successful demonstrations.

| Object | Area | Grid | Minimum episodes per cell |
|---|---|---|---:|
| Blue cup | x `8.80-9.00 m`, y `6.38-6.58 m` | `2 x 2` | 2 |
| Pink cup | x `9.00-9.20 m`, y `6.38-6.58 m` | `2 x 2` | 2 |

The lighting specification covers intensity `2500-8000` split at `5250` and colour temperature `3000-6500 K` split at `4750 K`, for a `2 x 2` grid. The minimum is two successful episodes per lighting cell.

#### 4.1.2 Dataset verification results

In Experiment 1, the verification stage took 9 seconds. Lighting passed fully at **4/4 cells**. The blue-cup pose requirement fell short at **3/4 cells** because the upper-left blue-cup cell contained only one successful demonstration. The pink-cup pose requirement passed at **4/4 cells**.

| Check | Training cells meeting the minimum |
|---|---:|
| Blue cup | 3/4 |
| Pink cup | 4/4 |
| RectLight | 4/4 |

The pose verification returned exit code `1`; the lighting check passed. Training was a separate stage and ran on the original 24 demonstrations despite this failed pose verification. The failed result was retained as baseline evidence rather than silently corrected.

Detailed blue-cup coverage:

| Blue-cup cell (x, y) | Demonstrations | Rollout successes | Success rate |
|---|---:|---:|---:|
| `(0, 0)` lower left | 5 | 7/20 | 35.0% |
| `(1, 0)` lower right | 11 | 0/8 | 0.0% |
| `(0, 1)` upper left | 1 | 3/14 | 21.4% |
| `(1, 1)` upper right | 6 | 1/8 | 12.5% |

Two boundary warnings also occurred: episode 0 had pink-cup y `6.582119 m`, and episode 6 had blue-cup x `9.002318 m`. Each exceeded its nominal grid area by approximately `2 mm`; the verifier excluded those cup positions from their grids. Both demonstrations remained in training. The affected grids therefore counted 23 positions rather than 24.

#### 4.1.3 Coverage figures

![Blue-cup demonstration coverage and rollout success rates by initial position.](experiments/experiment_01/blue_cup_coverage.png)

*Figure 1. Blue-cup coverage in the 2 x 2 pose grid and policy success for each initial-position cell.*

![Pink-cup demonstration coverage and rollout success by starting position.](experiments/experiment_01/pink_cup_coverage.png)

*Figure 2. Pink-cup coverage and rollout success in the 2 x 2 pose grid.*

![Lighting coverage and rollout success by intensity and colour temperature.](experiments/experiment_01/lighting_coverage.png)

*Figure 3. RectLight coverage and rollout outcomes across four intensity and colour-temperature cells.*

The full plain-text verification log is referenced by `exp01-verify-40/verify.log` in the saved evidence archive. The `scripts/store.py verify --json` path could not be used for Image Augmentations because Decimal values in the lighting bounds cause a JSON serialization error in the course code. This is an upstream tooling defect; the pipeline used the plain-text report and did not patch the course verifier.

**Verification log archive:** [TBD]
<!-- Add the persistent storage location or GitHub artifact link for `exp01-verify-40/verify.log`
and the verification JSON or plain-text output after publication. -->

#### 4.1.4 Rollout success within and beyond dataset coverage

The successful evaluation trials were 8/36 in covered conditions and 3/14 outside coverage. Combined coverage was **36/50 trials (72%)**.

| Check | Covered trials | Successes within coverage | Successes outside coverage |
|---|---:|---:|---:|
| Blue cup | 36/50 | 8/36 (22.22%) | 3/14 (21.43%) |
| Pink cup | 50/50 | 11/50 (22.0%) | No trials |
| Lighting | 50/50 | 11/50 (22.0%) | No trials |
| **Combined** | **36/50 (72%)** | **8/36 (22.22%)** | **3/14 (21.43%)** |

The difference in success rate was **0.79 percentage points**: 22.22% in covered conditions versus 21.43% outside coverage. There were only 14 trials outside coverage, all in the same blue-cup cell. This run provides little evidence that crossing the coverage threshold predicts success.

The blue-cup lower-right cell contained 11 demonstrations, the largest demonstration count, but produced no successes in eight rollout trials. The upper-left cell had only one demonstration, yet produced three successes in 14 trials. These counts alone cannot explain the failures.

The pink-cup exploratory split found 10 successes in 28 trials when y was at least `6.48 m` and 1 success in 22 trials when y was below that boundary. This split does not isolate the effect of pink-cup position.

For lighting, successes ranged from 1/9 in the brighter, higher-temperature bin to 5/19 in the dimmer, lower-temperature bin. Full lighting coverage means that no lighting outside-coverage comparison group exists.

#### 4.1.5 Data sufficiency assessment

The dataset met the pink-cup and lighting requirements completely but missed the blue-cup upper-left cell by recording only one demonstration instead of two. The 36 covered trials succeeded at 22.22%, while 14 uncovered trials succeeded at 21.43%. The difference was only 0.79 percentage points.

The 14-trial outside-coverage group was too small and was concentrated in one blue-cup cell. All 50 pink-cup and lighting trials were covered, so there is no outside-coverage group for those axes in this run. This baseline demonstrates that coverage completion was incomplete but does not establish a strong causal relationship between coverage and success.

#### 4.1.6 Planned changes for the next collection iteration

Keep the baseline dataset and checkpoint unchanged as the control. Collect a second dataset under a new name, with a proposed budget of 80 attempts and at least two demonstrations in blue-cup x `8.80-8.90 m` and y `6.48-6.58 m`. The exact target and actual saved episode count must be confirmed after Experiment 2.

**Before-and-after comparison:** [TBD]
<!-- Add Experiment 2 success rate and coverage results, then calculate verified
before-versus-after differences for overall success, blue-cup coverage, and collected episodes. -->

### 4.2 Quantitative and Qualitative Results of Policy Models

#### 4.2.1 Training loss

![Training loss falls from 0.800 at step 200 to 0.006 at step 20,000 on a logarithmic scale.](experiments/experiment_01/training_loss.png)

*Figure 4. Diffusion Policy training loss at every 200 updates, based on 100 interval averages. The loss axis is logarithmic.*

The recorded loss fell from `0.800` at step 200 to `0.024` at step 5000, `0.014` at step 10000, `0.00582` in the final W&B local summary, and `0.006` at step 20000 in the rounded interval log. The W&B run is [tkcfuwvk](https://wandb.ai/physical-ai-team-6-nthu-115/lerobot/runs/tkcfuwvk).

Training loss shows model fit to the demonstrations. Only the final checkpoint was evaluated, so Experiment 1 cannot identify which earlier training step provided the highest stacking success.

**W&B run access:** Public team access may require account login.

#### 4.2.2 Rollout success rate

The rollout used one environment, evaluation seed `42`, 50 trials, and 20 simulated seconds per trial. The policy checkpoint was the final `020000` checkpoint. The Diffusion Policy succeeded in **11 of 50 trials (22%)**. A trial counted as successful when the blue cup satisfied the goal state defined in Section 1.3.

| Evaluation item | Value |
|---|---|
| Trials | 50 |
| Successes | 11 |
| Success rate | 22% |
| Episode limit | 20 simulated seconds |
| Environment count | 1 |
| Rollout seed | 42 |
| Checkpoint | `020000` |

#### 4.2.3 Rollout screenshots and duration

**Rollout screenshots:** [TBD]
<!-- Add policy rollout screenshots or a short rollout image sequence from the experiment
archive. Capture demonstrations of both successful and failed trials; name the source log and timestamp. -->

**Rollout duration:** [TBD]
<!-- The saved rollout-summary only covers the first failed comparison attempt and has not been
used to establish rollout duration. Pull the definitive end-to-end duration from the run stages TSV
or the complete `exp01-diffusion-40` logs. -->

#### 4.2.4 Rollout store comparison

The first comparison attempt used the literal filename `YOUR_TIMESTAMP.jsonl` and exited `1`. The retry used `outputs/rollout/20261216-104455.jsonl` and exited `0`, producing the three coverage comparison figures. The outcome and starting conditions for every trial are in the saved JSONL record.

**Comparison store output:** [TBD]
<!-- Add the persistent `scripts/store.py compare` plain-text report and its output location.
The Experiment 1 retry succeeded and produced figures, but the report archive location is not yet
published in this draft. -->

---

## 5. Discussion and Lessons Learned

### 5.1 Failure cases

Experiment 1's policy achieved 11/50 successes. The failures include all eight trials in the blue-cup lower-right cell, although this cell had the most demonstrations in the dataset. Only 1/8 trials succeeded in the upper-right blue-cup cell and 3/14 succeeded in the uncovered upper-left cell. These patterns show that cell counts do not by themselves explain policy behaviour.

The exploratory pink-cup y split is also not conclusive. Success was concentrated at y at least `6.48 m`, but y is correlated with trial conditions that were not controlled or isolated. The headless rollout saved trial outcomes and starting conditions but no evaluation video, so no video evidence is available to attribute failures to grasping, transport or placement.

### 5.2 Technical and platform limitations

Local Hugging Face authentication initially returned HTTP 401; automatic upload was disabled, and the Experiment 1 dataset and policy remained local. The GlowsAI VM also lacked FFmpeg and uv initially, and an active Conda environment stopped preflight. Installing the tools and deactivating Conda resolved these setup issues.

The training configuration contained five fields unsupported by the inference environment. The loader removed those fields before inference while preserving the original configuration in `config-before-rollout.json`. The model still completed 50 trials.

The smoke test appeared to stop after policy loading, although all three smoke trials completed. `PYTHONUNBUFFERED=1` is recommended for future runs, together with checking the JSONL after each round.

The course `scripts/store.py verify --json` and `scripts/store.py compare --json` paths fail on decimal lighting values. The report pipeline did not modify course code; it used plain-text verification and the comparison command with an actual rollout JSONL path.

### 5.3 Future improvements

Keep the training budget, Diffusion Policy configuration and evaluation seed fixed for the next comparison. Use the same 50 rollout starts, record the new collection seed, and inspect the pink-cup y split again. Capture successful and failed policy rollout video or screenshots to diagnose the specific failure phase.

Publish the dataset and model only after confirming authentication and recording exact Hub revisions. Capture GlowsAI credit usage and release the instance after every GPU run.

### 5.4 Key lessons

- Recording around the graded start distribution makes the pose and lighting specifications directly comparable with rollout conditions.
- A failed verification check should be retained as baseline evidence and not converted into a success-shaped result.
- Coverage counts alone are not enough to explain failures; cell-level rollout evidence, demonstrations and failure videos should be inspected together.
- Platform setup, exact run logs and Hub revisions are part of experimental reproducibility, not optional report decorations.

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
- Experiment 1 code revision: [aaa5267](https://github.com/poeyjeong/physical-ai26-course-project/tree/aaa5267)
- Experiment 1 W&B run: [tkcfuwvk](https://wandb.ai/physical-ai-team-6-nthu-115/lerobot/runs/tkcfuwvk)
- Hugging Face team account: [poeyjeong](https://huggingface.co/poeyjeong)
- Hugging Face dataset: [TBD]
  <!-- Add the exact published `poeyjeong/<dataset-repository>` URL and commit/revision. -->
- Hugging Face model: [TBD]
  <!-- Add the exact published `poeyjeong/<model-repository>` URL and checkpoint/revision. -->

### Experimental evidence

The local archive `exp01-cup-stacking-results.tar.gz` contains:

| Evidence | Location |
|---|---|
| Collection, 46 min 12 s | `outputs/entry_cup_stack/exp01-collect-40/` |
| Ingest and verification, 9 s | `outputs/entry_cup_stack/exp01-verify-40/` |
| Training, 51 min 7 s, and evaluation logs | `outputs/entry_cup_stack/exp01-diffusion-40/` |
| Training configuration and weights | `outputs/train/exp01-diffusion-40/checkpoints/020000/pretrained_model/` |
| Trial outcomes and start conditions | `outputs/rollout/20261216-104455.jsonl` |
| Dataset metadata and recordings | `datasets/poeyjeong/cup-stacking-entry/` |
| Coverage counts and figures | `stores/cup-stacking-entry/` |

The [Experiment 1 results record](experiments/experiment_01/results.md) is the complete baseline report for the run. The associated figures are:

- [Training loss](experiments/experiment_01/training_loss.png)
- [Blue-cup coverage](experiments/experiment_01/blue_cup_coverage.png)
- [Pink-cup coverage](experiments/experiment_01/pink_cup_coverage.png)
- [Lighting coverage](experiments/experiment_01/lighting_coverage.png)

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