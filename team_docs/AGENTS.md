# AGENTS.md — team_docs file map, progress, changelog

This folder is the team-owned layer of the Group 6 fork of `HCIS-lab/physical-ai26-course-project`.
The root [`../AGENTS.md`](../AGENTS.md) holds the binding write scope: agents may modify **this folder,
`my_specs/*.ttl`, and the root `AGENTS.md` itself**, and must treat the course code as read-only. Read the root file first if
you have not, then this one.

Audience: our own agents and our teammates' agents. Everything here is English.

## 1. Current state (as of 2026-12-19)

**Experiments 1–4 are complete on GlowsAI; Experiment 4 is a negative result.**
[Experiment 1](experiments/experiment_01/results.md) set the 22% baseline;
[Experiment 2](experiments/experiment_02/results.md) raised rollout success to 21/50 (42%) with
84 graded-valid demonstrations. [Experiment 3](experiments/experiment_03/results.md) trained
60,000 updates and reached 23/50 (46%) on seed 42 and 22/50 (44%) on seed 43, showing the gain
over 30,000 updates is small and pointing to start-cell data skew.
[Experiment 4](experiments/experiment_04/results.md) added targeted top-band demos into
`cup-stacking-entry-v3` (125 episodes) and retrained 30,000 updates; it reached 20/50 (40%) seed 42 and
19/50 (38%) seed 43, so the targeted data did not improve accuracy. Experiment 3's 60k checkpoint
remains the best measured model (23/50 seed 42, 22/50 seed 43). The team runs
**Cup Stacking** (`HCIS-CupStacking-SingleArm-v0`, Entry Level) and verifies **Object Poses**
(`my_specs/cup_stacking/object_pose.ttl`), with Image Augmentations checked as a secondary gate.

| What | State |
|---|---|
| Task | **Decided**: Cup Stacking, Entry Level |
| Verification axis | Object Poses is the report axis. The full pipeline checks both poses and lighting before training. |
| Specs | Experiment 2 passed both specs: blue 4/4, pink 4/4, lighting 4/4. Experiment 1 passed lighting (4/4) and pink (4/4) but the blue cup reached only 3/4. |
| Pipeline | `run_entry_cup_stack.sh` runs setup, collection, ingest, verify, training, rollout and compare in one command; `--checkpoint NAME[,NAME...]|all` rolls out and compares each checkpoint independently; `--collect-profile`, `--copy-dataset-from`, `--extra-attempts` support targeted collection top-ups |
| GlowsAI | Experiment 1 baseline at `aaa5267`: 24/40 attempts saved, 11/50 rollout success. Experiment 2 at `31d0c66`: 84/160 attempts saved, 21/50 rollout success, 30,000 training steps. |
| Experiment 2 | Complete on `exp/cup-stack-2`; 84/84 demos graded-valid, 160 attempts with 4 envs, 30,000 steps, 50 rollouts in 4 envs. See [results](experiments/experiment_02/results.md). |
| Experiment 3 | Complete on `exp/cup-stack-3`; 60,000 training steps on v2, checkpoints 15k/30k/45k/60k, seed-42 sweep 0/38/12/46%, seed-43 final 44%. See [results](experiments/experiment_03/results.md). |
| Experiment 4 | Complete on `exp/cup-stack-4`; v3 125 demos, 30,000-step retrain, 20/50 seed 42 and 19/50 seed 43. See [results](experiments/experiment_04/results.md). |
| Report | `report_draft.md` is a 444-line draft from the Experiment 1 baseline (committed on `main` at `e157160`); it still needs Experiment 2/3/4 results integrated |

Cup Stacking was ranked easiest by the 2026-12-06 analysis (shortest episodes, one grasp, two tracked
objects) and confirmed by the team on 2026-12-12. The verification axis is Object Poses because the
cups' start box is the one factor this task randomizes on both sides, recording and `eval/`, so a
coverage spec on it is reachable at recording time and directly comparable with the graded rollout.

