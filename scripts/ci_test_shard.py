#!/usr/bin/env python3
"""Run one deterministic shard of the pytest suite for CI."""

from __future__ import annotations

import argparse
import os
import subprocess
import sys
from collections.abc import Sequence
from pathlib import Path

# Approximate local durations (seconds) for the heaviest files; used only to
# balance shards. New files fall back to DEFAULT_WEIGHT and are still split by
# file count.
WEIGHTS: dict[str, float] = {
    "tests/unit/test_coverage_suite.py": 86.0,
    "tests/integration/test_crew_decentralized_ctde.py": 53.0,
    # The two decentralized smokes are CI-heavy pure-Python simulations; keep
    # them on different shards instead of stacking both in one bin.
    "tests/integration/test_crew_decentralized_compact.py": 90.0,
    "tests/unit/test_junction_search.py": 31.5,
    "tests/integration/test_power_benchmark.py": 24.6,
    "tests/unit/test_factory_v03.py": 20.2,
    "tests/unit/test_factory_v02.py": 19.9,
    "tests/unit/test_merge_composition.py": 17.9,
    "tests/unit/test_assembly_suite.py": 11.8,
    "tests/unit/test_crew_shared_critic.py": 11.0,
    "tests/unit/test_drone_noisy_partial_report.py": 10.3,
    "tests/integration/test_fault_benchmark.py": 9.0,
    "tests/unit/test_hidden_count.py": 8.4,
    "tests/unit/test_drone_partial_report_bc.py": 8.3,
    "tests/unit/test_crew_ranker.py": 7.9,
    "tests/unit/test_crew_assignment_bc.py": 7.8,
    "tests/unit/test_crew_terrain.py": 7.7,
    "tests/unit/test_hidden_overlap.py": 7.4,
    "tests/unit/test_drone_noisy_partial_report_bc.py": 7.4,
    "tests/unit/test_sequential_crew.py": 7.2,
    "tests/unit/test_hidden_node.py": 6.9,
    "tests/unit/test_drone_noisy_partial_report_gru_bc.py": 6.7,
    "tests/unit/test_drone_moving_report_bc.py": 6.3,
    "tests/unit/test_drone_moving_delay_bc.py": 5.9,
    "tests/unit/test_maintenance_calibration.py": 5.6,
    "tests/unit/test_hidden_factor.py": 5.4,
    "tests/unit/test_hidden_residual.py": 5.3,
}
DEFAULT_WEIGHT = 0.5


def test_files(root: Path) -> list[str]:
    tests = root / "tests"
    return sorted(
        str(path.relative_to(root))
        for path in tests.rglob("test_*.py")
        if "__pycache__" not in path.parts
    )


def assign_shards(
    files: Sequence[str], shard_count: int
) -> tuple[list[list[str]], list[float]]:
    if shard_count <= 0:
        raise ValueError("shard_count must be positive")
    bins: list[list[str]] = [[] for _ in range(shard_count)]
    totals = [0.0 for _ in range(shard_count)]
    ordered = sorted(
        files,
        key=lambda name: (-WEIGHTS.get(name, DEFAULT_WEIGHT), name),
    )
    for name in ordered:
        index = min(range(shard_count), key=lambda i: (totals[i], i))
        bins[index].append(name)
        totals[index] += WEIGHTS.get(name, DEFAULT_WEIGHT)
    return [sorted(bin_files) for bin_files in bins], totals


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--shard-index", type=int, required=True)
    parser.add_argument("--shard-count", type=int, default=2)
    parser.add_argument(
        "--workers",
        default=None,
        help="pytest-xdist worker count (default: min(4, cpu_count))",
    )
    parser.add_argument(
        "--list-assignment",
        action="store_true",
        help="print shard files and exit without running tests",
    )
    parser.add_argument(
        "--root",
        type=Path,
        default=Path.cwd(),
    )
    args = parser.parse_args(argv)
    if not 0 <= args.shard_index < args.shard_count:
        parser.error("shard-index must be in [0, shard-count)")
    files = test_files(args.root)
    shards, totals = assign_shards(files, args.shard_count)
    selected = shards[args.shard_index]
    print(
        f"shard {args.shard_index}/{args.shard_count}: "
        f"{len(selected)} files, estimated weight {totals[args.shard_index]:.1f}"
    )
    if args.list_assignment:
        for name in selected:
            print(name)
        return 0
    if not selected:
        print("no test files selected", file=sys.stderr)
        return 1
    workers = args.workers or str(min(4, os.cpu_count() or 1))
    command = [
        sys.executable,
        "-m",
        "pytest",
        "-q",
        "-n",
        workers,
        "--durations=10",
        *selected,
    ]
    return subprocess.run(command, cwd=args.root, check=False).returncode


if __name__ == "__main__":
    raise SystemExit(main())
