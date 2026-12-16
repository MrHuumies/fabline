# ADR 0100 — Add drone human play recording as `DroneReplay` datasets

- **Status:** accepted; interactive `fabline drone-play` recorder plus pure
  recording/dataset writer implemented; no benchmark freeze
- **Date:** 2026-12-16
- **Related:** RFC 0046, RFC 0051, ADR 0067, ADR 0098, ADR 0099,
  [world card](../worlds/drone.md),
  [render guide](../render.md)
- **Predecessor:** ADR 0099 added the read-only drone viewer/replay player and
  deferred human recording.

## Context

The drone viewer and `DroneReplay` playback player exist (ADR 0099), and
`DroneReplay` was designed as the human-data contract from RFC 0046. Human
demonstration recording is the next planned M4 step: a player should fly a
single-drone waypoint episode with the same canonical step/replay semantics and
save exact replays, without adding a parallel observation/action format.

## Decision

Add:

- **Canonical config metadata:** `DroneConfig.as_dict()` and
  `DroneConfig.from_dict()` round-trip the typed config through replay metadata
  (`wind` and `target_velocities` normalize JSON lists back to tuples).
- **Pure recording helpers** in `src/fabline/record/drone_human.py`:
  - `record_drone_human_replay()` validates action shape, replays seed +
    actions through canonical `DroneWorld`, computes the final state hash,
    records task/source/operator/policy/notes/world_config/score/success/steps,
    and returns a `DroneReplay`.
  - `write_drone_replay_dataset()` writes
    `replays/<demo_id>.json` (`DroneReplay.to_json()`), updates
    `manifest.json` (counts, transitions, sources, success/score, per-replay
    entries), and writes `dataset_card.md`. Empty actions and path-like demo
    IDs are rejected.
- **Interactive player** in `src/fabline/render/drone_app.py`:
  `run_drone_play()` renders the read-only `DroneView` over a single-drone
  `DroneWorld`; arrow keys set normalized thrust, `S` saves the current
  `DroneReplay` and advances seed, `R` retries, `Esc` quits. The panel shows
  tick, alive status, target, wind, status, step position, and controls.
- **CLI** `python -m fabline drone-play --out datasets/drone-human-v0.1`
  with `--seed`, `--max-steps`, `--operator`, and `--notes`; missing Pygame
  returns the same optional-dependency message as `drone-render`.

Saved replays are inspectable with `fabline drone-render --replay <path>` and
replay exactly from seed + actions + `world_config`.

## Consequences

- Human-play drone episodes now write the existing `DroneReplay` format with
  exact final state hashes, plus a self-describing dataset manifest/card.
- Tests cover config round-trip, rejection rules, replay hash validation,
  dataset writes/ID allocation, and a headless event-injected play/save flow.
- The interactive play client is single-drone waypoint only for this slice;
  multi-drone/other-task human play is future work.
- The headless core, bench/task contracts, frozen factory artifacts, and draft
  `drone-v0.1` scope are unchanged; no benchmark freeze.

## Alternatives

- **Store observations directly in a new human dataset format.** Rejected:
  `DroneReplay` seed + actions + config reconstructs canonical state and keeps
  one replay contract for scripted/human demonstrations.
- **Auto-save every episode without confirmation.** Deferred: explicit `S`
  avoids saving failed/empty episodes; CLI can add auto-save later.
- **Support multi-drone keyboard control now.** Deferred: one-drone waypoint
  proves the record/replay pipeline; multi-drone control UX needs its own
  design.
