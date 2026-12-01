# Task card — free-form junction control

- **Task ID:** `factory.junction.control.v1`
- **Version:** 0.1.0
- **Status:** diagnostic; env baseline positive (0131); search negative (0132); no benchmark freeze
- **World:** `FactoryWorld` + `JunctionConfig(enabled=True)`
- **Owner:** FABLINE
- **Date:** 2026-12-01

## Phenomenon

The downstream is fixed: one input belt, one assembler, one depot, and a rock
corridor that leaves one feed tile. The agent builds the upstream topology from
a fixed site scaffold, commits, and the world runs 500 ticks. The agent must
construct the split+merge line to saturate the one assembler.

## Contract

### Fixed downstream

Input belt `(8,1)`, assembler `(9,1)`, depot `(10,1)`, rock at `(8,0)`, `(8,2)`,
`(9,0)`, `(9,2)`, `(10,0)`, `(10,2)`.

### Build sites

13 fixed sites with fixed directions and allowed types:

- two miner-only ore sites at `(1,1)` and `(6,0)`;
- belt/furnace/splitter sites on the main row;
- belt/furnace/merger sites near the feed tile;
- belt-only branch sites on the second row.

### Actions

- 24 build actions = (site, allowed type);
- one `commit` action;
- action mask shape `(25,)`;
- at most 12 builds; entity budget 16 including the fixed downstream.

### Observation

A 39-float site-occupancy vector: one-hot empty/allowed type per site, plus
step fraction and entity-budget fraction.

### Episode and reward

- Build actions are instant; the world does not tick until commit.
- On commit, run 500 ticks and return delivered gears.
- Reward: gears (score is secondary).
- Deterministic; no seed or stochastic split.

## Baselines — 0131

| Policy | Builds | Reward | Blocked ticks |
|---|---:|---:|---:|
| linear | 7 | 26 | 695 |
| merge-miners | 8 | 26 | 3155 |
| split+merge | 12 | **36** | 3131 |
| random valid, 50 episodes | up to 12 | mean 10.84 | — |

Random min 0, max 36, 21/50 nonzero. The random policy can hit the ceiling by
chance, but the mean gap is large.

## Search audit — 0132

CEM and random search were compared over 25 actions and 12 build steps. Both
find the 36-gear ceiling, but random reaches it first (**episode 81 vs 126**),
and CEM's final population has **0/64** sequences at 36 (final mean 15.20). The
best CEM sequence is a valid split layout, but the task is easy for best-of-N
and the search distribution is not a reliable policy. Do not train BC/RL on the
current env without a difficulty change; close or redesign the line.

## Gates

| Gate | Threshold | 0131 |
|---|---|---|
| H1 env valid | observation 39, mask 25, builds accepted | pass |
| H2 split ceiling | reward 36 | pass |
| H3 linear baseline | reward 26 | pass |
| H4 random gap | random mean < linear | pass |
| H5 split wins | split > linear and merge-miners | pass |
| H6 determinism | same assignment, same hash/reward | pass |
| H7 reported | policies and metrics reported | pass |

## Known pitfalls

- Fixed site scaffold; this is not arbitrary grid building.
- Build order changes entity IDs and blocked ticks, though not the reward in the
  audited scripted policies.
- No learned policy has been evaluated; the random baseline is not a method.
- Random can hit 36 by chance (1/50); report the mean and nonzero rate, not only
  the max.
- The 0132 search audit shows random reaches 36 faster than CEM and CEM's final
  distribution has no 36-reward samples. The env is too shallow for BC/RL as-is.
- No frozen split, seed, or expected summary.
- Do not tune sites, budget, or ticks to make the split ceiling look better.

## Next

1. Add a behavior-cloning or search policy over the 25-action space.
2. Keep the scripted split/linear/merge baselines.
3. Pin `JunctionConfig` in replay manifests before any freeze.
4. Do not freeze a benchmark on this diagnostic env yet.

## Version

`factory.junction.control.v1` / 0.1.0. Not a frozen benchmark.
