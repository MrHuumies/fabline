# Task card — sequential three-crew shared repair bay

- **Task ID:** `factory.power.crew-shared-sequential.v1`
- **Version:** 0.1.0
- **Status:** Phase 1 baseline audit positive (0149); factored BC negative
  (0150); assignment hybrid positive (0151); one-shot critic mixed (0153);
  slot critic positive (0154); combined/co-trained pilots negative (0155/0156);
  learned movement positive (0157); 40-seed block stable (0158); scope review:
  no Phase 1 freeze (ADR 0063); no frozen benchmark
- **World:** `factory-0.1.0` + wired power (task-layer crews)
- **Owner:** FABLINE
- **Date:** 2026-12-02
- **Closeout:** [`0066-close-shared-bay-line.md`](../decisions/0066-close-shared-bay-line.md)
- **RFC:** [`0043-shared-repair-bay.md`](../rfcs/0043-shared-repair-bay.md)
- **ADR:** [`0062-shared-repair-bay.md`](../decisions/0062-shared-repair-bay.md)
- **Scope review:** [`coverage-review-shared-bay.md`](../coverage-review-shared-bay.md)
- **Related:** `factory-v0.6`, experiments 0142/0143/0148/0149

## Phenomenon

Three repair crews move through a repair yard with five failed wires. A single
shared repair bay allows only one crew to repair per decision step; the other
two must move or wait. The task tests sequential movement, repair progress, and
slot coordination, not a one-shot assignment.

## Contract (Phase 1)

- **Crews:** 3 task-layer crews; positions serialized for replay.
- **Targets:** 5 failed wires selected by outage.
- **Action per crew:** move N/E/S/W, wait, repair.
- **Joint action:** `6^3 = 216`, masked so at most one crew repairs per step.
- **Episode:** 600 ticks; decision interval 10; repair ticks 6.
- **Observation:** 35 features: tick, score, 3 crew positions, per-target failed
  state, distances from all 3 crews, progress, repaired fraction, budget.
- **Reward:** production score change plus progress/repair bonuses.
- **Success:** all five targets repaired within 600 ticks.
- **No local views or messages in Phase 1.**

## Baselines

| Baseline | Rule |
|---|---|
| noop | all crews wait |
| single_crew | crew 0 pursues nearest; others wait |
| greedy | each crew pursues its nearest failed target |
| assigned | distinct nearest assignment over 3 crews and 5 targets |
| random | uniform legal joint action |
| 3-slot assigned/greedy | same policy with the shared constraint removed |

## Results — 0149

Seeds 110150–110154, 5 episodes each.

| Policy | Score | Success | Repairs |
|---|---:|---:|---:|
| assigned | **84.4** | **1.00** | 5.0 |
| greedy | 70.4 | 1.00 | 5.0 |
| single crew | 26.8 | 0.28 | 3.6 |
| random | 0.0 | 0.00 | 0.04 |
| 3-slot assigned | **126.8** | **1.00** | 5.0 |

Slot gap (3-slot minus 1-slot assigned): **42.4**.

## Gates

| Gate | Threshold | 0149 |
|---|---|---|
| H1 coordination | best scripted ≥ single +10 | pass, +57.6 |
| H2 scripted success | ≥0.60 | pass, 1.00 |
| H3 slot pressure | 3-slot ≥ 1-slot +10 | pass, +42.4 |
| H4 replay | frozen hash unchanged | pass |
| H5 cost | seeds/episodes/slots reported | pass |

All five gates pass; `positive = true`; `control = false`.

## Factored BC (0150)

A shared 6-action classifier with a crew one-hot, trained on 300 teacher
episodes, scores 23.6 / 0.36 vs assigned 84.4 / 1.00, greedy 70.4 / 1.00, and
single crew 26.8 / 0.28. H2 passes; H3/H4 fail. Two DAgger rounds were worse
(11.2 / 0.20) and were not used. The factored-BC line is closed at this budget;
a CTDE/graph policy or a larger budget is a new pre-registration. See
[`experiments/0150-shared-bc`](../experiments/0150-shared-bc/summary.md).

## Learned assignment (0151)

