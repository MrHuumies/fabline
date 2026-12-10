# Experiment 0187 — Noisy partial-coordinate report

- **Status:** preregistered
- **Date:** 2026-12-10
- **Type:** world #2 / communication-noise task audit
- **Task:** `world.drone.noisy-partial-report.v1`
- **Code:** `src/fabline/harness/drone_noisy_partial_report.py`
- **CLI:** `python -m fabline drone-noisy-partial-report`
- **Benchmark:** none; world #2 is not frozen
- **Related:** RFC 0047, ADR 0076, ADR 0077, experiments 0185–0186

## Question

When the scout's target-x report is corrupted by bounded uniform noise, does a
single-line search fail, and does a band search that covers the noise bound
recover the task? This is the noisy communication contract; delay is deferred
because the target is static and a delayed exact x is still exact.

## Pilot (disclosed)

With noise bound 1.8, seeds 110150–110169, `max_steps=6000`:

| Policy | Success | Steps |
|---|---:|---:|
| exact report + band search | 1.00 | 1099.1 |
| noisy report + band search | 1.00 | 1131.6 |
| noisy report + single-line search | 0.45 | 3922.8 |
| no report | 0.00 | 6000.0 |

The formal block reuses the standard seeds and the same deterministic noise
draw; this is a task audit, not a generalization estimate.

## Method

- 2 drones; shared target `(82, 50)`; offset-gap wall; 16 rays each.
- Scout index 0 sees target within 30; blind index 1 has no target sensor.
- Report: target **x only**, one message, corrupted by
  `uniform(-1.8, +1.8)` drawn from `default_rng((seed, 7919))`.
- Blind observation: 28 features = 0185's 27 + noise bound / width.
- Scripted band receiver: visit x lines at `report_x - 1.8`, `report_x`,
  `report_x + 1.8`, sweeping y over `[0, 100]`; line spacing 1.8 < 2 × target
  radius, so the true x is within 0.9 of a searched line.
- Baselines: exact report + band, noisy + band, noisy + single line, no report.
- Evaluation: seeds 110150–110169, one episode each.
- Replay: actions + report metadata reproduce the joint state hash.

## Gates

| Gate | Threshold |
|---|---|
| H1 band success | noisy band ≥0.80 |
| H2 report gap | noisy band ≥ no-report +0.50 |
| H3 no-report not trivial | no-report ≤0.20 |
| H4 noise degrades single line | single-line ≤0.80 |
| H5 band recovery | band ≥ single-line +0.20 |
| H6 one report | exactly 1 per episode |
| H7 targets hidden at reset | 100% of episodes |
| H8 replay/hash | exact |
| H9 cost | seeds/steps/rays/reports reported |

## Freeze rule

- All gates pass: valid noisy-channel task audit; no automatic benchmark
  freeze.
- H1 fails: band search does not cover the noise; revise.
- H2/H3 fail: no-report baseline too strong; the report is not needed.
- H4 fails: noise is too small to matter; report the null result.
- H5 fails: band search does not recover; report the negative result.
- H6–H9 fail: channel/reporting/determinism issue; fix before interpreting.
- Do not tune noise bound, line count, search gain, target, starts, wall/gap,
  rays, or seeds on test.

## Post-run note

The first formal attempt had a pipeline bug: the single-line baseline received
an exact report because the `noisy` flag was tied to the band mode. H4/H5 failed;
no thresholds were changed. After fixing the flag, the formal block passes all
nine gates. The pilot used `default_rng(seed)`; the formal task uses
`default_rng([seed, 7919])`, so the formal single-line rate is 0.65 rather than
the pilot's 0.45. The band result is unchanged.

## Do not

- Freeze a drone benchmark.
- Claim general communication-noise or delay results.
- Add a learned receiver or reporter in this task audit.
- Add delay or moving targets here.
- Mix drone and factory scores.