| Task | Task ID | Objects | Success condition | Episode length |
|---|---|---|---|---|
| Cup Stacking | `HCIS-CupStacking-SingleArm-v0` | `blue_cup`, `pink_cup` | blue cup within 2 cm of the pink cup in x and y, and 8-10 cm higher | 20 s |
| Cutlery Arrangement | `HCIS-CutleryArrangement-SingleArm-v0` | `plate`, `fork`, `knife` | fork and knife each inside a 10x10 cm square centred 12 cm from the plate centre, fork at smaller x | 40 s |
| Toy Blocks Collection | `HCIS-ToyBlocksCollection-SingleArm-v0` | `green_block`, `blue_block`, `red_block`, `storage_box` | every block inside the storage-box footprint shrunk by 1 cm per side, 0-11 cm above the box bottom | 60 s |

The submission is the NTHU Entry Level only, due 21 December, 12:00 noon, via NTU COOL.

## 2. Files

| File | What it is | Notes |
|---|---|---|
| `AGENTS.md` | This file: map, progress, changelog, conventions | Update it in the same commit as any file change here |
| `README.md` | Human quick start: clone, run the setup script, document index | Written by poeyjeong |
| `setup_team_env.sh` | Setup automation: conda check, upstream remote, `make install-gen`, optional `make install-sim`, HF and W&B login | Non-interactive flags `--yes --skip-gen --skip-sim --skip-login --load-env`; see section 4 |
| `run_entry_cup_stack.sh` | **The pipeline**: setup, collection, ingest, verify, training, rollout, compare, and a per-run `summary.md` | `--smoke` proves the chain end to end, `--dry-run` prints every command; Linux + GNU `find` only |
| `entry_cup_stack_runbook.md` | GlowsAI commands, artifacts, report evidence and troubleshooting | Includes how to interpret smoke-run exit codes |
| [`experiments/experiment_01/results.md`](experiments/experiment_01/results.md) | Baseline settings, outcomes, difficulties, fixes, open questions and evidence locations | Run `exp01-diffusion-40` |
| `experiments/experiment_01/training_loss.png` | Training loss from 100 logged intervals of 200 updates | Logarithmic loss axis |
| `experiments/experiment_01/blue_cup_coverage.png` | Blue-cup coverage and success by starting cell | Course comparison figure |
| `experiments/experiment_01/pink_cup_coverage.png` | Pink-cup coverage and success by starting cell | Course comparison figure |
| `experiments/experiment_01/lighting_coverage.png` | Light intensity and colour temperature coverage and success | Course comparison figure |
| [`experiments/experiment_02/plan.md`](experiments/experiment_02/plan.md) | Experiment 2 protocol: hypotheses, changes, command, expected cost, success criteria | Prepared on `exp/cup-stack-2`; run completed 2026-12-17 |
| [`experiments/experiment_02/results.md`](experiments/experiment_02/results.md) | Experiment 2 settings, outcomes, comparison with Experiment 1, difficulties and evidence | Run `exp02-diffusion-160`; 21/50 rollout success |
| `experiments/experiment_02/training_loss.png` | Training loss from 150 logged intervals of 200 updates | Logarithmic loss axis |
| `experiments/experiment_02/blue_cup_coverage.png` | Blue-cup coverage and success by starting cell | Course comparison figure |
| `experiments/experiment_02/pink_cup_coverage.png` | Pink-cup coverage and success by starting cell | Course comparison figure |
| `experiments/experiment_02/lighting_coverage.png` | Light intensity and colour temperature coverage and success | Course comparison figure |
| `experiments/experiment_02/train_config.json` | Copy of the training configuration for `exp02-diffusion-160` | From the final checkpoint |
| [`experiments/experiment_03/plan.md`](experiments/experiment_03/plan.md) | Experiment 3 protocol: 60,000 steps, checkpoints 15k/30k/45k/60k, per-checkpoint and seed-43 rollouts, cost, criteria | Prepared on `exp/cup-stack-3`; run completed 2026-12-18 |
| [`experiments/experiment_03/results.md`](experiments/experiment_03/results.md) | Experiment 3 results: 60,000 steps, checkpoint sweep, seed-43 check, per-cell failure analysis | Run `exp03-diffusion-60k`; 23/50 seed 42, 22/50 seed 43 |
| [`experiments/experiment_04/plan.md`](experiments/experiment_04/plan.md) | Experiment 4 protocol: targeted blue top-band collection into v3, 30,000-update retrain, seed 42 + 43 evaluation | Prepared on `exp/cup-stack-4`; run completed 2026-12-19 |
| [`experiments/experiment_04/results.md`](experiments/experiment_04/results.md) | Experiment 4 results: v3 125 episodes, 30,000-step model, per-cell and comparison with Experiment 3 | Run `exp04-diffusion-v3`; 20/50 seed 42, 19/50 seed 43; negative result |
| `tools/audit_cup_stack_demos.py` | CPU audit of each demonstration's final stack against the graded criterion (last-frame `object_position.*`) | Runs after `verify`, writes `audit.log`; `--strict` exits 1 on any invalid demo |
| `submission_and_requirements.md` | Deadlines, GlowsAI credits, grading weights, zip structure | | |
| `technical_report_format.md` | The seven mandatory report sections | |
| `workflow_and_commands.md` | Git rules, HF commands, environment setup, experiment checklist | |
| `report_draft.md` | Workspace for report prose before PDF export | 444-line Experiment 1 baseline draft from `main` @ `e157160`; needs Experiment 2/3 results |
| `Course_Project_Robot_Learning_from_Evaluation_Feedback.pdf` | The 23-page course spec shared across partner universities | Source of truth for tasks, recorder columns, rollout contract, report items |
| `Physical_AI_Course_Project.pdf` | The 2-page NTHU note: Entry Level only, 50 credits, deadlines, grading split | Overrides the spec where they differ |
| `GlowsAI Walkthrough.pdf` | 18 screenshot slides: login, instance creation, SSH, VNC, conda warnings | |
| `markdown/course-project-spec.md` | The spec as Markdown, page-anchored, with its four figures (six images) inlined | Regenerate with the tool below |
| `markdown/physical-ai-course-project.md` | The NTHU note as Markdown | |
| `markdown/glowsai-walkthrough.md` | The 18 slides as Markdown with OCR text and a link to each page image | OCR of screenshots; the image is authoritative |
| `Assets/course-project-spec/` | 6 figures extracted from the spec at native resolution: Figure 1 (p1), Figure 2 (p4), Figure 3 (p6), Figure 4a-c (p12) | PNG |
| `Assets/glowsai-walkthrough/` | 18 page renders of the walkthrough, 200 dpi | PNG |
| `tools/pdf_to_markdown.py` | Regenerates everything under `markdown/` and `Assets/` from the three PDFs | Needs `poppler-utils`, `tesseract`, and `file`; writes its temporary renders to `~/.hermes/cache/scratch` |

