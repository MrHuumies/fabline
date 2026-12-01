# ADR 0060 — Terrain-aware crew observation

- **Status:** accepted; diagnostic (0143); no benchmark freeze
- **Date:** 2026-12-02
- **Related:** ADR 0043 (sequential crew), experiments 0114/0142/0143,
  [task card](../tasks/crew-terrain.md),
  [coverage map](../coverage-map.md)
- **Predecessor:** `factory-v0.6` remains the frozen sequential-crew challenge

## Context

`factory.power.crew-sequential.v1` uses a shared 28-feature observation with no
terrain. The 0142 assignment hybrid is positive but keeps a scripted BFS
controller. Replacing that controller with a learned movement model on the
frozen observation collapses to 14.8 / 0.28 in the formal 0143 comparison; the
model cannot see obstacles. A local terrain view is the minimal representation
change that tests whether learned end-to-end control is possible.

## Decision

Add `factory.power.crew-terrain.v1` as a task-layer **diagnostic variant**:

- same actions, reward, episode, and target layout as the frozen sequential task;
- movement observation adds a 7×7 walkability window (radius 3) and the relative
  nearest endpoint of the assigned target;
- assignment and movement are both learned; no scripted pathfinder at execution;
- 300 teacher episodes, 200/200 GBDT iterations, frozen test seeds
  110150–110154;
- gates H1–H7 as in experiment 0143.

The result is positive but partial: terrain end-to-end **27.2 / 0.68** vs frozen
end-to-end **14.8 / 0.28**, frozen BC **9.2 / 0.20**, and scripted assigned
**33.6 / 1.00**. H1/H4/H5/H6/H7 pass; H3 fails. Do not lower a gate.

## Consequences

- Terrain visibility is necessary for the learned movement controller; the
  frozen representation cannot support BFS-like pathfinding.
- Terrain is not sufficient: the learned policy still trails scripted assigned
  by 6.4 score and 0.32 success.
- The variant is not a frozen benchmark; `factory-v0.6` and the frozen ladder are
  unchanged.
- The 7×7 local view is a scope choice, not a tuned parameter; a larger view or
  map encoder is a new pre-registration.
- The task remains task-layer only; terrain is not canonical world state.

## Alternatives

- **Freeze the terrain variant.** Rejected: 0.68 success and a wide CI.
- **Lower H5/H6.** Rejected: the scripted ceiling is not matched.
- **Keep the scripted pathfinder.** Rejected: it does not test learned control.
- **Retune grid radius on test.** Rejected: scope/tuning violation.

## Follow-ups

- [ ] A new pre-registration can test a larger local view or a learned map
  encoder.
- [ ] A partial-view/communication task is a separate scope decision.
- [ ] Keep `factory-v0.6` frozen and 0142/0143 as the multi-agent boundary record.
