# Experiment 0245 — 2×-budget offline recovery-flight-log velocity coverage for moving formation

- **Status:** complete (**mixed**: 8/10 gates pass; H5 all-variant recovery and
  H6 recovery safety fail; doubling the recovery budget lifts mean success from
  0.5333 to **0.9000** and most variants to 1.00, but reverse-target variants
  remain 0.55/0.60 with collisions/formations/timeouts and held-out vertical
  has 0.05 corridor violations; no retuning; no benchmark freeze; frozen
  `drone-v0.1` untouched)
- **Date:** 2026-12-23
- **Type:** world #2 / offline recovery-flight-log velocity coverage budget scale
- **Task:** `world.drone.moving-formation.v1`
- **Code:** `src/fabline/harness/drone_moving_formation_flight_log_coverage_scale.py`
- **CLI:** `python -m fabline drone-moving-formation-flight-log-coverage-scale`
- **Pre-registration:** [`preregistration.md`](preregistration.md)
- **Benchmark:** none; frozen `drone-v0.1` untouched
- **Related:** RFC 0048, RFC 0050, RFC 0046, ADR 0067, ADR 0116, ADR 0118,
  ADR 0124, ADR 0125, ADR 0126, ADR 0127, ADR 0128, ADR 0129,
  experiments 0231–0244

## Result in one paragraph

**Doubling the offline recovery-flight-log budget lifts 9-variant mean success
from 0.5333 to 0.9000 and recovers most hard velocities, but H5/H6 still fail
because reverse-target variants and a 0.05 held-out-vertical corridor violation
remain.** On fresh seeds 770150–770169, recovery-log BC (150 episodes cycling
15 variants × perturbation levels `{0,0.5,1.0,1.5}`, 334,704 rows, zero online
student queries) reaches mean **0.9000** success (extrap-train 0.8875, held-out
0.8875), versus clean-log BC **0.0111** (+0.8889) and row-matched clean BC
**0.0000** (+0.9000). Default, `extrap_very_slow`, `extrap_fast`,
`extrap_vertical_high`, `heldout_slow_mid`, and `heldout_fast_extrap` are all
**1.00 task/world / 0 collisions / 0 violations**; `heldout_vertical_extrap`
is 0.95 task / 1.00 world with 0.05 corridor violations. `extrap_reverse_fast`
is 0.55 with 0.05 collisions / 0.05 formation violations / min sep 0.96 / peak
11.12; `heldout_reverse_extrap` is 0.60 with 0 collisions/violations but min
sep 1.09 / peak 10.97 and timeouts. Clean BC mean 0.0111 and matched clean
mean 0.0000 (collisions/violations ~0.75–1.00, peaks up to 73.86/56.35).
Teacher 1.00 / 0 / 0 all nine (min sep 10.26, peak 10.01); independent PD 0.00
/ collisions 1.00 all. H1–H4, H7–H10 pass; **H5 all-variant recovery and H6
recovery safety/constraints fail**; `positive = false`; no retuning; replay
exact (default seed 770150, 391 actions, hash
`336bfbc79c41f4f034f982bf867386dcf2fc76235e4234b8e2a64f7fb6fa2ca0`); frozen
`drone-v0.1` untouched; no benchmark freeze.

## Pilot (disclosed)

Pilot validation seeds `760150–760169`; formal seeds `770150–770169` were not
inspected before pre-registration. Task contract unchanged from 0231/0232; 15
training variants and 9 evaluation variants from 0240; 17-feature local view,
sensor range 60, shared 64×64 MLP max_iter 300, training seed start 31000.
Offline log collection has `student_queries=0`; labels are clean teacher
actions; executed actions add seeded Gaussian noise `N(0, level)` clipped to
`[-1,1]` cycling `{0,0.5,1.0,1.5}` (per-episode RNG `(seed, 0x0FF1)`).
Conditions: clean 150 episodes (224,492 rows), row-matched clean 220 episodes
(329,264 rows), recovery 150 episodes (334,704 rows). Pilot 571.9 s.

