# Experiment 0189 — Fixed-window GRU noisy receiver

- **Status:** preregistered
- **Date:** 2026-12-11
- **Type:** world #2 / recurrent receiver on a noisy communication task
- **Task:** `world.drone.noisy-partial-report.v1`
- **Code:** `src/fabline/harness/drone_noisy_partial_report_gru_bc.py`
- **CLI:** `python -m fabline drone-noisy-partial-report-gru-bc`
- **Benchmark:** none; world #2 is not frozen
- **Related:** RFC 0047, ADR 0077, experiments 0188–0189

## Question

Does a fixed-window GRU receiver learn the three-line band search that the
feed-forward MLP failed to match? The history window should disambiguate the
approach, sweep-up, and sweep-down phases.

## Pilot (disclosed)

With 20 teacher episodes, 2 DAgger rounds ×20, window 12, hidden 64, 10 epochs,
batch 32, and pilot seeds 120150–120169:

| Policy | Success | Steps | Final distance |
|---|---:|---:|---:|
| teacher | 1.00 | ~1068 | 0.43 |
| GRU BC | 0.05 | 5732.6 | 21.37 |
| GRU DAgger round 0 | 1.00 | 1193.7 | 0.41 |
| GRU DAgger round 1 | 1.00 | 1597.2 | 0.42 |

The formal block reuses the standard seeds (110150–110169) and the same budget.
This is a deterministic task audit, not a generalization estimate.

## Method

- 2 drones; shared target `(82, 50)`; offset-gap wall; 16 rays each.
- Scout index 0 sees target within 30; blind index 1 receives noisy target x.
- Report noise: `uniform(-1.8, +1.8)` from `default_rng([seed, 7919])`.
- Receiver observation: 28 features (own 8 + 16 rays + role/report flags +
  reported x + noise bound / width).
- Teacher: scripted `NoisyBandBlindPolicy`; three x lines at
  `report_x ± 1.8`, `report_x`.
- Student: one-layer GRU over the last 12 observations, hidden 64, linear head
  to 2 actions; standardized observations and actions; 10 epochs, batch 32,
  Adam 1e-3.
- Training: 20 teacher episodes (seeds 31000–31019); 2 DAgger rounds ×20
  (seeds 32000–32019, 33000–33019).
- Evaluation: seeds 110150–110169, one episode each.
- Baselines: scripted teacher, GRU BC, GRU DAgger.
- Replay: actions + report metadata reproduce the joint state hash.

## Gates

| Gate | Threshold |
|---|---|
| H1 teacher success | teacher ≥0.80 |
| H2 BC not saturated | GRU BC ≤0.60 |
| H3 DAgger success | GRU DAgger ≥0.80 |
| H4 DAgger gain | DAgger ≥ BC +0.20 |
| H5 near teacher score | DAgger score ≥0.90 × teacher score |
| H6 one report | exactly 1 per episode |
| H7 replay/hash | exact |
| H8 cost | rows, parameters, and training seconds reported |

## Freeze rule

- All gates pass: fixed-window history resolves the noisy band search; no
  automatic benchmark freeze.
- H1 fails: task/teacher regression; stop.
- H2 fails: GRU BC already solves the task; a simpler baseline is enough.
- H3/H4 fail: history does not recover the task; report the negative result and
  do not tune on test.
- H5 fails: DAgger succeeds but is far from the teacher; report the mixed
  result.
- H6–H8 fail: reporting/determinism issue; fix before interpreting.
- Do not tune window, hidden, epochs, DAgger budget, noise bound, line spacing,
  seeds, or task on test.

## Do not

- Freeze a drone benchmark.
- Claim general communication-noise or recurrent-control results.
- Add a learned reporter, delay, or moving target here.
- Mix drone and factory scores.
