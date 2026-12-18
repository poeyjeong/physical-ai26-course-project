# Experiment 4 · Cup Stacking, targeted data collection into v3

**Branch:** `exp/cup-stack-4` (from `exp/cup-stack-3` @ `c6c32b7`) · Prepared 2026-12-19 · **Run completed 2026-12-19; see [`results.md`](results.md).**

Experiment 3 showed that extending training from 30,000 to 60,000 updates does not materially
improve a Diffusion Policy on `cup-stacking-entry-v2`: the final checkpoint reached 23/50 (46%)
on seed 42 and 22/50 (44%) on seed 43, versus 21/50 (42%) for Experiment 2, with overlapping
confidence intervals and a non-monotonic checkpoint curve (0%, 38%, 12%, 46%). The limitation is
much clearer in the start-position breakdown of the final model (pooling both seeds):

| Blue-cup cell (x, y) | Training demos in v2 | Rollout success |
|---|---:|---:|
| RB (x≥8.90, y<6.48) | 46 | 14/16 (88%) |
| LB (x<8.90, y<6.48) | 18 | 20/33 (61%) |
| RT (x≥8.90, y≥6.48) | 15 | 8/19 (42%) |
| LT (x<8.90, y≥6.48) | 5 | 3/32 (9%) |

The top band is 11/51 (22%) while the bottom band is 34/49 (69%). Experiment 4 therefore targets
the blue top band with additional graded-valid demonstrations, adds them to a copy of v2, and
retrains the same Diffusion Policy once for 30,000 updates.

## What changes from Experiment 3

| Setting | Experiment 3 | Experiment 4 |
|---|---|---|
| Dataset | `cup-stacking-entry-v2` (84 demos) | **`cup-stacking-entry-v3`**, copy of v2 plus targeted top-band demos |
| Collection randomization | blue cup full ±0.1 m box | **`top_left` / `top_right` profiles** (blue cup y in 6.48–6.58; pink cup and lighting unchanged) |
| Training | 60,000 updates | **30,000 updates**, same batch 8, seed 1000, Diffusion Policy |
| Evaluation | checkpoints 15k/30k/45k/60k, seed 42 + 43 | **checkpoint `030000`**, 50 seed-42 and 50 seed-43 starts |

The collection-side range change is allowed by course spec §5.4.3 and recorded in
`team_docs/AGENTS.md` §6.2. Rollout still uses the unmodified `eval/cup_stacking_eval.py`; both
collection profiles stay inside its ±0.1 m box, so every demonstration is comparable with the
graded start distribution. Collection uses distinct seeds per resume pass because `generate.py`
seeds its random streams from `--seed`.

## Collection

The pipeline has three new flags for this experiment:

- `--collect-profile full|top_band|top_left|top_right`: blue-cup range for `generate.py`; `top_left`
  is x 8.80–8.90 and y 6.48–6.58, `top_right` is x 8.90–9.00 and y 6.48–6.58.
- `--copy-dataset-from NAME`: requires `--resume` and a new `--dataset-name`; copies
  `datasets/<hf_user>/NAME` to the target dataset before collecting, leaving the source untouched.
- `--extra-attempts N`: requires `--resume`; sets `--num_demos` to the current saved episode count
  plus N. This is important because `generate.py` starts its episode index at the number of saved
  episodes when resuming. Distinct seeds are passed on each pass.

Run from the repo root with a repo-root `.env` containing `HF_USER=Sunnyshineshow` and
`HF_TOKEN` (all commands below rely on it; without it the pipeline falls back to `poeyjeong`):

```bash
# 1. Create v3 from v2 and probe top-left; stop and inspect after 60 attempts.
HF_USER=Sunnyshineshow bash team_docs/run_entry_cup_stack.sh \
  --stage collect --dataset-name cup-stacking-entry-v3 \
  --copy-dataset-from cup-stacking-entry-v2 \
  --collect-profile top_left --resume --extra-attempts 60 \
  --collect-num-envs 4 --collect-seed 201 \
  --run-name exp04-collect-left-probe

# 2. Top up top-left if LT has fewer than 20 valid demos (repeat with new seeds if needed).
HF_USER=Sunnyshineshow bash team_docs/run_entry_cup_stack.sh \
  --stage collect --dataset-name cup-stacking-entry-v3 \
  --collect-profile top_left --resume --extra-attempts 120 \
  --collect-num-envs 4 --collect-seed 202 \
  --run-name exp04-collect-left

# 3. Add upper-right demos until RT has roughly 20 valid demos.
HF_USER=Sunnyshineshow bash team_docs/run_entry_cup_stack.sh \
  --stage collect --dataset-name cup-stacking-entry-v3 \
  --collect-profile top_right --resume --extra-attempts 80 \
  --collect-num-envs 4 --collect-seed 203 \
  --run-name exp04-collect-right
```

Do not pass `--copy-dataset-from` again after the first pass: the copy creates
`datasets/Sunnyshineshow/cup-stacking-entry-v3` and the script refuses a non-empty target.
Expected yield is low for LT (Experiment 2 had 5 LT demos), so the first 60 attempts are a probe
to check the actual resume/recorder yield before spending more credits. If the probe shows resume
problems, stop and validate on a small copied dataset before more collection.

After collecting, verify the expanded dataset and audit its last frames:

```bash
HF_USER=Sunnyshineshow bash team_docs/run_entry_cup_stack.sh \
  --stage verify --dataset-name cup-stacking-entry-v3 \
  --run-name exp04-diffusion-v3

uv run python scripts/store.py explore --store stores/cup-stacking-entry-v3
```

`verify` must pass 4/4 on both specs, and `audit.log` must show all episodes graded-valid. Check
the blue-cell counts before training; the goal is at least 20 valid demos in both top cells.

## Training and evaluation

```bash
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

No `--push` on training: policy repo names derive from the dataset name, so review the result
first and upload only the selected checkpoint under a distinct name.

## Budget and decision rule

- Collection: probe 60 + up to 120 LT + 80 RT attempts at 4 envs, roughly 1.5–3 h depending on
  top-cell yield. Training: ~1 h 15 min. Two 50-episode rollouts: ~1 h 15 min.
- Primary metric: `030000` on seed 42, compared with Experiment 3's 23/50 (46%); secondary:
  seed 43 compared with 22/50 (44%), and the top-band success rate (Experiment 3: 11/51, 22%).
- If `030000` improves the top band and overall rate, use it as the final model. If it stays near
  45% overall, stop collecting and write the report with the data-skew evidence; no further
  architecture or RL experiments.
