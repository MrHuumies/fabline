# Benchmarks

Frozen benchmark releases live here as versioned specs and expected results.
**Current factory benchmark:** [`factory-v0.19`](factory-v0.19/card.md)
(hidden-node identity, standard).
**Current frozen drone benchmarks:** [`drone-v0.1`](drone-v0.1/card.md)
(world #2; frozen 2026-12-16; tag `drone-v0.1`) and
[`drone-v0.2`](drone-v0.2/card.md) (world #2; frozen 2026-12-25; tag
`drone-v0.2`; three four-drone formation/corridor tasks); separate, never mixed
with the factory ladder.

## Drone benchmark (frozen)

[`drone-v0.1`](drone-v0.1/card.md) is the first **frozen** drone benchmark:
four tasks (gap-waypoint, random-search, noisy-partial-report, collision-swap),
fresh episode-seed splits, compact feedforward reference baselines, runner
`benchmark-drone-v01`, immutable expected summary, and freeze review. Initial
draft runs on retired test seeds `311000–311009` failed the old method-specific
gate H6; ADR 0102 replaced learned-baseline gates with task-validity/scripted/
trivial reference gates and pinned fresh test seeds `312000–312009`. The final
frozen test block passes all nine task-validity gates and all four replay
checks; ADR 0103 records owner approval and freeze (tag `drone-v0.1`). Learned
baselines remain reported reference results. Drone scores never mix with the
factory ladder.

[`drone-v0.2`](drone-v0.2/card.md) is the second **frozen** drone benchmark:
a three-task four-drone multi-agent/formation suite (corridor-swap,
formation-convoy, moving-formation) approved in RFC 0054 / pre-registered in
ADR 0133 and frozen on 2026-12-25 (ADR 0134; tag `drone-v0.2`). Its formal
fresh test block on seeds `328000–328009` passes all nine reference gates and
all three exact replays; expected summary is immutable and changes require a
new benchmark version.

## Rules

- A frozen benchmark is immutable. Changes require a new version.
- Every benchmark pins world, observation, task, dataset, and baseline versions.
- Every task has a card.
- Every result records seeds, compute budget, config hash, and git commit.
- Retired benchmarks stay for provenance.
- The expected summary is the authoritative result; cards explain scope and
  caveats.

## Ladder

| Benchmark | Tier | Status | Headline |
|---|---|---|---|
| [`factory-v0.1`](factory-v0.1/card.md) | core | frozen | first shared benchmark |
| [`factory-v0.2`](factory-v0.2/spec.md) | core + planning | frozen | 10 headline tasks |
| [`factory-v0.3`](factory-v0.3/spec.md) | demand | frozen | v0.2 + order control/planning |
| [`factory-v0.4`](factory-v0.4/spec.md) | coverage | frozen | eight-task coverage tier |
| [`factory-v0.5`](factory-v0.5/spec.md) | assembly | frozen | assembly control/planning/BOM/intervention |
| [`factory-v0.6`](factory-v0.6/spec.md) | multi-agent | frozen challenge | sequential two-crew repair |
| [`factory-v0.7`](factory-v0.7/spec.md) | spatial | frozen | path-shift standard; merge-topology challenge |
| [`factory-v0.8`](factory-v0.8/spec.md) | fault | frozen | detection standard; POMDP challenge |
| [`factory-v0.9`](factory-v0.9/spec.md) | composition | frozen | queue-aware merge composition standard |
| [`factory-v0.10`](factory-v0.10/spec.md) | composition | frozen | generic merge family standard |
| [`factory-v0.11`](factory-v0.11/spec.md) | spatial control | frozen challenge | junction route control |
| [`factory-v0.12`](factory-v0.12/spec.md) | demand | frozen | dynamic order arrivals standard |
| [`factory-v0.13`](factory-v0.13/spec.md) | causal | frozen | root-cause diagnosis standard |
| [`factory-v0.14`](factory-v0.14/spec.md) | causal | frozen | edge recovery standard |
| [`factory-v0.15`](factory-v0.15/spec.md) | causal | frozen | adaptive intervention selection standard |
| [`factory-v0.16`](factory-v0.16/spec.md) | causal | frozen | latent-confounder robustness standard |
| [`factory-v0.17`](factory-v0.17/spec.md) | causal | frozen | latent-edge recovery standard |
| [`factory-v0.18`](factory-v0.18/spec.md) | causal | frozen | latent-cluster recovery standard |
| [`factory-v0.19`](factory-v0.19/spec.md) | causal | frozen | hidden-node identity standard |

`factory-v0.1`–`factory-v0.19` are all immutable. New work belongs in a new
benchmark version or an experiment.

## Layout

```text
benchmarks/
  factory-v0.19/
    benchmark.toml        # tasks, splits, seeds, budgets
    card.md               # benchmark card
    spec.md               # contract and expected result
    freeze-review.md      # release evidence and risks
    expected/summary.json # reference result and tolerance
  drone-v0.1/             # frozen 2026-12-16
    benchmark.toml
    card.md
    spec.md
    freeze-review.md
    expected/summary.json
  drone-v0.2/             # frozen 2026-12-25
    benchmark.toml
    preregistration.md
    card.md
    spec.md
    freeze-review.md
    expected/summary.json
```
