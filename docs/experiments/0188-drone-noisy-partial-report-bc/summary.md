# Experiment 0188 — Learned noisy partial-coordinate receiver

- **Status:** complete (negative/mixed: DAgger improves BC but does not match the
  scripted band; no benchmark freeze)
- **Date:** 2026-12-11
- **Type:** world #2 / learned receiver on a noisy communication task
- **Task:** `world.drone.noisy-partial-report.v1`
- **Code:** `src/fabline/harness/drone_noisy_partial_report_bc.py`
- **CLI:** `python -m fabline drone-noisy-partial-report-bc`
- **Pre-registration:** [`preregistration.md`](preregistration.md)
- **Benchmark:** none; world #2 is not frozen
- **Related:** RFC 0047, ADR 0077, experiments 0186–0187

## Result in one paragraph

**A feed-forward receiver learns only part of the noisy band search.** BC reaches
**0.55 success / 5.8225 / 3306.5 steps** (0.45 collision), and three DAgger
rounds improve it to **0.70 / 7.3479 / 3980.8 steps** with no collisions. The
scripted band teacher remains at **1.00 / 10.3734 / 1067.6**. DAgger gains +0.15
success and +1.53 score, but misses H3 (≥0.80), H4 (+0.20 gain), and H5 (≥0.90
teacher score). The pilot's 0.80 DAgger success was optimistic; the formal block
is 0.70. The feed-forward line is closed at this budget; the GRU follow-up is
0189. No benchmark freeze.

## Method

- 2 drones; shared target `(82, 50)`; offset-gap wall; 16 rays each.
- Scout index 0 sees target within 30; blind index 1 receives noisy target x.
- Report noise: `uniform(-1.8, +1.8)` from `default_rng([seed, 7919])`.
- Receiver observation: 28 features (own 8 + 16 rays + role/report flags +
  reported x + noise bound / width).
- Teacher: scripted three-line band (`report_x ± 1.8`, `report_x`).
- Student: `StandardScaler` + `MLPRegressor(hidden=(64, 64), max_iter=300,
  random_state=0)`.
- Training: 20 teacher episodes (seeds 31000–31019); 3 DAgger rounds ×20
  (seeds 32000–32019, 33000–33019, 34000–34019).
- Evaluation: seeds 110150–110169, one episode each.
- Replay: actions + report metadata reproduce the joint state hash.

## Formal results

| Policy | Score | Success | Collision | Steps | Final distance | Reports |
|---|---:|---:|---:|---:|---:|---:|
| teacher | 10.3734 | 1.00 | 0.00 | 1067.6 | 0.43 | 1.0 |
| receiver BC | 5.8225 | 0.55 | 0.45 | 3306.5 | 7.63 | 1.0 |
| receiver DAgger | 7.3479 | 0.70 | 0.00 | 3980.8 | 4.03 | 1.0 |

Rows: 21,870 teacher / 282,460 after three DAgger rounds. Training and
evaluation: 1,685.3 s. Replay: seed 110150, 4,727 actions, hash
`a47dcdaaeea412173cc1fd6fd11f4aecb279bedeba34b65a1530800d6ba7f925`.

## Gates

| Gate | Threshold | Result |
|---|---|---|
| H1 teacher success | teacher ≥0.80 | **pass**, 1.00 |
| H2 BC not saturated | BC ≤0.60 | **pass**, 0.55 |
| H3 DAgger success | DAgger ≥0.80 | **fail**, 0.70 |
| H4 DAgger gain | DAgger ≥ BC +0.20 | **fail**, +0.15 |
| H5 near teacher score | DAgger ≥0.90 × teacher | **fail**, 0.71× |
| H6 one report | exactly 1 per episode | **pass**, 1.0 |
| H7 replay/hash | exact | **pass** |
| H8 cost | rows and seconds reported | **pass** |

`positive = false`; no benchmark freeze.

## Interpretation

- **BC is not trivial.** A feed-forward MLP gets 0.55 success, so the 28-feature
  observation carries useful search information.
- **DAgger helps, but not enough.** It removes collisions and adds +0.15
  success, but the policy is still slow (3,980.8 steps) and far from the teacher
  (0.71× score).
- **The three-line band has more phase structure than 0186.** A single-frame
  policy cannot reliably track which line and sweep direction it is on.
- **The pilot was optimistic.** Pilot DAgger was 0.80; the formal block is 0.70.
  Do not tune this budget on test.
- **The feed-forward line is closed at this budget.** A recurrent/graph policy,
  a different
  observation history, or a larger budget is a new pre-registration.
- **No benchmark freeze.**

## Next

1. A recurrent/history-aware noisy receiver is 0189: 12-step GRU BC 0.20 →
   DAgger 1.00, matching the teacher; all eight gates pass.
2. Moving-target delay task, under a new pre-registration and world change.
3. Learned reporter with cost.
4. Do not tune MLP size, DAgger rounds, noise bound, line spacing, seeds, or task
   on test.

## Artifacts

- Pre-registration: [`preregistration.md`](preregistration.md)
- Task card: [`../../tasks/drone-noisy-partial-report.md`](../../tasks/drone-noisy-partial-report.md)
- Raw results: `results/drone-noisy-partial-report-bc/` (ignored)
