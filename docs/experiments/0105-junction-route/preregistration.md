# Experiment 0105 — Junction route control

- **Status:** preregistered
- **Date:** 2026-11-29
- **Type:** spatial control, route choice
- **Task candidate:** `factory.spatial.junction-route.v1`
- **Code:** `src/fabline/env/junction_route.py`,
  `src/fabline/harness/junction_route.py`,
  `src/fabline/worlds/factory/generator.py`
- **CLI:** `python -m fabline junction-route`
- **Benchmark:** none yet; `factory-v0.10` unchanged
- **Related:** RFC 0033 route-control second slice, ADR 0046

## Question

Can an agent route a shared ore stream between a short ingot branch and a
higher-value gear branch better than a fixed route or a clock/alternating rule?
The task uses the existing `ROTATE` action and a junction belt; no new entity
physics.

## Hypotheses

- A capacity-aware route policy beats the best fixed route by ≥10 task score.
- A rollout oracle improves over the best scripted policy (diagnostic).
- A tabular Q policy reaches the scripted gain and a 0.60 success rate. If not,
  the task is a challenge candidate; H3 is not lowered.

## Environment

- Fixed 16×12 junction layout:
  - miner → belt → junction belt;
  - branch A: belt → furnace → depot (ingots, score 2);
  - branch B: belt → furnace → belt → assembler → belt → depot (gears,
    score 10).
- Actions: route A or route B; the task layer applies the canonical `ROTATE`
  action to the junction. Both actions are legal.
- Task score: delivered ingots × 2 × branch-A price + delivered gears × 10 ×
  branch-B price. The world score is reported separately.
- Branch prices: seeded 50-tick blocks, high 3 / low 1. The agent sees the
  current prices; it does not see future blocks.
- Episode: 500 ticks, 10-tick decisions.
- Success: task score ≥700.
- Determinism: fixed layout; seeded price schedule; same seed plus actions
  replays the task score and observations. Default world hash unchanged.

## Models

| Model | Rule |
|---|---|
| route_a / route_b | fixed |
| alternate | toggle every decision |
| capacity_aware | route A when the gear furnace/assembler is near full, else B |
| demand_aware | follow the current price signal (pilot negative) |
| random | uniform route |
| rollout_oracle | true-state rollout with capacity continuation (scripted) |
| tabular_q | binned buffers, prices, route, clock; 300 episodes |

## Seeds

- Pilot: test 100–104; Q train 200–299.
- Formal: test 300–309; Q train 400–499; 300 episodes.
- Pilot and formal are disjoint.

## Gates

| Gate | Threshold |
|---|---|
| H1 scripted gain | best scripted ≥ best fixed +10 |
| H2 learned gap | tabular Q ≥ best fixed +10 |
| H3 learned success | Q success ≥0.60 at task score 700 |
| H4 replay | same seed/actions reproduce observations and score |
| H5 frozen hash | default fault-free hash unchanged |
| H6 cost | Q table/training episodes reported |

## Freeze rule

- All gates pass: standard route-control task.
- H1/H4/H5 pass but H2 or H3 fails: freeze as a **challenge**; do not lower H3.
- H1 fails: no freeze; the junction task is too shallow.
- No post-hoc tuning of prices, block length, success threshold, Q state, or
  training budget after the formal block.

## Analysis

- Report task score, success, ingots/gears, and CIs for every policy.
- Report the fixed/scripted/oracle gap and the learned gap.
- Report the demand-aware negative pilot honestly.
- Negative results go first.
