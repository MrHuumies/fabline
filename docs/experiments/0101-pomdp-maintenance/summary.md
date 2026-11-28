# Experiment 0101 — POMDP preventive maintenance

- **Status:** complete (mixed/negative on control gain; `factory-v0.8`
  challenge; frozen)
- **Date:** 2026-11-28
- **Type:** 0.8.0 stochastic faults/POMDP, control slice
- **Task:** `factory.fault.pomdp-maintenance.v1`
- **Code:** `src/fabline/env/pomdp_maintenance.py`,
  `src/fabline/harness/pomdp_maintenance.py`
- **CLI:** `python -m fabline pomdp-maintenance`
- **Pre-registration:** [`preregistration.md`](preregistration.md)
- **Benchmark:** `factory-v0.8` challenge task; `factory-v0.6` unchanged

## Result in one paragraph

**The POMDP task is valid but the belief filter does not beat clock
maintenance.** On 20 held-out seeds, the 400-particle filter over hidden wear
and latent wear rate scores **176.0 net / 0.60 success**, while periodic
maintenance every six decisions scores **176.8 / 0.95**. The H3 control-gain
gate (+10) fails by 0.8: the filter saves planned repairs (5.3 vs 8.0) but pays
for more emergency faults (0.45 vs 0.05). The true-wear oracle reaches
**193.5**, so there is +17.5 net of headroom. The learned tabular Q is far below
both at **131.0 / 0.15**. H1/H2/H4/H5/H6 pass; H3 fails. `factory-v0.8` freezes
the task as a **challenge**; H3 and H4 are not lowered.

## Setup

- 16×8 gear line, 500 ticks, 10-tick decisions; one target furnace.
- Hidden wear 0–100; per active tick wear increases by
  `Poisson(wear_rate)`, with `wear_rate` latent per episode in [0.5, 1.5].
- Fault hazard is zero below 60% wear, then
  `0.02 * (wear_ratio − 0.60) / 0.40` per tick.
- Actions: continue; inspect (cost 1, exact wear); repair (cost 5, 10-tick
  planned maintenance; illegal while faulted).
- Emergency repair takes 60 ticks and costs 40 net points on top of downtime.
- Observation: 4-frame noisy sensor window; no unconditional wear/faulted
  feature. Success: net score ≥180.
- Validation seeds 63,100–63,119 select the sensor threshold (0.50), period
  (6), and filter threshold (0.45); test seeds 64,000–64,019 are held out.
- Q trains on 63,200–63,499 for 300 episodes.

## Results

| Policy | Net | 95% CI | Raw | Success | Faults | Repairs |
|---|---:|---:|---:|---:|---:|---:|
| noop | 78.5 | [59.0, 97.3] | 184.5 | 0.00 | 2.65 | 0.0 |
| random | 62.8 | [46.3, 78.5] | 170.0 | 0.00 | 0.35 | 15.2 |
| sensor threshold | 134.0 | [105.5, 160.6] | 202.0 | 0.50 | 0.75 | 7.6 |
| periodic | **176.8** | [170.2, 180.0] | 218.5 | **0.95** | 0.05 | 8.0 |
| inspect threshold | 87.8 | [65.3, 109.7] | 189.5 | 0.00 | 2.05 | 2.4 |
| oracle wear | 193.5 | [184.6, 202.0] | 227.0 | 0.95 | 0.05 | 6.3 |
| particle filter | 176.0 | [160.7, 191.2] | 220.5 | 0.60 | 0.45 | 5.3 |
| tabular Q | 131.0 | [110.8, 150.3] | 201.5 | 0.15 | 0.90 | 6.0 |

Belief risk calibration (diagnostic): Brier 0.0090, ECE 0.0066, NLL 0.1026.

## Gates

| Gate | Result |
|---|---|
| H1 hidden view | pass |
| H2 seeded replay | pass |
| H3 control gain (+10) | **fail**, −0.8 |
| H4 success (≥0.60) | pass, 0.60 |
| H5 frozen hash | pass |
| H6 cost reported | pass |

## Interpretation

- **Periodic maintenance is a strong baseline.** With a near-linear wear
  process, maintaining every six decisions is almost fault-free (0.05 faults)
  and succeeds on 0.95 of seeds. The belief filter cannot recover the +10 gate
  by merely repairing at a lower wear threshold.
- **The belief filter is well calibrated but its actions are too late.** Its
  predicted risk has ECE 0.0066, yet it faults 0.45 times per episode. The
  remaining gap is an action-rule problem, not a state-estimation problem.
- **The learned Q is not competitive.** It uses inspections and repairs but
  still scores 131.0/0.15; the state bins and 300 episodes are insufficient.
- **The inspect action is open.** The inspect-threshold policy is poor because
  it delays repair; an inspection-aware belief policy that inspects only when
  the posterior straddles the threshold is a new method, not a tune of 0101.
- **The task remains valid.** The oracle beats the best comparator by +17.5
  net, H1/H2 pass, and the hidden view does not leak wear. The task is frozen as
  a challenge, not discarded.

## Freeze decision

`factory-v0.8` freezes the detection task as standard and this control task as
a challenge. H3 is not lowered. The expected-summary check passes with zero
mismatches. The spatial grammar (`factory-v0.7`) remains unfrozen and separate.

## Next

1. A new pre-registration for an inspection-aware belief/risk policy or a
   harder load-dependent wear/hazard regime; do not tune 0101.
2. Keep the fault tier's detection task unchanged.
3. Decide the spatial redesign separately; do not mix it into this task.

## Artifacts

- Task card: [`../../tasks/pomdp-maintenance.md`](../../tasks/pomdp-maintenance.md)
- Pre-registration: [`preregistration.md`](preregistration.md)
- Benchmark: [`../../../benchmarks/factory-v0.8/card.md`](../../../benchmarks/factory-v0.8/card.md)
- RFC 0033 / ADR 0044
- Raw results: `results/pomdp-maintenance/` and `results/factory-v0.8/`
  (ignored)
