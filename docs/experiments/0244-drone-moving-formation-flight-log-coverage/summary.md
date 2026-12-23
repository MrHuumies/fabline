# Experiment 0244 — Offline recovery-flight-log velocity coverage for moving formation

- **Status:** complete (**mixed**: 8/10 gates pass; H5 all-variant recovery and
  H6 recovery safety fail; recovery-log BC improves mean success from clean
  0.0222 / row-matched 0.0000 to 0.5333 and default to 0.95, but hard held-out
  variants remain unsafe with collisions/formation/corridor violations; no
  retuning; no benchmark freeze; frozen `drone-v0.1` untouched)
- **Date:** 2026-12-23
- **Type:** world #2 / offline recovery-flight-log velocity coverage + held-out transfer
- **Task:** `world.drone.moving-formation.v1`
- **Code:** `src/fabline/harness/drone_moving_formation_flight_log_coverage.py`
- **CLI:** `python -m fabline drone-moving-formation-flight-log-coverage`
- **Pre-registration:** [`preregistration.md`](preregistration.md)
- **Benchmark:** none; frozen `drone-v0.1` untouched
- **Related:** RFC 0048, RFC 0050, RFC 0046, ADR 0067, ADR 0116, ADR 0118,
  ADR 0124, ADR 0125, ADR 0126, ADR 0127, ADR 0128, experiments 0231–0243

## Result in one paragraph

**Offline recovery flight logs improve over clean logs across the 15-variant
velocity coverage set but do not achieve safe all-variant/held-out transfer at
the 75-episode budget; H5/H6 fail.** On fresh seeds 750150–750169,
recovery-log BC (75 episodes cycling 15 variants × perturbation levels
`{0,0.5,1.0,1.5}`, 167,012 rows, zero online student queries) reaches mean
**0.5333** success over the nine evaluated variants (extrap-train mean 0.6000,
held-out mean 0.3625), versus clean-log BC **0.0222** (+0.5111) and
row-matched clean BC **0.0000** (+0.5333). Default is 0.95 (0.05 collisions,
0.00 formation/corridor violations, min sep 0.96, peak 10.70);
`extrap_very_slow` 0.80/0.05 formation violations; `extrap_vertical_high`
0.80 task / 1.00 world with 0.20 formation violations; `heldout_slow_mid`
0.80/0.05 formation violations; `heldout_vertical_extrap` 0.45 task / 1.00
world with 0.25 formation / 0.50 corridor violations; `extrap_fast` 0.25
(0.75 collisions, 0.75 formation violations, peak 40.72);
`heldout_fast_extrap` 0.15 (0.85 collisions, 0.85 formation violations, peak
57.87); `extrap_reverse_fast` 0.55 (0.10 collisions, 0.30 formation
violations); `heldout_reverse_extrap` 0.05 (0.20 collisions, 0.50 formation
violations). Teacher is 1.00 / 0 / 0 on all nine variants; independent PD is
0.00 / collisions 1.00 all. H1–H4, H7–H10 pass; **H5 all-variant recovery and
H6 recovery safety/constraints fail**; `positive = false`; no retuning; replay
exact (default seed 750150, 759 actions, hash
`8c513ddb567361fdc2892f0c38d665c91f054f07377f5aed2fe5e1ab67011308`); frozen
`drone-v0.1` untouched; no benchmark freeze.

## Pilot (disclosed)

Pilot validation seeds `740150–740169`; formal seeds `750150–750169` were not
inspected before pre-registration. Task contract unchanged from 0231/0232; 15
training variants and 9 eval variants from 0240; 17-feature local view, sensor
range 60, shared 64×64 MLP max_iter 300, training seed start 31000. Offline
log collection has `student_queries=0`; labels are clean teacher actions;
executed actions add seeded Gaussian noise `N(0, level)` clipped to `[-1,1]`
cycling levels `{0,0.5,1.0,1.5}` (per-episode RNG `(seed, 0x0FF1)`). Conditions:
clean 75 episodes (112,264 rows), row-matched clean 110 episodes (164,656
rows), recovery 75 episodes (167,012 rows). Pilot 503.8 s.

