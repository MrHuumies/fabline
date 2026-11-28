# `factory-v0.8` freeze review

- **Status:** frozen as `factory-v0.8` (fault tier; detection standard, POMDP
  maintenance challenge)
- **Version:** 0.8.0
- **Package release:** 0.8.0
- **Date:** 2026-11-28
- **Scope:** 0.8.0 stochastic faults/POMDP
- **Related:** [card](card.md), [spec](spec.md), RFC 0033, ADR 0044,
  experiments 0100 and 0101
- **Predecessor:** `factory-v0.6` remains immutable; `factory-v0.7` is **not
  frozen** (0099 H2 failure) and is not part of this freeze

## Decision summary

`factory-v0.8` freezes two independent tasks on the opt-in stochastic-fault
surface:

- `stochastic-fault-detection` is **standard**: MLP balanced accuracy 0.823,
  ECE 0.012, hidden sensor view.
- `pomdp-maintenance` is a **challenge**: the particle filter succeeds on 0.60
  of test episodes but ties periodic maintenance instead of beating it by +10
  net. The learned Q is far below the scripted policies.

The fault tier does not change the default factory hash and does not freeze the
spatial grammar. The two tasks are reported separately; there is no combined
leaderboard score.

## Evidence

Combined runner, 2026-11-28:

```bash
.venv/bin/python -m fabline benchmark-v08 --out results/factory-v0.8
.venv/bin/python -m fabline benchmark-v08 --out results/factory-v0.8 \
  --check-expected benchmarks/factory-v0.8/expected/summary.json
```

The expected-summary check reports **0 mismatches**. Raw results are ignored
under `results/factory-v0.8/`.

### Detection (0100)

| Model | Balanced accuracy | ECE |
|---|---:|---:|
| majority | 0.50 | — |
| GBDT | 0.745 | 0.028 |
| MLP | **0.823** | **0.012** |

4,800 samples; 5.0% positive; 48 unique onset ticks. H1–H5 pass.

### POMDP maintenance (0101)

20 test seeds (64,000–64,019); net score success ≥180.

| Policy | Net | Raw | Success | Faults | Repairs |
|---|---:|---:|---:|---:|---:|
| noop | 78.5 | 184.5 | 0.00 | 2.65 | 0.0 |
| random | 62.8 | 170.0 | 0.00 | 0.35 | 15.2 |
| sensor threshold (0.50) | 134.0 | 202.0 | 0.50 | 0.75 | 7.6 |
| periodic (6) | **176.8** | 218.5 | **0.95** | 0.05 | 8.0 |
| inspect threshold | 87.8 | 189.5 | 0.00 | 2.05 | 2.4 |
| oracle wear (0.60) | 193.5 | 227.0 | 0.95 | 0.05 | 6.3 |
| particle filter (0.45) | 176.0 | 220.5 | 0.60 | 0.45 | 5.3 |
| tabular Q | 131.0 | 201.5 | 0.15 | 0.90 | 6.0 |

Gates:

| Gate | Result |
|---|---|
| H1 hidden view | pass |
| H2 seeded replay | pass |
| H3 control gain | **fail**, −0.8 |
| H4 success | pass, 0.60 |
| H5 frozen hash | pass |
| H6 cost reported | pass |

Oracle gap: **+17.5** net over the best candidate; diagnostic.

## Why challenge

The task is valid but the method result is a tie. The belief filter learns the
hidden wear well enough to succeed on 0.60 of episodes and its risk predictions
are calibrated (ECE 0.0066), but a clock policy that maintains every six
decisions is nearly fault-free and earns the same net score. The filter saves
planned-repair cost (5.3 vs 8.0 repairs) but pays it back in emergency faults
(0.45 vs 0.05) and their 40-point penalties.

This is a real negative result for belief-state control in this regime: a
near-linear wear process with cheap planned maintenance makes periodic
maintenance a strong baseline. The oracle gap (+17.5) shows headroom, but
closing it requires a better action rule (for example, inspect when the
posterior straddles the repair threshold) or a harder wear/hazard regime. That
is a new pre-registration. H3 and H4 are not lowered, and 0101 is not tuned.

## Freeze gates

- [x] Default world hash and v0.1–v0.6 assets unchanged.
- [x] Detection H1–H5 pass; task is standard.
- [x] POMDP H1/H2/H4/H5/H6 pass; H3 fails; challenge label recorded.
- [x] Expected summary checked in; no timing fields.
- [x] Expected-summary check: **0 mismatches**.
- [x] Runner and check command are documented.
- [x] Task cards, spec, ADR, and RFC agree on the two independent tasks.
- [x] Public/private export matches the frozen tree.
- [x] Tag-triggered `factory-v0.8` check exists and passes.

## Risks

- The POMDP result is a tie, not a belief-control win; do not present it as a
  solved POMDP.
- The particle filter is model-based with a known telemetry model; it is not a
  learned policy. The tabular Q is the learned diagnostic and is far below the
  gate.
- The 40-point emergency penalty is a task-level cost; raw production alone
  would rank the policies differently.
- The inspect action is implemented but not used well by the current baselines.
- One target, one fault at a time; correlated outages are out of scope.
- The spatial grammar remains unfrozen; its 0099 H2 failure is unchanged.
