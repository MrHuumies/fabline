from __future__ import annotations

import importlib.util
import sys
from pathlib import Path


def _audit_module() -> object:
    root = Path(__file__).resolve().parents[2]
    path = root / "scripts" / "audit_quick.py"
    spec = importlib.util.spec_from_file_location("audit_quick", path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules["audit_quick"] = module
    spec.loader.exec_module(module)
    return module


def test_extract_cli_commands() -> None:
    module = _audit_module()
    text = """
    .venv/bin/python -m fabline smoke --ticks 200
    .venv/bin/python -m fabline benchmark-v19 --out x
    .venv/bin/python -m fabline smoke --ticks 10
    """
    assert module.extract_cli_commands(text) == ["smoke", "benchmark-v19"]


def test_find_broken_links(tmp_path: Path) -> None:
    module = _audit_module()
    (tmp_path / "ok.md").write_text(
        "[good](target.md)\n[web](https://example.com)\n[anchor](#x)\n",
        encoding="utf-8",
    )
    (tmp_path / "target.md").write_text("target\n", encoding="utf-8")
    (tmp_path / "bad.md").write_text(
        "[missing](missing.md)\n[html](other.html)\n"
        "[angle](<target.md>)\n",
        encoding="utf-8",
    )
    (tmp_path / "page.html").write_text(
        '<a href="missing.html">x</a><img src="target.md">',
        encoding="utf-8",
    )
    broken = module.find_broken_links(tmp_path)
    targets = {target for _, target in broken}
    assert any("missing.md" in target for target in targets)
    assert any("other.html" in target for target in targets)
    assert any("missing.html" in target for target in targets)
    assert not any("target.md" in target for target in targets)


def test_list_checks_is_read_only(capsys: object) -> None:
    module = _audit_module()
    assert module.main(["--list-checks"]) == 0