| Variant | Velocity | Split | Teacher | Clean | Matched | Recovery | Coll | Viol | Min sep | Peak rad |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| default | (0.6,0) | base | 1.00 | 0.00 | 0.00 | **1.00** | 0.00 | 0.00 | 9.94 | 9.99 |
| extrap_very_slow | (0.15,0) | extrap_train | 1.00 | 0.00 | 0.00 | **1.00** | 0.00 | 0.00 | 9.60 | 10.22 |
| extrap_fast | (1.5,0) | extrap_train | 1.00 | 0.00 | 0.00 | **1.00** | 0.00 | 0.00 | 9.85 | 9.72 |
| extrap_vertical_high | (0,0.4) | extrap_train | 1.00 | 0.00 | 0.00 | **1.00** | 0.00 | 0.00 | 9.90 | 10.53 |
| extrap_reverse_fast | (-1.2,0) | extrap_train | 1.00 | 0.00 | 0.00 | 0.30 | 0.00 | 0.00 | 1.06 | 10.55 |
| heldout_slow_mid | (0.2,0) | heldout | 1.00 | 0.00 | 0.00 | **1.00** | 0.00 | 0.00 | 9.91 | 10.15 |
| heldout_fast_extrap | (1.6,0) | heldout | 1.00 | 0.00 | 0.00 | **1.00** | 0.00 | 0.00 | 9.83 | 9.74 |
| heldout_vertical_extrap | (0,0.45) | heldout | 1.00 | 0.00 | 0.00 | 0.85 | 0.00 | 0.15 | 9.91 | 10.63 |
| heldout_reverse_extrap | (-1.4,0) | heldout | 1.00 | 0.00 | 0.00 | 0.30 | 0.00 | 0.00 | 1.08 | 10.97 |

Pilot summary: clean 0.0000, matched 0.0000, recovery 0.8278 (extrap 0.8250,
heldout 0.7875); recovery-minus-clean and recovery-minus-matched +0.8278.
Reverse variants are timeouts (world 0.30, no collisions/violations, min sep
~1.06); heldout vertical has 0.15 corridor violations. Pilot replay recovery
BC default seed 760150: 388 actions, hash
`1f4e926eb00a45961100026792030101de7a518052621b6af54d0fa779b1c4cb`.
Pilot H1–H4, H7–H10 pass; H5/H6 fail. Formal design/gates unchanged and formal
seeds fresh.

## Method

- Task `world.drone.moving-formation.v1` unchanged from 0231/0232; 15 training
  variants and 9 evaluation variants from 0240.
- Offline recovery log: clean teacher labels; executed teacher action plus
  deterministic seeded Gaussian noise at cycling levels `{0,0.5,1.0,1.5}`
  clipped to `[-1,1]`; zero online student queries.
- Conditions: clean 150-episode log BC; row-matched clean 220-episode log BC;
  recovery 150-episode log BC (2× 0244 budget); shared 64×64 MLP max_iter 300,
  sensor range 60.
- Evaluate independent PD, teacher, clean-log BC, row-matched clean BC, and
  recovery-log BC on default + four extrap-train + four held-out velocities
  over fresh seeds 770150–770169; replay recovery BC default seed 770150.
- Frozen `drone-v0.1` untouched; no benchmark freeze.

## Formal results (fresh seeds 770150–770169)

Rows: clean 224,492 / row-matched clean 329,264 / recovery 334,704; 20 seeds ×
9 variants; 492.8 s. Replay exact: recovery BC default seed 770150, 391
actions, hash
`336bfbc79c41f4f034f982bf867386dcf2fc76235e4234b8e2a64f7fb6fa2ca0`.