| Variant | Velocity | Split | Teacher | Clean | Matched | Recovery | Coll | Viol | Min sep | Peak rad |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| default | (0.6,0) | base | 1.00 | 0.05 | 0.00 | 0.75 | 0.20 | 0.05 | 0.96 | 11.15 |
| extrap_very_slow | (0.15,0) | extrap_train | 1.00 | 0.00 | 0.00 | 0.75 | 0.00 | 0.10 | 9.48 | 11.72 |
| extrap_fast | (1.5,0) | extrap_train | 1.00 | 0.00 | 0.00 | 0.50 | 0.50 | 0.50 | 0.87 | 41.33 |
| extrap_vertical_high | (0,0.4) | extrap_train | 1.00 | 0.00 | 0.00 | 0.90 | 0.00 | 0.10 | 9.71 | 12.17 |
| extrap_reverse_fast | (-1.2,0) | extrap_train | 1.00 | 0.00 | 0.00 | 0.60 | 0.15 | 0.25 | 0.92 | 12.67 |
| heldout_slow_mid | (0.2,0) | heldout | 1.00 | 0.00 | 0.00 | 0.55 | 0.00 | 0.10 | 9.47 | 11.67 |
| heldout_fast_extrap | (1.6,0) | heldout | 1.00 | 0.00 | 0.00 | 0.50 | 0.50 | 0.50 | 0.89 | 51.09 |
| heldout_vertical_extrap | (0,0.45) | heldout | 1.00 | 0.00 | 0.00 | 0.40 | 0.00 | 0.60 | 9.73 | 12.22 |
| heldout_reverse_extrap | (-1.4,0) | heldout | 1.00 | 0.00 | 0.00 | 0.00 | 0.50 | 0.60 | 0.97 | 13.62 |

Pilot summary: clean mean 0.0056, matched 0.0000, recovery 0.5500 (extrap
0.6875, heldout 0.3625); recovery-minus-clean +0.5444, recovery-minus-matched
+0.5500. Pilot replay recovery BC default seed 740150: 401 actions, hash
`ab470065d4c2e85fde011ea8acb4b0affed03d21c62c52171cf876e534395c55`.
Pilot H1–H4, H7–H10 pass; H5/H6 fail. Formal design/gates unchanged and formal
seeds fresh.

## Method

- Task `world.drone.moving-formation.v1` unchanged from 0231/0232; 15 training
  variants and 9 evaluation variants from 0240.
- Offline recovery log: clean teacher labels; executed teacher action plus
  deterministic seeded Gaussian noise at cycling levels `{0,0.5,1.0,1.5}`
  clipped to `[-1,1]`; zero online student queries.
- Conditions: clean 75-episode log BC; row-matched clean 110-episode log BC;
  recovery 75-episode log BC; shared 64×64 MLP max_iter 300, sensor range 60.
- Evaluate independent PD, teacher, clean-log BC, row-matched clean BC, and
  recovery-log BC on default + four extrap-train + four held-out velocities over
  fresh seeds 750150–750169; replay recovery BC default seed 750150.
- Frozen `drone-v0.1` untouched; no benchmark freeze.

## Formal results (fresh seeds 750150–750169)

Rows: clean 112,264 / row-matched clean 164,656 / recovery 167,012; 20 seeds ×
9 variants; 532.3 s. Replay exact: recovery BC default seed 750150, 759
actions, hash
`8c513ddb567361fdc2892f0c38d665c91f054f07377f5aed2fe5e1ab67011308`.

