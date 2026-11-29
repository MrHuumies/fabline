# `factory-v0.13` freeze review

- **Status:** frozen as `factory-v0.13` (causal-root-cause tier; root-cause
  **standard**)
- **Version:** 0.13.0
- **Package release:** 0.14.0
- **Date:** 2026-11-29
- **Scope:** root-cause diagnosis on a seeded fault-propagation graph
- **Related:** [card](card.md), [spec](spec.md), experiment 0108, RFC 0035,
  ADR 0049
- **Predecessor:** `factory-v0.12` and earlier benchmarks remain immutable

## Decision summary

`factory-v0.13` freezes one **root-cause diagnosis** task:

- 10 nodes: 6 candidate roots, 4 leaf sensors;
- seeded DAG with four topology families; train 0/1, val 2, test 3;
- one hidden root; monotone forward propagation with seeded edge weights;
- noisy continuous leaf sensors;
- candidate-level root labels; top-1/top-3/MRR and calibration.

The formal block passes all six gates. Graph MLP scores **0.6625 top-1** and
**0.981 top-3** on the held-out random DAG, versus **0.294** for the best flat
model, **0.156** for the prior, and **0.319** for the scripted downstream
heuristic. ECE is **0.025**. Frozen as **standard**; H3/H4 are not lowered.

## Evidence

Formal runner, 2026-11-29:

```bash
.venv/bin/python -m fabline benchmark-v13 --out results/factory-v0.13
.venv/bin/python -m fabline benchmark-v13 --out results/factory-v0.13 \
  --check-expected benchmarks/factory-v0.13/expected/summary.json
```

The expected-summary check reports **0 mismatches**.

| Model | Test top-1 | Test top-3 | Test MRR | Test ECE |
|---|---:|---:|---:|---:|
| prior | 0.156 | 0.500 | 0.402 | — |
| downstream | 0.319 | 0.775 | 0.571 | — |
| flat_gbdt | 0.294 | 0.719 | 0.547 | 0.079 |
| flat_mlp | 0.275 | 0.700 | 0.521 | 0.033 |
| graph_gbdt | 0.619 | 0.956 | 0.778 | 0.094 |
| graph_mlp | **0.6625** | **0.981** | **0.817** | **0.025** |

Gates:

| Gate | Result |
|---|---|
| H1 task validity | pass, +0.163 |
| H2 graph gain | pass, +0.369 |
| H3 root-cause | pass, 0.6625 |
| H4 calibration | pass, 0.025 |
| H5 replay | pass |
| H6 frozen hash | pass |

## Why standard

The task is valid: the scripted downstream heuristic beats the prior by +0.163,
and the graph-feature model beats the flat model by +0.369 on the held-out
topology. The learned graph model clears the 0.60 top-1 gate and is calibrated.

The graph gain is the diagnostic: the same classifier class moves from 0.294
(flat) to 0.6625 (graph). The scripted heuristic is 0.319, so the gain is not
just a hand-coded distance rule.

## Calibration note

The pilot graph MLP was **0.781** on seeds 90000/92000/94000. The formal block
uses fresh seeds 95000/96000/97000/99000 and scores **0.6625**. The pilot was
optimistic; the formal result is the result. No post-hoc tuning was done.

## Freeze gates

- [x] Default world hash and v0.1–v0.12 assets unchanged.
- [x] H1–H6 pass.
- [x] Expected check 0 mismatches.
- [x] Runner/check documented.
- [x] Task card, spec, ADR, RFC, and experiment agree.
- [x] Public/private export matches.
- [ ] Tag-triggered `factory-v0.13` check exists and passes.

## Risks

- Root-cause diagnosis, not edge recovery; the graph and causal direction are
  observed.
- Hand-crafted graph features, not an end-to-end GNN.
- One held-out topology family; topology diversity is limited.
- The pilot-formal gap (0.781 → 0.6625) shows seed sensitivity.
- The task layer is not canonical world state.
- The benchmark version (0.13.0) and package release (0.14.0) differ.
