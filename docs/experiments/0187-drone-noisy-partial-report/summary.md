# Experiment 0187 — Noisy partial-coordinate report

- **Status:** complete (positive noisy-channel task audit; no learned receiver;
  no benchmark freeze)
- **Date:** 2026-12-11
- **Type:** world #2 / communication-noise task audit
- **Task:** `world.drone.noisy-partial-report.v1`
- **Code:** `src/fabline/harness/drone_noisy_partial_report.py`
- **CLI:** `python -m fabline drone-noisy-partial-report`
- **Pre-registration:** [`preregistration.md`](preregistration.md)
- **Benchmark:** none; world #2 is not frozen
- **Related:** RFC 0047, ADR 0076, ADR 0077, experiments 0185–0186

## Result in one paragraph

**Bounded x-noise breaks a single-line search, and a band search recovers it.**
With target-x reported under `uniform(-1.8, +1.8)` noise, the single-line
receiver drops to **0.65 success / 6.8549 / 3001.9 steps**. Searching three
x lines at `report_x - 1.8`, `report_x`, and `report_x + 1.8` recovers
**1.00 / 10.3734 / 1067.6 steps**, matching the exact-report band baseline
(**1.00 / 10.3734 / 1099.1**). No report fails (**0.00 / 0.3264 / 6000.0**),
and hover/random fail every seed. All nine gates pass after fixing a
single-line baseline bug; the band result is unchanged. This is one bounded
noise model on one axis and one layout, not a general communication-noise
result. No benchmark freeze.

## Method

- 2 drones; shared target `(82, 50)`; offset-gap wall; 16 rays each.
- Scout index 0 sees target within 30; blind index 1 has no target sensor.
- Report: target **x only**, one message, corrupted by
  `uniform(-1.8, +1.8)` from `default_rng([seed, 7919])`.
- Blind observation: 28 features = 0185's 27 + noise bound / width.
- Band receiver: lines at `report_x ± 1.8`, `report_x`; sweep y over `[0, 100]`
  in a boustrophedon. Spacing 1.8 < 2 × target radius, so the true x is within
  0.9 of a searched line.
- Baselines: exact report + band, noisy + band, noisy + single line, no report,
  hover, random.
- Evaluation: seeds 110150–110169, one episode each.
- Replay: actions + report metadata reproduce the joint state hash.

## Formal results

| Policy | Score | Success | Collision | Steps | Final distance | Reports |
|---|---:|---:|---:|---:|---:|---:|
| hover | 0.0000 | 0.00 | 0.00 | 6000.0 | 53.23 | 0 |
| random | 0.0148 | 0.00 | 0.95 | 3056.8 | 51.13 | 0 |
| exact report + band | 10.3734 | 1.00 | 0.00 | 1099.1 | 0.43 | 1 |
| **noisy + band** | **10.3734** | **1.00** | **0.00** | **1067.6** | **0.43** | **1** |
| noisy + single line | 6.8549 | 0.65 | 0.00 | 3001.9 | 3.04 | 1 |
| no report | 0.3264 | 0.00 | 0.00 | 6000.0 | 7.07 | 0 |

Targets hidden at reset: **20/20** episodes. Replay: seed 110150, 1,071
actions, hash
`265e468aff647a888d7d49250e120c031a087d11e3d29063ac1166aae7a8b915`.

## Gates

| Gate | Threshold | Result |
|---|---|---|
| H1 band success | noisy band ≥0.80 | **pass**, 1.00 |
| H2 report gap | band ≥ no-report +0.50 | **pass**, +1.00 |
| H3 no-report not trivial | no-report ≤0.20 | **pass**, 0.00 |
| H4 noise degrades single line | single ≤0.80 | **pass**, 0.65 |
| H5 band recovery | band ≥ single +0.20 | **pass**, +0.35 |
| H6 one report | exactly 1 per episode | **pass**, 1.0 |
| H7 targets hidden at reset | 100% | **pass**, 1.00 |
| H8 replay/hash | exact | **pass** |
| H9 cost | seeds/steps/rays/reports reported | **pass** |

`positive = true`; no benchmark freeze.

## Interpretation

- **Noise is meaningful at this bound.** A single line at the reported x is off
  by up to 1.8, outside the radius-1 target; success falls to 0.65.
- **Covering the noise bound recovers the task.** The band search is a
  deterministic scripted receiver; it does not know the realized noise, only the
  bound.
- **A pipeline bug was caught by the pre-registered gates.** The first formal
  attempt accidentally gave the single-line baseline an exact report. After the
  fix, no thresholds changed.
- **Delay is deferred.** The target is static, so a delayed exact x is still
  exact; delay needs a moving target or a different payload.
- **No learned receiver here.** The noisy task is a scripted task audit; a
  learned robust receiver is open.
- **No benchmark freeze.**

## Next

1. Learned noisy receiver is 0188: BC 0.55, DAgger 0.70 vs teacher 1.00;
   H3–H5 fail for the feed-forward model.
2. A fixed-window GRU receiver is 0189: BC 0.20 → DAgger 1.00, matching the
   teacher; all gates pass.
3. A moving-target delay task or a different delayed payload, under a new
   pre-registration.
4. Do not tune noise bound, line spacing, search gain, seeds, or task on test.

## Artifacts

- Pre-registration: [`preregistration.md`](preregistration.md)
- Task card: [`../../tasks/drone-noisy-partial-report.md`](../../tasks/drone-noisy-partial-report.md)
- Raw results: `results/drone-noisy-partial-report/` (ignored)