A pairwise crew→target classifier plus scripted slot-aware movement scores
46.0 / 0.88 vs single 26.8 / 0.28, factored BC 23.6 / 0.36, and assigned 84.4 /
1.00. All six gates pass. Movement/repair are still scripted; this is a hybrid,
38.4 points below the assigned ceiling. See
[`experiments/0151-shared-assignment`](../experiments/0151-shared-assignment/summary.md).

## Centralized assignment critic (0153)

A rollout critic ranks the 60 initial assignments and runs a fixed-assignment
scripted controller. It scores 37.6 / 0.84 vs the 0151 hybrid 46.0 / 0.88,
single 26.8 / 0.28, and assigned 84.4 / 1.00. H1/H2/H3/H6 pass; H4/H5 fail. The
27-seed pilot (67.6) was optimistic. The critic line is closed at this
representation; a per-step critic or proper actor-critic is the next method. See
[`experiments/0153-shared-critic`](../experiments/0153-shared-critic/summary.md).

## Per-step slot critic (0154)

When multiple crews are adjacent, a learned critic chooses which crew gets the
single repair slot. It scores 75.6 / 1.00 vs assigned 84.4 / 1.00, the 0151
assignment hybrid 46.0 / 0.88, and factored BC 23.6 / 0.36; all six gates pass.
Assignment and movement stay scripted. This is the best learned result on the
task but not end-to-end control. See
[`experiments/0154-shared-slot`](../experiments/0154-shared-slot/summary.md).

## Combined pilot (0155)

Naively combining the assignment model and slot critic scores 64.8 / 0.68 vs
the slot critic 75.6 / 1.00 and the assignment hybrid 46.0 / 0.88. The slot
critic does not transfer from assigned-teacher to hybrid states. Not promoted;
a joint/co-trained actor-critic is the next pre-registration. See
[`experiments/0155-shared-combined-pilot`](../experiments/0155-shared-combined-pilot/summary.md).

## Co-trained combination (0156)

Training the slot critic on assignment-hybrid states scores 62.4 / 0.80 vs the
slot critic 75.6 / 1.00 and the 0155 combination 64.8 / 0.68. The assignment
model’s state distribution remains the weak link. Not promoted; combined-head
variants are closed. See
[`experiments/0156-shared-cotrain-pilot`](../experiments/0156-shared-cotrain-pilot/summary.md).

## Learned movement (0157)

A terrain-aware move classifier replaces BFS movement; assignment and slot
repair stay scripted. It scores 80.8 / 1.00 vs assigned 84.4 / 1.00, the 0154
slot critic 75.6 / 1.00, and the 0151 assignment hybrid 46.0 / 0.88. All six
gates pass; it is 3.6 below the assigned ceiling. This is the best learned
result but still a hybrid. See
[`experiments/0157-shared-movement`](../experiments/0157-shared-movement/summary.md).

## 40-seed stability (0158)

Fresh 40-seed block, 5 episodes each: assigned 90.9/1.00, learned movement
88.7/1.00 (97.6% of assigned), slot critic 87.25/1.00, greedy 81.75/1.00,
single 48.9/0.73, 3-slot ceiling 116.05, slot gap 25.15. All seven stability
gates pass. This supports a separate freeze review but does not freeze the task.
See
[`experiments/0158-shared-stability`](../experiments/0158-shared-stability/summary.md).

## Known pitfalls

- One repair slot is a strong constraint; two slots are a different task.
- The 600-tick budget is a design choice; do not tune it after a learned
  baseline.
- Phase 1 is full-observation; it does not test local views or communication.
- Factored BC is negative (0150); assignment (0151), slot (0154), and movement
  (0157) heads are positive separately, but no fully end-to-end policy exists.
- Task-layer crews are not canonical world state.
- Not part of the frozen ladder.

## Next

1. Re-run the scope review with the 40-seed block; decide between an end-to-end
   actor-critic, Phase 2 local views, or a Phase 1 freeze with expected-summary
   work.
2. Phase 2 local views/report channel is a separate scope decision.
3. A freeze decision requires a separate review.
4. Keep `factory-v0.6` frozen.

## Version

`factory.power.crew-shared-sequential.v1` / 0.1.0. Not a frozen benchmark.
