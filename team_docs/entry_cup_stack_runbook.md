# Entry-Level Cup Stacking Runbook (Group 6)

Concise operator guide for running the Entry-Level Cup Stacking pipeline on the team's GlowsAI Linux GPU instance with `team_docs/run_entry_cup_stack.sh`. The script targets Linux x86_64 with GNU coreutils (`find -printf`, `awk`); it is not a Windows script.

## 1. What This Runs

- **Task:** Cup Stacking, Entry Level (`HCIS-CupStacking-SingleArm-v0`), 20 s episodes, one grasp, tracked objects `blue_cup` and `pink_cup`.
- **Verification axes:** Object Poses (`my_specs/cup_stacking/object_pose.ttl`, primary report axis: 2x2 grid per cup, >= 2 episodes/cell) plus Image Augmentations (`my_specs/cup_stacking/image_augmentation.ttl`, secondary lighting check: 2x2 intensity x color-temperature bins, >= 2 episodes/cell).
- **Collection:** Runs the scripted state machine (`scripts/datagen/generate.py`) headless in `.venv-sim` and records successful demonstrations as a LeRobot v3 dataset under `datasets/${HF_USER}/cup-stacking-entry`.
- **Verification:** Ingests the dataset into `stores/cup-stacking-entry` and checks it against both `.ttl` specs with `scripts/store.py verify`, halting before training if required coverage cells are short.
- **Training:** Trains a Diffusion Policy (default) on the verified dataset in `.venv` via `lerobot-train` and writes checkpoints to `outputs/train/<run-name>/`.
- **Rollout & Comparison:** Evaluates the selected checkpoint (default `last/pretrained_model`; `--checkpoint NAME[,NAME...]|all`) on the unmodified `eval/cup_stacking_eval.py` in `.venv-sim` and compares each resulting rollout log against dataset coverage with `scripts/store.py compare`.

## 2. Before You Start

1. **GlowsAI instance running:** Linux x86_64 GPU host (RTX 4090 or L40S; RT cores required for Isaac Sim camera rendering) with NVIDIA driver **580.65.06+** (580.x; do not use 570.x or 595.x, per `docs/getting_started.md`). Deactivate any active Conda environment first (`conda deactivate`): preflight stops the pipeline when `CONDA_DEFAULT_ENV` is set.
2. **Host tools on `PATH`:** `git`, `uv`, `ffmpeg`, and `make`.
3. **Disk space:** At least **~25 GB free** for `.venv-sim` (plus room for recorded videos and checkpoints; 40 GB total recommended).
4. **Credentials (never committed):** Supply the team's shared `HF_TOKEN` and `WANDB_API_KEY` either as environment variables or in a repository-root `.env` file (`HF_USER=poeyjeong`, `HF_TOKEN=...`, `WANDB_API_KEY=...`). The pipeline loads `.env` itself, so no manual login is needed for a run with `--push` or W&B. If you want the CLIs logged in outside the pipeline, run `bash team_docs/setup_team_env.sh --yes --load-env --skip-gen --skip-sim` **after** `make install-gen` has created `.venv` (the logins need `hf` and `wandb` from that environment; before it exists the script can only skip them). `setup_team_env.sh` keeps `.env` local-only and adds `.env` to `.git/info/exclude`; never edit `.gitignore` or commit tokens.
5. **Release the GlowsAI instance when done:** Stopping SSH does **not** stop credit billing. Click **Release Instance** in the GlowsAI console immediately after uploading or copying your artifacts.

## 3. Commands

Dry-run (prints every expanded command without a GPU or side effects):

```bash
bash team_docs/run_entry_cup_stack.sh --dry-run
```

Quick wiring check (`episodes=4`, `steps=200`, `eval-rounds=3` — **not reportable**, writes to its own
`cup-stacking-entry-smoke` dataset and store, and continues past the verify failure those 4 episodes
must produce):

```bash
bash team_docs/run_entry_cup_stack.sh --smoke --no-wandb
```

**Interpreting exit code 1 in smoke mode.** Four attempts cannot provide two successful episodes
in each of four cells. The script keeps the failed verification status even when the later stages
finish. Check `outputs/entry_cup_stack/<run>/summary.md` and the stage logs. Confirm that collection,
ingest, training and rollout succeeded and that comparison produced a report. Only an explicit
coverage shortfall is expected. Investigate missing artifacts, exceptions or other errors before
starting a full run. The full run requires both coverage checks to pass by default.

Full Entry-Level pipeline (one command, Experiment 1 settings):

```bash
bash team_docs/run_entry_cup_stack.sh --push
```