| Variant | Split | Velocity | Teacher | Clean | Matched | Recovery | Coll | Viol | Min sep | Peak rad |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| default | base | (0.6,0) | 1.00 | 0.00 | 0.00 | **1.00** | 0.00 | 0.00 | 9.99 | 10.22 |
| extrap_very_slow | extrap_train | (0.15,0) | 1.00 | 0.00 | 0.00 | **1.00** | 0.00 | 0.00 | 9.70 | 10.22 |
| extrap_fast | extrap_train | (1.5,0) | 1.00 | 0.05 | 0.00 | **1.00** | 0.00 | 0.00 | 9.91 | 9.94 |
| extrap_vertical_high | extrap_train | (0,0.4) | 1.00 | 0.00 | 0.00 | **1.00** | 0.00 | 0.00 | 10.04 | 10.43 |
| extrap_reverse_fast | extrap_train | (-1.2,0) | 1.00 | 0.00 | 0.00 | 0.55 | 0.05 | 0.05 | 0.96 | 11.12 |
| heldout_slow_mid | heldout | (0.2,0) | 1.00 | 0.00 | 0.00 | **1.00** | 0.00 | 0.00 | 9.95 | 10.23 |
| heldout_fast_extrap | heldout | (1.6,0) | 1.00 | 0.05 | 0.00 | **1.00** | 0.00 | 0.00 | 9.89 | 9.95 |
| heldout_vertical_extrap | heldout | (0,0.45) | 1.00 | 0.00 | 0.00 | 0.95 | 0.00 | 0.05 | 10.05 | 10.53 |
| heldout_reverse_extrap | heldout | (-1.4,0) | 1.00 | 0.00 | 0.00 | 0.60 | 0.00 | 0.00 | 1.09 | 10.97 |

- Teacher 1.00 / 0 / 0 all nine; min sep 10.264, peak 10.013. Independent PD
  0.00 / collisions 1.00 all (violations 0.25 default, 0.40 fast/heldout_fast,
  0.00 otherwise).
- Recovery BC detail: default 1.00 (min sep 9.989, peak 10.224, 420.6 steps,
  score 10.2628); extrap_very_slow 1.00 (min 9.699, peak 10.224, 568.1 steps);
  extrap_fast 1.00 (min 9.913, peak 9.942, 387.4 steps, score 10.2632);
  extrap_vertical_high 1.00 (min 10.041, peak 10.433, 462.9 steps);
  extrap_reverse_fast 0.55 / world 0.55 with 0.05 collisions / 0.05 formation
  violations / min sep 0.964 / peak 11.120 / 866.7 steps / score 5.7524;
  heldout_slow_mid 1.00 (min 9.946, peak 10.233, 526.8 steps); heldout_fast
  1.00 (min 9.895, peak 9.952, 386.3 steps, score 10.2632);
  heldout_vertical_extrap 0.95 task / 1.00 world with 0.05 corridor violations
  (0.00 formation) / min 10.048 / peak 10.528 / 496.6 steps; heldout_reverse
  0.60 / world 0.60 with 0 collisions/violations but min sep 1.089 / peak
  10.974 / 832.9 steps / score 6.2538 (timeouts).
- Clean BC mean 0.0111 (extrap_fast and heldout_fast 0.05 with 0.95
  collisions/formation; others 0.00 with 1.00 collisions/violations, peaks up
  to 73.863). Matched clean BC mean 0.0000 (0.75–1.00 violations across
  variants; peaks up to 56.346).
- Summary: recovery-minus-clean +0.8889, recovery-minus-matched +0.9000.

## Gates

