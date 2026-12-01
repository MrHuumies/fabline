# Experiment 0133 — Build-order-aware junction control audit

- **Status:** complete (order-aware baseline positive; no benchmark freeze)
- **Date:** 2026-12-01
- **Type:** world task / build-order control baseline
- **Task:** `factory.junction.order.v1` (diagnostic; no frozen benchmark)
- **Code:** `src/fabline/harness/junction_order_audit.py`
- **CLI:** `python -m fabline junction-order-audit`
- **Pre-registration:** [`preregistration.md`](preregistration.md)
- **Benchmark:** none; frozen ladder unchanged
- **Related:** RFC 0042, ADR 0056, experiments 0131–0132

## Result in one paragraph

**Ticking the world between builds makes order matter, but only modestly.**
Source-to-sink and interleaved split orders reach **31 gears**, reverse order
reaches **28**, linear flow 25, merge flow 23, and random valid builds average
**9.04** over 50 episodes (max 29, 22/50 nonzero). Interval-0 parity still
gives split 36 and linear 26. All seven gates pass. The order effect is **3
gears**, and random max 29 is close to the flow ceiling; this is a positive
diagnostic, **not a frozen benchmark**.

## Method

- Same fixed downstream and 13-site action surface as 0131.
- `build_interval = 10`: each build advances 10 ticks; commit runs the rest of
  the 500-tick episode.
- Scripted orders:
  - split flow: source to sink;
  - split reverse: sink to source;
  - split interleave: both branches early;
  - linear flow;
  - merge-miners flow.
- Random valid policy: 50 episodes, seed 0, same interval.
- Interval-0 parity: 0131 default must still give 36/26.

## Formal results

| Policy | Reward | Blocked ticks | Builds |
|---|---:|---:|---:|
| split flow | **31** | 2975 | 12 |
| split interleave | **31** | 3275 | 12 |
| split reverse | 28 | 1975 | 12 |
| linear flow | 25 | 779 | 7 |
| merge flow | 23 | 2972 | 8 |
| random mean | 9.04 | — | — |

Random: min 0, max 29, 22/50 nonzero.

## Gates

| Gate | Result |
|---|---|
| H1 default parity | **pass**, 36/26 |
| H2 order effect | **pass**, 31 > 28 |
| H3 flow vs random | **pass**, 31 > 9.04 |
| H4 random ceiling gap | **pass**, 29 < 31 |
| H5 flow vs linear | **pass**, 31 > 25 |
| H6 determinism | **pass**, same hash/reward |
| H7 reported | pass |

## Interpretation

- **Order matters, but the signal is modest.** Flow and interleave beat reverse
  by 3 gears; the reverse order still produces 28, so most of the value is in
  the topology, not the order.
- **Random max is close to the ceiling.** 29 vs 31 means the order-aware task is
  more discriminative than 0131 but still not a strong benchmark for best-of-N.
- **Interval-0 parity holds.** The new `build_interval` default preserves the
  0131 env exactly (36/26).
- **A learned policy may not be justified yet.** A BC/search policy could close
  the 3-gear gap, but the random max suggests the task may still be shallow.
- **No freeze.** Fixed scaffold and a modest order effect.

## Next

1. Add a BC/search policy over the order-aware env, or close the line if the
   order effect is too small.
2. Keep the interval-0 parity test as a regression guard.
3. Pin `JunctionConfig` in replay manifests before any freeze.
4. Do not freeze a benchmark yet.

## Artifacts

- Pre-registration: [`preregistration.md`](preregistration.md)
- Raw results: `results/junction-order/` (ignored)
