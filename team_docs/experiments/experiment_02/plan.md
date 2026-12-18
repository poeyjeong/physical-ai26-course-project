# Experiment 2 · Cup Stacking, data scaling and graded-valid demonstrations

**Branch:** `exp/cup-stack-2` (base `main` @ `1a9493a`) · Prepared 2026-12-16 · Run completed 2026-12-17; see [`results.md`](results.md).

Experiment 1 produced 24 successful demonstrations from 40 attempts and a Diffusion Policy that
stacked the cups in 11/50 rollouts (22%). This plan records what Experiment 2 changes and why,
before any GPU time is spent. It follows the Experiment 1 record at
[`../experiment_01/results.md`](../experiment_01/results.md).

## What Experiment 1 showed

- 40 collection attempts, 24 saved demonstrations (60%), 14,280 frames at 60 Hz.
- Object-pose verification failed on one blue-cup cell (x 8.80–8.90, y 6.48–6.58: 1 demo, needs 2);
  lighting passed 4/4. Training nevertheless ran on the 24 demos (a separate stage).
- Diffusion Policy (ResNet-18, 20,000 updates, batch 8, training seed 1000, ~11.2 epoch
  equivalents) reached training loss 0.006; rollout on the graded evaluation (seed 42, 50 trials)
  succeeded 11 times (22%).
- The comparison 8/36 in-coverage vs 3/14 out-of-coverage (22.22% vs 21.43%, 0.79 pp) has no
  statistical power (Fisher exact p = 1.0).
- Exploratory split: pink cup y ≥ 6.48 -> 10/28 successes vs y < 6.48 -> 1/22 (p = 0.014). It is a
  position to investigate, not an established cause.
- Two audit findings from the Experiment 1 review:
  1. The collector judged a demonstration successful at ±5 cm x/y with no z check
     (`state_machine/cup_stacking.py`), while the graded criterion is ±2 cm x/y and 8–10 cm z
     (`eval/cup_stacking_eval.py`). Some of the 24 demos may therefore not be graded-valid stacks;
     the dataset records the per-frame cup positions, so this is measurable on the archived dataset.
  2. The pipeline never passed `--seed` to `lerobot-train` (LeRobot's default 1000 was used while
     `summary.md` printed 42), hardcoded one collection env, and always evaluated `checkpoints/last`.

## What Experiment 2 changes

| Item | Experiment 1 | Experiment 2 |
|---|---|---|
| Success check for a saved demo | ±5 cm x/y, no z | **Graded criterion:** \|dx\|,\|dy\| ≤ 0.02 m, 0.08 ≤ dz ≤ 0.10 m |
| Collection attempts | 40 | **160** (across 4 parallel envs, new collection seed 101) |
| Collection envs | 1 | **4** (`--collect-num-envs 4`) |
| Dataset | `cup-stacking-entry` (kept unchanged) | **`cup-stacking-entry-v2`** (new, fresh) |
| Policy Hub repo | `cup-stacking-entry-diffusion` | `cup-stacking-entry-v2-diffusion` (derived from dataset name) |
| Training steps | 20,000 | **30,000** (batch 8, same Diffusion Policy; ~2.5× data at ~4.4× compute-step ratio) |
| Training checkpoints | only `020000` evaluated | `--steps-eval` saves `007500/015000/022500/030000`; every checkpoint can be rolled out with `--checkpoint NAME` |
| Training seed | implicit 1000 | explicit `--train-seed 1000` (same value, now logged) |
| Rollout | 50 rounds, 1 env, seed 42 | **50 rounds, 4 envs**, same seed-42 start sequence (episode ids 0–49 are unchanged) |
| Strict demo audit | none | `team_docs/tools/audit_cup_stack_demos.py` runs after verify; every demo's last frame must satisfy the graded criterion |

The two collection-side changes (task-randomisation edit from Experiment 1 and the state-machine
success constants above) are declared in `team_docs/AGENTS.md` §6. `eval/` is untouched, and the
graded rollout is identical to Experiment 1 apart from the number of parallel envs.

