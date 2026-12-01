# Experiment 0131 — Free-form junction control baseline audit

- **Status:** complete (control-env baseline positive; no benchmark freeze)
- **Date:** 2026-12-01
- **Type:** world task / build control baseline
- **Task:** `factory.junction.control.v1` (diagnostic; no frozen benchmark)
- **Code:** `src/fabline/env/junction_control.py`,
  `src/fabline/harness/junction_control_audit.py`
- **CLI:** `python -m fabline junction-control-audit`
- **Pre-registration:** [`preregistration.md`](preregistration.md)
- **Benchmark:** none; frozen ladder unchanged
- **Related:** RFC 0042, ADR 0056, experiments 0128–0130

## Result in one paragraph

**The free-form control environment reproduces the scripted ceiling and leaves a
large random gap.** The agent builds on a fixed 13-site scaffold, commits, and
the world runs 500 ticks. Scripted split+merge reaches **36 gears**, linear and
merge-miners each reach **26**, and a random valid policy over 50 episodes
averages **10.84** (min 0, max 36, 21/50 nonzero). All seven environment gates
pass. The random policy can hit the ceiling by chance, but the mean gap is
large; no learned policy has been evaluated. **No benchmark freeze.**

## Environment

- Fixed downstream: input belt `(8,1)`, assembler `(9,1)`, depot `(10,1)`, rock
  corridor at `(8,0)`, `(8,2)`, `(9,0)`, `(9,2)`, `(10,0)`, `(10,2)`.
- 13 build sites with fixed directions and allowed types.
- 24 build actions + commit = 25 actions.
- Observation: 39-float site occupancy + step/budget fractions.
- 12 build steps; commit; 500 ticks; reward = delivered gears.
- Entity budget 16, including the 3 fixed downstream entities.

## Formal results

| Policy | Builds | Reward | Blocked ticks |
|---|---:|---:|---:|
| linear | 7 | 26 | 695 |
| merge-miners | 8 | 26 | 3155 |
| split+merge | 12 | **36** | 3131 |
| random mean | up to 12 | 10.84 | — |

Random: 50 episodes, min 0, max 36, 21/50 nonzero. The random build order can
hit the split assignment by chance.

## Gates

| Gate | Result |
|---|---|
| H1 env valid | **pass**, observation 39, mask 25 |
| H2 split ceiling | **pass**, 36 |
| H3 linear baseline | **pass**, 26 |
| H4 random gap | **pass**, 10.84 < 26 |
| H5 split wins | **pass**, 36 > 26 / 26 |
| H6 determinism | **pass**, same hash/reward |
| H7 reported | pass |

## Interpretation

- **The env reproduces the 0128 ceiling.** Building all 12 split+merge sites and
  committing yields 36 gears, matching the pre-built audit.
- **The task is not trivial.** Random valid builds average 10.84 and often fail
  to connect a line; only 21/50 episodes produce any gears.
- **Build order affects blocking, not reward.** The merge-miners scripted order
  in the audit gives 3155 blocked ticks versus 3105 in the pilot, but the reward
  is still 26. The task card reports blocking as a secondary metric, not a gate.
- **No learned policy yet.** The 25-action space and 39-float observation are
  small enough for BC/search, but this experiment only validates the env and
  scripted/random baselines.
- **No freeze.** The site scaffold is fixed and the task is diagnostic.

## Next

1. Add a behavior-cloning or search policy over the 25 actions.
2. Keep the scripted split/linear/merge baselines and the random gap.
3. Report the random max/nonzero rate; do not cherry-pick the 36.
4. Pin `JunctionConfig` in replay manifests before any freeze.

## Artifacts

- Pre-registration: [`preregistration.md`](preregistration.md)
- Raw results: `results/junction-control/` (ignored)
