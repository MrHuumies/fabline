# Experiment 0170 — Offset-gap drone task

- **Status:** complete (positive spatial task audit; disclosed BC pilot
  saturates; no learned experiment promoted; no benchmark freeze)
- **Date:** 2026-12-04
- **Type:** world #2 / spatial navigation task audit
- **Task:** `world.drone.gap-waypoint.v1`
- **Code:** `src/fabline/harness/drone_gap.py`
- **CLI:** `python -m fabline drone-gap`
- **Pre-registration:** [`preregistration.md`](preregistration.md)
- **Benchmark:** none; world #2 is not frozen
- **Related:** RFC 0046, ADR 0067, ADR 0068, ADR 0069, experiments 0168–0169

## Result in one paragraph

**The offset-gap wall is a harder spatial task than the single block, and it
still separates sensing from target-only control.** Local potential reaches
**1.00 success / 10.3715 score / 425.6 steps with zero collisions**; target-only
PD reaches only **0.15 success / 1.6105** and collides on 0.85 of seeds. Hover
and random fail every seed. All six gates pass, including exact replay hash. A
disclosed BC pilot from the local teacher also saturates (BC 1.00 / 10.3715,
DAgger 1.00 / 10.3715), so it was **not promoted** as a separate method
experiment. No benchmark freeze.

## Method

- 1 drone; 100×100 plane; dt 0.05; max 2,500 steps.
- Vertical wall at x=50 built from overlapping circles; gap center 40, width 12.
- Seeded start: `x ~ U(35, 45)`, `y ~ U(10, 25)`; target fixed at (82, 50).
- Local observation: 12-feature global state + 16 normalized range rays,
  sensor range 20.0.
- Local potential: target attraction (`kp=0.1`, `kd=0.5`) + ray repulsion
  (`repulsion=1.0`).
- Baselines: hover, seeded random, target-only PD, local potential.
- Evaluation: seeds 110150–110169, one episode each.
- Replay: local actions on seed 110150 with the gap layout reproduce the final
  state hash.

## Pilot (disclosed)

- Task pilot: local 10.3715 / 1.00 / 425.6 / 0.00 collisions; PD 1.6105 / 0.15 /
  104.3 / 0.85 collisions.
- BC pilot: 100 teacher episodes + 2×50 DAgger gave BC 1.00 / 10.3715 / 435.8
  and DAgger 1.00 / 10.3715 / 423.6, matching teacher 1.00 / 10.3715 / 425.6.
  It is disclosed but not promoted because it adds no discrimination.
- The formal task block reuses the 20 standard seeds and is a deterministic task
  audit, not a generalization estimate.

## Formal results

| Policy | Score | Success | Collision | Steps | Final distance |
|---|---:|---:|---:|---:|---:|
| hover | 0.0000 | 0.00 | 0.00 | 2500.0 | 53.54 |
| random | 0.0052 | 0.00 | 0.85 | 1290.5 | 52.80 |
| PD (target-only) | 1.6105 | 0.15 | 0.85 | 104.3 | 37.91 |
| **local potential** | **10.3715** | **1.00** | **0.00** | **425.6** | **0.99** |

## Gates

| Gate | Threshold | Result |
|---|---|---|
| H1 local success | local ≥0.80 | **pass**, 1.00 |
| H2 blind gap | local ≥ PD +0.50 | **pass**, +0.85 |
| H3 blind not trivial | PD ≤0.20 | **pass**, 0.15 |
| H4 local collision | local ≤0.20 | **pass**, 0.00 |
| H5 replay/hash | exact | **pass** |
| H6 cost | seeds/steps/rays reported | **pass**, 20 seeds / 2,500 steps / 16 rays |

`positive = true`; no benchmark freeze.

## Interpretation

- **The offset gap is harder for target-only control than the single block.**
  PD succeeds on only 0.15 of seeds and collides on 0.85.
- **The local controller must find the opening and climb back to the target.**
  It succeeds on every seed with zero collisions.
- **The task is still saturated for imitation.** A disclosed BC pilot matches
  the teacher; DAgger adds no gain. The next challenge needs an observation
  limit, not another simple layout.
- **The layout is task-layer content.** Replay needs seed + actions + gap
  metadata; the canonical state carries the wall obstacles.
- **No benchmark freeze.** World #2 remains experimental.

## Next

1. Limited-data BC/DAgger is 0171: BC 0.60 → DAgger 1.00 with five teacher
   episodes.
2. An observation limit (delayed target/rays, sensor dropout, or range-only
   target bearing) remains the next challenge.
3. Do not promote the full-data BC pilot; do not tune the 0170 layout.
4. Do not freeze without a separate review.

## Artifacts

- Pre-registration: [`preregistration.md`](preregistration.md)
- Task card: [`../../tasks/drone-gap-waypoint.md`](../../tasks/drone-gap-waypoint.md)
- Raw results: `results/drone-gap/` (ignored)