Outside this folder, the branch adds `my_specs/cup_stacking/object_pose.ttl` and
`my_specs/cup_stacking/image_augmentation.ttl` (the filled specs) and carries two declared
collection-side edits: the cup-stacking task config and the state-machine success check (section 6).

Run the converter from the repository root:

```bash
python3 team_docs/tools/pdf_to_markdown.py
```

It reads the PDFs in this folder, rewrites `markdown/` and `Assets/`, and prints the figure list and
file sizes. It is idempotent: the PDFs are the source, nothing downstream is edited by hand.

## 3. Decisions

1. **Task: Cup Stacking** (`HCIS-CupStacking-SingleArm-v0`). Decided 2026-12-12.
2. **Verification axis: Object Poses**, with the numbers of `my_specs/cup_stacking/object_pose.ttl`:

   | Object | Area (m, env-local) | Grid | Minimum episodes per cell |
   |---|---|---|---|
   | `blue_cup` | x 8.80-9.00, y 6.38-6.58 | 2x2, 10 cm cells | 2 |
   | `pink_cup` | x 9.00-9.20, y 6.38-6.58 | 2x2, 10 cm cells | 2 |

   The areas are the eval spawn centres (8.90/6.48 and 9.10/6.48) plus the `+-0.1 m` jitter that both
   the task config and `eval/cup_stacking_eval.py` apply, so the spec asks only for starts the
   recorder can actually draw, and every graded rollout start is classifiable. A 2x2 grid keeps every
   cell reachable in a 40-attempt run; two episodes per cell is the smallest count this team calls
   "covered". `image_augmentation.ttl` (intensity 2500-8000, 3000-6500 K, 2x2 bins, 2 per cell) is
   verified in the same run but is not the axis the report argues from.
