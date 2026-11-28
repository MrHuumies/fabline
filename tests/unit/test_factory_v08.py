from __future__ import annotations

from pathlib import Path

from fabline.harness.factory_v08 import (
    FactoryV08Config,
    build_expected_summary,
    run_factory_v08,
)
from fabline.harness.pomdp_maintenance import POMDPMaintenanceSuiteConfig
from fabline.harness.stochastic_fault import StochasticFaultConfig


def test_factory_v08_smoke(tmp_path: Path) -> None:
    config = FactoryV08Config(
        detection=StochasticFaultConfig(
            episodes=12,
            seed_start=60_300,
            horizon=20,
            window=3,
        ),
        pomdp=POMDPMaintenanceSuiteConfig(
            test_seeds=(64_020, 64_021),
            validation_seeds=(64_120, 64_121),
            train_seeds=(64_220, 64_221),
            q_episodes=2,
            particles=50,
            sensor_thresholds=(0.60, 0.70),
            periods=(6, 8),
            pf_thresholds=(0.45, 0.50),
        ),
    )
    result = run_factory_v08(tmp_path, config)
    assert result["benchmark"] == "factory-v0.8"
    assert result["status"] == "frozen"
    assert "stochastic-fault-detection" in result["tasks"]
    assert "pomdp-maintenance" in result["tasks"]
    summary = build_expected_summary(result)
    assert summary["tasks"]["stochastic-fault-detection"]["samples"] > 0
    assert summary["tasks"]["pomdp-maintenance"]["gates"]["H1_hidden_view"] is True
    assert (tmp_path / "factory_v08_results.json").exists()
    assert (tmp_path / "factory_v08_report.md").exists()
