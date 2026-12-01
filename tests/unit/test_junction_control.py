from __future__ import annotations

import pytest

from fabline.env.junction_control import (
    COMMIT_INDEX,
    JunctionControlConfig,
    JunctionControlEnv,
    build_action_for,
)
from fabline.harness.junction_control_audit import (
    JUNCTION_CONTROL_EXPERIMENT,
    SPLIT_ASSIGNMENT,
    JunctionControlAuditConfig,
    run_junction_control_audit,
    run_scripted,
)
from fabline.worlds.factory import EntityType


def test_control_env_shapes_and_scripted_ceiling() -> None:
    env = JunctionControlEnv(JunctionControlConfig(ticks=500))
    observation = env.reset()
    assert observation.shape == (39,)
    assert env.action_mask().shape == (25,)
    assert env.action_mask()[COMMIT_INDEX]
    reward, info = run_scripted(
        SPLIT_ASSIGNMENT,
        [0, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12],
        JunctionControlAuditConfig(ticks=500),
    )
    assert reward == 36.0
    assert info["builds"] == 12


def test_control_env_build_and_commit() -> None:
    env = JunctionControlEnv(JunctionControlConfig(ticks=500))
    env.reset()
    action = build_action_for(0, EntityType.MINER)
    _, reward, done, info = env.step(action)
    assert reward == 0.0
    assert done is False
    assert info["builds"] == 1
    _, reward, done, info = env.step(COMMIT_INDEX)
    assert done is True
    assert reward >= 0.0
    assert "state_hash" in info


def test_control_audit_gates() -> None:
    report = run_junction_control_audit(
        JunctionControlAuditConfig(ticks=500, random_episodes=50)
    )
    assert report["experiment"] == JUNCTION_CONTROL_EXPERIMENT
    assert report["positive"] is True
    for gate in report["gates"].values():
        assert gate is True
    assert report["scripted"]["split_merge"]["reward"] == 36.0
    assert report["scripted"]["linear"]["reward"] == 26.0
    assert report["random"]["mean_reward"] < 26.0
    assert report["random"]["max_reward"] == 36.0


def test_control_config_validation() -> None:
    with pytest.raises(ValueError, match="ticks"):
        JunctionControlConfig(ticks=0)
    with pytest.raises(ValueError, match="max_builds"):
        JunctionControlConfig(max_builds=0)