| Variant | Split | Velocity | Teacher | Clean | Matched | Recovery | Coll | Viol | Min sep | Peak rad |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| default | base | (0.6,0) | 1.00 | 0.20 | 0.00 | 0.95 | 0.05 | 0.00 | 0.96 | 10.70 |
| extrap_very_slow | extrap_train | (0.15,0) | 1.00 | 0.00 | 0.00 | 0.80 | 0.00 | 0.05 | 9.47 | 11.04 |
| extrap_fast | extrap_train | (1.5,0) | 1.00 | 0.00 | 0.00 | 0.25 | 0.75 | 0.75 | 0.87 | 40.72 |
| extrap_vertical_high | extrap_train | (0,0.4) | 1.00 | 0.00 | 0.00 | 0.80 | 0.00 | 0.20 | 9.97 | 11.60 |
| extrap_reverse_fast | extrap_train | (-1.2,0) | 1.00 | 0.00 | 0.00 | 0.55 | 0.10 | 0.30 | 0.97 | 11.94 |
| heldout_slow_mid | heldout | (0.2,0) | 1.00 | 0.00 | 0.00 | 0.80 | 0.00 | 0.05 | 9.50 | 11.02 |
| heldout_fast_extrap | heldout | (1.6,0) | 1.00 | 0.00 | 0.00 | 0.15 | 0.85 | 0.85 | 0.88 | 57.87 |
| heldout_vertical_extrap | heldout | (0,0.45) | 1.00 | 0.00 | 0.00 | 0.45 | 0.00 | 0.55 | 9.91 | 11.64 |
| heldout_reverse_extrap | heldout | (-1.4,0) | 1.00 | 0.00 | 0.00 | 0.05 | 0.20 | 0.50 | 0.94 | 13.81 |

- Teacher 1.00 task/world / 0 collisions / 0 formation+corridor violations all
  nine; min sep 10.046, peak 9.66. Independent PD 0.00 / collisions 1.00 all
  (violations 0.55 default, 0.75 fast/heldout_fast, 0.00 otherwise).
- Recovery BC detail: default 0.95/0.95/world with 0.05 collisions, 0.00
  violations (min sep 0.963, peak 10.702, 742.5 steps, score 9.7605);
  extrap_very_slow 0.80 with 0.05 formation violations; extrap_vertical_high
  0.80 task / 1.00 world with 0.20 formation violations; extrap_reverse_fast
  0.55 with 0.10 collisions / 0.30 formation violations; heldout_slow_mid 0.80
  with 0.05 formation violations; heldout_fast_extrap 0.15 with 0.85 collisions
  / 0.85 formation violations / peak 57.874; heldout_vertical_extrap 0.45 task /
  1.00 world with 0.25 formation / 0.50 corridor violations; heldout_reverse
  0.05 with 0.20 collisions / 0.50 formation violations; extrap_fast 0.25 with
  0.75 collisions / 0.75 formation violations / peak 40.719.
- Clean BC: mean 0.0222 (default 0.20 with 0.80 collisions/0.80 violations;
  all other variants 0.00 with 1.00 collisions/violations except reverse
  formation/corridor 0.90/0.85). Matched clean BC: 0.00 on all nine (1.00
  collisions/violations all; peak up to 62.221).
- Summary: recovery-minus-clean +0.5111; recovery-minus-matched +0.5333.

## Gates

