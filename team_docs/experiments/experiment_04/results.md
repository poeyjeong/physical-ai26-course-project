# Experiment 4 results · Cup Stacking, targeted top-band collection into v3

**Run completed:** 2026-12-19 (UTC) on GlowsAI L40S · **Branch:** `exp/cup-stack-4` @ `60fdeb6` ·
**Run name:** `exp04-diffusion-v3` · **Dataset:** `Sunnyshineshow/cup-stacking-entry-v3`
(125 episodes, 74,375 frames, 60 fps).

## Collection

`cup-stacking-entry-v3` was created by copying Experiment 2's 84-episode v2 dataset and adding
graded-valid demonstrations from the collection-only blue-cup profiles:

- `top_left` (blue x 8.80–8.90, y 6.48–6.58): 60-attempt probe (seed 201) plus 60-attempt top-up
  (seed 202); 17 valid demos added.
- `top_right` (blue x 8.90–9.00, y 6.48–6.58): 40 attempts (seed 203); 24 valid demos added.
- Final v3 blue-cup start cells: RB 46, LB 18, RT 41, LT 20 (total 125; boundary rounding makes
  the per-pass labels slightly approximate). Pink cup and lighting remained on the full graded
  ranges.

Collection took about 2 h 30 min in total across the three passes at 4 environments. The expanded
dataset passed both coverage specs (`object_pose` 4/4 cells, `image_augmentation` 4/4 cells) and
the strict audit checked **125/125** demonstrations as graded-valid.

## Training and results

Same Diffusion Policy recipe as Experiment 2: 30,000 updates, batch 8, train seed 1000, cosine
decay, checkpoints every 7,500 steps. Training finished in **1 h 14 min 36 s**; final loss
**0.004–0.005**; 3.2 passes over the 125 episodes. No `--push` was used.

| Rollout | Success | Rate |
|---|---:|---:|
| Checkpoint `030000`, seed 42 | 20/50 | 40% |
| Checkpoint `030000`, seed 43 | 19/50 | 38% |
| Pooled | 39/100 | 39% |

All rollout logs were in-distribution 50/50 for both Object Poses and Image Augmentations.

Per blue-cup start cell at the final checkpoint (both seeds):

| Blue-cup cell (x, y) | v3 training demos | v2 training demos | v3 rollout success | Exp 3 rollout success |
|---|---:|---:|---:|---:|
| RB (x≥8.90, y<6.48) | 46 | 46 | 8/16 (50%) | 14/16 (88%) |
| LB (x<8.90, y<6.48) | 18 | 18 | 21/33 (64%) | 20/33 (61%) |
| RT (x≥8.90, y≥6.48) | 41 | 15 | 6/19 (32%) | 8/19 (42%) |
| LT (x<8.90, y≥6.48) | 20 | 5 | 4/32 (13%) | 3/32 (9%) |

Top band: **10/51 (20%)** vs 11/51 (22%) in Experiment 3. Bottom band: **29/49 (59%)** vs
34/49 (69%). Overall Experiment 4 (39/100, Wilson 95% CI 30–49%) is lower than Experiment 3
(45/100, CI 36–55%; two-sided Fisher p≈0.47). The top band did not improve; overall accuracy did
not improve.

## Interpretation

Targeted collection raised the top-band share of training data from 24% (20/84) to 49% (61/125),
but the retrained model's top-band success stayed around 20% and overall success fell slightly.
This argues against demo count per cell being the only limiting factor for the blue top band.
Two caveats:

- The 30,000-step run saw 3.2 passes over v3, versus 4.8 passes for Experiment 2 on v2 and 9.6 for
  Experiment 3 on v2; the larger dataset may be under-trained at 30k steps.
- With two seeds, the 39% versus 45% difference is not statistically distinguishable; the
  experiment is a negative result, not proof that targeted data cannot help with a longer
  training schedule.

For the report, Experiment 3's 60,000-step checkpoint remains the best measured model (23/50 seed
42, 22/50 seed 43). If there is time, the clean follow-up is a 45,000- or 60,000-step run on v3 to
separate under-training from data composition; otherwise freeze and report the negative result.

## Saved artifacts

- [Training loss](training_loss.png)
- [Blue-cup coverage](blue_cup_coverage.png)
- [Pink-cup coverage](pink_cup_coverage.png)
- [Lighting coverage](lighting_coverage.png)
- [Training config](train_config.json)

## Artifacts

- Rollout logs: `outputs/rollout/20261218-200405.jsonl` (seed 42),
  `outputs/rollout/20261218-204942.jsonl` (seed 43).
- Run logs: `outputs/entry_cup_stack/exp04-diffusion-v3/summary.md`,
  `rollout_logs.tsv`, `compare_results.tsv`, `train.log`, `verify.log`, `audit.log`.
- Checkpoints: `outputs/train/exp04-diffusion-v3/checkpoints/{007500,015000,022500,030000}`.
- Collection runs: `outputs/entry_cup_stack/exp04-collect-left-probe/`,
  `exp04-collect-left/`, `exp04-collect-right/`.