## Questions Experiment 2 can answer

1. Does a larger, graded-valid demonstration set improve rollout success above 11/50?
2. Does the earlier failure pattern (pink y < 6.48, blue cell (1, 0)) persist with more data?
3. Which training step (7.5k / 15k / 22.5k / 30k) gives the best rollout success?
4. What fraction of Experiment 1's 24 demos were graded-valid stacks (run the audit on the archived
   dataset)? This goes in the report's Discussion.

## Run command

Run from the repository root on the GlowsAI L40S instance, after `conda deactivate`:

```bash
bash team_docs/run_entry_cup_stack.sh \
  --dataset-name cup-stacking-entry-v2 \
  --run-name exp02-diffusion-160 \
  --episodes 160 --collect-num-envs 4 --collect-seed 101 \
  --steps 30000 --batch 8 --steps-eval --train-seed 1000 \
  --eval-rounds 50 --rollout-num-envs 4 --seed 42 \
  --push
```

`--push` checks `hf auth whoami` in the verify stage after collection; confirm that succeeds
before launching, or omit `--push` and upload the dataset and checkpoint manually afterwards.

If `verify` reports a short coverage cell, add attempts and re-verify:

```bash
bash team_docs/run_entry_cup_stack.sh \
  --stage collect --dataset-name cup-stacking-entry-v2 --run-name exp02-diffusion-160 \
  --episodes 220 --collect-num-envs 4 --collect-seed 102 --resume
bash team_docs/run_entry_cup_stack.sh \
  --stage verify --dataset-name cup-stacking-entry-v2 --run-name exp02-diffusion-160
```

Then run `--stage train`, `--stage rollout`, `--stage compare` with the same `--run-name` and
`--dataset-name`. To evaluate an intermediate checkpoint:

```bash
bash team_docs/run_entry_cup_stack.sh \
  --stage rollout --dataset-name cup-stacking-entry-v2 --run-name exp02-diffusion-160 \
  --checkpoint 015000 --eval-rounds 50 --rollout-num-envs 4 --seed 42
bash team_docs/run_entry_cup_stack.sh \
  --stage compare --dataset-name cup-stacking-entry-v2 --run-name exp02-diffusion-160
```

## Expected cost and wall clock (L40S 46 GB, team GlowsAI account)

| Stage | Estimate | Basis |
|---|---|---|
| Collect 160 attempts, 4 envs | ~1–1.5 h | Experiment 1: 46 min for 40 attempts at 1 env |
| Verify + audit | < 1 min | Experiment 1: 9 s |
| Train 30,000 steps, batch 8 | ~75 min | Experiment 1: 51 min for 20,000 steps |
| Rollout 50 episodes, 4 envs | ~30–50 min | Experiment 1: ~2 min/round at 1 env |
| Compare | < 1 min | |
| **Total** | **~2.5–4 GPU-hours (~1.2–2 credits)** | credits are not the constraint before 21 Dec |

## Success criteria and fallback

- **Primary outcome:** rollout success rate on the same 50 seed-42 starts vs Experiment 1's 11/50
  (22%). Report the exact count and the coverage breakdown, plus a confidence interval rather than
  a bare percentage.
- **Diagnostic outcomes:** per-cell success, pink y split, checkpoint curve, strict-demo audit count.
- **Fallback if success does not improve:** report the negative result honestly; evaluate the best
  intermediate checkpoint; add the test-set coverage analysis; if time remains, consider ACT on
  the same dataset as a controlled policy comparison.
- **Evidence to keep:** `outputs/entry_cup_stack/exp02-diffusion-160/` (all stage logs + summary),
  `outputs/rollout/*.jsonl`, `stores/cup-stacking-entry-v2/`, dataset and checkpoint on the Hub with
  commit hashes, GlowsAI billing/credits, and the operator name. Release the GlowsAI instance after
  uploads are verified.
