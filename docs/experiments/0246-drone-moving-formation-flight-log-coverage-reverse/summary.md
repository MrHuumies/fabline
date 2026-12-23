# Experiment 0246 — Reverse-weighted offline recovery-flight-log velocity coverage for moving formation

- **Status:** complete (**negative/mixed**: 8/10 gates pass; H5/H6 fail;
  reverse weighting unexpectedly drops recovery mean success to 0.6111 from
  0245 uniform-schedule 0.9000, with reverse variants 0.10/0.00 and
  fast/vertical variants 0.60; clean/matched clean remain 0.0000; no retuning;
  no benchmark freeze; frozen `drone-v0.1` untouched)
- **Date:** 2026-12-23
- **Type:** world #2 / reverse-weighted offline recovery-flight-log velocity coverage
- **Task:** `world.drone.moving-formation.v1`
- **Code:** `src/fabline/harness/drone_moving_formation_flight_log_coverage_reverse.py`
- **CLI:** `python -m fabline drone-moving-formation-flight-log-coverage-reverse`
- **Pre-registration:** [`preregistration.md`](preregistration.md)
- **Benchmark:** none; frozen `drone-v0.1` untouched
- **Related:** RFC 0048, RFC 0050, RFC 0046, ADR 0067, ADR 0116, ADR 0118,
  ADR 0124, ADR 0125, ADR 0126, ADR 0127, ADR 0128, ADR 0129, ADR 0130,
  experiments 0231–0245

## Result in one paragraph

**Reverse-weighting the 2× offline recovery-flight-log schedule does not fix
the reverse bottleneck and unexpectedly degrades most other variants compared
with the 0245 uniform schedule; H5/H6 fail.** On fresh seeds 790150–790169,
recovery-log BC (150 episodes, 19-entry schedule with `reverse_target` and
`extrap_reverse_fast` 3× each, 327,848 rows, zero online student queries)
reaches mean **0.6111** success (extrap 0.5750, held-out 0.5500), below 0245
uniform 0.9000 and far above clean/matched controls 0.0000 (+0.6111). Only
default, `extrap_very_slow`, and `heldout_slow_mid` reach **1.00 task/world /
0 collisions / 0 violations**; `extrap_fast`, `heldout_fast_extrap`, and
`extrap_vertical_high` / `heldout_vertical_extrap` drop to 0.60 (fast: 0.40
collisions / 0.40 formation violations / peak 37.76–49.89; vertical: 0.40
corridor violations with world 1.00); `extrap_reverse_fast` is **0.10** (0.90
collisions / 0.30 formation violations / peak 15.33); `heldout_reverse_extrap`
is **0.00** (1.00 collisions / 0.40 formation violations / peak 22.94).
Teacher is 1.00 / 0 / 0 all nine (min sep 9.98, peak 10.01); independent PD is
0.00 / collisions 1.00 all. Clean and row-matched clean BC are 0.0000 on all
nine. H1–H4, H7–H10 pass; **H5/H6 fail**; `positive = false`; no retuning;
replay exact (default seed 790150, 382 actions, hash
`0e496f9220452ef1fdbeaa1bc0e10c0ad0e9d2b6e91ade42bff4f8d90193d09d`); frozen
`drone-v0.1` untouched; no benchmark freeze.

## Pilot (disclosed)

Pilot validation seeds `780150–780169`; formal seeds `790150–790169` were not
inspected before pre-registration. Same task/variants/eval grid as 0244/0245;
17-feature local view, sensor range 60, shared 64×64 MLP max_iter 300,
training seed start 31000; zero online student queries; clean teacher labels;
executed teacher action plus seeded Gaussian noise cycling `{0,0.5,1.0,1.5}`.
Clean 150 episodes (224,492 rows) and matched clean 220 (329,264 rows) use the
uniform 15-variant schedule; recovery 150 episodes uses the 19-entry reverse-
weighted schedule (327,848 rows). Pilot 651.1 s:

| Variant | Velocity | Split | Teacher | Clean | Matched | Recovery | Coll | Viol | Min sep | Peak rad |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| default | (0.6,0) | base | 1.00 | 0.00 | 0.00 | 0.95 | 0.05 | 0.00 | 0.95 | 10.60 |
| extrap_very_slow | (0.15,0) | extrap_train | 1.00 | 0.00 | 0.00 | **1.00** | 0.00 | 0.00 | 9.14 | 10.47 |
| extrap_fast | (1.5,0) | extrap_train | 1.00 | 0.00 | 0.00 | 0.35 | 0.65 | 0.65 | 0.86 | 38.22 |
| extrap_vertical_high | (0,0.4) | extrap_train | 1.00 | 0.00 | 0.00 | 0.35 | 0.00 | 0.65 | 9.24 | 10.35 |
| extrap_reverse_fast | (-1.2,0) | extrap_train | 1.00 | 0.00 | 0.00 | 0.35 | 0.65 | 0.30 | 0.94 | 15.28 |
| heldout_slow_mid | (0.2,0) | heldout | 1.00 | 0.00 | 0.00 | **1.00** | 0.00 | 0.00 | 9.15 | 10.47 |
| heldout_fast_extrap | (1.6,0) | heldout | 1.00 | 0.00 | 0.00 | 0.35 | 0.65 | 0.65 | 0.85 | 50.20 |
| heldout_vertical_extrap | (0,0.45) | heldout | 1.00 | 0.00 | 0.00 | 0.35 | 0.00 | 0.65 | 9.17 | 10.38 |
| heldout_reverse_extrap | (-1.4,0) | heldout | 1.00 | 0.00 | 0.00 | 0.00 | 1.00 | 0.65 | 0.92 | 22.97 |

