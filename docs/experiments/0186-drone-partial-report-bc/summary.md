# Experiment 0186 — Learned partial-coordinate receiver

- **Status:** complete (positive learned receiver; BC negative, DAgger positive;
  no benchmark freeze)
- **Date:** 2026-12-10
- **Type:** world #2 / learned receiver on a bandwidth-limited report task
- **Task:** `world.drone.partial-report.v1`
- **Code:** `src/fabline/harness/drone_partial_report_bc.py`
- **CLI:** `python -m fabline drone-partial-report-bc`
- **Pre-registration:** [`preregistration.md`](preregistration.md)
- **Benchmark:** none; world #2 is not frozen
- **Related:** RFC 0047, ADR 0076, experiments 0184–0185

## Result in one paragraph

**A feed-forward receiver cannot clone the scripted search, but DAgger learns
it.** With target-x only, BC scores **0.2713 / 0.00 / 2500 steps** and collides
on every seed. Two DAgger rounds recover **10.3730 / 1.00 / 1413.4 steps /
0.00 collisions**, matching the scripted teacher's score (**10.3730 / 1.00 /
1380.4**). All eight gates pass, including exact replay and one report per
episode. The learned policy uses the same 27-feature local observation and makes
the y-search decision in closed loop; it is not a scripted receiver. No
benchmark freeze.

## Method

- 2 drones; shared target `(82, 50)`; offset-gap wall; 16 rays each.
- Scout index 0 sees target within 30; blind index 1 receives target **x only**.
- Receiver observation: 27 features (own 8 + 16 rays + role/report flags +
  reported x).
- Teacher: `PartialBlindPolicy`; student: `StandardScaler` +
  `MLPRegressor(hidden=(64, 64), max_iter=300, random_state=0)`.
- Training: 20 teacher episodes (seeds 31000–31019); DAgger rounds use 20
  episodes each (seeds 32000–32019, 33000–33019).
- Evaluation: seeds 110150–110169, one episode each.
- Replay: actions + report metadata reproduce the joint state hash.

## Formal results

| Policy | Score | Success | Collision | Steps | Final distance | Reports |
|---|---:|---:|---:|---:|---:|---:|
| teacher | 10.3730 | 1.00 | 0.00 | 1380.4 | 0.49 | 1.0 |
| receiver BC | 0.2713 | 0.00 | 1.00 | 2500.0 | 14.86 | 1.0 |
| **receiver DAgger** | **10.3730** | **1.00** | **0.00** | **1413.4** | **0.49** | **1.0** |

Rows: 27,809 teacher / 108,437 after two DAgger rounds. Training and evaluation:
540.3 s. Replay: seed 110150, 1,379 actions, hash
`8215f34726bcf0081cc7ca0a2767216cb0931e76967fd80f7f78c5563320fc59`.

## Gates

| Gate | Threshold | Result |
|---|---|---|
| H1 teacher success | teacher ≥0.80 | **pass**, 1.00 |
| H2 BC not saturated | BC ≤0.50 | **pass**, 0.00 |
| H3 DAgger success | DAgger ≥0.80 | **pass**, 1.00 |
| H4 DAgger gain | DAgger ≥ BC +0.30 | **pass**, +1.00 |
| H5 near teacher score | DAgger ≥0.90 × teacher | **pass**, 1.00× |
| H6 one report | exactly 1 per episode | **pass**, 1.0 |
| H7 replay/hash | exact | **pass** |
| H8 cost | rows and seconds reported | **pass** |

`positive = true`; no benchmark freeze.

## Interpretation

- **The search phase is the hard part.** BC fails because a single frame does
  not disambiguate descending to the sweep start from climbing toward the
  target; the policy stalls or collides. DAgger supplies corrective labels at
  the student's own states and recovers the task.
- **The receiver uses only the reported x and local rays.** It does not see the
  target; the y-search is learned.
- **This is a small, deterministic task audit.** 20 teacher episodes and two
  DAgger rounds suffice at this layout; the result is not a scaling law.
- **No benchmark freeze.** The world still has no reporter, delay/noise,
  assignment, or collision mechanic.

## Next

1. Noisy partial report is 0187: bounded x-noise; band 1.00 vs single 0.65.
2. Learned noisy receiver is 0188: BC 0.55, DAgger 0.70 vs teacher 1.00;
   H3–H5 fail and the feed-forward line is closed at that budget.
3. Recurrent/history-aware noisy receiver, moving-target delay, or learned
   reporter with cost, under a new pre-registration.
4. Do not tune MLP size, DAgger rounds, seeds, report range, or task on test.

## Artifacts

- Pre-registration: [`preregistration.md`](preregistration.md)
- Task card: [`../../tasks/drone-partial-report.md`](../../tasks/drone-partial-report.md)
- Raw results: `results/drone-partial-report-bc/` (ignored)
