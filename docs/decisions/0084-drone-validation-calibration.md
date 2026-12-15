# ADR 0084 — Scale validation and select full cutoffs for leak-free report precision

- **Status:** accepted; diagnostic validation-size + full-cutoff calibration;
  N=256 calibration stable and beats fixed threshold (0206); no benchmark
  freeze
- **Date:** 2026-12-15
- **Related:** RFC 0047, RFC 0048, ADR 0079–0083,
  [world card](../worlds/drone.md),
  [task card](../tasks/drone-noisy-report-precision.md), experiment 0206

## Context

0205 showed that 16-seed validation calibration is unstable and coarse-grid
threshold selection misses good cutoffs at high noise. Fixed threshold 0.20 is
over-cautious at low noise and loses to always-state at noise 10–12. The
question is whether a larger validation block and continuous cutoff selection
fix the instability.

## Decision

Add a diagnostic calibration sweep for `world.drone.noisy-report-precision.v1`
with the leak-free 3-feature view:

- fresh test seeds 120150–120169; validation pool 32000–32255 (nested prefixes
  16/64/256); training seeds 31000–31039 (40 episodes);
- noise bounds `0.0, 1.0, 2.0, 5.0, 7.0, 10.0, 12.0`;
- selection modes `grid` (six thresholds) and `full_cutoff` (midpoints between
  unique validation probabilities plus 0.0 and 1.0), maximizing validation
  mean net score with highest-threshold tie-break;
- cached per-seed evaluation: report-time feature plus deterministic outcomes
  under always-state and always-position; threshold decisions mix those cached
  outcomes because scout/target trajectories are independent of precision
  choice;
- no change to the canonical world, task contract, or 0203–0205 results.

## Consequences

- N=256 full-cutoff test nets: 8.4059, 8.1059, 8.1059, 7.9059, 7.9059, 7.9059,
  7.9059 across noise 0–12; never below fixed 0.20 at any noise.
- Fixed 0.20 nets: 8.2059, 8.1059, 8.1059, 7.9059, 7.9059, 7.5054, 7.1048;
  N=256 full-cutoff gains +0.40 at noise 10 and +0.80 at noise 12; average
  net 8.0345 vs 7.8342 (+0.20); noise 0 matches oracle 8.4059.
- Worst-noise net: N=256 7.9059 vs N=16 7.1048 (+0.80). N=64 still dips to
  7.5054 at noise 7; coarse-grid N=256 caps at 7.5054 at noise 12.
- Mid-noise calibration still sends 0.65–0.75 state reports (cost 2.3–2.5 vs
  oracle 2.0), leaving 0.30–0.50 net below oracle at noise 1–5.
- All twelve gates pass; replay exact; hidden at reset 20/20; 44.4 s.
- One start set, noise grid, model, and cost pair; not a general calibration
  law.
- No benchmark freeze.

## Alternatives

- **Keep the 16-seed grid calibration.** Rejected: unstable, loses 0.70 net
  at noise 1–2 in 0205 and drops to 7.1048 at noise 5 in 0206.
- **Use coarse grid only.** Rejected for this claim: caps at 7.5054 at noise
  12 while full cutoff reaches 7.9059.
- **Tune cutoffs on test.** Rejected: tuning on test violates the
  pre-registration.
- **Freeze a benchmark now.** Rejected: one task/start/noise setup, mid-noise
  cost gap remains, no expected-summary/runner surface.