3. **Policy**: Diffusion Policy (`--policy.type=diffusion`) is the pipeline default. ACT is the
   fallback if Diffusion Policy does not fit or trains badly on the RTX 4090.
4. **GlowsAI**. The team used the TA account for the L40S baseline. Coordinate before starting
   another instance and record its credit usage before release.
5. **Windows path**. Local inspection and documentation only. GPU runs use Linux on GlowsAI.
6. **Git flow**. The integration merged into the team fork in PR #1 at `aaa5267`. Open subsequent
   pull requests against the team fork and obtain one teammate's approval before merging.

## 4. Known gaps and upstream defects

The five setup-script gaps recorded on 2026-12-09 are now fixed in `setup_team_env.sh`:

- The repository-root `.env` is no longer deleted. The script keeps it and adds `.env` to
  `.git/info/exclude` (the root `.gitignore` is a course file and stays untouched).
- `upstream` now gets `set-url --push no_push` on every run, whether or not it already existed.
- `HF_USER` is `${HF_USER:-poeyjeong}` instead of a hardcoded export.
- The three `read -r -s` prompts (simulator install, HF token, W&B key) have non-interactive paths:
  `--yes`, `--skip-sim`, `--skip-login`, plus `HF_TOKEN` / `WANDB_API_KEY` from the environment, and
  no prompt ever runs when stdin is not a TTY.
- The IsaacLab submodule is still initialized through the Makefile on Linux, as before.

Token handling stays as it was: silent input, immediate CLI login, variable unset. Nothing is written
into the repository; the CLIs keep their own credentials under `$HOME` (`~/.cache/huggingface/token`,
`~/.netrc`), so those files, not the repo, are the secret surface on each machine.

Two defects in the read-only course code are worth knowing, both reproduced on 2026-12-12 with a
synthetic dataset and a synthetic rollout log:

- **`scripts/store.py verify --json` and `compare --json` crash** with
  `TypeError: Object of type Decimal is not JSON serializable` as soon as an `image_augmentation` spec
  is part of the run. The lighting requirement's bounds are `xsd:decimal` in the TTL, rdflib returns
  `Decimal`, and `_write_json` serializes it with plain `json.dumps`. A pose-only spec serializes
  fine. The comparison itself is correct; only the JSON write fails, with exit 1.
- **Workaround in this branch**: the pipeline never passes `--json`; `run_entry_cup_stack.sh` reads the
  plain-text report and writes the numbers into `summary.md`. Report the bug upstream rather than
  patching `scripts/store.py`, which the graders run.

## 5. In case Linux is unavailable (Windows fallback)

Status: **analysis only.** Nobody has run any of this. It is recorded so that a group limited to a
Windows machine (for example a lab PC with an RTX 5060 Ti 16 GB that cannot dual-boot) has a path, and
so that nobody re-derives it. The course repository is built and documented for Ubuntu; everything
below is a deliberate deviation that must be disclosed in the report's reproducibility section.