| Gate | Threshold | Result |
|---|---|---|
| H1 teacher robust | every eval variant task/world ≥0.80, collisions ≤0.05, formation/corridor violations ≤0.05, min sep ≥4 | pass, 1.00 / 0 / 0 / 0 / 10.05 |
| H2 independent fails all | every eval variant task ≤0.20, collisions ≥0.80 | pass, 0.00 / 1.00 |
| H3 clean log BC weak | clean mean success over 9 ≤0.20 | pass, 0.0222 |
| H4 matched clean BC weak | row-matched clean mean over 9 ≤0.20 | pass, 0.0000 |
| H5 recovery all variants clean | every eval variant recovery task/world ≥0.80, collisions ≤0.05, formation/corridor violations ≤0.05 | fail: extrap_fast 0.25/0.75 collisions, heldout_fast 0.15/0.85 collisions, heldout_vertical 0.45/0.25 formation+0.50 corridor, heldout_reverse 0.05/0.20 collisions+0.50 formation, reverse 0.55, vertical 0.80/0.20 formation, slow 0.80/0.05, default 0.05 collisions |
| H6 recovery safety and constraints | every eval variant collisions ≤0.05, min sep ≥4, formation/corridor violations ≤0.05 | fail: collisions up to 0.85, min sep 0.87, formation violations up to 0.85, corridor up to 0.50 |
| H7 recovery over clean | mean recovery ≥ mean clean +0.40 | pass, 0.5333 vs 0.0222 (+0.5111) |
| H8 recovery over matched clean | mean recovery ≥ mean matched +0.40 | pass, 0.5333 vs 0.0000 (+0.5333) |
| H9 replay/hash | exact (recovery BC default seed 750150) | pass |
| H10 cost | rows/episodes/variants/perturbation levels/seconds reported | pass |

`positive = false`; no gates lowered; no retuning; no benchmark freeze.

## Interpretation

- **Recovery logs help offline but do not solve broad velocity coverage at
  this budget.** Mean success rises from 0.0222 (clean) / 0.0000 (matched) to
  0.5333, and default reaches 0.95, but H5/H6 fail on fast/reverse/vertical
  hard cases.
- **Held-out velocities expose the gap.** Extrap-train mean is 0.6000 and
  held-out mean is 0.3625; `heldout_fast_extrap` is 0.15 with 0.85 collisions
  and peak 57.87, and `heldout_reverse_extrap` is 0.05 with 0.20 collisions /
  0.50 formation violations. Vertical high-speed variants violate formation
  (0.20–0.25) and corridor (0.50 at held-out vertical).
- **Clean logs are not viable.** Clean 75 BC is 0.0222 and row-matched 110 BC
  is 0.0000 with 1.00 collisions/violations across all nine; extra clean rows
  do not substitute for recovery coverage.
- **Offline recovery coverage budget is insufficient.** Same perturbation
  levels as 0243 but spread over 15 variants gives 75 recovery episodes
  (5/variant) vs 30 episodes on default; online coverage DAgger (0240) reaches
  1.00 with 75 teacher + 2×75 DAgger episodes. A larger/different offline
  recovery curriculum is a new pre-registration, not a retune.
- **Pilot vs formal.** Pilot recovery mean 0.5500 vs formal 0.5333; both fail
  H5/H6 with the same hard-variant safety pattern.
- **Outside frozen benchmark.** `drone-v0.1` remains frozen/immutable; no
  benchmark freeze.

## Next

1. Report mixed offline recovery velocity-coverage result (H5/H6 fail); do not
   retune 0244 or 0231–0243.
2. A broader offline recovery curriculum (more episodes, variant-specific
   perturbation scheduling, or alternative offline algorithms) is a new
   pre-registration on fresh seeds.
3. Future benchmark version (`drone-v0.2`) only if tasks are promoted; do not
   modify frozen `drone-v0.1`.

## Artifacts

- Pre-registration: [`preregistration.md`](preregistration.md)
- Task card: [`../../tasks/drone-moving-formation.md`](../../tasks/drone-moving-formation.md)
- RFCs: [`../../rfcs/0048-drone-moving-targets.md`](../../rfcs/0048-drone-moving-targets.md),
  [`../../rfcs/0050-drone-collision.md`](../../rfcs/0050-drone-collision.md),
  [`../../rfcs/0046-drone-world.md`](../../rfcs/0046-drone-world.md)
- ADR: [`../../decisions/0128-drone-moving-formation-flight-log-coverage.md`](../../decisions/0128-drone-moving-formation-flight-log-coverage.md)
- Raw results: `results/drone-moving-formation-flight-log-coverage/` (ignored)