| Gate | Threshold | Result |
|---|---|---|
| H1 teacher robust | every eval variant task/world ≥0.80, collisions ≤0.05, formation/corridor violations ≤0.05, min sep ≥4 | pass, 1.00 / 0 / 0 / 0 / 10.26 |
| H2 independent fails all | every eval variant task ≤0.20, collisions ≥0.80 | pass, 0.00 / 1.00 |
| H3 clean log BC weak | clean mean success over 9 ≤0.20 | pass, 0.0111 |
| H4 matched clean BC weak | row-matched clean mean over 9 ≤0.20 | pass, 0.0000 |
| H5 recovery all variants clean | every eval variant recovery task/world ≥0.80, collisions ≤0.05, formation/corridor violations ≤0.05 | fail: extrap_reverse_fast 0.55 with 0.05 collisions/0.05 formation; heldout_reverse_extrap 0.60; heldout_vertical_extrap 0.95 with 0.05 corridor |
| H6 recovery safety and constraints | every eval variant collisions ≤0.05, min sep ≥4, formation/corridor violations ≤0.05 | fail: reverse min sep 0.964/1.089; reverse collisions/formation 0.05; heldout_vertical corridor 0.05; (threshold equality otherwise) |
| H7 recovery over clean | mean recovery ≥ mean clean +0.40 | pass, 0.9000 vs 0.0111 (+0.8889) |
| H8 recovery over matched clean | mean recovery ≥ mean matched +0.40 | pass, 0.9000 vs 0.0000 (+0.9000) |
| H9 replay/hash | exact (recovery BC default seed 770150) | pass |
| H10 cost | rows/episodes/variants/perturbation levels/seconds reported | pass |

`positive = false`; no gates lowered; no retuning; no benchmark freeze.

## Interpretation

- **Scaling offline recovery logs improves coverage substantially but does not
  clear H5/H6.** Mean success rises from 0.5333 at 75 recovery episodes (0244)
  to 0.9000 at 150 episodes; six variants reach 1.00 and held-out vertical
  reaches 0.95 task / 1.00 world.
- **Reverse-target variants remain the bottleneck.** `extrap_reverse_fast` is
  0.55 with 0.05 collisions / 0.05 formation violations / min sep 0.964;
  `heldout_reverse_extrap` is 0.60 with 0.00 collisions/violations but min sep
  1.089 and timeouts. H5 requires every variant ≥0.80; H6 requires min sep ≥4.
- **Clean logs still fail even with 2× data.** Clean 150 BC is 0.0111 and
  matched clean 220 BC is 0.0000 with 0.75–1.00 violations; recovery-state
  coverage, not rows, drives the gain.
- **Pilot vs formal.** Pilot recovery mean 0.8278 vs formal 0.9000; both fail
  H5/H6 with reverse variants and a small held-out-vertical violation. Formal
  reverse improves (0.30→0.55/0.60) but remains below 0.80 and separation
  margin.
- **Outside frozen benchmark.** `drone-v0.1` remains frozen/immutable; no
  benchmark freeze.

## Next

1. Report mixed 2× recovery-scale result (H5/H6 fail); do not retune 0245 or
   0231–0244.
2. Reverse-target-specific recovery curriculum or alternative offline
   algorithms (e.g., variant-balanced sampling or stronger perturbations) is a
   new pre-registration on fresh seeds.
3. Future benchmark version (`drone-v0.2`) only if tasks are promoted; do not
   modify frozen `drone-v0.1`.

## Artifacts

- Pre-registration: [`preregistration.md`](preregistration.md)
- Task card: [`../../tasks/drone-moving-formation.md`](../../tasks/drone-moving-formation.md)
- RFCs: [`../../rfcs/0048-drone-moving-targets.md`](../../rfcs/0048-drone-moving-targets.md),
  [`../../rfcs/0050-drone-collision.md`](../../rfcs/0050-drone-collision.md),
  [`../../rfcs/0046-drone-world.md`](../../rfcs/0046-drone-world.md)
- ADR: [`../../decisions/0129-drone-moving-formation-flight-log-coverage-scale.md`](../../decisions/0129-drone-moving-formation-flight-log-coverage-scale.md)
- Raw results: `results/drone-moving-formation-flight-log-coverage-scale/` (ignored)