What is genuinely supported: Isaac Sim 5.1 and Isaac Lab 2.3 both list **Windows 11 x64** as a platform
(16 GB VRAM, driver 580.88 on Windows). What is not supported on Windows is this repository's tooling,
not the simulator.

| Piece | Why it fails on Windows | Workaround |
|---|---|---|
| `scripts/install_sim_host.sh` | bash; checks `glibc` with `getconf`, expects `/usr/lib/x86_64-linux-gnu/libcuda.so.1` and `libEGL_nvidia.so.0`, asks for `apt-get install libvulkan1 libglu1-mesa libxt6 libx11-6`, writes `/usr/share/glvnd/egl_vendor.d/`, activates `.venv/bin/activate` | Build the venv by hand (below). The script is convenience only; the container path is the other supported install and needs no script |
| `Makefile` targets | POSIX shell (`xhost`, `chown`, `docker run`, `id -u`); `make` absent by default | Call the Python entry points directly: `python scripts/datagen/generate.py`, `python scripts/rollout.py`, `python scripts/store.py` |
| Isaac Sim container | NVIDIA: the container is Linux-only, and Docker on Windows/WSL is unsupported | Drop it. On Windows the host-native install replaces it, so nothing is lost |
| `requirements-sim.txt` | a Linux wheel freeze (manylinux CUDA wheels) | Install from Isaac Sim's own Windows distribution and Isaac Lab's Windows instructions instead |
| `torchcodec==0.5` (`pyproject.toml` line 18) | torchcodec shipped Windows wheels only from 0.7.0; `uv.lock` resolves 0.5 with macos + manylinux wheels only, so `uv sync` fails | `uv sync --no-install-package torchcodec` (no divergence), or change the pin to `"torchcodec==0.5; sys_platform != 'win32'"` and run `uv lock` (diverges from upstream, see below) |

Why dropping torchcodec does not break video: LeRobot 0.4.4 declares it only for non-win32
(`torchcodec<0.11.0,>=0.2.1; sys_platform != "win32" ...`), requires `av>=15,<16` on every platform,
and `get_safe_default_codec()` returns `pyav` when torchcodec is missing, logging *"'torchcodec' is not
available in your platform, falling back to 'pyav' as a default decoder"*. Encoding is PyAV as well
(`encode_video_frames` uses `av` with `libsvtav1`), and `av-15.1.0-cp311-cp311-win_amd64.whl` exists.
Expect PyAV to decode more slowly than torchcodec.

Sketch of the Windows setup (Python 3.11, from the repository root):

```powershell
py -3.11 -m venv .venv-gen
.venv-gen\Scripts\activate
pip install torch torchvision --index-url https://download.pytorch.org/whl/cu128
pip install "lerobot==0.4.4"
python -c "import av, torchvision; print(av.__version__); torchvision.set_video_backend('pyav')"

uv sync --no-install-package torchcodec          # general environment
$env:HF_LEROBOT_HOME = "$PWD\datasets"          # or recordings land in %USERPROFILE%\.cache\huggingface\lerobot
```

Acceptance test, in this order — do not schedule real collection before all three pass:

1. `gym.make('HCIS-CupStacking-SingleArm-v0')` returns an environment, following
   `docs/getting_started.md` §3 (the task id must resolve, which proves the simulator package installed).
2. One state-machine episode records with `--use_lerobot_recorder`.
3. `python scripts/store.py ingest` reads that dataset, which proves the recorder's extra columns
   survived and that MP4 handling works end to end.

If step 3 fails, stop: a dataset the verifier cannot read is unusable regardless of how well the
simulation runs. The fallback is the team's GlowsAI account, which needs no Windows work at all.

Editing `pyproject.toml` is a course-file change. The marker variant is safe for graders only because
it leaves Linux installs untouched, but it must be recorded here and in the report, and `uv.lock` must
be regenerated and committed with it; the `--no-install-package` flag avoids the divergence entirely.

