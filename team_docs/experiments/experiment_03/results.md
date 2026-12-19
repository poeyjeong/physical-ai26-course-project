# Experiment 3 results · Cup Stacking, 60,000 updates

**Run completed:** 2026-12-18 (UTC) on GlowsAI L40S · **Branch:** `exp/cup-stack-3` @ `c6c32b7` ·
**Run name:** `exp03-diffusion-60k` · **Dataset:** `Sunnyshineshow/cup-stacking-entry-v2`
(84 graded-valid episodes, 49,980 frames, 60 fps).

## Run facts

- Collection and verification were reused unchanged from Experiment 2: `verify` passed both
  specs (`blue_cup` 4/4, `pink_cup` 4/4, `rect_light` 4/4); strict demo audit was **84/84
  graded-valid**.
- Training: Diffusion Policy, batch 8, seed 1000, **60,000 updates** with cosine decay to zero,
  checkpoints saved every 15,000 updates (`015000`, `030000`, `045000`, `060000`).
  Training finished in **2 h 30 min 27 s**; final training loss **0.003**; 9.6 passes over the
  dataset.
- Rollout: unmodified `eval/cup_stacking_eval.py`, 50 episodes in 4 same-start environments per
  evaluation. All rollout logs were **in-distribution 50/50** for both Object Poses and
  Augmentation specs, so failure is not explained by unseen starts or lighting.

## Results

| Checkpoint | Seed | Success | Rate |
|---|---:|---:|---:|
| `015000` | 42 | 0/50 | 0% |
| `030000` | 42 | 19/50 | 38% |
| `045000` | 42 | 6/50 | 12% |
| `060000` | 42 | 23/50 | 46% |
| `060000` | 43 | 22/50 | 44% |

Experiment 2's final 30,000-update model was **21/50 (42%)** on seed 42. The final Experiment 3
checkpoint improves by two episodes on the same 50 starts (23/50, 46%; Wilson 95% CI 33–60% versus
29–56% for Experiment 2; two-sided Fisher p≈0.84 if treated as independent batches). Seed 43 gives
22/50 (44%), consistent with a true rate around 45%. The gain over Experiment 2 is not
statistically meaningful.

## What changed in the failure pattern

The checkpoint curve is **not monotonic**: 0% at 15k, 38% at 30k, 12% at 45k, 46% at 60k.
The final checkpoint remains the best one and `045000` is not a usable intermediate.

Per blue-cup start cell at the final checkpoint, pooling both seeds (100 episodes total):

| Blue-cup cell (x, y) | Training demos in v2 | Rollout success |
|---|---:|---:|
| RB (x≥8.90, y<6.48) | 46 | 14/16 (88%) |
| LB (x<8.90, y<6.48) | 18 | 20/33 (61%) |
| RT (x≥8.90, y≥6.48) | 15 | 8/19 (42%) |
| LT (x<8.90, y≥6.48) | 5 | 3/32 (9%) |

The top band (RT+LT) is **11/51 (22%)**, while the bottom band is **34/49 (69%)**. Success tracks
the number of demonstrations available in each start cell, and the weakest cell (LT) has only five
training demonstrations. This motivates Experiment 4: targeted data collection into a new
`cup-stacking-entry-v3` dataset, followed by one 30,000-update retrain.

## Saved artifacts

- [Training loss](training_loss.png)
- [Blue-cup coverage](blue_cup_coverage.png)
- [Pink-cup coverage](pink_cup_coverage.png)
- [Lighting coverage](lighting_coverage.png)
- [Training config](train_config.json)

## Artifacts

- Rollout logs: `outputs/rollout/20261218-114003.jsonl` (`015000` seed 42),
  `outputs/rollout/20261218-121519.jsonl` (`030000` seed 42),
  `outputs/rollout/20261218-125103.jsonl` (`045000` seed 42),
  `outputs/rollout/20261218-132945.jsonl` (`060000` seed 42),
  `outputs/rollout/20261218-140757.jsonl` (`060000` seed 43).
- Run logs: `outputs/entry_cup_stack/exp03-diffusion-60k/summary.md`,
  `rollout_logs.tsv`, `compare_results.tsv`, `train.log`, `verify.log`, `audit.log`.
- Model checkpoints: `outputs/train/exp03-diffusion-60k/checkpoints/{015000,030000,045000,060000}`.
- VNC rollout screenshot: [rollout_vnc_seed42.png](rollout_vnc_seed42.png) and cropped viewport [rollout_vnc_seed42_viewport.png](rollout_vnc_seed42_viewport.png) from a non-headless 060000 run, seed 42, 2 episodes both succeeded (`outputs/rollout/20261219-014819.jsonl` on the instance).
