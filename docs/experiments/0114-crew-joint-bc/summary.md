# Experiment 0114 — Centralized joint-action BC on sequential crews

- **Status:** complete (negative; joint-BC line closed at this budget)
- **Date:** 2026-11-30
- **Type:** multi-agent / imitation follow-up
- **Task:** `factory.power.crew-sequential.v1` (frozen `factory-v0.6` challenge)
- **Code:** `src/fabline/harness/crew_joint_bc.py`
- **CLI:** `python -m fabline crew-joint-bc`
- **Pre-registration:** [`preregistration.md`](preregistration.md)
- **Benchmark:** none; `factory-v0.6` remains unchanged
- **Related:** experiments 0093, 0094, 0095, 0096

## Result in one paragraph

**Centralized joint-action BC does not close the sequential-crew challenge.** On
the frozen test seeds, the scripted assigned policy scores **33.6 / 1.00** and
greedy **32.4 / 1.00**; random is **0.0 / 0.00**. The joint-action MLP scores
**0.0 / 0.04** after 15,000 teacher rows (300 episodes), 25 observed classes,
and 134 s of training. H2 (learned gap) and H3 (learned success) fail; H1
(teacher success) and H4 (cost) pass. The line is closed at this budget. A new
architecture, feature set, or training budget is a new pre-registration.

## Setup

- Task: two crews, five failed target wires, 500 ticks, 10-tick decisions,
  6-tick repairs, 36 joint actions, shared 28-feature observation.
- Teacher: deterministic `AssignedCrewPolicy`.
- Training: 300 teacher episodes from seeds 31000–31299, 15,000 rows.
- Model: MLP 128×128, 300 iterations, random_state 0; 25 observed classes.
- Evaluation: frozen seeds 110150–110154, 5 episodes each.

## Formal results

| Policy | Score | 95% CI | Success | Repairs |
|---|---:|---:|---:|---:|
| single_crew | 12.0 | [3.2, 29.6] | 0.28 | 3.48 |
| greedy | 32.4 | [20.6, 46.8] | 1.00 | 5.00 |
| assigned | **33.6** | [20.6, 49.4] | **1.00** | 5.00 |
| random | 0.0 | [0.0, 0.0] | 0.00 | 0.00 |
| joint_bc | **0.0** | [0.0, 0.0] | **0.04** | 2.04 |

## Gates

| Gate | Result |
|---|---|
| H1 teacher success | **pass**, 1.00 |
| H2 learned gap | **fail**, 0.0 vs random +10 |
| H3 learned success | **fail**, 0.04 < 0.60 |
| H4 cost reported | pass, 15,000 rows / 300 episodes / 134 s |

## Interpretation

- **The task is valid.** Scripted assignment completes all five repairs and
  scores 33.6; single-crew is 12.0; random is 0.
- **The learned policy collapses.** Joint BC repairs 2.04 targets on average
  but scores 0, and succeeds on 0.04 of episodes. It does not learn the
  movement/repair sequencing needed to finish the mission.
- **The pilot was optimistic.** The exploratory MLP pilot scored 4.0 / 0.40 on
  different seeds; the formal block is 0.0 / 0.04. Report the formal result.
- **No benchmark change.** `factory-v0.6` remains a challenge; H3/H4 are not
  lowered. The joint-BC line is closed at this budget.
- **The negative is informative.** A larger model or more imitation data is not
  automatically enough; the representation/teacher/credit assignment is the
  bottleneck. A new architecture or training objective is a new
  pre-registration.

## Next

1. Do not tune 0114, the teacher, features, model, or budget.
2. A multi-agent method with a different representation or credit assignment is
   a new pre-registration.
3. Keep `factory-v0.6` frozen and do not present the challenge as solved.
4. The broader open axes remain learned multi-agent policies, deep/offline RL at
   a larger budget, and generative grammar.

## Artifacts

- Pre-registration: [`preregistration.md`](preregistration.md)
- Code: `src/fabline/harness/crew_joint_bc.py`
- Raw results: `results/crew-joint-bc/` (ignored)
