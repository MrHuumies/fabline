# Experiment 0131 — Free-form junction control baseline audit

- **Status:** preregistered
- **Date:** 2026-12-01
- **Type:** world task / build control baseline
- **Task:** `factory.junction.control.v1` (diagnostic; no frozen benchmark)
- **Code:** `src/fabline/env/junction_control.py`,
  `src/fabline/harness/junction_control_audit.py`
- **CLI:** `python -m fabline junction-control-audit`
- **Benchmark:** none; frozen ladder unchanged
- **Related:** RFC 0042, ADR 0056, experiments 0128–0130

## Question

Can a compact free-form build environment expose the 0128 split+merge ceiling
to scripted and random policies, with a clear gap for a learned policy? The env
has a fixed downstream, fixed build sites, a 16-entity budget, 12 build steps,
and a commit action.

## Environment

- Fixed downstream: input belt `(8,1)`, assembler `(9,1)`, depot `(10,1)`, rock
  corridor at `(8,0)`, `(8,2)`, `(9,0)`, `(9,2)`, `(10,0)`, `(10,2)`.
- 13 build sites with fixed directions and allowed types:
  - two miner-only ore sites;
  - belt/furnace/splitter sites;
  - belt/furnace/merger sites;
  - belt-only sites.
- 24 build actions + commit = 25 actions.
- Observation: one-hot occupancy per site (empty + allowed types) + step and
  entity-budget fractions; 39 floats.
- Action mask: legal builds only; commit always legal.
- 12 build steps; commit then run 500 ticks.
- Reward: delivered gears.

## Scripted assignments

| Policy | Builds | Expected reward |
|---|---:|---:|
| linear | 7 | 26 |
| merge_miners | 8 | 26 |
| split_merge | 12 | 36 |
| random valid | up to 12 | measured |

Random policy samples uniformly from the legal build mask for up to 12 builds,
then commits. 50 episodes, seed 0.

## Metrics

- Delivered gears (reward).
- Score, blocked ticks, builds used, final hash.
- Random mean/min/max and nonzero count.

## Pilot (design check)

| Policy | Reward | Blocked ticks | Builds |
|---|---:|---:|---:|
| linear | 26 | 695 | 7 |
| merge_miners | 26 | 3105 | 8 |
| split_merge | 36 | 3131 | 12 |
| random mean | 10.84 | — | — |

Random: 50 episodes, min 0, max 36, 21/50 nonzero.

## Gates

| Gate | Threshold |
|---|---|
| H1 env valid | observation 39, mask 25, all scripted builds accepted |
| H2 split ceiling | split_merge reward = 36 |
| H3 linear baseline | linear reward = 26 |
| H4 random gap | random mean < linear reward |
| H5 split wins | split_merge > linear and > merge_miners |
| H6 determinism | same scripted assignment twice gives the same hash/reward |
| H7 reported | policies, rewards, blocking, and build counts reported |

## Freeze rule

- All gates pass: report a positive **control environment baseline**. Do not
  freeze a benchmark; no learned policy has been evaluated.
- H2/H3 fail: the env does not reproduce the 0128 scripted ceiling; fix it.
- H4 fails: the random baseline is too strong; report and inspect the site
  scaffold.
- H5 fails: the env does not separate the scripted assignments.
- H6 fails: hidden nondeterminism; fix it.

## Analysis

- Compare split, linear, and merge-miners; the split ceiling must hold.
- Report random mean/min/max and nonzero rate as the gap for a learned policy.
- State clearly that this is an environment audit, not a learned method result.
- Positive/negative results go first.

## Do not

- Tune sites, budget, or ticks to make the split ceiling look better.
- Freeze a benchmark on the env audit.
- Train a policy inside this experiment; BC/search is the next slice.
- Retune 0124–0130.