## 6. Collection-side changes (course spec section 5.4.3)

Section 5.4.3 of the course spec invites changes on the collection side, and `docs/getting_started.md`
§5 names the ones that matter: the object randomization ranges, the light ranges, and how often the
task text refers to the objects by colour. The task-configuration edit lives in
`packages/simulator/src/simulator/tasks/cup_stacking/cup_stacking_env_cfg.py`; the state-machine
edit is in section 6.1 below.

| Setting | Was | Now | Why |
|---|---|---|---|
| `blue_cup` `init_state.pos` | `(8.95, 6.52, 1.0)` | `(8.90, 6.48, 1.0)` | The centre `eval/cup_stacking_eval.py` spawns from |
| `pink_cup` `init_state.pos` | `(9.07, 6.43, 1.0)` | `(9.10, 6.48, 1.0)` | The centre `eval/cup_stacking_eval.py` spawns from |
| `pose_ranges` `blue_cup` x/y | `-0.05..0.05` | `-0.1..0.1` | The eval's jitter box |
| `pose_ranges` `pink_cup` x/y | `0.02..0.05` | `-0.1..0.1` | The eval's jitter box |
| `randomize_light_conditions` intensity | `4500..5500` | `2500..8000` | The eval's range, so the lighting spec is reachable |
| `randomize_light_conditions` colour temperature | `5300..5900` K | `3000..6500` K | The eval's range |
| `reference_weights` | `name 0.99 / color 0.01` | `0.5 / 0.5` | The eval uses both forms equally; at 1 % colour the recording would miss the form |

Declaration and constraints:

- The graded rollout is unaffected: `eval/cup_stacking_eval.py` is untouched and reads its own spawn
  positions and ranges, so the report must still say that rollout uses `eval/` and these values only
  shape the recording.
- Collection can sample the evaluation's starting positions and lighting ranges. Check the actual
  distribution of successful demonstrations with `store.py verify` and `store.py compare`.
- **Sign-off**: the team lead requested this branch and reviewed the change on it. If it is ever
  rejected, reverting the file restores stock recording; the specs' areas must then change to the stock
  boxes (`blue_cup` x 8.90-9.00, y 6.47-6.57; `pink_cup` x 9.09-9.12, y 6.45-6.48) and the lighting
  spec to 4500-5500 / 5300-5900 K, or the dataset cannot meet them.
- Together with the state-machine edit in section 6.1, this task configuration is the only change
  to course code relative to upstream `60e3e6e`. Course code now sets damping and refreshes camera
  frames on reset in the shared robot configuration. Keep the upstream version of `scripts/rollout.py`
  intact.

### 6.1 State-machine success check (Experiment 2)

`packages/simulator/src/simulator/datagen/state_machine/cup_stacking.py`

| Setting | Was | Now | Why |
|---|---|---|---|
| `_SUCCESS_X_RANGE` | `-0.05..0.05` | `-0.02..0.02` | The graded x tolerance |
| `_SUCCESS_Y_RANGE` | `-0.05..0.05` | `-0.02..0.02` | The graded y tolerance |
| `_SUCCESS_Z_RANGE` | (none) | `0.08..0.10` | The graded stack-height range |

The recorder judges each demonstration with `CupStackingStateMachine.success_mask`, which
previously accepted a blue cup within ±5 cm of the pink cup in x/y with no height check, while the
graded termination (`cup_stacking_env_cfg.py`, `eval/cup_stacking_eval.py`) requires ±2 cm x/y and
8–10 cm height. Experiment 1's 24 demos were selected under the looser rule; the change makes every
saved Experiment 2 demonstration a graded-valid stack. This is a course-code edit under spec
section 5.4.3 and follows the same declaration rule as the task-config edit above.

