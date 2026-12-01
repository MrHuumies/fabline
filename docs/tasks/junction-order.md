# Task card — build-order-aware junction control

- **Task ID:** `factory.junction.order.v1`
- **Version:** 0.1.0
- **Status:** diagnostic; order-aware baseline positive (0133); no benchmark freeze
- **World:** `FactoryWorld` + `JunctionConfig(enabled=True)`
- **Owner:** FABLINE
- **Date:** 2026-12-01

## Phenomenon

The 0131 control env builds everything at tick 0, so build order does not affect
production. Here the world ticks **10 ticks after each build**, so an early
source-to-sink build produces sooner and a reverse order loses production time.
The agent must choose both the topology and the order.

## Contract

- Same fixed downstream, 13 build sites, 24 build actions + commit, 39-float
  observation, entity budget 16, max 12 builds.
- `build_interval = 10`: after each build, run 10 ticks; commit runs the rest of
  the 500-tick episode.
- Reward: delivered gears at tick 500.
- Deterministic; no stochastic seed.

## Baselines — 0133

| Policy | Reward | Blocked |
|---|---:|---:|
| split flow (source → sink) | **31** | 2975 |
| split interleave | **31** | 3275 |
| split reverse | 28 | 1975 |
| linear flow | 25 | 779 |
| merge flow | 23 | 2972 |
| random mean, 50 episodes | 9.04 | — |

Random max 29, 22/50 nonzero. Interval-0 parity: split 36, linear 26.

## Gates

| Gate | Threshold | 0133 |
|---|---|---|
| H1 default parity | interval-0 split 36, linear 26 | pass |
| H2 order effect | flow > reverse | pass, 31 > 28 |
| H3 flow vs random | flow > random mean | pass |
| H4 random ceiling gap | random max < flow | pass, 29 < 31 |
| H5 flow vs linear | flow > linear | pass, 31 > 25 |
| H6 determinism | same policy, same hash/reward | pass |
| H7 reported | policies and metrics reported | pass |

## Known pitfalls

- The order effect is modest: **3 gears** between flow and reverse. Do not
  overstate it.
- Random max 29 is close to flow 31; the task is more discriminative than 0131
  but still not a strong benchmark.
- The site scaffold is fixed; this is not arbitrary grid building.
- No learned policy has been evaluated.
- Build order changes blocked ticks as well as rewards; report both.
- No frozen split, seed, or expected summary.
- Do not tune `build_interval` or sites to enlarge the order effect.

## Next

1. Add a BC/search policy over the order-aware env, or close the line if the
   order effect is too small.
2. Keep the interval-0 parity check as a regression guard.
3. Pin `JunctionConfig` in replay manifests before any freeze.
4. Do not freeze a benchmark yet.

## Version

`factory.junction.order.v1` / 0.1.0. Not a frozen benchmark.
