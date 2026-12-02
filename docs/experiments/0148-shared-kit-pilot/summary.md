# Pilot 0148 — Three-crew shared repair kits

- **Status:** pilot negative/ceiling; not promoted; no benchmark freeze
- **Date:** 2026-12-02
- **Type:** exploratory multi-agent / shared-resource mechanic
- **Task:** none; candidate `factory.power.crew-shared-kit.v1` was not created
- **Code:** exploratory wrapper; not committed
- **Benchmark:** none; frozen ladder unchanged
- **Related:** experiments 0062 (three-crew assignment), 0142/0143 (multi-agent
  partial), 0116/0117 (rollout rankers)

## Result in one paragraph

**A one-shot three-crew task with two shared repair kits is a control, not a
discriminator.** On seeds 21000–21004, the 2-kit oracle scores **326** and a
greedy assignment that picks the two highest-outage targets and assigns the best
crews also scores **326 / 1.00**; a rollout ranker also reaches **326 / 1.00**.
Nearest-two is 176 / 0.20. Adding a radius-10 per-crew visibility mask leaves
greedy at **250 / 0.60** vs oracle **254 / 0.60**, still a four-point gap. The
shared-kit constraint alone does not create a method gap, so the task was not
promoted and no code was committed.

## Setup

- 3 crews, 3 positive bridges, 2 repair kits; one-shot assignment.
- 32×16 `random_gear`, capacity 24, success threshold 250 for the 2-kit check.
- Actions: 64 joint assignments; legal actions assign at most two crews to
  positive targets.
- Baselines: noop, single, nearest-two, greedy-two, oracle over legal actions.
- Ranker: rollout-labeled GBDT, 150 training layouts (seeds 25000–25149),
  4,200 rows; evaluation seeds 21000–21004.
- Visibility check: radius 10 per-crew mask; a crew can only be assigned a
  target within its radius.

## Results

### No visibility mask

| Policy | Score | Success |
|---|---:|---:|
| nearest-two | 176 | 0.20 |
| greedy-two | **326** | **1.00** |
| rollout ranker | **326** | **1.00** |
| oracle (2 kits) | **326** | **1.00** |

### Radius-10 visibility

| Policy | Score | Success |
|---|---:|---:|
| nearest-two | 176 | 0.20 |
| greedy-two | 250 | 0.60 |
| oracle (2 kits) | 254 | 0.60 |

## Why it is not promoted

- **Greedy matches the oracle.** The one-shot resource allocation reduces to
  choosing the two highest-outage targets and assigning the best crews; there is
  no gap for a learned method to close.
- **Visibility does not create a gap.** At radius 10, greedy is four points
  below the oracle; the ranker has no meaningful room.
- **The success threshold is a design choice.** A 2-kit task cannot reach the
  original 400 threshold; changing the threshold to 250 makes greedy succeed.
- **A one-shot task is the wrong shape for shared resources.** A sequential
  3-crew task with repair-slot contention and local views is a new mechanic, not
  a wrapper; it needs an RFC and a separate task card.

## Next

1. Do not promote the one-shot shared-kit task or train a ranker for it.
2. If shared resources are pursued, design a **sequential 3-crew task** with
   repair-slot contention, local views, and a new RFC.
3. Keep 0142/0143 as the multi-agent boundary record.
4. No benchmark freeze.

## Artifacts

- Exploratory wrapper: not committed.
- Raw pilot data: none.
