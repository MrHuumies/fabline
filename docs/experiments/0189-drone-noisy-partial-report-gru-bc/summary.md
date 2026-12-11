# Experiment 0189 — Fixed-window GRU noisy receiver

- **Status:** complete (positive recurrent receiver; all gates pass; no benchmark
  freeze)
- **Date:** 2026-12-11
- **Type:** world #2 / recurrent receiver on a noisy communication task
- **Task:** `world.drone.noisy-partial-report.v1`
- **Code:** `src/fabline/harness/drone_noisy_partial_report_gru_bc.py`
- **CLI:** `python -m fabline drone-noisy-partial-report-gru-bc`
- **Pre-registration:** [`preregistration.md`](preregistration.md)
- **Benchmark:** none; world #2 is not frozen
- **Related:** RFC 0047, ADR 0077, experiments 0188–0189

## Result in one paragraph

**A 12-step history window resolves the noisy band search.** GRU BC reaches
**0.20 success / 2.2526 / 5024.1 steps** (0.70 collision), and two DAgger rounds
recover **1.00 / 10.3735 / 1518.7 steps** with no collisions. The scripted band
teacher is **1.00 / 10.3734 / 1067.6**, so DAgger matches its score while taking
about 42% more steps. All eight gates pass, including the near-teacher score,
one-report, and replay checks. The feed-forward 0188 result remains the negative
baseline; history is the missing signal. No benchmark freeze.

## Method

- 2 drones; shared target `(82, 50)`; offset-gap wall; 16 rays each.
- Scout index 0 sees target within 30; blind index 1 receives noisy target x.
- Report noise: `uniform(-1.8, +1.8)` from `default_rng([seed, 7919])`.
- Receiver observation: 28 features (own 8 + 16 rays + role/report flags +
  reported x + noise bound / width).
- Teacher: scripted three-line band (`report_x ± 1.8`, `report_x`).
- Student: one-layer GRU over the last 12 observations, hidden 64, linear head
  to 2 actions; standardized observations/actions; 10 epochs, batch 32, Adam
  1e-3.
- Training: 20 teacher episodes (seeds 31000–31019); 2 DAgger rounds ×20
  (seeds 32000–32019, 33000–33019).
- Evaluation: seeds 110150–110169, one episode each.
- Replay: actions + report metadata reproduce the joint state hash.

## Formal results

| Policy | Score | Success | Collision | Steps | Final distance | Reports |
|---|---:|---:|---:|---:|---:|---:|
| teacher | 10.3734 | 1.00 | 0.00 | 1067.6 | 0.43 | 1.0 |
| receiver GRU BC | 2.2526 | 0.20 | 0.70 | 5024.1 | 17.51 | 1.0 |
| **receiver GRU DAgger** | **10.3735** | **1.00** | **0.00** | **1518.7** | **0.42** | **1.0** |

Rows: 21,870 teacher / 155,982 after two DAgger rounds. Training and evaluation:
1,118.5 s; BC training 30.0 s, final loss 0.02709, 18,178 parameters. Replay:
seed 110150, 1,978 actions, hash
`5883659fad195e13ff54bbbcff6c547a34116cef0f8971061175c530594fafc2`.

## Gates

| Gate | Threshold | Result |
|---|---|---|
| H1 teacher success | teacher ≥0.80 | **pass**, 1.00 |
| H2 BC not saturated | GRU BC ≤0.60 | **pass**, 0.20 |
| H3 DAgger success | DAgger ≥0.80 | **pass**, 1.00 |
| H4 DAgger gain | DAgger ≥ BC +0.20 | **pass**, +0.80 |
| H5 near teacher score | DAgger ≥0.90 × teacher | **pass**, 1.00× |
| H6 one report | exactly 1 per episode | **pass**, 1.0 |
| H7 replay/hash | exact | **pass** |
| H8 cost | rows/params/seconds reported | **pass** |

`positive = true`; no benchmark freeze.

## Interpretation

- **History resolves the phase ambiguity.** The 12-step window distinguishes
  approach, sweep-up, and sweep-down; the feed-forward MLP could not.
- **BC is weak in isolation.** GRU BC gets 0.20 success, below the feed-forward
  0188 BC (0.55), but DAgger closes the gap completely.
- **DAgger is essential.** It adds +0.80 success and removes all collisions.
- **The learned policy is slower than the teacher.** 1518.7 vs 1067.6 steps,
  but the score is effectively identical because the success bonus dominates.
- **This is one noise bound, one layout, one window.** Not a general recurrent
  communication result.
- **No benchmark freeze.**

## Next

1. Moving-target delay task is 0190: lead 1.00 vs naive 0.00 with a 30-step
   delay; target velocity is now canonical state.
2. Learned moving-target receiver or learned reporter with cost, under a new
   pre-registration.
3. A larger or different recurrent policy only with a new pre-registration.
4. Do not tune window, hidden, epochs, DAgger budget, noise bound, line spacing,
   seeds, or task on test.

## Artifacts

- Pre-registration: [`preregistration.md`](preregistration.md)
- Task card: [`../../tasks/drone-noisy-partial-report.md`](../../tasks/drone-noisy-partial-report.md)
- Raw results: `results/drone-noisy-partial-report-gru-bc/` (ignored)
