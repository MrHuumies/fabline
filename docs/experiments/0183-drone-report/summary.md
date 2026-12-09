# Experiment 0183 — One-shot scout/follower report task

- **Status:** complete (positive communication task audit; no learned
  reporter/receiver; no benchmark freeze)
- **Date:** 2026-12-09
- **Type:** world #2 / communication task audit
- **Task:** `world.drone.scout-report.v1`
- **Code:** `src/fabline/harness/drone_report.py`
- **CLI:** `python -m fabline drone-report`
- **Pre-registration:** [`preregistration.md`](preregistration.md)
- **Benchmark:** none; world #2 is not frozen
- **Related:** RFC 0047, ADR 0075, RFC 0046, ADR 0074

## Result in one paragraph

**One deterministic report makes the shared-target task solvable; without it,
the blind follower never finds the target.** The scout/follower policy reaches
**1.00 success / 10.3700 score / 448.6 steps with exactly one report**; the same
follower without the report reaches **0.00 / 0.3073 / 2500.0**. Hover and random
fail every seed. All seven gates pass, including exact replay. This is a minimal
one-message, one-direction communication contract, not a general communication
model. No benchmark freeze.

## Method

- 2 drones; shared target `(82, 50)`; offset-gap wall; 16 rays each.
- Scout index 0 sees the target within 30; blind index 1 has no target sensor.
- Per-drone observation: 28 features (own 8 + 16 rays + role/report flags +
  report target offset).
- Report: one message, target position, sent on first scout visibility; no
  delay/noise.
- Scripted scout: single-drone sweep; scripted blind: gap search until report,
  then target attraction.
- Baselines: hover, random, scout without report, scout with report.
- Evaluation: seeds 110150–110169, one episode each.
- Replay: actions and report metadata reproduce the joint state hash.

## Formal results

| Policy | Score | Success | Collision | Steps | Final distance | Reports |
|---|---:|---:|---:|---:|---:|---:|
| hover | 0.0000 | 0.00 | 0.00 | 2500.0 | 53.23 | 0.0 |
| random | -0.1343 | 0.00 | 0.75 | 2141.0 | 72.23 | 0.0 |
| scout without report | 0.3073 | 0.00 | 0.00 | 2500.0 | 9.77 | 0.0 |
| **scout with report** | **10.3700** | **1.00** | **0.00** | **448.6** | **0.91** | **1.0** |

Targets hidden at reset: **20/20** episodes.

## Gates

| Gate | Threshold | Result |
|---|---|---|
| H1 report success | report ≥0.80 | **pass**, 1.00 |
| H2 report gap | report ≥ no-report +0.50 | **pass**, +1.00 |
| H3 no-report not trivial | no-report ≤0.20 | **pass**, 0.00 |
| H4 one report | exactly 1 per episode | **pass**, 1.00 |
| H5 targets hidden at reset | 100% | **pass**, 1.00 |
| H6 replay/hash | exact | **pass** |
| H7 cost | seeds/steps/rays/reports reported | **pass** |

`positive = true`; no benchmark freeze.

## Interpretation

- **The report is necessary at this layout.** The blind follower has no target
  sensor; without the message it never succeeds.
- **Communication is minimal.** One message, one direction, one target, no
  delay, noise, bandwidth, or packet loss.
- **No learned reporter or receiver.** The scout and follower are scripted and
  role-fixed.
- **The report is not canonical state.** It is reconstructed deterministically
  from scout visibility and the action replay.
- **No benchmark freeze.** World #2 remains experimental.

## Next

1. Learned receiver is 0184: BC/DAgger 1.00; saturated.
2. Learned reporter with cost or delayed/noisy channel next.
3. Multi-report or broadcast protocol only with a new RFC.

## Artifacts

- Pre-registration: [`preregistration.md`](preregistration.md)
- Task card: [`../../tasks/drone-scout-report.md`](../../tasks/drone-scout-report.md)
- Raw results: `results/drone-report/` (ignored)
