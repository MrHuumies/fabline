# ADR 0099 — Add a minimal read-only drone viewer and replay player

- **Status:** accepted; optional Pygame viewer and `DroneReplay` playback
  implemented; human demonstration recorder not yet implemented; no benchmark
  freeze
- **Date:** 2026-12-16
- **Related:** RFC 0046, RFC 0051, ADR 0067, ADR 0098,
  [world card](../worlds/drone.md),
  [render guide](../render.md),
  [coverage map](../coverage-map.md)

## Context

World #2 has a deterministic canonical core, exact `DroneReplay` records, a
read-only `render_state()` projection, and a draft first-benchmark scope
(`drone-v0.1`, RFC 0051/ADR 0098). The project intent's M4 goal is a
playable/watchable shell using the same core, while the benchmark and headless
training path must remain renderer-free. Earlier ADR 0067 deferred rendering to a
separate decision.

## Decision

Add a separate optional Pygame drone renderer and replay player:

- `src/fabline/render/drone_view.py`: `DroneView` and `render_drone_frame()`
  draw a 2D field with drones, targets, links, obstacles, wind arrow, tick,
  alive count, completion status, and controls from a `render_state()` dict.
  The view never calls `step`, `reset`, or any world mutation method.
- `src/fabline/render/drone_app.py`: `run_drone_viewer()` stages a scripted PD
  waypoint episode via `DroneReplay`; `run_drone_replay_viewer()` plays a
  `DroneReplay` from a seed/config/action log and supports pause, single-step,
  speed, reset, and headless screenshot mode using the dummy SDL video driver.
- `DroneReplay` metadata may carry a `world_config` dict (serialized
  `DroneConfig`) so generic replay playback can reconstruct the world;
  metadata reuse is non-canonical, and existing replays without metadata still
  work with the default config.
- CLI `python -m fabline drone-render` supports live scripted waypoint viewing,
  `--replay <replay.json>`, `--seed`, `--drones`, `--max-steps`,
  `--screenshot`, `--ticks`, and `--tps`. Missing Pygame exits with the same
  optional-dependency message as the factory viewer.
- Pygame remains an optional `[render]` extra; headless core and benchmark code
  do not import the renderer.

## Consequences

- A minimal watchable/replayable drone client exists (`drone-render`, live and
  `DroneReplay` playback) with a generated `docs/drone-view.png` screenshot.
- Renderer tests check that `DroneView.render()` leaves `DroneWorld` state hash
  and `render_state()` unchanged, that replay playback reconstructs the same
  final hash, and that screenshot mode writes a PNG.
- Human play/recording remains a separate follow-up; it will write the same
  `DroneReplay` format with `world_config` metadata and validate exact replay
  hashes.
- No world mechanics, task contracts, benchmark freeze, or frozen factory
  artifacts change.

## Alternatives

- **Add drone rendering into the factory `render` command.** Rejected:
  factory `render` is config/dataset-specific and mixed concerns; a dedicated
  optional module with a separate CLI is cleaner.
- **Require the renderer or human data in the benchmark core.** Rejected:
  benchmark and training remain headless.
- **Add human play recording in the same slice.** Deferred to keep this slice
  read-only viewer/playback only and to design the recording UX separately.
