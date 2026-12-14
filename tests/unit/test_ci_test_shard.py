from __future__ import annotations

import importlib.util
import sys
from pathlib import Path


def _shard_module() -> object:
    root = Path(__file__).resolve().parents[2]
    path = root / "scripts" / "ci_test_shard.py"
    spec = importlib.util.spec_from_file_location("ci_test_shard", path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules["ci_test_shard"] = module
    spec.loader.exec_module(module)
    return module


def test_assign_shards_covers_every_file_once() -> None:
    module = _shard_module()
    files = [
        "tests/unit/test_coverage_suite.py",
        "tests/integration/test_crew_decentralized_ctde.py",
        "tests/unit/test_a.py",
        "tests/unit/test_b.py",
        "tests/unit/test_c.py",
    ]
    shards, totals = module.assign_shards(files, 2)
    assert len(shards) == 2
    flat = sorted(name for shard in shards for name in shard)
    assert flat == sorted(files)
    assert abs(totals[0] - totals[1]) < 40.0


def test_test_files_discovers_nested_tests(tmp_path: Path) -> None:
    module = _shard_module()
    (tmp_path / "tests" / "unit").mkdir(parents=True)
    (tmp_path / "tests" / "unit" / "test_a.py").write_text(
        "def test_ok() -> None:\n    assert True\n", encoding="utf-8"
    )
    (tmp_path / "tests" / "unit" / "not_a_test.py").write_text(
        "", encoding="utf-8"
    )
    assert module.test_files(tmp_path) == ["tests/unit/test_a.py"]
