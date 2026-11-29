# Experiment 0106 — Nonlinear transition and sequence-value planning

- **Status:** complete (mixed/negative; not a benchmark freeze)
- **Date:** 2026-11-29
- **Type:** planning/world-model follow-up
- **Task:** `factory.planning.triage.v1` (debug/P3; not a frozen benchmark)
- **Code:** `src/fabline/harness/planning_nonlinear.py`
- **CLI:** `python -m fabline planning-nonlinear`
- **Pre-registration:** [`preregistration.md`](preregistration.md)
- **Benchmark:** none; `factory-v0.2` unchanged
- **Related:** experiments 0076, 0083, 0085, 0086

## Result in one paragraph

**Nonlinear models improve on the linear planner but do not solve the planning
gates.** The MLP transition model fits one-step transitions well (MSE 0.0135 vs
copy 0.0681, done 0.991), and its CEM planner reaches **296.0 / 0.40**, a +110
improvement over the linear CEM (186.0 / 0.20). The sequence-value model reaches
254.0 / 0.20 (Spearman 0.564). But true CEM and random shooting are **452.0 /
1.00**, so H3 misses by 156 and H4 misses 0.60. H1/H2/H5 pass. The nonlinear
line is closed at this budget; a different objective or architecture is a new
pre-registration.

## Setup

- Three-bridge triage planning task; 25-feature crew-replan state, phase
  one-hot, 20-way action one-hot.
- Formal seeds: train 56,000–56,007; eval 57,000–57,001; planning
  55,000–55,004 (fresh).
- MLP transition: 128×128, Adam, 500 iterations, seed 0; predicts state delta +
  done.
- MLP sequence value: 128×128 on initial state + 3-action sequence → final
  score.
- CEM: population 32, elites 8, 6 iterations; the same random stream per model
  condition.
- Pilot block 52,000/53,000/49,000 used only for debugging.

## Model metrics

| Metric | Value |
|---|---:|
| MLP one-step MSE | 0.0135 |
| Copy MSE | 0.0681 |
| One-step ratio | 0.198 |
| Done accuracy | 0.991 |
| Linear rollout MSE | 79,382.8 |
| MLP rollout MSE | 16,791.3 |
| Sequence MSE | 7,678.0 |
| Sequence Spearman | 0.564 |

## Planning results

| Policy | Mean score | 95% CI | Success |
|---|---:|---:|---:|
| scripted_greedy | 380.0 | — | 0.80 |
| scripted_aware | 338.0 | — | 0.60 |
| random_shooting_true | 452.0 | — | 1.00 |
| cem_true | 452.0 | — | 1.00 |
| cem_linear | 186.0 | — | 0.20 |
| cem_nn_transition | **296.0** | — | **0.40** |
| cem_nn_sequence | 254.0 | — | 0.20 |
| oracle | 452.0 | — | 1.00 |

## Gates

| Gate | Result |
|---|---|
| H1 nonlinear transition quality | **pass**, 0.198× copy |
| H2 nonlinear over linear | **pass**, +110 |
| H3 model planning | **fail**, 296 vs 452 |
| H4 success | **fail**, 0.40 |
| H5 frozen benchmark | pass |

## Interpretation

- **Nonlinearity helps, but compounding still wins.** The MLP improves one-step
  fit and CEM by +110 over linear, but rollout MSE is still 16.8k and the planner
  is 156 points below true CEM.
- **The sequence-value head ranks moderately but does not plan well.** Spearman
  0.564 and 254/0.20 are weaker than the transition model; direct score
  prediction is not enough at this budget.
- **The linear ceiling is broken, but the model-planning gate is not.** This is
  a mixed result: the nonlinear model is a better world model than ridge, but
  not a useful planner yet.
- **The line is closed at this budget.** A multi-step/rollout objective,
  uncertainty-aware planning, or a different state/action representation is a
  new pre-registration; do not tune the MLP, sequence head, or CEM.
- **The task is valid.** True CEM and oracle are 452/1.00; the failure is the
  learned model, not the task.

## Next

1. Do not tune 0106 or the closed linear family.
2. A new planning pre-registration would need a different training objective or
   model class; a larger MLP alone is not justified by this result.
3. The coverage review's remaining gaps are dynamic demand/order arrivals,
   root-cause/causal graph recovery, learned multi-agent, deep RL, and
   generative grammar.
4. Keep `factory-v0.2` and all frozen benchmarks unchanged.

## Artifacts

- Pre-registration: [`preregistration.md`](preregistration.md)
- Code: `src/fabline/harness/planning_nonlinear.py`
- Raw results: `results/planning-nonlinear/` (ignored)
