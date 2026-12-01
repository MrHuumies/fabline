# Experiment 0132 — Junction control search efficiency audit

- **Status:** preregistered
- **Date:** 2026-12-01
- **Type:** world task / search baseline
- **Task:** `factory.junction.control.v1` (diagnostic; no frozen benchmark)
- **Code:** `src/fabline/harness/junction_search.py`
- **CLI:** `python -m fabline junction-search-audit`
- **Benchmark:** none; frozen ladder unchanged
- **Related:** RFC 0042, ADR 0056, experiments 0131

## Question

Does cross-entropy search over the 25-action build space find the 36-gear
split+merge ceiling more sample-efficiently than random search, and does it
produce a reliable 36-gear policy rather than one lucky sequence? If random
search already finds the ceiling quickly, the env is too shallow for a learned
policy.

## Method

- CEM: 12-step action sequences, 25 actions (24 builds + commit), mask-respecting
  sampling; population 64, 30 iterations, elite 8, smoothing 0.1, seed 0.
- Random search: the same sampler with a uniform distribution, up to 200
  episodes, seed 0.
- Evaluate each sequence by committing and running 500 ticks; reward = gears.
- Track best reward, first episode reaching 36, final population mean, and the
  fraction of the final population at 36.
- No model or gradient training; this is a search baseline.

## Pilot (design check)

- CEM best 36 at iteration 1 (~128 episodes); final population mean ~15, not
  reliably 36.
- Random search first 36 at episode 16 of 50; random mean 10.84.
- The pilot read: random is more sample-efficient at finding the ceiling; CEM
  finds a plan but not a reliable policy. The task is shallow for best-of-N.

## Gates

| Gate | Threshold |
|---|---|
| H1 search valid | CEM best reward = 36 with a valid sequence |
| H2 random finds ceiling | random first 36 within 200 episodes |
| H3 CEM sample efficiency | CEM episodes-to-36 < random first-36 episode |
| H4 CEM reliability | final population fraction at 36 ≥0.50 |
| H5 reported | budgets, first-hit episodes, reliability, and sequences reported |

`positive` means CEM beats random search and produces a reliable policy;
`audit_complete` means the search comparison was valid. Expected:
`positive = False`, `audit_complete = True`.

## Freeze rule

- H3/H4 fail: report a negative search boundary. Do not train BC/RL on a task
  where random already hits the ceiling; redesign difficulty or ask a different
  question.
- H1 fails: the search cannot find the known ceiling; fix the sampler.
- H2 fails: random does not hit 36; CEM may be meaningful; proceed carefully.
- H5 fails: invalid audit.

## Analysis

- Report CEM best/first-hit/final mean/reliability and random first-hit/mean.
- Report the best sequence and whether it is the scripted split assignment or a
  different valid split layout.
- Positive/negative results go first.
- This is a search audit, not a learned policy.

## Do not

- Tune the env to make CEM look sample-efficient.
- Train BC/RL and call it a result if random already finds the ceiling.
- Freeze a benchmark on this diagnostic env.
- Retune 0124–0131.