- **Sign-off**: requested for Experiment 2 on branch `exp/cup-stack-2` (2026-12-16); human review
  before merge. Reverting the three constants restores stock recording.
- The graded rollout is unaffected: `eval/cup_stacking_eval.py` is untouched. `scripts/store.py
  verify` is unaffected (it reads initial poses only); the new `team_docs/tools/audit_cup_stack_demos.py`
  checks the last frame against the same graded criterion and logs `audit.log` after verify.
- All other course code matches upstream `60e3e6e`, including the shared damping and camera-refresh
  fixes. Keep the upstream version of `scripts/rollout.py` intact.

### 6.2 Collection profiles (Experiment 4)

`packages/simulator/src/simulator/tasks/cup_stacking/cup_stacking_env_cfg.py`

Experiment 4 adds a collection-only profile switch read from the environment variable
`CUP_STACKING_COLLECTION_PROFILE` when `CupStackingEnvCfg` is constructed. Values are `full`
(default, blue cup ±0.1 m in x/y), `top_band` (blue y 0..0.1), `top_left` (blue x −0.1..0, y 0..0.1)
and `top_right` (blue x 0..0.1, y 0..0.1). The pink cup ranges and lighting ranges are unchanged.
Profiles are used only by `--stage collect` through `--collect-profile`; the graded rollout still
uses the unmodified `eval/cup_stacking_eval.py` and its full ±0.1 m start box. All profiles lie
inside that box, so targeted demonstrations remain comparable with the graded starts.

- **Sign-off**: requested for Experiment 4 on branch `exp/cup-stack-4` (2026-12-19); human review
  before merge. Reverting the profile lookup (or omitting the environment variable) restores the
  full-range behavior.
- Validation: `bash -n team_docs/run_entry_cup_stack.sh`; `--dry-run` collect commands show the
  profile in the `env CUP_STACKING_COLLECTION_PROFILE=...` prefix; the first GPU pass is a 60-attempt
  top-left probe before any larger run.

## 7. Changelog

- **2026-12-19** — Experiment 4 completed: v3 built from v2 plus 17 top-left and 24 top-right
  demos (125 episodes, 74,375 frames, all graded-valid); 30,000-step retrain finished in 1 h 15 min
  (loss 0.004) and scored 20/50 (40%) seed 42 and 19/50 (38%) seed 43, below Experiment 3's 45/100
  pooled; top band stayed at 20%. Documented in `experiments/experiment_04/results.md`; Experiment
  3's 60k checkpoint remains the best model.
- **2026-12-19** — Experiment 3 completed and documented in
  `experiments/experiment_03/results.md`: 60,000-step final checkpoint 23/50 (46%) seed 42 and
  22/50 (44%) seed 43; checkpoint curve 0/38/12/46%; per-cell analysis showed blue top band 11/51
  versus bottom band 34/49, motivating targeted collection. Branch `exp/cup-stack-4` adds
  `--collect-profile` (`full|top_band|top_left|top_right`), `--copy-dataset-from`,
  `--extra-attempts`, and the Experiment 4 plan; collection range profile declared in §6.2.
- **2026-12-18** — Branch `exp/cup-stack-3` created from `main` (`e157160`, report draft) and
  merged with `exp/cup-stack-2` so Experiment 3 builds on Experiment 2. Extended
  `run_entry_cup_stack.sh` checkpoint handling: `--checkpoint` now accepts `NAME,NAME` or `all`,
  each rollout gets `rollout_<checkpoint>_seed<seed>.log` and a row in `rollout_logs.tsv`, each
  compare gets `compare_<checkpoint>_seed<seed>.log` and a row in `compare_results.tsv`, and
  `summary.md` renders both tables; the default `last` + seed-42 run keeps the legacy
  `rollout.log` paths. Added the Experiment 3 plan. No GPU run yet.
