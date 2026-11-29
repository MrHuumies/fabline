# ADR 0047 — `factory-v0.11` junction route control

- **Status:** accepted; `factory-v0.11` frozen as a spatial-control **challenge**
- **Date:** 2026-11-29
- **Related:** RFC 0033, ADR 0044, experiment 0105,
  [`factory-v0.11` card](../../benchmarks/factory-v0.11/card.md)
- **Predecessor:** `factory-v0.7`–`factory-v0.10` remain immutable

## Context

RFC 0033 lists route control as the second spatial slice. The current world has
fixed-direction belts and a canonical `ROTATE` action, but no splitter/merger
entity. A minimal route-control slice can reuse the existing physics: a junction
belt can point to one of two branches, and the agent chooses the route at each
decision.

Experiment 0105 implemented that slice:

- shared ore stream → junction → short ingot branch / higher-value gear branch;
- seeded branch-price schedule;
- actions route A/B via `ROTATE`;
- scripted capacity/alternate/oracle baselines and a tabular Q.

Formal result:

- best fixed route 528.0 / 0.00;
- capacity-aware 732.0 / 0.80, alternate 721.6 / 0.70, random 710.2 / 0.60;
- rollout oracle 752.6 / 0.80;
- tabular Q 641.6 / 0.20.

H1/H2/H4/H5/H6 pass; H3 fails. The task is scripted-easy and learned-hard.

## Decision

Freeze `factory-v0.11` with one **challenge** task,
`factory.spatial.junction-route.v1`:

- fixed 16×12 junction layout;
- two route actions via `ROTATE`;
- seeded branch-price schedule;
- task score with success ≥700;
- gates H1 scripted gain, H2 learned gap, H3 learned success, H4 replay, H5
  frozen hash, H6 cost;
- expected summary compares all deterministic policy metrics.

The benchmark version is 0.11.0; the package release is 0.12.0. H3 is not
lowered.

## Consequences

- Route control now has a public, minimal task without new entity physics.
- The task is a challenge: scripted and random baselines are strong; Q is weak.
- The demand-aware follow-price policy is negative; capacity is the strong rule.
- The fixed layout and two-action interface limit generality.
- `factory-v0.7`–`factory-v0.10` remain immutable.

## Alternatives

- **Wait for a true splitter/merger.** Larger scope; the minimal junction gives
  a valid challenge now.
- **Drop the task because Q fails.** Rejected: the scripted/oracle gap is large
  and the challenge label is honest.
- **Lower H3.** Rejected; do not lower the success gate.
- **Use only a demand-aware baseline.** Rejected: it is negative; capacity is
  the strong scripted rule.

## Follow-ups

- [ ] Larger/better Q or a relational policy on the junction task.
- [ ] True splitter/merger entity and random junction grammar.
- [ ] Route planning/OR baseline for the full splitter slice.
- [ ] Keep spatial, composition, and fault tiers independent.
