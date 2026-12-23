# ADR 0127 — Test offline recovery-flight-log control for moving formation

- **Status:** accepted; **positive** (0243; all 10 gates pass; recovery-log BC
  reaches 1.00 task/world success / 0 collisions / 0 formation+corridor
  violations with no online student queries, matching teacher score 10.2619 vs
  10.2618; clean-log BC 0.00 and row-matched clean BC 0.35; no retuning;
  frozen `drone-v0.1` untouched; no benchmark freeze)
- **Date:** 2026-12-23
- **Related:** RFC 0048, RFC 0050, RFC 0046, ADR 0067, ADR 0115, ADR 0116,
  ADR 0118, ADR 0124, ADR 0125, ADR 0126, [world card](../worlds/drone.md),
  [task card](../tasks/drone-moving-formation.md), experiments 0231–0242

## Context

World #2 roadmap item 56 listed "offline flight-log control" as open. The
moving-formation line already showed clean teacher-log BC fails (0232: 0.00
success, 0.80 collisions) while online DAgger reaches 1.00 (0232, 0234, 0240).
The open question was whether purely offline flight logs with **recovery
coverage** — clean teacher labels recorded on states reached under seeded
action perturbations — can close that gap without any online student queries,
and whether any gain is explained by row count alone.

A pilot on validation seeds 720150–720169 used 30 clean teacher episodes
(44,984 rows), 43 row-matched clean episodes (64,472 rows), and 30 recovery
episodes cycling action-perturbation levels `{0.0,0.5,1.0,1.5}` with clean
teacher labels (63,736 rows). Recovery BC reached 1.00 success / 0 collisions
/ 0 violations; clean BC 0.00; row-matched clean 0.35. All 10 pilot gates
passed. Formal pre-registration kept the design/gates and fixed fresh seeds
730150–730169.

## Decision

Add experiment/code 0243 with:

- Task `world.drone.moving-formation.v1` unchanged from 0231/0232.
- Offline recovery log: record 17-feature local observations and clean moving
  teacher action labels; execute teacher action plus deterministic seeded
  Gaussian action noise at cycling perturbation levels `{0,0.5,1.0,1.5}`
  clipped to `[-1,1]`; no student queries during log collection
  (`student_queries=0`).
- Conditions: clean 30-episode log BC, row-matched clean 43-episode log BC,
  recovery 30-episode log BC; shared 64×64 MLP max_iter 300, sensor range 60.
- Evaluate independent PD, teacher, clean BC, row-matched clean BC, recovery BC
  on fresh seeds 730150–730169; replay recovery BC seed 730150.
- Pre-registered H1–H10 (teacher/independent, clean weak, recovery over
  matched/clean, recovery constraints/separation/near-teacher score,
  replay/hash, cost); no task/world core changes, frozen `drone-v0.1`
  untouched, no benchmark freeze.

## Consequences

- Formal 0243: recovery-log BC 1.00 task/world success / 0 collisions / 0
  formation+corridor violations / min sep 9.453 / peak 10.520 / 406.6 steps /
  score 10.2619; teacher 1.00 / 0 / 0 / 10.088 / 9.821 / 375.0 steps / 10.2618.
- Clean 30-episode BC 0.00 success / 0.85 collisions / 1.00 formation+corridor
  violations / min sep 0.032 / peak 74.782 / score 0.0421; row-matched 43-episode
  clean BC 0.35 success / 0.65 collisions / 0.65 violations / min sep 0.006 /
  peak 69.255 / score 3.6389.
- Independent PD 0.00 / collisions 1.00 / violations 0.35.
- Rows clean 44,984 / matched 64,472 / recovery 63,736; 84.3 s. Replay exact:
  recovery BC seed 730150, 381 actions, hash
  `81d169bc30d428f8b186b54933f3bbabdc4dbda4df8c3130e473a84870785468`.
- All 10 gates pass; `positive = true`. Recovery-state coverage, not row count,
  closes the offline BC gap at this budget. Do not retune 0243. Frozen
  `drone-v0.1` unchanged; no benchmark freeze.

## Alternatives

- **Use only clean teacher logs.** Rejected: plain and row-matched clean BC
  fail on formal seeds.
- **Match episodes exactly or use only zero-noise logs.** Rejected: same 30
  recovery episodes match teacher while zero-noise logs do not; row-matched
  clean control separates coverage from data amount.
- **Promote to frozen `drone-v0.1`.** Rejected: frozen benchmark immutable.