- **2026-12-17** — Experiment 2 completed on GlowsAI: 160 attempts yielded 84 graded-valid
  demonstrations, both coverage specs passed, and the 30,000-step Diffusion Policy (final loss 0.004)
  reached 21/50 rollout success (42%) vs 11/50 (22%) in Experiment 1. Checkpoint sweep on
  the same 50 seed-42 starts: 0/50 at 7,500, 15,000 and 22,500 updates, 21/50 at 30,000.
  Added `experiments/experiment_02/results.md`, `training_loss.png`, three comparison figures
  and `train_config.json`.
- **2026-12-16** — Branch `exp/cup-stack-2` prepared for Experiment 2: aligned the state-machine
  success check with the graded criterion, added `--collect-num-envs`, `--rollout-num-envs`,
  `--collect-seed`, `--train-seed`, `--checkpoint`, explicit `--seed` to `lerobot-train`, unbuffered
  simulator logs, the `audit_cup_stack_demos.py` hook after verify, and dataset-derived policy repo
  names. Added `experiments/experiment_02/plan.md`. No GPU run yet.
- **2026-12-16** — Added the Experiment 1 record, training loss curve and three comparison
  figures. Documented the failed pose requirement, comparison retry and outstanding report evidence.
- **2026-12-15** — Integrated experiment commit `1589927` onto fork `main` at `3a07169`.
  The four static control checks, Bash syntax checks, and smoke and full dry runs passed.
  Documented the expected smoke coverage shortfall in the runbook. No GPU job ran during integration.
- **2026-12-12** — Task and axis decided (Cup Stacking / Object Poses). Added
  `my_specs/cup_stacking/object_pose.ttl` and `image_augmentation.ttl`, `run_entry_cup_stack.sh`,
  `entry_cup_stack_runbook.md`, the five setup-script fixes, the declared collection-side edit
  (section 6), and the two upstream `--json` defects (section 4). Locally exercised: a synthetic
  40-episode dataset met both specs (4/4 cells each) and a synthetic 50-run rollout log compared
  cleanly with 50/50 runs in distribution against the pose box. No GPU run yet.
- **2026-12-09** — Added section 5, the Windows fallback analysis (Isaac Sim on Windows 11, the four
  Linux-bound layers, the torchcodec/PyAV finding, and the acceptance test). No code or course file
  changed; nothing executed.
- **2026-12-07** — Added this file, the root `AGENTS.md`, `markdown/` (three conversions),
  `Assets/` (six spec figures, eighteen slide renders), and `tools/pdf_to_markdown.py`. No course file
  touched. Progress remains "not started"; task still undecided.
- **2026-12-06** — Repository cloned at `main` = `1d662fc`; `upstream` added with push disabled.
  `team_docs/` received from poeyjeong (setup script, policy notes, report format, workflow).

## 8. Conventions

- For each experiment, record the operator, settings, actual counts, GPU time and credits.
  For each difficulty, note the symptom, action, evidence and status while the run is fresh.
  Keep stage summaries separately because the runner rewrites `summary.md` for a reused run name.
- English in every file, commit message, and code comment.
- No secrets: nothing pasted into a file, nothing committed. The shared HF token and W&B key travel
  through private chat only, or through a repo-root `.env` that `.git/info/exclude` ignores.
- `origin` is ours; `upstream` is fetch-only and gets no pushes at all. Branch, push the branch, open a
  pull request; direct pushes to `main` are forbidden by `workflow_and_commands.md`.
- Datasets and policies live on the Hub as `poeyjeong/<repo_name>` and `poeyjeong/<policy_name>`; the
  local copies sit in `datasets/poeyjeong/<repo_name>` and `checkpoints/<policy_name>` on the GlowsAI
  instance, both gitignored. Record the Hub commit hash of every dataset and checkpoint used in the report.
- Commit messages say what changed in `team_docs/`. Outside `team_docs/`, `my_specs/`, and the root
  `AGENTS.md`, the repository should stay identical to upstream apart from the declared
  collection-side edits in section 6.
