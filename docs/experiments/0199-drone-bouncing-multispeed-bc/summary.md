# Experiment 0199 — Multi-speed learned bouncing receiver

- **Status:** complete (mixed: seen speeds pass, held-out 0.3 fails; no benchmark
  freeze)
- **Date:** 2026-12-15
- **Type:** world #2 / multi-speed training for the bouncing receiver
- **Task:** `world.drone.bouncing-report.v1`
- **Code:** `src/fabline/harness/drone_bouncing_multispeed_bc.py`
- **CLI:** `python -m fabline drone-bouncing-multispeed-bc`
- **Pre-registration:** [`preregistration.md`](preregistration.md)
- **Benchmark:** none; world #2 is not frozen
- **Related:** RFC 0048, ADR 0079, experiments 0196–0198

## Result in one paragraph

**Multi-speed training fixes most of the 0198 gap, but not all of it.** DAgger
is **1.00 at all six training speeds and at held-out 0.7/0.9**, but **0.00 at
held-out 0.3**; H3 fails. The cross-speed mean is **0.889**, so H4 passes. BC is
variable at held-out speeds (0.10 at 0.3, 0.65–1.00 elsewhere). The teacher stays
1.00 everywhere. This is a mixed result: most interpolation works, but 0.3 is a
failure pocket. No benchmark freeze.

## Method

- Train speeds: 0.2, 0.4, 0.5, 0.6, 0.8, 1.0.
- Eval speeds: the six train speeds plus held-out 0.3, 0.7, 0.9.
- Receiver observation: 31 features from 0196, including reported velocity.
- Teacher: scripted `BouncingLeadPolicy`.
- Student: `StandardScaler` + `MLPRegressor(hidden=(64, 64), max_iter=300,
  random_state=0)`.
- Training: 20 teacher episodes per speed (seeds 31000 + speed index ×100);
  2 DAgger rounds ×20 per speed (seeds 32000/33000 + speed index ×100).
- Evaluation: seeds 110150–110169 at every eval speed; teacher, BC, DAgger.
- Replay: speed 1.0, learned DAgger policy.

## Formal results

| Speed | Teacher | BC | DAgger |
|---:|---:|---:|---:|
| 0.2 | 1.00 | 1.00 | **1.00** |
| 0.3 | 1.00 | 0.10 | **0.00** |
| 0.4 | 1.00 | 1.00 | **1.00** |
| 0.5 | 1.00 | 1.00 | **1.00** |
| 0.6 | 1.00 | 0.95 | **1.00** |
| 0.7 | 1.00 | 1.00 | **1.00** |
| 0.8 | 1.00 | 0.95 | **1.00** |
| 0.9 | 1.00 | 0.65 | **1.00** |
| 1.0 | 1.00 | 0.80 | **1.00** |

Cross-speed DAgger mean: **0.889**. Rows: 43,697 teacher / 135,267 after two
DAgger rounds; 143.4 s. Replay: seed 110150, speed 1.0, 399 actions, hash
`db6192f82bd53c6973fa232706a4a314a56292295fa357acaf492cd4219754f6`.

## Gates

| Gate | Threshold | Result |
|---|---|---|
| H1 teacher all speeds | ≥0.80 all | **pass**, 1.00 |
| H2 train-speed DAgger | ≥0.80 all six | **pass**, 1.00 |
| H3 held-out interpolation | ≥0.80 at 0.3/0.7/0.9 | **fail**, 0.3 is 0.00 |
| H4 cross-speed mean | ≥0.80 | **pass**, 0.889 |
| H5 one report | exactly 1 per episode | **pass** |
| H6 replay/hash | exact at 1.0 | **pass** |
| H7 cost | rows/seconds reported | **pass** |

`positive = false`; no benchmark freeze.

## Interpretation

- **Multi-speed training works on most of the sweep.** All training speeds and
  held-out 0.7/0.9 reach 1.00.
- **0.3 is a failure pocket.** The pilot showed 1.00 at 0.3, but the formal block
  is 0.00; the pilot was optimistic. This is a genuine held-out failure, not a
  threshold change.
- **Interpolation is not uniform.** Nearby speeds 0.2/0.4 both work; 0.3 does
  not, so the failure is likely phase/report timing, not simple speed
  interpolation.
- **BC is less robust than DAgger** at held-out speeds (0.10 at 0.3, 0.65–1.00
  elsewhere); DAgger is 1.00 except at 0.3.
- **One start, one delay, one controller.** Not a general speed-robustness
  result.
- **No benchmark freeze.**

## Next

1. Dense-speed training is 0200: DAgger 1.00 at all 17 eval speeds on fresh
   seeds; BC 0.90–1.00; all gates pass.
2. A delay × speed grid.
3. Learned reporter with a report cost.
4. Do not tune MLP size, DAgger budget, train/eval speeds, observation features,
   controller gains, seeds, or task on test.

## Artifacts

- Pre-registration: [`preregistration.md`](preregistration.md)
- Task card: [`../../tasks/drone-bouncing-report.md`](../../tasks/drone-bouncing-report.md)
- Raw results: `results/drone-bouncing-multispeed-bc/` (ignored)