**Experiment 2 command (`exp/cup-stack-2`).** 160 collection attempts across 4 parallel envs into a
fresh dataset (Experimental 1's dataset is preserved), the stricter state-machine success check
declared in `team_docs/AGENTS.md` §6, 30,000 training steps saving intermediate checkpoints, and 50
rollout episodes across 4 envs on the same seed-42 starting conditions:

```bash
bash team_docs/run_entry_cup_stack.sh \
  --dataset-name cup-stacking-entry-v2 \
  --run-name exp02-diffusion-160 \
  --episodes 160 --collect-num-envs 4 --collect-seed 101 \
  --steps 30000 --batch 8 --steps-eval --train-seed 1000 \
  --eval-rounds 50 --rollout-num-envs 4 --seed 42 \
  --push
```

`--push` runs `hf auth whoami` at the start of the verify stage, after collection; confirm
`hf auth whoami` succeeds before launching, or drop `--push` and upload manually afterwards.

If `verify` reports a short cell, top up with `--stage collect --resume --episodes 220 --collect-seed 102`
(or another higher total), then re-run `--stage verify` and confirm `verify.log` says
`RESULT: coverage spec met` for both specs. Then run `--stage train`, `--stage rollout`,
`--stage compare` with the same `--run-name`/`--dataset-name`. Intermediate checkpoints are
`007500`, `015000`, `022500` and `030000`.

**Experiment 3 command (`exp/cup-stack-3`).** Same dataset, policy and evaluation as Experiment 2,
but 60,000 training updates and four checkpoint evaluations (15,000 / 30,000 / 45,000 / 60,000),
then a 50-episode seed-43 check of the selected checkpoint:

```bash
HF_USER=Sunnyshineshow bash team_docs/run_entry_cup_stack.sh \
  --stage train --dataset-name cup-stacking-entry-v2 \
  --run-name exp03-diffusion-60k \
  --policy diffusion --steps 60000 --batch 8 --steps-eval --train-seed 1000 \
  --no-wandb

bash team_docs/run_entry_cup_stack.sh \
  --stage rollout --dataset-name cup-stacking-entry-v2 --run-name exp03-diffusion-60k \
  --rollout-num-envs 4 --eval-rounds 50 --seed 42 --checkpoint all
bash team_docs/run_entry_cup_stack.sh \
  --stage compare --dataset-name cup-stacking-entry-v2 --run-name exp03-diffusion-60k \
  --seed 42 --checkpoint all

bash team_docs/run_entry_cup_stack.sh \
  --stage rollout --dataset-name cup-stacking-entry-v2 --run-name exp03-diffusion-60k \
  --rollout-num-envs 4 --eval-rounds 50 --seed 43 --checkpoint 060000
bash team_docs/run_entry_cup_stack.sh \
  --stage compare --dataset-name cup-stacking-entry-v2 --run-name exp03-diffusion-60k \
  --seed 43 --checkpoint 060000
```

Do not pass `--push` to the Experiment 3 train stage: its policy repo id would reuse
`cup-stacking-entry-v2-diffusion` and overwrite Experiment 2's model. Upload the chosen checkpoint
manually under a new name such as `Sunnyshineshow/cup-stacking-entry-v2-diffusion-60k`.

**Experiment 4 command (`exp/cup-stack-4`, targeted collection into v3).** Experiment 3 plateaued
at 44–46%; the blue top band of its final model scored 11/51 (22%) versus 34/49 (69%) for the
bottom band. Experiment 4 copies v2 to `cup-stacking-entry-v3`, adds demos concentrated in the
top band with `--collect-profile top_left|top_right`, then retrains 30,000 steps. Use a new seed on
each resume pass; `--extra-attempts` means additional attempts beyond the dataset's current saved
episode count. All commands below assume the repo-root `.env` sets `HF_USER=Sunnyshineshow` and
`HF_TOKEN` (otherwise the pipeline falls back to `poeyjeong`). Full protocol:
`team_docs/experiments/experiment_04/plan.md`.

```bash
# Probe top-left after copying v2; check LT yield before more collection
HF_USER=Sunnyshineshow bash team_docs/run_entry_cup_stack.sh \
  --stage collect --dataset-name cup-stacking-entry-v3 \
  --copy-dataset-from cup-stacking-entry-v2 \
  --collect-profile top_left --resume --extra-attempts 60 \
  --collect-num-envs 4 --collect-seed 201 \
  --run-name exp04-collect-left-probe

# Top up top-left if LT has fewer than ~20 valid demos
HF_USER=Sunnyshineshow bash team_docs/run_entry_cup_stack.sh \
  --stage collect --dataset-name cup-stacking-entry-v3 \
  --collect-profile top_left --resume --extra-attempts 120 \
  --collect-num-envs 4 --collect-seed 202 \
  --run-name exp04-collect-left

# Add upper-right demos; do not pass --copy-dataset-from again
HF_USER=Sunnyshineshow bash team_docs/run_entry_cup_stack.sh \
  --stage collect --dataset-name cup-stacking-entry-v3 \
  --collect-profile top_right --resume --extra-attempts 80 \
  --collect-num-envs 4 --collect-seed 203 \
  --run-name exp04-collect-right

HF_USER=Sunnyshineshow bash team_docs/run_entry_cup_stack.sh \
  --stage verify --dataset-name cup-stacking-entry-v3 \
  --run-name exp04-diffusion-v3

HF_USER=Sunnyshineshow bash team_docs/run_entry_cup_stack.sh \
  --stage train --dataset-name cup-stacking-entry-v3 \
  --run-name exp04-diffusion-v3 --policy diffusion \
  --steps 30000 --batch 8 --steps-eval --train-seed 1000 --no-wandb

bash team_docs/run_entry_cup_stack.sh \
  --stage rollout --dataset-name cup-stacking-entry-v3 --run-name exp04-diffusion-v3 \
  --rollout-num-envs 4 --eval-rounds 50 --seed 42 --checkpoint 030000
bash team_docs/run_entry_cup_stack.sh \
  --stage compare --dataset-name cup-stacking-entry-v3 --run-name exp04-diffusion-v3 \
  --seed 42 --checkpoint 030000

bash team_docs/run_entry_cup_stack.sh \
  --stage rollout --dataset-name cup-stacking-entry-v3 --run-name exp04-diffusion-v3 \
  --rollout-num-envs 4 --eval-rounds 50 --seed 43 --checkpoint 030000
bash team_docs/run_entry_cup_stack.sh \
  --stage compare --dataset-name cup-stacking-entry-v3 --run-name exp04-diffusion-v3 \
  --seed 43 --checkpoint 030000
```

`--copy-dataset-from` requires `--resume` and a fresh `--dataset-name`; it copies the source
dataset and leaves v2 untouched. `--collect-profile` accepts `full` (default), `top_band`,
`top_left`, or `top_right` and affects only collection; rollout still uses `eval/` unchanged.
`--extra-attempts N` requires `--resume`, cannot be combined with `--episodes`, and sets
`--num_demos` to the current `total_episodes` plus N (distinct `--collect-seed` values per pass).
Both top-band profiles remain inside the eval's ±0.1 m jitter box.

**Checkpoint rollouts.** `--checkpoint` accepts one name (`015000`), a comma list
(`015000,060000`) or `all`. Each (checkpoint, seed) pair writes its own stage log
`outputs/entry_cup_stack/<run>/rollout_<checkpoint>_seed<seed>.log`, adds a row to
`rollout_logs.tsv` with the rollout JSONL and final success count, and does not overwrite the
legacy `rollout.log` of the default `last` + seed-42 run. `--stage compare` uses the matching
rollout log from `rollout_logs.tsv` and writes `compare_<checkpoint>_seed<seed>.log` plus a row in
`compare_results.tsv`; `summary.md` renders both tables. The rollout stage checks that each
checkpoint's `pretrained_model` directory exists before launching Isaac Sim and names the missing
path if it does not.

Useful single-stage overrides: `--stage preflight|setup|collect|verify|train|rollout|compare|all`, `--skip-setup`, `--episodes N`, `--steps N`, `--eval-rounds N`, `--policy diffusion|act`, `--seed N`, `--collect-seed N`, `--train-seed N`, `--collect-num-envs N`, `--rollout-num-envs N`, `--collect-profile full|top_band|top_left|top_right`, `--copy-dataset-from NAME`, `--extra-attempts N`, `--checkpoint NAME[,NAME...]|all`, `--batch N`, `--steps-eval`, `--dataset-name NAME`, `--resume`, `--run-name <name>`, `--no-wandb`, `--continue-on-verify-fail`. A standalone `--stage rollout` or `--stage compare` needs `--run-name` of an existing training run; `--stage compare` reads the matching `rollout_logs.tsv` row, falls back to `ROLLOUT_LOG=<path>` or a prior rollout log in the same run directory.

## 4. Stage Table

| Stage | Command run | Expected wall clock (RTX 4090) | Artifact produced |
|---|---|---|---|
| `preflight` | Checks `nvidia-smi`, an inactive Conda env, `git`/`ffmpeg` (plus `make` or `uv` where that stage uses them), `.venv`, `.venv-sim`; prints settings | < 5 s | Console settings block |
| `setup` | `bash team_docs/setup_team_env.sh --yes --skip-login` | 15–30 min first run (~30 s cached) | `.venv/`, `.venv-sim/`, `outputs/entry_cup_stack/<run>/setup.log` |
| `collect` | `(source scripts/sim_env.sh && python scripts/datagen/generate.py --task HCIS-CupStacking-SingleArm-v0 --num_demos 40 --num_envs 1 --seed 42 --device cuda --headless --enable_cameras --record --use_lerobot_recorder --lerobot_dataset_repo_id poeyjeong/cup-stacking-entry)` | 8–15 min (40 attempts) | `datasets/poeyjeong/cup-stacking-entry/` (`meta/info.json`, parquet + MP4s), `collect.log` |
| `verify` | `uv run python scripts/store.py ingest ...` then `store.py verify --store stores/cup-stacking-entry --spec my_specs/cup_stacking/object_pose.ttl my_specs/cup_stacking/image_augmentation.ttl --format text`, then `team_docs/tools/audit_cup_stack_demos.py --dataset datasets/${HF_USER}/<dataset> --format text --strict` (checks each demonstration's last frame against the graded stack criterion; writes `audit.log`), then `hf upload` if `--push` | 10–30 s | `stores/cup-stacking-entry/findings/`, `stores/cup-stacking-entry/figures/`, `ingest.log`, `verify.log`, `audit.log` |
| `train` | `.venv/bin/lerobot-train --dataset.repo_id=poeyjeong/cup-stacking-entry --dataset.root=datasets/poeyjeong/cup-stacking-entry --policy.type=diffusion --policy.device=cuda --output_dir=outputs/train/<run> --job_name=<run> --policy.repo_id=poeyjeong/cup-stacking-entry-diffusion --policy.push_to_hub=<bool> --batch_size=8 --steps=20000 --seed=1000 --wandb.enable=true` | 45–90 min (20k steps, batch 8) | `outputs/train/<run>/checkpoints/last/pretrained_model/`, `train.log` |
| `rollout` | `(source scripts/sim_env.sh && python scripts/rollout.py --task=eval/cup_stacking_eval.py --policy_type=lerobot-diffusion --policy_checkpoint_path=outputs/train/<run>/checkpoints/last/pretrained_model --device=cuda --enable_cameras --headless --num_envs=1 --eval_rounds=50 --seed=42)` | 10–20 min (50 rounds) | `outputs/rollout/<timestamp>.jsonl`, `rollout.log` |
| `compare` | `uv run python scripts/store.py compare --store stores/cup-stacking-entry --spec my_specs/cup_stacking/object_pose.ttl my_specs/cup_stacking/image_augmentation.ttl --rollout-log outputs/rollout/<timestamp>.jsonl --format text` | 10–20 s | `stores/cup-stacking-entry/figures/compare/`, `compare.log`, `outputs/entry_cup_stack/<run>/summary.md` |

Experiment 1 observed wall clock on the L40S (46 GB), 40 attempts, one collection env: collection
46 min, ingest + verify 9 s, training 51 min at 20,000 steps/batch 8, rollout about 2 min per
round (50 rounds ≈ 1.7 h, plus model load). Experiment 2's four collection and rollout envs are
there to cut those two stages; expect roughly 1–1.5 h collection and 30–50 min rollout, measured
rather than promised. The rollout log records `num_envs`, and episode ids (hence seeded starting
conditions) are the same 0–49 sequence whatever the env count.

## 5. What to Paste into the Report

At the end of every run, open `outputs/entry_cup_stack/<run>/summary.md` for the consolidated paths and
the verdicts parsed from `verify.log` and `compare.log`, then pull exact evidence from:

- **Report Section 2 (Dataset):**
  - Episode count, total frames, `fps`, and observation/action dimensions (`observation.state` `(9,)`, `observation.images.front` `(480, 640, 3)`, `observation.images.wrist` `(480, 640, 3)`, `action` `(8,)`) from `datasets/${HF_USER}/cup-stacking-entry/meta/info.json` and `collect.log`.
  - Hugging Face dataset URL and commit hash (`https://huggingface.co/datasets/${HF_USER}/cup-stacking-entry`).
- **Report Section 3 (Data Verification):**
  - The filled specification `my_specs/cup_stacking/object_pose.ttl` (plus secondary lighting spec `my_specs/cup_stacking/image_augmentation.ttl`).
  - Verification text output from `outputs/entry_cup_stack/<run>/verify.log` (per-requirement coverage lines plus the `RESULT:` verdict for each spec).
  - Coverage heatmap figures from `stores/cup-stacking-entry/figures/`.
- **Report Section 4 (Policy Training & Rollout Evaluation):**
  - Policy type, hyperparameters (`batch_size`, `steps`, `seed`, action horizon), and W&B loss curve from `outputs/train/<run>/checkpoints/last/pretrained_model/train_config.json` and `train.log` (plus HF checkpoint URL/hash if pushed).
  - Overall rollout success rate from `outputs/entry_cup_stack/<run>/rollout.log`.
  - In-distribution vs. out-of-distribution breakdown table and comparison figures from `outputs/entry_cup_stack/<run>/compare.log` and `stores/cup-stacking-entry/figures/compare/`.

## 6. Troubleshooting

| Symptom | Cause | Fix |
|---|---|---|
| No GPU / `nvidia-smi` empty or missing | Running on a CPU host or driver not loaded | Switch to the GlowsAI GPU instance (driver 580.65.06+); use `--dry-run` locally to inspect commands without a GPU. |
| `ffmpeg` missing | System package not installed | Run `sudo apt-get update && sudo apt-get install -y ffmpeg` on Ubuntu, then rerun. |
| `.venv-sim` missing | Simulator environment not built yet (or `--skip-setup` used too early) | Run `make install-sim` (or rerun without `--skip-setup`); requires ~25 GB free disk space. |
| Dataset directory empty or `meta/info.json` missing after `collect` | State machine recorded zero successful episodes (`--num_demos` counts attempts, and only succeeded episodes are exported) | Inspect `[Data Usage]` lines in `outputs/entry_cup_stack/<run>/collect.log`, verify GPU/camera rendering, and raise `--episodes` (e.g., `--episodes 60`). |
| `verify` reports short cells and stops before training | One or more pose or lighting grid cells have fewer than `minEpisodesPerCell` episodes | Run `uv run python scripts/store.py explore --store stores/cup-stacking-entry`, then re-run `--stage collect --resume --episodes <higher-total>` (`--resume` continues the existing dataset and counts its episodes toward `--episodes`) with a different `--seed` to fill short cells, then re-run `--stage verify` (only use `--continue-on-verify-fail` for debugging). |
| `train` refuses `outputs/train/<run>` | `lerobot-train` never overwrites an existing `--output_dir` | Pass a fresh `--run-name <new-name>`. |
| `rollout` never terminates and prints no success rate | `--eval_rounds=0` runs indefinitely | Always pass a positive `--eval-rounds N` (the pipeline enforces `N >= 1`). |
| W&B disabled or auth error | `--no-wandb` passed, or `wandb login` has not been run | Run `wandb login` (or `bash team_docs/setup_team_env.sh --yes --load-env --skip-gen --skip-sim`), or intentionally run with `--no-wandb`. |

## 7. Known Limits

- **No `--json` from `store.py` in this pipeline:** `verify --json` and `compare --json` crash on any `image_augmentation` spec (`TypeError: Object of type Decimal is not JSON serializable`, an upstream defect in the read-only `scripts/store.py`). The pipeline reads the plain-text reports instead; do not add `--json` back without fixing the course script first.
- **Declared collection-side randomization edit:** The cup-stacking task configuration (`packages/simulator/src/simulator/tasks/cup_stacking/cup_stacking_env_cfg.py`) was edited to align collection-side object-position and lighting randomization with the evaluation box. This edit is declared in `team_docs/AGENTS.md` and **must be disclosed in the report**, noting that rollout evaluation still runs against the unmodified `eval/cup_stacking_eval.py`.
- **Declared collection-side state-machine edit:** `packages/simulator/src/simulator/datagen/state_machine/cup_stacking.py` now judges a demonstration successful with the graded criterion (|dx|, |dy| ≤ 0.02 m, 0.08 ≤ dz ≤ 0.10 m) instead of ±0.05 m x/y with no z check. Declared in `team_docs/AGENTS.md` §6; `eval/` is untouched.
- **Strict demo audit (`team_docs/tools/audit_cup_stack_demos.py`)**: after `verify`, the pipeline reads the last recorded frame of every demonstration (`object_position.blue_cup` minus `object_position.pink_cup`) and reports whether the finished stack satisfies the graded criterion. It is CPU-only, reads parquet only, exits 1 under `--strict` if any demonstration fails, and is a warning (not a gate) inside the pipeline.
- **Coverage is a diagnostic, not a performance claim:** Passing `store.py verify` (or high in-distribution coverage in `store.py compare`) only establishes that recorded demonstrations covered the specified pose and lighting bins. It does not guarantee high policy success rate or generalization outside the covered ranges.