Pilot summary: clean 0.0000, matched 0.0000, recovery 0.5222 (extrap 0.5125,
heldout 0.4250); recovery-minus-clean and recovery-minus-matched +0.5222.
Reverse weighting unexpectedly degrades non-reverse variants vs 0245 uniform
(0.9000); pilot replay recovery BC default seed 780150: 381 actions, hash
`3c8c96793a9fb89cd3a06730c9c434d971322bc88357b1308bf6e2f9d6576495`.
Pilot H1–H4, H7–H10 pass; H5/H6 fail. Formal design/gates unchanged and formal
seeds fresh.

## Method

- Task `world.drone.moving-formation.v1` unchanged from 0231/0232; 15 training
  variants and 9 evaluation variants from 0240.
- Offline recovery log: clean teacher labels; executed teacher action plus
  seeded Gaussian noise at cycling levels `{0,0.5,1.0,1.5}` clipped to
  `[-1,1]`; zero online student queries.
- Conditions: clean 150-episode uniform log BC; row-matched clean 220-episode
  uniform log BC; recovery 150-episode log BC with 19-entry reverse-weighted
  schedule (13 non-reverse variants once, `reverse_target` and
  `extrap_reverse_fast` 3× each); shared 64×64 MLP max_iter 300, sensor range
  60.
- Evaluate independent PD, teacher, clean BC, row-matched clean BC, recovery BC
  on default + four extrap-train + four held-out velocities over fresh seeds
  790150–790169; replay recovery BC default seed 790150.
- Frozen `drone-v0.1` untouched; no benchmark freeze.

## Formal results (fresh seeds 790150–790169)

Rows: clean 224,492 / row-matched clean 329,264 / recovery 327,848; 20 seeds ×
9 variants; 626.5 s. Replay exact: recovery BC default seed 790150, 382
actions, hash
`0e496f9220452ef1fdbeaa1bc0e10c0ad0e9d2b6e91ade42bff4f8d90193d09d`.

| Variant | Split | Velocity | Teacher | Clean | Matched | Recovery | Coll | Viol | Min sep | Peak rad |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| default | base | (0.6,0) | 1.00 | 0.00 | 0.00 | **1.00** | 0.00 | 0.00 | 9.67 | 10.38 |
| extrap_very_slow | extrap_train | (0.15,0) | 1.00 | 0.00 | 0.00 | **1.00** | 0.00 | 0.00 | 9.29 | 10.63 |
| extrap_fast | extrap_train | (1.5,0) | 1.00 | 0.00 | 0.00 | 0.60 | 0.40 | 0.40 | 0.86 | 37.76 |
| extrap_vertical_high | extrap_train | (0,0.4) | 1.00 | 0.00 | 0.00 | 0.60 | 0.00 | 0.40 | 9.42 | 10.12 |
| extrap_reverse_fast | extrap_train | (-1.2,0) | 1.00 | 0.00 | 0.00 | 0.10 | 0.90 | 0.30 | 0.92 | 15.33 |
| heldout_slow_mid | heldout | (0.2,0) | 1.00 | 0.00 | 0.00 | **1.00** | 0.00 | 0.00 | 9.44 | 10.59 |
| heldout_fast_extrap | heldout | (1.6,0) | 1.00 | 0.00 | 0.00 | 0.60 | 0.40 | 0.40 | 0.88 | 49.89 |
| heldout_vertical_extrap | heldout | (0,0.45) | 1.00 | 0.00 | 0.00 | 0.60 | 0.00 | 0.40 | 9.34 | 10.14 |
| heldout_reverse_extrap | heldout | (-1.4,0) | 1.00 | 0.00 | 0.00 | 0.00 | 1.00 | 0.40 | 0.92 | 22.94 |

- Teacher 1.00 task/world / 0 collisions / 0 formation+corridor violations all
  nine; min sep 9.981, peak 10.012. Independent PD 0.00 / collisions 1.00 all
  (violations 0.25 default, 0.40 fast/heldout_fast, 0.00 otherwise).
