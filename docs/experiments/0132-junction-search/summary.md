# Experiment 0132 — Junction control search efficiency audit

- **Status:** complete (negative search result; audit complete; no benchmark freeze)
- **Date:** 2026-12-01
- **Type:** world task / search baseline
- **Task:** `factory.junction.control.v1` (diagnostic; no frozen benchmark)
- **Code:** `src/fabline/harness/junction_search.py`
- **CLI:** `python -m fabline junction-search-audit`
- **Pre-registration:** [`preregistration.md`](preregistration.md)
- **Benchmark:** none; frozen ladder unchanged
- **Related:** RFC 0042, ADR 0056, experiments 0131

## Result in one paragraph

**Cross-entropy search is not a meaningful win on the current control task.**
CEM finds the 36-gear ceiling at episode **126**, while uniform random search
finds it at episode **81**. CEM's final population has **0/64** sequences at 36
(final mean 15.20), so it produces a plan but not a reliable policy. H3 (sample
efficiency) and H4 (reliability) fail; H1/H2/H5 pass, so the audit itself is
complete. The best sequence is a valid split layout with furnace positions
shifted from the scripted assignment. **Do not train BC/RL on this shallow
best-of-N task without a difficulty change.**

## Method

- 12-step masked action sequences over 25 actions (24 builds + commit).
- CEM: population 64, 30 iterations, elite 8, smoothing 0.1, seed 0.
- Random: uniform masked sampling, 200 episodes, seed 0.
- Each sequence: build, commit, run 500 ticks, reward = gears.
- Track best reward, first 36 episode, final population mean, final 36 fraction.

## Formal results

| Metric | CEM | Random |
|---|---:|---:|
| Best reward | 36 | 36 |
| First 36 episode | **126** | **81** |
| Mean | — | 11.07 |
| Final 36 fraction | **0.000** | — |
| Episodes evaluated | 1,920 | 200 |

CEM best sequence: splitter `(3,1)`, merger `(7,1)`, belts `(7,2)`, `(6,2)`,
furnace `(4,1)`, belt `(5,1)`, belt `(3,2)`, belt `(6,1)`, belt `(4,2)`, miner
`(1,1)`, furnace `(5,2)`, belt `(2,1)`. It reaches 36 but differs from the
scripted assignment.

## Gates

| Gate | Result |
|---|---|
| H1 search valid | **pass**, CEM best 36 |
| H2 random finds ceiling | **pass**, episode 81 |
| H3 CEM sample efficiency | **fail**, 126 > 81 |
| H4 CEM reliability | **fail**, 0/64 final sequences at 36 |
| H5 reported | pass |

`positive = false`; `audit_complete = true`.

## Interpretation

- **The task is easy for best-of-N.** Random search hits 36 within 81 episodes;
  CEM is not more sample-efficient.
- **CEM finds a plan, not a policy.** The final distribution has no 36-reward
  samples; the best sequence is a lucky/elite discovery, not a reliable
  generator.
- **The control env is too shallow for BC/RL as-is.** Training a policy to
  imitate one sequence or to maximize this reward would not answer a meaningful
  question.
- **A difficulty change is needed.** Options: tighter/ordered build constraints,
  partial observability, build cost/order effects, or a reliability objective
  that rewards the fraction of runs at 36 rather than the best sample. Do not
  tune the current env to make CEM win.
- **No freeze.** The search result closes the current shallow-control line for
  now.

## Next

1. Do not train BC/RL on the current 0131 env.
2. Redesign difficulty with a clear question (e.g., build-order constraints or
   partial observations) or close the macro junction-control line.
3. Keep 0131's env/baselines as the reference if the task is redesigned.
4. Pin `JunctionConfig` in replay manifests before any freeze.

## Artifacts

- Pre-registration: [`preregistration.md`](preregistration.md)
- Raw results: `results/junction-search/` (ignored)
