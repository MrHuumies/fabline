# FABLINE

**Factory Agent Benchmark for Learning, Interaction, and Evaluation.**

FABLINE is a deterministic, inspectable factory world. It generates reproducible
multi-view data and a method-agnostic benchmark harness for learning methods,
representations, and theories.

The world is small on purpose: a fixed-timestep factory with miners, belts,
furnaces, assemblers, depots, optional machine faults, and an optional power
grid. The same episode can be viewed as a grid, entity graph, vector, sensor
field, or power grid.

**Status:** 0.20.0; latest public release
[`v0.20.0`](https://github.com/MrHuumies/fabline/releases/tag/v0.20.0).

## Quickstart

```bash
./scripts/bootstrap.sh

.venv/bin/python -m pytest -q
.venv/bin/python -m fabline smoke --ticks 200

.venv/bin/python -m fabline benchmark-v19 \
  --out results/factory-v0.19

.venv/bin/python -m fabline wizard
make render-install                              # optional pygame viewer
.venv/bin/python -m fabline render --config configs/factory_shared.toml
```

The benchmark is a research sandbox, not a product result. Frozen benchmark
cards are the authoritative result records; experiment summaries are the
historical research record.

## Frozen benchmarks

| Benchmark | Tier | Status |
|---|---|---|
| [`factory-v0.19`](benchmarks/factory-v0.19/card.md) | causal | hidden-node identity standard |
| [`factory-v0.17`](benchmarks/factory-v0.17/card.md) | causal | latent-edge recovery standard |
| [`factory-v0.16`](benchmarks/factory-v0.16/card.md) | causal | latent-confounder robustness standard |
| [`factory-v0.15`](benchmarks/factory-v0.15/card.md) | causal | adaptive intervention selection standard |
| [`factory-v0.14`](benchmarks/factory-v0.14/card.md) | causal | edge recovery standard |
| [`factory-v0.13`](benchmarks/factory-v0.13/card.md) | causal | root-cause diagnosis standard |
| [`factory-v0.12`](benchmarks/factory-v0.12/card.md) | demand | dynamic order arrivals standard |
| [`factory-v0.11`](benchmarks/factory-v0.11/card.md) | spatial control | junction route control challenge |
| [`factory-v0.10`](benchmarks/factory-v0.10/card.md) | composition | generic merge family standard |
| [`factory-v0.9`](benchmarks/factory-v0.9/card.md) | composition | queue-aware merge composition standard |
| [`factory-v0.8`](benchmarks/factory-v0.8/card.md) | fault | detection standard; POMDP challenge |
| [`factory-v0.7`](benchmarks/factory-v0.7/card.md) | spatial | path-shift standard; merge-topology challenge |

Separate isolated world #2: [`drone-v0.1`](benchmarks/drone-v0.1/card.md)
(frozen 2026-12-16; four tasks; never mixed with factory ladder scores).
Frozen second world #2 benchmark: [`drone-v0.2`](benchmarks/drone-v0.2/card.md)
(frozen 2026-12-25; three four-drone formation/corridor tasks; never mixed
with factory ladder scores).

`factory-v0.1`–`factory-v0.6` remain frozen for provenance. See
[`benchmarks/README.md`](benchmarks/README.md) for the full ladder and
[`docs/coverage-map.md`](docs/coverage-map.md) for current gaps.

## Why this exists

Most public datasets are static snapshots. They cannot answer questions like:

- what happens when a new sensor or information channel arrives later?
- does a method retain old behavior while acquiring a new task?
- how does performance change under partial observability, noise, or delay?
- which method is more sample-, compute-, or update-efficient on the same world?
- does a representation encode the causal structure or only a correlate?

A controlled world with known ground truth can answer those questions. A game
makes the world engaging enough to spend time with, and gives a human-playable
surface for demonstrations and intuition.

## Core idea

```text
World (mechanics, procedural generation, deterministic core)
  -> canonical factored state + event log + ground truth
    -> observation adapters (grid, vector, graph, pixels, text, multi-view)
      -> task adapters (supervised labels, RL rewards, demos, planning goals)
        -> model/agent harness (training, evaluation, metrics, cost)
          -> benchmark suite (frozen tasks, splits, baselines, reports)
```

The world emits one canonical state. Observations, rewards, labels, and splits
are derived views, not baked into the simulation. The same episode can serve an
MLP, a GNN, a transformer, a vision model, a world model, and an RL agent
without duplicating the world.

## What this is

- a deterministic, headless-first factory simulation;
- a data generator with replay, materialized observations, and ground truth;
- a benchmark harness with frozen tasks, splits, baselines, and reports;
- a playable and watchable factory shell, layered on top of the benchmark core.

## What this is not

- not a commercial game;
- not a proof of one adaptation mechanism;
- not an AGI project or a leaderboard chase;
- not a photorealistic simulation;
- not a content treadmill before the core loop works.

## Repo map

```text
fabline/
├── project_intent.md          # goals and non-goals
├── docs/
│   ├── testbed.md             # what the testbed is for
│   ├── interface.md           # state, observation, action, task contracts
│   ├── world.md               # factory mechanics and tick model
│   ├── benchmark.md           # benchmark protocol
│   ├── coverage-map.md        # current coverage and candidate mechanics
│   ├── decisions/             # ADRs
│   ├── tasks/                 # task cards
│   └── experiments/           # pre-registrations and results
├── benchmarks/                # frozen specs, cards, expected results
├── configs/                   # TOML configs
├── src/fabline/               # world, observations, envs, harness, render, CLI
└── tests/                     # unit, property, integration, perf
```

## Documentation

Start with:

1. [`docs/testbed.md`](docs/testbed.md) — what the testbed is and how it is judged.
2. [`docs/interface.md`](docs/interface.md) — the contracts.
3. [`docs/world.md`](docs/world.md) — the factory design.
4. [`docs/benchmark.md`](docs/benchmark.md) — the protocol.
5. [`docs/coverage-map.md`](docs/coverage-map.md) — coverage and gaps.

## Relationship to prior work

- `modular-update` — composition and update baselines. The benchmark includes
  them where applicable.
- `devec` — composition, credit, drift, and retention locks. Useful task-design
  checklist.
- `circlenn` — a small inspectable world and a record of honest negative
  results. FABLINE inherits the discipline, not the ring.

## License

- **Code:** Apache License 2.0 — see [`LICENSE`](LICENSE).
- **Documentation, benchmark cards, generated datasets, and figures:**
  Creative Commons Attribution 4.0 International — see
  [`LICENSE-docs`](LICENSE-docs).
- **Attribution:** “FABLINE by MrHuumies” is sufficient for the CC-BY-4.0
  material; keep the copyright and license notices for the code.
- Optional dependencies (NumPy, scikit-learn, PyTorch, pygame-ce) keep their own
  licenses.

See [`NOTICE`](NOTICE) and [`CHANGELOG.md`](CHANGELOG.md).