- Recovery BC detail: default 1.00 (min sep 9.669, peak 10.383, 601.4 steps,
  score 10.2614); extrap_very_slow 1.00 (min 9.291, peak 10.625, 619.1 steps,
  score 10.2613); extrap_fast 0.60 / world 0.60 with 0.40 collisions / 0.40
  formation violations / min 0.862 / peak 37.762 / 829.6 steps / score 6.1679;
  extrap_vertical_high 0.60 task / 1.00 world with 0.40 corridor violations
  (0.00 formation) / min 9.424 / peak 10.116 / 646.3 steps; extrap_reverse_fast
  0.10 / world 0.10 with 0.90 collisions / 0.30 formation violations / min
  0.921 / peak 15.333 / 1108.1 steps / score 1.2048; heldout_slow_mid 1.00
  (min 9.436, peak 10.585, 612.1 steps); heldout_fast_extrap 0.60 with 0.40
  collisions / 0.40 formation violations / min 0.882 / peak 49.889 / 829.6
  steps / score 6.1484; heldout_vertical_extrap 0.60 task / 1.00 world with
  0.40 corridor violations / min 9.343 / peak 10.135 / 676.1 steps;
  heldout_reverse_extrap 0.00 with 1.00 collisions / 0.40 formation violations
  / min 0.917 / peak 22.940 / 1115.2 steps / score 0.1642.
- Clean BC 0.0000 and matched clean BC 0.0000 on all nine variants (collisions
  1.00 all; violations 1.00; peaks up to 74.522/54.559).
- Summary: recovery-minus-clean +0.6111, recovery-minus-matched +0.6111.

## Gates

| Gate | Threshold | Result |
|---|---|---|
| H1 teacher robust | every eval variant task/world ≥0.80, collisions ≤0.05, formation/corridor violations ≤0.05, min sep ≥4 | pass, 1.00 / 0 / 0 / 0 / 9.98 |
| H2 independent fails all | every eval variant task ≤0.20, collisions ≥0.80 | pass, 0.00 / 1.00 |
| H3 clean log BC weak | clean mean success over 9 ≤0.20 | pass, 0.0000 |
| H4 matched clean BC weak | row-matched clean mean over 9 ≤0.20 | pass, 0.0000 |
| H5 recovery all variants clean | every eval variant recovery task/world ≥0.80, collisions ≤0.05, formation/corridor violations ≤0.05 | fail: fast/heldout fast 0.60 with 0.40 collisions/0.40 formation, vertical 0.60 with 0.40 corridor, extrap_reverse_fast 0.10 with 0.90 collisions/0.30 formation, heldout_reverse 0.00 with 1.00 collisions/0.40 formation |
| H6 recovery safety and constraints | every eval variant collisions ≤0.05, min sep ≥4, formation/corridor violations ≤0.05 | fail: collisions up to 1.00, min sep 0.86, formation violations up to 0.40, corridor up to 0.40 |
| H7 recovery over clean | mean recovery ≥ mean clean +0.40 | pass, 0.6111 vs 0.0000 (+0.6111) |
| H8 recovery over matched clean | mean recovery ≥ mean matched +0.40 | pass, 0.6111 vs 0.0000 (+0.6111) |
| H9 replay/hash | exact (recovery BC default seed 790150) | pass |
| H10 cost | rows/episodes/variants/perturbation levels/seconds reported | pass |

`positive = false`; no gates lowered; no retuning; no benchmark freeze.

## Interpretation

- **Reverse weighting is a negative method result.** Oversampling the two
  reverse training variants 3× not only fails to fix reverse (0.10/0.00) but
  also degrades fast/vertical variants to 0.60 and reduces mean success to
  0.6111, well below 0245 uniform-schedule 0.9000.
- **Balanced variant exposure matters.** The uniform 15-variant schedule in
  0245 remains the best offline recovery coverage result; concentrating
  reverse episodes appears to reduce coverage of other variants and
  destabilizes the shared MLP.
- **Clean/matched controls still fail.** Both are 0.0000 across all nine
  variants with 1.00 collisions/violations; recovery logs remain necessary at
  these budgets.
- **Pilot vs formal.** Pilot recovery mean 0.5222 vs formal 0.6111; both worse
  than 0245 uniform; same failure pattern (fast/vertical 0.60, reverse
  0.10/0.00). Report negative/mixed without retuning.
- **Outside frozen benchmark.** `drone-v0.1` remains frozen/immutable; no
  benchmark freeze.

## Next

1. Report negative reverse-weighting result; do not retune 0246 or 0231–0245.
2. Reverse failure needs a different method (e.g., structured per-variant
   curricula or alternative offline algorithm) as a new pre-registration; do
   not keep adjusting weights on test.
3. Future benchmark version (`drone-v0.2`) only if tasks are promoted; do not
   modify frozen `drone-v0.1`.

## Artifacts

- Pre-registration: [`preregistration.md`](preregistration.md)
- Task card: [`../../tasks/drone-moving-formation.md`](../../tasks/drone-moving-formation.md)
- RFCs: [`../../rfcs/0048-drone-moving-targets.md`](../../rfcs/0048-drone-moving-targets.md),
  [`../../rfcs/0050-drone-collision.md`](../../rfcs/0050-drone-collision.md),
  [`../../rfcs/0046-drone-world.md`](../../rfcs/0046-drone-world.md)
- ADR: [`../../decisions/0130-drone-moving-formation-flight-log-coverage-reverse.md`](../../decisions/0130-drone-moving-formation-flight-log-coverage-reverse.md)
- Raw results: `results/drone-moving-formation-flight-log-coverage-reverse/` (ignored)
