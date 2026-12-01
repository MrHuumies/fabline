# Experiment 0143 — Terrain-aware end-to-end sequential crews

- **Status:** complete (positive terrain diagnostic; partial; no benchmark freeze)
- **Date:** 2026-12-02
- **Type:** multi-agent / partial-view representation
- **Task:** `factory.power.crew-terrain.v1` (new diagnostic variant; no frozen benchmark)
- **Code:** `src/fabline/harness/crew_terrain.py`
- **CLI:** `python -m fabline crew-terrain`
- **Pre-registration:** [`preregistration.md`](preregistration.md)
- **Benchmark:** no change; `factory-v0.6` remains frozen
- **Related:** experiments 0114 (joint BC negative), 0142 (assignment hybrid partial)

## Result in one paragraph

**Local terrain visibility makes learned end-to-end control viable, but not
competitive with scripted control.** With a 7×7 walkability window and a
relative target endpoint, learned assignment + learned movement scores
**27.2 / 0.68**, versus **14.8 / 0.28** for the same method on the frozen
28-feature observation, **9.2 / 0.20** for frozen per-crew BC, and **0.0** for
random. It still trails scripted assigned **33.6 / 1.00** and greedy
**32.4 / 1.00**. Terrain gates H1/H4/H5/H6/H7 pass; the frozen-representation
success gate H3 fails. The success interval is wide ([0.48, 0.84]), so this is a
partial result. **No benchmark freeze.**

## Method

- Task variant: same two crews, five targets, 32×32, 500 ticks, 10-tick
  decisions, 6-tick repairs, 36 joint actions.
- Movement observation adds a 7×7 walkability window (radius 3) around the crew
  and the relative nearest endpoint of the assigned target.
- Assignment model: pairwise target scorer on the 28-feature shared state plus
  crew/target one-hots; distinct-assignment decoder.
- Movement model: 6-action classifier on the terrain features; legal-action
  mask at execution.
- Both models: HistGradientBoostingClassifier, 200 iterations, random_state 0.
- Training: 300 teacher episodes, seeds 31000–31299, 93,072 pair rows and
  25,920 movement rows.
- Evaluation: frozen seeds 110150–110154, 5 episodes each.
- No scripted pathfinder is used at execution.

## Formal results

| Policy | Score | 95% CI | Success | Repairs |
|---|---:|---:|---:|---:|
| assigned | **33.6** | [20.6, 49.4] | **1.00** | 5.00 |
| greedy | 32.4 | [20.6, 46.8] | 1.00 | 5.00 |
| **terrain end-to-end** | **27.2** | [14.4, 43.4] | **0.68** | 4.48 |
| frozen end-to-end | 14.8 | [4.0, 31.7] | 0.28 | 2.60 |
| single crew | 12.0 | [3.2, 29.6] | 0.28 | 3.48 |
| frozen BC | 9.2 | [1.6, 24.2] | 0.20 | 2.48 |
| random | 0.0 | [0.0, 0.0] | 0.00 | 0.00 |

## Gates

| Gate | Result |
|---|---|
| H1 teacher success | **pass**, 1.00 |
| H2 frozen end-to-end gap | **pass**, 14.8 ≥ random +10 |
| H3 frozen end-to-end success | **fail**, 0.28 < 0.60 |
| H4 terrain end-to-end gap | **pass**, 27.2 ≥ random +10 |
| H5 terrain end-to-end success | **pass**, 0.68 ≥ 0.60 |
| H6 terrain beats frozen | **pass**, 27.2 ≥ 14.8 +10 |
| H7 cost reported | pass, 93,072 pair / 25,920 movement rows / 42.1 s |

`terrain_positive = true`; no benchmark freeze.

## Interpretation

- **Terrain is necessary.** The same learned method rises from 14.8 / 0.28 on
  the frozen observation to 27.2 / 0.68 with a local terrain window. The frozen
  movement model cannot plan around obstacles it cannot see.
- **Terrain is not sufficient.** Scripted assigned remains +6.4 score and +0.32
  success above the learned policy. A 7×7 local window is not a full map; the
  learned movement still makes path errors.
- **The result is a partial end-to-end positive.** Both assignment and movement
  are learned, and the challenge learned gates are met, but the success CI is
  wide and the scripted ceiling is not matched.
- **Task variant, not a frozen benchmark.** The frozen 28-feature task
  `factory-v0.6` is unchanged; this is a terrain-observation diagnostic.
- **No freeze.** A broader local view or a learned map encoder is a new
  pre-registration.

## Next

1. Do not tune grid radius, features, models, budget, seeds, or thresholds on
   test.
2. A new pre-registration can test a larger local view, a learned map encoder,
   or a partial-view benchmark with communication.
3. Keep 0114 (joint BC) and 0142/0143 (assignment/terrain) as the multi-agent
   boundary record.
4. Do not freeze without a separate decision.

## Artifacts

- Pre-registration: [`preregistration.md`](preregistration.md)
- Raw results: `results/crew-terrain/` (ignored)
