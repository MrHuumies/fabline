# Viewer, replay, and play

The renderer is a **read-only client** over the same simulation and benchmark
core. It never mutates state, and it is optional: the benchmark runs headless.

![Factory viewer](factory-view.png)

## Install

```bash
make render-install
# or
.tools/uv pip install --python .venv/bin/python -e ".[render]"
```

Pygame is not required for training, benchmarking, or tests that do not touch
the renderer.

## Watch a live factory

```bash
.venv/bin/python -m fabline render --config configs/factory_shared.toml
```

Controls:

- `Space` — pause / resume
- `N` — advance one tick
- `+` / `-` — faster / slower
- `R` — reset
- `Esc` — quit

The panel shows tick, score, deliveries, entity counts, blocked entities, and
the last events. The grid shows tiles, entities, items, craft progress, and
directions.

## Replay a shared episode

```bash
.venv/bin/python -m fabline render \
  --dataset results/factory-v0.1/dataset \
  --episode test_extra_gear_000034
```

The player reconstructs the world from the replay seed and scenario and runs it
at the requested speed. The factory-v0.1 dataset manifest carries the world
config, so `--config` is optional.

## Headless viewer QoL

Browse replay files and task cards without Pygame:

```bash
.venv/bin/python -m fabline replay-browser --root datasets --limit 20
.venv/bin/python -m fabline replay-browser \
  --show datasets/demo-control-v0.1/demos/scripted_0000/replay.json
.venv/bin/python -m fabline task-cards
.venv/bin/python -m fabline task-cards --show fault-calibration
```

The same actions are in `fabline wizard` under “browse replay files” and “view a
task card.” These commands are read-only; they do not tick or mutate a world.

## Screenshot (headless)

```bash
SDL_VIDEODRIVER=dummy .venv/bin/python -m fabline render \
  --config configs/factory_shared.toml \
  --screenshot docs/factory-view.png --ticks 220 --seed 2
```

Screenshot mode uses a dummy SDL video driver and does not open a window.

## Watch or replay a 2D drone episode

The drone world has a separate optional read-only viewer and `DroneReplay`
player using the same Pygame extra and the same no-mutation contract.

![Drone viewer](drone-view.png)

```bash
# watch a scripted PD waypoint episode
.venv/bin/python -m fabline drone-render --seed 7

# play back a saved DroneReplay JSON (metadata world_config is optional)
.venv/bin/python -m fabline drone-render --replay results/waypoint-replay.json

# headless screenshot
SDL_VIDEODRIVER=dummy .venv/bin/python -m fabline drone-render \
  --seed 7 --screenshot docs/drone-view.png --ticks 40
```

Controls match the factory viewer: `Space` pause/resume, `N` advance one
action, `+` / `-` faster/slower, `R` reset/replay, `Esc` quit. The panel shows
tick, alive drone count, targets, wind, status, replay position, and policy
metadata. The field draws drones, target rings, target links, circular
obstacles, dead-drone markers, and a wind arrow.

Replay playback constructs its own `DroneWorld` from the replay seed, optional
`metadata.world_config`, and action log; it never edits the saved replay. The
viewer reads `world.render_state()` and never calls `step` or `reset` on the
source world.

## Play and record drone human demos

Fly a single-drone waypoint episode and save exact `DroneReplay` human demos:

```bash
.venv/bin/python -m fabline drone-play \
  --out datasets/drone-human-v0.1 --seed 7 --operator human
```

Controls:

- arrow keys — normalized thrust in `[-1, 1]^2`
- `S` — save the current replay and start the next seed
- `R` — retry the current seed
- `Esc` — quit without saving

Each save writes `replays/<demo_id>.json` using the existing `DroneReplay`
format (seed, per-step joint thrust actions, metadata including `world_config`,
operator, steps, success, score, final state hash), plus a `manifest.json` and
`dataset_card.md`. Saved replays can be played back with
`fabline drone-render --replay <path>` and reproduce the recorded final state
hash. Human recording currently supports one drone on the waypoint task.

## Play the control task

```bash
.venv/bin/python -m fabline play --out datasets/human-control-v0.1
```

Build a working line on the highlighted six-tile path:

- `0` — noop
- `1` — miner
- `2` — belt
- `3` — furnace
- `4` — assembler
- `5` — remove the last path entity
- `S` — save the current demo and start a new episode
- `R` — retry the current seed
- `Esc` — quit

Saved demos use the same format as scripted demos. A demo records the control
observation before each action, the action, the reward, and a state hash after
each step, so it replays exactly.

## Scripted demos and behavior cloning

```bash
.venv/bin/python -m fabline demo \
  --episodes 10 --out datasets/demo-control-v0.1
.venv/bin/python -m fabline human-bc \
  --dataset datasets/demo-control-v0.1 --out results/human-bc
```

The scripted demos are a pipeline check, not a human-data claim. Use
`fabline play` to collect human demos, then point `human-bc` at that dataset.

## Read-only guarantees

- The viewer receives a state and draws it; it does not call `tick`, `step`, or
  any mutation method.
- The replay viewer creates its own world from the replay seed and scenario.
- The drone view receives `render_state()` and never mutates the source world;
  its replay player creates its own `DroneWorld` from seed/config/actions.
- The play client uses the same `ControlEnv` and action contract as the
  benchmark; it records, it does not bypass the environment.
- Benchmark code does not import the renderer.

## Tests

- `tests/unit/test_render.py` checks that rendering leaves the state hash
  unchanged and that screenshot mode writes a file.
- `tests/unit/test_drone_render.py` checks drone read-only rendering, replay
  hash preservation, config metadata round-trip, screenshot mode, and the
  headless event-injected play/save flow.
- `tests/unit/test_drone_human.py` checks config round-trip, human replay
  recording/hash validation, dataset manifest/card writing, and rejection
  rules.
- `tests/unit/test_human_demos.py` checks demo round-trips, replay validation,
  and behavior cloning.
- `tests/integration/test_cli_m4.py` runs the demo and human-BC commands.
- `tests/unit/test_browser.py` and `tests/unit/test_wizard.py` cover replay
  listing, task-card lookup, and the wizard menu paths.
