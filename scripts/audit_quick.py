#!/usr/bin/env python3
"""Read-only mechanical checks for a quick FABLINE audit.

This is the fast layer of the audit playbook (docs/audit-session.md). It does
not judge whether claims are scientifically right; it checks that the common
mechanical surfaces are intact and prints a compact PASS/WARN/FAIL/SKIP table.
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
import tempfile
import time
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import unquote

SKIP_DIRS = {
    ".git",
    ".venv",
    "results",
    "datasets",
    "dist",
    "__pycache__",
    ".mypy_cache",
    ".pytest_cache",
    ".ruff_cache",
    ".hypothesis",
    "release",
}
MD_LINK = re.compile(r"\[[^\]]*\]\(([^)]+)\)")
HTML_LINK = re.compile(r'(?:href|src)="([^"]+)"')
CLI_COMMAND = re.compile(r"-m\s+fabline\s+([a-zA-Z0-9][a-zA-Z0-9-]*)")


@dataclass(frozen=True)
class Result:
    name: str
    status: str
    seconds: float = 0.0
    detail: str = ""


def _clean_target(raw: str) -> str:
    target = raw.strip()
    if target.startswith("<") and ">" in target:
        target = target[1 : target.index(">")]
    target = target.split()[0] if target.split() else ""
    return target


def _is_external(target: str) -> bool:
    return target.startswith(
        ("http://", "https://", "mailto:", "#")
    )


def find_broken_links(root: Path) -> list[tuple[str, str]]:
    broken: list[tuple[str, str]] = []
    for path in sorted(root.rglob("*")):
        if not path.is_file():
            continue
        if any(part in SKIP_DIRS for part in path.parts):
            continue
        suffix = path.suffix.lower()
        if suffix not in {".md", ".html", ".htm"}:
            continue
        text = path.read_text(encoding="utf-8", errors="ignore")
        matches = MD_LINK.finditer(text) if suffix == ".md" else HTML_LINK.finditer(text)
        for match in matches:
            target = _clean_target(match.group(1))
            if not target or _is_external(target):
                continue
            target = target.split("#", 1)[0]
            if not target:
                continue
            resolved = (path.parent / unquote(target)).resolve()
            if not resolved.exists():
                broken.append(
                    (str(path.relative_to(root)), match.group(1))
                )
    return broken


def extract_cli_commands(text: str) -> list[str]:
    commands: list[str] = []
    for match in CLI_COMMAND.finditer(text):
        command = match.group(1)
        if command not in commands:
            commands.append(command)
    return commands


def _run(
    command: Sequence[str],
    *,
    cwd: Path,
    timeout: int,
) -> tuple[int, str, float]:
    started = time.perf_counter()
    try:
        completed = subprocess.run(
            list(command),
            cwd=cwd,
            text=True,
            capture_output=True,
            timeout=timeout,
            check=False,
        )
    except subprocess.TimeoutExpired:
        return 124, f"timed out after {timeout}s", time.perf_counter() - started
    output = (completed.stdout + "\n" + completed.stderr).strip()
    return completed.returncode, output, time.perf_counter() - started


def _tail(output: str, limit: int = 600) -> str:
    if len(output) <= limit:
        return output
    return "..." + output[-limit:]


def _run_check(
    name: str,
    command: Sequence[str],
    *,
    root: Path,
    timeout: int,
    skip: bool = False,
    verbose: bool = False,
) -> Result:
    if skip:
        return Result(name, "SKIP")
    code, output, seconds = _run(command, cwd=root, timeout=timeout)
    status = "PASS" if code == 0 else "FAIL"
    detail = _tail(output) if status == "FAIL" or verbose else ""
    return Result(name, status, seconds, detail)


def _git_info(root: Path) -> tuple[str, int, str]:
    code, commit, _ = _run(
        ["git", "rev-parse", "--short", "HEAD"], cwd=root, timeout=30
    )
    if code != 0:
        return "not-a-git-repo", 0, ""
    _, status, _ = _run(
        ["git", "status", "--porcelain"], cwd=root, timeout=30
    )
    lines = [line for line in status.splitlines() if line.strip()]
    return commit.strip(), len(lines), status


def _check_links(root: Path) -> Result:
    started = time.perf_counter()
    broken = find_broken_links(root)
    seconds = time.perf_counter() - started
    if broken:
        detail = "\n".join(
            f"{path}: {target}" for path, target in broken[:20]
        )
        return Result(
            f"links ({len(broken)} broken)", "FAIL", seconds, detail
        )
    return Result("links", "PASS", seconds)


def _check_cli(root: Path, *, timeout: int) -> Result:
    started = time.perf_counter()
    agents = root / "AGENTS.md"
    commands: list[str] = []
    if agents.exists():
        commands = extract_cli_commands(agents.read_text(encoding="utf-8"))
    if not commands:
        code, output, _ = _run(
            [sys.executable, "-m", "fabline", "--help"],
            cwd=root,
            timeout=timeout,
        )
        seconds = time.perf_counter() - started
        if code != 0:
            return Result(
                "cli help (top-level)", "FAIL", seconds, _tail(output)
            )
        return Result(
            "cli help (no AGENTS command list; top-level only)",
            "PASS",
            seconds,
        )
    failures: list[str] = []
    for command in commands:
        code, output, _ = _run(
            [sys.executable, "-m", "fabline", command, "--help"],
            cwd=root,
            timeout=timeout,
        )
        if code != 0:
            failures.append(f"{command}: {_tail(output, 160)}")
    seconds = time.perf_counter() - started
    if failures:
        return Result(
            f"cli help ({len(failures)}/{len(commands)} failed)",
            "FAIL",
            seconds,
            "\n".join(failures[:10]),
        )
    return Result(
        f"cli help ({len(commands)} commands)", "PASS", seconds
    )


def _run_full_checks(
    root: Path, *, timeout: int
) -> list[Result]:
    results: list[Result] = []
    with tempfile.TemporaryDirectory(prefix="fabline-audit-") as tmp:
        tmp_path = Path(tmp)
        benchmark = root / "benchmarks/factory-v0.19/expected/summary.json"
        if benchmark.exists():
            results.append(
                _run_check(
                    "benchmark-v19 --check-expected",
                    [
                        sys.executable,
                        "-m",
                        "fabline",
                        "benchmark-v19",
                        "--out",
                        str(tmp_path / "benchmark-v19"),
                        "--check-expected",
                        str(benchmark),
                    ],
                    root=root,
                    timeout=max(timeout, 1800),
                )
            )
        else:
            results.append(
                Result(
                    "benchmark-v19 --check-expected",
                    "SKIP",
                    detail="expected summary not present",
                )
            )
        exporter = root / "scripts/export_public.py"
        if exporter.exists():
            results.append(
                _run_check(
                    "public export/scrub",
                    [
                        sys.executable,
                        str(exporter),
                        str(tmp_path / "public"),
                    ],
                    root=root,
                    timeout=max(timeout, 600),
                )
            )
        else:
            results.append(
                Result(
                    "public export/scrub",
                    "SKIP",
                    detail="export script not present",
                )
            )
    return results


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Read-only quick audit checks for FABLINE"
    )
    parser.add_argument(
        "--full",
        action="store_true",
        help="also run benchmark expected-summary and public export gates",
    )
    parser.add_argument(
        "--verbose", action="store_true", help="show output for passing checks"
    )
    parser.add_argument(
        "--timeout",
        type=int,
        default=600,
        help="per-command timeout in seconds (default: 600)",
    )
    parser.add_argument(
        "--skip-tests", action="store_true", help="skip pytest"
    )
    parser.add_argument(
        "--skip-ruff", action="store_true", help="skip ruff"
    )
    parser.add_argument(
        "--skip-mypy", action="store_true", help="skip mypy"
    )
    parser.add_argument(
        "--skip-smoke", action="store_true", help="skip smoke"
    )
    parser.add_argument(
        "--skip-links", action="store_true", help="skip link check"
    )
    parser.add_argument(
        "--skip-cli", action="store_true", help="skip CLI --help sweep"
    )
    parser.add_argument(
        "--list-checks",
        action="store_true",
        help="print the planned checks without running them",
    )
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    root = Path.cwd()
    if args.list_checks:
        for line in (
            "git diff --check",
            "ruff check src tests scripts",
            "mypy src",
            "pytest -q",
            "fabline smoke --ticks 200",
            "markdown/HTML link scan",
            "CLI --help sweep from AGENTS.md",
            "with --full: benchmark-v19 --check-expected",
            "with --full: scripts/export_public.py to a temp directory",
        ):
            print(line)
        return 0

    commit, dirty, status = _git_info(root)
    print("FABLINE quick audit")
    print(f"root: {root}")
    print(f"commit: {commit}")
    print(f"worktree: {'dirty (' + str(dirty) + ' files)' if dirty else 'clean'}")
    print(f"python: {sys.version.split()[0]}")
    print()

    results: list[Result] = []
    if dirty:
        results.append(
            Result(
                "worktree clean",
                "WARN",
                detail=status[:400],
            )
        )
    else:
        results.append(Result("worktree clean", "PASS"))

    results.append(
        _run_check(
            "git diff --check",
            ["git", "diff", "--check"],
            root=root,
            timeout=60,
        )
    )
    results.append(
        _run_check(
            "ruff",
            [sys.executable, "-m", "ruff", "check", "src", "tests", "scripts"],
            root=root,
            timeout=args.timeout,
            skip=args.skip_ruff,
            verbose=args.verbose,
        )
    )
    results.append(
        _run_check(
            "mypy",
            [sys.executable, "-m", "mypy", "src"],
            root=root,
            timeout=args.timeout,
            skip=args.skip_mypy,
            verbose=args.verbose,
        )
    )
    results.append(
        _run_check(
            "pytest",
            [sys.executable, "-m", "pytest", "-q"],
            root=root,
            timeout=max(args.timeout, 3600),
            skip=args.skip_tests,
            verbose=args.verbose,
        )
    )
    results.append(
        _run_check(
            "smoke",
            [sys.executable, "-m", "fabline", "smoke", "--ticks", "200"],
            root=root,
            timeout=args.timeout,
            skip=args.skip_smoke,
            verbose=args.verbose,
        )
    )
    if args.skip_links:
        results.append(Result("links", "SKIP"))
    else:
        results.append(_check_links(root))
    if args.skip_cli:
        results.append(Result("cli help", "SKIP"))
    else:
        results.append(_check_cli(root, timeout=30))
    if args.full:
        results.extend(_run_full_checks(root, timeout=args.timeout))

    print(f"{'CHECK':<44} {'RESULT':<6} {'TIME':>7}  DETAIL")
    for result in results:
        print(
            f"{result.name:<44} {result.status:<6} "
            f"{result.seconds:>6.1f}s  {result.detail.splitlines()[0] if result.detail else ''}"
        )
        if result.detail and len(result.detail.splitlines()) > 1:
            for line in result.detail.splitlines()[1:]:
                print(f"{'':>60}{line}")
    failures = [result for result in results if result.status == "FAIL"]
    warnings = [result for result in results if result.status == "WARN"]
    print()
    print(
        f"summary: {len(results)} checks, "
        f"{len(failures)} failed, {len(warnings)} warning(s)"
    )
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
