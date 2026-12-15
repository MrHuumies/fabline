# ADR 0083 — Sweep leak-free precision thresholds and audit validation calibration

- **Status:** accepted; diagnostic threshold sweep + validation-calibration
  audit; fixed-threshold tradeoff and mixed calibration confirmed (0205); no
  benchmark freeze
- **Date:** 2026-12-15
- **Related:** RFC 0047, RFC 0048, ADR 0079, ADR 0080, ADR 0081, ADR 0082,
  [world card](../worlds/drone.md),
  [task card](../tasks/drone-noisy-report-precision.md), experiment 0205

## Context

The 0204 leak-free 3-feature reporter uses fixed decision threshold 0.20. It
sends 0.65 state reports and scores net 8.1126 at noise 0 (oracle 8.4126) and
loses to always-state at noise 10 (7.1115 vs 7.4126). The question is whether a
single threshold can span the noise range or whether validation calibration can
select one.

## Decision

Add a diagnostic sweep for `world.drone.noisy-report-precision.v1` with the
leak-free 3-feature view (noisy target x/y + tick):

- noise bounds `0.0, 1.0, 2.0, 5.0, 7.0, 10.0, 12.0`;
- thresholds `0.05, 0.1, 0.2, 0.3, 0.5, 0.7`;
- train one cost-aware MLP reporter per noise on 40 teacher episodes
  (seeds 31000–31039);
- evaluate every threshold on test seeds 110150–110169 and validation seeds
  32000–32015;
- calibration selects the validation-best threshold, breaking ties to the
  highest threshold;
- no change to the canonical world, task contract, or 0203/0204 records.

## Consequences

- No single threshold works across noise: at noise 0, t=0.3 matches oracle
  8.4126 / success 1.00 while t=0.05 is 7.9126; at noise 12, t=0.05 is 7.5121
  / success 0.95 while t=0.3 is 7.0112 / 0.85.
- Fixed threshold 0.20 is over-cautious at noise 0 (cost 2.30 vs 2.00) and
  loses to always-state at noise 10 (7.1115 < 7.4126).
- Validation calibration on 16 seeds is mixed: helps at noise 0 and noise
  10–12 (+0.40/+0.60 over fixed 0.20), but loses 0.70 net at noise 1–2 and
  falls to 6.8111 at noise 5.
- All twelve gates pass; replay exact; hidden at reset 20/20; 89.5 s.
- Threshold selection is not a robust method at this validation size; a larger
  validation block, probability calibration, or noise-conditioned policy is
  required.
- One start set, threshold grid, validation split, speed, delay, and cost pair;
  not a general sensing-noise law.
- No benchmark freeze.

## Alternatives

- **Fix one threshold (0.3 or 0.05).** Rejected: each fails at the opposite
  end of the noise sweep.
- **Select thresholds on test.** Rejected: tuning on test violates the
  pre-registration.
- **Freeze a benchmark now.** Rejected: calibration is mixed and the task has
  no expected-summary/runner surface.
