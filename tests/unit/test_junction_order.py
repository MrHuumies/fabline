from __future__ import annotations

import pytest

from fabline.harness.junction_control_audit import (
    LINEAR_ASSIGNMENT,
    SPLIT_ASSIGNMENT,
)
from fabline.harness.junction_order_audit import (
    JUNCTION_ORDER_EXPERIMENT,
    LINEAR_FLOW,
    SPLIT_FLOW,
    SPLIT_REVERSE,
    JunctionOrderAuditConfig,
    run_junction_order_audit,
    run_scripted,
)


def test_default_parity_with_interval_zero() -> None:
    config = JunctionOrderAuditConfig(build_interval=0)
    split, _ = run_scripted(SPLIT_ASSIGNMENT, SPLIT_FLOW, config)
    linear, _ = run_scripted(LINEAR_ASSIGNMENT, LINEAR_FLOW, config)
    assert split == 36.0
    assert linear == 26.0


def test_order_audit_gates() -> None:
    report = run_junction_order_audit(JunctionOrderAuditConfig())
    assert report["experiment"] == JUNCTION_ORDER_EXPERIMENT
    assert report["positive"] is True
    for gate in report["gates"].values():
        assert gate is True
    assert report["scripted"]["split_flow"]["reward"] == 31.0
    assert report["scripted"]["split_reverse"]["reward"] == 28.0
    assert report["random"]["max"] < report["scripted"]["split_flow"]["reward"]


def test_order_config_validation() -> None:
    with pytest.raises(ValueError, match="ticks"):
        JunctionOrderAuditConfig(ticks=0)
    with pytest.raises(ValueError, match="build_interval"):
        JunctionOrderAuditConfig(build_interval=500)
    with pytest.raises(ValueError, match="random_episodes"):
        JunctionOrderAuditConfig(random_episodes=0)


def test_order_effect_is_deterministic() -> None:
    config = JunctionOrderAuditConfig()
    first, first_info = run_scripted(SPLIT_ASSIGNMENT, SPLIT_FLOW, config)
    second, second_info = run_scripted(SPLIT_ASSIGNMENT, SPLIT_REVERSE, config)
    repeat, repeat_info = run_scripted(SPLIT_ASSIGNMENT, SPLIT_FLOW, config)
    assert first > second
    assert repeat == first
    assert repeat_info["state_hash"] == first_info["state_hash"]
