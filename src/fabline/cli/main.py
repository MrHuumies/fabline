"""The ``fabline`` command line."""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import replace
from pathlib import Path

from fabline import __version__
from fabline.cli.browser import (
    find_replays,
    find_task_cards,
    format_replay_table,
    format_task_card_table,
    read_task_card,
    resolve_task_card,
    summarize_replay,
)
from fabline.cli.wizard import run_wizard
from fabline.env.assembly import AssemblyControlConfig
from fabline.env.contract_board import ContractBoardConfig, ContractBoardEnv
from fabline.env.control import ControlConfig
from fabline.env.crew_communication import CrewCommConfig
from fabline.env.crew_replan import CrewReplanConfig
from fabline.env.crew_schedule import CrewScheduleConfig
from fabline.env.crew_shared_local import (
    SharedLocalCrewConfig,
)
from fabline.env.crew_shared_report import (
    SharedReportCrewConfig,
)
from fabline.env.crew_shared_sequential import (
    SharedSequentialCrewConfig,
)
from fabline.env.fault_power import FaultPowerConfig
from fabline.env.fault_recovery import FaultRecoveryConfig
from fabline.env.multi_crew import MultiCrewConfig
from fabline.env.order_arrival import OrderArrivalConfig
from fabline.env.orders import OrderConfig, OrderControlConfig
from fabline.env.pomdp_maintenance import POMDPMaintenanceConfig
from fabline.env.power_allocation import PowerAllocationConfig
from fabline.env.preventive_fault import PreventiveFaultConfig
from fabline.env.preventive_threshold import ThresholdConfig
from fabline.env.preventive_wire import PreventiveWireConfig
from fabline.env.production_mix import ProductionMixConfig
from fabline.env.recipe import RecipeEnvConfig
from fabline.env.sequential_crew import SequentialCrewConfig
from fabline.env.three_crew_replan import ThreeCrewReplanConfig
from fabline.env.wire_repair import WireRepairConfig
from fabline.harness.active_intervention import (
    ActiveInterventionConfig,
    run_active_intervention,
    write_active_intervention_report,
)
from fabline.harness.active_learned import (
    ActiveLearnedConfig,
    run_active_learned,
    write_active_learned_report,
)
from fabline.harness.active_scale import (
    ActiveScaleConfig,
    run_active_scale,
    write_active_scale_report,
)
from fabline.harness.active_scale_voi import (
    ActiveScaleVOIConfig,
    run_active_scale_voi,
    write_active_scale_voi_report,
)
from fabline.harness.active_voi import (
    ActiveVOIConfig,
    run_active_voi,
    write_active_voi_report,
)
from fabline.harness.assembly_bom import (
    AssemblyBOMConfig,
    run_assembly_bom,
    write_assembly_bom_report,
)
from fabline.harness.assembly_control import (
    run_assembly_control,
    write_assembly_control_report,
)
from fabline.harness.assembly_intervention import (
    AssemblyInterventionConfig,
    run_assembly_intervention,
    write_assembly_intervention_report,
)
from fabline.harness.assembly_planning import (
    AssemblyPlanningConfig,
    run_assembly_planning,
    write_assembly_planning_report,
)
from fabline.harness.assembly_suite import (
    AssemblySuiteConfig,
    compare_assembly_expected,
    run_assembly_suite,
)
from fabline.harness.assembly_suite import (
    build_expected_summary as build_assembly_expected,
)
from fabline.harness.causal_intervention import (
    CausalConfig,
    run_causal,
    write_causal_report,
)
from fabline.harness.contract_board import run_contract_board, write_board_report
from fabline.harness.coverage_suite import (
    CoverageSuiteConfig,
    compare_coverage_expected,
    run_coverage_suite,
)
from fabline.harness.coverage_suite import (
    build_expected_summary as build_coverage_expected,
)
from fabline.harness.crew_assignment_bc import (
    CrewAssignmentBCConfig,
    run_crew_assignment_bc,
    write_crew_assignment_bc_report,
)
from fabline.harness.crew_budget import (
    run_crew_budget,
    write_crew_budget_report,
)
from fabline.harness.crew_communication import (
    communication_gates,
    run_crew_communication,
    write_crew_communication_report,
)
from fabline.harness.crew_decentralized import (
    run_decentralized,
    run_decentralized_compact,
    run_decentralized_ctde,
    write_decentralized_compact_report,
    write_decentralized_ctde_report,
    write_decentralized_report,
)
from fabline.harness.crew_joint_bc import (
    CrewJointBCConfig,
    run_crew_joint_bc,
    write_crew_joint_bc_report,
)
from fabline.harness.crew_layout_ensemble import (
    run_crew_layout_ensemble,
    write_crew_layout_ensemble_report,
)
from fabline.harness.crew_layout_q import (
    run_crew_layout_q,
    write_crew_layout_q_report,
)
from fabline.harness.crew_multi_orphan import (
    run_crew_multi_orphan,
    write_crew_multi_orphan_report,
)
from fabline.harness.crew_private import (
    run_crew_private,
    write_crew_private_report,
)
from fabline.harness.crew_ranker import (
    CrewRankerConfig,
    run_crew_ranker,
    write_crew_ranker_report,
)
from fabline.harness.crew_replacement import (
    run_crew_replacement,
    write_crew_replacement_report,
)
from fabline.harness.crew_replan import (
    run_crew_replan,
    write_crew_replan_report,
)
from fabline.harness.crew_schedule import (
    run_crew_schedule,
    write_crew_report,
)
from fabline.harness.crew_shared_assignment import (
    SharedAssignmentConfig,
    run_shared_assignment,
    write_shared_assignment_report,
)
from fabline.harness.crew_shared_bc import (
    SharedBCConfig,
    run_shared_bc,
    write_shared_bc_report,
)
from fabline.harness.crew_shared_critic import (
    SharedCriticConfig,
    run_shared_critic,
    write_shared_critic_report,
)
from fabline.harness.crew_shared_local import (
    run_shared_local,
    write_shared_local_report,
)
from fabline.harness.crew_shared_local_assignment import (
    SharedLocalAssignmentConfig,
    run_shared_local_assignment,
    write_shared_local_assignment_report,
)
from fabline.harness.crew_shared_local_movement import (
    SharedLocalMovementConfig,
    run_shared_local_movement,
    write_shared_local_movement_report,
)
from fabline.harness.crew_shared_movement import (
    SharedMovementConfig,
    run_shared_movement,
    write_shared_movement_report,
)
from fabline.harness.crew_shared_report import (
    run_shared_report,
    write_shared_report_report,
)
from fabline.harness.crew_shared_reporter import (
    SharedReporterConfig,
    run_shared_reporter,
    write_shared_reporter_report,
)
from fabline.harness.crew_shared_sequential import (
    run_shared_sequential,
    write_shared_sequential_report,
)
from fabline.harness.crew_shared_slot import (
    SharedSlotConfig,
    run_shared_slot,
    write_shared_slot_report,
)
from fabline.harness.crew_shared_stability import (
    SHARED_STABILITY_SEEDS,
    SharedStabilityConfig,
    run_shared_stability,
    write_shared_stability_report,
)
from fabline.harness.crew_terrain import (
    CrewTerrainConfig,
    run_crew_terrain,
    write_crew_terrain_report,
)
from fabline.harness.crew_three import (
    run_three_crew,
    write_three_crew_report,
)
from fabline.harness.crew_three_replan import (
    run_three_crew_replan,
    write_three_crew_replan_report,
)
from fabline.harness.crew_visibility import (
    run_crew_visibility,
    write_crew_visibility_report,
)
from fabline.harness.data import load_dataset
from fabline.harness.drone_bc import (
    DroneBCConfig,
    run_drone_bc,
    write_drone_bc_report,
)
from fabline.harness.drone_benchmark import (
    build_drone_v01_expected_summary,
    compare_drone_expected_summary,
    run_drone_v01,
    write_drone_v01_report,
)
from fabline.harness.drone_benchmark_v02 import (
    build_drone_v02_expected_summary,
    compare_drone_v02_expected_summary,
    run_drone_v02,
    write_drone_v02_report,
)
from fabline.harness.drone_block import (
    DroneBlockConfig,
    run_drone_block,
    write_drone_block_report,
)
from fabline.harness.drone_block_bc import (
    DroneBlockBCConfig,
    run_drone_block_bc,
    write_drone_block_bc_report,
)
from fabline.harness.drone_bouncing_delay_speed_grid import (
    DroneBouncingDelaySpeedGridConfig,
    run_drone_bouncing_delay_speed_grid,
    write_drone_bouncing_delay_speed_grid_report,
)
from fabline.harness.drone_bouncing_dense_bc import (
    DroneBouncingDenseBCConfig,
    run_drone_bouncing_dense_bc,
    write_drone_bouncing_dense_bc_report,
)
from fabline.harness.drone_bouncing_multispeed_bc import (
    DroneBouncingMultiSpeedBCConfig,
    run_drone_bouncing_multispeed_bc,
    write_drone_bouncing_multispeed_bc_report,
)
from fabline.harness.drone_bouncing_report import (
    DroneBouncingReportConfig,
    run_drone_bouncing_report,
    write_drone_bouncing_report_report,
)
from fabline.harness.drone_bouncing_report_bc import (
    DroneBouncingReportBCConfig,
    run_drone_bouncing_report_bc,
    write_drone_bouncing_report_bc_report,
)
from fabline.harness.drone_bouncing_speed_bc import (
    DroneBouncingSpeedBCConfig,
    run_drone_bouncing_speed_bc,
    write_drone_bouncing_speed_bc_report,
)
from fabline.harness.drone_bouncing_speed_sweep import (
    DroneBouncingSpeedSweepConfig,
    run_drone_bouncing_speed_sweep,
    write_drone_bouncing_speed_sweep_report,
)
from fabline.harness.drone_collision_crossing import (
    DroneCollisionCrossingConfig,
    run_drone_collision_crossing,
    write_drone_collision_crossing_report,
)
from fabline.harness.drone_collision_crossing_local_bc import (
    DroneCollisionCrossingLocalBCConfig,
    run_drone_collision_crossing_local_bc,
    write_drone_collision_crossing_local_bc_report,
)
from fabline.harness.drone_collision_swap import (
    DroneCollisionSwapConfig,
    run_drone_collision_swap,
    write_drone_collision_swap_report,
)
from fabline.harness.drone_collision_swap_radius_sweep import (
    DroneCollisionSwapRadiusSweepConfig,
    run_drone_collision_swap_radius_sweep,
    write_drone_collision_swap_radius_sweep_report,
)
from fabline.harness.drone_control_dynamics import (
    DroneControlDynamicsConfig,
    run_drone_control_dynamics,
    write_drone_control_dynamics_report,
)
from fabline.harness.drone_corridor_swap import (
    DroneCorridorSwapConfig,
    run_drone_corridor_swap,
    write_drone_corridor_swap_report,
)
from fabline.harness.drone_corridor_swap_coverage import (
    DroneCorridorSwapCoverageConfig,
    run_drone_corridor_swap_coverage,
    write_drone_corridor_swap_coverage_report,
)
from fabline.harness.drone_corridor_swap_local_bc import (
    DroneCorridorSwapLocalBCConfig,
    run_drone_corridor_swap_local_bc,
    write_drone_corridor_swap_local_bc_report,
)
from fabline.harness.drone_corridor_swap_robustness import (
    DroneCorridorSwapRobustnessConfig,
    run_drone_corridor_swap_robustness,
    write_drone_corridor_swap_robustness_report,
)
from fabline.harness.drone_crossing_swap import (
    DroneCrossingSwapConfig,
    run_drone_crossing_swap,
    write_drone_crossing_swap_report,
)
from fabline.harness.drone_crossing_swap_bc import (
    DroneCrossingSwapBCConfig,
    run_drone_crossing_swap_bc,
    write_drone_crossing_swap_bc_report,
)
from fabline.harness.drone_crossing_swap_coverage import (
    DroneCrossingSwapCoverageConfig,
    run_drone_crossing_swap_coverage,
    write_drone_crossing_swap_coverage_report,
)
from fabline.harness.drone_crossing_swap_geometry_range import (
    DroneCrossingSwapGeometryRangeConfig,
    run_drone_crossing_swap_geometry_range,
    write_drone_crossing_swap_geometry_range_report,
)
from fabline.harness.drone_crossing_swap_local_bc import (
    DroneCrossingSwapLocalBCConfig,
    run_drone_crossing_swap_local_bc,
    write_drone_crossing_swap_local_bc_report,
)
from fabline.harness.drone_crossing_swap_local_robustness import (
    DroneCrossingSwapLocalRobustnessConfig,
    run_drone_crossing_swap_local_robustness,
    write_drone_crossing_swap_local_robustness_report,
)
from fabline.harness.drone_crossing_swap_range_augmented import (
    DroneCrossingSwapRangeAugmentedConfig,
    run_drone_crossing_swap_range_augmented,
    write_drone_crossing_swap_range_augmented_report,
)
from fabline.harness.drone_crossing_swap_robustness import (
    DroneCrossingSwapRobustnessConfig,
    run_drone_crossing_swap_robustness,
    write_drone_crossing_swap_robustness_report,
)
from fabline.harness.drone_crossing_swap_sensor_sweep import (
    DroneCrossingSwapSensorSweepConfig,
    run_drone_crossing_swap_sensor_sweep,
    write_drone_crossing_swap_sensor_sweep_report,
)
from fabline.harness.drone_crossing_swap_threshold_sweep import (
    DroneCrossingSwapThresholdSweepConfig,
    run_drone_crossing_swap_threshold_sweep,
    write_drone_crossing_swap_threshold_sweep_report,
)
from fabline.harness.drone_event_dynamics import (
    DroneEventDynamicsConfig,
    run_drone_event_dynamics,
    write_drone_event_dynamics_report,
)
from fabline.harness.drone_formation_convoy import (
    DroneFormationConvoyConfig,
    run_drone_formation_convoy,
    write_drone_formation_convoy_report,
)
from fabline.harness.drone_formation_convoy_coverage import (
    DroneFormationConvoyCoverageConfig,
    run_drone_formation_convoy_coverage,
    write_drone_formation_convoy_coverage_report,
)
from fabline.harness.drone_formation_convoy_delay import (
    DroneFormationConvoyDelayConfig,
    run_drone_formation_convoy_delay,
    write_drone_formation_convoy_delay_report,
)
from fabline.harness.drone_formation_convoy_local_bc import (
    DroneFormationConvoyLocalBCConfig,
    run_drone_formation_convoy_local_bc,
    write_drone_formation_convoy_local_bc_report,
)
from fabline.harness.drone_formation_convoy_noise import (
    DroneFormationConvoyNoiseConfig,
    run_drone_formation_convoy_noise,
    write_drone_formation_convoy_noise_report,
)
from fabline.harness.drone_formation_convoy_noise_history import (
    DroneFormationConvoyNoiseHistoryConfig,
    run_drone_formation_convoy_noise_history,
    write_drone_formation_convoy_noise_history_report,
)
from fabline.harness.drone_formation_convoy_robustness import (
    DroneFormationConvoyRobustnessConfig,
    run_drone_formation_convoy_robustness,
    write_drone_formation_convoy_robustness_report,
)
from fabline.harness.drone_gap import (
    DroneGapConfig,
    run_drone_gap,
    write_drone_gap_report,
)
from fabline.harness.drone_gap_bc import (
    DroneGapBCConfig,
    run_drone_gap_bc,
    write_drone_gap_bc_report,
)
from fabline.harness.drone_local import (
    DroneLocalConfig,
    run_drone_local,
    write_drone_local_report,
)
from fabline.harness.drone_moving_delay_bc import (
    DroneMovingDelayBCConfig,
    run_drone_moving_delay_bc,
    write_drone_moving_delay_bc_report,
)
from fabline.harness.drone_moving_delay_regime import (
    DroneMovingDelayRegimeConfig,
    run_drone_moving_delay_regime,
    write_drone_moving_delay_regime_report,
)
from fabline.harness.drone_moving_delay_sweep import (
    DroneMovingDelaySweepConfig,
    run_drone_moving_delay_sweep,
    write_drone_moving_delay_sweep_report,
)
from fabline.harness.drone_moving_formation import (
    DroneMovingFormationConfig,
    run_drone_moving_formation,
    write_drone_moving_formation_report,
)
from fabline.harness.drone_moving_formation_coverage import (
    DroneMovingFormationCoverageConfig,
    run_drone_moving_formation_coverage,
    write_drone_moving_formation_coverage_report,
)
from fabline.harness.drone_moving_formation_delay import (
    DroneMovingFormationDelayConfig,
    run_drone_moving_formation_delay,
    write_drone_moving_formation_delay_report,
)
from fabline.harness.drone_moving_formation_delay_coverage import (
    DroneMovingFormationDelayCoverageConfig,
    run_drone_moving_formation_delay_coverage,
    write_drone_moving_formation_delay_coverage_report,
)
from fabline.harness.drone_moving_formation_flight_log import (
    DroneMovingFormationFlightLogConfig,
    run_drone_moving_formation_flight_log,
    write_drone_moving_formation_flight_log_report,
)
from fabline.harness.drone_moving_formation_flight_log_coverage import (
    DroneMovingFormationFlightLogCoverageConfig,
    run_drone_moving_formation_flight_log_coverage,
    write_drone_moving_formation_flight_log_coverage_report,
)
from fabline.harness.drone_moving_formation_flight_log_coverage_reverse import (
    DroneMovingFormationFlightLogCoverageReverseConfig,
    run_drone_moving_formation_flight_log_coverage_reverse,
    write_drone_moving_formation_flight_log_coverage_reverse_report,
)
from fabline.harness.drone_moving_formation_flight_log_coverage_scale import (
    DroneMovingFormationFlightLogCoverageScaleConfig,
    run_drone_moving_formation_flight_log_coverage_scale,
    write_drone_moving_formation_flight_log_coverage_scale_report,
)
from fabline.harness.drone_moving_formation_local_bc import (
    DroneMovingFormationLocalBCConfig,
    run_drone_moving_formation_local_bc,
    write_drone_moving_formation_local_bc_report,
)
from fabline.harness.drone_moving_formation_noise import (
    DroneMovingFormationNoiseConfig,
    run_drone_moving_formation_noise,
    write_drone_moving_formation_noise_report,
)
from fabline.harness.drone_moving_formation_noise_coverage import (
    DroneMovingFormationNoiseCoverageConfig,
    run_drone_moving_formation_noise_coverage,
    write_drone_moving_formation_noise_coverage_report,
)
from fabline.harness.drone_moving_formation_robustness import (
    DroneMovingFormationRobustnessConfig,
    run_drone_moving_formation_robustness,
    write_drone_moving_formation_robustness_report,
)
from fabline.harness.drone_moving_formation_velocity import (
    DroneMovingFormationVelocityConfig,
    run_drone_moving_formation_velocity,
    write_drone_moving_formation_velocity_report,
)
from fabline.harness.drone_moving_formation_velocity_coverage import (
    DroneMovingFormationVelocityCoverageConfig,
    run_drone_moving_formation_velocity_coverage,
    write_drone_moving_formation_velocity_coverage_report,
)
from fabline.harness.drone_moving_formation_wind import (
    DroneMovingFormationWindConfig,
    run_drone_moving_formation_wind,
    write_drone_moving_formation_wind_report,
)
from fabline.harness.drone_moving_report import (
    DroneMovingReportConfig,
    run_drone_moving_report,
    write_drone_moving_report_report,
)
from fabline.harness.drone_moving_report_bc import (
    DroneMovingReportBCConfig,
    run_drone_moving_report_bc,
    write_drone_moving_report_bc_report,
)
from fabline.harness.drone_multitarget import (
    DroneMultiTargetConfig,
    run_drone_multitarget,
    write_drone_multitarget_report,
)
from fabline.harness.drone_multitarget_bc import (
    DroneMultiTargetBCConfig,
    run_drone_multitarget_bc,
    write_drone_multitarget_bc_report,
)
from fabline.harness.drone_multiwind_search import (
    DroneMultiWindConfig,
    run_drone_multiwind_search,
    write_drone_multiwind_search_report,
)
from fabline.harness.drone_noisy_partial_report import (
    DroneNoisyPartialReportConfig,
    run_drone_noisy_partial_report,
    write_drone_noisy_partial_report_report,
)
from fabline.harness.drone_noisy_partial_report_bc import (
    DroneNoisyPartialReportBCConfig,
    run_drone_noisy_partial_report_bc,
    write_drone_noisy_partial_report_bc_report,
)
from fabline.harness.drone_noisy_partial_report_gru_bc import (
    DroneNoisyPartialReportGRUConfig,
    run_drone_noisy_partial_report_gru_bc,
    write_drone_noisy_partial_report_gru_bc_report,
)
from fabline.harness.drone_online_gru import (
    DroneOnlineGRUConfig,
    run_drone_online_gru,
    write_drone_online_gru_report,
)
from fabline.harness.drone_partial_report import (
    DronePartialReportConfig,
    run_drone_partial_report,
    write_drone_partial_report_report,
)
from fabline.harness.drone_partial_report_bc import (
    DronePartialReportBCConfig,
    run_drone_partial_report_bc,
    write_drone_partial_report_bc_report,
)
from fabline.harness.drone_random_search import (
    DroneRandomSearchConfig,
    run_drone_random_search,
    write_drone_random_search_report,
)
from fabline.harness.drone_random_search_bc import (
    DroneRandomSearchBCConfig,
    run_drone_random_search_bc,
    write_drone_random_search_bc_report,
)
from fabline.harness.drone_random_search_frame_bc import (
    DroneRandomSearchFrameBCConfig,
    run_drone_random_search_frame_bc,
    write_drone_random_search_frame_bc_report,
)
from fabline.harness.drone_random_search_gru_bc import (
    DroneRandomSearchGRUConfig,
    run_drone_random_search_gru_bc,
    write_drone_random_search_gru_bc_report,
)
from fabline.harness.drone_report import (
    DroneReportConfig,
    run_drone_report,
    write_drone_report_report,
)
from fabline.harness.drone_report_bc import (
    DroneReportBCConfig,
    run_drone_report_bc,
    write_drone_report_bc_report,
)
from fabline.harness.drone_report_precision import (
    DroneReportPrecisionConfig,
    run_drone_report_precision,
    write_drone_report_precision_report,
)
from fabline.harness.drone_report_precision_leak_sweep import (
    DroneReportPrecisionLeakSweepConfig,
    run_drone_report_precision_leak_sweep,
    write_drone_report_precision_leak_sweep_report,
)
from fabline.harness.drone_report_precision_noise import (
    DroneReportPrecisionNoiseConfig,
    run_drone_report_precision_noise,
    write_drone_report_precision_noise_report,
)
from fabline.harness.drone_report_precision_threshold_sweep import (
    DroneReportPrecisionThresholdSweepConfig,
    run_drone_report_precision_threshold_sweep,
    write_drone_report_precision_threshold_sweep_report,
)
from fabline.harness.drone_report_precision_validation_calibration import (
    DroneReportPrecisionValidationConfig,
    run_drone_report_precision_validation_calibration,
    write_drone_report_precision_validation_report,
)
from fabline.harness.drone_search import (
    DroneSearchConfig,
    run_drone_search,
    write_drone_search_report,
)
from fabline.harness.drone_waypoint import (
    DroneWaypointConfig,
    run_drone_waypoint,
    write_drone_waypoint_report,
)
from fabline.harness.drone_wind_search import (
    DroneWindSearchConfig,
    run_drone_wind_search,
    write_drone_wind_search_report,
)
from fabline.harness.edge_recovery import (
    EdgeRecoveryConfig,
    run_edge_recovery,
    write_edge_recovery_report,
)
from fabline.harness.efficiency import (
    EfficiencyConfig,
    run_efficiency,
    write_efficiency_report,
)
from fabline.harness.factory_v02 import (
    FactoryV02Config,
    build_expected_summary,
    compare_expected_summary,
    run_factory_v02,
    write_expected_summary,
    write_factory_v02_report,
)
from fabline.harness.factory_v03 import (
    FactoryV03Config,
    run_factory_v03,
    write_factory_v03_report,
)
from fabline.harness.factory_v03 import (
    build_expected_summary as build_v03_expected,
)
from fabline.harness.factory_v08 import (
    FactoryV08Config,
    run_factory_v08,
)
from fabline.harness.factory_v08 import (
    build_expected_summary as build_v08_expected,
)
from fabline.harness.fault_calibration import (
    FaultCalibrationConfig,
    run_fault_calibration,
    write_fault_calibration_report,
)
from fabline.harness.fault_power import (
    run_fault_power,
    write_fault_power_report,
)
from fabline.harness.fault_recovery import (
    run_fault_recovery,
    write_fault_recovery_report,
)
from fabline.harness.faults import run_fault_benchmark
from fabline.harness.generative_audit import (
    GenerativeAuditConfig,
    run_generative_audit,
    write_generative_audit_report,
)
from fabline.harness.hidden_count import (
    HiddenCountConfig,
    run_hidden_count,
    write_hidden_count_report,
)
from fabline.harness.hidden_count import (
    build_expected_summary as build_hidden_count_expected,
)
from fabline.harness.hidden_factor import (
    HiddenFactorConfig,
    run_hidden_factor,
    write_hidden_factor_report,
)
from fabline.harness.hidden_graph import (
    HiddenGraphConfig,
    run_hidden_graph,
    write_hidden_graph_report,
)
from fabline.harness.hidden_learned_residual import (
    HiddenLearnedResidualConfig,
    run_hidden_learned_residual,
    write_hidden_learned_residual_report,
)
from fabline.harness.hidden_node import (
    HiddenNodeConfig,
    run_hidden_node,
    write_hidden_node_report,
)
from fabline.harness.hidden_overlap import (
    HiddenOverlapConfig,
    run_hidden_overlap,
    write_hidden_overlap_report,
)
from fabline.harness.hidden_residual import (
    HiddenResidualConfig,
    run_hidden_residual,
    write_hidden_residual_report,
)
from fabline.harness.human_demos import (
    make_scripted_demos,
    train_human_bc,
    write_human_bc_report,
)
from fabline.harness.junction_audit import (
    JunctionAuditConfig,
    run_junction_audit,
    write_junction_audit_report,
)
from fabline.harness.junction_backpressure import (
    JunctionBackpressureConfig,
    run_junction_backpressure,
    write_junction_backpressure_report,
)
from fabline.harness.junction_control_audit import (
    JunctionControlAuditConfig,
    run_junction_control_audit,
    write_junction_control_report,
)
from fabline.harness.junction_order_audit import (
    JunctionOrderAuditConfig,
    run_junction_order_audit,
    write_junction_order_report,
)
from fabline.harness.junction_ranking import (
    run_junction_ranking_audit,
    write_junction_ranking_report,
)
from fabline.harness.junction_route import (
    run_junction_route,
    write_junction_route_report,
)
from fabline.harness.junction_search import (
    JunctionSearchConfig,
    run_junction_search_audit,
    write_junction_search_report,
)
from fabline.harness.junction_task import (
    JunctionTaskConfig,
    run_junction_task_audit,
    write_junction_task_report,
)
from fabline.harness.latent_cluster import (
    LatentClusterConfig,
    run_latent_cluster,
    write_latent_cluster_report,
)
from fabline.harness.latent_confounder import (
    LatentConfounderConfig,
    run_latent_confounder,
    write_latent_confounder_report,
)
from fabline.harness.latent_edge import (
    LatentEdgeConfig,
    run_latent_edge,
    write_latent_edge_report,
)
from fabline.harness.layout_action_neural import (
    LayoutActionNeuralConfig,
    run_layout_action_neural,
    write_layout_action_neural_report,
)
from fabline.harness.layout_actions import (
    LayoutActionAuditConfig,
    run_layout_action_audit,
    write_layout_action_report,
)
from fabline.harness.layout_conditional import (
    LayoutConditionalConfig,
    run_layout_conditional,
    write_layout_conditional_report,
)
from fabline.harness.layout_conditional_neural import (
    LayoutConditionalNeuralConfig,
    run_layout_conditional_neural,
    write_layout_conditional_neural_report,
)
from fabline.harness.layout_generation import (
    LayoutGenerationConfig,
    run_layout_generation_audit,
    write_layout_generation_report,
)
from fabline.harness.layout_grammar import (
    LayoutGrammarAuditConfig,
    run_layout_grammar_audit,
    write_layout_grammar_report,
)
from fabline.harness.layout_graph import (
    LayoutGraphConfig,
    run_layout_graph,
    write_layout_graph_report,
)
from fabline.harness.layout_gru import (
    LayoutGRUConfig,
    run_layout_gru,
    write_layout_gru_report,
)
from fabline.harness.layout_shift import (
    LayoutShiftConfig,
    run_layout_shift,
    write_layout_shift_report,
)
from fabline.harness.layout_structural import (
    LayoutStructuralConfig,
    run_layout_structural,
    write_layout_structural_report,
)
from fabline.harness.maintenance_calibration import (
    MaintenanceCalibrationConfig,
    run_maintenance_calibration,
    write_maintenance_calibration_report,
)
from fabline.harness.merge_composition import (
    MergeCompositionConfig,
    run_merge_composition,
    write_merge_composition_report,
)
from fabline.harness.merge_composition import (
    build_expected_summary as build_merge_expected,
)
from fabline.harness.merge_family import (
    MergeFamilyConfig,
    run_merge_family,
    write_merge_family_report,
)
from fabline.harness.merge_family import (
    build_expected_summary as build_family_expected,
)
from fabline.harness.multi_crew import (
    run_crew_robustness,
    run_multi_crew,
    write_crew_robustness_report,
    write_multi_crew_report,
)
from fabline.harness.order_arrival import (
    run_order_arrival,
    write_order_arrival_report,
)
from fabline.harness.order_control import (
    run_order_control,
    write_order_control_report,
)
from fabline.harness.order_planning import (
    OrderPlanningConfig,
    run_order_planning,
    write_order_planning_report,
)
from fabline.harness.order_rl import (
    OrderRLConfig,
    run_order_rl,
    write_order_rl_report,
)
from fabline.harness.partial_throughput import (
    PartialThroughputConfig,
    run_partial_throughput,
    write_partial_throughput_report,
)
from fabline.harness.planning_nonlinear import (
    NonlinearPlanningConfig,
    run_nonlinear_planning,
    write_nonlinear_planning_report,
)
from fabline.harness.planning_transition import (
    TransitionEnsembleConfig,
    TransitionPlanningConfig,
    run_transition_ensemble,
    run_transition_planning,
    run_transition_two_step,
    write_transition_ensemble_report,
    write_transition_planning_report,
    write_transition_two_step_report,
)
from fabline.harness.planning_triage import (
    TriagePlanningConfig,
    run_triage_planning,
    write_triage_planning_report,
)
from fabline.harness.pomdp_maintenance import (
    POMDPMaintenanceSuiteConfig,
    run_pomdp_maintenance,
    write_pomdp_maintenance_report,
)
from fabline.harness.pomdp_maintenance import (
    build_task_summary as build_pomdp_task_summary,
)
from fabline.harness.power import run_power_benchmark
from fabline.harness.power_allocation import (
    run_power_allocation,
    write_power_allocation_report,
)
from fabline.harness.preventive_fault import (
    run_preventive_fault,
    write_preventive_fault_report,
)
from fabline.harness.preventive_threshold import (
    run_threshold_selection,
    write_threshold_report,
)
from fabline.harness.preventive_wire import (
    run_preventive_wire,
    write_preventive_wire_report,
)
from fabline.harness.production_mix import (
    run_production_mix,
    write_production_mix_report,
)
from fabline.harness.recipe import run_recipe_choice, write_recipe_report
from fabline.harness.reliability_contract import (
    ReliabilityContractConfig,
    run_reliability_contract,
    write_reliability_contract_report,
)
from fabline.harness.root_cause import (
    RootCauseConfig,
    run_root_cause,
    write_root_cause_report,
)
from fabline.harness.runner import run_throughput_benchmark
from fabline.harness.sequential_crew import (
    build_expected_summary as build_sequential_expected_summary,
)
from fabline.harness.sequential_crew import (
    run_sequential_crew,
    sequential_gates,
    write_sequential_crew_report,
)
from fabline.harness.shared_suite import SharedSuiteConfig, run_shared_suite
from fabline.harness.spatial_v07 import (
    SpatialV07Config,
    run_spatial_v07,
)
from fabline.harness.spatial_v07 import (
    build_expected_summary as build_spatial_expected,
)
from fabline.harness.stochastic_fault import (
    StochasticFaultConfig,
    run_stochastic_fault,
    write_stochastic_fault_report,
)
from fabline.harness.suite import SuiteConfig, run_suite
from fabline.harness.wire_repair import (
    run_wire_repair,
    write_wire_repair_report,
)
from fabline.harness.wired_cascade import (
    WiredCascadeConfig,
    run_wired_cascade,
    write_wired_cascade_report,
)
from fabline.obs.base import build_observation
from fabline.record.replay import validate_replay
from fabline.record.writer import write_dataset
from fabline.tasks.meta import manifest_meta
from fabline.tasks.throughput import ThroughputConfig, ThroughputTask
from fabline.worlds.drone.config import DroneConfig
from fabline.worlds.drone.replay import DroneReplay
from fabline.worlds.drone.world import DroneWorld
from fabline.worlds.factory.config import FactoryConfig, load_config
from fabline.worlds.factory.faults import FaultConfig
from fabline.worlds.factory.power import PowerConfig
from fabline.worlds.factory.recipe import RecipeConfig
from fabline.worlds.factory.world import FactoryWorld


def cmd_drone_block(args: argparse.Namespace) -> int:
    seeds = tuple(int(value) for value in args.seeds.split(","))
    cfg = DroneBlockConfig(
        seeds=seeds,
        max_steps=args.max_steps,
        target_radius=args.target_radius,
        obstacle_center=(args.obstacle_x, args.obstacle_y),
        obstacle_radius=args.obstacle_radius,
        sensor_range=args.sensor_range,
        rays=args.rays,
        repulsion=args.repulsion,
    )
    report = run_drone_block(cfg)
    path = write_drone_block_report(args.out, report)
    print(
        json.dumps(
            {
                "report": str(path),
                "gates": report["gates"],
                "positive": report["positive"],
                "results": {
                    name: {
                        "score": row["mean_score"],
                        "success": row["success_rate"],
                        "collision": row["collision_rate"],
                        "steps": row["mean_steps"],
                    }
                    for name, row in report["results"].items()
                },
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_drone_block_bc(args: argparse.Namespace) -> int:
    seeds = tuple(int(value) for value in args.seeds.split(","))
    cfg = DroneBlockBCConfig(
        train_episodes=args.train_episodes,
        train_seed_start=args.train_seed_start,
        dagger_rounds=args.dagger_rounds,
        dagger_episodes=args.dagger_episodes,
        hidden=args.hidden,
        max_iter=args.max_iter,
        eval_seeds=seeds,
    )
    task = DroneBlockConfig(
        seeds=seeds,
        max_steps=args.max_steps,
        target_radius=args.target_radius,
        obstacle_center=(args.obstacle_x, args.obstacle_y),
        obstacle_radius=args.obstacle_radius,
        sensor_range=args.sensor_range,
        rays=args.rays,
        repulsion=args.repulsion,
    )
    report = run_drone_block_bc(cfg, task)
    path = write_drone_block_bc_report(args.out, report)
    print(
        json.dumps(
            {
                "report": str(path),
                "gates": report["gates"],
                "positive": report["positive"],
                "results": {
                    name: {
                        "score": row["mean_score"],
                        "success": row["success_rate"],
                        "collision": row["collision_rate"],
                        "steps": row["mean_steps"],
                    }
                    for name, row in report["results"].items()
                },
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_drone_gap(args: argparse.Namespace) -> int:
    seeds = tuple(int(value) for value in args.seeds.split(","))
    cfg = DroneGapConfig(
        seeds=seeds,
        max_steps=args.max_steps,
        target_radius=args.target_radius,
        wall_x=args.wall_x,
        gap_center=args.gap_center,
        gap_width=args.gap_width,
        obstacle_radius=args.obstacle_radius,
        obstacle_spacing=args.obstacle_spacing,
        sensor_range=args.sensor_range,
        rays=args.rays,
        repulsion=args.repulsion,
    )
    report = run_drone_gap(cfg)
    path = write_drone_gap_report(args.out, report)
    print(
        json.dumps(
            {
                "report": str(path),
                "gates": report["gates"],
                "positive": report["positive"],
                "results": {
                    name: {
                        "score": row["mean_score"],
                        "success": row["success_rate"],
                        "collision": row["collision_rate"],
                        "steps": row["mean_steps"],
                    }
                    for name, row in report["results"].items()
                },
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_drone_gap_bc(args: argparse.Namespace) -> int:
    seeds = tuple(int(value) for value in args.seeds.split(","))
    cfg = DroneGapBCConfig(
        train_episodes=args.train_episodes,
        train_seed_start=args.train_seed_start,
        dagger_rounds=args.dagger_rounds,
        dagger_episodes=args.dagger_episodes,
        hidden=args.hidden,
        max_iter=args.max_iter,
        eval_seeds=seeds,
    )
    task = DroneGapConfig(
        seeds=seeds,
        max_steps=args.max_steps,
        target_radius=args.target_radius,
        wall_x=args.wall_x,
        gap_center=args.gap_center,
        gap_width=args.gap_width,
        obstacle_radius=args.obstacle_radius,
        obstacle_spacing=args.obstacle_spacing,
        sensor_range=args.sensor_range,
        rays=args.rays,
        repulsion=args.repulsion,
    )
    report = run_drone_gap_bc(cfg, task)
    path = write_drone_gap_bc_report(args.out, report)
    print(
        json.dumps(
            {
                "report": str(path),
                "gates": report["gates"],
                "positive": report["positive"],
                "results": {
                    name: {
                        "score": row["mean_score"],
                        "success": row["success_rate"],
                        "collision": row["collision_rate"],
                        "steps": row["mean_steps"],
                    }
                    for name, row in report["results"].items()
                },
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_drone_multiwind_search(
    args: argparse.Namespace,
) -> int:
    seeds = tuple(int(value) for value in args.seeds.split(","))
    train_winds = tuple(
        (float(pair.split(":")[0]), float(pair.split(":")[1]))
        for pair in args.train_winds.split(",")
    )
    eval_winds = tuple(
        (float(pair.split(":")[0]), float(pair.split(":")[1]))
        for pair in args.eval_winds.split(",")
    )
    challenge = tuple(
        (float(pair.split(":")[0]), float(pair.split(":")[1]))
        for pair in args.challenge_winds.split(",")
    )
    cfg = DroneMultiWindConfig(
        seeds=seeds,
        train_winds=train_winds,
        eval_winds=eval_winds,
        direction_challenge=challenge,
        single_wind=(args.single_wind_x, args.single_wind_y),
        gate_direction_challenge=args.gate_direction_challenge,
        multi_bc_gate=args.multi_bc_gate,
        episodes_per_wind=args.episodes_per_wind,
        single_episodes=args.single_episodes,
        train_seed_start=args.train_seed_start,
        dagger_rounds=args.dagger_rounds,
        dagger_episodes_per_wind=args.dagger_episodes_per_wind,
        window=args.window,
        hidden=args.hidden,
        epochs=args.epochs,
        batch_size=args.batch_size,
        learning_rate=args.learning_rate,
        max_steps=args.max_steps,
    )
    report = run_drone_multiwind_search(cfg)
    path = write_drone_multiwind_search_report(args.out, report)
    print(
        json.dumps(
            {
                "report": str(path),
                "gates": report["gates"],
                "positive": report["positive"],
                "results": {
                    name: {
                        "score": row["mean_score"],
                        "success": row["success_rate"],
                        "collision": row["collision_rate"],
                        "steps": row["mean_steps"],
                    }
                    for name, row in report["results"].items()
                },
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_drone_online_gru(args: argparse.Namespace) -> int:
    seeds = tuple(int(value) for value in args.seeds.split(","))
    cfg = DroneOnlineGRUConfig(
        train_episodes=args.train_episodes,
        train_seed_start=args.train_seed_start,
        dagger_rounds=args.dagger_rounds,
        dagger_episodes=args.dagger_episodes,
        hidden=args.hidden,
        epochs=args.epochs,
        batch_size=args.batch_size,
        learning_rate=args.learning_rate,
        eval_seeds=seeds,
    )
    task = DroneRandomSearchConfig(
        seeds=seeds,
        max_steps=args.max_steps,
    )
    report = run_drone_online_gru(cfg, task)
    path = write_drone_online_gru_report(args.out, report)
    print(
        json.dumps(
            {
                "report": str(path),
                "gates": report["gates"],
                "positive": report["positive"],
                "results": {
                    name: {
                        "score": row["mean_score"],
                        "success": row["success_rate"],
                        "collision": row["collision_rate"],
                        "steps": row["mean_steps"],
                    }
                    for name, row in report["results"].items()
                },
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_drone_multitarget(args: argparse.Namespace) -> int:
    seeds = tuple(int(value) for value in args.seeds.split(","))
    cfg = DroneMultiTargetConfig(
        seeds=seeds,
        max_steps=args.max_steps,
        target_ys=(args.target_y1, args.target_y2),
        target_sensor_range=args.target_sensor_range,
    )
    report = run_drone_multitarget(cfg)
    path = write_drone_multitarget_report(args.out, report)
    print(
        json.dumps(
            {
                "report": str(path),
                "gates": report["gates"],
                "positive": report["positive"],
                "results": {
                    name: {
                        "score": row["mean_score"],
                        "success": row["success_rate"],
                        "collision": row["collision_rate"],
                        "steps": row["mean_steps"],
                    }
                    for name, row in report["results"].items()
                },
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_drone_multitarget_bc(args: argparse.Namespace) -> int:
    seeds = tuple(int(value) for value in args.seeds.split(","))
    cfg = DroneMultiTargetBCConfig(
        train_episodes=args.train_episodes,
        train_seed_start=args.train_seed_start,
        dagger_rounds=args.dagger_rounds,
        dagger_episodes=args.dagger_episodes,
        hidden=args.hidden,
        max_iter=args.max_iter,
        eval_seeds=seeds,
    )
    task = DroneMultiTargetConfig(
        seeds=seeds,
        max_steps=args.max_steps,
    )
    report = run_drone_multitarget_bc(cfg, task)
    path = write_drone_multitarget_bc_report(args.out, report)
    print(
        json.dumps(
            {
                "report": str(path),
                "gates": report["gates"],
                "positive": report["positive"],
                "results": {
                    name: {
                        "score": row["mean_score"],
                        "success": row["success_rate"],
                        "collision": row["collision_rate"],
                        "steps": row["mean_steps"],
                    }
                    for name, row in report["results"].items()
                },
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_drone_report(args: argparse.Namespace) -> int:
    seeds = tuple(int(value) for value in args.seeds.split(","))
    cfg = DroneReportConfig(
        seeds=seeds,
        max_steps=args.max_steps,
        report_range=args.report_range,
        blind_index=args.blind_index,
    )
    report = run_drone_report(cfg)
    path = write_drone_report_report(args.out, report)
    print(
        json.dumps(
            {
                "report": str(path),
                "gates": report["gates"],
                "positive": report["positive"],
                "results": {
                    name: {
                        "score": row["mean_score"],
                        "success": row["success_rate"],
                        "steps": row["mean_steps"],
                    }
                    for name, row in report["results"].items()
                },
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_drone_report_bc(args: argparse.Namespace) -> int:
    seeds = tuple(int(value) for value in args.seeds.split(","))
    cfg = DroneReportBCConfig(
        train_episodes=args.train_episodes,
        train_seed_start=args.train_seed_start,
        dagger_rounds=args.dagger_rounds,
        dagger_episodes=args.dagger_episodes,
        hidden=args.hidden,
        max_iter=args.max_iter,
        eval_seeds=seeds,
    )
    task = DroneReportConfig(
        seeds=seeds,
        max_steps=args.max_steps,
        report_range=args.report_range,
        blind_index=args.blind_index,
    )
    report = run_drone_report_bc(cfg, task)
    path = write_drone_report_bc_report(args.out, report)
    print(
        json.dumps(
            {
                "report": str(path),
                "gates": report["gates"],
                "positive": report["positive"],
                "results": {
                    name: {
                        "score": row["mean_score"],
                        "success": row["success_rate"],
                        "steps": row["mean_steps"],
                    }
                    for name, row in report["results"].items()
                },
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_drone_partial_report(args: argparse.Namespace) -> int:
    seeds = tuple(int(value) for value in args.seeds.split(","))
    cfg = DronePartialReportConfig(
        seeds=seeds,
        max_steps=args.max_steps,
        report_range=args.report_range,
        blind_index=args.blind_index,
        search_gain=args.search_gain,
    )
    report = run_drone_partial_report(cfg)
    path = write_drone_partial_report_report(args.out, report)
    print(
        json.dumps(
            {
                "report": str(path),
                "gates": report["gates"],
                "positive": report["positive"],
                "results": {
                    name: {
                        "score": row["mean_score"],
                        "success": row["success_rate"],
                        "steps": row["mean_steps"],
                    }
                    for name, row in report["results"].items()
                },
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_drone_partial_report_bc(args: argparse.Namespace) -> int:
    seeds = tuple(int(value) for value in args.seeds.split(","))
    cfg = DronePartialReportBCConfig(
        train_episodes=args.train_episodes,
        train_seed_start=args.train_seed_start,
        dagger_rounds=args.dagger_rounds,
        dagger_episodes=args.dagger_episodes,
        hidden=args.hidden,
        max_iter=args.max_iter,
        eval_seeds=seeds,
    )
    task = DronePartialReportConfig(
        seeds=seeds,
        max_steps=args.max_steps,
        report_range=args.report_range,
        blind_index=args.blind_index,
        search_gain=args.search_gain,
    )
    report = run_drone_partial_report_bc(cfg, task)
    path = write_drone_partial_report_bc_report(args.out, report)
    print(
        json.dumps(
            {
                "report": str(path),
                "gates": report["gates"],
                "positive": report["positive"],
                "results": {
                    name: {
                        "score": row["mean_score"],
                        "success": row["success_rate"],
                        "steps": row["mean_steps"],
                    }
                    for name, row in report["results"].items()
                },
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_drone_noisy_partial_report(args: argparse.Namespace) -> int:
    seeds = tuple(int(value) for value in args.seeds.split(","))
    cfg = DroneNoisyPartialReportConfig(
        seeds=seeds,
        max_steps=args.max_steps,
        report_range=args.report_range,
        blind_index=args.blind_index,
        search_gain=args.search_gain,
        report_noise=args.report_noise,
    )
    report = run_drone_noisy_partial_report(cfg)
    path = write_drone_noisy_partial_report_report(args.out, report)
    print(
        json.dumps(
            {
                "report": str(path),
                "gates": report["gates"],
                "positive": report["positive"],
                "results": {
                    name: {
                        "score": row["mean_score"],
                        "success": row["success_rate"],
                        "steps": row["mean_steps"],
                    }
                    for name, row in report["results"].items()
                },
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_drone_noisy_partial_report_bc(args: argparse.Namespace) -> int:
    seeds = tuple(int(value) for value in args.seeds.split(","))
    cfg = DroneNoisyPartialReportBCConfig(
        train_episodes=args.train_episodes,
        train_seed_start=args.train_seed_start,
        dagger_rounds=args.dagger_rounds,
        dagger_episodes=args.dagger_episodes,
        hidden=args.hidden,
        max_iter=args.max_iter,
        eval_seeds=seeds,
    )
    task = DroneNoisyPartialReportConfig(
        seeds=seeds,
        max_steps=args.max_steps,
        report_range=args.report_range,
        blind_index=args.blind_index,
        search_gain=args.search_gain,
        report_noise=args.report_noise,
    )
    report = run_drone_noisy_partial_report_bc(cfg, task)
    path = write_drone_noisy_partial_report_bc_report(args.out, report)
    print(
        json.dumps(
            {
                "report": str(path),
                "gates": report["gates"],
                "positive": report["positive"],
                "results": {
                    name: {
                        "score": row["mean_score"],
                        "success": row["success_rate"],
                        "steps": row["mean_steps"],
                    }
                    for name, row in report["results"].items()
                },
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_drone_noisy_partial_report_gru_bc(args: argparse.Namespace) -> int:
    seeds = tuple(int(value) for value in args.seeds.split(","))
    cfg = DroneNoisyPartialReportGRUConfig(
        train_episodes=args.train_episodes,
        train_seed_start=args.train_seed_start,
        dagger_rounds=args.dagger_rounds,
        dagger_episodes=args.dagger_episodes,
        window=args.window,
        hidden=args.hidden,
        epochs=args.epochs,
        batch_size=args.batch_size,
        learning_rate=args.learning_rate,
        eval_seeds=seeds,
    )
    task = DroneNoisyPartialReportConfig(
        seeds=seeds,
        max_steps=args.max_steps,
        report_range=args.report_range,
        blind_index=args.blind_index,
        search_gain=args.search_gain,
        report_noise=args.report_noise,
    )
    report = run_drone_noisy_partial_report_gru_bc(cfg, task)
    path = write_drone_noisy_partial_report_gru_bc_report(
        args.out, report
    )
    print(
        json.dumps(
            {
                "report": str(path),
                "gates": report["gates"],
                "positive": report["positive"],
                "results": {
                    name: {
                        "score": row["mean_score"],
                        "success": row["success_rate"],
                        "steps": row["mean_steps"],
                    }
                    for name, row in report["results"].items()
                },
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_drone_moving_report(args: argparse.Namespace) -> int:
    seeds = tuple(int(value) for value in args.seeds.split(","))
    cfg = DroneMovingReportConfig(
        seeds=seeds,
        max_steps=args.max_steps,
        report_range=args.report_range,
        blind_index=args.blind_index,
        target=(args.target_x, args.target_y),
        target_velocity=(args.target_vx, args.target_vy),
        report_delay=args.report_delay,
    )
    report = run_drone_moving_report(cfg)
    path = write_drone_moving_report_report(args.out, report)
    print(
        json.dumps(
            {
                "report": str(path),
                "gates": report["gates"],
                "positive": report["positive"],
                "results": {
                    name: {
                        "score": row["mean_score"],
                        "success": row["success_rate"],
                        "steps": row["mean_steps"],
                    }
                    for name, row in report["results"].items()
                },
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_drone_moving_report_bc(args: argparse.Namespace) -> int:
    seeds = tuple(int(value) for value in args.seeds.split(","))
    cfg = DroneMovingReportBCConfig(
        train_episodes=args.train_episodes,
        train_seed_start=args.train_seed_start,
        dagger_rounds=args.dagger_rounds,
        dagger_episodes=args.dagger_episodes,
        hidden=args.hidden,
        max_iter=args.max_iter,
        eval_seeds=seeds,
    )
    task = DroneMovingReportConfig(
        seeds=seeds,
        max_steps=args.max_steps,
        report_range=args.report_range,
        blind_index=args.blind_index,
        target=(args.target_x, args.target_y),
        target_velocity=(args.target_vx, args.target_vy),
        report_delay=args.report_delay,
    )
    report = run_drone_moving_report_bc(cfg, task)
    path = write_drone_moving_report_bc_report(args.out, report)
    print(
        json.dumps(
            {
                "report": str(path),
                "gates": report["gates"],
                "positive": report["positive"],
                "results": {
                    name: {
                        "score": row["mean_score"],
                        "success": row["success_rate"],
                        "steps": row["mean_steps"],
                    }
                    for name, row in report["results"].items()
                },
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_drone_moving_delay_sweep(args: argparse.Namespace) -> int:
    seeds = tuple(int(value) for value in args.seeds.split(","))
    delays = tuple(int(value) for value in args.delays.split(","))
    cfg = DroneMovingDelaySweepConfig(delays=delays, seeds=seeds)
    report = run_drone_moving_delay_sweep(cfg)
    path = write_drone_moving_delay_sweep_report(args.out, report)
    print(
        json.dumps(
            {
                "report": str(path),
                "gates": report["gates"],
                "positive": report["positive"],
                "results": [
                    {
                        "delay": row["delay"],
                        "lead_success": row["lead"]["success_rate"],
                        "naive_success": row["naive"]["success_rate"],
                    }
                    for row in report["results"]
                ],
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_drone_moving_delay_regime(args: argparse.Namespace) -> int:
    seeds = tuple(int(value) for value in args.seeds.split(","))
    delays = tuple(int(value) for value in args.delays.split(","))
    cfg = DroneMovingDelayRegimeConfig(
        delays=delays,
        seeds=seeds,
        target=(args.target_x, args.target_y),
        target_velocity=(args.target_vx, args.target_vy),
        max_steps=args.max_steps,
    )
    report = run_drone_moving_delay_regime(cfg)
    path = write_drone_moving_delay_regime_report(args.out, report)
    print(
        json.dumps(
            {
                "report": str(path),
                "gates": report["gates"],
                "positive": report["positive"],
                "results": [
                    {
                        "delay": row["delay"],
                        "lead_success": row["lead"]["success_rate"],
                        "naive_success": row["naive"]["success_rate"],
                    }
                    for row in report["results"]
                ],
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_drone_moving_delay_bc(args: argparse.Namespace) -> int:
    seeds = tuple(int(value) for value in args.seeds.split(","))
    eval_delays = tuple(
        int(value) for value in args.eval_delays.split(",")
    )
    cfg = DroneMovingDelayBCConfig(
        train_delay=args.train_delay,
        eval_delays=eval_delays,
        train_episodes=args.train_episodes,
        train_seed_start=args.train_seed_start,
        dagger_rounds=args.dagger_rounds,
        dagger_episodes=args.dagger_episodes,
        hidden=args.hidden,
        max_iter=args.max_iter,
        target_velocity=(args.target_vx, args.target_vy),
        max_steps=args.max_steps,
        eval_seeds=seeds,
    )
    report = run_drone_moving_delay_bc(cfg)
    path = write_drone_moving_delay_bc_report(args.out, report)
    print(
        json.dumps(
            {
                "report": str(path),
                "gates": report["gates"],
                "positive": report["positive"],
                "results": {
                    delay: {
                        name: row["success_rate"]
                        for name, row in rows.items()
                    }
                    for delay, rows in report["results"].items()
                },
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_drone_bouncing_report(args: argparse.Namespace) -> int:
    seeds = tuple(int(value) for value in args.seeds.split(","))
    cfg = DroneBouncingReportConfig(
        seeds=seeds,
        max_steps=args.max_steps,
        report_range=args.report_range,
        blind_index=args.blind_index,
        target=(args.target_x, args.target_y),
        target_velocity=(args.target_vx, args.target_vy),
        report_delay=args.report_delay,
        kp=args.kp,
    )
    report = run_drone_bouncing_report(cfg)
    path = write_drone_bouncing_report_report(args.out, report)
    print(
        json.dumps(
            {
                "report": str(path),
                "gates": report["gates"],
                "positive": report["positive"],
                "results": {
                    name: {
                        "score": row["mean_score"],
                        "success": row["success_rate"],
                        "steps": row["mean_steps"],
                    }
                    for name, row in report["results"].items()
                },
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_drone_bouncing_report_bc(args: argparse.Namespace) -> int:
    seeds = tuple(int(value) for value in args.seeds.split(","))
    cfg = DroneBouncingReportBCConfig(
        train_episodes=args.train_episodes,
        train_seed_start=args.train_seed_start,
        dagger_rounds=args.dagger_rounds,
        dagger_episodes=args.dagger_episodes,
        hidden=args.hidden,
        max_iter=args.max_iter,
        eval_seeds=seeds,
    )
    task = DroneBouncingReportConfig(
        seeds=seeds,
        max_steps=args.max_steps,
        report_range=args.report_range,
        blind_index=args.blind_index,
        target=(args.target_x, args.target_y),
        target_velocity=(args.target_vx, args.target_vy),
        report_delay=args.report_delay,
        kp=args.kp,
    )
    report = run_drone_bouncing_report_bc(cfg, task)
    path = write_drone_bouncing_report_bc_report(args.out, report)
    print(
        json.dumps(
            {
                "report": str(path),
                "gates": report["gates"],
                "positive": report["positive"],
                "results": {
                    name: {
                        "score": row["mean_score"],
                        "success": row["success_rate"],
                        "steps": row["mean_steps"],
                    }
                    for name, row in report["results"].items()
                },
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_drone_bouncing_speed_sweep(args: argparse.Namespace) -> int:
    seeds = tuple(int(value) for value in args.seeds.split(","))
    speeds = tuple(float(value) for value in args.speeds.split(","))
    cfg = DroneBouncingSpeedSweepConfig(
        speeds=speeds,
        seeds=seeds,
        target=(args.target_x, args.target_y),
        report_delay=args.report_delay,
        max_steps=args.max_steps,
        kp=args.kp,
    )
    report = run_drone_bouncing_speed_sweep(cfg)
    path = write_drone_bouncing_speed_sweep_report(args.out, report)
    print(
        json.dumps(
            {
                "report": str(path),
                "gates": report["gates"],
                "positive": report["positive"],
                "results": [
                    {
                        "speed": row["speed"],
                        "lead": row["lead"]["success_rate"],
                        "stale": row["stale"]["success_rate"],
                        "naive": row["naive"]["success_rate"],
                    }
                    for row in report["results"]
                ],
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_drone_bouncing_speed_bc(args: argparse.Namespace) -> int:
    seeds = tuple(int(value) for value in args.seeds.split(","))
    eval_speeds = tuple(
        float(value) for value in args.eval_speeds.split(",")
    )
    cfg = DroneBouncingSpeedBCConfig(
        train_speed=args.train_speed,
        eval_speeds=eval_speeds,
        train_episodes=args.train_episodes,
        train_seed_start=args.train_seed_start,
        dagger_rounds=args.dagger_rounds,
        dagger_episodes=args.dagger_episodes,
        hidden=args.hidden,
        max_iter=args.max_iter,
        eval_seeds=seeds,
    )
    report = run_drone_bouncing_speed_bc(cfg)
    path = write_drone_bouncing_speed_bc_report(args.out, report)
    print(
        json.dumps(
            {
                "report": str(path),
                "gates": report["gates"],
                "positive": report["positive"],
                "cross_speed_mean": report["cross_speed_mean"],
                "results": [
                    {
                        "speed": row["speed"],
                        "teacher": row["teacher"]["success_rate"],
                        "bc": row["receiver_bc"]["success_rate"],
                        "dagger": row["receiver_dagger"][
                            "success_rate"
                        ],
                    }
                    for row in report["results"]
                ],
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_drone_bouncing_multispeed_bc(args: argparse.Namespace) -> int:
    seeds = tuple(int(value) for value in args.seeds.split(","))
    train_speeds = tuple(
        float(value) for value in args.train_speeds.split(",")
    )
    eval_speeds = tuple(
        float(value) for value in args.eval_speeds.split(",")
    )
    cfg = DroneBouncingMultiSpeedBCConfig(
        train_speeds=train_speeds,
        eval_speeds=eval_speeds,
        episodes_per_speed=args.episodes_per_speed,
        train_seed_start=args.train_seed_start,
        dagger_rounds=args.dagger_rounds,
        dagger_episodes_per_speed=args.dagger_episodes_per_speed,
        hidden=args.hidden,
        max_iter=args.max_iter,
        eval_seeds=seeds,
    )
    report = run_drone_bouncing_multispeed_bc(cfg)
    path = write_drone_bouncing_multispeed_bc_report(
        args.out, report
    )
    print(
        json.dumps(
            {
                "report": str(path),
                "gates": report["gates"],
                "positive": report["positive"],
                "cross_speed_mean": report["cross_speed_mean"],
                "results": [
                    {
                        "speed": row["speed"],
                        "teacher": row["teacher"]["success_rate"],
                        "bc": row["receiver_bc"]["success_rate"],
                        "dagger": row["receiver_dagger"][
                            "success_rate"
                        ],
                    }
                    for row in report["results"]
                ],
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_drone_bouncing_dense_bc(args: argparse.Namespace) -> int:
    seeds = tuple(int(value) for value in args.seeds.split(","))
    cfg = DroneBouncingDenseBCConfig(
        episodes_per_speed=args.episodes_per_speed,
        dagger_rounds=args.dagger_rounds,
        dagger_episodes_per_speed=args.dagger_episodes_per_speed,
        hidden=args.hidden,
        max_iter=args.max_iter,
        eval_seeds=seeds,
    )
    report = run_drone_bouncing_dense_bc(cfg)
    path = write_drone_bouncing_dense_bc_report(args.out, report)
    print(
        json.dumps(
            {
                "report": str(path),
                "gates": report["gates"],
                "positive": report["positive"],
                "cross_speed_mean": report["cross_speed_mean"],
                "results": [
                    {
                        "speed": row["speed"],
                        "teacher": row["teacher"]["success_rate"],
                        "bc": row["receiver_bc"]["success_rate"],
                        "dagger": row["receiver_dagger"][
                            "success_rate"
                        ],
                    }
                    for row in report["results"]
                ],
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_drone_bouncing_delay_speed_grid(
    args: argparse.Namespace,
) -> int:
    seeds = tuple(int(value) for value in args.seeds.split(","))
    speeds = tuple(float(value) for value in args.speeds.split(","))
    delays = tuple(int(value) for value in args.delays.split(","))
    cfg = DroneBouncingDelaySpeedGridConfig(
        speeds=speeds,
        delays=delays,
        seeds=seeds,
        target=(args.target_x, args.target_y),
        max_steps=args.max_steps,
        kp=args.kp,
    )
    report = run_drone_bouncing_delay_speed_grid(cfg)
    path = write_drone_bouncing_delay_speed_grid_report(
        args.out, report
    )
    print(
        json.dumps(
            {
                "report": str(path),
                "gates": report["gates"],
                "positive": report["positive"],
                "cells": [
                    {
                        "speed": cell["speed"],
                        "delay": cell["delay"],
                        "lead": cell["lead"]["success_rate"],
                        "stale": cell["stale"]["success_rate"],
                        "naive": cell["naive"]["success_rate"],
                    }
                    for cell in report["results"]
                ],
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_drone_report_precision(args: argparse.Namespace) -> int:
    seeds = tuple(int(value) for value in args.seeds.split(","))
    cfg = DroneReportPrecisionConfig(
        seeds=seeds,
        train_episodes=args.train_episodes,
        train_seed_start=args.train_seed_start,
        hidden=args.hidden,
        max_iter=args.max_iter,
        speed=args.speed,
        report_delay=args.report_delay,
        max_steps=args.max_steps,
        kp=args.kp,
    )
    report = run_drone_report_precision(cfg)
    path = write_drone_report_precision_report(args.out, report)
    print(
        json.dumps(
            {
                "report": str(path),
                "gates": report["gates"],
                "positive": report["positive"],
                "results": {
                    name: {
                        "score": row["mean_score"],
                        "success": row["success_rate"],
                        "cost": row["report_cost"],
                    }
                    for name, row in report["results"].items()
                },
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_drone_noisy_report_precision(
    args: argparse.Namespace,
) -> int:
    seeds = tuple(int(value) for value in args.seeds.split(","))
    starts = tuple(
        float(value) for value in args.starts.split(",")
    )
    cfg = DroneReportPrecisionNoiseConfig(
        seeds=seeds,
        starts=starts,
        train_episodes=args.train_episodes,
        train_seed_start=args.train_seed_start,
        noise_bound=args.noise_bound,
        threshold=args.threshold,
        hidden=args.hidden,
        max_iter=args.max_iter,
        speed=args.speed,
        report_delay=args.report_delay,
        max_steps=args.max_steps,
        kp=args.kp,
    )
    report = run_drone_report_precision_noise(cfg)
    path = write_drone_report_precision_noise_report(
        args.out, report
    )
    print(
        json.dumps(
            {
                "report": str(path),
                "gates": report["gates"],
                "positive": report["positive"],
                "noise_bound": report["config"]["noise_bound"],
                "threshold": report["config"]["threshold"],
                "results": {
                    name: {
                        "score": row["mean_score"],
                        "success": row["success_rate"],
                        "cost": row["report_cost"],
                    }
                    for name, row in report["results"].items()
                },
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_drone_noisy_report_precision_sweep(
    args: argparse.Namespace,
) -> int:
    seeds = tuple(int(value) for value in args.seeds.split(","))
    starts = tuple(
        float(value) for value in args.starts.split(",")
    )
    noise_bounds = tuple(
        float(value) for value in args.noise_bounds.split(",")
    )
    cfg = DroneReportPrecisionLeakSweepConfig(
        seeds=seeds,
        starts=starts,
        noise_bounds=noise_bounds,
        leak_audit_noise=args.leak_audit_noise,
        low_noise_reference=args.low_noise_reference,
        train_episodes=args.train_episodes,
        train_seed_start=args.train_seed_start,
        threshold=args.threshold,
        hidden=args.hidden,
        max_iter=args.max_iter,
        speed=args.speed,
        report_delay=args.report_delay,
        max_steps=args.max_steps,
        kp=args.kp,
    )
    report = run_drone_report_precision_leak_sweep(cfg)
    path = write_drone_report_precision_leak_sweep_report(
        args.out, report
    )
    print(
        json.dumps(
            {
                "report": str(path),
                "gates": report["gates"],
                "positive": report["positive"],
                "baselines": {
                    name: {
                        "score": row["mean_score"],
                        "success": row["success_rate"],
                        "cost": row["report_cost"],
                    }
                    for name, row in report["baselines"].items()
                },
                "sweep": [
                    {
                        "noise": cell["noise"],
                        "score": cell["learned"]["mean_score"],
                        "success": cell["learned"]["success_rate"],
                        "cost": cell["learned"]["report_cost"],
                    }
                    for cell in report["sweep"]
                ],
                "leak_audit": {
                    name: {
                        "score": row["mean_score"],
                        "success": row["success_rate"],
                        "cost": row["report_cost"],
                    }
                    for name, row in report["leak_audit"][
                        "learned"
                    ].items()
                },
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_drone_noisy_report_precision_threshold_sweep(
    args: argparse.Namespace,
) -> int:
    seeds = tuple(int(value) for value in args.seeds.split(","))
    validation_seeds = tuple(
        int(value) for value in args.validation_seeds.split(",")
    )
    starts = tuple(
        float(value) for value in args.starts.split(",")
    )
    noise_bounds = tuple(
        float(value) for value in args.noise_bounds.split(",")
    )
    thresholds = tuple(
        float(value) for value in args.thresholds.split(",")
    )
    calibration_low_noise = tuple(
        float(value)
        for value in args.calibration_low_noise.split(",")
    )
    calibration_high_noise = tuple(
        float(value)
        for value in args.calibration_high_noise.split(",")
    )
    cfg = DroneReportPrecisionThresholdSweepConfig(
        seeds=seeds,
        validation_seeds=validation_seeds,
        starts=starts,
        noise_bounds=noise_bounds,
        thresholds=thresholds,
        fixed_threshold=args.fixed_threshold,
        low_noise_threshold=args.low_noise_threshold,
        high_noise_threshold=args.high_noise_threshold,
        low_noise_reference=args.low_noise_reference,
        boundary_high_noise=args.boundary_high_noise,
        calibration_low_noise=calibration_low_noise,
        calibration_high_noise=calibration_high_noise,
        train_episodes=args.train_episodes,
        train_seed_start=args.train_seed_start,
        hidden=args.hidden,
        max_iter=args.max_iter,
        speed=args.speed,
        report_delay=args.report_delay,
        max_steps=args.max_steps,
        kp=args.kp,
    )
    report = run_drone_report_precision_threshold_sweep(cfg)
    path = write_drone_report_precision_threshold_sweep_report(
        args.out, report
    )
    print(
        json.dumps(
            {
                "report": str(path),
                "gates": report["gates"],
                "positive": report["positive"],
                "baselines": {
                    name: {
                        "score": row["mean_score"],
                        "success": row["success_rate"],
                        "cost": row["report_cost"],
                    }
                    for name, row in report["baselines"].items()
                },
                "calibration": [
                    {
                        "noise": cell["noise"],
                        "threshold": cell["calibration"][
                            "selected_threshold"
                        ],
                        "score": cell["calibration"]["test"][
                            "mean_score"
                        ],
                        "success": cell["calibration"]["test"][
                            "success_rate"
                        ],
                    }
                    for cell in report["sweep"]
                ],
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_drone_noisy_report_precision_validation(
    args: argparse.Namespace,
) -> int:
    seeds = tuple(int(value) for value in args.seeds.split(","))
    validation_seeds = tuple(
        int(value) for value in args.validation_seeds.split(",")
    )
    starts = tuple(
        float(value) for value in args.starts.split(",")
    )
    noise_bounds = tuple(
        float(value) for value in args.noise_bounds.split(",")
    )
    threshold_grid = tuple(
        float(value) for value in args.threshold_grid.split(",")
    )
    validation_sizes = tuple(
        int(value) for value in args.validation_sizes.split(",")
    )
    selection_modes = tuple(
        value.strip()
        for value in args.selection_modes.split(",")
        if value.strip()
    )
    high_noise_references = tuple(
        float(value)
        for value in args.high_noise_references.split(",")
    )
    cfg = DroneReportPrecisionValidationConfig(
        seeds=seeds,
        validation_seeds=validation_seeds,
        starts=starts,
        noise_bounds=noise_bounds,
        threshold_grid=threshold_grid,
        fixed_threshold=args.fixed_threshold,
        validation_sizes=validation_sizes,
        small_validation_size=args.small_validation_size,
        large_validation_size=args.large_validation_size,
        selection_modes=selection_modes,
        low_noise_reference=args.low_noise_reference,
        high_noise_references=high_noise_references,
        train_episodes=args.train_episodes,
        train_seed_start=args.train_seed_start,
        hidden=args.hidden,
        max_iter=args.max_iter,
        speed=args.speed,
        report_delay=args.report_delay,
        max_steps=args.max_steps,
        kp=args.kp,
    )
    report = run_drone_report_precision_validation_calibration(
        cfg
    )
    path = write_drone_report_precision_validation_report(
        args.out, report
    )
    print(
        json.dumps(
            {
                "report": str(path),
                "gates": report["gates"],
                "positive": report["positive"],
                "baselines": {
                    name: {
                        "score": row["mean_score"],
                        "success": row["success_rate"],
                        "cost": row["report_cost"],
                    }
                    for name, row in report["baselines"].items()
                },
                "large_full_cutoff": [
                    {
                        "noise": cell["noise"],
                        "threshold": next(
                            item["threshold"]
                            for item in cell["selections"]
                            if item["mode"] == "full_cutoff"
                            and item["validation_size"]
                            == report["config"][
                                "large_validation_size"
                            ]
                        ),
                        "score": next(
                            item["test"]["mean_score"]
                            for item in cell["selections"]
                            if item["mode"] == "full_cutoff"
                            and item["validation_size"]
                            == report["config"][
                                "large_validation_size"
                            ]
                        ),
                        "success": next(
                            item["test"]["success_rate"]
                            for item in cell["selections"]
                            if item["mode"] == "full_cutoff"
                            and item["validation_size"]
                            == report["config"][
                                "large_validation_size"
                            ]
                        ),
                    }
                    for cell in report["sweep"]
                ],
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_drone_wind_search(args: argparse.Namespace) -> int:
    seeds = tuple(int(value) for value in args.seeds.split(","))
    cfg = DroneWindSearchConfig(
        seeds=seeds,
        wind=(args.wind_x, args.wind_y),
        train_episodes=args.train_episodes,
        train_seed_start=args.train_seed_start,
        dagger_rounds=args.dagger_rounds,
        dagger_episodes=args.dagger_episodes,
        window=args.window,
        hidden=args.hidden,
        epochs=args.epochs,
        batch_size=args.batch_size,
        learning_rate=args.learning_rate,
        max_steps=args.max_steps,
    )
    report = run_drone_wind_search(cfg)
    path = write_drone_wind_search_report(args.out, report)
    print(
        json.dumps(
            {
                "report": str(path),
                "gates": report["gates"],
                "positive": report["positive"],
                "results": {
                    name: {
                        "score": row["mean_score"],
                        "success": row["success_rate"],
                        "collision": row["collision_rate"],
                        "steps": row["mean_steps"],
                    }
                    for name, row in report["results"].items()
                },
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_drone_random_search(args: argparse.Namespace) -> int:
    seeds = tuple(int(value) for value in args.seeds.split(","))
    cfg = DroneRandomSearchConfig(
        seeds=seeds,
        max_steps=args.max_steps,
        target_radius=args.target_radius,
        wall_x=args.wall_x,
        gap_center=args.gap_center,
        gap_width=args.gap_width,
        obstacle_radius=args.obstacle_radius,
        obstacle_spacing=args.obstacle_spacing,
        sensor_range=args.sensor_range,
        rays=args.rays,
        repulsion=args.repulsion,
        target_x=args.target_x,
        target_y_range=(args.target_y_min, args.target_y_max),
        target_sensor_range=args.target_sensor_range,
        virtual_target=(args.virtual_x, args.virtual_y),
        search_repulsion=args.search_repulsion,
    )
    report = run_drone_random_search(cfg)
    path = write_drone_random_search_report(args.out, report)
    print(
        json.dumps(
            {
                "report": str(path),
                "gates": report["gates"],
                "positive": report["positive"],
                "results": {
                    name: {
                        "score": row["mean_score"],
                        "success": row["success_rate"],
                        "collision": row["collision_rate"],
                        "steps": row["mean_steps"],
                    }
                    for name, row in report["results"].items()
                },
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_drone_random_search_frame_bc(
    args: argparse.Namespace,
) -> int:
    seeds = tuple(int(value) for value in args.seeds.split(","))
    cfg = DroneRandomSearchFrameBCConfig(
        train_episodes=args.train_episodes,
        train_seed_start=args.train_seed_start,
        dagger_rounds=args.dagger_rounds,
        dagger_episodes=args.dagger_episodes,
        hidden=args.hidden,
        max_iter=args.max_iter,
        window=args.window,
        eval_seeds=seeds,
    )
    task = DroneRandomSearchConfig(
        seeds=seeds,
        max_steps=args.max_steps,
    )
    report = run_drone_random_search_frame_bc(cfg, task)
    path = write_drone_random_search_frame_bc_report(args.out, report)
    print(
        json.dumps(
            {
                "report": str(path),
                "gates": report["gates"],
                "positive": report["positive"],
                "results": {
                    name: {
                        "score": row["mean_score"],
                        "success": row["success_rate"],
                        "collision": row["collision_rate"],
                        "steps": row["mean_steps"],
                    }
                    for name, row in report["results"].items()
                },
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_drone_random_search_gru_bc(
    args: argparse.Namespace,
) -> int:
    seeds = tuple(int(value) for value in args.seeds.split(","))
    cfg = DroneRandomSearchGRUConfig(
        train_episodes=args.train_episodes,
        train_seed_start=args.train_seed_start,
        dagger_rounds=args.dagger_rounds,
        dagger_episodes=args.dagger_episodes,
        window=args.window,
        hidden=args.hidden,
        epochs=args.epochs,
        batch_size=args.batch_size,
        learning_rate=args.learning_rate,
        eval_seeds=seeds,
    )
    task = DroneRandomSearchConfig(
        seeds=seeds,
        max_steps=args.max_steps,
    )
    report = run_drone_random_search_gru_bc(cfg, task)
    path = write_drone_random_search_gru_bc_report(args.out, report)
    print(
        json.dumps(
            {
                "report": str(path),
                "gates": report["gates"],
                "positive": report["positive"],
                "results": {
                    name: {
                        "score": row["mean_score"],
                        "success": row["success_rate"],
                        "collision": row["collision_rate"],
                        "steps": row["mean_steps"],
                    }
                    for name, row in report["results"].items()
                },
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_drone_random_search_bc(args: argparse.Namespace) -> int:
    seeds = tuple(int(value) for value in args.seeds.split(","))
    cfg = DroneRandomSearchBCConfig(
        train_episodes=args.train_episodes,
        train_seed_start=args.train_seed_start,
        dagger_rounds=args.dagger_rounds,
        dagger_episodes=args.dagger_episodes,
        hidden=args.hidden,
        max_iter=args.max_iter,
        eval_seeds=seeds,
    )
    task = DroneRandomSearchConfig(
        seeds=seeds,
        max_steps=args.max_steps,
    )
    report = run_drone_random_search_bc(cfg, task)
    path = write_drone_random_search_bc_report(args.out, report)
    print(
        json.dumps(
            {
                "report": str(path),
                "gates": report["gates"],
                "positive": report["positive"],
                "results": {
                    name: {
                        "score": row["mean_score"],
                        "success": row["success_rate"],
                        "collision": row["collision_rate"],
                        "steps": row["mean_steps"],
                    }
                    for name, row in report["results"].items()
                },
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_drone_search(args: argparse.Namespace) -> int:
    seeds = tuple(int(value) for value in args.seeds.split(","))
    cfg = DroneSearchConfig(
        seeds=seeds,
        max_steps=args.max_steps,
        target_radius=args.target_radius,
        wall_x=args.wall_x,
        gap_center=args.gap_center,
        gap_width=args.gap_width,
        obstacle_radius=args.obstacle_radius,
        obstacle_spacing=args.obstacle_spacing,
        sensor_range=args.sensor_range,
        rays=args.rays,
        repulsion=args.repulsion,
        target_sensor_range=args.target_sensor_range,
        virtual_target=(args.virtual_x, args.virtual_y),
        search_repulsion=args.search_repulsion,
    )
    report = run_drone_search(cfg)
    path = write_drone_search_report(args.out, report)
    print(
        json.dumps(
            {
                "report": str(path),
                "gates": report["gates"],
                "positive": report["positive"],
                "results": {
                    name: {
                        "score": row["mean_score"],
                        "success": row["success_rate"],
                        "collision": row["collision_rate"],
                        "steps": row["mean_steps"],
                    }
                    for name, row in report["results"].items()
                },
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_drone_local(args: argparse.Namespace) -> int:
    seeds = tuple(int(value) for value in args.seeds.split(","))
    cfg = DroneLocalConfig(
        seeds=seeds,
        n_drones=args.drones,
        max_steps=args.max_steps,
        obstacle_count=args.obstacles,
        obstacle_radius=args.obstacle_radius,
        obstacle_clearance=args.obstacle_clearance,
        target_radius=args.target_radius,
        sensor_range=args.sensor_range,
        rays=args.rays,
    )
    report = run_drone_local(cfg)
    path = write_drone_local_report(args.out, report)
    print(
        json.dumps(
            {
                "report": str(path),
                "gates": report["gates"],
                "positive": report["positive"],
                "results": {
                    name: {
                        "score": row["mean_score"],
                        "success": row["success_rate"],
                        "steps": row["mean_steps"],
                    }
                    for name, row in report["results"].items()
                },
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_drone_bc(args: argparse.Namespace) -> int:
    seeds = tuple(int(value) for value in args.seeds.split(","))
    cfg = DroneBCConfig(
        train_episodes=args.train_episodes,
        train_seed_start=args.train_seed_start,
        dagger_rounds=args.dagger_rounds,
        dagger_episodes=args.dagger_episodes,
        hidden=args.hidden,
        max_iter=args.max_iter,
        eval_seeds=seeds,
    )
    task = DroneWaypointConfig(
        seeds=seeds,
        n_drones=args.drones,
        max_steps=args.max_steps,
        obstacle_count=args.obstacles,
        target_radius=args.target_radius,
    )
    report = run_drone_bc(cfg, task)
    path = write_drone_bc_report(args.out, report)
    print(
        json.dumps(
            {
                "report": str(path),
                "gates": report["gates"],
                "positive": report["positive"],
                "results": {
                    name: {
                        "score": row["mean_score"],
                        "success": row["success_rate"],
                        "steps": row["mean_steps"],
                    }
                    for name, row in report["results"].items()
                },
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_drone_crossing_swap(args: argparse.Namespace) -> int:
    seeds = tuple(int(value) for value in args.seeds.split(","))
    cfg = DroneCrossingSwapConfig(
        seeds=seeds,
        max_steps=args.max_steps,
        separation_min=args.separation_min,
        kp=args.kp,
        kd=args.kd,
        avoid_radius=args.avoid_radius,
        repulsion=args.repulsion,
        side_gain=args.side_gain,
    )
    report = run_drone_crossing_swap(cfg)
    path = write_drone_crossing_swap_report(args.out, report)
    print(
        json.dumps(
            {
                "report": str(path),
                "gates": report["gates"],
                "positive": report["positive"],
                "results": {
                    name: {
                        "success": row["success_rate"],
                        "world_success": row["world_success_rate"],
                        "violations": row["violation_rate"],
                        "min_separation": row[
                            "min_min_separation"
                        ],
                        "score": row["mean_score"],
                    }
                    for name, row in report["results"].items()
                },
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_drone_crossing_swap_bc(
    args: argparse.Namespace,
) -> int:
    seeds = tuple(int(value) for value in args.seeds.split(","))
    cfg = DroneCrossingSwapBCConfig(
        train_episodes=args.train_episodes,
        train_seed_start=args.train_seed_start,
        dagger_rounds=args.dagger_rounds,
        dagger_episodes=args.dagger_episodes,
        hidden=args.hidden,
        max_iter=args.max_iter,
        eval_seeds=seeds,
    )
    report = run_drone_crossing_swap_bc(cfg)
    path = write_drone_crossing_swap_bc_report(
        args.out, report
    )
    print(
        json.dumps(
            {
                "report": str(path),
                "gates": report["gates"],
                "positive": report["positive"],
                "results": {
                    name: {
                        "success": row["success_rate"],
                        "violations": row["violation_rate"],
                        "min_separation": row[
                            "min_min_separation"
                        ],
                        "score": row["mean_score"],
                    }
                    for name, row in report["results"].items()
                },
                "dagger_rounds": [
                    {
                        "round": item["round"],
                        "rows": item["rows"],
                        "success": item["results"][
                            "success_rate"
                        ],
                    }
                    for item in report["dagger_history"]
                ],
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_drone_crossing_swap_robustness(
    args: argparse.Namespace,
) -> int:
    seeds = tuple(int(value) for value in args.seeds.split(","))
    cfg = DroneCrossingSwapRobustnessConfig(
        eval_seeds=seeds,
        train_episodes=args.train_episodes,
        train_seed_start=args.train_seed_start,
        dagger_rounds=args.dagger_rounds,
        dagger_episodes=args.dagger_episodes,
        hidden=args.hidden,
        max_iter=args.max_iter,
    )
    report = run_drone_crossing_swap_robustness(cfg)
    path = write_drone_crossing_swap_robustness_report(
        args.out, report
    )
    print(
        json.dumps(
            {
                "report": str(path),
                "gates": report["gates"],
                "positive": report["positive"],
                "variants": [
                    {
                        "variant": variant["name"],
                        "teacher_success": variant["results"][
                            "teacher"
                        ]["success_rate"],
                        "dagger_success": variant["results"][
                            "dagger"
                        ]["success_rate"],
                        "dagger_violations": variant["results"][
                            "dagger"
                        ]["violation_rate"],
                        "dagger_min_separation": variant["results"][
                            "dagger"
                        ]["min_min_separation"],
                    }
                    for variant in report["variants"]
                ],
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_drone_crossing_swap_coverage(
    args: argparse.Namespace,
) -> int:
    seeds = tuple(int(value) for value in args.seeds.split(","))
    cfg = DroneCrossingSwapCoverageConfig(
        eval_seeds=seeds,
        control_episodes=args.control_episodes,
        coverage_episodes=args.coverage_episodes,
        train_seed_start=args.train_seed_start,
        dagger_rounds=args.dagger_rounds,
        hidden=args.hidden,
        max_iter=args.max_iter,
    )
    report = run_drone_crossing_swap_coverage(cfg)
    path = write_drone_crossing_swap_coverage_report(
        args.out, report
    )
    print(
        json.dumps(
            {
                "report": str(path),
                "gates": report["gates"],
                "positive": report["positive"],
                "variants": [
                    {
                        "variant": variant["name"],
                        "control_dagger": variant["results"][
                            "control_dagger"
                        ]["success_rate"],
                        "coverage_dagger": variant["results"][
                            "coverage_dagger"
                        ]["success_rate"],
                        "coverage_violations": variant["results"][
                            "coverage_dagger"
                        ]["violation_rate"],
                        "coverage_min_separation": variant["results"][
                            "coverage_dagger"
                        ]["min_min_separation"],
                    }
                    for variant in report["variants"]
                ],
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_drone_crossing_swap_local_bc(
    args: argparse.Namespace,
) -> int:
    seeds = tuple(int(value) for value in args.seeds.split(","))
    cfg = DroneCrossingSwapLocalBCConfig(
        train_episodes=args.train_episodes,
        train_seed_start=args.train_seed_start,
        dagger_rounds=args.dagger_rounds,
        dagger_episodes=args.dagger_episodes,
        hidden=args.hidden,
        max_iter=args.max_iter,
        eval_seeds=seeds,
        sensor_range=args.sensor_range,
    )
    report = run_drone_crossing_swap_local_bc(cfg)
    path = write_drone_crossing_swap_local_bc_report(
        args.out, report
    )
    print(
        json.dumps(
            {
                "report": str(path),
                "gates": report["gates"],
                "positive": report["positive"],
                "results": {
                    name: {
                        "success": row["success_rate"],
                        "violations": row["violation_rate"],
                        "min_separation": row[
                            "min_min_separation"
                        ],
                        "score": row["mean_score"],
                    }
                    for name, row in report["results"].items()
                },
                "dagger_rounds": [
                    {
                        "round": item["round"],
                        "rows": item["rows"],
                        "success": item["results"][
                            "success_rate"
                        ],
                    }
                    for item in report["dagger_history"]
                ],
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_drone_crossing_swap_local_robustness(
    args: argparse.Namespace,
) -> int:
    seeds = tuple(int(value) for value in args.seeds.split(","))
    cfg = DroneCrossingSwapLocalRobustnessConfig(
        eval_seeds=seeds,
        train_episodes=args.train_episodes,
        dagger_rounds=args.dagger_rounds,
        dagger_episodes=args.dagger_episodes,
        train_seed_start=args.train_seed_start,
        hidden=args.hidden,
        max_iter=args.max_iter,
        sensor_range=args.sensor_range,
    )
    report = run_drone_crossing_swap_local_robustness(cfg)
    path = write_drone_crossing_swap_local_robustness_report(
        args.out, report
    )
    print(
        json.dumps(
            {
                "report": str(path),
                "gates": report["gates"],
                "positive": report["positive"],
                "variants": [
                    {
                        "variant": variant["name"],
                        "central_dagger": variant["results"][
                            "central_dagger"
                        ]["success_rate"],
                        "local_bc": variant["results"][
                            "local_bc"
                        ]["success_rate"],
                        "local_dagger": variant["results"][
                            "local_dagger"
                        ]["success_rate"],
                        "local_violations": variant["results"][
                            "local_dagger"
                        ]["violation_rate"],
                        "local_min_separation": variant["results"][
                            "local_dagger"
                        ]["min_min_separation"],
                    }
                    for variant in report["variants"]
                ],
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_drone_crossing_swap_sensor_sweep(
    args: argparse.Namespace,
) -> int:
    seeds = tuple(int(value) for value in args.seeds.split(","))
    sensor_ranges = tuple(
        float(value) for value in args.sensor_ranges.split(",")
    )
    cfg = DroneCrossingSwapSensorSweepConfig(
        eval_seeds=seeds,
        sensor_ranges=sensor_ranges,
        transfer_source_range=args.transfer_source_range,
        train_episodes=args.train_episodes,
        dagger_rounds=args.dagger_rounds,
        dagger_episodes=args.dagger_episodes,
        train_seed_start=args.train_seed_start,
        hidden=args.hidden,
        max_iter=args.max_iter,
    )
    report = run_drone_crossing_swap_sensor_sweep(cfg)
    path = write_drone_crossing_swap_sensor_sweep_report(
        args.out, report
    )
    print(
        json.dumps(
            {
                "report": str(path),
                "gates": report["gates"],
                "positive": report["positive"],
                "sweep": [
                    {
                        "sensor_range": item["sensor_range"],
                        "bc": item["results"]["local_bc"][
                            "success_rate"
                        ],
                        "dagger": item["results"]["local_dagger"][
                            "success_rate"
                        ],
                        "violations": item["results"][
                            "local_dagger"
                        ]["violation_rate"],
                    }
                    for item in report["sweep"]
                ],
                "transfer": [
                    {
                        "eval_sensor_range": item[
                            "eval_sensor_range"
                        ],
                        "success": item["results"]["success_rate"],
                        "violations": item["results"][
                            "violation_rate"
                        ],
                    }
                    for item in report["transfer"]
                ],
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_drone_crossing_swap_geometry_range(
    args: argparse.Namespace,
) -> int:
    seeds = tuple(
        int(value) for value in args.seeds.split(",")
    )
    sensor_ranges = tuple(
        float(value)
        for value in args.sensor_ranges.split(",")
    )
    eval_sensor_ranges = tuple(
        float(value)
        for value in args.eval_sensor_ranges.split(",")
    )
    cfg = DroneCrossingSwapGeometryRangeConfig(
        eval_seeds=seeds,
        sensor_ranges=sensor_ranges,
        eval_sensor_ranges=eval_sensor_ranges,
        control_sensor_range=args.control_sensor_range,
        control_episodes=args.control_episodes,
        augmented_episodes=args.augmented_episodes,
        dagger_rounds=args.dagger_rounds,
        train_seed_start=args.train_seed_start,
        hidden=args.hidden,
        max_iter=args.max_iter,
    )
    report = run_drone_crossing_swap_geometry_range(cfg)
    path = write_drone_crossing_swap_geometry_range_report(
        args.out, report
    )
    print(
        json.dumps(
            {
                "report": str(path),
                "gates": report["gates"],
                "positive": report["positive"],
                "rows": report["rows"],
                "summary": report["summary"],
                "replay": report["replay"],
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_drone_crossing_swap_range_augmented(
    args: argparse.Namespace,
) -> int:
    seeds = tuple(int(value) for value in args.seeds.split(","))
    sensor_ranges = tuple(
        float(value) for value in args.sensor_ranges.split(",")
    )
    cfg = DroneCrossingSwapRangeAugmentedConfig(
        eval_seeds=seeds,
        sensor_ranges=sensor_ranges,
        control_sensor_range=args.control_sensor_range,
        control_episodes=args.control_episodes,
        augmented_episodes=args.augmented_episodes,
        dagger_rounds=args.dagger_rounds,
        train_seed_start=args.train_seed_start,
        hidden=args.hidden,
        max_iter=args.max_iter,
    )
    report = run_drone_crossing_swap_range_augmented(cfg)
    path = write_drone_crossing_swap_range_augmented_report(
        args.out, report
    )
    print(
        json.dumps(
            {
                "report": str(path),
                "gates": report["gates"],
                "positive": report["positive"],
                "ranges": [
                    {
                        "sensor_range": item["sensor_range"],
                        "control_dagger": item["control_dagger"][
                            "success_rate"
                        ],
                        "augmented_bc": item["augmented_bc"][
                            "success_rate"
                        ],
                        "augmented_dagger": item[
                            "augmented_dagger"
                        ]["success_rate"],
                        "augmented_violations": item[
                            "augmented_dagger"
                        ]["violation_rate"],
                    }
                    for item in report["ranges"]
                ],
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_drone_crossing_swap_threshold_sweep(
    args: argparse.Namespace,
) -> int:
    seeds = tuple(int(value) for value in args.seeds.split(","))
    thresholds = tuple(
        float(value) for value in args.thresholds.split(",")
    )
    cfg = DroneCrossingSwapThresholdSweepConfig(
        eval_seeds=seeds,
        thresholds=thresholds,
        separation_min=args.separation_min,
        safety_margin_high=args.safety_margin_high,
        train_episodes=args.train_episodes,
        dagger_rounds=args.dagger_rounds,
        dagger_episodes=args.dagger_episodes,
        train_seed_start=args.train_seed_start,
        hidden=args.hidden,
        max_iter=args.max_iter,
        sensor_range=args.sensor_range,
    )
    report = run_drone_crossing_swap_threshold_sweep(cfg)
    path = write_drone_crossing_swap_threshold_sweep_report(
        args.out, report
    )
    print(
        json.dumps(
            {
                "report": str(path),
                "gates": report["gates"],
                "positive": report["positive"],
                "margins": report["policy_margins"],
                "thresholds": [
                    {
                        "threshold": item["threshold"],
                        "teacher": item["results"]["teacher"][
                            "success_rate"
                        ],
                        "local_bc": item["results"]["local_bc"][
                            "success_rate"
                        ],
                        "local_dagger": item["results"][
                            "local_dagger"
                        ]["success_rate"],
                    }
                    for item in report["sweep"]
                ],
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_drone_collision_swap(args: argparse.Namespace) -> int:
    seeds = tuple(int(value) for value in args.seeds.split(","))
    cfg = DroneCollisionSwapConfig(
        seeds=seeds,
        max_steps=args.max_steps,
        collision_radius=args.collision_radius,
        kp=args.kp,
        kd=args.kd,
        avoid_radius=args.avoid_radius,
        repulsion=args.repulsion,
        side_gain=args.side_gain,
    )
    report = run_drone_collision_swap(cfg)
    path = write_drone_collision_swap_report(args.out, report)
    print(
        json.dumps(
            {
                "report": str(path),
                "gates": report["gates"],
                "positive": report["positive"],
                "results": {
                    name: {
                        "success": row["success_rate"],
                        "world_success": row["world_success_rate"],
                        "collisions": row["collision_rate"],
                        "min_separation": row[
                            "min_min_separation"
                        ],
                        "score": row["mean_score"],
                    }
                    for name, row in report["results"].items()
                },
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_drone_collision_swap_radius_sweep(
    args: argparse.Namespace,
) -> int:
    seeds = tuple(int(value) for value in args.seeds.split(","))
    radii = tuple(
        float(value) for value in args.radii.split(",")
    )
    cfg = DroneCollisionSwapRadiusSweepConfig(
        eval_seeds=seeds,
        radii=radii,
        base_collision_radius=args.base_collision_radius,
        safety_margin_high=args.safety_margin_high,
        train_episodes=args.train_episodes,
        dagger_rounds=args.dagger_rounds,
        dagger_episodes=args.dagger_episodes,
        train_seed_start=args.train_seed_start,
        hidden=args.hidden,
        max_iter=args.max_iter,
        sensor_range=args.sensor_range,
    )
    report = run_drone_collision_swap_radius_sweep(cfg)
    path = write_drone_collision_swap_radius_sweep_report(
        args.out, report
    )
    print(
        json.dumps(
            {
                "report": str(path),
                "gates": report["gates"],
                "positive": report["positive"],
                "margins": report["policy_margins"],
                "sweep": [
                    {
                        "radius": item["radius"],
                        "teacher": item["results"]["teacher"][
                            "success_rate"
                        ],
                        "local_dagger": item["results"][
                            "local_dagger"
                        ]["success_rate"],
                        "independent_collisions": item["results"][
                            "independent"
                        ]["collision_rate"],
                    }
                    for item in report["sweep"]
                ],
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_drone_collision_crossing(
    args: argparse.Namespace,
) -> int:
    seeds = tuple(int(value) for value in args.seeds.split(","))
    cfg = DroneCollisionCrossingConfig(
        seeds=seeds,
        max_steps=args.max_steps,
        collision_radius=args.collision_radius,
        kp=args.kp,
        kd=args.kd,
        avoid_radius=args.avoid_radius,
        repulsion=args.repulsion,
        side_gain=args.side_gain,
    )
    report = run_drone_collision_crossing(cfg)
    path = write_drone_collision_crossing_report(
        args.out, report
    )
    print(
        json.dumps(
            {
                "report": str(path),
                "gates": report["gates"],
                "positive": report["positive"],
                "results": {
                    name: {
                        "success": row["success_rate"],
                        "world_success": row[
                            "world_success_rate"
                        ],
                        "collisions": row["collision_rate"],
                        "min_separation": row[
                            "min_min_separation"
                        ],
                        "score": row["mean_score"],
                    }
                    for name, row in report["results"].items()
                },
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_drone_corridor_swap(
    args: argparse.Namespace,
) -> int:
    seeds = tuple(int(value) for value in args.seeds.split(","))
    cfg = DroneCorridorSwapConfig(
        seeds=seeds,
        max_steps=args.max_steps,
        collision_radius=args.collision_radius,
        kp=args.kp,
        kd=args.kd,
        avoid_radius=args.avoid_radius,
        repulsion=args.repulsion,
        side_gain=args.side_gain,
        settle_radius=args.settle_radius,
    )
    report = run_drone_corridor_swap(cfg)
    path = write_drone_corridor_swap_report(
        args.out, report
    )
    print(
        json.dumps(
            {
                "report": str(path),
                "gates": report["gates"],
                "positive": report["positive"],
                "results": {
                    name: {
                        "success": row["success_rate"],
                        "world_success": row[
                            "world_success_rate"
                        ],
                        "collisions": row["collision_rate"],
                        "min_separation": row[
                            "min_min_separation"
                        ],
                        "score": row["mean_score"],
                    }
                    for name, row in report["results"].items()
                },
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_drone_corridor_swap_local_bc(
    args: argparse.Namespace,
) -> int:
    seeds = tuple(int(value) for value in args.seeds.split(","))
    cfg = DroneCorridorSwapLocalBCConfig(
        eval_seeds=seeds,
        train_episodes=args.train_episodes,
        train_seed_start=args.train_seed_start,
        dagger_rounds=args.dagger_rounds,
        dagger_episodes=args.dagger_episodes,
        hidden=args.hidden,
        max_iter=args.max_iter,
        sensor_range=args.sensor_range,
        teacher_settle_radius=args.teacher_settle_radius,
    )
    report = run_drone_corridor_swap_local_bc(cfg)
    path = write_drone_corridor_swap_local_bc_report(
        args.out, report
    )
    print(
        json.dumps(
            {
                "report": str(path),
                "gates": report["gates"],
                "positive": report["positive"],
                "rows": report["rows"],
                "results": {
                    name: {
                        "success": row["success_rate"],
                        "world_success": row[
                            "world_success_rate"
                        ],
                        "collisions": row["collision_rate"],
                        "min_separation": row[
                            "min_min_separation"
                        ],
                        "score": row["mean_score"],
                    }
                    for name, row in report["results"].items()
                },
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_drone_corridor_swap_robustness(
    args: argparse.Namespace,
) -> int:
    seeds = tuple(int(value) for value in args.seeds.split(","))
    cfg = DroneCorridorSwapRobustnessConfig(
        eval_seeds=seeds,
        train_episodes=args.train_episodes,
        dagger_rounds=args.dagger_rounds,
        dagger_episodes=args.dagger_episodes,
        train_seed_start=args.train_seed_start,
        hidden=args.hidden,
        max_iter=args.max_iter,
        sensor_range=args.sensor_range,
        teacher_settle_radius=args.teacher_settle_radius,
    )
    report = run_drone_corridor_swap_robustness(cfg)
    path = write_drone_corridor_swap_robustness_report(
        args.out, report
    )
    print(
        json.dumps(
            {
                "report": str(path),
                "gates": report["gates"],
                "positive": report["positive"],
                "rows": report["rows"],
                "summary": report["summary"],
                "variants": {
                    item["name"]: {
                        "teacher": item["results"]["teacher"][
                            "success_rate"
                        ],
                        "local_bc": item["results"]["local_bc"][
                            "success_rate"
                        ],
                        "local_dagger": item["results"][
                            "local_dagger"
                        ]["success_rate"],
                        "dagger_collisions": item["results"][
                            "local_dagger"
                        ]["collision_rate"],
                        "dagger_min_sep": item["results"][
                            "local_dagger"
                        ]["min_min_separation"],
                    }
                    for item in report["variants"]
                },
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_drone_corridor_swap_coverage(
    args: argparse.Namespace,
) -> int:
    seeds = tuple(int(value) for value in args.seeds.split(","))
    cfg = DroneCorridorSwapCoverageConfig(
        eval_seeds=seeds,
        control_episodes=args.control_episodes,
        coverage_episodes=args.coverage_episodes,
        train_seed_start=args.train_seed_start,
        dagger_rounds=args.dagger_rounds,
        hidden=args.hidden,
        max_iter=args.max_iter,
        sensor_range=args.sensor_range,
        teacher_settle_radius=args.teacher_settle_radius,
    )
    report = run_drone_corridor_swap_coverage(cfg)
    path = write_drone_corridor_swap_coverage_report(
        args.out, report
    )
    print(
        json.dumps(
            {
                "report": str(path),
                "gates": report["gates"],
                "positive": report["positive"],
                "rows": report["rows"],
                "summary": report["summary"],
                "variants": {
                    item["name"]: {
                        "split": item["split"],
                        "control_dagger": item["results"][
                            "control_dagger"
                        ]["success_rate"],
                        "coverage_bc": item["results"][
                            "coverage_bc"
                        ]["success_rate"],
                        "coverage_dagger": item["results"][
                            "coverage_dagger"
                        ]["success_rate"],
                        "coverage_collisions": item["results"][
                            "coverage_dagger"
                        ]["collision_rate"],
                        "coverage_min_sep": item["results"][
                            "coverage_dagger"
                        ]["min_min_separation"],
                    }
                    for item in report["variants"]
                },
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_drone_formation_convoy(
    args: argparse.Namespace,
) -> int:
    seeds = tuple(int(value) for value in args.seeds.split(","))
    cfg = DroneFormationConvoyConfig(
        seeds=seeds,
        max_steps=args.max_steps,
        collision_radius=args.collision_radius,
        formation_radius_max=args.formation_radius_max,
        corridor_half_width=args.corridor_half_width,
        kp=args.kp,
        kd=args.kd,
        rotation_steps=args.rotation_steps,
        avoid_radius=args.avoid_radius,
        repulsion=args.repulsion,
        side_gain=args.side_gain,
        settle_radius=args.settle_radius,
    )
    report = run_drone_formation_convoy(cfg)
    path = write_drone_formation_convoy_report(
        args.out, report
    )
    print(
        json.dumps(
            {
                "report": str(path),
                "gates": report["gates"],
                "positive": report["positive"],
                "results": {
                    name: {
                        "task_success": row["success_rate"],
                        "world_success": row["world_success_rate"],
                        "collisions": row["collision_rate"],
                        "violations": row["violation_rate"],
                        "formation_violations": row[
                            "formation_violation_rate"
                        ],
                        "corridor_violations": row[
                            "corridor_violation_rate"
                        ],
                        "min_separation": row[
                            "min_min_separation"
                        ],
                        "peak_formation_radius": row[
                            "peak_formation_radius"
                        ],
                        "score": row["mean_score"],
                    }
                    for name, row in report["results"].items()
                },
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_drone_formation_convoy_local_bc(
    args: argparse.Namespace,
) -> int:
    seeds = tuple(int(value) for value in args.seeds.split(","))
    cfg = DroneFormationConvoyLocalBCConfig(
        eval_seeds=seeds,
        train_episodes=args.train_episodes,
        train_seed_start=args.train_seed_start,
        dagger_rounds=args.dagger_rounds,
        dagger_episodes=args.dagger_episodes,
        hidden=args.hidden,
        max_iter=args.max_iter,
        sensor_range=args.sensor_range,
    )
    report = run_drone_formation_convoy_local_bc(cfg)
    path = write_drone_formation_convoy_local_bc_report(
        args.out, report
    )
    print(
        json.dumps(
            {
                "report": str(path),
                "gates": report["gates"],
                "positive": report["positive"],
                "rows": report["rows"],
                "results": {
                    name: {
                        "task_success": row["success_rate"],
                        "world_success": row["world_success_rate"],
                        "collisions": row["collision_rate"],
                        "violations": row["violation_rate"],
                        "formation_violations": row[
                            "formation_violation_rate"
                        ],
                        "corridor_violations": row[
                            "corridor_violation_rate"
                        ],
                        "min_separation": row[
                            "min_min_separation"
                        ],
                        "peak_formation_radius": row[
                            "peak_formation_radius"
                        ],
                        "score": row["mean_score"],
                    }
                    for name, row in report["results"].items()
                },
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_drone_formation_convoy_robustness(
    args: argparse.Namespace,
) -> int:
    seeds = tuple(int(value) for value in args.seeds.split(","))
    cfg = DroneFormationConvoyRobustnessConfig(
        eval_seeds=seeds,
        train_episodes=args.train_episodes,
        dagger_rounds=args.dagger_rounds,
        dagger_episodes=args.dagger_episodes,
        train_seed_start=args.train_seed_start,
        hidden=args.hidden,
        max_iter=args.max_iter,
        sensor_range=args.sensor_range,
        max_steps=args.max_steps,
        rotation_steps=args.rotation_steps,
    )
    report = run_drone_formation_convoy_robustness(cfg)
    path = write_drone_formation_convoy_robustness_report(
        args.out, report
    )
    print(
        json.dumps(
            {
                "report": str(path),
                "gates": report["gates"],
                "positive": report["positive"],
                "rows": report["rows"],
                "summary": report["summary"],
                "variants": {
                    item["name"]: {
                        "teacher": item["results"]["teacher"][
                            "success_rate"
                        ],
                        "local_bc": item["results"]["local_bc"][
                            "success_rate"
                        ],
                        "local_dagger": item["results"][
                            "local_dagger"
                        ]["success_rate"],
                        "dagger_collisions": item["results"][
                            "local_dagger"
                        ]["collision_rate"],
                        "dagger_violations": item["results"][
                            "local_dagger"
                        ]["violation_rate"],
                        "dagger_min_sep": item["results"][
                            "local_dagger"
                        ]["min_min_separation"],
                    }
                    for item in report["variants"]
                },
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_drone_formation_convoy_coverage(
    args: argparse.Namespace,
) -> int:
    seeds = tuple(int(value) for value in args.seeds.split(","))
    cfg = DroneFormationConvoyCoverageConfig(
        eval_seeds=seeds,
        control_episodes=args.control_episodes,
        coverage_episodes=args.coverage_episodes,
        train_seed_start=args.train_seed_start,
        dagger_rounds=args.dagger_rounds,
        hidden=args.hidden,
        max_iter=args.max_iter,
        sensor_range=args.sensor_range,
    )
    report = run_drone_formation_convoy_coverage(cfg)
    path = write_drone_formation_convoy_coverage_report(
        args.out, report
    )
    print(
        json.dumps(
            {
                "report": str(path),
                "gates": report["gates"],
                "positive": report["positive"],
                "rows": report["rows"],
                "summary": report["summary"],
                "variants": {
                    item["name"]: {
                        "split": item["split"],
                        "control_dagger": item["results"][
                            "control_dagger"
                        ]["success_rate"],
                        "coverage_bc": item["results"][
                            "coverage_bc"
                        ]["success_rate"],
                        "coverage_dagger": item["results"][
                            "coverage_dagger"
                        ]["success_rate"],
                        "coverage_collisions": item["results"][
                            "coverage_dagger"
                        ]["collision_rate"],
                        "coverage_violations": item["results"][
                            "coverage_dagger"
                        ]["violation_rate"],
                        "coverage_min_sep": item["results"][
                            "coverage_dagger"
                        ]["min_min_separation"],
                    }
                    for item in report["variants"]
                },
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_drone_formation_convoy_noise(
    args: argparse.Namespace,
) -> int:
    seeds = tuple(int(value) for value in args.seeds.split(","))
    train_levels = tuple(
        float(value)
        for value in args.train_noise_levels.split(",")
    )
    eval_levels = tuple(
        float(value)
        for value in args.eval_noise_levels.split(",")
    )
    cfg = DroneFormationConvoyNoiseConfig(
        eval_seeds=seeds,
        clean_episodes=args.clean_episodes,
        noisy_episodes=args.noisy_episodes,
        train_seed_start=args.train_seed_start,
        dagger_rounds=args.dagger_rounds,
        hidden=args.hidden,
        max_iter=args.max_iter,
        sensor_range=args.sensor_range,
        train_noise_levels=train_levels,
        eval_noise_levels=eval_levels,
    )
    report = run_drone_formation_convoy_noise(cfg)
    path = write_drone_formation_convoy_noise_report(
        args.out, report
    )
    print(
        json.dumps(
            {
                "report": str(path),
                "gates": report["gates"],
                "positive": report["positive"],
                "rows": report["rows"],
                "levels": [
                    {
                        "noise_scale": item["noise_scale"],
                        "results": {
                            name: {
                                "task_success": row[
                                    "success_rate"
                                ],
                                "collisions": row[
                                    "collision_rate"
                                ],
                                "violations": row[
                                    "violation_rate"
                                ],
                                "min_separation": row[
                                    "min_min_separation"
                                ],
                                "score": row["mean_score"],
                            }
                            for name, row in item[
                                "results"
                            ].items()
                        },
                    }
                    for item in report["levels"]
                ],
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_drone_formation_convoy_noise_history(
    args: argparse.Namespace,
) -> int:
    seeds = tuple(int(value) for value in args.seeds.split(","))
    train_levels = tuple(
        float(value)
        for value in args.train_noise_levels.split(",")
    )
    eval_levels = tuple(
        float(value)
        for value in args.eval_noise_levels.split(",")
    )
    cfg = DroneFormationConvoyNoiseHistoryConfig(
        eval_seeds=seeds,
        train_episodes=args.train_episodes,
        train_seed_start=args.train_seed_start,
        dagger_rounds=args.dagger_rounds,
        hidden=args.hidden,
        max_iter=args.max_iter,
        sensor_range=args.sensor_range,
        window=args.window,
        train_noise_levels=train_levels,
        eval_noise_levels=eval_levels,
    )
    report = run_drone_formation_convoy_noise_history(cfg)
    path = write_drone_formation_convoy_noise_history_report(
        args.out, report
    )
    print(
        json.dumps(
            {
                "report": str(path),
                "gates": report["gates"],
                "positive": report["positive"],
                "rows": report["rows"],
                "window": report["config"]["window"],
                "levels": [
                    {
                        "noise_scale": item["noise_scale"],
                        "results": {
                            name: {
                                "task_success": row[
                                    "success_rate"
                                ],
                                "collisions": row[
                                    "collision_rate"
                                ],
                                "violations": row[
                                    "violation_rate"
                                ],
                                "score": row["mean_score"],
                            }
                            for name, row in item[
                                "results"
                            ].items()
                        },
                    }
                    for item in report["levels"]
                ],
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_drone_formation_convoy_delay(
    args: argparse.Namespace,
) -> int:
    seeds = tuple(int(value) for value in args.seeds.split(","))
    delays = tuple(
        int(value) for value in args.delays.split(",")
    )
    cfg = DroneFormationConvoyDelayConfig(
        eval_seeds=seeds,
        delays=delays,
        train_episodes=args.train_episodes,
        train_seed_start=args.train_seed_start,
        dagger_rounds=args.dagger_rounds,
        hidden=args.hidden,
        max_iter=args.max_iter,
        sensor_range=args.sensor_range,
        max_steps=args.max_steps,
        rotation_steps=args.rotation_steps,
        replay_delay=args.replay_delay,
    )
    report = run_drone_formation_convoy_delay(cfg)
    path = write_drone_formation_convoy_delay_report(
        args.out, report
    )
    print(
        json.dumps(
            {
                "report": str(path),
                "gates": report["gates"],
                "positive": report["positive"],
                "rows": report["rows"],
                "levels": [
                    {
                        "delay_steps": item["delay_steps"],
                        "results": {
                            name: {
                                "task_success": row[
                                    "success_rate"
                                ],
                                "collisions": row[
                                    "collision_rate"
                                ],
                                "violations": row[
                                    "violation_rate"
                                ],
                                "min_separation": row[
                                    "min_min_separation"
                                ],
                                "peak_formation_radius": row[
                                    "peak_formation_radius"
                                ],
                            }
                            for name, row in item[
                                "results"
                            ].items()
                        },
                    }
                    for item in report["levels"]
                ],
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_drone_moving_formation(
    args: argparse.Namespace,
) -> int:
    seeds = tuple(int(value) for value in args.seeds.split(","))
    cfg = DroneMovingFormationConfig(
        seeds=seeds,
        max_steps=args.max_steps,
        collision_radius=args.collision_radius,
        target_center_x=args.target_center_x,
        target_velocity=(args.target_vx, args.target_vy),
        formation_radius_max=args.formation_radius_max,
        corridor_half_width=args.corridor_half_width,
        kp=args.kp,
        kd=args.kd,
        rotation_steps=args.rotation_steps,
        avoid_radius=args.avoid_radius,
        repulsion=args.repulsion,
        side_gain=args.side_gain,
        settle_radius=args.settle_radius,
    )
    report = run_drone_moving_formation(cfg)
    path = write_drone_moving_formation_report(
        args.out, report
    )
    print(
        json.dumps(
            {
                "report": str(path),
                "gates": report["gates"],
                "positive": report["positive"],
                "results": {
                    name: {
                        "task_success": row["success_rate"],
                        "world_success": row[
                            "world_success_rate"
                        ],
                        "collisions": row["collision_rate"],
                        "violations": row["violation_rate"],
                        "formation_violations": row[
                            "formation_violation_rate"
                        ],
                        "corridor_violations": row[
                            "corridor_violation_rate"
                        ],
                        "min_separation": row[
                            "min_min_separation"
                        ],
                        "peak_formation_radius": row[
                            "peak_formation_radius"
                        ],
                        "score": row["mean_score"],
                    }
                    for name, row in report[
                        "results"
                    ].items()
                },
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_drone_moving_formation_local_bc(
    args: argparse.Namespace,
) -> int:
    seeds = tuple(int(value) for value in args.seeds.split(","))
    cfg = DroneMovingFormationLocalBCConfig(
        eval_seeds=seeds,
        train_episodes=args.train_episodes,
        train_seed_start=args.train_seed_start,
        dagger_rounds=args.dagger_rounds,
        dagger_episodes=args.dagger_episodes,
        hidden=args.hidden,
        max_iter=args.max_iter,
        sensor_range=args.sensor_range,
    )
    report = run_drone_moving_formation_local_bc(cfg)
    path = write_drone_moving_formation_local_bc_report(
        args.out, report
    )
    print(
        json.dumps(
            {
                "report": str(path),
                "gates": report["gates"],
                "positive": report["positive"],
                "rows": report["rows"],
                "results": {
                    name: {
                        "task_success": row["success_rate"],
                        "world_success": row[
                            "world_success_rate"
                        ],
                        "collisions": row["collision_rate"],
                        "violations": row["violation_rate"],
                        "formation_violations": row[
                            "formation_violation_rate"
                        ],
                        "corridor_violations": row[
                            "corridor_violation_rate"
                        ],
                        "min_separation": row[
                            "min_min_separation"
                        ],
                        "peak_formation_radius": row[
                            "peak_formation_radius"
                        ],
                        "score": row["mean_score"],
                    }
                    for name, row in report[
                        "results"
                    ].items()
                },
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_drone_moving_formation_velocity(
    args: argparse.Namespace,
) -> int:
    seeds = tuple(int(value) for value in args.seeds.split(","))
    cfg = DroneMovingFormationVelocityConfig(
        eval_seeds=seeds,
        train_episodes=args.train_episodes,
        train_seed_start=args.train_seed_start,
        dagger_rounds=args.dagger_rounds,
        hidden=args.hidden,
        max_iter=args.max_iter,
        sensor_range=args.sensor_range,
        max_steps=args.max_steps,
        rotation_steps=args.rotation_steps,
    )
    report = run_drone_moving_formation_velocity(cfg)
    path = write_drone_moving_formation_velocity_report(
        args.out, report
    )
    print(
        json.dumps(
            {
                "report": str(path),
                "gates": report["gates"],
                "positive": report["positive"],
                "rows": report["rows"],
                "summary": report["summary"],
                "variants": {
                    item["name"]: {
                        "target_velocity": item[
                            "target_velocity"
                        ],
                        "split": item["split"],
                        "teacher": item["results"][
                            "teacher"
                        ]["success_rate"],
                        "local_bc": item["results"]["local_bc"][
                            "success_rate"
                        ],
                        "local_dagger": item["results"][
                            "local_dagger"
                        ]["success_rate"],
                        "velocity_bc": item["results"][
                            "velocity_bc"
                        ]["success_rate"],
                        "velocity_dagger": item["results"][
                            "velocity_dagger"
                        ]["success_rate"],
                        "collisions": item["results"][
                            "velocity_dagger"
                        ]["collision_rate"],
                        "violations": item["results"][
                            "velocity_dagger"
                        ]["violation_rate"],
                    }
                    for item in report["variants"]
                },
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_drone_moving_formation_velocity_coverage(
    args: argparse.Namespace,
) -> int:
    seeds = tuple(int(value) for value in args.seeds.split(","))
    cfg = DroneMovingFormationVelocityCoverageConfig(
        eval_seeds=seeds,
        control_episodes=args.control_episodes,
        coverage_episodes=args.coverage_episodes,
        train_seed_start=args.train_seed_start,
        dagger_rounds=args.dagger_rounds,
        hidden=args.hidden,
        max_iter=args.max_iter,
        sensor_range=args.sensor_range,
        max_steps=args.max_steps,
        rotation_steps=args.rotation_steps,
    )
    report = run_drone_moving_formation_velocity_coverage(cfg)
    path = (
        write_drone_moving_formation_velocity_coverage_report(
            args.out, report
        )
    )
    print(
        json.dumps(
            {
                "report": str(path),
                "gates": report["gates"],
                "positive": report["positive"],
                "rows": report["rows"],
                "summary": report["summary"],
                "variants": {
                    item["name"]: {
                        "split": item["split"],
                        "velocity": item["geometry"][
                            "target_velocity"
                        ],
                        "teacher": item["results"]["teacher"][
                            "success_rate"
                        ],
                        "control_dagger": item["results"][
                            "control_dagger"
                        ]["success_rate"],
                        "coverage_bc": item["results"][
                            "coverage_bc"
                        ]["success_rate"],
                        "coverage_dagger": item["results"][
                            "coverage_dagger"
                        ]["success_rate"],
                        "collisions": item["results"][
                            "coverage_dagger"
                        ]["collision_rate"],
                        "violations": item["results"][
                            "coverage_dagger"
                        ]["violation_rate"],
                    }
                    for item in report["variants"]
                },
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_drone_moving_formation_noise_coverage(
    args: argparse.Namespace,
) -> int:
    seeds = tuple(int(value) for value in args.seeds.split(","))
    train_levels = tuple(
        float(value)
        for value in args.train_noise_levels.split(",")
    )
    eval_levels = tuple(
        float(value)
        for value in args.eval_noise_levels.split(",")
    )
    cfg = DroneMovingFormationNoiseCoverageConfig(
        eval_seeds=seeds,
        control_episodes=args.control_episodes,
        noise_episodes=args.noise_episodes,
        train_seed_start=args.train_seed_start,
        dagger_rounds=args.dagger_rounds,
        hidden=args.hidden,
        max_iter=args.max_iter,
        sensor_range=args.sensor_range,
        train_noise_levels=train_levels,
        eval_noise_levels=eval_levels,
        max_steps=args.max_steps,
        rotation_steps=args.rotation_steps,
    )
    report = run_drone_moving_formation_noise_coverage(cfg)
    path = (
        write_drone_moving_formation_noise_coverage_report(
            args.out, report
        )
    )
    print(
        json.dumps(
            {
                "report": str(path),
                "gates": report["gates"],
                "positive": report["positive"],
                "rows": report["rows"],
                "summary": report["summary"],
                "replay": report["replay"],
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_drone_moving_formation_wind(
    args: argparse.Namespace,
) -> int:
    seeds = tuple(int(value) for value in args.seeds.split(","))
    cfg = DroneMovingFormationWindConfig(
        eval_seeds=seeds,
        control_episodes=args.control_episodes,
        wind_episodes=args.wind_episodes,
        train_seed_start=args.train_seed_start,
        dagger_rounds=args.dagger_rounds,
        hidden=args.hidden,
        max_iter=args.max_iter,
        sensor_range=args.sensor_range,
        max_steps=args.max_steps,
        rotation_steps=args.rotation_steps,
    )
    report = run_drone_moving_formation_wind(cfg)
    path = write_drone_moving_formation_wind_report(
        args.out, report
    )
    print(
        json.dumps(
            {
                "report": str(path),
                "gates": report["gates"],
                "positive": report["positive"],
                "rows": report["rows"],
                "summary": report["summary"],
                "variants": {
                    item["name"]: {
                        "split": item["split"],
                        "wind": item["wind"],
                        "teacher": item["results"]["teacher"][
                            "success_rate"
                        ],
                        "control_dagger": item["results"][
                            "control_dagger"
                        ]["success_rate"],
                        "wind_bc": item["results"]["wind_bc"][
                            "success_rate"
                        ],
                        "wind_dagger": item["results"][
                            "wind_dagger"
                        ]["success_rate"],
                        "collisions": item["results"][
                            "wind_dagger"
                        ]["collision_rate"],
                        "violations": item["results"][
                            "wind_dagger"
                        ]["violation_rate"],
                        "min_separation": item["results"][
                            "wind_dagger"
                        ]["min_min_separation"],
                    }
                    for item in report["variants"]
                },
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_drone_moving_formation_delay_coverage(
    args: argparse.Namespace,
) -> int:
    seeds = tuple(int(value) for value in args.seeds.split(","))
    delays = tuple(
        int(value) for value in args.delays.split(",")
    )
    train_delays = tuple(
        int(value)
        for value in args.train_delays.split(",")
    )
    cfg = DroneMovingFormationDelayCoverageConfig(
        eval_seeds=seeds,
        delays=delays,
        train_delays=train_delays,
        control_episodes=args.control_episodes,
        delay_episodes=args.delay_episodes,
        train_seed_start=args.train_seed_start,
        dagger_rounds=args.dagger_rounds,
        hidden=args.hidden,
        max_iter=args.max_iter,
        sensor_range=args.sensor_range,
        max_steps=args.max_steps,
        rotation_steps=args.rotation_steps,
        replay_delay=args.replay_delay,
    )
    report = run_drone_moving_formation_delay_coverage(cfg)
    path = write_drone_moving_formation_delay_coverage_report(
        args.out, report
    )
    print(
        json.dumps(
            {
                "report": str(path),
                "gates": report["gates"],
                "positive": report["positive"],
                "rows": report["rows"],
                "summary": report["summary"],
                "levels": [
                    {
                        "delay_steps": item["delay_steps"],
                        "results": {
                            name: {
                                "task_success": row[
                                    "success_rate"
                                ],
                                "collisions": row[
                                    "collision_rate"
                                ],
                                "violations": row[
                                    "violation_rate"
                                ],
                                "min_separation": row[
                                    "min_min_separation"
                                ],
                                "peak_formation_radius": row[
                                    "peak_formation_radius"
                                ],
                            }
                            for name, row in item[
                                "results"
                            ].items()
                        },
                    }
                    for item in report["levels"]
                ],
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_drone_moving_formation_delay(
    args: argparse.Namespace,
) -> int:
    seeds = tuple(int(value) for value in args.seeds.split(","))
    delays = tuple(
        int(value) for value in args.delays.split(",")
    )
    cfg = DroneMovingFormationDelayConfig(
        eval_seeds=seeds,
        delays=delays,
        train_episodes=args.train_episodes,
        train_seed_start=args.train_seed_start,
        dagger_rounds=args.dagger_rounds,
        dagger_episodes=args.dagger_episodes,
        hidden=args.hidden,
        max_iter=args.max_iter,
        sensor_range=args.sensor_range,
        max_steps=args.max_steps,
        rotation_steps=args.rotation_steps,
        replay_delay=args.replay_delay,
    )
    report = run_drone_moving_formation_delay(cfg)
    path = write_drone_moving_formation_delay_report(
        args.out, report
    )
    print(
        json.dumps(
            {
                "report": str(path),
                "gates": report["gates"],
                "positive": report["positive"],
                "rows": report["rows"],
                "levels": [
                    {
                        "delay_steps": item["delay_steps"],
                        "results": {
                            name: {
                                "task_success": row[
                                    "success_rate"
                                ],
                                "world_success": row[
                                    "world_success_rate"
                                ],
                                "collisions": row[
                                    "collision_rate"
                                ],
                                "violations": row[
                                    "violation_rate"
                                ],
                                "min_separation": row[
                                    "min_min_separation"
                                ],
                                "peak_formation_radius": row[
                                    "peak_formation_radius"
                                ],
                            }
                            for name, row in item[
                                "results"
                            ].items()
                        },
                    }
                    for item in report["levels"]
                ],
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_drone_moving_formation_coverage(
    args: argparse.Namespace,
) -> int:
    seeds = tuple(int(value) for value in args.seeds.split(","))
    cfg = DroneMovingFormationCoverageConfig(
        eval_seeds=seeds,
        control_episodes=args.control_episodes,
        coverage_episodes=args.coverage_episodes,
        train_seed_start=args.train_seed_start,
        dagger_rounds=args.dagger_rounds,
        hidden=args.hidden,
        max_iter=args.max_iter,
        sensor_range=args.sensor_range,
        max_steps=args.max_steps,
        rotation_steps=args.rotation_steps,
    )
    report = run_drone_moving_formation_coverage(cfg)
    path = write_drone_moving_formation_coverage_report(
        args.out, report
    )
    print(
        json.dumps(
            {
                "report": str(path),
                "gates": report["gates"],
                "positive": report["positive"],
                "rows": report["rows"],
                "summary": report["summary"],
                "variants": {
                    item["name"]: {
                        "split": item["split"],
                        "control_dagger": item["results"][
                            "control_dagger"
                        ]["success_rate"],
                        "coverage_bc": item["results"][
                            "coverage_bc"
                        ]["success_rate"],
                        "coverage_dagger": item["results"][
                            "coverage_dagger"
                        ]["success_rate"],
                        "collisions": item["results"][
                            "coverage_dagger"
                        ]["collision_rate"],
                        "violations": item["results"][
                            "coverage_dagger"
                        ]["violation_rate"],
                        "min_separation": item["results"][
                            "coverage_dagger"
                        ]["min_min_separation"],
                    }
                    for item in report["variants"]
                },
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_drone_moving_formation_flight_log(
    args: argparse.Namespace,
) -> int:
    seeds = tuple(
        int(value) for value in args.seeds.split(",")
    )
    levels = tuple(
        float(value)
        for value in args.perturbation_levels.split(",")
    )
    cfg = DroneMovingFormationFlightLogConfig(
        eval_seeds=seeds,
        clean_episodes=args.clean_episodes,
        matched_clean_episodes=args.matched_clean_episodes,
        recovery_episodes=args.recovery_episodes,
        perturbation_levels=levels,
        train_seed_start=args.train_seed_start,
        hidden=args.hidden,
        max_iter=args.max_iter,
        sensor_range=args.sensor_range,
        max_steps=args.max_steps,
        rotation_steps=args.rotation_steps,
    )
    report = run_drone_moving_formation_flight_log(cfg)
    path = (
        write_drone_moving_formation_flight_log_report(
            args.out, report
        )
    )
    print(
        json.dumps(
            {
                "report": str(path),
                "gates": report["gates"],
                "positive": report["positive"],
                "rows": report["rows"],
                "summary": report["summary"],
                "replay": report["replay"],
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_drone_moving_formation_flight_log_coverage(
    args: argparse.Namespace,
) -> int:
    seeds = tuple(
        int(value) for value in args.seeds.split(",")
    )
    levels = tuple(
        float(value)
        for value in args.perturbation_levels.split(",")
    )
    cfg = DroneMovingFormationFlightLogCoverageConfig(
        eval_seeds=seeds,
        clean_episodes=args.clean_episodes,
        matched_clean_episodes=args.matched_clean_episodes,
        recovery_episodes=args.recovery_episodes,
        perturbation_levels=levels,
        train_seed_start=args.train_seed_start,
        hidden=args.hidden,
        max_iter=args.max_iter,
        sensor_range=args.sensor_range,
        max_steps=args.max_steps,
        rotation_steps=args.rotation_steps,
    )
    report = (
        run_drone_moving_formation_flight_log_coverage(cfg)
    )
    path = (
        write_drone_moving_formation_flight_log_coverage_report(
            args.out, report
        )
    )
    print(
        json.dumps(
            {
                "report": str(path),
                "gates": report["gates"],
                "positive": report["positive"],
                "rows": report["rows"],
                "summary": report["summary"],
                "replay": report["replay"],
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_drone_moving_formation_flight_log_coverage_scale(
    args: argparse.Namespace,
) -> int:
    seeds = tuple(
        int(value) for value in args.seeds.split(",")
    )
    levels = tuple(
        float(value)
        for value in args.perturbation_levels.split(",")
    )
    cfg = DroneMovingFormationFlightLogCoverageScaleConfig(
        eval_seeds=seeds,
        clean_episodes=args.clean_episodes,
        matched_clean_episodes=args.matched_clean_episodes,
        recovery_episodes=args.recovery_episodes,
        perturbation_levels=levels,
        train_seed_start=args.train_seed_start,
        hidden=args.hidden,
        max_iter=args.max_iter,
        sensor_range=args.sensor_range,
        max_steps=args.max_steps,
        rotation_steps=args.rotation_steps,
    )
    report = (
        run_drone_moving_formation_flight_log_coverage_scale(
            cfg
        )
    )
    path = write_drone_moving_formation_flight_log_coverage_scale_report(
        args.out, report
    )
    print(
        json.dumps(
            {
                "report": str(path),
                "gates": report["gates"],
                "positive": report["positive"],
                "rows": report["rows"],
                "summary": report["summary"],
                "replay": report["replay"],
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_drone_moving_formation_flight_log_coverage_reverse(
    args: argparse.Namespace,
) -> int:
    seeds = tuple(
        int(value) for value in args.seeds.split(",")
    )
    levels = tuple(
        float(value)
        for value in args.perturbation_levels.split(",")
    )
    cfg = DroneMovingFormationFlightLogCoverageReverseConfig(
        eval_seeds=seeds,
        clean_episodes=args.clean_episodes,
        matched_clean_episodes=args.matched_clean_episodes,
        recovery_episodes=args.recovery_episodes,
        perturbation_levels=levels,
        train_seed_start=args.train_seed_start,
        hidden=args.hidden,
        max_iter=args.max_iter,
        sensor_range=args.sensor_range,
        max_steps=args.max_steps,
        rotation_steps=args.rotation_steps,
    )
    report = (
        run_drone_moving_formation_flight_log_coverage_reverse(
            cfg
        )
    )
    path = write_drone_moving_formation_flight_log_coverage_reverse_report(
        args.out, report
    )
    print(
        json.dumps(
            {
                "report": str(path),
                "gates": report["gates"],
                "positive": report["positive"],
                "rows": report["rows"],
                "summary": report["summary"],
                "replay": report["replay"],
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_drone_moving_formation_noise(
    args: argparse.Namespace,
) -> int:
    seeds = tuple(int(value) for value in args.seeds.split(","))
    train_levels = tuple(
        float(value)
        for value in args.train_noise_levels.split(",")
    )
    eval_levels = tuple(
        float(value)
        for value in args.eval_noise_levels.split(",")
    )
    cfg = DroneMovingFormationNoiseConfig(
        eval_seeds=seeds,
        clean_episodes=args.clean_episodes,
        noisy_episodes=args.noisy_episodes,
        train_seed_start=args.train_seed_start,
        dagger_rounds=args.dagger_rounds,
        hidden=args.hidden,
        max_iter=args.max_iter,
        sensor_range=args.sensor_range,
        train_noise_levels=train_levels,
        eval_noise_levels=eval_levels,
    )
    report = run_drone_moving_formation_noise(cfg)
    path = write_drone_moving_formation_noise_report(
        args.out, report
    )
    print(
        json.dumps(
            {
                "report": str(path),
                "gates": report["gates"],
                "positive": report["positive"],
                "rows": report["rows"],
                "levels": [
                    {
                        "noise_scale": item["noise_scale"],
                        "results": {
                            name: {
                                "task_success": row[
                                    "success_rate"
                                ],
                                "world_success": row[
                                    "world_success_rate"
                                ],
                                "collisions": row[
                                    "collision_rate"
                                ],
                                "violations": row[
                                    "violation_rate"
                                ],
                                "formation_violations": row[
                                    "formation_violation_rate"
                                ],
                                "corridor_violations": row[
                                    "corridor_violation_rate"
                                ],
                                "min_separation": row[
                                    "min_min_separation"
                                ],
                                "score": row["mean_score"],
                            }
                            for name, row in item[
                                "results"
                            ].items()
                        },
                    }
                    for item in report["levels"]
                ],
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_drone_moving_formation_robustness(
    args: argparse.Namespace,
) -> int:
    seeds = tuple(int(value) for value in args.seeds.split(","))
    cfg = DroneMovingFormationRobustnessConfig(
        eval_seeds=seeds,
        train_episodes=args.train_episodes,
        dagger_rounds=args.dagger_rounds,
        dagger_episodes=args.dagger_episodes,
        train_seed_start=args.train_seed_start,
        hidden=args.hidden,
        max_iter=args.max_iter,
        sensor_range=args.sensor_range,
        max_steps=args.max_steps,
        rotation_steps=args.rotation_steps,
    )
    report = run_drone_moving_formation_robustness(cfg)
    path = write_drone_moving_formation_robustness_report(
        args.out, report
    )
    print(
        json.dumps(
            {
                "report": str(path),
                "gates": report["gates"],
                "positive": report["positive"],
                "rows": report["rows"],
                "summary": report["summary"],
                "variants": {
                    item["name"]: {
                        "teacher": item["results"]["teacher"][
                            "success_rate"
                        ],
                        "local_bc": item["results"]["local_bc"][
                            "success_rate"
                        ],
                        "local_dagger": item["results"][
                            "local_dagger"
                        ]["success_rate"],
                        "collisions": item["results"][
                            "local_dagger"
                        ]["collision_rate"],
                        "violations": item["results"][
                            "local_dagger"
                        ]["violation_rate"],
                        "min_separation": item["results"][
                            "local_dagger"
                        ]["min_min_separation"],
                    }
                    for item in report["variants"]
                },
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_drone_collision_crossing_local_bc(
    args: argparse.Namespace,
) -> int:
    seeds = tuple(int(value) for value in args.seeds.split(","))
    cfg = DroneCollisionCrossingLocalBCConfig(
        eval_seeds=seeds,
        train_episodes=args.train_episodes,
        train_seed_start=args.train_seed_start,
        dagger_rounds=args.dagger_rounds,
        dagger_episodes=args.dagger_episodes,
        hidden=args.hidden,
        max_iter=args.max_iter,
        sensor_range=args.sensor_range,
    )
    report = run_drone_collision_crossing_local_bc(cfg)
    path = write_drone_collision_crossing_local_bc_report(
        args.out, report
    )
    print(
        json.dumps(
            {
                "report": str(path),
                "gates": report["gates"],
                "positive": report["positive"],
                "rows": report["rows"],
                "results": {
                    name: {
                        "success": row["success_rate"],
                        "world_success": row[
                            "world_success_rate"
                        ],
                        "collisions": row["collision_rate"],
                        "min_separation": row[
                            "min_min_separation"
                        ],
                        "score": row["mean_score"],
                    }
                    for name, row in report["results"].items()
                },
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_drone_waypoint(args: argparse.Namespace) -> int:
    seeds = tuple(int(value) for value in args.seeds.split(","))
    cfg = DroneWaypointConfig(
        seeds=seeds,
        n_drones=args.drones,
        max_steps=args.max_steps,
        obstacle_count=args.obstacles,
        target_radius=args.target_radius,
    )
    report = run_drone_waypoint(cfg)
    path = write_drone_waypoint_report(args.out, report)
    print(
        json.dumps(
            {
                "report": str(path),
                "gates": report["gates"],
                "positive": report["positive"],
                "results": {
                    name: {
                        "score": row["mean_score"],
                        "success": row["success_rate"],
                        "steps": row["mean_steps"],
                    }
                    for name, row in report["results"].items()
                },
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_drone_control_dynamics(
    args: argparse.Namespace,
) -> int:
    train_seeds = tuple(
        int(value)
        for value in args.train_seeds.split(",")
    )
    test_seeds = tuple(
        int(value) for value in args.test_seeds.split(",")
    )
    shift_seeds = tuple(
        int(value) for value in args.shift_seeds.split(",")
    )
    cfg = DroneControlDynamicsConfig(
        train_seeds=train_seeds,
        test_seeds=test_seeds,
        shift_seeds=shift_seeds,
        horizon=args.horizon,
        episode_ticks=args.episode_ticks,
        n_drones=args.drones,
        hidden=args.hidden,
        max_iter=args.max_iter,
        bootstrap_samples=args.bootstrap_samples,
    )
    report = run_drone_control_dynamics(cfg)
    path = write_drone_control_dynamics_report(
        args.out, report
    )
    print(
        json.dumps(
            {
                "report": str(path),
                "gates": report["gates"],
                "positive": report["positive"],
                "rows": report["rows"],
                "summary": report["summary"],
                "replay": report["replay"],
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_drone_event_dynamics(
    args: argparse.Namespace,
) -> int:
    train_seeds = tuple(
        int(value)
        for value in args.train_seeds.split(",")
    )
    test_seeds = tuple(
        int(value) for value in args.test_seeds.split(",")
    )
    shift_wind_seeds = tuple(
        int(value)
        for value in args.shift_wind_seeds.split(",")
    )
    shift_speed_seeds = tuple(
        int(value)
        for value in args.shift_speed_seeds.split(",")
    )
    cfg = DroneEventDynamicsConfig(
        train_seeds=train_seeds,
        test_seeds=test_seeds,
        shift_wind_seeds=shift_wind_seeds,
        shift_speed_seeds=shift_speed_seeds,
        horizon=args.horizon,
        episode_ticks=args.episode_ticks,
        n_drones=args.drones,
        hidden=args.hidden,
        max_iter=args.max_iter,
        forest_estimators=args.forest_estimators,
        forest_min_samples_leaf=(
            args.forest_min_samples_leaf
        ),
        forest_random_state=args.forest_random_state,
        bootstrap_samples=args.bootstrap_samples,
    )
    report = run_drone_event_dynamics(cfg)
    path = write_drone_event_dynamics_report(
        args.out, report
    )
    print(
        json.dumps(
            {
                "report": str(path),
                "gates": report["gates"],
                "positive": report["positive"],
                "rows": report["rows"],
                "summary": report["summary"],
                "replay": report["replay"],
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_drone_smoke(args: argparse.Namespace) -> int:
    world = DroneWorld(
        DroneConfig(
            n_drones=args.drones,
            obstacle_count=args.obstacles,
            max_steps=args.steps,
        )
    )
    _, info = world.reset(args.seed)
    for _ in range(args.steps):
        if info["done"]:
            break
        _, _, done, _, info = world.step(
            [[0.0, 0.0] for _ in range(args.drones)]
        )
        if done:
            break
    print(
        json.dumps(
            {
                "world": "drone",
                "seed": args.seed,
                "steps": args.steps,
                "tick": info["tick"],
                "success": info["success"],
                "state_hash": world.state_hash(),
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_smoke(args: argparse.Namespace) -> int:
    config = load_config(args.config)
    ticks = min(args.ticks, config.ticks_per_episode)
    world = FactoryWorld(config)

    world.reset(args.seed)
    world.run_ticks(ticks)
    first_hash = world.state_hash()
    first_score = world.state.score
    first_entities = len(world.state.entities)

    world.reset(args.seed)
    world.run_ticks(ticks)
    second_hash = world.state_hash()

    summary = {
        "seed": args.seed,
        "ticks": ticks,
        "deterministic": first_hash == second_hash,
        "state_hash": first_hash,
        "score": first_score,
        "entities": first_entities,
        "delivered": {item.name: count for item, count in world.state.delivered.items()},
    }
    print(json.dumps(summary, indent=2, sort_keys=True))
    return 0 if first_hash == second_hash else 1


def cmd_dataset(args: argparse.Namespace) -> int:
    config = load_config(args.config)
    observation = build_observation(args.observation, config)
    task_config = ThroughputConfig(
        horizon=args.horizon,
        warmup_ticks=args.warmup,
        episode_ticks=args.ticks,
        sample_interval=args.interval,
    )
    task = ThroughputTask(config, task_config, observation)
    episodes = task.generate(args.episodes, args.seed_start)
    manifest = write_dataset(
        args.out,
        args.name,
        episodes,
        manifest_meta(config, task, observation, "future_score"),
    )

    world = FactoryWorld(config)
    for episode in episodes:
        validate_replay(
            world,
            {
                "seed": episode.seed,
                "sample_ticks": episode.sample_ticks,
                "state_hashes": episode.state_hashes,
                "actions": [],
            },
        )

    summary = {
        "dataset": str(Path(args.out)),
        "episodes": manifest["episodes"],
        "samples": manifest["stats"]["samples"],
        "splits": manifest["splits"],
        "labels": manifest["stats"]["labels"],
        "replays_validated": len(episodes),
    }
    print(json.dumps(summary, indent=2, sort_keys=True))
    return 0


def cmd_benchmark(args: argparse.Namespace) -> int:
    dataset = load_dataset(args.dataset)
    results = run_throughput_benchmark(dataset, args.out)
    print(json.dumps(results, indent=2, sort_keys=True))
    return 0


def cmd_suite(args: argparse.Namespace) -> int:
    suite = SuiteConfig(
        episodes=args.episodes,
        seed_start=args.seed_start,
        control_episodes=args.control_episodes,
        control_train_episodes=args.control_train_episodes,
    )
    results = run_suite(args.out, suite)
    print(json.dumps(results, indent=2, sort_keys=True))
    return 0


def cmd_shared_suite(args: argparse.Namespace) -> int:
    suite = SharedSuiteConfig(
        control_episodes=args.control_episodes,
        control_train_episodes=args.control_train_episodes,
        with_ci=not args.no_ci,
    )
    results = run_shared_suite(args.out, suite)
    summary = {
        "out": args.out,
        "dataset": results["dataset"]["stats"],
        "tasks": list(results["tasks"]),
        "duration_seconds": results["metadata"]["duration_seconds"],
        "replays_validated": results["metadata"]["replays_validated"],
    }
    print(json.dumps(summary, indent=2, sort_keys=True))
    return 0


def cmd_render(args: argparse.Namespace) -> int:
    try:
        from fabline.render.app import run_factory_viewer, run_replay_viewer
    except ImportError:
        print(
            "pygame is not installed; run "
            "`.venv/bin/pip install -e '.[render]'` or `make render-install`.",
            file=sys.stderr,
        )
        return 2

    config = load_config(args.config) if args.config else None
    faults = FaultConfig(enabled=True) if args.faults else FaultConfig()
    power = (
        PowerConfig(
            enabled=True,
            generator_count=1,
            generator_capacity=9,
            generator_radius=8,
        )
        if args.power
        else PowerConfig()
    )
    if args.screenshot:
        run_factory_viewer(
            config or FactoryConfig(),
            seed=args.seed,
            screenshot=args.screenshot,
            screenshot_ticks=args.ticks,
            faults=faults,
            power=power,
        )
    elif args.dataset and args.episode:
        run_replay_viewer(
            config,
            args.dataset,
            args.episode,
            ticks_per_second=args.tps,
        )
    else:
        run_factory_viewer(
            config or FactoryConfig(),
            seed=args.seed,
            ticks_per_second=args.tps,
            faults=faults,
            power=power,
        )
    return 0


def cmd_drone_render(args: argparse.Namespace) -> int:
    try:
        from fabline.render.drone_app import (
            run_drone_replay_viewer,
            run_drone_viewer,
        )
    except ImportError:
        print(
            "pygame is not installed; run "
            "`.venv/bin/pip install -e '.[render]'` or `make render-install`.",
            file=sys.stderr,
        )
        return 2

    if args.replay:
        replay = DroneReplay.from_json(args.replay)
        title = f"FABLINE — drone replay {Path(args.replay).name}"
        run_drone_replay_viewer(
            replay,
            None,
            ticks_per_second=args.tps,
            screenshot=args.screenshot,
            screenshot_ticks=args.ticks,
            title=title,
        )
    else:
        config = DroneConfig(
            n_drones=args.drones,
            max_steps=args.max_steps,
        )
        run_drone_viewer(
            config,
            seed=args.seed,
            ticks_per_second=args.tps,
            screenshot=args.screenshot,
            screenshot_ticks=args.ticks,
        )
    return 0


def cmd_drone_play(args: argparse.Namespace) -> int:
    try:
        from fabline.render.drone_app import run_drone_play
    except ImportError:
        print(
            "pygame is not installed; run "
            "`.venv/bin/pip install -e '.[render]'` or `make render-install`.",
            file=sys.stderr,
        )
        return 2

    config = DroneConfig(
        n_drones=1, max_steps=args.max_steps
    )
    run_drone_play(
        config,
        args.out,
        seed=args.seed,
        operator=args.operator,
        notes=args.notes,
    )
    return 0


def _control_setup(
    args: argparse.Namespace,
) -> tuple[FactoryConfig, ControlConfig]:
    config = (
        load_config(args.config)
        if args.config
        else FactoryConfig(
            width=16,
            height=8,
            ticks_per_episode=300,
            decision_interval=10,
            entity_budget=32,
            rock_density=0.0,
            starter_line=False,
        )
    )
    control = ControlConfig(episode_ticks=config.ticks_per_episode)
    return config, control


def cmd_play(args: argparse.Namespace) -> int:
    try:
        from fabline.render.app import run_control_play
    except ImportError:
        print(
            "pygame is not installed; run "
            "`.venv/bin/pip install -e '.[render]'` or `make render-install`.",
            file=sys.stderr,
        )
        return 2
    config, control = _control_setup(args)
    run_control_play(config, control, args.out, seed=args.seed)
    return 0


def cmd_demo(args: argparse.Namespace) -> int:
    config, control = _control_setup(args)
    demos = make_scripted_demos(
        config,
        control,
        episodes=args.episodes,
        seed=args.seed,
    )
    from fabline.record.human import write_human_demos

    manifest = write_human_demos(
        args.out,
        "scripted-control",
        demos,
        config,
        control,
    )
    print(json.dumps(manifest, indent=2, sort_keys=True))
    return 0


def cmd_human_bc(args: argparse.Namespace) -> int:
    config, control = _control_setup(args)
    results = train_human_bc(
        args.dataset,
        config,
        control,
        episodes=args.episodes,
        seed=args.seed,
    )
    write_human_bc_report(args.out, results)
    print(json.dumps(results, indent=2, sort_keys=True))
    return 0


def cmd_efficiency(args: argparse.Namespace) -> int:
    report = run_efficiency(
        EfficiencyConfig(
            repeats=args.repeats,
            world_ticks=args.world_ticks,
        )
    )
    path = write_efficiency_report(args.out, report)
    print(
        json.dumps(
            {
                "report": str(path),
                "dataset": report["dataset"],
                "world_ticks_per_second": report["world"]["ticks_per_second"],
                "models": len(report["models"]),
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_order_rl(args: argparse.Namespace) -> int:
    config = FactoryConfig(
        width=16,
        height=8,
        ticks_per_episode=300,
        decision_interval=10,
        entity_budget=32,
        rock_density=0.0,
        ore_patches=1,
        starter_line=True,
        emit_events=True,
    )
    orders = OrderControlConfig(
        episode_ticks=300,
        decision_interval=10,
        success_value=args.success_value,
        orders=OrderConfig(enabled=True),
    )
    rl = OrderRLConfig(
        eval_seeds=tuple(int(value) for value in args.seeds.split(",")),
        ppo_seeds=tuple(
            int(value) for value in args.ppo_seeds.split(",")
        ),
        ppo_steps=args.ppo_steps,
        bc_episodes=args.bc_episodes,
    )
    report = run_order_rl(config, orders, rl)
    path = write_order_rl_report(args.out, report)
    print(json.dumps({"report": str(path), **report}, indent=2, sort_keys=True))
    return 0


def cmd_crew_joint_bc(args: argparse.Namespace) -> int:
    config = FactoryConfig(
        width=args.width,
        height=args.height,
        ticks_per_episode=args.episode_ticks,
        decision_interval=args.decision_interval,
        entity_budget=args.entity_budget,
        rock_density=args.rock_density,
        ore_patches=args.ore_patches,
        starter_line=True,
        emit_events=True,
    )
    crew = SequentialCrewConfig(
        episode_ticks=args.episode_ticks,
        decision_interval=args.decision_interval,
        target_count=args.targets,
        repair_ticks=args.repair_ticks,
    )
    if args.pilot:
        seeds: tuple[int, ...] = (1000, 1001, 1002, 1003, 1004)
        cfg = CrewJointBCConfig(
            train_episodes=150,
            train_seed_start=20_000,
            eval_episodes=5,
            max_iter=args.max_iter,
            hidden=(args.hidden, args.hidden),
        )
    else:
        seeds = tuple(int(value) for value in args.seeds.split(","))
        cfg = CrewJointBCConfig(
            train_episodes=args.train_episodes,
            train_seed_start=args.train_seed_start,
            eval_episodes=args.episodes,
            max_iter=args.max_iter,
            hidden=(args.hidden, args.hidden),
        )
    report = run_crew_joint_bc(config, crew, seeds=seeds, cfg=cfg)
    path = write_crew_joint_bc_report(args.out, report)
    print(
        json.dumps(
            {
                "report": str(path),
                "gates": report["gates"],
                "negative": report["negative"],
                "results": {
                    name: {
                        "score": row["mean_score"],
                        "success": row["success_rate"],
                    }
                    for name, row in report["results"].items()
                },
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_crew_assignment_bc(args: argparse.Namespace) -> int:
    config = FactoryConfig(
        width=args.width,
        height=args.height,
        ticks_per_episode=args.episode_ticks,
        decision_interval=args.decision_interval,
        entity_budget=args.entity_budget,
        rock_density=args.rock_density,
        ore_patches=args.ore_patches,
        starter_line=True,
        emit_events=True,
    )
    crew = SequentialCrewConfig(
        episode_ticks=args.episode_ticks,
        decision_interval=args.decision_interval,
        target_count=args.targets,
        repair_ticks=args.repair_ticks,
    )
    cfg = CrewAssignmentBCConfig(
        train_episodes=args.train_episodes,
        train_seed_start=args.train_seed_start,
        eval_episodes=args.episodes,
        max_iter=args.max_iter,
        bc_episodes=args.bc_episodes,
    )
    seeds = tuple(int(value) for value in args.seeds.split(","))
    report = run_crew_assignment_bc(
        config,
        crew,
        seeds=seeds,
        cfg=cfg,
    )
    path = write_crew_assignment_bc_report(args.out, report)
    print(
        json.dumps(
            {
                "report": str(path),
                "gates": report["gates"],
                "negative": report["negative"],
                "results": {
                    name: {
                        "score": row["mean_score"],
                        "success": row["success_rate"],
                    }
                    for name, row in report["results"].items()
                },
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_crew_terrain(args: argparse.Namespace) -> int:
    config = FactoryConfig(
        width=args.width,
        height=args.height,
        ticks_per_episode=args.episode_ticks,
        decision_interval=args.decision_interval,
        entity_budget=args.entity_budget,
        rock_density=args.rock_density,
        ore_patches=args.ore_patches,
        starter_line=True,
        emit_events=True,
    )
    crew = SequentialCrewConfig(
        episode_ticks=args.episode_ticks,
        decision_interval=args.decision_interval,
        target_count=args.targets,
        repair_ticks=args.repair_ticks,
    )
    cfg = CrewTerrainConfig(
        train_episodes=args.train_episodes,
        train_seed_start=args.train_seed_start,
        eval_episodes=args.episodes,
        assign_max_iter=args.assign_max_iter,
        move_max_iter=args.move_max_iter,
        bc_episodes=args.bc_episodes,
        grid_radius=args.grid_radius,
    )
    seeds = tuple(int(value) for value in args.seeds.split(","))
    report = run_crew_terrain(
        config,
        crew,
        seeds=seeds,
        cfg=cfg,
    )
    path = write_crew_terrain_report(args.out, report)
    print(
        json.dumps(
            {
                "report": str(path),
                "gates": report["gates"],
                "terrain_positive": report["terrain_positive"],
                "results": {
                    name: {
                        "score": row["mean_score"],
                        "success": row["success_rate"],
                    }
                    for name, row in report["results"].items()
                },
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_crew_shared_sequential(args: argparse.Namespace) -> int:
    config = FactoryConfig(
        width=args.width,
        height=args.height,
        ticks_per_episode=args.episode_ticks,
        decision_interval=args.decision_interval,
        entity_budget=args.entity_budget,
        rock_density=args.rock_density,
        ore_patches=args.ore_patches,
        starter_line=True,
        emit_events=True,
    )
    crew = SharedSequentialCrewConfig(
        episode_ticks=args.episode_ticks,
        decision_interval=args.decision_interval,
        target_count=args.targets,
        repair_ticks=args.repair_ticks,
        repair_slots=args.repair_slots,
    )
    seeds = tuple(int(value) for value in args.seeds.split(","))
    report = run_shared_sequential(
        config,
        crew,
        seeds=seeds,
        episodes=args.episodes,
    )
    path = write_shared_sequential_report(args.out, report)
    print(
        json.dumps(
            {
                "report": str(path),
                "gates": report["gates"],
                "positive": report["positive"],
                "control": report["control"],
                "slot_gap": report["slot_gap"],
                "results": {
                    name: {
                        "score": row["mean_score"],
                        "success": row["success_rate"],
                    }
                    for name, row in report["results"].items()
                },
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_crew_shared_bc(args: argparse.Namespace) -> int:
    config = FactoryConfig(
        width=args.width,
        height=args.height,
        ticks_per_episode=args.episode_ticks,
        decision_interval=args.decision_interval,
        entity_budget=args.entity_budget,
        rock_density=args.rock_density,
        ore_patches=args.ore_patches,
        starter_line=True,
        emit_events=True,
    )
    crew = SharedSequentialCrewConfig(
        episode_ticks=args.episode_ticks,
        decision_interval=args.decision_interval,
        target_count=args.targets,
        repair_ticks=args.repair_ticks,
        repair_slots=args.repair_slots,
    )
    seeds = tuple(int(value) for value in args.seeds.split(","))
    cfg = SharedBCConfig(
        train_episodes=args.train_episodes,
        train_seed_start=args.train_seed_start,
        eval_episodes=args.episodes,
        max_iter=args.max_iter,
    )
    report = run_shared_bc(
        config,
        crew,
        seeds=seeds,
        cfg=cfg,
    )
    path = write_shared_bc_report(args.out, report)
    print(
        json.dumps(
            {
                "report": str(path),
                "gates": report["gates"],
                "negative": report["negative"],
                "results": {
                    name: {
                        "score": row["mean_score"],
                        "success": row["success_rate"],
                    }
                    for name, row in report["results"].items()
                },
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_crew_shared_assignment(args: argparse.Namespace) -> int:
    config = FactoryConfig(
        width=args.width,
        height=args.height,
        ticks_per_episode=args.episode_ticks,
        decision_interval=args.decision_interval,
        entity_budget=args.entity_budget,
        rock_density=args.rock_density,
        ore_patches=args.ore_patches,
        starter_line=True,
        emit_events=True,
    )
    crew = SharedSequentialCrewConfig(
        episode_ticks=args.episode_ticks,
        decision_interval=args.decision_interval,
        target_count=args.targets,
        repair_ticks=args.repair_ticks,
        repair_slots=args.repair_slots,
    )
    seeds = tuple(int(value) for value in args.seeds.split(","))
    cfg = SharedAssignmentConfig(
        train_episodes=args.train_episodes,
        train_seed_start=args.train_seed_start,
        eval_episodes=args.episodes,
        max_iter=args.max_iter,
    )
    report = run_shared_assignment(
        config,
        crew,
        seeds=seeds,
        cfg=cfg,
    )
    path = write_shared_assignment_report(args.out, report)
    print(
        json.dumps(
            {
                "report": str(path),
                "gates": report["gates"],
                "positive": report["positive"],
                "results": {
                    name: {
                        "score": row["mean_score"],
                        "success": row["success_rate"],
                    }
                    for name, row in report["results"].items()
                },
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_crew_shared_critic(args: argparse.Namespace) -> int:
    config = FactoryConfig(
        width=args.width,
        height=args.height,
        ticks_per_episode=args.episode_ticks,
        decision_interval=args.decision_interval,
        entity_budget=args.entity_budget,
        rock_density=args.rock_density,
        ore_patches=args.ore_patches,
        starter_line=True,
        emit_events=True,
    )
    crew = SharedSequentialCrewConfig(
        episode_ticks=args.episode_ticks,
        decision_interval=args.decision_interval,
        target_count=args.targets,
        repair_ticks=args.repair_ticks,
        repair_slots=args.repair_slots,
    )
    seeds = tuple(int(value) for value in args.seeds.split(","))
    cfg = SharedCriticConfig(
        train_seeds=args.train_seeds,
        train_seed_start=args.train_seed_start,
        eval_episodes=args.episodes,
        max_iter=args.max_iter,
    )
    report = run_shared_critic(
        config,
        crew,
        seeds=seeds,
        cfg=cfg,
    )
    path = write_shared_critic_report(args.out, report)
    print(
        json.dumps(
            {
                "report": str(path),
                "gates": report["gates"],
                "positive": report["positive"],
                "results": {
                    name: {
                        "score": row["mean_score"],
                        "success": row["success_rate"],
                    }
                    for name, row in report["results"].items()
                },
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_crew_shared_slot(args: argparse.Namespace) -> int:
    config = FactoryConfig(
        width=args.width,
        height=args.height,
        ticks_per_episode=args.episode_ticks,
        decision_interval=args.decision_interval,
        entity_budget=args.entity_budget,
        rock_density=args.rock_density,
        ore_patches=args.ore_patches,
        starter_line=True,
        emit_events=True,
    )
    crew = SharedSequentialCrewConfig(
        episode_ticks=args.episode_ticks,
        decision_interval=args.decision_interval,
        target_count=args.targets,
        repair_ticks=args.repair_ticks,
        repair_slots=args.repair_slots,
    )
    seeds = tuple(int(value) for value in args.seeds.split(","))
    cfg = SharedSlotConfig(
        train_episodes=args.train_episodes,
        train_seed_start=args.train_seed_start,
        max_states=args.max_states,
        eval_episodes=args.episodes,
        max_iter=args.max_iter,
    )
    report = run_shared_slot(
        config,
        crew,
        seeds=seeds,
        cfg=cfg,
    )
    path = write_shared_slot_report(args.out, report)
    print(
        json.dumps(
            {
                "report": str(path),
                "gates": report["gates"],
                "positive": report["positive"],
                "results": {
                    name: {
                        "score": row["mean_score"],
                        "success": row["success_rate"],
                    }
                    for name, row in report["results"].items()
                },
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_crew_shared_movement(args: argparse.Namespace) -> int:
    config = FactoryConfig(
        width=args.width,
        height=args.height,
        ticks_per_episode=args.episode_ticks,
        decision_interval=args.decision_interval,
        entity_budget=args.entity_budget,
        rock_density=args.rock_density,
        ore_patches=args.ore_patches,
        starter_line=True,
        emit_events=True,
    )
    crew = SharedSequentialCrewConfig(
        episode_ticks=args.episode_ticks,
        decision_interval=args.decision_interval,
        target_count=args.targets,
        repair_ticks=args.repair_ticks,
        repair_slots=args.repair_slots,
    )
    seeds = tuple(int(value) for value in args.seeds.split(","))
    cfg = SharedMovementConfig(
        train_episodes=args.train_episodes,
        train_seed_start=args.train_seed_start,
        eval_episodes=args.episodes,
        max_iter=args.max_iter,
    )
    report = run_shared_movement(
        config,
        crew,
        seeds=seeds,
        cfg=cfg,
    )
    path = write_shared_movement_report(args.out, report)
    print(
        json.dumps(
            {
                "report": str(path),
                "gates": report["gates"],
                "positive": report["positive"],
                "results": {
                    name: {
                        "score": row["mean_score"],
                        "success": row["success_rate"],
                    }
                    for name, row in report["results"].items()
                },
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_crew_shared_stability(args: argparse.Namespace) -> int:
    config = FactoryConfig(
        width=args.width,
        height=args.height,
        ticks_per_episode=args.episode_ticks,
        decision_interval=args.decision_interval,
        entity_budget=args.entity_budget,
        rock_density=args.rock_density,
        ore_patches=args.ore_patches,
        starter_line=True,
        emit_events=True,
    )
    crew = SharedSequentialCrewConfig(
        episode_ticks=args.episode_ticks,
        decision_interval=args.decision_interval,
        target_count=args.targets,
        repair_ticks=args.repair_ticks,
        repair_slots=args.repair_slots,
    )
    if args.seeds:
        seeds = tuple(int(value) for value in args.seeds.split(","))
    else:
        seeds = SHARED_STABILITY_SEEDS
    cfg = SharedStabilityConfig(
        eval_episodes=args.episodes,
        movement_train_episodes=args.movement_train_episodes,
        slot_train_episodes=args.slot_train_episodes,
        max_states=args.max_states,
        max_iter=args.max_iter,
    )
    report = run_shared_stability(
        config,
        crew,
        seeds=seeds,
        cfg=cfg,
    )
    path = write_shared_stability_report(args.out, report)
    print(
        json.dumps(
            {
                "report": str(path),
                "gates": report["gates"],
                "stable": report["stable"],
                "slot_gap": report["slot_gap"],
                "results": {
                    name: {
                        "score": row["mean_score"],
                        "success": row["success_rate"],
                    }
                    for name, row in report["results"].items()
                },
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_crew_shared_local(args: argparse.Namespace) -> int:
    config = FactoryConfig(
        width=args.width,
        height=args.height,
        ticks_per_episode=args.episode_ticks,
        decision_interval=args.decision_interval,
        entity_budget=args.entity_budget,
        rock_density=args.rock_density,
        ore_patches=args.ore_patches,
        starter_line=True,
        emit_events=True,
    )
    crew = SharedLocalCrewConfig(
        episode_ticks=args.episode_ticks,
        decision_interval=args.decision_interval,
        target_count=args.targets,
        repair_ticks=args.repair_ticks,
        repair_slots=args.repair_slots,
        radius=args.radius,
    )
    seeds = tuple(int(value) for value in args.seeds.split(","))
    report = run_shared_local(
        config,
        crew,
        seeds=seeds,
        episodes=args.episodes,
    )
    path = write_shared_local_report(args.out, report)
    print(
        json.dumps(
            {
                "report": str(path),
                "gates": report["gates"],
                "positive": report["positive"],
                "information_gap": report["information_gap"],
                "results": {
                    name: {
                        "score": row["mean_score"],
                        "success": row["success_rate"],
                    }
                    for name, row in report["results"].items()
                },
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_crew_shared_local_movement(args: argparse.Namespace) -> int:
    config = FactoryConfig(
        width=args.width,
        height=args.height,
        ticks_per_episode=args.episode_ticks,
        decision_interval=args.decision_interval,
        entity_budget=args.entity_budget,
        rock_density=args.rock_density,
        ore_patches=args.ore_patches,
        starter_line=True,
        emit_events=True,
    )
    crew = SharedLocalCrewConfig(
        episode_ticks=args.episode_ticks,
        decision_interval=args.decision_interval,
        target_count=args.targets,
        repair_ticks=args.repair_ticks,
        repair_slots=args.repair_slots,
        radius=args.radius,
    )
    seeds = tuple(int(value) for value in args.seeds.split(","))
    cfg = SharedLocalMovementConfig(
        train_episodes=args.train_episodes,
        train_seed_start=args.train_seed_start,
        eval_episodes=args.episodes,
        max_iter=args.max_iter,
    )
    report = run_shared_local_movement(
        config,
        crew,
        seeds=seeds,
        cfg=cfg,
    )
    path = write_shared_local_movement_report(args.out, report)
    print(
        json.dumps(
            {
                "report": str(path),
                "gates": report["gates"],
                "positive": report["positive"],
                "results": {
                    name: {
                        "score": row["mean_score"],
                        "success": row["success_rate"],
                    }
                    for name, row in report["results"].items()
                },
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_crew_shared_local_assignment(args: argparse.Namespace) -> int:
    config = FactoryConfig(
        width=args.width,
        height=args.height,
        ticks_per_episode=args.episode_ticks,
        decision_interval=args.decision_interval,
        entity_budget=args.entity_budget,
        rock_density=args.rock_density,
        ore_patches=args.ore_patches,
        starter_line=True,
        emit_events=True,
    )
    crew = SharedLocalCrewConfig(
        episode_ticks=args.episode_ticks,
        decision_interval=args.decision_interval,
        target_count=args.targets,
        repair_ticks=args.repair_ticks,
        repair_slots=args.repair_slots,
        radius=args.radius,
    )
    seeds = tuple(int(value) for value in args.seeds.split(","))
    cfg = SharedLocalAssignmentConfig(
        train_episodes=args.train_episodes,
        train_seed_start=args.train_seed_start,
        eval_episodes=args.episodes,
        max_iter=args.max_iter,
    )
    report = run_shared_local_assignment(
        config,
        crew,
        seeds=seeds,
        cfg=cfg,
    )
    path = write_shared_local_assignment_report(args.out, report)
    print(
        json.dumps(
            {
                "report": str(path),
                "gates": report["gates"],
                "positive": report["positive"],
                "results": {
                    name: {
                        "score": row["mean_score"],
                        "success": row["success_rate"],
                    }
                    for name, row in report["results"].items()
                },
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_crew_shared_report(args: argparse.Namespace) -> int:
    config = FactoryConfig(
        width=args.width,
        height=args.height,
        ticks_per_episode=args.episode_ticks,
        decision_interval=args.decision_interval,
        entity_budget=args.entity_budget,
        rock_density=args.rock_density,
        ore_patches=args.ore_patches,
        starter_line=True,
        emit_events=True,
    )
    crew = SharedReportCrewConfig(
        episode_ticks=args.episode_ticks,
        decision_interval=args.decision_interval,
        target_count=args.targets,
        repair_ticks=args.repair_ticks,
        repair_slots=args.repair_slots,
        radius=args.radius,
    )
    seeds = tuple(int(value) for value in args.seeds.split(","))
    report = run_shared_report(
        config,
        crew,
        seeds=seeds,
        episodes=args.episodes,
    )
    path = write_shared_report_report(args.out, report)
    print(
        json.dumps(
            {
                "report": str(path),
                "gates": report["gates"],
                "positive": report["positive"],
                "communication_cost": report["communication_cost"],
                "full_gap": report["full_gap"],
                "results": {
                    name: {
                        "score": row["mean_score"],
                        "success": row["success_rate"],
                    }
                    for name, row in report["results"].items()
                },
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_crew_shared_reporter(args: argparse.Namespace) -> int:
    config = FactoryConfig(
        width=args.width,
        height=args.height,
        ticks_per_episode=args.episode_ticks,
        decision_interval=args.decision_interval,
        entity_budget=args.entity_budget,
        rock_density=args.rock_density,
        ore_patches=args.ore_patches,
        starter_line=True,
        emit_events=True,
    )
    crew = SharedReportCrewConfig(
        episode_ticks=args.episode_ticks,
        decision_interval=args.decision_interval,
        target_count=args.targets,
        repair_ticks=args.repair_ticks,
        repair_slots=args.repair_slots,
        radius=args.radius,
    )
    seeds = tuple(int(value) for value in args.seeds.split(","))
    cfg = SharedReporterConfig(
        train_episodes=args.train_episodes,
        max_states=args.max_states,
        eval_episodes=args.episodes,
        max_iter=args.max_iter,
    )
    report = run_shared_reporter(
        config,
        crew,
        seeds=seeds,
        cfg=cfg,
    )
    path = write_shared_reporter_report(args.out, report)
    print(
        json.dumps(
            {
                "report": str(path),
                "gates": report["gates"],
                "positive": report["positive"],
                "results": {
                    name: {
                        "score": row["mean_score"],
                        "success": row["success_rate"],
                    }
                    for name, row in report["results"].items()
                },
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_sequential_crew(args: argparse.Namespace) -> int:
    seeds = tuple(int(value) for value in args.seeds.split(","))
    config = FactoryConfig(
        width=args.width,
        height=args.height,
        ticks_per_episode=args.episode_ticks,
        decision_interval=args.decision_interval,
        entity_budget=args.entity_budget,
        rock_density=args.rock_density,
        ore_patches=args.ore_patches,
        starter_line=True,
        emit_events=True,
    )
    crew = SequentialCrewConfig(
        episode_ticks=args.episode_ticks,
        decision_interval=args.decision_interval,
        target_count=args.targets,
        repair_ticks=args.repair_ticks,
    )
    results = run_sequential_crew(
        config,
        crew,
        seeds=seeds,
        episodes=args.episodes,
        q_episodes=args.q_episodes,
        bc_episodes=args.bc_episodes,
    )
    gates = sequential_gates(results)
    config_summary = {
        "width": config.width,
        "height": config.height,
        "seeds": list(seeds),
        "episodes": args.episodes,
        "target_count": crew.target_count,
        "repair_ticks": crew.repair_ticks,
        "episode_ticks": crew.episode_ticks,
        "decision_interval": crew.decision_interval,
        "q_episodes": args.q_episodes,
        "bc_episodes": args.bc_episodes,
    }
    path = write_sequential_crew_report(
        args.out,
        results,
        config=config_summary,
    )
    payload: dict[str, object] = {
        "report": str(path),
        "gates": gates,
    }
    summary = build_sequential_expected_summary(results, config_summary)
    if args.expected:
        payload["expected"] = str(
            write_expected_summary(args.expected, summary)
        )
    if args.check_expected:
        try:
            expected = json.loads(
                Path(args.check_expected).read_text(encoding="utf-8")
            )
        except (OSError, json.JSONDecodeError) as exc:
            print(
                f"error: could not read expected summary "
                f"{args.check_expected}: {exc}",
                file=sys.stderr,
            )
            return 2
        mismatches = compare_expected_summary(expected, summary)
        payload["check"] = {
            "ok": not mismatches,
            "mismatches": mismatches[:50],
            "mismatch_count": len(mismatches),
        }
        print(json.dumps(payload, indent=2, sort_keys=True))
        return 0 if not mismatches else 1
    print(json.dumps(payload, indent=2, sort_keys=True))
    return 0


def cmd_crew_communication(args: argparse.Namespace) -> int:
    seeds = tuple(int(value) for value in args.seeds.split(","))
    config = FactoryConfig(
        width=args.width,
        height=args.height,
        ticks_per_episode=args.episode_ticks,
        decision_interval=args.decision_interval,
        entity_budget=args.entity_budget,
        rock_density=args.rock_density,
        ore_patches=args.ore_patches,
        starter_line=True,
        emit_events=True,
    )
    crew = SequentialCrewConfig(
        episode_ticks=args.episode_ticks,
        decision_interval=args.decision_interval,
        target_count=args.targets,
        repair_ticks=args.repair_ticks,
    )
    comm = CrewCommConfig(
        visibility_radius=args.visibility_radius,
        report_budget=args.report_budget,
        report_delay=args.report_delay,
        report_cost=args.report_cost,
    )
    results = run_crew_communication(
        config,
        crew,
        comm,
        seeds=seeds,
        episodes=args.episodes,
    )
    gates = communication_gates(results)
    path = write_crew_communication_report(
        args.out,
        results,
        config={
            "width": config.width,
            "height": config.height,
            "seeds": list(seeds),
            "episodes": args.episodes,
            "target_count": crew.target_count,
            "repair_ticks": crew.repair_ticks,
            "episode_ticks": crew.episode_ticks,
            "decision_interval": crew.decision_interval,
            "visibility_radius": comm.visibility_radius,
            "report_budget": comm.report_budget,
            "report_delay": comm.report_delay,
            "report_cost": comm.report_cost,
        },
    )
    print(
        json.dumps(
            {"report": str(path), "gates": gates},
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_layout_shift(args: argparse.Namespace) -> int:
    base_config = (
        LayoutShiftConfig.formal()
        if args.formal
        else LayoutShiftConfig()
    )
    report = run_layout_shift(
        replace(
            base_config,
            observation=args.observation,
            normalize_target=args.normalize_target,
            cnn_epochs=args.cnn_epochs,
            cnn_hidden=args.cnn_hidden,
        )
    )
    path = write_layout_shift_report(args.out, report)
    print(
        json.dumps(
            {
                "report": str(path),
                "dataset": report["dataset"],
                "gates": report["gates"],
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_junction_route(args: argparse.Namespace) -> int:
    result = run_junction_route()
    path = write_junction_route_report(args.out, result)
    print(
        json.dumps(
            {
                "report": str(path),
                "gates": result["gates"],
                "scripted_best": result["scripted_best"],
                "scripted_best_score": result["scripted_best_score"],
                "learned_score": result["learned_score"],
                "learned_success": result["learned_success"],
                "challenge": result["challenge"],
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_benchmark_drone_v01(
    args: argparse.Namespace,
) -> int:
    result = run_drone_v01(args.out)
    path = write_drone_v01_report(args.out, result)
    summary = build_drone_v01_expected_summary(result)
    payload: dict[str, object] = {
        "report": str(path),
        "out": str(args.out),
        "draft": result["status"] == "draft",
        "frozen": result["status"] == "frozen",
        "status": result["status"],
        "split_digest": result["splits"]["digest"],
        "gates": result["gates"],
        "gates_passed": result["gates_passed"],
        "test_success": {
            name: {
                method: row["success_rate"]
                for method, row in block["test"].items()
            }
            for name, block in result["tasks"].items()
        },
    }
    if args.check_expected:
        try:
            expected = json.loads(
                Path(args.check_expected).read_text(
                    encoding="utf-8"
                )
            )
        except (OSError, json.JSONDecodeError) as exc:
            print(
                f"error: could not read expected summary "
                f"{args.check_expected}: {exc}",
                file=sys.stderr,
            )
            return 2
        mismatches = compare_drone_expected_summary(
            expected, summary
        )
        payload["check"] = {
            "ok": not mismatches,
            "mismatches": mismatches[:50],
            "mismatch_count": len(mismatches),
        }
        print(
            json.dumps(
                payload, indent=2, sort_keys=True
            )
        )
        return 0 if not mismatches else 1
    print(json.dumps(payload, indent=2, sort_keys=True))
    return 0


def cmd_benchmark_drone_v02(
    args: argparse.Namespace,
) -> int:
    result = run_drone_v02(args.out)
    path = write_drone_v02_report(args.out, result)
    summary = build_drone_v02_expected_summary(result)
    payload: dict[str, object] = {
        "report": str(path),
        "out": str(args.out),
        "draft": result["status"] == "draft",
        "frozen": result["status"] == "frozen",
        "status": result["status"],
        "split_digest": result["splits"]["digest"],
        "gates": result["gates"],
        "gates_passed": result["gates_passed"],
        "test_success": {
            name: {
                method: row["success_rate"]
                for method, row in block["test"].items()
            }
            for name, block in result["tasks"].items()
        },
    }
    if args.check_expected:
        try:
            expected = json.loads(
                Path(args.check_expected).read_text(
                    encoding="utf-8"
                )
            )
        except (OSError, json.JSONDecodeError) as exc:
            print(
                f"error: could not read expected summary "
                f"{args.check_expected}: {exc}",
                file=sys.stderr,
            )
            return 2
        mismatches = compare_drone_v02_expected_summary(
            expected, summary
        )
        payload["check"] = {
            "ok": not mismatches,
            "mismatches": mismatches[:50],
            "mismatch_count": len(mismatches),
        }
        print(
            json.dumps(
                payload, indent=2, sort_keys=True
            )
        )
        return 0 if not mismatches else 1
    print(json.dumps(payload, indent=2, sort_keys=True))
    return 0


def cmd_benchmark_v19(args: argparse.Namespace) -> int:
    result = run_hidden_count(HiddenCountConfig())
    path = write_hidden_count_report(args.out, result)
    selected = result["selected"]
    hybrid = result["results"][selected]["hybrid_test"]
    threshold = result["results"][selected]["threshold_test"]
    oracle = result["results"][selected]["oracle_k_test"]
    payload: dict[str, object] = {
        "report": str(path),
        "out": str(args.out),
        "gates": result["gates"],
        "standard": result["standard"],
        "selected": selected,
        "hybrid_ari": hybrid["ari"],
        "hybrid_count": hybrid["count_accuracy"],
        "hybrid_edge_f1": hybrid["edge_f1"],
        "hybrid_exact": hybrid["exact_identity"],
        "threshold_count": threshold["count_accuracy"],
        "oracle_count": oracle["count_accuracy"],
    }
    summary = build_hidden_count_expected(result)
    if args.check_expected:
        try:
            expected = json.loads(
                Path(args.check_expected).read_text(encoding="utf-8")
            )
        except (OSError, json.JSONDecodeError) as exc:
            print(
                f"error: could not read expected summary "
                f"{args.check_expected}: {exc}",
                file=sys.stderr,
            )
            return 2
        mismatches = compare_expected_summary(expected, summary)
        payload["check"] = {
            "ok": not mismatches,
            "mismatches": mismatches[:50],
            "mismatch_count": len(mismatches),
        }
        print(json.dumps(payload, indent=2, sort_keys=True))
        return 0 if not mismatches else 1
    print(json.dumps(payload, indent=2, sort_keys=True))
    return 0


def cmd_benchmark_v18(args: argparse.Namespace) -> int:
    result = run_latent_cluster(LatentClusterConfig())
    path = write_latent_cluster_report(args.out, result)
    selected = result["selected"]
    payload: dict[str, object] = {
        "report": str(path),
        "out": str(args.out),
        "gates": result["gates"],
        "challenge": result["challenge"],
        "selected": selected,
        "ari": result["results"][selected]["test"]["ari"],
        "exact": result["results"][selected]["test"]["exact"],
        "average_precision": result["results"][selected]["test"][
            "average_precision"
        ],
    }
    if args.check_expected:
        try:
            expected = json.loads(
                Path(args.check_expected).read_text(encoding="utf-8")
            )
        except (OSError, json.JSONDecodeError) as exc:
            print(
                f"error: could not read expected summary "
                f"{args.check_expected}: {exc}",
                file=sys.stderr,
            )
            return 2
        mismatches = compare_expected_summary(expected, result)
        payload["check"] = {
            "ok": not mismatches,
            "mismatches": mismatches[:50],
            "mismatch_count": len(mismatches),
        }
        print(json.dumps(payload, indent=2, sort_keys=True))
        return 0 if not mismatches else 1
    print(json.dumps(payload, indent=2, sort_keys=True))
    return 0


def cmd_benchmark_v17(args: argparse.Namespace) -> int:
    result = run_latent_edge(LatentEdgeConfig())
    path = write_latent_edge_report(args.out, result)
    selected = result["selected"]
    payload: dict[str, object] = {
        "report": str(path),
        "out": str(args.out),
        "gates": result["gates"],
        "challenge": result["challenge"],
        "selected": selected,
        "auroc": result["results"][selected]["test"]["auroc"],
        "average_precision": result["results"][selected]["test"][
            "average_precision"
        ],
    }
    if args.check_expected:
        try:
            expected = json.loads(
                Path(args.check_expected).read_text(encoding="utf-8")
            )
        except (OSError, json.JSONDecodeError) as exc:
            print(
                f"error: could not read expected summary "
                f"{args.check_expected}: {exc}",
                file=sys.stderr,
            )
            return 2
        mismatches = compare_expected_summary(expected, result)
        payload["check"] = {
            "ok": not mismatches,
            "mismatches": mismatches[:50],
            "mismatch_count": len(mismatches),
        }
        print(json.dumps(payload, indent=2, sort_keys=True))
        return 0 if not mismatches else 1
    print(json.dumps(payload, indent=2, sort_keys=True))
    return 0


def cmd_benchmark_v16(args: argparse.Namespace) -> int:
    result = run_latent_confounder(LatentConfounderConfig())
    path = write_latent_confounder_report(args.out, result)
    selected = result["selected"]
    payload: dict[str, object] = {
        "report": str(path),
        "out": str(args.out),
        "gates": result["gates"],
        "challenge": result["challenge"],
        "selected": selected,
        "auroc": result["results"][selected]["test"]["auroc"],
        "average_precision": result["results"][selected]["test"][
            "average_precision"
        ],
    }
    if args.check_expected:
        try:
            expected = json.loads(
                Path(args.check_expected).read_text(encoding="utf-8")
            )
        except (OSError, json.JSONDecodeError) as exc:
            print(
                f"error: could not read expected summary "
                f"{args.check_expected}: {exc}",
                file=sys.stderr,
            )
            return 2
        mismatches = compare_expected_summary(expected, result)
        payload["check"] = {
            "ok": not mismatches,
            "mismatches": mismatches[:50],
            "mismatch_count": len(mismatches),
        }
        print(json.dumps(payload, indent=2, sort_keys=True))
        return 0 if not mismatches else 1
    print(json.dumps(payload, indent=2, sort_keys=True))
    return 0


def cmd_benchmark_v15(args: argparse.Namespace) -> int:
    result = run_active_intervention(ActiveInterventionConfig())
    path = write_active_intervention_report(args.out, result)
    selected = result["selected"]
    payload: dict[str, object] = {
        "report": str(path),
        "out": str(args.out),
        "gates": result["gates"],
        "challenge": result["challenge"],
        "selected": selected,
        "auroc": result["results"][selected]["test"]["auroc"],
        "average_precision": result["results"][selected]["test"][
            "average_precision"
        ],
    }
    if args.check_expected:
        try:
            expected = json.loads(
                Path(args.check_expected).read_text(encoding="utf-8")
            )
        except (OSError, json.JSONDecodeError) as exc:
            print(
                f"error: could not read expected summary "
                f"{args.check_expected}: {exc}",
                file=sys.stderr,
            )
            return 2
        mismatches = compare_expected_summary(expected, result)
        payload["check"] = {
            "ok": not mismatches,
            "mismatches": mismatches[:50],
            "mismatch_count": len(mismatches),
        }
        print(json.dumps(payload, indent=2, sort_keys=True))
        return 0 if not mismatches else 1
    print(json.dumps(payload, indent=2, sort_keys=True))
    return 0


def cmd_benchmark_v14(args: argparse.Namespace) -> int:
    result = run_edge_recovery(EdgeRecoveryConfig())
    path = write_edge_recovery_report(args.out, result)
    payload: dict[str, object] = {
        "report": str(path),
        "out": str(args.out),
        "gates": result["gates"],
        "challenge": result["challenge"],
        "selected": result["selected"],
        "auroc": result["results"][result["selected"]]["test"]["auroc"],
        "average_precision": result["results"][result["selected"]]["test"][
            "average_precision"
        ],
    }
    if args.check_expected:
        try:
            expected = json.loads(
                Path(args.check_expected).read_text(encoding="utf-8")
            )
        except (OSError, json.JSONDecodeError) as exc:
            print(
                f"error: could not read expected summary "
                f"{args.check_expected}: {exc}",
                file=sys.stderr,
            )
            return 2
        mismatches = compare_expected_summary(expected, result)
        payload["check"] = {
            "ok": not mismatches,
            "mismatches": mismatches[:50],
            "mismatch_count": len(mismatches),
        }
        print(json.dumps(payload, indent=2, sort_keys=True))
        return 0 if not mismatches else 1
    print(json.dumps(payload, indent=2, sort_keys=True))
    return 0


def cmd_benchmark_v13(args: argparse.Namespace) -> int:
    result = run_root_cause(RootCauseConfig())
    path = write_root_cause_report(args.out, result)
    payload: dict[str, object] = {
        "report": str(path),
        "out": str(args.out),
        "gates": result["gates"],
        "challenge": result["challenge"],
        "selected": result["selected"],
        "graph_top1": result["results"][result["selected"]["graph"]]["test"][
            "top1"
        ],
    }
    if args.check_expected:
        try:
            expected = json.loads(
                Path(args.check_expected).read_text(encoding="utf-8")
            )
        except (OSError, json.JSONDecodeError) as exc:
            print(
                f"error: could not read expected summary "
                f"{args.check_expected}: {exc}",
                file=sys.stderr,
            )
            return 2
        mismatches = compare_expected_summary(expected, result)
        payload["check"] = {
            "ok": not mismatches,
            "mismatches": mismatches[:50],
            "mismatch_count": len(mismatches),
        }
        print(json.dumps(payload, indent=2, sort_keys=True))
        return 0 if not mismatches else 1
    print(json.dumps(payload, indent=2, sort_keys=True))
    return 0


def cmd_benchmark_v12(args: argparse.Namespace) -> int:
    result = run_order_arrival(
        OrderArrivalConfig(),
        seeds=tuple(range(700, 710)),
        train_seeds=tuple(range(800, 900)),
        q_episodes=300,
    )
    path = write_order_arrival_report(args.out, result)
    payload: dict[str, object] = {
        "report": str(path),
        "out": str(args.out),
        "gates": result["gates"],
        "challenge": result["challenge"],
        "scripted_best_value": result["scripted_best_value"],
        "learned_value": result["learned_value"],
        "learned_success": result["learned_success"],
    }
    if args.check_expected:
        try:
            expected = json.loads(
                Path(args.check_expected).read_text(encoding="utf-8")
            )
        except (OSError, json.JSONDecodeError) as exc:
            print(
                f"error: could not read expected summary "
                f"{args.check_expected}: {exc}",
                file=sys.stderr,
            )
            return 2
        mismatches = compare_expected_summary(expected, result)
        payload["check"] = {
            "ok": not mismatches,
            "mismatches": mismatches[:50],
            "mismatch_count": len(mismatches),
        }
        print(json.dumps(payload, indent=2, sort_keys=True))
        return 0 if not mismatches else 1
    print(json.dumps(payload, indent=2, sort_keys=True))
    return 0


def cmd_benchmark_v11(args: argparse.Namespace) -> int:
    result = run_junction_route(
        seeds=tuple(range(300, 310)),
        train_seeds=tuple(range(400, 500)),
        q_episodes=300,
    )
    path = write_junction_route_report(args.out, result)
    payload: dict[str, object] = {
        "report": str(path),
        "out": str(args.out),
        "gates": result["gates"],
        "challenge": result["challenge"],
        "scripted_best_score": result["scripted_best_score"],
        "learned_score": result["learned_score"],
        "learned_success": result["learned_success"],
    }
    if args.check_expected:
        try:
            expected = json.loads(
                Path(args.check_expected).read_text(encoding="utf-8")
            )
        except (OSError, json.JSONDecodeError) as exc:
            print(
                f"error: could not read expected summary "
                f"{args.check_expected}: {exc}",
                file=sys.stderr,
            )
            return 2
        mismatches = compare_expected_summary(expected, result)
        payload["check"] = {
            "ok": not mismatches,
            "mismatches": mismatches[:50],
            "mismatch_count": len(mismatches),
        }
        print(json.dumps(payload, indent=2, sort_keys=True))
        return 0 if not mismatches else 1
    print(json.dumps(payload, indent=2, sort_keys=True))
    return 0


def cmd_benchmark_v10(args: argparse.Namespace) -> int:
    result = run_merge_family(MergeFamilyConfig())
    path = write_merge_family_report(args.out, result)
    summary = build_family_expected(result)
    payload: dict[str, object] = {
        "report": str(path),
        "out": str(args.out),
        "gates": result["gates"],
        "count_mpnn": result["results"]["count_mpnn"],
        "queue_linear": result["results"]["queue_linear"],
    }
    if args.check_expected:
        try:
            expected = json.loads(
                Path(args.check_expected).read_text(encoding="utf-8")
            )
        except (OSError, json.JSONDecodeError) as exc:
            print(
                f"error: could not read expected summary "
                f"{args.check_expected}: {exc}",
                file=sys.stderr,
            )
            return 2
        mismatches = compare_expected_summary(expected, summary)
        payload["check"] = {
            "ok": not mismatches,
            "mismatches": mismatches[:50],
            "mismatch_count": len(mismatches),
        }
        print(json.dumps(payload, indent=2, sort_keys=True))
        return 0 if not mismatches else 1
    print(json.dumps(payload, indent=2, sort_keys=True))
    return 0


def cmd_merge_family(args: argparse.Namespace) -> int:
    if args.pilot:
        config = replace(
            MergeFamilyConfig(),
            train_seeds=tuple(range(900_000, 900_016)),
            val_seeds=tuple(range(900_016, 900_022)),
            test_seeds=tuple(range(900_022, 900_028)),
            assembler_seed_start=910_000,
            furnace3_seed_start=920_000,
            heldout_seed_start=930_000,
        )
    else:
        config = MergeFamilyConfig()
    result = run_merge_family(config)
    path = write_merge_family_report(args.out, result)
    print(
        json.dumps(
            {
                "report": str(path),
                "gates": result["gates"],
                "count_mpnn": result["results"]["count_mpnn"],
                "mean_mpnn": result["results"]["mean_mpnn"],
                "queue_linear": result["results"]["queue_linear"],
                "queue_reference": result["results"]["queue_reference"],
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_benchmark_v09(args: argparse.Namespace) -> int:
    result = run_merge_composition(MergeCompositionConfig())
    path = write_merge_composition_report(args.out, result)
    summary = build_merge_expected(result)
    payload: dict[str, object] = {
        "report": str(path),
        "out": str(args.out),
        "gates": result["gates"],
        "queue_linear": result["results"]["queue_linear"],
        "queue_reference": result["results"]["queue_reference"],
    }
    if args.check_expected:
        try:
            expected = json.loads(
                Path(args.check_expected).read_text(encoding="utf-8")
            )
        except (OSError, json.JSONDecodeError) as exc:
            print(
                f"error: could not read expected summary "
                f"{args.check_expected}: {exc}",
                file=sys.stderr,
            )
            return 2
        mismatches = compare_expected_summary(expected, summary)
        payload["check"] = {
            "ok": not mismatches,
            "mismatches": mismatches[:50],
            "mismatch_count": len(mismatches),
        }
        print(json.dumps(payload, indent=2, sort_keys=True))
        return 0 if not mismatches else 1
    print(json.dumps(payload, indent=2, sort_keys=True))
    return 0


def cmd_merge_composition(args: argparse.Namespace) -> int:
    if args.pilot:
        config = replace(
            MergeCompositionConfig(),
            train_seeds=tuple(range(700_000, 700_016)),
            val_seeds=tuple(range(700_016, 700_022)),
            test_seeds=tuple(range(700_022, 700_028)),
            heldout_seed_start=720_000,
        )
    else:
        config = MergeCompositionConfig()
    result = run_merge_composition(config)
    path = write_merge_composition_report(args.out, result)
    print(
        json.dumps(
            {
                "report": str(path),
                "gates": result["gates"],
                "queue_linear": result["results"]["queue_linear"],
                "queue_reference": result["results"]["queue_reference"],
                "mpnn": result["results"]["mpnn"],
                "cnn": result["results"]["cnn"],
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_spatial_v07(args: argparse.Namespace) -> int:
    config = SpatialV07Config(
        path=(
            LayoutShiftConfig.spatial_v2_path()
            if args.pilot
            else LayoutShiftConfig.spatial_v2_path_formal()
        ),
        merge=(
            LayoutShiftConfig.spatial_v2_merge()
            if args.pilot
            else LayoutShiftConfig.spatial_v2_merge_formal()
        ),
    )
    result = run_spatial_v07(args.out, config)
    summary = build_spatial_expected(result)
    payload: dict[str, object] = {
        "out": str(args.out),
        "status": result["status"],
        "challenge_tasks": result["challenge_tasks"],
        "tasks": {
            name: task["gates"]
            for name, task in result["tasks"].items()
        },
    }
    if args.check_expected:
        try:
            expected = json.loads(
                Path(args.check_expected).read_text(encoding="utf-8")
            )
        except (OSError, json.JSONDecodeError) as exc:
            print(
                f"error: could not read expected summary "
                f"{args.check_expected}: {exc}",
                file=sys.stderr,
            )
            return 2
        mismatches = compare_expected_summary(expected, summary)
        payload["check"] = {
            "ok": not mismatches,
            "mismatches": mismatches[:50],
            "mismatch_count": len(mismatches),
        }
        print(json.dumps(payload, indent=2, sort_keys=True))
        return 0 if not mismatches else 1
    print(json.dumps(payload, indent=2, sort_keys=True))
    return 0


def cmd_topology_shift(args: argparse.Namespace) -> int:
    base_config = (
        LayoutShiftConfig.spatial_v2_formal()
        if args.formal
        else LayoutShiftConfig.spatial_v2()
    )
    report = run_layout_shift(
        replace(
            base_config,
            observation=args.observation,
            gate_model=(
                "cnn"
                if args.observation == "padded-grid"
                else "mpnn"
                if args.observation == "entities"
                else ""
            ),
            cnn_epochs=args.cnn_epochs,
            cnn_hidden=args.cnn_hidden,
        )
    )
    path = write_layout_shift_report(args.out, report)
    print(
        json.dumps(
            {
                "report": str(path),
                "dataset": report["dataset"],
                "gates": report["gates"],
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_stochastic_fault(args: argparse.Namespace) -> int:
    report = run_stochastic_fault(
        StochasticFaultConfig(
            episodes=args.episodes,
            seed_start=args.seed_start,
            noise=args.noise,
            horizon=args.horizon,
            window=args.window,
            fault_time_min=args.fault_time_min,
            fault_time_max=args.fault_time_max,
            target_type=args.target_type,
            repair_ticks=args.repair_ticks,
            fault_threshold=args.fault_threshold,
        )
    )
    path = write_stochastic_fault_report(args.out, report)
    print(
        json.dumps(
            {
                "report": str(path),
                "samples": report["samples"],
                "positive_rate": report["positive_rate"],
                "gates": report["gates"],
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_benchmark_v08(args: argparse.Namespace) -> int:
    detection = StochasticFaultConfig(
        episodes=args.detection_episodes,
        seed_start=args.detection_seed_start,
        noise=args.detection_noise,
        horizon=args.detection_horizon,
        window=args.detection_window,
        fault_time_min=args.detection_fault_time_min,
        fault_time_max=args.detection_fault_time_max,
        target_type=args.detection_target_type,
        repair_ticks=args.detection_repair_ticks,
        fault_threshold=args.detection_fault_threshold,
    )
    pomdp = POMDPMaintenanceSuiteConfig(
        maintenance=POMDPMaintenanceConfig(
            noise=args.pomdp_noise,
            repair_ticks=args.pomdp_repair_ticks,
            success_score=args.pomdp_success_score,
            fault_penalty=args.pomdp_fault_penalty,
        ),
        test_seeds=tuple(
            range(
                args.pomdp_test_seed_start,
                args.pomdp_test_seed_start + args.pomdp_test_episodes,
            )
        ),
        validation_seeds=tuple(
            range(
                args.pomdp_validation_seed_start,
                args.pomdp_validation_seed_start
                + args.pomdp_validation_episodes,
            )
        ),
        train_seeds=tuple(
            range(
                args.pomdp_train_seed_start,
                args.pomdp_train_seed_start + args.pomdp_train_episodes,
            )
        ),
        q_episodes=args.pomdp_q_episodes,
        particles=args.pomdp_particles,
    )
    result = run_factory_v08(
        args.out,
        FactoryV08Config(detection=detection, pomdp=pomdp),
    )
    summary = build_v08_expected(result)
    payload: dict[str, object] = {
        "out": str(args.out),
        "challenge_tasks": result["challenge_tasks"],
        "gates": {
            task: task_result["gates"]
            for task, task_result in result["tasks"].items()
        },
    }
    if args.check_expected:
        try:
            expected = json.loads(
                Path(args.check_expected).read_text(encoding="utf-8")
            )
        except (OSError, json.JSONDecodeError) as exc:
            print(
                f"error: could not read expected summary "
                f"{args.check_expected}: {exc}",
                file=sys.stderr,
            )
            return 2
        mismatches = compare_expected_summary(expected, summary)
        payload["check"] = {
            "ok": not mismatches,
            "mismatches": mismatches[:50],
            "mismatch_count": len(mismatches),
        }
        print(json.dumps(payload, indent=2, sort_keys=True))
        return 0 if not mismatches else 1
    print(json.dumps(payload, indent=2, sort_keys=True))
    return 0


def cmd_pomdp_maintenance(args: argparse.Namespace) -> int:
    test_seeds = tuple(
        range(args.test_seed_start, args.test_seed_start + args.test_episodes)
    )
    validation_seeds = tuple(
        range(
            args.validation_seed_start,
            args.validation_seed_start + args.validation_episodes,
        )
    )
    train_seeds = tuple(
        range(
            args.train_seed_start,
            args.train_seed_start + args.train_episodes,
        )
    )
    suite = POMDPMaintenanceSuiteConfig(
        maintenance=POMDPMaintenanceConfig(
            episode_ticks=args.episode_ticks,
            decision_interval=args.decision_interval,
            success_score=args.success_score,
            fault_threshold=args.fault_threshold,
            repair_ticks=args.repair_ticks,
            maintenance_ticks=args.maintenance_ticks,
            wear_rate_min=args.wear_rate_min,
            wear_rate_max=args.wear_rate_max,
            hazard_start=args.hazard_start,
            hazard_scale=args.hazard_scale,
            noise=args.noise,
            window=args.window,
            inspect_cost=args.inspect_cost,
            repair_cost=args.repair_cost,
            fault_penalty=args.fault_penalty,
            target_type=args.target_type,
        ),
        test_seeds=test_seeds,
        validation_seeds=validation_seeds,
        train_seeds=train_seeds,
        q_episodes=args.q_episodes,
        q_seed=args.q_seed,
        particles=args.particles,
        control_gain=args.control_gain,
        success_gate=args.success_gate,
    )
    report = run_pomdp_maintenance(suite)
    path = write_pomdp_maintenance_report(args.out, report)
    payload: dict[str, object] = {
        "report": str(path),
        "gates": report["gates"],
        "comparison": report["comparison"],
        "selection": report["selection"],
    }
    if args.check_expected:
        try:
            expected = json.loads(
                Path(args.check_expected).read_text(encoding="utf-8")
            )
        except (OSError, json.JSONDecodeError) as exc:
            print(
                f"error: could not read expected summary "
                f"{args.check_expected}: {exc}",
                file=sys.stderr,
            )
            return 2
        mismatches = compare_expected_summary(
            expected, build_pomdp_task_summary(report)
        )
        payload["check"] = {
            "ok": not mismatches,
            "mismatches": mismatches[:50],
            "mismatch_count": len(mismatches),
        }
        print(json.dumps(payload, indent=2, sort_keys=True))
        return 0 if not mismatches else 1
    print(json.dumps(payload, indent=2, sort_keys=True))
    return 0


def cmd_order_planning(args: argparse.Namespace) -> int:
    config = FactoryConfig(
        width=16,
        height=8,
        ticks_per_episode=300,
        decision_interval=10,
        entity_budget=32,
        rock_density=0.0,
        ore_patches=1,
        starter_line=True,
        emit_events=True,
    )
    planning = OrderPlanningConfig(
        episode_ticks=300,
        decision_interval=10,
        success_value=args.success_value,
        blocks=args.blocks,
        population=args.population,
        elites=args.elites,
        iterations=args.iterations,
        random_samples=args.random_samples,
    )
    seeds = tuple(int(value) for value in args.seeds.split(","))
    report = run_order_planning(config, planning, seeds=seeds)
    path = write_order_planning_report(args.out, report)
    print(json.dumps({"report": str(path), **report}, indent=2, sort_keys=True))
    return 0


def cmd_order_arrival(args: argparse.Namespace) -> int:
    arrivals = OrderArrivalConfig(
        episode_ticks=300,
        decision_interval=10,
        success_value=args.success_value,
        deadline_min=args.deadline_min,
        deadline_max=args.deadline_max,
        signal_accuracy=args.signal_accuracy,
    )
    seeds = tuple(int(value) for value in args.seeds.split(","))
    train_seeds = tuple(
        range(args.train_seed_start, args.train_seed_start + args.train_episodes)
    )
    report = run_order_arrival(
        arrivals,
        seeds=seeds,
        train_seeds=train_seeds,
        q_episodes=args.q_episodes,
    )
    path = write_order_arrival_report(args.out, report)
    print(json.dumps({"report": str(path), **report}, indent=2, sort_keys=True))
    return 0


def cmd_order_control(args: argparse.Namespace) -> int:
    config = FactoryConfig(
        width=16,
        height=8,
        ticks_per_episode=300,
        decision_interval=10,
        entity_budget=32,
        rock_density=0.0,
        ore_patches=1,
        starter_line=True,
        emit_events=True,
    )
    orders = OrderControlConfig(
        episode_ticks=300,
        decision_interval=10,
        success_value=args.success_value,
        orders=OrderConfig(enabled=True),
    )
    seeds = tuple(int(value) for value in args.seeds.split(","))
    results = run_order_control(
        config,
        orders,
        seeds=seeds,
        episodes=args.episodes,
        q_episodes=args.q_episodes,
    )
    report = write_order_control_report(
        args.out,
        results,
        config={
            "width": config.width,
            "height": config.height,
            "seeds": list(seeds),
            "success_value": orders.success_value,
        },
    )
    print(json.dumps({"report": str(report), "results": results}, indent=2, sort_keys=True))
    return 0


def cmd_production_mix(args: argparse.Namespace) -> int:
    config = FactoryConfig(
        width=16,
        height=8,
        ticks_per_episode=300,
        decision_interval=10,
        entity_budget=32,
        rock_density=0.0,
        ore_patches=1,
        starter_line=True,
        emit_events=True,
    )
    mix = ProductionMixConfig(
        episode_ticks=300,
        decision_interval=10,
        success_score=args.success_score,
    )
    seeds = tuple(int(value) for value in args.seeds.split(","))
    results = run_production_mix(
        config,
        mix,
        seeds=seeds,
        episodes=args.episodes,
        q_episodes=args.q_episodes,
    )
    report = write_production_mix_report(
        args.out,
        results,
        config={
            "width": config.width,
            "height": config.height,
            "seeds": list(seeds),
            "success_score": mix.success_score,
            "component_score": mix.production.component_score,
        },
    )
    print(json.dumps({"report": str(report), "results": results}, indent=2, sort_keys=True))
    return 0


def cmd_replay_browser(args: argparse.Namespace) -> int:
    if args.show:
        summary = summarize_replay(args.show)
        print(format_replay_table([summary]))
        return 0
    paths = find_replays(args.root)
    if not paths:
        print(f"no replay.json files under {args.root}")
        return 0
    summaries = [summarize_replay(path) for path in paths]
    print(format_replay_table(summaries, limit=args.limit))
    return 0


def cmd_task_cards(args: argparse.Namespace) -> int:
    cards = find_task_cards(args.root)
    if args.show:
        card = resolve_task_card(cards, args.show)
        if card is None:
            print(f"task card not found: {args.show}")
            return 1
        print(read_task_card(card))
        return 0
    if not cards:
        print(f"no task cards under {args.root}")
        return 0
    print(format_task_card_table(cards))
    return 0


def cmd_generative_audit(args: argparse.Namespace) -> int:
    report = run_generative_audit(
        GenerativeAuditConfig(
            seeds=args.seeds, seed_start=args.seed_start
        )
    )
    path = write_generative_audit_report(args.out, report)
    print(json.dumps({"report": str(path), **report}, indent=2, sort_keys=True))
    return 0


def cmd_benchmark_v03(args: argparse.Namespace) -> int:
    if args.expected and args.skip_v02_planning:
        print(
            "error: --expected requires the v0.2 planning block; remove "
            "--skip-v02-planning",
            file=sys.stderr,
        )
        return 2
    report = run_factory_v03(
        args.out,
        FactoryV03Config(),
        include_v02_planning=not args.skip_v02_planning,
        include_diagnostics=not args.skip_diagnostics,
        include_production_diagnostic=not args.skip_production,
    )
    path = write_factory_v03_report(args.out, report)
    payload: dict[str, object] = {
        "report": str(path),
        "core_episodes": report["blocks"]["core"]["episodes"],
        "core_hash": report["blocks"]["core"]["config_hash"],
        "order_control": report["blocks"]["order_control"]["value"]["mean_value"],
        "order_planning": report["blocks"]["order_planning"]["results"]["cem"]["mean_value"],
    }
    if args.expected:
        summary = build_v03_expected(report)
        expected_path = write_expected_summary(args.expected, summary)
        payload["expected"] = str(expected_path)
    if args.check_expected:
        try:
            expected = json.loads(
                Path(args.check_expected).read_text(encoding="utf-8")
            )
        except (OSError, json.JSONDecodeError) as exc:
            print(
                f"error: could not read expected summary "
                f"{args.check_expected}: {exc}",
                file=sys.stderr,
            )
            return 2
        actual = build_v03_expected(report)
        sections = None
        if args.skip_v02_planning:
            sections = tuple(key for key in actual if key != "planning")
        mismatches = compare_expected_summary(
            expected, actual, sections=sections
        )
        payload["check"] = {
            "ok": not mismatches,
            "mismatches": mismatches[:50],
            "mismatch_count": len(mismatches),
        }
        print(json.dumps(payload, indent=2, sort_keys=True))
        return 0 if not mismatches else 1
    print(json.dumps(payload, indent=2, sort_keys=True))
    return 0


def cmd_fault_calibration(args: argparse.Namespace) -> int:
    config = FaultCalibrationConfig(
        episodes=args.episodes,
        seed_start=args.seed_start,
        horizon=args.horizon,
        sample_interval=args.sample_interval,
        noise=args.noise,
    )
    results = run_fault_calibration(config)
    report = write_fault_calibration_report(args.out, results)
    print(json.dumps({"report": str(report), "results": results}, indent=2, sort_keys=True))
    return 0


def cmd_maintenance_calibration(args: argparse.Namespace) -> int:
    config = MaintenanceCalibrationConfig(
        episodes=args.episodes,
        seed_start=args.seed_start,
        horizon=args.horizon,
        maintenance_probability=args.maintenance_probability,
    )
    results = run_maintenance_calibration(config)
    report = write_maintenance_calibration_report(args.out, results)
    print(
        json.dumps(
            {"report": str(report), "results": results},
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_fault_benchmark(args: argparse.Namespace) -> int:
    config = FactoryConfig(
        width=16,
        height=8,
        ticks_per_episode=500,
        decision_interval=10,
        entity_budget=32,
        rock_density=0.0,
        ore_patches=1,
        starter_line=True,
        emit_events=True,
    )
    faults = FaultConfig(
        enabled=True,
        wear_per_craft=1,
        fault_threshold=args.threshold,
        repair_ticks=args.repair_ticks,
    )
    results = run_fault_benchmark(
        args.out,
        episodes=args.episodes,
        seed_start=args.seed_start,
        config=config,
        faults=faults,
        horizon=args.horizon,
        sample_interval=args.sample_interval,
    )
    summary = {
        "out": args.out,
        "views": {
            name: {
                "samples": payload["samples"],
                "positive_rate": payload["positive_rate"],
            }
            for name, payload in results["views"].items()
        },
        "report": str(Path(args.out) / "fault_report.md"),
    }
    print(json.dumps(summary, indent=2, sort_keys=True))
    return 0


def cmd_fault_power(args: argparse.Namespace) -> int:
    config = FactoryConfig(
        width=16,
        height=8,
        ticks_per_episode=500,
        decision_interval=10,
        entity_budget=32,
        rock_density=0.0,
        ore_patches=1,
        starter_line=True,
        emit_events=True,
    )
    interaction = FaultPowerConfig(
        episode_ticks=500,
        decision_interval=10,
        repair_cost=args.repair_cost,
        success_score=args.success_score,
        faults=FaultConfig(
            enabled=True,
            wear_per_craft=1,
            fault_threshold=args.threshold,
            repair_ticks=args.repair_ticks,
        ),
        power=PowerConfig(
            enabled=True,
            generator_count=1,
            generator_capacity=args.capacity,
            generator_radius=8,
        ),
    )
    results = run_fault_power(
        config,
        interaction,
        episodes=args.episodes,
        train_episodes=args.train_episodes,
    )
    report = write_fault_power_report(
        args.out,
        results,
        config={
            "generator_capacity": args.capacity,
            "fault_threshold": args.threshold,
            "repair_ticks": args.repair_ticks,
            "repair_cost": args.repair_cost,
            "success_score": args.success_score,
        },
    )
    print(json.dumps({"report": str(report), "results": results}, indent=2, sort_keys=True))
    return 0


def cmd_power_benchmark(args: argparse.Namespace) -> int:
    config = FactoryConfig(
        width=16,
        height=8,
        ticks_per_episode=500,
        decision_interval=10,
        entity_budget=32,
        rock_density=0.0,
        ore_patches=1,
        starter_line=True,
        emit_events=True,
    )
    power = PowerConfig(
        enabled=True,
        generator_count=args.generators,
        generator_capacity=args.capacity,
        generator_radius=args.radius,
        load_jitter=args.load_jitter,
        capacity_jitter=args.capacity_jitter,
        variation_period=args.variation_period,
    )
    results = run_power_benchmark(
        args.out,
        episodes=args.episodes,
        seed_start=args.seed_start,
        config=config,
        power=power,
    )
    summary = {
        "out": args.out,
        "views": {
            name: {
                "samples": payload["samples"],
                "positive_rate": payload["positive_rate"],
            }
            for name, payload in results["views"].items()
        },
        "report": str(Path(args.out) / "power_report.md"),
    }
    print(json.dumps(summary, indent=2, sort_keys=True))
    return 0


def cmd_fault_recovery(args: argparse.Namespace) -> int:
    config = FactoryConfig(
        width=16,
        height=8,
        ticks_per_episode=500,
        decision_interval=10,
        entity_budget=32,
        rock_density=0.0,
        ore_patches=1,
        starter_line=True,
        emit_events=True,
    )
    faults = FaultConfig(
        enabled=True,
        wear_per_craft=1,
        fault_threshold=args.threshold,
        repair_ticks=args.repair_ticks,
    )
    recovery = FaultRecoveryConfig(
        episode_ticks=500,
        decision_interval=10,
        repair_cost=args.repair_cost,
        success_score=args.success_score,
    )
    results = run_fault_recovery(
        config,
        faults,
        recovery,
        episodes=args.episodes,
        train_episodes=args.train_episodes,
    )
    report = write_fault_recovery_report(
        args.out,
        results,
        config={
            "fault_threshold": args.threshold,
            "repair_ticks": args.repair_ticks,
            "repair_cost": args.repair_cost,
            "success_score": args.success_score,
        },
    )
    print(json.dumps({"report": str(report), "results": results}, indent=2, sort_keys=True))
    return 0


def cmd_power_allocation(args: argparse.Namespace) -> int:
    config = FactoryConfig(
        width=16,
        height=8,
        ticks_per_episode=500,
        decision_interval=10,
        entity_budget=32,
        rock_density=0.0,
        ore_patches=1,
        starter_line=True,
        emit_events=True,
    )
    allocation = PowerAllocationConfig(
        episode_ticks=500,
        decision_interval=10,
        success_score=args.success_score,
        power=PowerConfig(
            enabled=True,
            generator_count=1,
            generator_capacity=args.capacity,
            generator_radius=8,
            load_jitter=args.load_jitter,
            capacity_jitter=args.capacity_jitter,
            variation_period=args.variation_period,
        ),
    )
    results = run_power_allocation(
        config,
        allocation,
        episodes=args.episodes,
        train_episodes=args.train_episodes,
    )
    report = write_power_allocation_report(
        args.out,
        results,
        config={
            "generator_capacity": args.capacity,
            "success_score": args.success_score,
            "load_jitter": args.load_jitter,
            "capacity_jitter": args.capacity_jitter,
            "variation_period": args.variation_period,
        },
    )
    print(json.dumps({"report": str(report), "results": results}, indent=2, sort_keys=True))
    return 0


def cmd_coverage_suite(args: argparse.Namespace) -> int:
    report = run_coverage_suite(
        args.out,
        CoverageSuiteConfig(
            fast=args.fast,
            include_reliability=not args.skip_reliability,
            include_wired=not args.skip_wired,
            include_partial=not args.skip_partial,
            include_crew_schedule=not args.skip_crew_schedule,
            include_crew_triage=not args.skip_crew_triage,
            include_preventive_wire=not args.skip_preventive_wire,
            include_recipe_choice=not args.skip_recipe_choice,
            include_maintenance_threshold=not args.skip_maintenance_threshold,
            include_mpnn=args.include_mpnn,
            include_sequence=not args.skip_sequence,
        ),
    )
    summary = build_coverage_expected(report)
    if args.expected:
        expected_path = write_expected_summary(args.expected, summary)
        print(json.dumps({"expected": str(expected_path)}))
    if args.check_expected:
        expected = json.loads(Path(args.check_expected).read_text(encoding="utf-8"))
        mismatches = compare_coverage_expected(expected, summary)
        if mismatches:
            print(json.dumps({"mismatches": mismatches}, indent=2))
            return 1
        print(json.dumps({"mismatches": []}))
        return 0
    print(json.dumps(report["summary"], indent=2, sort_keys=True))
    return 0


def cmd_assembly_suite(args: argparse.Namespace) -> int:
    report = run_assembly_suite(
        args.out, AssemblySuiteConfig(fast=args.fast)
    )
    summary = build_assembly_expected(report)
    if args.expected:
        expected_path = write_expected_summary(args.expected, summary)
        print(json.dumps({"expected": str(expected_path)}))
    if args.check_expected:
        expected = json.loads(Path(args.check_expected).read_text(encoding="utf-8"))
        mismatches = compare_assembly_expected(expected, summary)
        if mismatches:
            print(json.dumps({"mismatches": mismatches}, indent=2))
            return 1
        print(json.dumps({"mismatches": []}))
        return 0
    print(json.dumps(report["summary"], indent=2, sort_keys=True))
    return 0


def cmd_partial_throughput(args: argparse.Namespace) -> int:
    config = PartialThroughputConfig(
        episodes=args.episodes,
        warmup_ticks=args.warmup_ticks,
        episode_ticks=args.episode_ticks,
        sample_interval=args.sample_interval,
        horizon=args.horizon,
        dropout=args.dropout,
        window=args.window,
        sequence_epochs=args.sequence_epochs,
        sequence_hidden=args.sequence_hidden,
        sequence_layers=args.sequence_layers,
    )
    report = run_partial_throughput(
        config, include_sequence=not args.skip_sequence
    )
    path = write_partial_throughput_report(args.out, report)
    print(json.dumps({"report": str(path), "dataset": report["dataset"]}, indent=2, sort_keys=True))
    return 0


def cmd_reliability_contract(args: argparse.Namespace) -> int:
    train_blocks = tuple(
        range(args.train_block_start, args.train_block_end + 1, 2)
    )
    test_blocks = tuple(
        range(args.test_block_start, args.test_block_end + 1, 2)
    )
    config = ReliabilityContractConfig(
        train_blocks=train_blocks,
        test_blocks=test_blocks,
        episodes_per_block=args.episodes_per_block,
        bootstrap_samples=args.bootstrap_samples,
    )
    report = run_reliability_contract(config)
    path = write_reliability_contract_report(args.out, report)
    print(json.dumps({"report": str(path), "summary": report["summary"]}, indent=2, sort_keys=True))
    return 0


def cmd_wire_repair(args: argparse.Namespace) -> int:
    config = FactoryConfig(
        width=16,
        height=8,
        ticks_per_episode=500,
        decision_interval=10,
        entity_budget=32,
        rock_density=0.0,
        ore_patches=1,
        starter_line=True,
        emit_events=True,
    )
    repair = WireRepairConfig(
        episode_ticks=500,
        decision_interval=10,
        repair_budget=args.repair_budget,
        repair_ticks=args.repair_ticks,
        repair_cost=args.repair_cost,
        success_score=args.success_score,
        power=PowerConfig(
            enabled=True,
            topology="wired",
            generator_count=1,
            generator_capacity=args.capacity,
            generator_radius=8,
            wire_redundancy=2,
        ),
    )
    seeds = tuple(int(value) for value in args.seeds.split(","))
    results = run_wire_repair(
        config,
        repair,
        episodes=args.episodes,
        train_episodes=args.train_episodes,
        seeds=seeds,
        train_seed_start=args.train_seed_start,
    )
    report = write_wire_repair_report(
        args.out,
        results,
        config={
            "repair_budget": args.repair_budget,
            "repair_ticks": args.repair_ticks,
            "repair_cost": args.repair_cost,
            "restoration_reward": repair.restoration_reward,
            "wasted_penalty": repair.wasted_penalty,
            "success_score": args.success_score,
            "generator_capacity": args.capacity,
            "fault_ticks": list(repair.fault_ticks),
            "seeds": list(seeds),
            "train_seed_start": args.train_seed_start,
            "train_episodes": args.train_episodes,
        },
    )
    print(
        json.dumps(
            {"report": str(report), "results": results},
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_wired_cascade(args: argparse.Namespace) -> int:
    config = WiredCascadeConfig(
        layouts=args.layouts,
        seed_start=args.seed_start,
        max_faults_per_layout=args.max_faults,
        mpnn_epochs=args.mpnn_epochs,
        mpnn_hidden=args.mpnn_hidden,
        mpnn_layers=args.mpnn_layers,
    )
    report = run_wired_cascade(config, include_mpnn=not args.skip_mpnn)
    path = write_wired_cascade_report(args.out, report)
    print(json.dumps({"report": str(path), "dataset": report["dataset"]}, indent=2, sort_keys=True))
    return 0


def cmd_crew_layout_ranker(args: argparse.Namespace) -> int:
    config = FactoryConfig(
        width=32,
        height=16,
        ticks_per_episode=500,
        decision_interval=10,
        entity_budget=32,
        rock_density=0.0,
        ore_patches=1,
        starter_line=True,
        emit_events=True,
    )
    multi = MultiCrewConfig(
        episode_ticks=500,
        decision_interval=10,
        loop_failure_tick=90,
        small_failure_tick=110,
        large_failure_tick=130,
        randomize_crew_b=True,
        crew_b_min_distance=8,
        scenario="random_gear",
        success_score=400,
        power=PowerConfig(
            enabled=True,
            topology="wired",
            generator_count=1,
            generator_capacity=24,
            generator_radius=8,
            wire_redundancy=2,
        ),
    )
    cfg = CrewRankerConfig(
        train_seeds=tuple(
            range(args.train_seed_start, args.train_seed_start + args.train_episodes)
        ),
        eval_seeds=tuple(int(value) for value in args.seeds.split(",")),
        max_iter=args.max_iter,
    )
    report = run_crew_ranker(
        config, multi, cfg=cfg, gate_profile="layout"
    )
    path = write_crew_ranker_report(args.out, report)
    print(
        json.dumps(
            {
                "report": str(path),
                "gates": report["gates"],
                "positive": report["positive"],
                "results": {
                    name: {
                        "score": row["mean_score"],
                        "success": row["success_rate"],
                    }
                    for name, row in report["results"].items()
                },
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_junction_order_audit(args: argparse.Namespace) -> int:
    report = run_junction_order_audit(
        JunctionOrderAuditConfig(
            ticks=args.ticks,
            build_interval=args.build_interval,
            random_episodes=args.random_episodes,
        )
    )
    path = write_junction_order_report(args.out, report)
    print(
        json.dumps(
            {
                "report": str(path),
                "gates": report["gates"],
                "positive": report["positive"],
                "scripted": report["scripted"],
                "random": report["random"],
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_junction_search_audit(args: argparse.Namespace) -> int:
    report = run_junction_search_audit(
        JunctionSearchConfig(
            population=args.population,
            iterations=args.iterations,
            random_episodes=args.random_episodes,
        )
    )
    path = write_junction_search_report(args.out, report)
    print(
        json.dumps(
            {
                "report": str(path),
                "gates": report["gates"],
                "positive": report["positive"],
                "audit_complete": report["audit_complete"],
                "cem": report["cem"],
                "random": report["random"],
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_junction_control_audit(args: argparse.Namespace) -> int:
    report = run_junction_control_audit(
        JunctionControlAuditConfig(
            ticks=args.ticks,
            random_episodes=args.random_episodes,
        )
    )
    path = write_junction_control_report(args.out, report)
    print(
        json.dumps(
            {
                "report": str(path),
                "gates": report["gates"],
                "positive": report["positive"],
                "scripted": report["scripted"],
                "random": report["random"],
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_junction_backpressure(args: argparse.Namespace) -> int:
    report = run_junction_backpressure(
        JunctionBackpressureConfig(ticks=args.ticks)
    )
    path = write_junction_backpressure_report(args.out, report)
    print(
        json.dumps(
            {
                "report": str(path),
                "gates": report["gates"],
                "positive": report["positive"],
                "metrics": report["metrics"],
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_junction_ranking_audit(args: argparse.Namespace) -> int:
    report = run_junction_ranking_audit(
        JunctionTaskConfig(ticks=args.ticks)
    )
    path = write_junction_ranking_report(args.out, report)
    print(
        json.dumps(
            {
                "report": str(path),
                "gates": report["gates"],
                "positive": report["positive"],
                "audit_complete": report["audit_complete"],
                "gear_levels": report["gear_levels"],
                "blocked_levels": len(report["blocked_levels"]),
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_junction_task_audit(args: argparse.Namespace) -> int:
    report = run_junction_task_audit(
        JunctionTaskConfig(ticks=args.ticks)
    )
    path = write_junction_task_report(args.out, report)
    print(
        json.dumps(
            {
                "report": str(path),
                "gates": report["gates"],
                "positive": report["positive"],
                "random_mean_gears": report["random_mean_gears"],
                "results": report["results"],
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_junction_audit(args: argparse.Namespace) -> int:
    report = run_junction_audit(JunctionAuditConfig(ticks=args.ticks))
    path = write_junction_audit_report(args.out, report)
    print(
        json.dumps(
            {
                "report": str(path),
                "gates": report["gates"],
                "positive": report["positive"],
                "results": report["results"],
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_layout_graph(args: argparse.Namespace) -> int:
    config = LayoutGraphConfig(
        train_layouts=args.train_layouts,
        samples=args.samples,
        seed_start=args.seed_start,
        eval_start=args.eval_start,
        epochs=args.epochs,
        layers=args.layers,
    )
    report = run_layout_graph(config)
    path = write_layout_graph_report(args.out, report)
    print(
        json.dumps(
            {
                "report": str(path),
                "gates": report["gates"],
                "positive": report["positive"],
                "mean_success": report["mean_success"],
                "models": report["models"],
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_layout_structural(args: argparse.Namespace) -> int:
    config = LayoutStructuralConfig(
        train_layouts=args.train_layouts,
        samples=args.samples,
        seed_start=args.seed_start,
        eval_start=args.eval_start,
        epochs=args.epochs,
    )
    report = run_layout_structural(config)
    path = write_layout_structural_report(args.out, report)
    print(
        json.dumps(
            {
                "report": str(path),
                "gates": report["gates"],
                "positive": report["positive"],
                "mean_success": report["mean_success"],
                "models": report["models"],
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_layout_conditional_neural(args: argparse.Namespace) -> int:
    config = LayoutConditionalNeuralConfig(
        train_layouts=args.train_layouts,
        samples=args.samples,
        seed_start=args.seed_start,
        eval_start=args.eval_start,
        epochs=args.epochs,
    )
    report = run_layout_conditional_neural(config)
    path = write_layout_conditional_neural_report(args.out, report)
    print(
        json.dumps(
            {
                "report": str(path),
                "gates": report["gates"],
                "positive": report["positive"],
                "mean_success": report["mean_success"],
                "model": report["model"],
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_layout_conditional(args: argparse.Namespace) -> int:
    config = LayoutConditionalConfig(
        train_layouts=args.train_layouts,
        samples=args.samples,
        seed_start=args.seed_start,
        eval_start=args.eval_start,
    )
    report = run_layout_conditional(config)
    path = write_layout_conditional_report(args.out, report)
    print(
        json.dumps(
            {
                "report": str(path),
                "gates": report["gates"],
                "positive": report["positive"],
                "results": report["results"],
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_layout_action_neural(args: argparse.Namespace) -> int:
    config = LayoutActionNeuralConfig(
        train_layouts=args.train_layouts,
        samples=args.samples,
        seed_start=args.seed_start,
        epochs=args.epochs,
    )
    report = run_layout_action_neural(config)
    path = write_layout_action_neural_report(args.out, report)
    print(
        json.dumps(
            {
                "report": str(path),
                "gates": report["gates"],
                "positive": report["positive"],
                "results": report["results"],
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_layout_gru(args: argparse.Namespace) -> int:
    config = LayoutGRUConfig(
        train_layouts=args.train_layouts,
        samples=args.samples,
        seed_start=args.seed_start,
        epochs=args.epochs,
    )
    report = run_layout_gru(config)
    path = write_layout_gru_report(args.out, report)
    print(
        json.dumps(
            {
                "report": str(path),
                "gates": report["gates"],
                "positive": report["positive"],
                "results": report["results"],
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_layout_actions(args: argparse.Namespace) -> int:
    config = LayoutActionAuditConfig(
        train_layouts=args.train_layouts,
        samples=args.samples,
        seed_start=args.seed_start,
    )
    report = run_layout_action_audit(config)
    path = write_layout_action_report(args.out, report)
    print(
        json.dumps(
            {
                "report": str(path),
                "gates": report["gates"],
                "positive": report["positive"],
                "results": report["results"],
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_layout_generation(args: argparse.Namespace) -> int:
    config = LayoutGenerationConfig(
        train_layouts=args.train_layouts,
        samples=args.samples,
        seed_start=args.seed_start,
        order=args.order,
    )
    report = run_layout_generation_audit(config)
    path = write_layout_generation_report(args.out, report)
    print(
        json.dumps(
            {
                "report": str(path),
                "gates": report["gates"],
                "positive": report["positive"],
                "results": report["results"],
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_layout_grammar(args: argparse.Namespace) -> int:
    config = LayoutGrammarAuditConfig(
        seeds_per_configuration=args.seeds,
        seed_start=args.seed_start,
    )
    report = run_layout_grammar_audit(config)
    path = write_layout_grammar_report(args.out, report)
    print(
        json.dumps(
            {
                "report": str(path),
                "gates": report["gates"],
                "positive": report["positive"],
                "results": report["results"],
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_crew_ranker(args: argparse.Namespace) -> int:
    config = FactoryConfig(
        width=16,
        height=8,
        ticks_per_episode=500,
        decision_interval=10,
        entity_budget=32,
        rock_density=0.0,
        ore_patches=1,
        starter_line=True,
        emit_events=True,
    )
    multi = MultiCrewConfig(
        episode_ticks=500,
        decision_interval=10,
        loop_failure_tick=args.loop_failure,
        small_failure_tick=args.small_failure,
        large_failure_tick=args.large_failure,
        success_score=args.success_score,
    )
    cfg = CrewRankerConfig(
        train_seeds=tuple(
            range(args.train_seed_start, args.train_seed_start + args.train_episodes)
        ),
        eval_seeds=tuple(int(value) for value in args.seeds.split(",")),
        max_iter=args.max_iter,
    )
    report = run_crew_ranker(config, multi, cfg=cfg)
    path = write_crew_ranker_report(args.out, report)
    print(
        json.dumps(
            {
                "report": str(path),
                "gates": report["gates"],
                "positive": report["positive"],
                "results": {
                    name: {
                        "score": row["mean_score"],
                        "success": row["success_rate"],
                    }
                    for name, row in report["results"].items()
                },
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_multi_crew(args: argparse.Namespace) -> int:
    config = FactoryConfig(
        width=16,
        height=8,
        ticks_per_episode=500,
        decision_interval=10,
        entity_budget=32,
        rock_density=0.0,
        ore_patches=1,
        starter_line=True,
        emit_events=True,
    )
    multi = MultiCrewConfig(
        episode_ticks=500,
        decision_interval=10,
        loop_failure_tick=args.loop_failure,
        small_failure_tick=args.small_failure,
        large_failure_tick=args.large_failure,
        success_score=args.success_score,
    )
    seeds = tuple(int(value) for value in args.seeds.split(","))
    results = run_multi_crew(
        config,
        multi,
        episodes=args.episodes,
        train_episodes=args.train_episodes,
        seeds=seeds,
        train_seed_start=args.train_seed_start,
    )
    report = write_multi_crew_report(
        args.out,
        results,
        config={
            "warning_tick": multi.warning_tick,
            "loop_failure_tick": multi.loop_failure_tick,
            "small_failure_tick": multi.small_failure_tick,
            "large_failure_tick": multi.large_failure_tick,
            "success_score": multi.success_score,
            "seeds": list(seeds),
            "train_episodes": args.train_episodes,
            "train_seed_start": args.train_seed_start,
        },
    )
    print(json.dumps({"report": str(report), "results": results}, indent=2, sort_keys=True))
    return 0


def cmd_causal_remove(args: argparse.Namespace) -> int:
    config = CausalConfig(
        episodes=args.episodes,
        seed_start=args.seed_start,
    )
    report = run_causal(config)
    out = Path(args.out)
    write_causal_report(out, report)
    print(
        json.dumps(
            {"out": str(out), "rows": report["rows"], "views": report["views"]},
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_latent_cluster(args: argparse.Namespace) -> int:
    if args.pilot:
        config = LatentClusterConfig(
            train_seed_start=100_000,
            val_seed_start=102_000,
            test_seed_start=103_000,
        )
    else:
        config = LatentClusterConfig(
            train_seed_start=args.train_seed_start,
            val_seed_start=args.val_seed_start,
            test_seed_start=args.test_seed_start,
            train_graphs_per_family=args.train_graphs,
            val_graphs=args.val_graphs,
            test_graphs=args.test_graphs,
            interventions=args.interventions,
            noise=args.noise,
        )
    report = run_latent_cluster(config)
    path = write_latent_cluster_report(args.out, report)
    print(
        json.dumps(
            {
                "report": str(path),
                "data": report["data"],
                "selected": report["selected"],
                "gates": report["gates"],
                "challenge": report["challenge"],
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_hidden_node(args: argparse.Namespace) -> int:
    if args.pilot:
        config = HiddenNodeConfig(
            train_graphs_per_family=20,
            val_graphs=10,
            test_graphs=20,
        )
    else:
        config = HiddenNodeConfig(
            train_seed_start=args.train_seed_start,
            val_seed_start=args.val_seed_start,
            test_seed_start=args.test_seed_start,
            train_graphs_per_family=args.train_graphs,
            val_graphs=args.val_graphs,
            test_graphs=args.test_graphs,
            interventions=args.interventions,
            noise=args.noise,
        )
    report = run_hidden_node(config)
    path = write_hidden_node_report(args.out, report)
    print(
        json.dumps(
            {
                "report": str(path),
                "data": report["data"],
                "selected": report["selected"],
                "gates": report["gates"],
                "standard": report["standard"],
                "challenge": report["challenge"],
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_hidden_count(args: argparse.Namespace) -> int:
    if args.pilot:
        data = HiddenNodeConfig(
            train_graphs_per_family=20,
            val_graphs=10,
            test_graphs=20,
        )
    else:
        data = HiddenNodeConfig()
    report = run_hidden_count(HiddenCountConfig(data=data))
    path = write_hidden_count_report(args.out, report)
    print(
        json.dumps(
            {
                "report": str(path),
                "data": report["data"],
                "selected": report["selected"],
                "gates": report["gates"],
                "standard": report["standard"],
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_hidden_overlap(args: argparse.Namespace) -> int:
    if args.pilot:
        config = HiddenOverlapConfig(
            train_graphs_per_family=20,
            val_graphs=10,
            test_graphs=20,
        )
    else:
        config = HiddenOverlapConfig()
    report = run_hidden_overlap(config)
    path = write_hidden_overlap_report(args.out, report)
    print(
        json.dumps(
            {
                "report": str(path),
                "data": report["data"],
                "selected": report["selected"],
                "gates": report["gates"],
                "standard": report["standard"],
                "challenge": report["challenge"],
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_hidden_factor(args: argparse.Namespace) -> int:
    if args.pilot:
        data = HiddenOverlapConfig(
            train_graphs_per_family=20,
            val_graphs=10,
            test_graphs=20,
        )
    else:
        data = HiddenOverlapConfig()
    report = run_hidden_factor(HiddenFactorConfig(data=data))
    path = write_hidden_factor_report(args.out, report)
    print(
        json.dumps(
            {
                "report": str(path),
                "data": report["data"],
                "gates": report["gates"],
                "standard": report["standard"],
                "challenge": report["challenge"],
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_hidden_residual(args: argparse.Namespace) -> int:
    if args.pilot:
        data = HiddenOverlapConfig(
            train_graphs_per_family=20,
            val_graphs=10,
            test_graphs=20,
        )
    else:
        data = HiddenOverlapConfig()
    report = run_hidden_residual(HiddenResidualConfig(data=data))
    path = write_hidden_residual_report(args.out, report)
    print(
        json.dumps(
            {
                "report": str(path),
                "data": report["data"],
                "gates": report["gates"],
                "standard": report["standard"],
                "challenge": report["challenge"],
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_hidden_learned_residual(args: argparse.Namespace) -> int:
    if args.pilot:
        data = HiddenOverlapConfig(
            train_graphs_per_family=20,
            val_graphs=10,
            test_graphs=20,
        )
    else:
        data = HiddenOverlapConfig()
    report = run_hidden_learned_residual(
        HiddenLearnedResidualConfig(data=data)
    )
    path = write_hidden_learned_residual_report(args.out, report)
    print(
        json.dumps(
            {
                "report": str(path),
                "data": report["data"],
                "gates": report["gates"],
                "standard": report["standard"],
                "challenge": report["challenge"],
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_hidden_graph(args: argparse.Namespace) -> int:
    if args.pilot:
        config = HiddenGraphConfig(
            train_graphs_per_family=20,
            val_graphs=10,
            test_graphs=20,
        )
    else:
        config = HiddenGraphConfig()
    report = run_hidden_graph(config)
    path = write_hidden_graph_report(args.out, report)
    print(
        json.dumps(
            {
                "report": str(path),
                "data": report["data"],
                "gates": report["gates"],
                "standard": report["standard"],
                "challenge": report["challenge"],
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_latent_edge(args: argparse.Namespace) -> int:
    if args.pilot:
        config = LatentEdgeConfig(
            train_seed_start=100_000,
            val_seed_start=102_000,
            test_seed_start=103_000,
        )
    else:
        config = LatentEdgeConfig(
            train_seed_start=args.train_seed_start,
            val_seed_start=args.val_seed_start,
            test_seed_start=args.test_seed_start,
            train_graphs_per_family=args.train_graphs,
            val_graphs=args.val_graphs,
            test_graphs=args.test_graphs,
            interventions=args.interventions,
            noise=args.noise,
            confounders=args.confounders,
            children_per_confounder=args.children_per_confounder,
        )
    report = run_latent_edge(config)
    path = write_latent_edge_report(args.out, report)
    print(
        json.dumps(
            {
                "report": str(path),
                "data": report["data"],
                "selected": report["selected"],
                "gates": report["gates"],
                "challenge": report["challenge"],
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_latent_confounder(args: argparse.Namespace) -> int:
    if args.pilot:
        config = LatentConfounderConfig(
            train_seed_start=100_000,
            val_seed_start=102_000,
            test_seed_start=103_000,
        )
    else:
        config = LatentConfounderConfig(
            train_seed_start=args.train_seed_start,
            val_seed_start=args.val_seed_start,
            test_seed_start=args.test_seed_start,
            train_graphs_per_family=args.train_graphs,
            val_graphs=args.val_graphs,
            test_graphs=args.test_graphs,
            interventions=args.interventions,
            noise=args.noise,
            confounders=args.confounders,
            children_per_confounder=args.children_per_confounder,
        )
    report = run_latent_confounder(config)
    path = write_latent_confounder_report(args.out, report)
    print(
        json.dumps(
            {
                "report": str(path),
                "data": report["data"],
                "selected": report["selected"],
                "gates": report["gates"],
                "challenge": report["challenge"],
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_active_learned(args: argparse.Namespace) -> int:
    if args.pilot:
        data = ActiveInterventionConfig(
            train_graphs_per_family=20,
            val_graphs=10,
            test_graphs=20,
        )
        cfg = ActiveLearnedConfig(
            data=data,
            source_sets=5,
            max_iter=100,
        )
    else:
        cfg = ActiveLearnedConfig()
    report = run_active_learned(cfg)
    path = write_active_learned_report(args.out, report)
    print(
        json.dumps(
            {
                "report": str(path),
                "gates": report["gates"],
                "negative": report["negative"],
                "results": {
                    name: {
                        "auroc": row["test"]["auroc"],
                        "ap": row["test"]["average_precision"],
                        "ece": row["test"]["ece"],
                    }
                    for name, row in report["results"].items()
                },
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_active_voi(args: argparse.Namespace) -> int:
    if args.pilot:
        data = ActiveInterventionConfig(
            train_graphs_per_family=20,
            val_graphs=10,
            test_graphs=20,
        )
        cfg = ActiveVOIConfig(
            data=data,
            states_per_graph=5,
            max_iter=100,
        )
    else:
        cfg = ActiveVOIConfig()
    report = run_active_voi(cfg)
    path = write_active_voi_report(args.out, report)
    print(
        json.dumps(
            {
                "report": str(path),
                "gates": report["gates"],
                "negative": report["negative"],
                "results": {
                    name: {
                        "auroc": row["test"]["auroc"],
                        "ap": row["test"]["average_precision"],
                        "ece": row["test"]["ece"],
                    }
                    for name, row in report["results"].items()
                },
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_active_scale(args: argparse.Namespace) -> int:
    if args.pilot:
        cfg = ActiveScaleConfig(
            train_graphs_per_family=20,
            val_graphs=10,
            test_graphs=20,
        )
    else:
        cfg = ActiveScaleConfig()
    report = run_active_scale(cfg)
    path = write_active_scale_report(args.out, report)
    print(
        json.dumps(
            {
                "report": str(path),
                "gates": report["gates"],
                "positive": report["positive"],
                "best_active": report["best_active"],
                "results": {
                    name: {
                        "auroc": row["test"]["auroc"],
                        "ap": row["test"]["average_precision"],
                        "ece": row["test"]["ece"],
                    }
                    for name, row in report["results"].items()
                },
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_active_scale_voi(args: argparse.Namespace) -> int:
    if args.pilot:
        data = ActiveScaleConfig(
            train_graphs_per_family=20,
            val_graphs=10,
            test_graphs=20,
        )
        cfg = ActiveScaleVOIConfig(
            data=data,
            states_per_graph=5,
            max_iter=100,
        )
    else:
        cfg = ActiveScaleVOIConfig()
    report = run_active_scale_voi(cfg)
    path = write_active_scale_voi_report(args.out, report)
    print(
        json.dumps(
            {
                "report": str(path),
                "gates": report["gates"],
                "negative": report["negative"],
                "results": {
                    name: {
                        "auroc": row["test"]["auroc"],
                        "ap": row["test"]["average_precision"],
                        "ece": row["test"]["ece"],
                    }
                    for name, row in report["results"].items()
                },
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_active_intervention(args: argparse.Namespace) -> int:
    if args.pilot:
        config = ActiveInterventionConfig(
            train_seed_start=80_000,
            val_seed_start=82_000,
            test_seed_start=83_000,
        )
    else:
        config = ActiveInterventionConfig(
            train_seed_start=args.train_seed_start,
            val_seed_start=args.val_seed_start,
            test_seed_start=args.test_seed_start,
            train_graphs_per_family=args.train_graphs,
            val_graphs=args.val_graphs,
            test_graphs=args.test_graphs,
            budget=args.budget,
            noise=args.noise,
        )
    report = run_active_intervention(config)
    path = write_active_intervention_report(args.out, report)
    print(
        json.dumps(
            {
                "report": str(path),
                "data": report["data"],
                "selected": report["selected"],
                "gates": report["gates"],
                "challenge": report["challenge"],
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_edge_recovery(args: argparse.Namespace) -> int:
    if args.pilot:
        config = EdgeRecoveryConfig(
            train_seed_start=70_000,
            val_seed_start=72_000,
            test_seed_start=73_000,
        )
    else:
        config = EdgeRecoveryConfig(
            train_seed_start=args.train_seed_start,
            val_seed_start=args.val_seed_start,
            test_seed_start=args.test_seed_start,
            train_graphs_per_family=args.train_graphs,
            val_graphs=args.val_graphs,
            test_graphs=args.test_graphs,
            interventions=args.interventions,
            noise=args.noise,
        )
    report = run_edge_recovery(config)
    path = write_edge_recovery_report(args.out, report)
    print(
        json.dumps(
            {
                "report": str(path),
                "data": report["data"],
                "selected": report["selected"],
                "gates": report["gates"],
                "challenge": report["challenge"],
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_root_cause(args: argparse.Namespace) -> int:
    if args.pilot:
        config = RootCauseConfig(
            train_seed_start=90_000,
            val_seed_start=92_000,
            test_seed_start=94_000,
        )
    else:
        config = RootCauseConfig(
            train_seed_start=args.train_seed_start,
            val_seed_start=args.val_seed_start,
            test_seed_start=args.test_seed_start,
            train_episodes_per_family=args.train_episodes,
            val_episodes=args.val_episodes,
            test_episodes=args.test_episodes,
            noise=args.noise,
        )
    report = run_root_cause(config)
    path = write_root_cause_report(args.out, report)
    print(
        json.dumps(
            {
                "report": str(path),
                "data": report["data"],
                "selected": report["selected"],
                "gates": report["gates"],
                "challenge": report["challenge"],
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_benchmark_v02(args: argparse.Namespace) -> int:
    if args.expected and args.skip_planning:
        print(
            "error: --expected requires the planning block; remove "
            "--skip-planning",
            file=sys.stderr,
        )
        return 2
    config = FactoryV02Config()
    report = run_factory_v02(
        args.out,
        config,
        include_planning=not args.skip_planning,
        include_diagnostics=not args.skip_diagnostics,
    )
    path = write_factory_v02_report(args.out, report)
    payload: dict[str, object] = {
        "report": str(path),
        "core_episodes": report["blocks"]["core"]["episodes"],
        "core_hash": report["blocks"]["core"]["config_hash"],
    }
    if args.expected:
        summary = build_expected_summary(report)
        expected_path = write_expected_summary(args.expected, summary)
        payload["expected"] = str(expected_path)
    if args.check_expected:
        try:
            expected = json.loads(
                Path(args.check_expected).read_text(encoding="utf-8")
            )
        except (OSError, json.JSONDecodeError) as exc:
            print(
                f"error: could not read expected summary "
                f"{args.check_expected}: {exc}",
                file=sys.stderr,
            )
            return 2
        actual = build_expected_summary(report)
        sections = None
        if args.skip_planning:
            sections = tuple(key for key in actual if key != "planning")
        mismatches = compare_expected_summary(
            expected,
            actual,
            sections=sections,
        )
        payload["check"] = {
            "ok": not mismatches,
            "mismatches": mismatches[:50],
            "mismatch_count": len(mismatches),
        }
        print(json.dumps(payload, indent=2, sort_keys=True))
        return 0 if not mismatches else 1
    print(json.dumps(payload, indent=2, sort_keys=True))
    return 0


def cmd_wizard(args: argparse.Namespace) -> int:
    return run_wizard(dry_run=args.dry_run)


def cmd_crew_decentralized_ctde(args: argparse.Namespace) -> int:
    config, replan = _decentralized_task()
    seeds = tuple(int(value) for value in args.seeds.split(","))
    q_seeds = tuple(int(value) for value in args.q_seeds.split(","))
    results = run_decentralized_ctde(
        config,
        replan,
        seeds=seeds,
        q_seeds=q_seeds,
        train_episodes=args.train_episodes,
        train_seed_start=args.train_seed_start,
        warmup_episodes=args.warmup_episodes,
    )
    report = write_decentralized_ctde_report(
        args.out,
        results,
        config={
            "width": config.width,
            "height": config.height,
            "radius": 16,
            "seeds": list(seeds),
            "q_seeds": list(q_seeds),
            "train_episodes": args.train_episodes,
            "train_seed_start": args.train_seed_start,
            "warmup_episodes": args.warmup_episodes,
            "success_score": replan.success_score,
        },
    )
    print(
        json.dumps(
            {"report": str(report), "results": results},
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_planning_triage(args: argparse.Namespace) -> int:
    config = TriagePlanningConfig(
        population=args.population,
        elites=args.elites,
        iterations=args.iterations,
        random_samples=args.random_samples,
        model_sequences=args.model_sequences,
        model_seeds=args.model_seeds,
    )
    seeds = tuple(int(value) for value in args.seeds.split(","))
    report = run_triage_planning(
        config,
        seeds=seeds,
        model_seed_start=args.model_seed_start,
    )
    out = Path(args.out)
    write_triage_planning_report(report, out)
    print(
        json.dumps(
            {
                "task": report["task"],
                "out": str(out),
                "model_mse": report["model_mse"],
                "results": {
                    name: {
                        "mean_score": row["mean_score"],
                        "success_rate": row["success_rate"],
                        "mean_seconds": row["mean_seconds"],
                    }
                    for name, row in report["results"].items()
                },
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_planning_nonlinear(args: argparse.Namespace) -> int:
    if args.pilot:
        config = NonlinearPlanningConfig(
            train_seed_start=52_000,
            eval_seed_start=53_000,
            planning_seeds=(49_000, 49_001, 49_002, 49_003, 49_004),
        )
    else:
        config = NonlinearPlanningConfig()
    report = run_nonlinear_planning(config)
    path = write_nonlinear_planning_report(args.out, report)
    print(
        json.dumps(
            {
                "report": str(path),
                "model": report["model"],
                "comparison": report["comparison"],
                "gates": report["gates"],
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_planning_transition(args: argparse.Namespace) -> int:
    config = TransitionPlanningConfig(
        population=args.population,
        elites=args.elites,
        iterations=args.iterations,
        random_samples=args.random_samples,
        train_seeds=args.train_seeds,
        eval_seeds=args.eval_seeds,
        ridge=args.ridge,
        max_sequences=args.max_sequences,
        train_seed_start=args.train_seed_start,
        eval_seed_start=args.eval_seed_start,
        planning_seeds=tuple(
            int(value) for value in args.seeds.split(",")
        ),
    )
    report = run_transition_planning(config)
    out = Path(args.out)
    write_transition_planning_report(out, report)
    print(
        json.dumps(
            {
                "task": report["task"],
                "out": str(out),
                "model": report["model"],
                "results": {
                    name: {
                        "mean_score": row["mean_score"],
                        "success_rate": row["success_rate"],
                        "mean_seconds": row["mean_seconds"],
                    }
                    for name, row in report["results"].items()
                },
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_planning_transition_ensemble(args: argparse.Namespace) -> int:
    config = TransitionEnsembleConfig(
        population=args.population,
        elites=args.elites,
        iterations=args.iterations,
        random_samples=args.random_samples,
        train_seeds=args.train_seeds,
        eval_seeds=args.eval_seeds,
        ridge=args.ridge,
        max_sequences=args.max_sequences,
        train_seed_start=args.train_seed_start,
        eval_seed_start=args.eval_seed_start,
        planning_seeds=tuple(
            int(value) for value in args.seeds.split(",")
        ),
        members=args.members,
        beta=args.beta,
        ensemble_seed=args.ensemble_seed,
    )
    report = run_transition_ensemble(config)
    out = Path(args.out)
    write_transition_ensemble_report(out, report)
    print(
        json.dumps(
            {
                "task": report["task"],
                "out": str(out),
                "model": report["model"],
                "results": {
                    name: {
                        "mean_score": row["mean_score"],
                        "success_rate": row["success_rate"],
                        "mean_seconds": row["mean_seconds"],
                    }
                    for name, row in report["results"].items()
                },
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_planning_transition_two_step(args: argparse.Namespace) -> int:
    config = TransitionPlanningConfig(
        population=args.population,
        elites=args.elites,
        iterations=args.iterations,
        random_samples=args.random_samples,
        train_seeds=args.train_seeds,
        eval_seeds=args.eval_seeds,
        ridge=args.ridge,
        max_sequences=args.max_sequences,
        train_seed_start=args.train_seed_start,
        eval_seed_start=args.eval_seed_start,
        planning_seeds=tuple(
            int(value) for value in args.seeds.split(",")
        ),
    )
    report = run_transition_two_step(config)
    out = Path(args.out)
    write_transition_two_step_report(out, report)
    print(
        json.dumps(
            {
                "task": report["task"],
                "out": str(out),
                "model": report["model"],
                "results": {
                    name: {
                        "mean_score": row["mean_score"],
                        "success_rate": row["success_rate"],
                        "mean_seconds": row["mean_seconds"],
                    }
                    for name, row in report["results"].items()
                },
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_assembly_control(args: argparse.Namespace) -> int:
    config = FactoryConfig(
        width=16,
        height=8,
        ticks_per_episode=500,
        decision_interval=10,
        entity_budget=32,
        rock_density=0.0,
        ore_patches=1,
        starter_line=False,
    )
    assembly = AssemblyControlConfig(
        episode_ticks=500,
        decision_interval=10,
        success_score=args.success_score,
    )
    results = run_assembly_control(
        config,
        assembly,
        episodes=args.episodes,
        q_episodes=args.q_episodes,
    )
    report = write_assembly_control_report(
        args.out,
        results,
        config={
            "success_score": args.success_score,
            "seeds": [0, 1, 2, 3, 4],
        },
    )
    print(json.dumps({"report": str(report), "results": results}, indent=2, sort_keys=True))
    return 0


def cmd_assembly_planning(args: argparse.Namespace) -> int:
    config = FactoryConfig(
        width=16,
        height=8,
        ticks_per_episode=500,
        decision_interval=10,
        entity_budget=32,
        rock_density=0.0,
        ore_patches=1,
        starter_line=False,
    )
    planning = AssemblyPlanningConfig(
        blocks=args.blocks,
        block_ticks=args.block_ticks,
        population=args.population,
        elites=args.elites,
        iterations=args.iterations,
        random_plans=args.random_plans,
        success_score=args.success_score,
    )
    results = run_assembly_planning(config, planning)
    report = write_assembly_planning_report(
        args.out,
        results,
        config={
            "blocks": planning.blocks,
            "block_ticks": planning.block_ticks,
            "population": planning.population,
            "elites": planning.elites,
            "iterations": planning.iterations,
            "random_plans": planning.random_plans,
            "success_score": planning.success_score,
        },
    )
    print(json.dumps({"report": str(report), "results": results}, indent=2, sort_keys=True))
    return 0


def cmd_assembly_bom(args: argparse.Namespace) -> int:
    config = FactoryConfig(
        width=16,
        height=8,
        ticks_per_episode=500,
        decision_interval=10,
        entity_budget=32,
        rock_density=0.0,
        ore_patches=1,
        starter_line=False,
    )
    task = AssemblyBOMConfig(
        episodes=args.episodes,
        warmup_steps=args.warmup_steps,
        horizon_steps=args.horizon_steps,
        train_fraction=args.train_fraction,
        val_fraction=args.val_fraction,
        success_score=args.success_score,
        random_action_prob=args.random_action_prob,
    )
    report = run_assembly_bom(config, task)
    path = write_assembly_bom_report(args.out, report)
    print(json.dumps({"report": str(path), "gates": report["gates"]}, indent=2))
    return 0


def cmd_assembly_intervention(args: argparse.Namespace) -> int:
    config = FactoryConfig(
        width=16,
        height=8,
        ticks_per_episode=500,
        decision_interval=10,
        entity_budget=32,
        rock_density=0.0,
        ore_patches=1,
        starter_line=False,
    )
    task = AssemblyInterventionConfig(
        episodes=args.episodes,
        sample_steps=tuple(
            int(value) for value in args.sample_steps.split(",")
        ),
        warmup_steps=args.warmup_steps,
        random_action_prob=args.random_action_prob,
        success_score=args.success_score,
    )
    report = run_assembly_intervention(config, task)
    path = write_assembly_intervention_report(args.out, report)
    print(json.dumps({"report": str(path), "gates": report["gates"]}, indent=2))
    return 0


def cmd_contract_board(args: argparse.Namespace) -> int:
    config = FactoryConfig(
        width=16,
        height=8,
        ticks_per_episode=500,
        decision_interval=10,
        entity_budget=32,
        rock_density=0.0,
        ore_patches=1,
        starter_line=True,
        emit_events=True,
    )
    board = ContractBoardConfig(recipe=RecipeConfig(enabled=True))
    env = ContractBoardEnv(config, board)
    seeds = tuple(int(value) for value in args.seeds.split(","))
    results = run_contract_board(env, seeds=seeds)
    report = write_board_report(
        args.out,
        results,
        config={
            "boards": [
                [list(contract) for contract in variant]
                for variant in board.boards
            ],
            "seeds": list(seeds),
        },
    )
    print(
        json.dumps(
            {"report": str(report), "results": results},
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_recipe_choice(args: argparse.Namespace) -> int:
    config = FactoryConfig(
        width=16,
        height=8,
        ticks_per_episode=500,
        decision_interval=10,
        entity_budget=32,
        rock_density=0.0,
        ore_patches=1,
        starter_line=True,
        emit_events=True,
    )
    recipe = RecipeConfig(
        enabled=True,
        fast_ticks=args.fast_ticks,
        fast_cost=args.fast_cost,
        slow_ticks=args.slow_ticks,
        slow_cost=args.slow_cost,
        byproduct_enabled=args.byproduct,
        byproduct_capacity=args.byproduct_capacity,
    )
    power = (
        PowerConfig(
            enabled=True,
            generator_count=1,
            generator_capacity=args.power_capacity,
            generator_radius=args.power_radius,
        )
        if args.power_capacity > 0
        else PowerConfig()
    )
    recipe_env = RecipeEnvConfig(
        episode_ticks=500,
        decision_interval=10,
        scenario="gear",
        success_score=args.success_score,
        recipe=recipe,
        power=power,
    )
    seeds = tuple(int(value) for value in args.seeds.split(","))
    results = run_recipe_choice(config, recipe_env, seeds=seeds)
    report = write_recipe_report(
        args.out,
        results,
        config={
            "fast_ticks": recipe.fast_ticks,
            "fast_cost": recipe.fast_cost,
            "slow_ticks": recipe.slow_ticks,
            "slow_cost": recipe.slow_cost,
            "byproduct_enabled": recipe.byproduct_enabled,
            "byproduct_capacity": recipe.byproduct_capacity,
            "success_score": recipe_env.success_score,
            "power_capacity": args.power_capacity,
            "power_radius": args.power_radius,
            "seeds": list(seeds),
        },
    )
    print(
        json.dumps(
            {"report": str(report), "results": results},
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_crew_triage(args: argparse.Namespace) -> int:
    config = FactoryConfig(
        width=32,
        height=16,
        ticks_per_episode=500,
        decision_interval=10,
        entity_budget=32,
        rock_density=0.0,
        ore_patches=1,
        starter_line=True,
        emit_events=True,
    )
    replan = CrewReplanConfig(
        episode_ticks=500,
        decision_interval=10,
        loop_failure_tick=90,
        small_failure_tick=110,
        large_failure_tick=130,
        recall_tick=100,
        job_failure_tick=100,
        replan_jobs=2,
        role_mode="three_positive",
        replan_mode="all_positive",
        success_score=300,
        randomize_crew_b=True,
        crew_b_min_distance=8,
        scenario="random_gear",
        power=PowerConfig(
            enabled=True,
            topology="wired",
            generator_count=1,
            generator_capacity=24,
            generator_radius=8,
            wire_redundancy=2,
        ),
    )
    seeds = tuple(int(value) for value in args.seeds.split(","))
    results = run_crew_multi_orphan(config, replan, seeds=seeds)
    report = write_crew_multi_orphan_report(
        args.out,
        results,
        config={
            "width": config.width,
            "height": config.height,
            "failure_tick": replan.job_failure_tick,
            "recall_tick": replan.recall_tick,
            "replan_jobs": replan.replan_jobs,
            "role_mode": replan.role_mode,
            "replan_mode": replan.replan_mode,
            "success_score": replan.success_score,
            "seeds": list(seeds),
        },
        title="Three-bridge survivor triage",
    )
    print(
        json.dumps(
            {"report": str(report), "results": results},
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_crew_costs(args: argparse.Namespace) -> int:
    config = FactoryConfig(
        width=32,
        height=16,
        ticks_per_episode=500,
        decision_interval=10,
        entity_budget=32,
        rock_density=0.0,
        ore_patches=1,
        starter_line=True,
        emit_events=True,
    )
    replan = CrewReplanConfig(
        episode_ticks=500,
        decision_interval=10,
        loop_failure_tick=90,
        small_failure_tick=110,
        large_failure_tick=130,
        recall_tick=100,
        job_failure_tick=100,
        replan_jobs=2,
        role_mode="three_positive",
        replan_mode="all_positive",
        success_score=300,
        randomize_crew_b=True,
        crew_b_min_distance=8,
        role_repair_ticks=(20, 40, 100),
        scenario="random_gear",
        power=PowerConfig(
            enabled=True,
            topology="wired",
            generator_count=1,
            generator_capacity=24,
            generator_radius=8,
            wire_redundancy=2,
        ),
    )
    seeds = tuple(int(value) for value in args.seeds.split(","))
    results = run_crew_multi_orphan(config, replan, seeds=seeds)
    report = write_crew_multi_orphan_report(
        args.out,
        results,
        config={
            "width": config.width,
            "height": config.height,
            "failure_tick": replan.job_failure_tick,
            "recall_tick": replan.recall_tick,
            "replan_jobs": replan.replan_jobs,
            "role_mode": replan.role_mode,
            "replan_mode": replan.replan_mode,
            "role_repair_ticks": list(replan.role_repair_ticks or ()),
            "success_score": replan.success_score,
            "seeds": list(seeds),
        },
        title="Asymmetric repair-cost triage",
    )
    print(
        json.dumps(
            {"report": str(report), "results": results},
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_crew_topology(args: argparse.Namespace) -> int:
    config = FactoryConfig(
        width=48,
        height=24,
        ticks_per_episode=500,
        decision_interval=10,
        entity_budget=64,
        rock_density=0.0,
        ore_patches=1,
        starter_line=True,
        emit_events=True,
    )
    scenario = (
        "random_topology" if args.layout == "random" else "spread_gear"
    )
    replan = CrewReplanConfig(
        episode_ticks=500,
        decision_interval=10,
        loop_failure_tick=90,
        small_failure_tick=110,
        large_failure_tick=130,
        recall_tick=100,
        job_failure_tick=100,
        replan_jobs=2,
        role_mode="three_positive",
        replan_mode="all_positive",
        success_score=300,
        randomize_crew_b=True,
        crew_b_min_distance=8,
        scenario=scenario,
        power=PowerConfig(
            enabled=True,
            topology="wired",
            generator_count=1,
            generator_capacity=24,
            generator_radius=8,
            wire_redundancy=2,
        ),
    )
    seeds = tuple(int(value) for value in args.seeds.split(","))
    results = run_crew_multi_orphan(config, replan, seeds=seeds)
    report = write_crew_multi_orphan_report(
        args.out,
        results,
        config={
            "width": config.width,
            "height": config.height,
            "scenario": scenario,
            "failure_tick": replan.job_failure_tick,
            "recall_tick": replan.recall_tick,
            "replan_jobs": replan.replan_jobs,
            "role_mode": replan.role_mode,
            "replan_mode": replan.replan_mode,
            "success_score": replan.success_score,
            "seeds": list(seeds),
        },
        title=(
            "Random-topology triage"
            if args.layout == "random"
            else "Spread-topology triage"
        ),
    )
    print(
        json.dumps(
            {"report": str(report), "results": results},
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_crew_multi_orphan(args: argparse.Namespace) -> int:
    config = FactoryConfig(
        width=32,
        height=16,
        ticks_per_episode=500,
        decision_interval=10,
        entity_budget=32,
        rock_density=0.0,
        ore_patches=1,
        starter_line=True,
        emit_events=True,
    )
    replan = CrewReplanConfig(
        episode_ticks=500,
        decision_interval=10,
        loop_failure_tick=90,
        small_failure_tick=110,
        large_failure_tick=130,
        recall_tick=80,
        job_failure_tick=80,
        replan_jobs=2,
        success_score=400,
        randomize_crew_b=True,
        crew_b_min_distance=8,
        scenario="random_gear",
        power=PowerConfig(
            enabled=True,
            topology="wired",
            generator_count=1,
            generator_capacity=24,
            generator_radius=8,
            wire_redundancy=2,
        ),
    )
    seeds = tuple(int(value) for value in args.seeds.split(","))
    results = run_crew_multi_orphan(config, replan, seeds=seeds)
    report = write_crew_multi_orphan_report(
        args.out,
        results,
        config={
            "width": config.width,
            "height": config.height,
            "failure_tick": replan.job_failure_tick,
            "recall_tick": replan.recall_tick,
            "replan_jobs": replan.replan_jobs,
            "success_score": replan.success_score,
            "seeds": list(seeds),
        },
    )
    print(
        json.dumps(
            {"report": str(report), "results": results},
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_crew_three_replan(args: argparse.Namespace) -> int:
    config = FactoryConfig(
        width=32,
        height=16,
        ticks_per_episode=500,
        decision_interval=10,
        entity_budget=32,
        rock_density=0.0,
        ore_patches=1,
        starter_line=True,
        emit_events=True,
    )
    replan = ThreeCrewReplanConfig(
        episode_ticks=500,
        decision_interval=10,
        loop_failure_tick=100,
        small_failure_tick=130,
        large_failure_tick=160,
        recall_tick=100,
        randomize_crew_b=True,
        crew_b_min_distance=8,
        scenario="random_gear",
        success_score=400,
        power=PowerConfig(
            enabled=True,
            topology="wired",
            generator_count=1,
            generator_capacity=24,
            generator_radius=8,
            wire_redundancy=2,
        ),
    )
    seeds = tuple(int(value) for value in args.seeds.split(","))
    results = run_three_crew_replan(config, replan, seeds=seeds)
    report = write_three_crew_replan_report(
        args.out,
        results,
        config={
            "width": config.width,
            "height": config.height,
            "scenario": replan.scenario,
            "recall_tick": replan.recall_tick,
            "success_score": replan.success_score,
            "seeds": list(seeds),
        },
    )
    print(
        json.dumps(
            {"report": str(report), "results": results},
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_crew_three(args: argparse.Namespace) -> int:
    config = FactoryConfig(
        width=32,
        height=16,
        ticks_per_episode=500,
        decision_interval=10,
        entity_budget=32,
        rock_density=0.0,
        ore_patches=1,
        starter_line=True,
        emit_events=True,
    )
    multi = MultiCrewConfig(
        episode_ticks=500,
        decision_interval=10,
        loop_failure_tick=100,
        small_failure_tick=130,
        large_failure_tick=160,
        randomize_crew_b=True,
        crew_b_min_distance=8,
        scenario="random_gear",
        success_score=400,
        power=PowerConfig(
            enabled=True,
            topology="wired",
            generator_count=1,
            generator_capacity=24,
            generator_radius=8,
            wire_redundancy=2,
        ),
    )
    seeds = tuple(int(value) for value in args.seeds.split(","))
    results = run_three_crew(config, multi, seeds=seeds)
    report = write_three_crew_report(
        args.out,
        results,
        config={
            "width": config.width,
            "height": config.height,
            "scenario": multi.scenario,
            "success_score": multi.success_score,
            "seeds": list(seeds),
        },
    )
    print(
        json.dumps(
            {"report": str(report), "results": results},
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_crew_replacement(args: argparse.Namespace) -> int:
    config = FactoryConfig(
        width=32,
        height=16,
        ticks_per_episode=500,
        decision_interval=10,
        entity_budget=32,
        rock_density=0.0,
        ore_patches=1,
        starter_line=True,
        emit_events=True,
    )
    replan = CrewReplanConfig(
        episode_ticks=500,
        decision_interval=10,
        loop_failure_tick=90,
        small_failure_tick=110,
        large_failure_tick=130,
        recall_tick=100,
        job_failure_tick=100,
        replan_jobs=1,
        role_mode="three_positive",
        replan_mode="all_positive",
        replacement=True,
        success_score=300,
        randomize_crew_b=True,
        crew_b_min_distance=8,
        scenario="random_gear",
        power=PowerConfig(
            enabled=True,
            topology="wired",
            generator_count=1,
            generator_capacity=24,
            generator_radius=8,
            wire_redundancy=2,
        ),
    )
    seeds = tuple(int(value) for value in args.seeds.split(","))
    results = run_crew_replacement(config, replan, seeds=seeds)
    report = write_crew_replacement_report(
        args.out,
        results,
        config={
            "width": config.width,
            "height": config.height,
            "failure_tick": replan.job_failure_tick,
            "recall_tick": replan.recall_tick,
            "success_score": replan.success_score,
            "seeds": list(seeds),
        },
    )
    print(
        json.dumps(
            {"report": str(report), "results": results},
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_crew_budget(args: argparse.Namespace) -> int:
    config = FactoryConfig(
        width=48,
        height=24,
        ticks_per_episode=500,
        decision_interval=10,
        entity_budget=48,
        rock_density=0.0,
        ore_patches=1,
        starter_line=True,
        emit_events=True,
    )
    replan = CrewReplanConfig(
        episode_ticks=500,
        decision_interval=10,
        loop_failure_tick=90,
        small_failure_tick=110,
        large_failure_tick=130,
        recall_tick=100,
        success_score=600,
        randomize_crew_b=True,
        crew_b_min_distance=8,
        scenario="spread_gear",
        power=PowerConfig(
            enabled=True,
            topology="wired",
            generator_count=1,
            generator_capacity=48,
            generator_radius=8,
            wire_redundancy=2,
        ),
    )
    seeds = tuple(int(value) for value in args.seeds.split(","))
    results = run_crew_budget(
        config,
        replan,
        seeds=seeds,
        radius=args.radius,
    )
    report = write_crew_budget_report(
        args.out,
        results,
        config={
            "width": config.width,
            "height": config.height,
            "scenario": replan.scenario,
            "radius": args.radius,
            "seeds": list(seeds),
            "success_score": replan.success_score,
        },
    )
    print(
        json.dumps(
            {"report": str(report), "results": results},
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_crew_private(args: argparse.Namespace) -> int:
    config = FactoryConfig(
        width=48,
        height=24,
        ticks_per_episode=500,
        decision_interval=10,
        entity_budget=48,
        rock_density=0.0,
        ore_patches=1,
        starter_line=True,
        emit_events=True,
    )
    replan = CrewReplanConfig(
        episode_ticks=500,
        decision_interval=10,
        loop_failure_tick=90,
        small_failure_tick=110,
        large_failure_tick=130,
        recall_tick=100,
        success_score=600,
        randomize_crew_b=True,
        crew_b_min_distance=8,
        scenario="spread_gear",
        power=PowerConfig(
            enabled=True,
            topology="wired",
            generator_count=1,
            generator_capacity=48,
            generator_radius=8,
            wire_redundancy=2,
        ),
    )
    seeds = tuple(int(value) for value in args.seeds.split(","))
    results = run_crew_private(
        config,
        replan,
        seeds=seeds,
        radius=args.radius,
        report_age=args.report_age,
    )
    report = write_crew_private_report(
        args.out,
        results,
        config={
            "width": config.width,
            "height": config.height,
            "scenario": replan.scenario,
            "radius": args.radius,
            "report_age": args.report_age,
            "seeds": list(seeds),
            "success_score": replan.success_score,
        },
    )
    print(
        json.dumps(
            {"report": str(report), "results": results},
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def _decentralized_task() -> tuple[FactoryConfig, CrewReplanConfig]:
    config = FactoryConfig(
        width=48,
        height=24,
        ticks_per_episode=500,
        decision_interval=10,
        entity_budget=48,
        rock_density=0.0,
        ore_patches=1,
        starter_line=True,
        emit_events=True,
    )
    replan = CrewReplanConfig(
        episode_ticks=500,
        decision_interval=10,
        loop_failure_tick=90,
        small_failure_tick=110,
        large_failure_tick=130,
        recall_tick=100,
        success_score=600,
        randomize_crew_b=True,
        crew_b_min_distance=8,
        scenario="spread_gear",
        power=PowerConfig(
            enabled=True,
            topology="wired",
            generator_count=1,
            generator_capacity=48,
            generator_radius=8,
            wire_redundancy=2,
        ),
    )
    return config, replan


def cmd_crew_decentralized(args: argparse.Namespace) -> int:
    config, replan = _decentralized_task()
    seeds = tuple(int(value) for value in args.seeds.split(","))
    q_seeds = tuple(int(value) for value in args.q_seeds.split(","))
    results = run_decentralized(
        config,
        replan,
        seeds=seeds,
        q_seeds=q_seeds,
        train_episodes=args.train_episodes,
    )
    report = write_decentralized_report(
        args.out,
        results,
        config={
            "width": config.width,
            "height": config.height,
            "radius": 16,
            "seeds": list(seeds),
            "success_score": replan.success_score,
        },
    )
    print(
        json.dumps(
            {"report": str(report), "results": results},
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_crew_decentralized_compact(args: argparse.Namespace) -> int:
    config, replan = _decentralized_task()
    seeds = tuple(int(value) for value in args.seeds.split(","))
    q_seeds = tuple(int(value) for value in args.q_seeds.split(","))
    results = run_decentralized_compact(
        config,
        replan,
        seeds=seeds,
        q_seeds=q_seeds,
        train_episodes=args.train_episodes,
        train_seed_start=args.train_seed_start,
    )
    report = write_decentralized_compact_report(
        args.out,
        results,
        config={
            "width": config.width,
            "height": config.height,
            "radius": 16,
            "seeds": list(seeds),
            "q_seeds": list(q_seeds),
            "train_episodes": args.train_episodes,
            "train_seed_start": args.train_seed_start,
            "success_score": replan.success_score,
        },
    )
    print(
        json.dumps(
            {"report": str(report), "results": results},
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_crew_visibility(args: argparse.Namespace) -> int:
    config = FactoryConfig(
        width=48,
        height=24,
        ticks_per_episode=500,
        decision_interval=10,
        entity_budget=48,
        rock_density=0.0,
        ore_patches=1,
        starter_line=True,
        emit_events=True,
    )
    replan = CrewReplanConfig(
        episode_ticks=500,
        decision_interval=10,
        loop_failure_tick=90,
        small_failure_tick=110,
        large_failure_tick=130,
        recall_tick=100,
        success_score=600,
        randomize_crew_b=True,
        crew_b_min_distance=8,
        scenario="spread_gear",
        power=PowerConfig(
            enabled=True,
            topology="wired",
            generator_count=1,
            generator_capacity=48,
            generator_radius=8,
            wire_redundancy=2,
        ),
    )
    seeds = tuple(int(value) for value in args.seeds.split(","))
    ages = tuple(int(value) for value in args.ages.split(","))
    results = run_crew_visibility(
        config,
        replan,
        seeds=seeds,
        radius=args.radius,
        ages=ages,
    )
    report = write_crew_visibility_report(
        args.out,
        results,
        config={
            "width": config.width,
            "height": config.height,
            "scenario": replan.scenario,
            "radius": args.radius,
            "ages": list(ages),
            "seeds": list(seeds),
            "success_score": replan.success_score,
        },
    )
    print(
        json.dumps(
            {"report": str(report), "results": results},
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_crew_layout_ensemble(args: argparse.Namespace) -> int:
    config = FactoryConfig(
        width=32,
        height=16,
        ticks_per_episode=500,
        decision_interval=10,
        entity_budget=32,
        rock_density=0.0,
        ore_patches=1,
        starter_line=True,
        emit_events=True,
    )
    multi = MultiCrewConfig(
        episode_ticks=500,
        decision_interval=10,
        loop_failure_tick=90,
        small_failure_tick=110,
        large_failure_tick=130,
        randomize_crew_b=True,
        crew_b_min_distance=8,
        scenario="random_gear",
        success_score=400,
        power=PowerConfig(
            enabled=True,
            topology="wired",
            generator_count=1,
            generator_capacity=24,
            generator_radius=8,
            wire_redundancy=2,
        ),
    )
    seeds = tuple(int(value) for value in args.seeds.split(","))
    q_seeds = tuple(int(value) for value in args.q_seeds.split(","))
    results = run_crew_layout_ensemble(
        config,
        multi,
        seeds=seeds,
        q_seeds=q_seeds,
        episodes=args.episodes,
        train_seed_start=args.train_seed_start,
    )
    report = write_crew_layout_ensemble_report(
        args.out,
        results,
        config={
            "width": config.width,
            "height": config.height,
            "scenario": multi.scenario,
            "seeds": list(seeds),
            "q_seeds": list(q_seeds),
            "episodes": args.episodes,
            "train_seed_start": args.train_seed_start,
            "success_score": multi.success_score,
        },
    )
    print(
        json.dumps(
            {"report": str(report), "results": results},
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_crew_layout_q(args: argparse.Namespace) -> int:
    config = FactoryConfig(
        width=32,
        height=16,
        ticks_per_episode=500,
        decision_interval=10,
        entity_budget=32,
        rock_density=0.0,
        ore_patches=1,
        starter_line=True,
        emit_events=True,
    )
    multi = MultiCrewConfig(
        episode_ticks=500,
        decision_interval=10,
        loop_failure_tick=90,
        small_failure_tick=110,
        large_failure_tick=130,
        randomize_crew_b=True,
        crew_b_min_distance=8,
        scenario="random_gear",
        success_score=400,
        power=PowerConfig(
            enabled=True,
            topology="wired",
            generator_count=1,
            generator_capacity=24,
            generator_radius=8,
            wire_redundancy=2,
        ),
    )
    seeds = tuple(int(value) for value in args.seeds.split(","))
    q_seeds = tuple(int(value) for value in args.q_seeds.split(","))
    results = run_crew_layout_q(
        config,
        multi,
        seeds=seeds,
        q_seeds=q_seeds,
        compact_episodes=args.compact_episodes,
        tabular_episodes=args.tabular_episodes,
        train_seed_start=args.train_seed_start,
    )
    report = write_crew_layout_q_report(
        args.out,
        results,
        config={
            "width": config.width,
            "height": config.height,
            "scenario": multi.scenario,
            "seeds": list(seeds),
            "q_seeds": list(q_seeds),
            "compact_episodes": args.compact_episodes,
            "tabular_episodes": args.tabular_episodes,
            "train_seed_start": args.train_seed_start,
            "success_score": multi.success_score,
        },
    )
    print(
        json.dumps(
            {"report": str(report), "results": results},
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_crew_layouts(args: argparse.Namespace) -> int:
    config = FactoryConfig(
        width=32,
        height=16,
        ticks_per_episode=500,
        decision_interval=10,
        entity_budget=32,
        rock_density=0.0,
        ore_patches=1,
        starter_line=True,
        emit_events=True,
    )
    multi = MultiCrewConfig(
        episode_ticks=500,
        decision_interval=10,
        loop_failure_tick=args.loop_failure,
        small_failure_tick=args.small_failure,
        large_failure_tick=args.large_failure,
        randomize_crew_b=True,
        crew_b_min_distance=8,
        scenario="random_gear",
        success_score=args.success_score,
        power=PowerConfig(
            enabled=True,
            topology="wired",
            generator_count=1,
            generator_capacity=24,
            generator_radius=8,
            wire_redundancy=2,
        ),
    )
    seeds = tuple(int(value) for value in args.seeds.split(","))
    results = run_multi_crew(
        config,
        multi,
        episodes=1,
        train_episodes=args.train_episodes,
        seeds=seeds,
        train_seed_start=args.train_seed_start,
    )
    report = write_multi_crew_report(
        args.out,
        results,
        config={
            "width": config.width,
            "height": config.height,
            "scenario": multi.scenario,
            "randomize_crew_b": multi.randomize_crew_b,
            "crew_b_min_distance": multi.crew_b_min_distance,
            "generator_capacity": 24,
            "warning_tick": multi.warning_tick,
            "loop_failure_tick": multi.loop_failure_tick,
            "small_failure_tick": multi.small_failure_tick,
            "large_failure_tick": multi.large_failure_tick,
            "success_score": multi.success_score,
            "seeds": list(seeds),
            "train_episodes": args.train_episodes,
            "train_seed_start": args.train_seed_start,
        },
    )
    print(
        json.dumps(
            {"report": str(report), "results": results},
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_crew_robustness(args: argparse.Namespace) -> int:
    config = FactoryConfig(
        width=16,
        height=8,
        ticks_per_episode=500,
        decision_interval=10,
        entity_budget=32,
        rock_density=0.0,
        ore_patches=1,
        starter_line=True,
        emit_events=True,
    )
    multi = MultiCrewConfig(
        episode_ticks=500,
        decision_interval=10,
        loop_failure_tick=args.loop_failure,
        small_failure_tick=args.small_failure,
        large_failure_tick=args.large_failure,
        success_score=args.success_score,
    )
    seeds = tuple(int(value) for value in args.seeds.split(","))
    q_seeds = tuple(int(value) for value in args.q_seeds.split(","))
    results = run_crew_robustness(
        config,
        multi,
        seeds=seeds,
        q_seeds=q_seeds,
        train_episodes=args.train_episodes,
        train_seed_start=args.train_seed_start,
    )
    report = write_crew_robustness_report(
        args.out,
        results,
        config={
            "warning_tick": multi.warning_tick,
            "loop_failure_tick": multi.loop_failure_tick,
            "small_failure_tick": multi.small_failure_tick,
            "large_failure_tick": multi.large_failure_tick,
            "success_score": multi.success_score,
            "seeds": list(seeds),
            "q_seeds": list(q_seeds),
            "train_episodes": args.train_episodes,
            "train_seed_start": args.train_seed_start,
        },
    )
    print(
        json.dumps(
            {"report": str(report), "results": results},
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_crew_replan_layouts(args: argparse.Namespace) -> int:
    config = FactoryConfig(
        width=32,
        height=16,
        ticks_per_episode=500,
        decision_interval=10,
        entity_budget=32,
        rock_density=0.0,
        ore_patches=1,
        starter_line=True,
        emit_events=True,
    )
    replan = CrewReplanConfig(
        episode_ticks=500,
        decision_interval=10,
        loop_failure_tick=90,
        small_failure_tick=110,
        large_failure_tick=130,
        recall_tick=100,
        success_score=400,
        randomize_crew_b=True,
        crew_b_min_distance=8,
        scenario="random_gear",
        power=PowerConfig(
            enabled=True,
            topology="wired",
            generator_count=1,
            generator_capacity=24,
            generator_radius=8,
            wire_redundancy=2,
        ),
    )
    seeds = tuple(int(value) for value in args.seeds.split(","))
    q_seeds = tuple(int(value) for value in args.q_seeds.split(","))
    results = run_crew_replan(
        config,
        replan,
        train_episodes=args.train_episodes,
        seeds=seeds,
        q_seeds=q_seeds,
        train_seed_start=args.train_seed_start,
    )
    report = write_crew_replan_report(
        args.out,
        results,
        config={
            "width": config.width,
            "height": config.height,
            "scenario": replan.scenario,
            "randomize_crew_b": replan.randomize_crew_b,
            "crew_b_min_distance": replan.crew_b_min_distance,
            "generator_capacity": 24,
            "warning_tick": replan.warning_tick,
            "loop_failure_tick": replan.loop_failure_tick,
            "small_failure_tick": replan.small_failure_tick,
            "large_failure_tick": replan.large_failure_tick,
            "recall_tick": replan.recall_tick,
            "success_score": replan.success_score,
            "seeds": list(seeds),
            "q_seeds": list(q_seeds),
            "train_episodes": args.train_episodes,
            "train_seed_start": args.train_seed_start,
        },
    )
    print(
        json.dumps(
            {"report": str(report), "results": results},
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_crew_replan(args: argparse.Namespace) -> int:
    config = FactoryConfig(
        width=16,
        height=8,
        ticks_per_episode=500,
        decision_interval=10,
        entity_budget=32,
        rock_density=0.0,
        ore_patches=1,
        starter_line=True,
        emit_events=True,
    )
    replan = CrewReplanConfig(
        episode_ticks=500,
        decision_interval=10,
        loop_failure_tick=args.loop_failure,
        small_failure_tick=args.small_failure,
        large_failure_tick=args.large_failure,
        recall_tick=args.recall_tick,
        success_score=args.success_score,
    )
    seeds = tuple(int(value) for value in args.seeds.split(","))
    q_seeds = tuple(int(value) for value in args.q_seeds.split(","))
    results = run_crew_replan(
        config,
        replan,
        train_episodes=args.train_episodes,
        seeds=seeds,
        q_seeds=q_seeds,
        train_seed_start=args.train_seed_start,
    )
    report = write_crew_replan_report(
        args.out,
        results,
        config={
            "warning_tick": replan.warning_tick,
            "loop_failure_tick": replan.loop_failure_tick,
            "small_failure_tick": replan.small_failure_tick,
            "large_failure_tick": replan.large_failure_tick,
            "recall_tick": replan.recall_tick,
            "success_score": replan.success_score,
            "seeds": list(seeds),
            "q_seeds": list(q_seeds),
            "train_episodes": args.train_episodes,
            "train_seed_start": args.train_seed_start,
        },
    )
    print(
        json.dumps(
            {"report": str(report), "results": results},
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_crew_schedule(args: argparse.Namespace) -> int:
    config = FactoryConfig(
        width=16,
        height=8,
        ticks_per_episode=500,
        decision_interval=10,
        entity_budget=32,
        rock_density=0.0,
        ore_patches=1,
        starter_line=True,
        emit_events=True,
    )
    crew = CrewScheduleConfig(
        episode_ticks=500,
        decision_interval=10,
        loop_failure_tick=args.loop_failure,
        small_failure_tick=args.small_failure,
        large_failure_tick=args.large_failure,
        repair_budget=args.repair_budget,
        success_score=args.success_score,
    )
    seeds = tuple(int(value) for value in args.seeds.split(","))
    results = run_crew_schedule(
        config,
        crew,
        episodes=args.episodes,
        train_episodes=args.train_episodes,
        seeds=seeds,
        train_seed_start=args.train_seed_start,
    )
    report = write_crew_report(
        args.out,
        results,
        config={
            "warning_tick": crew.warning_tick,
            "loop_failure_tick": crew.loop_failure_tick,
            "small_failure_tick": crew.small_failure_tick,
            "large_failure_tick": crew.large_failure_tick,
            "repair_budget": crew.repair_budget,
            "repair_ticks": crew.repair_ticks,
            "success_score": crew.success_score,
            "seeds": list(seeds),
            "train_episodes": args.train_episodes,
            "train_seed_start": args.train_seed_start,
        },
    )
    print(json.dumps({"report": str(report), "results": results}, indent=2, sort_keys=True))
    return 0


def cmd_preventive_threshold(args: argparse.Namespace) -> int:
    config = FactoryConfig(
        width=16,
        height=8,
        ticks_per_episode=500,
        decision_interval=10,
        entity_budget=32,
        rock_density=0.0,
        ore_patches=1,
        starter_line=True,
        emit_events=True,
    )
    threshold = ThresholdConfig(success_score=args.success_score)
    seeds = tuple(int(value) for value in args.seeds.split(","))
    payload = run_threshold_selection(
        config,
        threshold,
        episodes=args.train_episodes,
        seeds=seeds,
        train_seed_start=args.train_seed_start,
    )
    report = write_threshold_report(args.out, payload)
    print(json.dumps({"report": str(report), "results": payload}, indent=2, sort_keys=True))
    return 0


def cmd_preventive_fault(args: argparse.Namespace) -> int:
    config = FactoryConfig(
        width=16,
        height=8,
        ticks_per_episode=500,
        decision_interval=10,
        entity_budget=32,
        rock_density=0.0,
        ore_patches=1,
        starter_line=True,
        emit_events=True,
    )
    faults = FaultConfig(
        enabled=True,
        wear_per_craft=1,
        fault_threshold=args.fault_threshold,
        repair_ticks=args.repair_ticks,
        maintenance_ticks=args.maintenance_ticks,
    )
    preventive = PreventiveFaultConfig(
        episode_ticks=500,
        decision_interval=10,
        success_score=args.success_score,
        faults=faults,
    )
    seeds = tuple(int(value) for value in args.seeds.split(","))
    results = run_preventive_fault(
        config,
        preventive,
        episodes=args.episodes,
        train_episodes=args.train_episodes,
        seeds=seeds,
        train_seed_start=args.train_seed_start,
    )
    report = write_preventive_fault_report(
        args.out,
        results,
        config={
            "fault_threshold": args.fault_threshold,
            "repair_ticks": args.repair_ticks,
            "maintenance_ticks": args.maintenance_ticks,
            "success_score": args.success_score,
            "seeds": list(seeds),
            "train_episodes": args.train_episodes,
            "train_seed_start": args.train_seed_start,
        },
    )
    print(
        json.dumps(
            {"report": str(report), "results": results},
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_wire_maintenance(args: argparse.Namespace) -> int:
    config = FactoryConfig(
        width=16,
        height=8,
        ticks_per_episode=500,
        decision_interval=10,
        entity_budget=32,
        rock_density=0.0,
        ore_patches=1,
        starter_line=True,
        emit_events=True,
    )
    preventive = PreventiveWireConfig(
        episode_ticks=500,
        decision_interval=10,
        warning_tick=args.warning_tick,
        failure_tick=args.failure_tick,
        repair_ticks=args.repair_ticks,
        repair_budget=args.repair_budget,
        success_score=args.success_score,
    )
    seeds = tuple(int(value) for value in args.seeds.split(","))
    results = run_preventive_wire(
        config,
        preventive,
        episodes=args.episodes,
        train_episodes=args.train_episodes,
        seeds=seeds,
        train_seed_start=args.train_seed_start,
    )
    report = write_preventive_wire_report(
        args.out,
        results,
        config={
            "warning_tick": args.warning_tick,
            "failure_tick": args.failure_tick,
            "repair_ticks": args.repair_ticks,
            "repair_budget": args.repair_budget,
            "success_score": args.success_score,
            "seeds": list(seeds),
            "train_episodes": args.train_episodes,
            "train_seed_start": args.train_seed_start,
        },
    )
    print(
        json.dumps(
            {"report": str(report), "results": results},
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def cmd_replay(args: argparse.Namespace) -> int:
    config = load_config(args.config)
    replay = json.loads(Path(args.replay).read_text(encoding="utf-8"))
    world = FactoryWorld(config)
    validate_replay(world, replay)
    print(json.dumps({"replay": args.replay, "valid": True}, indent=2))
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="fabline")
    parser.add_argument("--version", action="version", version=__version__)
    subparsers = parser.add_subparsers(dest="command", required=True)

    drone_block = subparsers.add_parser(
        "drone-block",
        help="run the blocked-waypoint drone task",
    )
    drone_block.add_argument(
        "--out", type=str, default="results/drone-block"
    )
    drone_block.add_argument(
        "--seeds",
        type=str,
        default=",".join(str(seed) for seed in range(110150, 110170)),
    )
    drone_block.add_argument("--max-steps", type=int, default=2000)
    drone_block.add_argument("--target-radius", type=float, default=1.0)
    drone_block.add_argument("--obstacle-x", type=float, default=50.0)
    drone_block.add_argument("--obstacle-y", type=float, default=50.0)
    drone_block.add_argument("--obstacle-radius", type=float, default=10.0)
    drone_block.add_argument("--sensor-range", type=float, default=20.0)
    drone_block.add_argument("--rays", type=int, default=16)
    drone_block.add_argument("--repulsion", type=float, default=4.0)
    drone_block.set_defaults(func=cmd_drone_block)

    drone_block_bc = subparsers.add_parser(
        "drone-block-bc",
        help="run BC/DAgger on the blocked-waypoint drone task",
    )
    drone_block_bc.add_argument(
        "--out", type=str, default="results/drone-block-bc"
    )
    drone_block_bc.add_argument(
        "--seeds",
        type=str,
        default=",".join(str(seed) for seed in range(110150, 110170)),
    )
    drone_block_bc.add_argument("--train-episodes", type=int, default=100)
    drone_block_bc.add_argument(
        "--train-seed-start", type=int, default=31000
    )
    drone_block_bc.add_argument("--dagger-rounds", type=int, default=2)
    drone_block_bc.add_argument("--dagger-episodes", type=int, default=50)
    drone_block_bc.add_argument("--hidden", type=int, default=64)
    drone_block_bc.add_argument("--max-iter", type=int, default=300)
    drone_block_bc.add_argument("--max-steps", type=int, default=2000)
    drone_block_bc.add_argument("--target-radius", type=float, default=1.0)
    drone_block_bc.add_argument("--obstacle-x", type=float, default=50.0)
    drone_block_bc.add_argument("--obstacle-y", type=float, default=50.0)
    drone_block_bc.add_argument(
        "--obstacle-radius", type=float, default=10.0
    )
    drone_block_bc.add_argument("--sensor-range", type=float, default=20.0)
    drone_block_bc.add_argument("--rays", type=int, default=16)
    drone_block_bc.add_argument("--repulsion", type=float, default=4.0)
    drone_block_bc.set_defaults(func=cmd_drone_block_bc)

    drone_gap = subparsers.add_parser(
        "drone-gap",
        help="run the offset-gap drone waypoint task",
    )
    drone_gap.add_argument(
        "--out", type=str, default="results/drone-gap"
    )
    drone_gap.add_argument(
        "--seeds",
        type=str,
        default=",".join(str(seed) for seed in range(110150, 110170)),
    )
    drone_gap.add_argument("--max-steps", type=int, default=2500)
    drone_gap.add_argument("--target-radius", type=float, default=1.0)
    drone_gap.add_argument("--wall-x", type=float, default=50.0)
    drone_gap.add_argument("--gap-center", type=float, default=40.0)
    drone_gap.add_argument("--gap-width", type=float, default=12.0)
    drone_gap.add_argument("--obstacle-radius", type=float, default=3.0)
    drone_gap.add_argument("--obstacle-spacing", type=float, default=5.0)
    drone_gap.add_argument("--sensor-range", type=float, default=20.0)
    drone_gap.add_argument("--rays", type=int, default=16)
    drone_gap.add_argument("--repulsion", type=float, default=1.0)
    drone_gap.set_defaults(func=cmd_drone_gap)

    drone_gap_bc = subparsers.add_parser(
        "drone-gap-bc",
        help="run limited-data BC/DAgger on the offset-gap task",
    )
    drone_gap_bc.add_argument(
        "--out", type=str, default="results/drone-gap-bc"
    )
    drone_gap_bc.add_argument(
        "--seeds",
        type=str,
        default=",".join(str(seed) for seed in range(110150, 110170)),
    )
    drone_gap_bc.add_argument("--train-episodes", type=int, default=5)
    drone_gap_bc.add_argument(
        "--train-seed-start", type=int, default=31000
    )
    drone_gap_bc.add_argument("--dagger-rounds", type=int, default=2)
    drone_gap_bc.add_argument("--dagger-episodes", type=int, default=5)
    drone_gap_bc.add_argument("--hidden", type=int, default=64)
    drone_gap_bc.add_argument("--max-iter", type=int, default=300)
    drone_gap_bc.add_argument("--max-steps", type=int, default=2500)
    drone_gap_bc.add_argument(
        "--target-radius", type=float, default=1.0
    )
    drone_gap_bc.add_argument("--wall-x", type=float, default=50.0)
    drone_gap_bc.add_argument("--gap-center", type=float, default=40.0)
    drone_gap_bc.add_argument("--gap-width", type=float, default=12.0)
    drone_gap_bc.add_argument(
        "--obstacle-radius", type=float, default=3.0
    )
    drone_gap_bc.add_argument(
        "--obstacle-spacing", type=float, default=5.0
    )
    drone_gap_bc.add_argument(
        "--sensor-range", type=float, default=20.0
    )
    drone_gap_bc.add_argument("--rays", type=int, default=16)
    drone_gap_bc.add_argument("--repulsion", type=float, default=1.0)
    drone_gap_bc.set_defaults(func=cmd_drone_gap_bc)

    drone_search = subparsers.add_parser(
        "drone-search",
        help="run the target-search drone waypoint task",
    )
    drone_search.add_argument(
        "--out", type=str, default="results/drone-search"
    )
    drone_search.add_argument(
        "--seeds",
        type=str,
        default=",".join(str(seed) for seed in range(110150, 110170)),
    )
    drone_search.add_argument("--max-steps", type=int, default=2500)
    drone_search.add_argument(
        "--target-radius", type=float, default=1.0
    )
    drone_search.add_argument("--wall-x", type=float, default=50.0)
    drone_search.add_argument("--gap-center", type=float, default=40.0)
    drone_search.add_argument("--gap-width", type=float, default=12.0)
    drone_search.add_argument(
        "--obstacle-radius", type=float, default=3.0
    )
    drone_search.add_argument(
        "--obstacle-spacing", type=float, default=5.0
    )
    drone_search.add_argument(
        "--sensor-range", type=float, default=20.0
    )
    drone_search.add_argument("--rays", type=int, default=16)
    drone_search.add_argument("--repulsion", type=float, default=1.0)
    drone_search.add_argument(
        "--target-sensor-range", type=float, default=30.0
    )
    drone_search.add_argument("--virtual-x", type=float, default=100.0)
    drone_search.add_argument("--virtual-y", type=float, default=50.0)
    drone_search.add_argument(
        "--search-repulsion", type=float, default=4.0
    )
    drone_search.set_defaults(func=cmd_drone_search)

    drone_random_search = subparsers.add_parser(
        "drone-random-search",
        help="run the randomized-target search task",
    )
    drone_random_search.add_argument(
        "--out", type=str, default="results/drone-random-search"
    )
    drone_random_search.add_argument(
        "--seeds",
        type=str,
        default=",".join(str(seed) for seed in range(110150, 110170)),
    )
    drone_random_search.add_argument(
        "--max-steps", type=int, default=2500
    )
    drone_random_search.add_argument(
        "--target-radius", type=float, default=1.0
    )
    drone_random_search.add_argument("--wall-x", type=float, default=50.0)
    drone_random_search.add_argument(
        "--gap-center", type=float, default=40.0
    )
    drone_random_search.add_argument(
        "--gap-width", type=float, default=12.0
    )
    drone_random_search.add_argument(
        "--obstacle-radius", type=float, default=3.0
    )
    drone_random_search.add_argument(
        "--obstacle-spacing", type=float, default=5.0
    )
    drone_random_search.add_argument(
        "--sensor-range", type=float, default=20.0
    )
    drone_random_search.add_argument("--rays", type=int, default=16)
    drone_random_search.add_argument("--repulsion", type=float, default=1.0)
    drone_random_search.add_argument("--target-x", type=float, default=82.0)
    drone_random_search.add_argument(
        "--target-y-min", type=float, default=20.0
    )
    drone_random_search.add_argument(
        "--target-y-max", type=float, default=80.0
    )
    drone_random_search.add_argument(
        "--target-sensor-range", type=float, default=30.0
    )
    drone_random_search.add_argument(
        "--virtual-x", type=float, default=100.0
    )
    drone_random_search.add_argument(
        "--virtual-y", type=float, default=40.0
    )
    drone_random_search.add_argument(
        "--search-repulsion", type=float, default=4.0
    )
    drone_random_search.set_defaults(func=cmd_drone_random_search)

    drone_random_search_bc = subparsers.add_parser(
        "drone-random-search-bc",
        help="run BC/DAgger on the randomized-target search task",
    )
    drone_random_search_bc.add_argument(
        "--out", type=str, default="results/drone-random-search-bc"
    )
    drone_random_search_bc.add_argument(
        "--seeds",
        type=str,
        default=",".join(str(seed) for seed in range(110150, 110170)),
    )
    drone_random_search_bc.add_argument(
        "--train-episodes", type=int, default=100
    )
    drone_random_search_bc.add_argument(
        "--train-seed-start", type=int, default=31000
    )
    drone_random_search_bc.add_argument(
        "--dagger-rounds", type=int, default=2
    )
    drone_random_search_bc.add_argument(
        "--dagger-episodes", type=int, default=50
    )
    drone_random_search_bc.add_argument("--hidden", type=int, default=64)
    drone_random_search_bc.add_argument(
        "--max-iter", type=int, default=300
    )
    drone_random_search_bc.add_argument(
        "--max-steps", type=int, default=2500
    )
    drone_random_search_bc.set_defaults(
        func=cmd_drone_random_search_bc
    )

    drone_random_search_frame_bc = subparsers.add_parser(
        "drone-random-search-frame-bc",
        help="run frame-stack BC/DAgger on randomized-target search",
    )
    drone_random_search_frame_bc.add_argument(
        "--out",
        type=str,
        default="results/drone-random-search-frame-bc",
    )
    drone_random_search_frame_bc.add_argument(
        "--seeds",
        type=str,
        default=",".join(str(seed) for seed in range(110150, 110170)),
    )
    drone_random_search_frame_bc.add_argument(
        "--train-episodes", type=int, default=100
    )
    drone_random_search_frame_bc.add_argument(
        "--train-seed-start", type=int, default=31000
    )
    drone_random_search_frame_bc.add_argument(
        "--dagger-rounds", type=int, default=2
    )
    drone_random_search_frame_bc.add_argument(
        "--dagger-episodes", type=int, default=50
    )
    drone_random_search_frame_bc.add_argument(
        "--hidden", type=int, default=64
    )
    drone_random_search_frame_bc.add_argument(
        "--max-iter", type=int, default=300
    )
    drone_random_search_frame_bc.add_argument(
        "--window", type=int, default=4
    )
    drone_random_search_frame_bc.add_argument(
        "--max-steps", type=int, default=2500
    )
    drone_random_search_frame_bc.set_defaults(
        func=cmd_drone_random_search_frame_bc
    )

    drone_random_search_gru_bc = subparsers.add_parser(
        "drone-random-search-gru-bc",
        help="run GRU BC/DAgger on randomized-target search",
    )
    drone_random_search_gru_bc.add_argument(
        "--out",
        type=str,
        default="results/drone-random-search-gru-bc",
    )
    drone_random_search_gru_bc.add_argument(
        "--seeds",
        type=str,
        default=",".join(str(seed) for seed in range(110150, 110170)),
    )
    drone_random_search_gru_bc.add_argument(
        "--train-episodes", type=int, default=20
    )
    drone_random_search_gru_bc.add_argument(
        "--train-seed-start", type=int, default=31000
    )
    drone_random_search_gru_bc.add_argument(
        "--dagger-rounds", type=int, default=1
    )
    drone_random_search_gru_bc.add_argument(
        "--dagger-episodes", type=int, default=10
    )
    drone_random_search_gru_bc.add_argument(
        "--window", type=int, default=12
    )
    drone_random_search_gru_bc.add_argument(
        "--hidden", type=int, default=64
    )
    drone_random_search_gru_bc.add_argument(
        "--epochs", type=int, default=10
    )
    drone_random_search_gru_bc.add_argument(
        "--batch-size", type=int, default=32
    )
    drone_random_search_gru_bc.add_argument(
        "--learning-rate", type=float, default=1e-3
    )
    drone_random_search_gru_bc.add_argument(
        "--max-steps", type=int, default=2500
    )
    drone_random_search_gru_bc.set_defaults(
        func=cmd_drone_random_search_gru_bc
    )

    drone_wind_search = subparsers.add_parser(
        "drone-wind-search",
        help="run the wind-shift robustness diagnostic",
    )
    drone_wind_search.add_argument(
        "--out", type=str, default="results/drone-wind-search"
    )
    drone_wind_search.add_argument(
        "--seeds",
        type=str,
        default=",".join(str(seed) for seed in range(110150, 110170)),
    )
    drone_wind_search.add_argument("--wind-x", type=float, default=0.4)
    drone_wind_search.add_argument("--wind-y", type=float, default=0.0)
    drone_wind_search.add_argument(
        "--train-episodes", type=int, default=20
    )
    drone_wind_search.add_argument(
        "--train-seed-start", type=int, default=31000
    )
    drone_wind_search.add_argument(
        "--dagger-rounds", type=int, default=2
    )
    drone_wind_search.add_argument(
        "--dagger-episodes", type=int, default=20
    )
    drone_wind_search.add_argument(
        "--window", type=int, default=12
    )
    drone_wind_search.add_argument(
        "--hidden", type=int, default=64
    )
    drone_wind_search.add_argument(
        "--epochs", type=int, default=10
    )
    drone_wind_search.add_argument(
        "--batch-size", type=int, default=32
    )
    drone_wind_search.add_argument(
        "--learning-rate", type=float, default=1e-3
    )
    drone_wind_search.add_argument(
        "--max-steps", type=int, default=2500
    )
    drone_wind_search.set_defaults(func=cmd_drone_wind_search)

    drone_multiwind_search = subparsers.add_parser(
        "drone-multiwind-search",
        help="run the multi-wind generalization diagnostic",
    )
    drone_multiwind_search.add_argument(
        "--out", type=str, default="results/drone-multiwind-search"
    )
    drone_multiwind_search.add_argument(
        "--seeds",
        type=str,
        default=",".join(str(seed) for seed in range(110150, 110170)),
    )
    drone_multiwind_search.add_argument(
        "--train-winds",
        type=str,
        default="0.2:0.0,0.4:0.0,0.6:0.0,-0.2:0.0,-0.4:0.0,-0.6:0.0",
    )
    drone_multiwind_search.add_argument(
        "--eval-winds",
        type=str,
        default="0.5:0.0,-0.5:0.0",
    )
    drone_multiwind_search.add_argument(
        "--challenge-winds",
        type=str,
        default="0.3:0.3",
    )
    drone_multiwind_search.add_argument(
        "--single-wind-x", type=float, default=0.4
    )
    drone_multiwind_search.add_argument(
        "--single-wind-y", type=float, default=0.0
    )
    drone_multiwind_search.add_argument(
        "--multi-bc-gate", type=float, default=0.80
    )
    drone_multiwind_search.add_argument(
        "--gate-direction-challenge",
        action="store_true",
    )
    drone_multiwind_search.add_argument(
        "--episodes-per-wind", type=int, default=5
    )
    drone_multiwind_search.add_argument(
        "--single-episodes", type=int, default=20
    )
    drone_multiwind_search.add_argument(
        "--train-seed-start", type=int, default=31000
    )
    drone_multiwind_search.add_argument(
        "--dagger-rounds", type=int, default=2
    )
    drone_multiwind_search.add_argument(
        "--dagger-episodes-per-wind", type=int, default=5
    )
    drone_multiwind_search.add_argument(
        "--window", type=int, default=12
    )
    drone_multiwind_search.add_argument(
        "--hidden", type=int, default=64
    )
    drone_multiwind_search.add_argument(
        "--epochs", type=int, default=10
    )
    drone_multiwind_search.add_argument(
        "--batch-size", type=int, default=32
    )
    drone_multiwind_search.add_argument(
        "--learning-rate", type=float, default=1e-3
    )
    drone_multiwind_search.add_argument(
        "--max-steps", type=int, default=2500
    )
    drone_multiwind_search.set_defaults(
        func=cmd_drone_multiwind_search
    )

    drone_online_gru = subparsers.add_parser(
        "drone-online-gru",
        help="run true online GRU BC/DAgger on randomized search",
    )
    drone_online_gru.add_argument(
        "--out", type=str, default="results/drone-online-gru"
    )
    drone_online_gru.add_argument(
        "--seeds",
        type=str,
        default=",".join(str(seed) for seed in range(110150, 110170)),
    )
    drone_online_gru.add_argument(
        "--train-episodes", type=int, default=20
    )
    drone_online_gru.add_argument(
        "--train-seed-start", type=int, default=31000
    )
    drone_online_gru.add_argument(
        "--dagger-rounds", type=int, default=2
    )
    drone_online_gru.add_argument(
        "--dagger-episodes", type=int, default=20
    )
    drone_online_gru.add_argument(
        "--hidden", type=int, default=64
    )
    drone_online_gru.add_argument(
        "--epochs", type=int, default=10
    )
    drone_online_gru.add_argument(
        "--batch-size", type=int, default=8
    )
    drone_online_gru.add_argument(
        "--learning-rate", type=float, default=1e-3
    )
    drone_online_gru.add_argument(
        "--max-steps", type=int, default=2500
    )
    drone_online_gru.set_defaults(func=cmd_drone_online_gru)

    drone_multitarget = subparsers.add_parser(
        "drone-multitarget",
        help="run the two-drone, two-target search task",
    )
    drone_multitarget.add_argument(
        "--out", type=str, default="results/drone-multitarget"
    )
    drone_multitarget.add_argument(
        "--seeds",
        type=str,
        default=",".join(str(seed) for seed in range(110150, 110170)),
    )
    drone_multitarget.add_argument(
        "--max-steps", type=int, default=2500
    )
    drone_multitarget.add_argument(
        "--target-y1", type=float, default=30.0
    )
    drone_multitarget.add_argument(
        "--target-y2", type=float, default=70.0
    )
    drone_multitarget.add_argument(
        "--target-sensor-range", type=float, default=30.0
    )
    drone_multitarget.set_defaults(func=cmd_drone_multitarget)

    drone_multitarget_bc = subparsers.add_parser(
        "drone-multitarget-bc",
        help="run centralized joint BC/DAgger on two-target search",
    )
    drone_multitarget_bc.add_argument(
        "--out", type=str, default="results/drone-multitarget-bc"
    )
    drone_multitarget_bc.add_argument(
        "--seeds",
        type=str,
        default=",".join(str(seed) for seed in range(110150, 110170)),
    )
    drone_multitarget_bc.add_argument(
        "--train-episodes", type=int, default=100
    )
    drone_multitarget_bc.add_argument(
        "--train-seed-start", type=int, default=31000
    )
    drone_multitarget_bc.add_argument(
        "--dagger-rounds", type=int, default=2
    )
    drone_multitarget_bc.add_argument(
        "--dagger-episodes", type=int, default=50
    )
    drone_multitarget_bc.add_argument(
        "--hidden", type=int, default=64
    )
    drone_multitarget_bc.add_argument(
        "--max-iter", type=int, default=300
    )
    drone_multitarget_bc.add_argument(
        "--max-steps", type=int, default=2500
    )
    drone_multitarget_bc.set_defaults(
        func=cmd_drone_multitarget_bc
    )

    drone_report = subparsers.add_parser(
        "drone-report",
        help="run the scout/follower one-report task",
    )
    drone_report.add_argument(
        "--out", type=str, default="results/drone-report"
    )
    drone_report.add_argument(
        "--seeds",
        type=str,
        default=",".join(str(seed) for seed in range(110150, 110170)),
    )
    drone_report.add_argument(
        "--max-steps", type=int, default=2500
    )
    drone_report.add_argument(
        "--report-range", type=float, default=30.0
    )
    drone_report.add_argument(
        "--blind-index", type=int, default=1
    )
    drone_report.set_defaults(func=cmd_drone_report)

    drone_report_bc = subparsers.add_parser(
        "drone-report-bc",
        help="run BC/DAgger for the report receiver",
    )
    drone_report_bc.add_argument(
        "--out", type=str, default="results/drone-report-bc"
    )
    drone_report_bc.add_argument(
        "--seeds",
        type=str,
        default=",".join(str(seed) for seed in range(110150, 110170)),
    )
    drone_report_bc.add_argument(
        "--train-episodes", type=int, default=100
    )
    drone_report_bc.add_argument(
        "--train-seed-start", type=int, default=31000
    )
    drone_report_bc.add_argument(
        "--dagger-rounds", type=int, default=2
    )
    drone_report_bc.add_argument(
        "--dagger-episodes", type=int, default=50
    )
    drone_report_bc.add_argument(
        "--hidden", type=int, default=64
    )
    drone_report_bc.add_argument(
        "--max-iter", type=int, default=300
    )
    drone_report_bc.add_argument(
        "--max-steps", type=int, default=2500
    )
    drone_report_bc.add_argument(
        "--report-range", type=float, default=30.0
    )
    drone_report_bc.add_argument(
        "--blind-index", type=int, default=1
    )
    drone_report_bc.set_defaults(func=cmd_drone_report_bc)

    drone_partial_report = subparsers.add_parser(
        "drone-partial-report",
        help="run the partial-coordinate report task",
    )
    drone_partial_report.add_argument(
        "--out", type=str, default="results/drone-partial-report"
    )
    drone_partial_report.add_argument(
        "--seeds",
        type=str,
        default=",".join(str(seed) for seed in range(110150, 110170)),
    )
    drone_partial_report.add_argument(
        "--max-steps", type=int, default=2500
    )
    drone_partial_report.add_argument(
        "--report-range", type=float, default=30.0
    )
    drone_partial_report.add_argument(
        "--blind-index", type=int, default=1
    )
    drone_partial_report.add_argument(
        "--search-gain", type=float, default=0.4
    )
    drone_partial_report.set_defaults(
        func=cmd_drone_partial_report
    )

    drone_partial_report_bc = subparsers.add_parser(
        "drone-partial-report-bc",
        help="train the learned partial-coordinate receiver",
    )
    drone_partial_report_bc.add_argument(
        "--out", type=str, default="results/drone-partial-report-bc"
    )
    drone_partial_report_bc.add_argument(
        "--seeds",
        type=str,
        default=",".join(str(seed) for seed in range(110150, 110170)),
    )
    drone_partial_report_bc.add_argument(
        "--train-episodes", type=int, default=20
    )
    drone_partial_report_bc.add_argument(
        "--train-seed-start", type=int, default=31_000
    )
    drone_partial_report_bc.add_argument(
        "--dagger-rounds", type=int, default=2
    )
    drone_partial_report_bc.add_argument(
        "--dagger-episodes", type=int, default=20
    )
    drone_partial_report_bc.add_argument(
        "--hidden", type=int, default=64
    )
    drone_partial_report_bc.add_argument(
        "--max-iter", type=int, default=300
    )
    drone_partial_report_bc.add_argument(
        "--max-steps", type=int, default=2500
    )
    drone_partial_report_bc.add_argument(
        "--report-range", type=float, default=30.0
    )
    drone_partial_report_bc.add_argument(
        "--blind-index", type=int, default=1
    )
    drone_partial_report_bc.add_argument(
        "--search-gain", type=float, default=0.4
    )
    drone_partial_report_bc.set_defaults(
        func=cmd_drone_partial_report_bc
    )

    drone_moving_report = subparsers.add_parser(
        "drone-moving-report",
        help="run the moving-target delayed report task",
    )
    drone_moving_report.add_argument(
        "--out", type=str, default="results/drone-moving-report"
    )
    drone_moving_report.add_argument(
        "--seeds",
        type=str,
        default=",".join(str(seed) for seed in range(110150, 110170)),
    )
    drone_moving_report.add_argument(
        "--max-steps", type=int, default=1200
    )
    drone_moving_report.add_argument(
        "--report-range", type=float, default=30.0
    )
    drone_moving_report.add_argument(
        "--blind-index", type=int, default=1
    )
    drone_moving_report.add_argument(
        "--report-delay", type=int, default=30
    )
    drone_moving_report.add_argument(
        "--target-x", type=float, default=62.0
    )
    drone_moving_report.add_argument(
        "--target-y", type=float, default=50.0
    )
    drone_moving_report.add_argument(
        "--target-vx", type=float, default=0.8
    )
    drone_moving_report.add_argument(
        "--target-vy", type=float, default=0.0
    )
    drone_moving_report.set_defaults(
        func=cmd_drone_moving_report
    )

    drone_moving_report_bc = subparsers.add_parser(
        "drone-moving-report-bc",
        help="train the learned moving-target report receiver",
    )
    drone_moving_report_bc.add_argument(
        "--out", type=str, default="results/drone-moving-report-bc"
    )
    drone_moving_report_bc.add_argument(
        "--seeds",
        type=str,
        default=",".join(str(seed) for seed in range(110150, 110170)),
    )
    drone_moving_report_bc.add_argument(
        "--train-episodes", type=int, default=20
    )
    drone_moving_report_bc.add_argument(
        "--train-seed-start", type=int, default=31_000
    )
    drone_moving_report_bc.add_argument(
        "--dagger-rounds", type=int, default=2
    )
    drone_moving_report_bc.add_argument(
        "--dagger-episodes", type=int, default=20
    )
    drone_moving_report_bc.add_argument(
        "--hidden", type=int, default=64
    )
    drone_moving_report_bc.add_argument(
        "--max-iter", type=int, default=300
    )
    drone_moving_report_bc.add_argument(
        "--max-steps", type=int, default=1200
    )
    drone_moving_report_bc.add_argument(
        "--report-range", type=float, default=30.0
    )
    drone_moving_report_bc.add_argument(
        "--blind-index", type=int, default=1
    )
    drone_moving_report_bc.add_argument(
        "--report-delay", type=int, default=30
    )
    drone_moving_report_bc.add_argument(
        "--target-x", type=float, default=62.0
    )
    drone_moving_report_bc.add_argument(
        "--target-y", type=float, default=50.0
    )
    drone_moving_report_bc.add_argument(
        "--target-vx", type=float, default=0.8
    )
    drone_moving_report_bc.add_argument(
        "--target-vy", type=float, default=0.0
    )
    drone_moving_report_bc.set_defaults(
        func=cmd_drone_moving_report_bc
    )

    drone_moving_delay_sweep = subparsers.add_parser(
        "drone-moving-delay-sweep",
        help="run the moving-target delay sweep",
    )
    drone_moving_delay_sweep.add_argument(
        "--out", type=str, default="results/drone-moving-delay-sweep"
    )
    drone_moving_delay_sweep.add_argument(
        "--seeds",
        type=str,
        default=",".join(str(seed) for seed in range(110150, 110170)),
    )
    drone_moving_delay_sweep.add_argument(
        "--delays", type=str, default="0,15,30,45,60,90"
    )
    drone_moving_delay_sweep.set_defaults(
        func=cmd_drone_moving_delay_sweep
    )

    drone_moving_delay_regime = subparsers.add_parser(
        "drone-moving-delay-regime",
        help="run the fast moving-target delay regime",
    )
    drone_moving_delay_regime.add_argument(
        "--out", type=str, default="results/drone-moving-delay-regime"
    )
    drone_moving_delay_regime.add_argument(
        "--seeds",
        type=str,
        default=",".join(str(seed) for seed in range(110150, 110170)),
    )
    drone_moving_delay_regime.add_argument(
        "--delays", type=str, default="0,30,60,90"
    )
    drone_moving_delay_regime.add_argument(
        "--max-steps", type=int, default=600
    )
    drone_moving_delay_regime.add_argument(
        "--target-x", type=float, default=62.0
    )
    drone_moving_delay_regime.add_argument(
        "--target-y", type=float, default=50.0
    )
    drone_moving_delay_regime.add_argument(
        "--target-vx", type=float, default=1.8
    )
    drone_moving_delay_regime.add_argument(
        "--target-vy", type=float, default=0.0
    )
    drone_moving_delay_regime.set_defaults(
        func=cmd_drone_moving_delay_regime
    )

    drone_moving_delay_bc = subparsers.add_parser(
        "drone-moving-delay-bc",
        help="train the learned receiver at long moving-target delays",
    )
    drone_moving_delay_bc.add_argument(
        "--out", type=str, default="results/drone-moving-delay-bc"
    )
    drone_moving_delay_bc.add_argument(
        "--seeds",
        type=str,
        default=",".join(str(seed) for seed in range(110150, 110170)),
    )
    drone_moving_delay_bc.add_argument(
        "--eval-delays", type=str, default="60,90"
    )
    drone_moving_delay_bc.add_argument(
        "--train-delay", type=int, default=90
    )
    drone_moving_delay_bc.add_argument(
        "--train-episodes", type=int, default=20
    )
    drone_moving_delay_bc.add_argument(
        "--train-seed-start", type=int, default=31_000
    )
    drone_moving_delay_bc.add_argument(
        "--dagger-rounds", type=int, default=2
    )
    drone_moving_delay_bc.add_argument(
        "--dagger-episodes", type=int, default=20
    )
    drone_moving_delay_bc.add_argument(
        "--hidden", type=int, default=64
    )
    drone_moving_delay_bc.add_argument(
        "--max-iter", type=int, default=300
    )
    drone_moving_delay_bc.add_argument(
        "--max-steps", type=int, default=600
    )
    drone_moving_delay_bc.add_argument(
        "--target-vx", type=float, default=1.8
    )
    drone_moving_delay_bc.add_argument(
        "--target-vy", type=float, default=0.0
    )
    drone_moving_delay_bc.set_defaults(
        func=cmd_drone_moving_delay_bc
    )

    drone_bouncing_report = subparsers.add_parser(
        "drone-bouncing-report",
        help="run the bouncing-target delayed report task",
    )
    drone_bouncing_report.add_argument(
        "--out", type=str, default="results/drone-bouncing-report"
    )
    drone_bouncing_report.add_argument(
        "--seeds",
        type=str,
        default=",".join(str(seed) for seed in range(110150, 110170)),
    )
    drone_bouncing_report.add_argument(
        "--max-steps", type=int, default=800
    )
    drone_bouncing_report.add_argument(
        "--report-range", type=float, default=30.0
    )
    drone_bouncing_report.add_argument(
        "--blind-index", type=int, default=1
    )
    drone_bouncing_report.add_argument(
        "--report-delay", type=int, default=30
    )
    drone_bouncing_report.add_argument(
        "--target-x", type=float, default=98.0
    )
    drone_bouncing_report.add_argument(
        "--target-y", type=float, default=50.0
    )
    drone_bouncing_report.add_argument(
        "--target-vx", type=float, default=0.6
    )
    drone_bouncing_report.add_argument(
        "--target-vy", type=float, default=0.0
    )
    drone_bouncing_report.add_argument(
        "--kp", type=float, default=1.0
    )
    drone_bouncing_report.set_defaults(
        func=cmd_drone_bouncing_report
    )

    drone_bouncing_report_bc = subparsers.add_parser(
        "drone-bouncing-report-bc",
        help="train the learned bouncing-target receiver",
    )
    drone_bouncing_report_bc.add_argument(
        "--out", type=str, default="results/drone-bouncing-report-bc"
    )
    drone_bouncing_report_bc.add_argument(
        "--seeds",
        type=str,
        default=",".join(str(seed) for seed in range(110150, 110170)),
    )
    drone_bouncing_report_bc.add_argument(
        "--train-episodes", type=int, default=20
    )
    drone_bouncing_report_bc.add_argument(
        "--train-seed-start", type=int, default=31_000
    )
    drone_bouncing_report_bc.add_argument(
        "--dagger-rounds", type=int, default=2
    )
    drone_bouncing_report_bc.add_argument(
        "--dagger-episodes", type=int, default=20
    )
    drone_bouncing_report_bc.add_argument(
        "--hidden", type=int, default=64
    )
    drone_bouncing_report_bc.add_argument(
        "--max-iter", type=int, default=300
    )
    drone_bouncing_report_bc.add_argument(
        "--max-steps", type=int, default=800
    )
    drone_bouncing_report_bc.add_argument(
        "--report-range", type=float, default=30.0
    )
    drone_bouncing_report_bc.add_argument(
        "--blind-index", type=int, default=1
    )
    drone_bouncing_report_bc.add_argument(
        "--report-delay", type=int, default=30
    )
    drone_bouncing_report_bc.add_argument(
        "--target-x", type=float, default=98.0
    )
    drone_bouncing_report_bc.add_argument(
        "--target-y", type=float, default=50.0
    )
    drone_bouncing_report_bc.add_argument(
        "--target-vx", type=float, default=0.6
    )
    drone_bouncing_report_bc.add_argument(
        "--target-vy", type=float, default=0.0
    )
    drone_bouncing_report_bc.add_argument(
        "--kp", type=float, default=1.0
    )
    drone_bouncing_report_bc.set_defaults(
        func=cmd_drone_bouncing_report_bc
    )

    drone_bouncing_speed_sweep = subparsers.add_parser(
        "drone-bouncing-speed-sweep",
        help="run the bouncing-target speed sweep",
    )
    drone_bouncing_speed_sweep.add_argument(
        "--out", type=str, default="results/drone-bouncing-speed-sweep"
    )
    drone_bouncing_speed_sweep.add_argument(
        "--seeds",
        type=str,
        default=",".join(str(seed) for seed in range(110150, 110170)),
    )
    drone_bouncing_speed_sweep.add_argument(
        "--speeds", type=str, default="0.2,0.4,0.5,0.6,0.8,1.0"
    )
    drone_bouncing_speed_sweep.add_argument(
        "--target-x", type=float, default=98.0
    )
    drone_bouncing_speed_sweep.add_argument(
        "--target-y", type=float, default=50.0
    )
    drone_bouncing_speed_sweep.add_argument(
        "--report-delay", type=int, default=30
    )
    drone_bouncing_speed_sweep.add_argument(
        "--max-steps", type=int, default=800
    )
    drone_bouncing_speed_sweep.add_argument(
        "--kp", type=float, default=1.0
    )
    drone_bouncing_speed_sweep.set_defaults(
        func=cmd_drone_bouncing_speed_sweep
    )

    drone_bouncing_speed_bc = subparsers.add_parser(
        "drone-bouncing-speed-bc",
        help="evaluate a learned bouncing receiver across speeds",
    )
    drone_bouncing_speed_bc.add_argument(
        "--out", type=str, default="results/drone-bouncing-speed-bc"
    )
    drone_bouncing_speed_bc.add_argument(
        "--seeds",
        type=str,
        default=",".join(str(seed) for seed in range(110150, 110170)),
    )
    drone_bouncing_speed_bc.add_argument(
        "--eval-speeds", type=str, default="0.2,0.4,0.5,0.6,0.8,1.0"
    )
    drone_bouncing_speed_bc.add_argument(
        "--train-speed", type=float, default=0.6
    )
    drone_bouncing_speed_bc.add_argument(
        "--train-episodes", type=int, default=20
    )
    drone_bouncing_speed_bc.add_argument(
        "--train-seed-start", type=int, default=31_000
    )
    drone_bouncing_speed_bc.add_argument(
        "--dagger-rounds", type=int, default=2
    )
    drone_bouncing_speed_bc.add_argument(
        "--dagger-episodes", type=int, default=20
    )
    drone_bouncing_speed_bc.add_argument(
        "--hidden", type=int, default=64
    )
    drone_bouncing_speed_bc.add_argument(
        "--max-iter", type=int, default=300
    )
    drone_bouncing_speed_bc.set_defaults(
        func=cmd_drone_bouncing_speed_bc
    )

    drone_bouncing_multispeed_bc = subparsers.add_parser(
        "drone-bouncing-multispeed-bc",
        help="train a multi-speed learned bouncing receiver",
    )
    drone_bouncing_multispeed_bc.add_argument(
        "--out", type=str, default="results/drone-bouncing-multispeed-bc"
    )
    drone_bouncing_multispeed_bc.add_argument(
        "--seeds",
        type=str,
        default=",".join(str(seed) for seed in range(110150, 110170)),
    )
    drone_bouncing_multispeed_bc.add_argument(
        "--train-speeds", type=str, default="0.2,0.4,0.5,0.6,0.8,1.0"
    )
    drone_bouncing_multispeed_bc.add_argument(
        "--eval-speeds",
        type=str,
        default="0.2,0.3,0.4,0.5,0.6,0.7,0.8,0.9,1.0",
    )
    drone_bouncing_multispeed_bc.add_argument(
        "--episodes-per-speed", type=int, default=20
    )
    drone_bouncing_multispeed_bc.add_argument(
        "--train-seed-start", type=int, default=31_000
    )
    drone_bouncing_multispeed_bc.add_argument(
        "--dagger-rounds", type=int, default=2
    )
    drone_bouncing_multispeed_bc.add_argument(
        "--dagger-episodes-per-speed", type=int, default=20
    )
    drone_bouncing_multispeed_bc.add_argument(
        "--hidden", type=int, default=64
    )
    drone_bouncing_multispeed_bc.add_argument(
        "--max-iter", type=int, default=300
    )
    drone_bouncing_multispeed_bc.set_defaults(
        func=cmd_drone_bouncing_multispeed_bc
    )

    drone_bouncing_dense_bc = subparsers.add_parser(
        "drone-bouncing-dense-bc",
        help="train the dense-speed learned bouncing receiver",
    )
    drone_bouncing_dense_bc.add_argument(
        "--out", type=str, default="results/drone-bouncing-dense-bc"
    )
    drone_bouncing_dense_bc.add_argument(
        "--seeds",
        type=str,
        default=",".join(str(seed) for seed in range(140150, 140170)),
    )
    drone_bouncing_dense_bc.add_argument(
        "--episodes-per-speed", type=int, default=10
    )
    drone_bouncing_dense_bc.add_argument(
        "--dagger-rounds", type=int, default=2
    )
    drone_bouncing_dense_bc.add_argument(
        "--dagger-episodes-per-speed", type=int, default=10
    )
    drone_bouncing_dense_bc.add_argument(
        "--hidden", type=int, default=64
    )
    drone_bouncing_dense_bc.add_argument(
        "--max-iter", type=int, default=300
    )
    drone_bouncing_dense_bc.set_defaults(
        func=cmd_drone_bouncing_dense_bc
    )

    drone_bouncing_delay_speed_grid = subparsers.add_parser(
        "drone-bouncing-delay-speed-grid",
        help="run the bouncing-target delay x speed grid",
    )
    drone_bouncing_delay_speed_grid.add_argument(
        "--out",
        type=str,
        default="results/drone-bouncing-delay-speed-grid",
    )
    drone_bouncing_delay_speed_grid.add_argument(
        "--seeds",
        type=str,
        default=",".join(str(seed) for seed in range(110150, 110170)),
    )
    drone_bouncing_delay_speed_grid.add_argument(
        "--speeds", type=str, default="0.2,0.4,0.6,0.8,1.0"
    )
    drone_bouncing_delay_speed_grid.add_argument(
        "--delays", type=str, default="0,15,30,45,60"
    )
    drone_bouncing_delay_speed_grid.add_argument(
        "--target-x", type=float, default=98.0
    )
    drone_bouncing_delay_speed_grid.add_argument(
        "--target-y", type=float, default=50.0
    )
    drone_bouncing_delay_speed_grid.add_argument(
        "--max-steps", type=int, default=800
    )
    drone_bouncing_delay_speed_grid.add_argument(
        "--kp", type=float, default=1.0
    )
    drone_bouncing_delay_speed_grid.set_defaults(
        func=cmd_drone_bouncing_delay_speed_grid
    )

    drone_report_precision = subparsers.add_parser(
        "drone-report-precision",
        help="run the cost-aware report precision task",
    )
    drone_report_precision.add_argument(
        "--out", type=str, default="results/drone-report-precision"
    )
    drone_report_precision.add_argument(
        "--seeds",
        type=str,
        default=",".join(str(seed) for seed in range(110150, 110170)),
    )
    drone_report_precision.add_argument(
        "--train-episodes", type=int, default=40
    )
    drone_report_precision.add_argument(
        "--train-seed-start", type=int, default=31_000
    )
    drone_report_precision.add_argument(
        "--hidden", type=int, default=64
    )
    drone_report_precision.add_argument(
        "--max-iter", type=int, default=300
    )
    drone_report_precision.add_argument(
        "--speed", type=float, default=0.6
    )
    drone_report_precision.add_argument(
        "--report-delay", type=int, default=30
    )
    drone_report_precision.add_argument(
        "--max-steps", type=int, default=800
    )
    drone_report_precision.add_argument(
        "--kp", type=float, default=1.0
    )
    drone_report_precision.set_defaults(
        func=cmd_drone_report_precision
    )

    drone_noisy_report_precision = subparsers.add_parser(
        "drone-noisy-report-precision",
        help="run the noisy partial-observation report-precision task",
    )
    drone_noisy_report_precision.add_argument(
        "--out",
        type=str,
        default="results/drone-noisy-report-precision",
    )
    drone_noisy_report_precision.add_argument(
        "--seeds",
        type=str,
        default=",".join(str(seed) for seed in range(110150, 110170)),
    )
    drone_noisy_report_precision.add_argument(
        "--starts",
        type=str,
        default="60,96,98,99",
    )
    drone_noisy_report_precision.add_argument(
        "--train-episodes", type=int, default=40
    )
    drone_noisy_report_precision.add_argument(
        "--train-seed-start", type=int, default=31_000
    )
    drone_noisy_report_precision.add_argument(
        "--noise-bound", type=float, default=1.0
    )
    drone_noisy_report_precision.add_argument(
        "--threshold", type=float, default=0.20
    )
    drone_noisy_report_precision.add_argument(
        "--hidden", type=int, default=64
    )
    drone_noisy_report_precision.add_argument(
        "--max-iter", type=int, default=300
    )
    drone_noisy_report_precision.add_argument(
        "--speed", type=float, default=0.6
    )
    drone_noisy_report_precision.add_argument(
        "--report-delay", type=int, default=30
    )
    drone_noisy_report_precision.add_argument(
        "--max-steps", type=int, default=800
    )
    drone_noisy_report_precision.add_argument(
        "--kp", type=float, default=1.0
    )
    drone_noisy_report_precision.set_defaults(
        func=cmd_drone_noisy_report_precision
    )

    drone_noisy_report_precision_sweep = subparsers.add_parser(
        "drone-noisy-report-precision-sweep",
        help="run the geometry-leak audit and noise sweep",
    )
    drone_noisy_report_precision_sweep.add_argument(
        "--out",
        type=str,
        default="results/drone-noisy-report-precision-sweep",
    )
    drone_noisy_report_precision_sweep.add_argument(
        "--seeds",
        type=str,
        default=",".join(str(seed) for seed in range(110150, 110170)),
    )
    drone_noisy_report_precision_sweep.add_argument(
        "--starts",
        type=str,
        default="60,96,98,99",
    )
    drone_noisy_report_precision_sweep.add_argument(
        "--noise-bounds",
        type=str,
        default="0,0.5,1,2,3,5,7,8,9,10,12",
    )
    drone_noisy_report_precision_sweep.add_argument(
        "--leak-audit-noise", type=float, default=10.0
    )
    drone_noisy_report_precision_sweep.add_argument(
        "--low-noise-reference", type=float, default=1.0
    )
    drone_noisy_report_precision_sweep.add_argument(
        "--train-episodes", type=int, default=40
    )
    drone_noisy_report_precision_sweep.add_argument(
        "--train-seed-start", type=int, default=31_000
    )
    drone_noisy_report_precision_sweep.add_argument(
        "--threshold", type=float, default=0.20
    )
    drone_noisy_report_precision_sweep.add_argument(
        "--hidden", type=int, default=64
    )
    drone_noisy_report_precision_sweep.add_argument(
        "--max-iter", type=int, default=300
    )
    drone_noisy_report_precision_sweep.add_argument(
        "--speed", type=float, default=0.6
    )
    drone_noisy_report_precision_sweep.add_argument(
        "--report-delay", type=int, default=30
    )
    drone_noisy_report_precision_sweep.add_argument(
        "--max-steps", type=int, default=800
    )
    drone_noisy_report_precision_sweep.add_argument(
        "--kp", type=float, default=1.0
    )
    drone_noisy_report_precision_sweep.set_defaults(
        func=cmd_drone_noisy_report_precision_sweep
    )

    drone_noisy_report_precision_threshold_sweep = (
        subparsers.add_parser(
            "drone-noisy-report-precision-threshold-sweep",
            help="run the leak-free threshold sweep and calibration audit",
        )
    )
    drone_noisy_report_precision_threshold_sweep.add_argument(
        "--out",
        type=str,
        default="results/drone-noisy-report-precision-threshold-sweep",
    )
    drone_noisy_report_precision_threshold_sweep.add_argument(
        "--seeds",
        type=str,
        default=",".join(str(seed) for seed in range(110150, 110170)),
    )
    drone_noisy_report_precision_threshold_sweep.add_argument(
        "--validation-seeds",
        type=str,
        default=",".join(str(seed) for seed in range(32000, 32016)),
    )
    drone_noisy_report_precision_threshold_sweep.add_argument(
        "--starts",
        type=str,
        default="60,96,98,99",
    )
    drone_noisy_report_precision_threshold_sweep.add_argument(
        "--noise-bounds",
        type=str,
        default="0,1,2,5,7,10,12",
    )
    drone_noisy_report_precision_threshold_sweep.add_argument(
        "--thresholds",
        type=str,
        default="0.05,0.1,0.2,0.3,0.5,0.7",
    )
    drone_noisy_report_precision_threshold_sweep.add_argument(
        "--fixed-threshold", type=float, default=0.20
    )
    drone_noisy_report_precision_threshold_sweep.add_argument(
        "--low-noise-threshold", type=float, default=0.30
    )
    drone_noisy_report_precision_threshold_sweep.add_argument(
        "--high-noise-threshold", type=float, default=0.05
    )
    drone_noisy_report_precision_threshold_sweep.add_argument(
        "--low-noise-reference", type=float, default=0.0
    )
    drone_noisy_report_precision_threshold_sweep.add_argument(
        "--boundary-high-noise", type=float, default=12.0
    )
    drone_noisy_report_precision_threshold_sweep.add_argument(
        "--calibration-low-noise",
        type=str,
        default="1,2",
    )
    drone_noisy_report_precision_threshold_sweep.add_argument(
        "--calibration-high-noise",
        type=str,
        default="10,12",
    )
    drone_noisy_report_precision_threshold_sweep.add_argument(
        "--train-episodes", type=int, default=40
    )
    drone_noisy_report_precision_threshold_sweep.add_argument(
        "--train-seed-start", type=int, default=31_000
    )
    drone_noisy_report_precision_threshold_sweep.add_argument(
        "--hidden", type=int, default=64
    )
    drone_noisy_report_precision_threshold_sweep.add_argument(
        "--max-iter", type=int, default=300
    )
    drone_noisy_report_precision_threshold_sweep.add_argument(
        "--speed", type=float, default=0.6
    )
    drone_noisy_report_precision_threshold_sweep.add_argument(
        "--report-delay", type=int, default=30
    )
    drone_noisy_report_precision_threshold_sweep.add_argument(
        "--max-steps", type=int, default=800
    )
    drone_noisy_report_precision_threshold_sweep.add_argument(
        "--kp", type=float, default=1.0
    )
    drone_noisy_report_precision_threshold_sweep.set_defaults(
        func=cmd_drone_noisy_report_precision_threshold_sweep
    )

    drone_noisy_report_precision_validation = (
        subparsers.add_parser(
            "drone-noisy-report-precision-validation-calibration",
            help=(
                "run leak-free validation-size and cutoff "
                "calibration"
            ),
        )
    )
    drone_noisy_report_precision_validation.add_argument(
        "--out",
        type=str,
        default="results/drone-noisy-report-precision-validation-calibration",
    )
    drone_noisy_report_precision_validation.add_argument(
        "--seeds",
        type=str,
        default=",".join(str(seed) for seed in range(120150, 120170)),
    )
    drone_noisy_report_precision_validation.add_argument(
        "--validation-seeds",
        type=str,
        default=",".join(str(seed) for seed in range(32000, 32256)),
    )
    drone_noisy_report_precision_validation.add_argument(
        "--starts",
        type=str,
        default="60,96,98,99",
    )
    drone_noisy_report_precision_validation.add_argument(
        "--noise-bounds",
        type=str,
        default="0,1,2,5,7,10,12",
    )
    drone_noisy_report_precision_validation.add_argument(
        "--threshold-grid",
        type=str,
        default="0.05,0.1,0.2,0.3,0.5,0.7",
    )
    drone_noisy_report_precision_validation.add_argument(
        "--fixed-threshold", type=float, default=0.20
    )
    drone_noisy_report_precision_validation.add_argument(
        "--validation-sizes",
        type=str,
        default="16,64,256",
    )
    drone_noisy_report_precision_validation.add_argument(
        "--small-validation-size", type=int, default=16
    )
    drone_noisy_report_precision_validation.add_argument(
        "--large-validation-size", type=int, default=256
    )
    drone_noisy_report_precision_validation.add_argument(
        "--selection-modes",
        type=str,
        default="grid,full_cutoff",
    )
    drone_noisy_report_precision_validation.add_argument(
        "--low-noise-reference", type=float, default=0.0
    )
    drone_noisy_report_precision_validation.add_argument(
        "--high-noise-references",
        type=str,
        default="10,12",
    )
    drone_noisy_report_precision_validation.add_argument(
        "--train-episodes", type=int, default=40
    )
    drone_noisy_report_precision_validation.add_argument(
        "--train-seed-start", type=int, default=31_000
    )
    drone_noisy_report_precision_validation.add_argument(
        "--hidden", type=int, default=64
    )
    drone_noisy_report_precision_validation.add_argument(
        "--max-iter", type=int, default=300
    )
    drone_noisy_report_precision_validation.add_argument(
        "--speed", type=float, default=0.6
    )
    drone_noisy_report_precision_validation.add_argument(
        "--report-delay", type=int, default=30
    )
    drone_noisy_report_precision_validation.add_argument(
        "--max-steps", type=int, default=800
    )
    drone_noisy_report_precision_validation.add_argument(
        "--kp", type=float, default=1.0
    )
    drone_noisy_report_precision_validation.set_defaults(
        func=cmd_drone_noisy_report_precision_validation
    )

    drone_crossing_swap = subparsers.add_parser(
        "drone-crossing-swap",
        help="run the two-drone crossing-swap separation task",
    )
    drone_crossing_swap.add_argument(
        "--out",
        type=str,
        default="results/drone-crossing-swap",
    )
    drone_crossing_swap.add_argument(
        "--seeds",
        type=str,
        default=",".join(str(seed) for seed in range(110150, 110170)),
    )
    drone_crossing_swap.add_argument(
        "--max-steps", type=int, default=1500
    )
    drone_crossing_swap.add_argument(
        "--separation-min", type=float, default=8.0
    )
    drone_crossing_swap.add_argument(
        "--kp", type=float, default=0.2
    )
    drone_crossing_swap.add_argument(
        "--kd", type=float, default=0.5
    )
    drone_crossing_swap.add_argument(
        "--avoid-radius", type=float, default=60.0
    )
    drone_crossing_swap.add_argument(
        "--repulsion", type=float, default=1.0
    )
    drone_crossing_swap.add_argument(
        "--side-gain", type=float, default=3.0
    )
    drone_crossing_swap.set_defaults(
        func=cmd_drone_crossing_swap
    )

    drone_crossing_swap_bc = subparsers.add_parser(
        "drone-crossing-swap-bc",
        help="run BC/DAgger on the crossing-swap separation task",
    )
    drone_crossing_swap_bc.add_argument(
        "--out",
        type=str,
        default="results/drone-crossing-swap-bc",
    )
    drone_crossing_swap_bc.add_argument(
        "--seeds",
        type=str,
        default=",".join(str(seed) for seed in range(110150, 110170)),
    )
    drone_crossing_swap_bc.add_argument(
        "--train-episodes", type=int, default=20
    )
    drone_crossing_swap_bc.add_argument(
        "--train-seed-start", type=int, default=31_000
    )
    drone_crossing_swap_bc.add_argument(
        "--dagger-rounds", type=int, default=2
    )
    drone_crossing_swap_bc.add_argument(
        "--dagger-episodes", type=int, default=20
    )
    drone_crossing_swap_bc.add_argument(
        "--hidden", type=int, default=64
    )
    drone_crossing_swap_bc.add_argument(
        "--max-iter", type=int, default=300
    )
    drone_crossing_swap_bc.set_defaults(
        func=cmd_drone_crossing_swap_bc
    )

    drone_crossing_swap_robustness = subparsers.add_parser(
        "drone-crossing-swap-robustness",
        help="run crossing-swap learned-policy geometry robustness",
    )
    drone_crossing_swap_robustness.add_argument(
        "--out",
        type=str,
        default="results/drone-crossing-swap-robustness",
    )
    drone_crossing_swap_robustness.add_argument(
        "--seeds",
        type=str,
        default=",".join(str(seed) for seed in range(130150, 130170)),
    )
    drone_crossing_swap_robustness.add_argument(
        "--train-episodes", type=int, default=20
    )
    drone_crossing_swap_robustness.add_argument(
        "--train-seed-start", type=int, default=31_000
    )
    drone_crossing_swap_robustness.add_argument(
        "--dagger-rounds", type=int, default=2
    )
    drone_crossing_swap_robustness.add_argument(
        "--dagger-episodes", type=int, default=20
    )
    drone_crossing_swap_robustness.add_argument(
        "--hidden", type=int, default=64
    )
    drone_crossing_swap_robustness.add_argument(
        "--max-iter", type=int, default=300
    )
    drone_crossing_swap_robustness.set_defaults(
        func=cmd_drone_crossing_swap_robustness
    )

    drone_crossing_swap_coverage = subparsers.add_parser(
        "drone-crossing-swap-coverage",
        help="run geometry-coverage DAgger for crossing-swap separation",
    )
    drone_crossing_swap_coverage.add_argument(
        "--out",
        type=str,
        default="results/drone-crossing-swap-coverage",
    )
    drone_crossing_swap_coverage.add_argument(
        "--seeds",
        type=str,
        default=",".join(str(seed) for seed in range(130150, 130170)),
    )
    drone_crossing_swap_coverage.add_argument(
        "--control-episodes", type=int, default=20
    )
    drone_crossing_swap_coverage.add_argument(
        "--coverage-episodes", type=int, default=48
    )
    drone_crossing_swap_coverage.add_argument(
        "--train-seed-start", type=int, default=31_000
    )
    drone_crossing_swap_coverage.add_argument(
        "--dagger-rounds", type=int, default=2
    )
    drone_crossing_swap_coverage.add_argument(
        "--hidden", type=int, default=64
    )
    drone_crossing_swap_coverage.add_argument(
        "--max-iter", type=int, default=300
    )
    drone_crossing_swap_coverage.set_defaults(
        func=cmd_drone_crossing_swap_coverage
    )

    drone_crossing_swap_local_bc = subparsers.add_parser(
        "drone-crossing-swap-local-bc",
        help=(
            "run factored local-observation BC/DAgger on "
            "crossing-swap"
        ),
    )
    drone_crossing_swap_local_bc.add_argument(
        "--out",
        type=str,
        default="results/drone-crossing-swap-local-bc",
    )
    drone_crossing_swap_local_bc.add_argument(
        "--seeds",
        type=str,
        default=",".join(str(seed) for seed in range(110150, 110170)),
    )
    drone_crossing_swap_local_bc.add_argument(
        "--train-episodes", type=int, default=20
    )
    drone_crossing_swap_local_bc.add_argument(
        "--train-seed-start", type=int, default=31_000
    )
    drone_crossing_swap_local_bc.add_argument(
        "--dagger-rounds", type=int, default=2
    )
    drone_crossing_swap_local_bc.add_argument(
        "--dagger-episodes", type=int, default=20
    )
    drone_crossing_swap_local_bc.add_argument(
        "--hidden", type=int, default=64
    )
    drone_crossing_swap_local_bc.add_argument(
        "--max-iter", type=int, default=300
    )
    drone_crossing_swap_local_bc.add_argument(
        "--sensor-range", type=float, default=60.0
    )
    drone_crossing_swap_local_bc.set_defaults(
        func=cmd_drone_crossing_swap_local_bc
    )

    drone_crossing_swap_local_robustness = (
        subparsers.add_parser(
            "drone-crossing-swap-local-robustness",
            help=(
                "run geometry-shift robustness for the local "
                "separation policy"
            ),
        )
    )
    drone_crossing_swap_local_robustness.add_argument(
        "--out",
        type=str,
        default="results/drone-crossing-swap-local-robustness",
    )
    drone_crossing_swap_local_robustness.add_argument(
        "--seeds",
        type=str,
        default=",".join(str(seed) for seed in range(130150, 130170)),
    )
    drone_crossing_swap_local_robustness.add_argument(
        "--train-episodes", type=int, default=20
    )
    drone_crossing_swap_local_robustness.add_argument(
        "--dagger-rounds", type=int, default=2
    )
    drone_crossing_swap_local_robustness.add_argument(
        "--dagger-episodes", type=int, default=20
    )
    drone_crossing_swap_local_robustness.add_argument(
        "--train-seed-start", type=int, default=31_000
    )
    drone_crossing_swap_local_robustness.add_argument(
        "--hidden", type=int, default=64
    )
    drone_crossing_swap_local_robustness.add_argument(
        "--max-iter", type=int, default=300
    )
    drone_crossing_swap_local_robustness.add_argument(
        "--sensor-range", type=float, default=60.0
    )
    drone_crossing_swap_local_robustness.set_defaults(
        func=cmd_drone_crossing_swap_local_robustness
    )

    drone_crossing_swap_sensor_sweep = subparsers.add_parser(
        "drone-crossing-swap-sensor-sweep",
        help=(
            "run local sensor-range sweep and transfer on "
            "crossing-swap"
        ),
    )
    drone_crossing_swap_sensor_sweep.add_argument(
        "--out",
        type=str,
        default="results/drone-crossing-swap-sensor-sweep",
    )
    drone_crossing_swap_sensor_sweep.add_argument(
        "--seeds",
        type=str,
        default=",".join(str(seed) for seed in range(140150, 140170)),
    )
    drone_crossing_swap_sensor_sweep.add_argument(
        "--sensor-ranges",
        type=str,
        default="20,40,60,80,100",
    )
    drone_crossing_swap_sensor_sweep.add_argument(
        "--transfer-source-range", type=float, default=60.0
    )
    drone_crossing_swap_sensor_sweep.add_argument(
        "--train-episodes", type=int, default=20
    )
    drone_crossing_swap_sensor_sweep.add_argument(
        "--dagger-rounds", type=int, default=2
    )
    drone_crossing_swap_sensor_sweep.add_argument(
        "--dagger-episodes", type=int, default=20
    )
    drone_crossing_swap_sensor_sweep.add_argument(
        "--train-seed-start", type=int, default=31_000
    )
    drone_crossing_swap_sensor_sweep.add_argument(
        "--hidden", type=int, default=64
    )
    drone_crossing_swap_sensor_sweep.add_argument(
        "--max-iter", type=int, default=300
    )
    drone_crossing_swap_sensor_sweep.set_defaults(
        func=cmd_drone_crossing_swap_sensor_sweep
    )

    drone_crossing_swap_range_augmented = subparsers.add_parser(
        "drone-crossing-swap-range-augmented",
        help=(
            "run range-augmented local BC/DAgger on "
            "crossing-swap"
        ),
    )
    drone_crossing_swap_range_augmented.add_argument(
        "--out",
        type=str,
        default="results/drone-crossing-swap-range-augmented",
    )
    drone_crossing_swap_range_augmented.add_argument(
        "--seeds",
        type=str,
        default=",".join(str(seed) for seed in range(150150, 150170)),
    )
    drone_crossing_swap_range_augmented.add_argument(
        "--sensor-ranges",
        type=str,
        default="20,40,60,80,100",
    )
    drone_crossing_swap_range_augmented.add_argument(
        "--control-sensor-range", type=float, default=60.0
    )
    drone_crossing_swap_range_augmented.add_argument(
        "--control-episodes", type=int, default=20
    )
    drone_crossing_swap_range_augmented.add_argument(
        "--augmented-episodes", type=int, default=25
    )
    drone_crossing_swap_range_augmented.add_argument(
        "--dagger-rounds", type=int, default=2
    )
    drone_crossing_swap_range_augmented.add_argument(
        "--train-seed-start", type=int, default=31_000
    )
    drone_crossing_swap_range_augmented.add_argument(
        "--hidden", type=int, default=64
    )
    drone_crossing_swap_range_augmented.add_argument(
        "--max-iter", type=int, default=300
    )
    drone_crossing_swap_range_augmented.set_defaults(
        func=cmd_drone_crossing_swap_range_augmented
    )

    drone_crossing_swap_geometry_range = subparsers.add_parser(
        "drone-crossing-swap-geometry-range",
        help=(
            "run combined geometry and sensor-range "
            "coverage DAgger on crossing-swap"
        ),
    )
    drone_crossing_swap_geometry_range.add_argument(
        "--out",
        type=str,
        default="results/drone-crossing-swap-geometry-range",
    )
    drone_crossing_swap_geometry_range.add_argument(
        "--seeds",
        type=str,
        default=",".join(
            str(seed) for seed in range(850150, 850170)
        ),
    )
    drone_crossing_swap_geometry_range.add_argument(
        "--sensor-ranges",
        type=str,
        default="20,40,60,80,100",
    )
    drone_crossing_swap_geometry_range.add_argument(
        "--eval-sensor-ranges",
        type=str,
        default="20,60,100",
    )
    drone_crossing_swap_geometry_range.add_argument(
        "--control-sensor-range", type=float, default=60.0
    )
    drone_crossing_swap_geometry_range.add_argument(
        "--control-episodes", type=int, default=20
    )
    drone_crossing_swap_geometry_range.add_argument(
        "--augmented-episodes", type=int, default=90
    )
    drone_crossing_swap_geometry_range.add_argument(
        "--dagger-rounds", type=int, default=2
    )
    drone_crossing_swap_geometry_range.add_argument(
        "--train-seed-start", type=int, default=31_000
    )
    drone_crossing_swap_geometry_range.add_argument(
        "--hidden", type=int, default=64
    )
    drone_crossing_swap_geometry_range.add_argument(
        "--max-iter", type=int, default=300
    )
    drone_crossing_swap_geometry_range.set_defaults(
        func=cmd_drone_crossing_swap_geometry_range
    )

    drone_crossing_swap_threshold_sweep = subparsers.add_parser(
        "drone-crossing-swap-threshold-sweep",
        help=(
            "run separation-threshold safety-margin sweep on "
            "crossing-swap"
        ),
    )
    drone_crossing_swap_threshold_sweep.add_argument(
        "--out",
        type=str,
        default="results/drone-crossing-swap-threshold-sweep",
    )
    drone_crossing_swap_threshold_sweep.add_argument(
        "--seeds",
        type=str,
        default=",".join(str(seed) for seed in range(160150, 160170)),
    )
    drone_crossing_swap_threshold_sweep.add_argument(
        "--thresholds",
        type=str,
        default="2,4,6,8,10,12",
    )
    drone_crossing_swap_threshold_sweep.add_argument(
        "--separation-min", type=float, default=8.0
    )
    drone_crossing_swap_threshold_sweep.add_argument(
        "--safety-margin-high", type=float, default=12.0
    )
    drone_crossing_swap_threshold_sweep.add_argument(
        "--train-episodes", type=int, default=20
    )
    drone_crossing_swap_threshold_sweep.add_argument(
        "--dagger-rounds", type=int, default=2
    )
    drone_crossing_swap_threshold_sweep.add_argument(
        "--dagger-episodes", type=int, default=20
    )
    drone_crossing_swap_threshold_sweep.add_argument(
        "--train-seed-start", type=int, default=31_000
    )
    drone_crossing_swap_threshold_sweep.add_argument(
        "--hidden", type=int, default=64
    )
    drone_crossing_swap_threshold_sweep.add_argument(
        "--max-iter", type=int, default=300
    )
    drone_crossing_swap_threshold_sweep.add_argument(
        "--sensor-range", type=float, default=60.0
    )
    drone_crossing_swap_threshold_sweep.set_defaults(
        func=cmd_drone_crossing_swap_threshold_sweep
    )

    drone_collision_swap = subparsers.add_parser(
        "drone-collision-swap",
        help="run the canonical collision-swap task",
    )
    drone_collision_swap.add_argument(
        "--out",
        type=str,
        default="results/drone-collision-swap",
    )
    drone_collision_swap.add_argument(
        "--seeds",
        type=str,
        default=",".join(str(seed) for seed in range(110150, 110170)),
    )
    drone_collision_swap.add_argument(
        "--max-steps", type=int, default=1500
    )
    drone_collision_swap.add_argument(
        "--collision-radius", type=float, default=1.0
    )
    drone_collision_swap.add_argument(
        "--kp", type=float, default=0.2
    )
    drone_collision_swap.add_argument(
        "--kd", type=float, default=0.5
    )
    drone_collision_swap.add_argument(
        "--avoid-radius", type=float, default=60.0
    )
    drone_collision_swap.add_argument(
        "--repulsion", type=float, default=1.0
    )
    drone_collision_swap.add_argument(
        "--side-gain", type=float, default=3.0
    )
    drone_collision_swap.set_defaults(
        func=cmd_drone_collision_swap
    )

    drone_collision_swap_radius_sweep = (
        subparsers.add_parser(
            "drone-collision-swap-radius-sweep",
            help="run canonical collision-radius sweep on crossing-swap",
        )
    )
    drone_collision_swap_radius_sweep.add_argument(
        "--out",
        type=str,
        default="results/drone-collision-swap-radius-sweep",
    )
    drone_collision_swap_radius_sweep.add_argument(
        "--seeds",
        type=str,
        default=",".join(str(seed) for seed in range(170150, 170170)),
    )
    drone_collision_swap_radius_sweep.add_argument(
        "--radii",
        type=str,
        default="0.25,0.5,1,2,5,8,10,12",
    )
    drone_collision_swap_radius_sweep.add_argument(
        "--base-collision-radius", type=float, default=1.0
    )
    drone_collision_swap_radius_sweep.add_argument(
        "--safety-margin-high", type=float, default=12.0
    )
    drone_collision_swap_radius_sweep.add_argument(
        "--train-episodes", type=int, default=20
    )
    drone_collision_swap_radius_sweep.add_argument(
        "--dagger-rounds", type=int, default=2
    )
    drone_collision_swap_radius_sweep.add_argument(
        "--dagger-episodes", type=int, default=20
    )
    drone_collision_swap_radius_sweep.add_argument(
        "--train-seed-start", type=int, default=31_000
    )
    drone_collision_swap_radius_sweep.add_argument(
        "--hidden", type=int, default=64
    )
    drone_collision_swap_radius_sweep.add_argument(
        "--max-iter", type=int, default=300
    )
    drone_collision_swap_radius_sweep.add_argument(
        "--sensor-range", type=float, default=60.0
    )
    drone_collision_swap_radius_sweep.set_defaults(
        func=cmd_drone_collision_swap_radius_sweep
    )

    drone_collision_crossing = subparsers.add_parser(
        "drone-collision-crossing",
        help="run the four-drone canonical collision crossing task",
    )
    drone_collision_crossing.add_argument(
        "--out",
        type=str,
        default="results/drone-collision-crossing",
    )
    drone_collision_crossing.add_argument(
        "--seeds",
        type=str,
        default=",".join(str(seed) for seed in range(200150, 200170)),
    )
    drone_collision_crossing.add_argument(
        "--max-steps", type=int, default=1500
    )
    drone_collision_crossing.add_argument(
        "--collision-radius", type=float, default=1.0
    )
    drone_collision_crossing.add_argument(
        "--kp", type=float, default=0.2
    )
    drone_collision_crossing.add_argument(
        "--kd", type=float, default=0.5
    )
    drone_collision_crossing.add_argument(
        "--avoid-radius", type=float, default=35.0
    )
    drone_collision_crossing.add_argument(
        "--repulsion", type=float, default=3.0
    )
    drone_collision_crossing.add_argument(
        "--side-gain", type=float, default=4.0
    )
    drone_collision_crossing.set_defaults(
        func=cmd_drone_collision_crossing
    )

    drone_corridor_swap = subparsers.add_parser(
        "drone-corridor-swap",
        help="run the four-drone corridor-swap collision task",
    )
    drone_corridor_swap.add_argument(
        "--out",
        type=str,
        default="results/drone-corridor-swap",
    )
    drone_corridor_swap.add_argument(
        "--seeds",
        type=str,
        default=",".join(str(seed) for seed in range(250150, 250170)),
    )
    drone_corridor_swap.add_argument(
        "--max-steps", type=int, default=1500
    )
    drone_corridor_swap.add_argument(
        "--collision-radius", type=float, default=1.0
    )
    drone_corridor_swap.add_argument(
        "--kp", type=float, default=0.2
    )
    drone_corridor_swap.add_argument(
        "--kd", type=float, default=0.5
    )
    drone_corridor_swap.add_argument(
        "--avoid-radius", type=float, default=25.0
    )
    drone_corridor_swap.add_argument(
        "--repulsion", type=float, default=4.0
    )
    drone_corridor_swap.add_argument(
        "--side-gain", type=float, default=4.0
    )
    drone_corridor_swap.add_argument(
        "--settle-radius", type=float, default=5.0
    )
    drone_corridor_swap.set_defaults(
        func=cmd_drone_corridor_swap
    )

    drone_corridor_swap_local_bc = subparsers.add_parser(
        "drone-corridor-swap-local-bc",
        help=(
            "run shared local-view BC/DAgger on "
            "four-drone corridor swap"
        ),
    )
    drone_corridor_swap_local_bc.add_argument(
        "--out",
        type=str,
        default="results/drone-corridor-swap-local-bc",
    )
    drone_corridor_swap_local_bc.add_argument(
        "--seeds",
        type=str,
        default=",".join(str(seed) for seed in range(270150, 270170)),
    )
    drone_corridor_swap_local_bc.add_argument(
        "--train-episodes", type=int, default=20
    )
    drone_corridor_swap_local_bc.add_argument(
        "--train-seed-start", type=int, default=31_000
    )
    drone_corridor_swap_local_bc.add_argument(
        "--dagger-rounds", type=int, default=2
    )
    drone_corridor_swap_local_bc.add_argument(
        "--dagger-episodes", type=int, default=20
    )
    drone_corridor_swap_local_bc.add_argument(
        "--hidden", type=int, default=64
    )
    drone_corridor_swap_local_bc.add_argument(
        "--max-iter", type=int, default=300
    )
    drone_corridor_swap_local_bc.add_argument(
        "--sensor-range", type=float, default=60.0
    )
    drone_corridor_swap_local_bc.add_argument(
        "--teacher-settle-radius", type=float, default=7.0
    )
    drone_corridor_swap_local_bc.set_defaults(
        func=cmd_drone_corridor_swap_local_bc
    )

    drone_corridor_swap_robustness = subparsers.add_parser(
        "drone-corridor-swap-robustness",
        help=(
            "run geometry-shift robustness for the corridor "
            "local policy"
        ),
    )
    drone_corridor_swap_robustness.add_argument(
        "--out",
        type=str,
        default="results/drone-corridor-swap-robustness",
    )
    drone_corridor_swap_robustness.add_argument(
        "--seeds",
        type=str,
        default=",".join(str(seed) for seed in range(290150, 290170)),
    )
    drone_corridor_swap_robustness.add_argument(
        "--train-episodes", type=int, default=20
    )
    drone_corridor_swap_robustness.add_argument(
        "--train-seed-start", type=int, default=31_000
    )
    drone_corridor_swap_robustness.add_argument(
        "--dagger-rounds", type=int, default=2
    )
    drone_corridor_swap_robustness.add_argument(
        "--dagger-episodes", type=int, default=20
    )
    drone_corridor_swap_robustness.add_argument(
        "--hidden", type=int, default=64
    )
    drone_corridor_swap_robustness.add_argument(
        "--max-iter", type=int, default=300
    )
    drone_corridor_swap_robustness.add_argument(
        "--sensor-range", type=float, default=60.0
    )
    drone_corridor_swap_robustness.add_argument(
        "--teacher-settle-radius", type=float, default=7.0
    )
    drone_corridor_swap_robustness.set_defaults(
        func=cmd_drone_corridor_swap_robustness
    )

    drone_corridor_swap_coverage = subparsers.add_parser(
        "drone-corridor-swap-coverage",
        help=(
            "run geometry-coverage DAgger for the corridor "
            "local policy"
        ),
    )
    drone_corridor_swap_coverage.add_argument(
        "--out",
        type=str,
        default="results/drone-corridor-swap-coverage",
    )
    drone_corridor_swap_coverage.add_argument(
        "--seeds",
        type=str,
        default=",".join(
            str(seed) for seed in range(310150, 310170)
        ),
    )
    drone_corridor_swap_coverage.add_argument(
        "--control-episodes", type=int, default=20
    )
    drone_corridor_swap_coverage.add_argument(
        "--coverage-episodes", type=int, default=48
    )
    drone_corridor_swap_coverage.add_argument(
        "--train-seed-start", type=int, default=31_000
    )
    drone_corridor_swap_coverage.add_argument(
        "--dagger-rounds", type=int, default=2
    )
    drone_corridor_swap_coverage.add_argument(
        "--hidden", type=int, default=64
    )
    drone_corridor_swap_coverage.add_argument(
        "--max-iter", type=int, default=300
    )
    drone_corridor_swap_coverage.add_argument(
        "--sensor-range", type=float, default=60.0
    )
    drone_corridor_swap_coverage.add_argument(
        "--teacher-settle-radius", type=float, default=7.0
    )
    drone_corridor_swap_coverage.set_defaults(
        func=cmd_drone_corridor_swap_coverage
    )

    drone_formation_convoy = subparsers.add_parser(
        "drone-formation-convoy",
        help=(
            "run four-drone formation convoy corridor "
            "task audit"
        ),
    )
    drone_formation_convoy.add_argument(
        "--out",
        type=str,
        default="results/drone-formation-convoy",
    )
    drone_formation_convoy.add_argument(
        "--seeds",
        type=str,
        default=",".join(
            str(seed) for seed in range(340150, 340170)
        ),
    )
    drone_formation_convoy.add_argument(
        "--max-steps", type=int, default=1500
    )
    drone_formation_convoy.add_argument(
        "--collision-radius", type=float, default=1.0
    )
    drone_formation_convoy.add_argument(
        "--formation-radius-max", type=float, default=11.0
    )
    drone_formation_convoy.add_argument(
        "--corridor-half-width", type=float, default=20.0
    )
    drone_formation_convoy.add_argument(
        "--kp", type=float, default=0.2
    )
    drone_formation_convoy.add_argument(
        "--kd", type=float, default=0.5
    )
    drone_formation_convoy.add_argument(
        "--rotation-steps", type=int, default=420
    )
    drone_formation_convoy.add_argument(
        "--avoid-radius", type=float, default=25.0
    )
    drone_formation_convoy.add_argument(
        "--repulsion", type=float, default=4.0
    )
    drone_formation_convoy.add_argument(
        "--side-gain", type=float, default=4.0
    )
    drone_formation_convoy.add_argument(
        "--settle-radius", type=float, default=5.0
    )
    drone_formation_convoy.set_defaults(
        func=cmd_drone_formation_convoy
    )

    drone_formation_convoy_local_bc = subparsers.add_parser(
        "drone-formation-convoy-local-bc",
        help=(
            "run shared local-view BC/DAgger on the "
            "formation convoy corridor task"
        ),
    )
    drone_formation_convoy_local_bc.add_argument(
        "--out",
        type=str,
        default=(
            "results/drone-formation-convoy-local-bc"
        ),
    )
    drone_formation_convoy_local_bc.add_argument(
        "--seeds",
        type=str,
        default=",".join(
            str(seed) for seed in range(360150, 360170)
        ),
    )
    drone_formation_convoy_local_bc.add_argument(
        "--train-episodes", type=int, default=20
    )
    drone_formation_convoy_local_bc.add_argument(
        "--train-seed-start", type=int, default=31_000
    )
    drone_formation_convoy_local_bc.add_argument(
        "--dagger-rounds", type=int, default=2
    )
    drone_formation_convoy_local_bc.add_argument(
        "--dagger-episodes", type=int, default=20
    )
    drone_formation_convoy_local_bc.add_argument(
        "--hidden", type=int, default=64
    )
    drone_formation_convoy_local_bc.add_argument(
        "--max-iter", type=int, default=300
    )
    drone_formation_convoy_local_bc.add_argument(
        "--sensor-range", type=float, default=60.0
    )
    drone_formation_convoy_local_bc.set_defaults(
        func=cmd_drone_formation_convoy_local_bc
    )

    drone_formation_convoy_robustness = subparsers.add_parser(
        "drone-formation-convoy-robustness",
        help=(
            "run geometry-shift robustness for the formation "
            "convoy local policy"
        ),
    )
    drone_formation_convoy_robustness.add_argument(
        "--out",
        type=str,
        default=(
            "results/drone-formation-convoy-robustness"
        ),
    )
    drone_formation_convoy_robustness.add_argument(
        "--seeds",
        type=str,
        default=",".join(
            str(seed) for seed in range(380150, 380170)
        ),
    )
    drone_formation_convoy_robustness.add_argument(
        "--train-episodes", type=int, default=20
    )
    drone_formation_convoy_robustness.add_argument(
        "--train-seed-start", type=int, default=31_000
    )
    drone_formation_convoy_robustness.add_argument(
        "--dagger-rounds", type=int, default=2
    )
    drone_formation_convoy_robustness.add_argument(
        "--dagger-episodes", type=int, default=20
    )
    drone_formation_convoy_robustness.add_argument(
        "--hidden", type=int, default=64
    )
    drone_formation_convoy_robustness.add_argument(
        "--max-iter", type=int, default=300
    )
    drone_formation_convoy_robustness.add_argument(
        "--sensor-range", type=float, default=60.0
    )
    drone_formation_convoy_robustness.add_argument(
        "--max-steps", type=int, default=1500
    )
    drone_formation_convoy_robustness.add_argument(
        "--rotation-steps", type=int, default=420
    )
    drone_formation_convoy_robustness.set_defaults(
        func=cmd_drone_formation_convoy_robustness
    )

    drone_formation_convoy_coverage = subparsers.add_parser(
        "drone-formation-convoy-coverage",
        help=(
            "run travel-span coverage DAgger for the "
            "formation convoy local policy"
        ),
    )
    drone_formation_convoy_coverage.add_argument(
        "--out",
        type=str,
        default=(
            "results/drone-formation-convoy-coverage"
        ),
    )
    drone_formation_convoy_coverage.add_argument(
        "--seeds",
        type=str,
        default=",".join(
            str(seed) for seed in range(400150, 400170)
        ),
    )
    drone_formation_convoy_coverage.add_argument(
        "--control-episodes", type=int, default=20
    )
    drone_formation_convoy_coverage.add_argument(
        "--coverage-episodes", type=int, default=48
    )
    drone_formation_convoy_coverage.add_argument(
        "--train-seed-start", type=int, default=31_000
    )
    drone_formation_convoy_coverage.add_argument(
        "--dagger-rounds", type=int, default=2
    )
    drone_formation_convoy_coverage.add_argument(
        "--hidden", type=int, default=64
    )
    drone_formation_convoy_coverage.add_argument(
        "--max-iter", type=int, default=300
    )
    drone_formation_convoy_coverage.add_argument(
        "--sensor-range", type=float, default=60.0
    )
    drone_formation_convoy_coverage.set_defaults(
        func=cmd_drone_formation_convoy_coverage
    )

    drone_formation_convoy_noise = subparsers.add_parser(
        "drone-formation-convoy-noise",
        help=(
            "run local observation-noise robustness for "
            "the formation convoy policy"
        ),
    )
    drone_formation_convoy_noise.add_argument(
        "--out",
        type=str,
        default=(
            "results/drone-formation-convoy-noise"
        ),
    )
    drone_formation_convoy_noise.add_argument(
        "--seeds",
        type=str,
        default=",".join(
            str(seed) for seed in range(420150, 420170)
        ),
    )
    drone_formation_convoy_noise.add_argument(
        "--clean-episodes", type=int, default=20
    )
    drone_formation_convoy_noise.add_argument(
        "--noisy-episodes", type=int, default=48
    )
    drone_formation_convoy_noise.add_argument(
        "--train-seed-start", type=int, default=31_000
    )
    drone_formation_convoy_noise.add_argument(
        "--dagger-rounds", type=int, default=2
    )
    drone_formation_convoy_noise.add_argument(
        "--hidden", type=int, default=64
    )
    drone_formation_convoy_noise.add_argument(
        "--max-iter", type=int, default=300
    )
    drone_formation_convoy_noise.add_argument(
        "--sensor-range", type=float, default=60.0
    )
    drone_formation_convoy_noise.add_argument(
        "--train-noise-levels",
        type=str,
        default="0.0,0.05,0.1,0.2",
    )
    drone_formation_convoy_noise.add_argument(
        "--eval-noise-levels",
        type=str,
        default="0.0,0.02,0.05,0.1,0.2",
    )
    drone_formation_convoy_noise.set_defaults(
        func=cmd_drone_formation_convoy_noise
    )

    drone_formation_convoy_noise_history = subparsers.add_parser(
        "drone-formation-convoy-noise-history",
        help=(
            "run fixed-window history filtering under "
            "local observation noise"
        ),
    )
    drone_formation_convoy_noise_history.add_argument(
        "--out",
        type=str,
        default=(
            "results/drone-formation-convoy-noise-history"
        ),
    )
    drone_formation_convoy_noise_history.add_argument(
        "--seeds",
        type=str,
        default=",".join(
            str(seed) for seed in range(440150, 440170)
        ),
    )
    drone_formation_convoy_noise_history.add_argument(
        "--train-episodes", type=int, default=48
    )
    drone_formation_convoy_noise_history.add_argument(
        "--train-seed-start", type=int, default=31_000
    )
    drone_formation_convoy_noise_history.add_argument(
        "--dagger-rounds", type=int, default=2
    )
    drone_formation_convoy_noise_history.add_argument(
        "--hidden", type=int, default=64
    )
    drone_formation_convoy_noise_history.add_argument(
        "--max-iter", type=int, default=300
    )
    drone_formation_convoy_noise_history.add_argument(
        "--sensor-range", type=float, default=60.0
    )
    drone_formation_convoy_noise_history.add_argument(
        "--window", type=int, default=4
    )
    drone_formation_convoy_noise_history.add_argument(
        "--train-noise-levels",
        type=str,
        default="0.0,0.05,0.1,0.2",
    )
    drone_formation_convoy_noise_history.add_argument(
        "--eval-noise-levels",
        type=str,
        default="0.0,0.02,0.05,0.1,0.2",
    )
    drone_formation_convoy_noise_history.set_defaults(
        func=cmd_drone_formation_convoy_noise_history
    )

    drone_formation_convoy_delay = subparsers.add_parser(
        "drone-formation-convoy-delay",
        help=(
            "run actuation-delay sweep for the formation "
            "convoy policy"
        ),
    )
    drone_formation_convoy_delay.add_argument(
        "--out",
        type=str,
        default=(
            "results/drone-formation-convoy-delay"
        ),
    )
    drone_formation_convoy_delay.add_argument(
        "--seeds",
        type=str,
        default=",".join(
            str(seed) for seed in range(460150, 460170)
        ),
    )
    drone_formation_convoy_delay.add_argument(
        "--delays",
        type=str,
        default="0,1,2,3,5,8,10,12,15,20,25,30",
    )
    drone_formation_convoy_delay.add_argument(
        "--train-episodes", type=int, default=20
    )
    drone_formation_convoy_delay.add_argument(
        "--train-seed-start", type=int, default=31_000
    )
    drone_formation_convoy_delay.add_argument(
        "--dagger-rounds", type=int, default=2
    )
    drone_formation_convoy_delay.add_argument(
        "--hidden", type=int, default=64
    )
    drone_formation_convoy_delay.add_argument(
        "--max-iter", type=int, default=300
    )
    drone_formation_convoy_delay.add_argument(
        "--sensor-range", type=float, default=60.0
    )
    drone_formation_convoy_delay.add_argument(
        "--max-steps", type=int, default=1500
    )
    drone_formation_convoy_delay.add_argument(
        "--rotation-steps", type=int, default=420
    )
    drone_formation_convoy_delay.add_argument(
        "--replay-delay", type=int, default=20
    )
    drone_formation_convoy_delay.set_defaults(
        func=cmd_drone_formation_convoy_delay
    )

    drone_moving_formation = subparsers.add_parser(
        "drone-moving-formation",
        help=(
            "run four-drone moving-formation convoy "
            "task audit"
        ),
    )
    drone_moving_formation.add_argument(
        "--out",
        type=str,
        default="results/drone-moving-formation",
    )
    drone_moving_formation.add_argument(
        "--seeds",
        type=str,
        default=",".join(
            str(seed) for seed in range(490150, 490170)
        ),
    )
    drone_moving_formation.add_argument(
        "--max-steps", type=int, default=1500
    )
    drone_moving_formation.add_argument(
        "--collision-radius", type=float, default=1.0
    )
    drone_moving_formation.add_argument(
        "--target-center-x", type=float, default=60.0
    )
    drone_moving_formation.add_argument(
        "--target-vx", type=float, default=0.6
    )
    drone_moving_formation.add_argument(
        "--target-vy", type=float, default=0.0
    )
    drone_moving_formation.add_argument(
        "--formation-radius-max", type=float, default=11.0
    )
    drone_moving_formation.add_argument(
        "--corridor-half-width", type=float, default=20.0
    )
    drone_moving_formation.add_argument(
        "--kp", type=float, default=0.2
    )
    drone_moving_formation.add_argument(
        "--kd", type=float, default=0.5
    )
    drone_moving_formation.add_argument(
        "--rotation-steps", type=int, default=420
    )
    drone_moving_formation.add_argument(
        "--avoid-radius", type=float, default=25.0
    )
    drone_moving_formation.add_argument(
        "--repulsion", type=float, default=4.0
    )
    drone_moving_formation.add_argument(
        "--side-gain", type=float, default=4.0
    )
    drone_moving_formation.add_argument(
        "--settle-radius", type=float, default=5.0
    )
    drone_moving_formation.set_defaults(
        func=cmd_drone_moving_formation
    )

    drone_moving_formation_local_bc = subparsers.add_parser(
        "drone-moving-formation-local-bc",
        help=(
            "run shared local-view BC/DAgger on the "
            "moving-formation convoy task"
        ),
    )
    drone_moving_formation_local_bc.add_argument(
        "--out",
        type=str,
        default=(
            "results/drone-moving-formation-local-bc"
        ),
    )
    drone_moving_formation_local_bc.add_argument(
        "--seeds",
        type=str,
        default=",".join(
            str(seed) for seed in range(510150, 510170)
        ),
    )
    drone_moving_formation_local_bc.add_argument(
        "--train-episodes", type=int, default=20
    )
    drone_moving_formation_local_bc.add_argument(
        "--train-seed-start", type=int, default=31_000
    )
    drone_moving_formation_local_bc.add_argument(
        "--dagger-rounds", type=int, default=2
    )
    drone_moving_formation_local_bc.add_argument(
        "--dagger-episodes", type=int, default=20
    )
    drone_moving_formation_local_bc.add_argument(
        "--hidden", type=int, default=64
    )
    drone_moving_formation_local_bc.add_argument(
        "--max-iter", type=int, default=300
    )
    drone_moving_formation_local_bc.add_argument(
        "--sensor-range", type=float, default=60.0
    )
    drone_moving_formation_local_bc.set_defaults(
        func=cmd_drone_moving_formation_local_bc
    )

    drone_moving_formation_robustness = subparsers.add_parser(
        "drone-moving-formation-robustness",
        help=(
            "run geometry and target-velocity robustness for "
            "the moving-formation local policy"
        ),
    )
    drone_moving_formation_robustness.add_argument(
        "--out",
        type=str,
        default=(
            "results/drone-moving-formation-robustness"
        ),
    )
    drone_moving_formation_robustness.add_argument(
        "--seeds",
        type=str,
        default=",".join(
            str(seed) for seed in range(530150, 530170)
        ),
    )
    drone_moving_formation_robustness.add_argument(
        "--train-episodes", type=int, default=20
    )
    drone_moving_formation_robustness.add_argument(
        "--train-seed-start", type=int, default=31_000
    )
    drone_moving_formation_robustness.add_argument(
        "--dagger-rounds", type=int, default=2
    )
    drone_moving_formation_robustness.add_argument(
        "--dagger-episodes", type=int, default=20
    )
    drone_moving_formation_robustness.add_argument(
        "--hidden", type=int, default=64
    )
    drone_moving_formation_robustness.add_argument(
        "--max-iter", type=int, default=300
    )
    drone_moving_formation_robustness.add_argument(
        "--sensor-range", type=float, default=60.0
    )
    drone_moving_formation_robustness.add_argument(
        "--max-steps", type=int, default=1500
    )
    drone_moving_formation_robustness.add_argument(
        "--rotation-steps", type=int, default=420
    )
    drone_moving_formation_robustness.set_defaults(
        func=cmd_drone_moving_formation_robustness
    )

    drone_moving_formation_coverage = subparsers.add_parser(
        "drone-moving-formation-coverage",
        help=(
            "run geometry and target-velocity coverage DAgger "
            "for the moving-formation local policy"
        ),
    )
    drone_moving_formation_coverage.add_argument(
        "--out",
        type=str,
        default=(
            "results/drone-moving-formation-coverage"
        ),
    )
    drone_moving_formation_coverage.add_argument(
        "--seeds",
        type=str,
        default=",".join(
            str(seed) for seed in range(550150, 550170)
        ),
    )
    drone_moving_formation_coverage.add_argument(
        "--control-episodes", type=int, default=20
    )
    drone_moving_formation_coverage.add_argument(
        "--coverage-episodes", type=int, default=66
    )
    drone_moving_formation_coverage.add_argument(
        "--train-seed-start", type=int, default=31_000
    )
    drone_moving_formation_coverage.add_argument(
        "--dagger-rounds", type=int, default=2
    )
    drone_moving_formation_coverage.add_argument(
        "--hidden", type=int, default=64
    )
    drone_moving_formation_coverage.add_argument(
        "--max-iter", type=int, default=300
    )
    drone_moving_formation_coverage.add_argument(
        "--sensor-range", type=float, default=60.0
    )
    drone_moving_formation_coverage.add_argument(
        "--max-steps", type=int, default=1500
    )
    drone_moving_formation_coverage.add_argument(
        "--rotation-steps", type=int, default=420
    )
    drone_moving_formation_coverage.set_defaults(
        func=cmd_drone_moving_formation_coverage
    )

    drone_moving_formation_noise = subparsers.add_parser(
        "drone-moving-formation-noise",
        help=(
            "run local observation-noise robustness for "
            "the moving-formation policy"
        ),
    )
    drone_moving_formation_noise.add_argument(
        "--out",
        type=str,
        default=(
            "results/drone-moving-formation-noise"
        ),
    )
    drone_moving_formation_noise.add_argument(
        "--seeds",
        type=str,
        default=",".join(
            str(seed) for seed in range(570150, 570170)
        ),
    )
    drone_moving_formation_noise.add_argument(
        "--clean-episodes", type=int, default=20
    )
    drone_moving_formation_noise.add_argument(
        "--noisy-episodes", type=int, default=48
    )
    drone_moving_formation_noise.add_argument(
        "--train-seed-start", type=int, default=31_000
    )
    drone_moving_formation_noise.add_argument(
        "--dagger-rounds", type=int, default=2
    )
    drone_moving_formation_noise.add_argument(
        "--hidden", type=int, default=64
    )
    drone_moving_formation_noise.add_argument(
        "--max-iter", type=int, default=300
    )
    drone_moving_formation_noise.add_argument(
        "--sensor-range", type=float, default=60.0
    )
    drone_moving_formation_noise.add_argument(
        "--train-noise-levels",
        type=str,
        default="0.0,0.05,0.1,0.2",
    )
    drone_moving_formation_noise.add_argument(
        "--eval-noise-levels",
        type=str,
        default="0.0,0.02,0.05,0.1,0.2",
    )
    drone_moving_formation_noise.set_defaults(
        func=cmd_drone_moving_formation_noise
    )

    drone_moving_formation_delay = subparsers.add_parser(
        "drone-moving-formation-delay",
        help=(
            "run actuation-delay sweep for the moving-formation "
            "policy"
        ),
    )
    drone_moving_formation_delay.add_argument(
        "--out",
        type=str,
        default=(
            "results/drone-moving-formation-delay"
        ),
    )
    drone_moving_formation_delay.add_argument(
        "--seeds",
        type=str,
        default=",".join(
            str(seed) for seed in range(590150, 590170)
        ),
    )
    drone_moving_formation_delay.add_argument(
        "--delays",
        type=str,
        default="0,1,2,3,5,8,10,12,15,20,25,30",
    )
    drone_moving_formation_delay.add_argument(
        "--train-episodes", type=int, default=20
    )
    drone_moving_formation_delay.add_argument(
        "--train-seed-start", type=int, default=31_000
    )
    drone_moving_formation_delay.add_argument(
        "--dagger-rounds", type=int, default=2
    )
    drone_moving_formation_delay.add_argument(
        "--dagger-episodes", type=int, default=20
    )
    drone_moving_formation_delay.add_argument(
        "--hidden", type=int, default=64
    )
    drone_moving_formation_delay.add_argument(
        "--max-iter", type=int, default=300
    )
    drone_moving_formation_delay.add_argument(
        "--sensor-range", type=float, default=60.0
    )
    drone_moving_formation_delay.add_argument(
        "--max-steps", type=int, default=1500
    )
    drone_moving_formation_delay.add_argument(
        "--rotation-steps", type=int, default=420
    )
    drone_moving_formation_delay.add_argument(
        "--replay-delay", type=int, default=20
    )
    drone_moving_formation_delay.set_defaults(
        func=cmd_drone_moving_formation_delay
    )

    drone_moving_formation_delay_coverage = subparsers.add_parser(
        "drone-moving-formation-delay-coverage",
        help=(
            "run delay-augmented DAgger for the moving-formation "
            "local policy"
        ),
    )
    drone_moving_formation_delay_coverage.add_argument(
        "--out",
        type=str,
        default=(
            "results/drone-moving-formation-delay-coverage"
        ),
    )
    drone_moving_formation_delay_coverage.add_argument(
        "--seeds",
        type=str,
        default=",".join(
            str(seed) for seed in range(610150, 610170)
        ),
    )
    drone_moving_formation_delay_coverage.add_argument(
        "--delays",
        type=str,
        default="0,1,2,3,5,8,10,12,15,20,25,30",
    )
    drone_moving_formation_delay_coverage.add_argument(
        "--train-delays",
        type=str,
        default="0,2,8,12,20",
    )
    drone_moving_formation_delay_coverage.add_argument(
        "--control-episodes", type=int, default=20
    )
    drone_moving_formation_delay_coverage.add_argument(
        "--delay-episodes", type=int, default=50
    )
    drone_moving_formation_delay_coverage.add_argument(
        "--train-seed-start", type=int, default=31_000
    )
    drone_moving_formation_delay_coverage.add_argument(
        "--dagger-rounds", type=int, default=2
    )
    drone_moving_formation_delay_coverage.add_argument(
        "--hidden", type=int, default=64
    )
    drone_moving_formation_delay_coverage.add_argument(
        "--max-iter", type=int, default=300
    )
    drone_moving_formation_delay_coverage.add_argument(
        "--sensor-range", type=float, default=60.0
    )
    drone_moving_formation_delay_coverage.add_argument(
        "--max-steps", type=int, default=1500
    )
    drone_moving_formation_delay_coverage.add_argument(
        "--rotation-steps", type=int, default=420
    )
    drone_moving_formation_delay_coverage.add_argument(
        "--replay-delay", type=int, default=20
    )
    drone_moving_formation_delay_coverage.set_defaults(
        func=cmd_drone_moving_formation_delay_coverage
    )

    drone_moving_formation_velocity = subparsers.add_parser(
        "drone-moving-formation-velocity",
        help=(
            "run velocity-aware observation vs local-view "
            "moving-formation extrapolation"
        ),
    )
    drone_moving_formation_velocity.add_argument(
        "--out",
        type=str,
        default=(
            "results/drone-moving-formation-velocity"
        ),
    )
    drone_moving_formation_velocity.add_argument(
        "--seeds",
        type=str,
        default=",".join(
            str(seed) for seed in range(650150, 650170)
        ),
    )
    drone_moving_formation_velocity.add_argument(
        "--train-episodes", type=int, default=66
    )
    drone_moving_formation_velocity.add_argument(
        "--train-seed-start", type=int, default=31_000
    )
    drone_moving_formation_velocity.add_argument(
        "--dagger-rounds", type=int, default=2
    )
    drone_moving_formation_velocity.add_argument(
        "--hidden", type=int, default=64
    )
    drone_moving_formation_velocity.add_argument(
        "--max-iter", type=int, default=300
    )
    drone_moving_formation_velocity.add_argument(
        "--sensor-range", type=float, default=60.0
    )
    drone_moving_formation_velocity.add_argument(
        "--max-steps", type=int, default=1500
    )
    drone_moving_formation_velocity.add_argument(
        "--rotation-steps", type=int, default=420
    )
    drone_moving_formation_velocity.set_defaults(
        func=cmd_drone_moving_formation_velocity
    )

    drone_moving_formation_velocity_coverage = (
        subparsers.add_parser(
            "drone-moving-formation-velocity-coverage",
            help=(
                "run extrapolation-velocity coverage DAgger "
                "for the moving-formation policy"
            ),
        )
    )
    drone_moving_formation_velocity_coverage.add_argument(
        "--out",
        type=str,
        default=(
            "results/drone-moving-formation-velocity-coverage"
        ),
    )
    drone_moving_formation_velocity_coverage.add_argument(
        "--seeds",
        type=str,
        default=",".join(
            str(seed) for seed in range(670150, 670170)
        ),
    )
    drone_moving_formation_velocity_coverage.add_argument(
        "--control-episodes", type=int, default=66
    )
    drone_moving_formation_velocity_coverage.add_argument(
        "--coverage-episodes", type=int, default=75
    )
    drone_moving_formation_velocity_coverage.add_argument(
        "--train-seed-start", type=int, default=31_000
    )
    drone_moving_formation_velocity_coverage.add_argument(
        "--dagger-rounds", type=int, default=2
    )
    drone_moving_formation_velocity_coverage.add_argument(
        "--hidden", type=int, default=64
    )
    drone_moving_formation_velocity_coverage.add_argument(
        "--max-iter", type=int, default=300
    )
    drone_moving_formation_velocity_coverage.add_argument(
        "--sensor-range", type=float, default=60.0
    )
    drone_moving_formation_velocity_coverage.add_argument(
        "--max-steps", type=int, default=1500
    )
    drone_moving_formation_velocity_coverage.add_argument(
        "--rotation-steps", type=int, default=420
    )
    drone_moving_formation_velocity_coverage.set_defaults(
        func=cmd_drone_moving_formation_velocity_coverage
    )

    drone_moving_formation_noise_coverage = (
        subparsers.add_parser(
            "drone-moving-formation-noise-coverage",
            help=(
                "run noise-augmented extrapolation-velocity "
                "coverage DAgger for moving formation"
            ),
        )
    )
    drone_moving_formation_noise_coverage.add_argument(
        "--out",
        type=str,
        default=(
            "results/drone-moving-formation-noise-coverage"
        ),
    )
    drone_moving_formation_noise_coverage.add_argument(
        "--seeds",
        type=str,
        default=",".join(
            str(seed) for seed in range(690150, 690170)
        ),
    )
    drone_moving_formation_noise_coverage.add_argument(
        "--control-episodes", type=int, default=60
    )
    drone_moving_formation_noise_coverage.add_argument(
        "--noise-episodes", type=int, default=60
    )
    drone_moving_formation_noise_coverage.add_argument(
        "--train-seed-start", type=int, default=31_000
    )
    drone_moving_formation_noise_coverage.add_argument(
        "--dagger-rounds", type=int, default=2
    )
    drone_moving_formation_noise_coverage.add_argument(
        "--hidden", type=int, default=64
    )
    drone_moving_formation_noise_coverage.add_argument(
        "--max-iter", type=int, default=300
    )
    drone_moving_formation_noise_coverage.add_argument(
        "--sensor-range", type=float, default=60.0
    )
    drone_moving_formation_noise_coverage.add_argument(
        "--train-noise-levels",
        type=str,
        default="0.0,0.05,0.1,0.2",
    )
    drone_moving_formation_noise_coverage.add_argument(
        "--eval-noise-levels",
        type=str,
        default="0.0,0.05,0.1,0.2",
    )
    drone_moving_formation_noise_coverage.add_argument(
        "--max-steps", type=int, default=1500
    )
    drone_moving_formation_noise_coverage.add_argument(
        "--rotation-steps", type=int, default=420
    )
    drone_moving_formation_noise_coverage.set_defaults(
        func=cmd_drone_moving_formation_noise_coverage
    )

    drone_moving_formation_flight_log = subparsers.add_parser(
        "drone-moving-formation-flight-log",
        help=(
            "run offline recovery-flight-log BC for "
            "moving formation"
        ),
    )
    drone_moving_formation_flight_log.add_argument(
        "--out",
        type=str,
        default=(
            "results/drone-moving-formation-flight-log"
        ),
    )
    drone_moving_formation_flight_log.add_argument(
        "--seeds",
        type=str,
        default=",".join(
            str(seed) for seed in range(730150, 730170)
        ),
    )
    drone_moving_formation_flight_log.add_argument(
        "--clean-episodes", type=int, default=30
    )
    drone_moving_formation_flight_log.add_argument(
        "--matched-clean-episodes",
        type=int,
        default=43,
    )
    drone_moving_formation_flight_log.add_argument(
        "--recovery-episodes", type=int, default=30
    )
    drone_moving_formation_flight_log.add_argument(
        "--perturbation-levels",
        type=str,
        default="0.0,0.5,1.0,1.5",
    )
    drone_moving_formation_flight_log.add_argument(
        "--train-seed-start", type=int, default=31_000
    )
    drone_moving_formation_flight_log.add_argument(
        "--hidden", type=int, default=64
    )
    drone_moving_formation_flight_log.add_argument(
        "--max-iter", type=int, default=300
    )
    drone_moving_formation_flight_log.add_argument(
        "--sensor-range", type=float, default=60.0
    )
    drone_moving_formation_flight_log.add_argument(
        "--max-steps", type=int, default=1500
    )
    drone_moving_formation_flight_log.add_argument(
        "--rotation-steps", type=int, default=420
    )
    drone_moving_formation_flight_log.set_defaults(
        func=cmd_drone_moving_formation_flight_log
    )

    drone_moving_formation_flight_log_coverage = (
        subparsers.add_parser(
            "drone-moving-formation-flight-log-coverage",
            help=(
                "run offline recovery-flight-log velocity "
                "coverage for moving formation"
            ),
        )
    )
    drone_moving_formation_flight_log_coverage.add_argument(
        "--out",
        type=str,
        default=(
            "results/drone-moving-formation-flight-log-coverage"
        ),
    )
    drone_moving_formation_flight_log_coverage.add_argument(
        "--seeds",
        type=str,
        default=",".join(
            str(seed) for seed in range(750150, 750170)
        ),
    )
    drone_moving_formation_flight_log_coverage.add_argument(
        "--clean-episodes", type=int, default=75
    )
    drone_moving_formation_flight_log_coverage.add_argument(
        "--matched-clean-episodes",
        type=int,
        default=110,
    )
    drone_moving_formation_flight_log_coverage.add_argument(
        "--recovery-episodes", type=int, default=75
    )
    drone_moving_formation_flight_log_coverage.add_argument(
        "--perturbation-levels",
        type=str,
        default="0.0,0.5,1.0,1.5",
    )
    drone_moving_formation_flight_log_coverage.add_argument(
        "--train-seed-start", type=int, default=31_000
    )
    drone_moving_formation_flight_log_coverage.add_argument(
        "--hidden", type=int, default=64
    )
    drone_moving_formation_flight_log_coverage.add_argument(
        "--max-iter", type=int, default=300
    )
    drone_moving_formation_flight_log_coverage.add_argument(
        "--sensor-range", type=float, default=60.0
    )
    drone_moving_formation_flight_log_coverage.add_argument(
        "--max-steps", type=int, default=1500
    )
    drone_moving_formation_flight_log_coverage.add_argument(
        "--rotation-steps", type=int, default=420
    )
    drone_moving_formation_flight_log_coverage.set_defaults(
        func=cmd_drone_moving_formation_flight_log_coverage
    )

    drone_moving_formation_flight_log_coverage_scale = (
        subparsers.add_parser(
            "drone-moving-formation-flight-log-coverage-scale",
            help=(
                "run 2x-budget offline recovery-flight-log "
                "velocity coverage for moving formation"
            ),
        )
    )
    drone_moving_formation_flight_log_coverage_scale.add_argument(
        "--out",
        type=str,
        default=(
            "results/drone-moving-formation-flight-log-coverage-scale"
        ),
    )
    drone_moving_formation_flight_log_coverage_scale.add_argument(
        "--seeds",
        type=str,
        default=",".join(
            str(seed) for seed in range(770150, 770170)
        ),
    )
    drone_moving_formation_flight_log_coverage_scale.add_argument(
        "--clean-episodes", type=int, default=150
    )
    drone_moving_formation_flight_log_coverage_scale.add_argument(
        "--matched-clean-episodes",
        type=int,
        default=220,
    )
    drone_moving_formation_flight_log_coverage_scale.add_argument(
        "--recovery-episodes", type=int, default=150
    )
    drone_moving_formation_flight_log_coverage_scale.add_argument(
        "--perturbation-levels",
        type=str,
        default="0.0,0.5,1.0,1.5",
    )
    drone_moving_formation_flight_log_coverage_scale.add_argument(
        "--train-seed-start", type=int, default=31_000
    )
    drone_moving_formation_flight_log_coverage_scale.add_argument(
        "--hidden", type=int, default=64
    )
    drone_moving_formation_flight_log_coverage_scale.add_argument(
        "--max-iter", type=int, default=300
    )
    drone_moving_formation_flight_log_coverage_scale.add_argument(
        "--sensor-range", type=float, default=60.0
    )
    drone_moving_formation_flight_log_coverage_scale.add_argument(
        "--max-steps", type=int, default=1500
    )
    drone_moving_formation_flight_log_coverage_scale.add_argument(
        "--rotation-steps", type=int, default=420
    )
    drone_moving_formation_flight_log_coverage_scale.set_defaults(
        func=cmd_drone_moving_formation_flight_log_coverage_scale
    )

    drone_moving_formation_flight_log_coverage_reverse = (
        subparsers.add_parser(
            "drone-moving-formation-flight-log-coverage-reverse",
            help=(
                "run reverse-weighted offline recovery-flight-log "
                "velocity coverage for moving formation"
            ),
        )
    )
    drone_moving_formation_flight_log_coverage_reverse.add_argument(
        "--out",
        type=str,
        default=(
            "results/drone-moving-formation-flight-log-coverage-reverse"
        ),
    )
    drone_moving_formation_flight_log_coverage_reverse.add_argument(
        "--seeds",
        type=str,
        default=",".join(
            str(seed) for seed in range(790150, 790170)
        ),
    )
    drone_moving_formation_flight_log_coverage_reverse.add_argument(
        "--clean-episodes", type=int, default=150
    )
    drone_moving_formation_flight_log_coverage_reverse.add_argument(
        "--matched-clean-episodes",
        type=int,
        default=220,
    )
    drone_moving_formation_flight_log_coverage_reverse.add_argument(
        "--recovery-episodes", type=int, default=150
    )
    drone_moving_formation_flight_log_coverage_reverse.add_argument(
        "--perturbation-levels",
        type=str,
        default="0.0,0.5,1.0,1.5",
    )
    drone_moving_formation_flight_log_coverage_reverse.add_argument(
        "--train-seed-start", type=int, default=31_000
    )
    drone_moving_formation_flight_log_coverage_reverse.add_argument(
        "--hidden", type=int, default=64
    )
    drone_moving_formation_flight_log_coverage_reverse.add_argument(
        "--max-iter", type=int, default=300
    )
    drone_moving_formation_flight_log_coverage_reverse.add_argument(
        "--sensor-range", type=float, default=60.0
    )
    drone_moving_formation_flight_log_coverage_reverse.add_argument(
        "--max-steps", type=int, default=1500
    )
    drone_moving_formation_flight_log_coverage_reverse.add_argument(
        "--rotation-steps", type=int, default=420
    )
    drone_moving_formation_flight_log_coverage_reverse.set_defaults(
        func=cmd_drone_moving_formation_flight_log_coverage_reverse
    )

    drone_moving_formation_wind = subparsers.add_parser(
        "drone-moving-formation-wind",
        help=(
            "run wind robustness and wind-augmented DAgger "
            "for the moving-formation policy"
        ),
    )
    drone_moving_formation_wind.add_argument(
        "--out",
        type=str,
        default="results/drone-moving-formation-wind",
    )
    drone_moving_formation_wind.add_argument(
        "--seeds",
        type=str,
        default=",".join(
            str(seed) for seed in range(630150, 630170)
        ),
    )
    drone_moving_formation_wind.add_argument(
        "--control-episodes", type=int, default=20
    )
    drone_moving_formation_wind.add_argument(
        "--wind-episodes", type=int, default=50
    )
    drone_moving_formation_wind.add_argument(
        "--train-seed-start", type=int, default=31_000
    )
    drone_moving_formation_wind.add_argument(
        "--dagger-rounds", type=int, default=2
    )
    drone_moving_formation_wind.add_argument(
        "--hidden", type=int, default=64
    )
    drone_moving_formation_wind.add_argument(
        "--max-iter", type=int, default=300
    )
    drone_moving_formation_wind.add_argument(
        "--sensor-range", type=float, default=60.0
    )
    drone_moving_formation_wind.add_argument(
        "--max-steps", type=int, default=1500
    )
    drone_moving_formation_wind.add_argument(
        "--rotation-steps", type=int, default=420
    )
    drone_moving_formation_wind.set_defaults(
        func=cmd_drone_moving_formation_wind
    )

    drone_collision_crossing_local_bc = subparsers.add_parser(
        "drone-collision-crossing-local-bc",
        help=(
            "run shared local-view BC/DAgger on "
            "four-drone collision crossing"
        ),
    )
    drone_collision_crossing_local_bc.add_argument(
        "--out",
        type=str,
        default="results/drone-collision-crossing-local-bc",
    )
    drone_collision_crossing_local_bc.add_argument(
        "--seeds",
        type=str,
        default=",".join(str(seed) for seed in range(220150, 220170)),
    )
    drone_collision_crossing_local_bc.add_argument(
        "--train-episodes", type=int, default=20
    )
    drone_collision_crossing_local_bc.add_argument(
        "--train-seed-start", type=int, default=31_000
    )
    drone_collision_crossing_local_bc.add_argument(
        "--dagger-rounds", type=int, default=2
    )
    drone_collision_crossing_local_bc.add_argument(
        "--dagger-episodes", type=int, default=20
    )
    drone_collision_crossing_local_bc.add_argument(
        "--hidden", type=int, default=64
    )
    drone_collision_crossing_local_bc.add_argument(
        "--max-iter", type=int, default=300
    )
    drone_collision_crossing_local_bc.add_argument(
        "--sensor-range", type=float, default=60.0
    )
    drone_collision_crossing_local_bc.set_defaults(
        func=cmd_drone_collision_crossing_local_bc
    )

    drone_noisy_partial_report = subparsers.add_parser(
        "drone-noisy-partial-report",
        help="run the noisy partial-coordinate report task",
    )
    drone_noisy_partial_report.add_argument(
        "--out", type=str, default="results/drone-noisy-partial-report"
    )
    drone_noisy_partial_report.add_argument(
        "--seeds",
        type=str,
        default=",".join(str(seed) for seed in range(110150, 110170)),
    )
    drone_noisy_partial_report.add_argument(
        "--max-steps", type=int, default=6000
    )
    drone_noisy_partial_report.add_argument(
        "--report-range", type=float, default=30.0
    )
    drone_noisy_partial_report.add_argument(
        "--blind-index", type=int, default=1
    )
    drone_noisy_partial_report.add_argument(
        "--search-gain", type=float, default=0.4
    )
    drone_noisy_partial_report.add_argument(
        "--report-noise", type=float, default=1.8
    )
    drone_noisy_partial_report.set_defaults(
        func=cmd_drone_noisy_partial_report
    )

    drone_noisy_partial_report_bc = subparsers.add_parser(
        "drone-noisy-partial-report-bc",
        help="train the learned noisy partial-coordinate receiver",
    )
    drone_noisy_partial_report_bc.add_argument(
        "--out", type=str, default="results/drone-noisy-partial-report-bc"
    )
    drone_noisy_partial_report_bc.add_argument(
        "--seeds",
        type=str,
        default=",".join(str(seed) for seed in range(110150, 110170)),
    )
    drone_noisy_partial_report_bc.add_argument(
        "--train-episodes", type=int, default=20
    )
    drone_noisy_partial_report_bc.add_argument(
        "--train-seed-start", type=int, default=31_000
    )
    drone_noisy_partial_report_bc.add_argument(
        "--dagger-rounds", type=int, default=3
    )
    drone_noisy_partial_report_bc.add_argument(
        "--dagger-episodes", type=int, default=20
    )
    drone_noisy_partial_report_bc.add_argument(
        "--hidden", type=int, default=64
    )
    drone_noisy_partial_report_bc.add_argument(
        "--max-iter", type=int, default=300
    )
    drone_noisy_partial_report_bc.add_argument(
        "--max-steps", type=int, default=6000
    )
    drone_noisy_partial_report_bc.add_argument(
        "--report-range", type=float, default=30.0
    )
    drone_noisy_partial_report_bc.add_argument(
        "--blind-index", type=int, default=1
    )
    drone_noisy_partial_report_bc.add_argument(
        "--search-gain", type=float, default=0.4
    )
    drone_noisy_partial_report_bc.add_argument(
        "--report-noise", type=float, default=1.8
    )
    drone_noisy_partial_report_bc.set_defaults(
        func=cmd_drone_noisy_partial_report_bc
    )

    drone_noisy_partial_report_gru_bc = subparsers.add_parser(
        "drone-noisy-partial-report-gru-bc",
        help="train the fixed-window GRU noisy receiver",
    )
    drone_noisy_partial_report_gru_bc.add_argument(
        "--out",
        type=str,
        default="results/drone-noisy-partial-report-gru-bc",
    )
    drone_noisy_partial_report_gru_bc.add_argument(
        "--seeds",
        type=str,
        default=",".join(str(seed) for seed in range(110150, 110170)),
    )
    drone_noisy_partial_report_gru_bc.add_argument(
        "--train-episodes", type=int, default=20
    )
    drone_noisy_partial_report_gru_bc.add_argument(
        "--train-seed-start", type=int, default=31_000
    )
    drone_noisy_partial_report_gru_bc.add_argument(
        "--dagger-rounds", type=int, default=2
    )
    drone_noisy_partial_report_gru_bc.add_argument(
        "--dagger-episodes", type=int, default=20
    )
    drone_noisy_partial_report_gru_bc.add_argument(
        "--window", type=int, default=12
    )
    drone_noisy_partial_report_gru_bc.add_argument(
        "--hidden", type=int, default=64
    )
    drone_noisy_partial_report_gru_bc.add_argument(
        "--epochs", type=int, default=10
    )
    drone_noisy_partial_report_gru_bc.add_argument(
        "--batch-size", type=int, default=32
    )
    drone_noisy_partial_report_gru_bc.add_argument(
        "--learning-rate", type=float, default=1e-3
    )
    drone_noisy_partial_report_gru_bc.add_argument(
        "--max-steps", type=int, default=6000
    )
    drone_noisy_partial_report_gru_bc.add_argument(
        "--report-range", type=float, default=30.0
    )
    drone_noisy_partial_report_gru_bc.add_argument(
        "--blind-index", type=int, default=1
    )
    drone_noisy_partial_report_gru_bc.add_argument(
        "--search-gain", type=float, default=0.4
    )
    drone_noisy_partial_report_gru_bc.add_argument(
        "--report-noise", type=float, default=1.8
    )
    drone_noisy_partial_report_gru_bc.set_defaults(
        func=cmd_drone_noisy_partial_report_gru_bc
    )

    drone_local = subparsers.add_parser(
        "drone-local",
        help="run the local range/bearing drone waypoint task",
    )
    drone_local.add_argument(
        "--out", type=str, default="results/drone-local"
    )
    drone_local.add_argument(
        "--seeds",
        type=str,
        default=",".join(str(seed) for seed in range(110150, 110170)),
    )
    drone_local.add_argument("--drones", type=int, default=1)
    drone_local.add_argument("--max-steps", type=int, default=2000)
    drone_local.add_argument("--obstacles", type=int, default=6)
    drone_local.add_argument("--obstacle-radius", type=float, default=3.0)
    drone_local.add_argument(
        "--obstacle-clearance", type=float, default=8.0
    )
    drone_local.add_argument("--target-radius", type=float, default=1.0)
    drone_local.add_argument("--sensor-range", type=float, default=20.0)
    drone_local.add_argument("--rays", type=int, default=16)
    drone_local.set_defaults(func=cmd_drone_local)

    drone_bc = subparsers.add_parser(
        "drone-bc",
        help="run BC/DAgger on the drone waypoint task",
    )
    drone_bc.add_argument(
        "--out", type=str, default="results/drone-bc"
    )
    drone_bc.add_argument(
        "--seeds",
        type=str,
        default=",".join(str(seed) for seed in range(110150, 110170)),
    )
    drone_bc.add_argument("--train-episodes", type=int, default=100)
    drone_bc.add_argument("--train-seed-start", type=int, default=31000)
    drone_bc.add_argument("--dagger-rounds", type=int, default=2)
    drone_bc.add_argument("--dagger-episodes", type=int, default=50)
    drone_bc.add_argument("--hidden", type=int, default=64)
    drone_bc.add_argument("--max-iter", type=int, default=300)
    drone_bc.add_argument("--drones", type=int, default=1)
    drone_bc.add_argument("--max-steps", type=int, default=1000)
    drone_bc.add_argument("--obstacles", type=int, default=0)
    drone_bc.add_argument("--target-radius", type=float, default=1.0)
    drone_bc.set_defaults(func=cmd_drone_bc)

    drone_waypoint = subparsers.add_parser(
        "drone-waypoint",
        help="run the global-observation drone waypoint task",
    )
    drone_waypoint.add_argument(
        "--out", type=str, default="results/drone-waypoint"
    )
    drone_waypoint.add_argument(
        "--seeds",
        type=str,
        default=",".join(str(seed) for seed in range(110150, 110170)),
    )
    drone_waypoint.add_argument("--drones", type=int, default=1)
    drone_waypoint.add_argument("--max-steps", type=int, default=1000)
    drone_waypoint.add_argument("--obstacles", type=int, default=0)
    drone_waypoint.add_argument("--target-radius", type=float, default=1.0)
    drone_waypoint.set_defaults(func=cmd_drone_waypoint)

    drone_control_dynamics = subparsers.add_parser(
        "drone-control-dynamics",
        help=(
            "run action-conditioned control-dynamics "
            "prediction on the drone world"
        ),
    )
    drone_control_dynamics.add_argument(
        "--out",
        type=str,
        default="results/drone-control-dynamics",
    )
    drone_control_dynamics.add_argument(
        "--train-seeds",
        type=str,
        default=",".join(
            str(seed) for seed in range(710150, 710180)
        ),
    )
    drone_control_dynamics.add_argument(
        "--test-seeds",
        type=str,
        default=",".join(
            str(seed) for seed in range(710180, 710192)
        ),
    )
    drone_control_dynamics.add_argument(
        "--shift-seeds",
        type=str,
        default=",".join(
            str(seed) for seed in range(710192, 710204)
        ),
    )
    drone_control_dynamics.add_argument(
        "--horizon", type=int, default=5
    )
    drone_control_dynamics.add_argument(
        "--episode-ticks", type=int, default=300
    )
    drone_control_dynamics.add_argument(
        "--drones", type=int, default=4
    )
    drone_control_dynamics.add_argument(
        "--hidden", type=int, default=64
    )
    drone_control_dynamics.add_argument(
        "--max-iter", type=int, default=300
    )
    drone_control_dynamics.add_argument(
        "--bootstrap-samples", type=int, default=200
    )
    drone_control_dynamics.set_defaults(
        func=cmd_drone_control_dynamics
    )

    drone_event_dynamics = subparsers.add_parser(
        "drone-event-dynamics",
        help=(
            "run event-focused nonlinear control-dynamics "
            "prediction on the drone world"
        ),
    )
    drone_event_dynamics.add_argument(
        "--out",
        type=str,
        default="results/drone-event-dynamics",
    )
    drone_event_dynamics.add_argument(
        "--train-seeds",
        type=str,
        default=",".join(
            str(seed) for seed in range(830150, 830180)
        ),
    )
    drone_event_dynamics.add_argument(
        "--test-seeds",
        type=str,
        default=",".join(
            str(seed) for seed in range(830180, 830195)
        ),
    )
    drone_event_dynamics.add_argument(
        "--shift-wind-seeds",
        type=str,
        default=",".join(
            str(seed) for seed in range(830195, 830210)
        ),
    )
    drone_event_dynamics.add_argument(
        "--shift-speed-seeds",
        type=str,
        default=",".join(
            str(seed) for seed in range(830210, 830225)
        ),
    )
    drone_event_dynamics.add_argument(
        "--horizon", type=int, default=5
    )
    drone_event_dynamics.add_argument(
        "--episode-ticks", type=int, default=300
    )
    drone_event_dynamics.add_argument(
        "--drones", type=int, default=4
    )
    drone_event_dynamics.add_argument(
        "--hidden", type=int, default=64
    )
    drone_event_dynamics.add_argument(
        "--max-iter", type=int, default=300
    )
    drone_event_dynamics.add_argument(
        "--forest-estimators", type=int, default=50
    )
    drone_event_dynamics.add_argument(
        "--forest-min-samples-leaf",
        type=int,
        default=2,
    )
    drone_event_dynamics.add_argument(
        "--forest-random-state",
        type=int,
        default=0,
    )
    drone_event_dynamics.add_argument(
        "--bootstrap-samples", type=int, default=200
    )
    drone_event_dynamics.set_defaults(
        func=cmd_drone_event_dynamics
    )

    drone_smoke = subparsers.add_parser(
        "drone-smoke",
        help="run a deterministic headless drone-world smoke",
    )
    drone_smoke.add_argument("--seed", type=int, default=0)
    drone_smoke.add_argument("--steps", type=int, default=100)
    drone_smoke.add_argument("--drones", type=int, default=1)
    drone_smoke.add_argument("--obstacles", type=int, default=0)
    drone_smoke.set_defaults(func=cmd_drone_smoke)

    smoke = subparsers.add_parser("smoke", help="run a short deterministic factory")
    smoke.add_argument("--config", type=str, default=None)
    smoke.add_argument("--seed", type=int, default=0)
    smoke.add_argument("--ticks", type=int, default=200)
    smoke.set_defaults(func=cmd_smoke)

    dataset = subparsers.add_parser("dataset", help="generate a debug dataset")
    dataset.add_argument("--config", type=str, default=None)
    dataset.add_argument("--episodes", type=int, default=100)
    dataset.add_argument("--seed-start", type=int, default=0)
    dataset.add_argument("--out", type=str, default="datasets/factory-debug-v0.1")
    dataset.add_argument("--name", type=str, default="factory-debug-v0.1")
    dataset.add_argument(
        "--observation",
        choices=["vector", "grid", "entities"],
        default="vector",
    )
    dataset.add_argument("--horizon", type=int, default=100)
    dataset.add_argument("--warmup", type=int, default=200)
    dataset.add_argument("--ticks", type=int, default=500)
    dataset.add_argument("--interval", type=int, default=10)
    dataset.set_defaults(func=cmd_dataset)

    benchmark = subparsers.add_parser("benchmark", help="run M1 baselines")
    benchmark.add_argument("--dataset", type=str, required=True)
    benchmark.add_argument("--out", type=str, default="results/m1-benchmark")
    benchmark.set_defaults(func=cmd_benchmark)

    suite = subparsers.add_parser("suite", help="run the M2 debug task suite")
    suite.add_argument("--out", type=str, default="results/m2-suite")
    suite.add_argument("--episodes", type=int, default=20)
    suite.add_argument("--seed-start", type=int, default=0)
    suite.add_argument("--control-episodes", type=int, default=5)
    suite.add_argument("--control-train-episodes", type=int, default=200)
    suite.set_defaults(func=cmd_suite)

    shared = subparsers.add_parser(
        "shared-suite",
        help="run the M3 shared-episode benchmark candidate",
    )
    shared.add_argument("--out", type=str, default="results/factory-v0.1")
    shared.add_argument("--control-episodes", type=int, default=5)
    shared.add_argument("--control-train-episodes", type=int, default=200)
    shared.add_argument("--no-ci", action="store_true")
    shared.set_defaults(func=cmd_shared_suite)

    render = subparsers.add_parser("render", help="watch a factory or replay")
    render.add_argument("--config", type=str, default=None)
    render.add_argument("--seed", type=int, default=0)
    render.add_argument("--dataset", type=str, default=None)
    render.add_argument("--episode", type=str, default=None)
    render.add_argument("--screenshot", type=str, default=None)
    render.add_argument("--ticks", type=int, default=200)
    render.add_argument("--tps", type=float, default=20.0)
    render.add_argument("--faults", action="store_true")
    render.add_argument("--power", action="store_true")
    render.set_defaults(func=cmd_render)

    drone_render = subparsers.add_parser(
        "drone-render",
        help="watch or replay a 2D drone episode",
    )
    drone_render.add_argument("--seed", type=int, default=7)
    drone_render.add_argument("--replay", type=str, default=None)
    drone_render.add_argument("--drones", type=int, default=1)
    drone_render.add_argument("--max-steps", type=int, default=1000)
    drone_render.add_argument("--screenshot", type=str, default=None)
    drone_render.add_argument("--ticks", type=int, default=200)
    drone_render.add_argument("--tps", type=float, default=20.0)
    drone_render.set_defaults(func=cmd_drone_render)

    drone_play = subparsers.add_parser(
        "drone-play",
        help="fly a single drone and save human DroneReplay demos",
    )
    drone_play.add_argument(
        "--out",
        type=str,
        default="datasets/drone-human-v0.1",
    )
    drone_play.add_argument("--seed", type=int, default=7)
    drone_play.add_argument("--max-steps", type=int, default=1000)
    drone_play.add_argument("--operator", type=str, default="human")
    drone_play.add_argument("--notes", type=str, default="")
    drone_play.set_defaults(func=cmd_drone_play)

    play = subparsers.add_parser("play", help="play the control task and save demos")
    play.add_argument("--config", type=str, default=None)
    play.add_argument("--seed", type=int, default=0)
    play.add_argument("--out", type=str, default="datasets/human-control-v0.1")
    play.set_defaults(func=cmd_play)

    demo = subparsers.add_parser("demo", help="generate scripted control demos")
    demo.add_argument("--config", type=str, default=None)
    demo.add_argument("--seed", type=int, default=0)
    demo.add_argument("--episodes", type=int, default=10)
    demo.add_argument("--out", type=str, default="datasets/demo-control-v0.1")
    demo.set_defaults(func=cmd_demo)

    human_bc = subparsers.add_parser(
        "human-bc",
        help="train behavior cloning from a demo dataset",
    )
    human_bc.add_argument("--config", type=str, default=None)
    human_bc.add_argument("--dataset", type=str, required=True)
    human_bc.add_argument("--out", type=str, default="results/human-bc")
    human_bc.add_argument("--episodes", type=int, default=5)
    human_bc.add_argument("--seed", type=int, default=0)
    human_bc.set_defaults(func=cmd_human_bc)

    order_planning = subparsers.add_parser(
        "order-planning",
        help="run order planning over recipe blocks",
    )
    order_planning.add_argument(
        "--out", type=str, default="results/order-planning"
    )
    order_planning.add_argument(
        "--seeds", type=str, default="73000,73001,73002,73003,73004"
    )
    order_planning.add_argument("--blocks", type=int, default=5)
    order_planning.add_argument("--population", type=int, default=16)
    order_planning.add_argument("--elites", type=int, default=4)
    order_planning.add_argument("--iterations", type=int, default=4)
    order_planning.add_argument("--random-samples", type=int, default=32)
    order_planning.add_argument("--success-value", type=int, default=160)
    order_planning.set_defaults(func=cmd_order_planning)

    order_rl = subparsers.add_parser(
        "order-rl",
        help="run BC/PPO baselines on order control",
    )
    order_rl.add_argument(
        "--out", type=str, default="results/order-rl"
    )
    order_rl.add_argument(
        "--seeds", type=str, default="76000,76001,76002,76003,76004"
    )
    order_rl.add_argument("--ppo-seeds", type=str, default="0,1,2")
    order_rl.add_argument("--ppo-steps", type=int, default=10000)
    order_rl.add_argument("--bc-episodes", type=int, default=100)
    order_rl.add_argument("--success-value", type=int, default=160)
    order_rl.set_defaults(func=cmd_order_rl)

    crew_assignment_bc = subparsers.add_parser(
        "crew-assignment-bc",
        help="run learned target assignment with scripted crew control",
    )
    crew_assignment_bc.add_argument(
        "--out", type=str, default="results/crew-assignment-bc"
    )
    crew_assignment_bc.add_argument(
        "--seeds",
        type=str,
        default="110150,110151,110152,110153,110154",
    )
    crew_assignment_bc.add_argument("--episodes", type=int, default=5)
    crew_assignment_bc.add_argument(
        "--train-episodes", type=int, default=300
    )
    crew_assignment_bc.add_argument(
        "--train-seed-start", type=int, default=31000
    )
    crew_assignment_bc.add_argument("--max-iter", type=int, default=200)
    crew_assignment_bc.add_argument("--bc-episodes", type=int, default=50)
    crew_assignment_bc.add_argument("--targets", type=int, default=5)
    crew_assignment_bc.add_argument("--repair-ticks", type=int, default=6)
    crew_assignment_bc.add_argument("--episode-ticks", type=int, default=500)
    crew_assignment_bc.add_argument(
        "--decision-interval", type=int, default=10
    )
    crew_assignment_bc.add_argument("--width", type=int, default=32)
    crew_assignment_bc.add_argument("--height", type=int, default=32)
    crew_assignment_bc.add_argument("--entity-budget", type=int, default=64)
    crew_assignment_bc.add_argument("--rock-density", type=float, default=0.06)
    crew_assignment_bc.add_argument("--ore-patches", type=int, default=4)
    crew_assignment_bc.set_defaults(func=cmd_crew_assignment_bc)

    crew_terrain = subparsers.add_parser(
        "crew-terrain",
        help="run terrain-aware end-to-end sequential crew control",
    )
    crew_terrain.add_argument(
        "--out", type=str, default="results/crew-terrain"
    )
    crew_terrain.add_argument(
        "--seeds",
        type=str,
        default="110150,110151,110152,110153,110154",
    )
    crew_terrain.add_argument("--episodes", type=int, default=5)
    crew_terrain.add_argument(
        "--train-episodes", type=int, default=300
    )
    crew_terrain.add_argument(
        "--train-seed-start", type=int, default=31000
    )
    crew_terrain.add_argument(
        "--assign-max-iter", type=int, default=200
    )
    crew_terrain.add_argument(
        "--move-max-iter", type=int, default=200
    )
    crew_terrain.add_argument("--bc-episodes", type=int, default=50)
    crew_terrain.add_argument("--grid-radius", type=int, default=3)
    crew_terrain.add_argument("--targets", type=int, default=5)
    crew_terrain.add_argument("--repair-ticks", type=int, default=6)
    crew_terrain.add_argument("--episode-ticks", type=int, default=500)
    crew_terrain.add_argument(
        "--decision-interval", type=int, default=10
    )
    crew_terrain.add_argument("--width", type=int, default=32)
    crew_terrain.add_argument("--height", type=int, default=32)
    crew_terrain.add_argument("--entity-budget", type=int, default=64)
    crew_terrain.add_argument("--rock-density", type=float, default=0.06)
    crew_terrain.add_argument("--ore-patches", type=int, default=4)
    crew_terrain.set_defaults(func=cmd_crew_terrain)

    crew_shared_sequential = subparsers.add_parser(
        "crew-shared-sequential",
        help="run three-crew sequential repair with a shared repair bay",
    )
    crew_shared_sequential.add_argument(
        "--out", type=str, default="results/crew-shared-sequential"
    )
    crew_shared_sequential.add_argument(
        "--seeds",
        type=str,
        default="110150,110151,110152,110153,110154",
    )
    crew_shared_sequential.add_argument("--episodes", type=int, default=5)
    crew_shared_sequential.add_argument("--targets", type=int, default=5)
    crew_shared_sequential.add_argument("--repair-ticks", type=int, default=6)
    crew_shared_sequential.add_argument(
        "--repair-slots", type=int, default=1
    )
    crew_shared_sequential.add_argument(
        "--episode-ticks", type=int, default=600
    )
    crew_shared_sequential.add_argument(
        "--decision-interval", type=int, default=10
    )
    crew_shared_sequential.add_argument("--width", type=int, default=32)
    crew_shared_sequential.add_argument("--height", type=int, default=32)
    crew_shared_sequential.add_argument(
        "--entity-budget", type=int, default=64
    )
    crew_shared_sequential.add_argument(
        "--rock-density", type=float, default=0.06
    )
    crew_shared_sequential.add_argument("--ore-patches", type=int, default=4)
    crew_shared_sequential.set_defaults(
        func=cmd_crew_shared_sequential
    )

    crew_shared_bc = subparsers.add_parser(
        "crew-shared-bc",
        help="run factored per-crew BC on the shared repair bay",
    )
    crew_shared_bc.add_argument(
        "--out", type=str, default="results/crew-shared-bc"
    )
    crew_shared_bc.add_argument(
        "--seeds",
        type=str,
        default="110150,110151,110152,110153,110154",
    )
    crew_shared_bc.add_argument("--episodes", type=int, default=5)
    crew_shared_bc.add_argument(
        "--train-episodes", type=int, default=300
    )
    crew_shared_bc.add_argument(
        "--train-seed-start", type=int, default=31000
    )
    crew_shared_bc.add_argument("--max-iter", type=int, default=200)
    crew_shared_bc.add_argument("--targets", type=int, default=5)
    crew_shared_bc.add_argument("--repair-ticks", type=int, default=6)
    crew_shared_bc.add_argument("--repair-slots", type=int, default=1)
    crew_shared_bc.add_argument(
        "--episode-ticks", type=int, default=600
    )
    crew_shared_bc.add_argument(
        "--decision-interval", type=int, default=10
    )
    crew_shared_bc.add_argument("--width", type=int, default=32)
    crew_shared_bc.add_argument("--height", type=int, default=32)
    crew_shared_bc.add_argument("--entity-budget", type=int, default=64)
    crew_shared_bc.add_argument("--rock-density", type=float, default=0.06)
    crew_shared_bc.add_argument("--ore-patches", type=int, default=4)
    crew_shared_bc.set_defaults(func=cmd_crew_shared_bc)

    crew_shared_assignment = subparsers.add_parser(
        "crew-shared-assignment",
        help="run learned assignment with scripted shared-slot control",
    )
    crew_shared_assignment.add_argument(
        "--out", type=str, default="results/crew-shared-assignment"
    )
    crew_shared_assignment.add_argument(
        "--seeds",
        type=str,
        default="110150,110151,110152,110153,110154",
    )
    crew_shared_assignment.add_argument("--episodes", type=int, default=5)
    crew_shared_assignment.add_argument(
        "--train-episodes", type=int, default=300
    )
    crew_shared_assignment.add_argument(
        "--train-seed-start", type=int, default=31000
    )
    crew_shared_assignment.add_argument("--max-iter", type=int, default=200)
    crew_shared_assignment.add_argument("--targets", type=int, default=5)
    crew_shared_assignment.add_argument("--repair-ticks", type=int, default=6)
    crew_shared_assignment.add_argument(
        "--repair-slots", type=int, default=1
    )
    crew_shared_assignment.add_argument(
        "--episode-ticks", type=int, default=600
    )
    crew_shared_assignment.add_argument(
        "--decision-interval", type=int, default=10
    )
    crew_shared_assignment.add_argument("--width", type=int, default=32)
    crew_shared_assignment.add_argument("--height", type=int, default=32)
    crew_shared_assignment.add_argument(
        "--entity-budget", type=int, default=64
    )
    crew_shared_assignment.add_argument(
        "--rock-density", type=float, default=0.06
    )
    crew_shared_assignment.add_argument(
        "--ore-patches", type=int, default=4
    )
    crew_shared_assignment.set_defaults(
        func=cmd_crew_shared_assignment
    )

    crew_shared_critic = subparsers.add_parser(
        "crew-shared-critic",
        help="run centralized assignment critic on the shared repair bay",
    )
    crew_shared_critic.add_argument(
        "--out", type=str, default="results/crew-shared-critic"
    )
    crew_shared_critic.add_argument(
        "--seeds",
        type=str,
        default="110150,110151,110152,110153,110154",
    )
    crew_shared_critic.add_argument("--episodes", type=int, default=5)
    crew_shared_critic.add_argument(
        "--train-seeds", type=int, default=150
    )
    crew_shared_critic.add_argument(
        "--train-seed-start", type=int, default=31000
    )
    crew_shared_critic.add_argument("--max-iter", type=int, default=200)
    crew_shared_critic.add_argument("--targets", type=int, default=5)
    crew_shared_critic.add_argument("--repair-ticks", type=int, default=6)
    crew_shared_critic.add_argument(
        "--repair-slots", type=int, default=1
    )
    crew_shared_critic.add_argument(
        "--episode-ticks", type=int, default=600
    )
    crew_shared_critic.add_argument(
        "--decision-interval", type=int, default=10
    )
    crew_shared_critic.add_argument("--width", type=int, default=32)
    crew_shared_critic.add_argument("--height", type=int, default=32)
    crew_shared_critic.add_argument(
        "--entity-budget", type=int, default=64
    )
    crew_shared_critic.add_argument(
        "--rock-density", type=float, default=0.06
    )
    crew_shared_critic.add_argument("--ore-patches", type=int, default=4)
    crew_shared_critic.set_defaults(func=cmd_crew_shared_critic)

    crew_shared_slot = subparsers.add_parser(
        "crew-shared-slot",
        help="run per-step slot critic on the shared repair bay",
    )
    crew_shared_slot.add_argument(
        "--out", type=str, default="results/crew-shared-slot"
    )
    crew_shared_slot.add_argument(
        "--seeds",
        type=str,
        default="110150,110151,110152,110153,110154",
    )
    crew_shared_slot.add_argument("--episodes", type=int, default=5)
    crew_shared_slot.add_argument(
        "--train-episodes", type=int, default=100
    )
    crew_shared_slot.add_argument(
        "--train-seed-start", type=int, default=31000
    )
    crew_shared_slot.add_argument("--max-states", type=int, default=200)
    crew_shared_slot.add_argument("--max-iter", type=int, default=200)
    crew_shared_slot.add_argument("--targets", type=int, default=5)
    crew_shared_slot.add_argument("--repair-ticks", type=int, default=6)
    crew_shared_slot.add_argument("--repair-slots", type=int, default=1)
    crew_shared_slot.add_argument(
        "--episode-ticks", type=int, default=600
    )
    crew_shared_slot.add_argument(
        "--decision-interval", type=int, default=10
    )
    crew_shared_slot.add_argument("--width", type=int, default=32)
    crew_shared_slot.add_argument("--height", type=int, default=32)
    crew_shared_slot.add_argument(
        "--entity-budget", type=int, default=64
    )
    crew_shared_slot.add_argument(
        "--rock-density", type=float, default=0.06
    )
    crew_shared_slot.add_argument("--ore-patches", type=int, default=4)
    crew_shared_slot.set_defaults(func=cmd_crew_shared_slot)

    crew_shared_movement = subparsers.add_parser(
        "crew-shared-movement",
        help="run learned movement on the shared repair bay",
    )
    crew_shared_movement.add_argument(
        "--out", type=str, default="results/crew-shared-movement"
    )
    crew_shared_movement.add_argument(
        "--seeds",
        type=str,
        default="110150,110151,110152,110153,110154",
    )
    crew_shared_movement.add_argument("--episodes", type=int, default=5)
    crew_shared_movement.add_argument(
        "--train-episodes", type=int, default=300
    )
    crew_shared_movement.add_argument(
        "--train-seed-start", type=int, default=31000
    )
    crew_shared_movement.add_argument("--max-iter", type=int, default=200)
    crew_shared_movement.add_argument("--targets", type=int, default=5)
    crew_shared_movement.add_argument("--repair-ticks", type=int, default=6)
    crew_shared_movement.add_argument(
        "--repair-slots", type=int, default=1
    )
    crew_shared_movement.add_argument(
        "--episode-ticks", type=int, default=600
    )
    crew_shared_movement.add_argument(
        "--decision-interval", type=int, default=10
    )
    crew_shared_movement.add_argument("--width", type=int, default=32)
    crew_shared_movement.add_argument("--height", type=int, default=32)
    crew_shared_movement.add_argument(
        "--entity-budget", type=int, default=64
    )
    crew_shared_movement.add_argument(
        "--rock-density", type=float, default=0.06
    )
    crew_shared_movement.add_argument(
        "--ore-patches", type=int, default=4
    )
    crew_shared_movement.set_defaults(func=cmd_crew_shared_movement)

    crew_shared_stability = subparsers.add_parser(
        "crew-shared-stability",
        help="run the 40-seed shared-bay stability audit",
    )
    crew_shared_stability.add_argument(
        "--out", type=str, default="results/crew-shared-stability"
    )
    crew_shared_stability.add_argument(
        "--seeds", type=str, default=""
    )
    crew_shared_stability.add_argument("--episodes", type=int, default=5)
    crew_shared_stability.add_argument(
        "--movement-train-episodes", type=int, default=300
    )
    crew_shared_stability.add_argument(
        "--slot-train-episodes", type=int, default=100
    )
    crew_shared_stability.add_argument(
        "--max-states", type=int, default=200
    )
    crew_shared_stability.add_argument("--max-iter", type=int, default=200)
    crew_shared_stability.add_argument("--targets", type=int, default=5)
    crew_shared_stability.add_argument("--repair-ticks", type=int, default=6)
    crew_shared_stability.add_argument(
        "--repair-slots", type=int, default=1
    )
    crew_shared_stability.add_argument(
        "--episode-ticks", type=int, default=600
    )
    crew_shared_stability.add_argument(
        "--decision-interval", type=int, default=10
    )
    crew_shared_stability.add_argument("--width", type=int, default=32)
    crew_shared_stability.add_argument("--height", type=int, default=32)
    crew_shared_stability.add_argument(
        "--entity-budget", type=int, default=64
    )
    crew_shared_stability.add_argument(
        "--rock-density", type=float, default=0.06
    )
    crew_shared_stability.add_argument(
        "--ore-patches", type=int, default=4
    )
    crew_shared_stability.set_defaults(func=cmd_crew_shared_stability)

    crew_shared_local = subparsers.add_parser(
        "crew-shared-local",
        help="run the local-view shared repair bay audit",
    )
    crew_shared_local.add_argument(
        "--out", type=str, default="results/crew-shared-local"
    )
    crew_shared_local.add_argument(
        "--seeds",
        type=str,
        default="110150,110151,110152,110153,110154",
    )
    crew_shared_local.add_argument("--episodes", type=int, default=5)
    crew_shared_local.add_argument("--radius", type=int, default=10)
    crew_shared_local.add_argument("--targets", type=int, default=5)
    crew_shared_local.add_argument("--repair-ticks", type=int, default=6)
    crew_shared_local.add_argument("--repair-slots", type=int, default=1)
    crew_shared_local.add_argument(
        "--episode-ticks", type=int, default=600
    )
    crew_shared_local.add_argument(
        "--decision-interval", type=int, default=10
    )
    crew_shared_local.add_argument("--width", type=int, default=32)
    crew_shared_local.add_argument("--height", type=int, default=32)
    crew_shared_local.add_argument(
        "--entity-budget", type=int, default=64
    )
    crew_shared_local.add_argument(
        "--rock-density", type=float, default=0.06
    )
    crew_shared_local.add_argument("--ore-patches", type=int, default=4)
    crew_shared_local.set_defaults(func=cmd_crew_shared_local)

    crew_shared_local_movement = subparsers.add_parser(
        "crew-shared-local-movement",
        help="run learned local movement on the shared repair bay",
    )
    crew_shared_local_movement.add_argument(
        "--out", type=str, default="results/crew-shared-local-movement"
    )
    crew_shared_local_movement.add_argument(
        "--seeds",
        type=str,
        default="110150,110151,110152,110153,110154",
    )
    crew_shared_local_movement.add_argument(
        "--episodes", type=int, default=5
    )
    crew_shared_local_movement.add_argument(
        "--train-episodes", type=int, default=300
    )
    crew_shared_local_movement.add_argument(
        "--train-seed-start", type=int, default=31000
    )
    crew_shared_local_movement.add_argument(
        "--max-iter", type=int, default=200
    )
    crew_shared_local_movement.add_argument("--radius", type=int, default=10)
    crew_shared_local_movement.add_argument(
        "--targets", type=int, default=5
    )
    crew_shared_local_movement.add_argument(
        "--repair-ticks", type=int, default=6
    )
    crew_shared_local_movement.add_argument(
        "--repair-slots", type=int, default=1
    )
    crew_shared_local_movement.add_argument(
        "--episode-ticks", type=int, default=600
    )
    crew_shared_local_movement.add_argument(
        "--decision-interval", type=int, default=10
    )
    crew_shared_local_movement.add_argument("--width", type=int, default=32)
    crew_shared_local_movement.add_argument("--height", type=int, default=32)
    crew_shared_local_movement.add_argument(
        "--entity-budget", type=int, default=64
    )
    crew_shared_local_movement.add_argument(
        "--rock-density", type=float, default=0.06
    )
    crew_shared_local_movement.add_argument(
        "--ore-patches", type=int, default=4
    )
    crew_shared_local_movement.set_defaults(
        func=cmd_crew_shared_local_movement
    )

    crew_shared_local_assignment = subparsers.add_parser(
        "crew-shared-local-assignment",
        help="run learned local assignment on the shared repair bay",
    )
    crew_shared_local_assignment.add_argument(
        "--out", type=str, default="results/crew-shared-local-assignment"
    )
    crew_shared_local_assignment.add_argument(
        "--seeds",
        type=str,
        default="110150,110151,110152,110153,110154",
    )
    crew_shared_local_assignment.add_argument(
        "--episodes", type=int, default=5
    )
    crew_shared_local_assignment.add_argument(
        "--train-episodes", type=int, default=300
    )
    crew_shared_local_assignment.add_argument(
        "--train-seed-start", type=int, default=31000
    )
    crew_shared_local_assignment.add_argument(
        "--max-iter", type=int, default=200
    )
    crew_shared_local_assignment.add_argument(
        "--radius", type=int, default=10
    )
    crew_shared_local_assignment.add_argument(
        "--targets", type=int, default=5
    )
    crew_shared_local_assignment.add_argument(
        "--repair-ticks", type=int, default=6
    )
    crew_shared_local_assignment.add_argument(
        "--repair-slots", type=int, default=1
    )
    crew_shared_local_assignment.add_argument(
        "--episode-ticks", type=int, default=600
    )
    crew_shared_local_assignment.add_argument(
        "--decision-interval", type=int, default=10
    )
    crew_shared_local_assignment.add_argument(
        "--width", type=int, default=32
    )
    crew_shared_local_assignment.add_argument(
        "--height", type=int, default=32
    )
    crew_shared_local_assignment.add_argument(
        "--entity-budget", type=int, default=64
    )
    crew_shared_local_assignment.add_argument(
        "--rock-density", type=float, default=0.06
    )
    crew_shared_local_assignment.add_argument(
        "--ore-patches", type=int, default=4
    )
    crew_shared_local_assignment.set_defaults(
        func=cmd_crew_shared_local_assignment
    )

    crew_shared_report = subparsers.add_parser(
        "crew-shared-report",
        help="run the per-crew report channel task",
    )
    crew_shared_report.add_argument(
        "--out", type=str, default="results/crew-shared-report"
    )
    crew_shared_report.add_argument(
        "--seeds",
        type=str,
        default="110150,110151,110152,110153,110154",
    )
    crew_shared_report.add_argument("--episodes", type=int, default=5)
    crew_shared_report.add_argument("--radius", type=int, default=10)
    crew_shared_report.add_argument("--targets", type=int, default=5)
    crew_shared_report.add_argument("--repair-ticks", type=int, default=6)
    crew_shared_report.add_argument("--repair-slots", type=int, default=1)
    crew_shared_report.add_argument(
        "--episode-ticks", type=int, default=600
    )
    crew_shared_report.add_argument(
        "--decision-interval", type=int, default=10
    )
    crew_shared_report.add_argument("--width", type=int, default=32)
    crew_shared_report.add_argument("--height", type=int, default=32)
    crew_shared_report.add_argument(
        "--entity-budget", type=int, default=64
    )
    crew_shared_report.add_argument(
        "--rock-density", type=float, default=0.06
    )
    crew_shared_report.add_argument("--ore-patches", type=int, default=4)
    crew_shared_report.set_defaults(func=cmd_crew_shared_report)

    crew_shared_reporter = subparsers.add_parser(
        "crew-shared-reporter",
        help="run the centralized joint-report critic",
    )
    crew_shared_reporter.add_argument(
        "--out", type=str, default="results/crew-shared-reporter"
    )
    crew_shared_reporter.add_argument(
        "--seeds",
        type=str,
        default="110150,110151,110152,110153,110154",
    )
    crew_shared_reporter.add_argument(
        "--episodes", type=int, default=5
    )
    crew_shared_reporter.add_argument(
        "--train-episodes", type=int, default=100
    )
    crew_shared_reporter.add_argument(
        "--max-states", type=int, default=200
    )
    crew_shared_reporter.add_argument(
        "--max-iter", type=int, default=200
    )
    crew_shared_reporter.add_argument("--radius", type=int, default=10)
    crew_shared_reporter.add_argument("--targets", type=int, default=5)
    crew_shared_reporter.add_argument(
        "--repair-ticks", type=int, default=6
    )
    crew_shared_reporter.add_argument(
        "--repair-slots", type=int, default=1
    )
    crew_shared_reporter.add_argument(
        "--episode-ticks", type=int, default=600
    )
    crew_shared_reporter.add_argument(
        "--decision-interval", type=int, default=10
    )
    crew_shared_reporter.add_argument("--width", type=int, default=32)
    crew_shared_reporter.add_argument("--height", type=int, default=32)
    crew_shared_reporter.add_argument(
        "--entity-budget", type=int, default=64
    )
    crew_shared_reporter.add_argument(
        "--rock-density", type=float, default=0.06
    )
    crew_shared_reporter.add_argument(
        "--ore-patches", type=int, default=4
    )
    crew_shared_reporter.set_defaults(func=cmd_crew_shared_reporter)

    sequential_crew = subparsers.add_parser(
        "sequential-crew",
        help="run deterministic two-crew sequential repair",
    )
    sequential_crew.add_argument(
        "--out", type=str, default="results/sequential-crew"
    )
    sequential_crew.add_argument(
        "--seeds",
        type=str,
        default="110150,110151,110152,110153,110154",
    )
    sequential_crew.add_argument("--episodes", type=int, default=5)
    sequential_crew.add_argument("--q-episodes", type=int, default=500)
    sequential_crew.add_argument("--bc-episodes", type=int, default=50)
    sequential_crew.add_argument("--targets", type=int, default=5)
    sequential_crew.add_argument("--expected", type=str, default=None)
    sequential_crew.add_argument("--check-expected", type=str, default=None)
    sequential_crew.add_argument("--repair-ticks", type=int, default=6)
    sequential_crew.add_argument("--episode-ticks", type=int, default=500)
    sequential_crew.add_argument("--decision-interval", type=int, default=10)
    sequential_crew.add_argument("--width", type=int, default=32)
    sequential_crew.add_argument("--height", type=int, default=32)
    sequential_crew.add_argument("--entity-budget", type=int, default=64)
    sequential_crew.add_argument("--rock-density", type=float, default=0.06)
    sequential_crew.add_argument("--ore-patches", type=int, default=4)
    sequential_crew.set_defaults(func=cmd_sequential_crew)

    crew_joint_bc = subparsers.add_parser(
        "crew-joint-bc",
        help="run centralized joint-action BC on sequential crews",
    )
    crew_joint_bc.add_argument(
        "--out", type=str, default="results/crew-joint-bc"
    )
    crew_joint_bc.add_argument("--pilot", action="store_true")
    crew_joint_bc.add_argument(
        "--seeds", type=str, default="110150,110151,110152,110153,110154"
    )
    crew_joint_bc.add_argument("--episodes", type=int, default=5)
    crew_joint_bc.add_argument("--train-episodes", type=int, default=300)
    crew_joint_bc.add_argument("--train-seed-start", type=int, default=31000)
    crew_joint_bc.add_argument("--max-iter", type=int, default=300)
    crew_joint_bc.add_argument("--hidden", type=int, default=128)
    crew_joint_bc.add_argument("--targets", type=int, default=5)
    crew_joint_bc.add_argument("--repair-ticks", type=int, default=6)
    crew_joint_bc.add_argument("--episode-ticks", type=int, default=500)
    crew_joint_bc.add_argument("--decision-interval", type=int, default=10)
    crew_joint_bc.add_argument("--width", type=int, default=32)
    crew_joint_bc.add_argument("--height", type=int, default=32)
    crew_joint_bc.add_argument("--entity-budget", type=int, default=64)
    crew_joint_bc.add_argument("--rock-density", type=float, default=0.06)
    crew_joint_bc.add_argument("--ore-patches", type=int, default=4)
    crew_joint_bc.set_defaults(func=cmd_crew_joint_bc)

    layout_shift = subparsers.add_parser(
        "layout-shift",
        help="run the spatial layout-shift pilot",
    )
    layout_shift.add_argument(
        "--out", type=str, default="results/layout-shift"
    )
    layout_shift.add_argument(
        "--formal",
        action="store_true",
        help="use the registered fresh layout seeds",
    )
    layout_shift.add_argument(
        "--observation",
        choices=("vector", "layout-summary", "padded-grid"),
        default="layout-summary",
    )
    layout_shift.add_argument(
        "--normalize-target",
        action="store_true",
        help="predict future score per production line",
    )
    layout_shift.add_argument("--cnn-epochs", type=int, default=50)
    layout_shift.add_argument("--cnn-hidden", type=int, default=32)
    layout_shift.set_defaults(func=cmd_layout_shift)

    topology_shift = subparsers.add_parser(
        "topology-shift",
        help="run the spatial topology-shift experiment",
    )
    topology_shift.add_argument(
        "--out", type=str, default="results/topology-shift"
    )
    topology_shift.add_argument(
        "--formal",
        action="store_true",
        help="use the fresh formal topology seeds",
    )
    topology_shift.add_argument(
        "--observation",
        choices=("layout-summary", "padded-grid", "entities"),
        default="padded-grid",
    )
    topology_shift.add_argument("--cnn-epochs", type=int, default=50)
    topology_shift.add_argument("--cnn-hidden", type=int, default=32)
    topology_shift.set_defaults(func=cmd_topology_shift)

    spatial_v07 = subparsers.add_parser(
        "spatial-v07",
        help="run the factory-v0.7 spatial grammar benchmark",
    )
    spatial_v07.add_argument(
        "--out", type=str, default="results/factory-v0.7"
    )
    spatial_v07.add_argument(
        "--pilot",
        action="store_true",
        help="use the pilot spatial seeds",
    )
    spatial_v07.add_argument("--check-expected", type=str, default=None)
    spatial_v07.set_defaults(func=cmd_spatial_v07)

    merge_composition = subparsers.add_parser(
        "merge-composition",
        help="run the queue-aware merge composition experiment",
    )
    merge_composition.add_argument(
        "--out", type=str, default="results/merge-composition"
    )
    merge_composition.add_argument(
        "--pilot",
        action="store_true",
        help="use the pilot merge-composition seeds",
    )
    merge_composition.set_defaults(func=cmd_merge_composition)

    benchmark_v09 = subparsers.add_parser(
        "benchmark-v09",
        help="run the factory-v0.9 merge-composition benchmark",
    )
    benchmark_v09.add_argument(
        "--out", type=str, default="results/factory-v0.9"
    )
    benchmark_v09.add_argument("--check-expected", type=str, default=None)
    benchmark_v09.set_defaults(func=cmd_benchmark_v09)

    merge_family = subparsers.add_parser(
        "merge-family",
        help="run the generic merge-family bottleneck experiment",
    )
    merge_family.add_argument(
        "--out", type=str, default="results/merge-family"
    )
    merge_family.add_argument(
        "--pilot",
        action="store_true",
        help="use the pilot merge-family seeds",
    )
    merge_family.set_defaults(func=cmd_merge_family)

    benchmark_v10 = subparsers.add_parser(
        "benchmark-v10",
        help="run the factory-v0.10 merge-family benchmark",
    )
    benchmark_v10.add_argument(
        "--out", type=str, default="results/factory-v0.10"
    )
    benchmark_v10.add_argument("--check-expected", type=str, default=None)
    benchmark_v10.set_defaults(func=cmd_benchmark_v10)

    junction_route = subparsers.add_parser(
        "junction-route",
        help="run the junction route-control pilot",
    )
    junction_route.add_argument(
        "--out", type=str, default="results/junction-route"
    )
    junction_route.set_defaults(func=cmd_junction_route)

    benchmark_v11 = subparsers.add_parser(
        "benchmark-v11",
        help="run the factory-v0.11 junction-route benchmark",
    )
    benchmark_v11.add_argument(
        "--out", type=str, default="results/factory-v0.11"
    )
    benchmark_v11.add_argument("--check-expected", type=str, default=None)
    benchmark_v11.set_defaults(func=cmd_benchmark_v11)

    benchmark_v12 = subparsers.add_parser(
        "benchmark-v12",
        help="run the factory-v0.12 dynamic-order-arrival benchmark",
    )
    benchmark_v12.add_argument(
        "--out", type=str, default="results/factory-v0.12"
    )
    benchmark_v12.add_argument("--check-expected", type=str, default=None)
    benchmark_v12.set_defaults(func=cmd_benchmark_v12)

    benchmark_v13 = subparsers.add_parser(
        "benchmark-v13",
        help="run the factory-v0.13 root-cause graph benchmark",
    )
    benchmark_v13.add_argument(
        "--out", type=str, default="results/factory-v0.13"
    )
    benchmark_v13.add_argument("--check-expected", type=str, default=None)
    benchmark_v13.set_defaults(func=cmd_benchmark_v13)

    benchmark_v14 = subparsers.add_parser(
        "benchmark-v14",
        help="run the factory-v0.14 edge-recovery benchmark",
    )
    benchmark_v14.add_argument(
        "--out", type=str, default="results/factory-v0.14"
    )
    benchmark_v14.add_argument("--check-expected", type=str, default=None)
    benchmark_v14.set_defaults(func=cmd_benchmark_v14)

    benchmark_v15 = subparsers.add_parser(
        "benchmark-v15",
        help="run the factory-v0.15 active-intervention benchmark",
    )
    benchmark_v15.add_argument(
        "--out", type=str, default="results/factory-v0.15"
    )
    benchmark_v15.add_argument("--check-expected", type=str, default=None)
    benchmark_v15.set_defaults(func=cmd_benchmark_v15)

    benchmark_v16 = subparsers.add_parser(
        "benchmark-v16",
        help="run the factory-v0.16 latent-confounder benchmark",
    )
    benchmark_v16.add_argument(
        "--out", type=str, default="results/factory-v0.16"
    )
    benchmark_v16.add_argument("--check-expected", type=str, default=None)
    benchmark_v16.set_defaults(func=cmd_benchmark_v16)

    benchmark_v17 = subparsers.add_parser(
        "benchmark-v17",
        help="run the factory-v0.17 latent-edge benchmark",
    )
    benchmark_v17.add_argument(
        "--out", type=str, default="results/factory-v0.17"
    )
    benchmark_v17.add_argument("--check-expected", type=str, default=None)
    benchmark_v17.set_defaults(func=cmd_benchmark_v17)

    benchmark_v18 = subparsers.add_parser(
        "benchmark-v18",
        help="run the factory-v0.18 latent-cluster benchmark",
    )
    benchmark_v18.add_argument(
        "--out", type=str, default="results/factory-v0.18"
    )
    benchmark_v18.add_argument("--check-expected", type=str, default=None)
    benchmark_v18.set_defaults(func=cmd_benchmark_v18)

    benchmark_v19 = subparsers.add_parser(
        "benchmark-v19",
        help="run the factory-v0.19 hidden-node benchmark",
    )
    benchmark_v19.add_argument(
        "--out", type=str, default="results/factory-v0.19"
    )
    benchmark_v19.add_argument("--check-expected", type=str, default=None)
    benchmark_v19.set_defaults(func=cmd_benchmark_v19)

    benchmark_drone_v01 = subparsers.add_parser(
        "benchmark-drone-v01",
        help="run the draft drone-v0.1 benchmark",
    )
    benchmark_drone_v01.add_argument(
        "--out", type=str, default="results/drone-v0.1"
    )
    benchmark_drone_v01.add_argument(
        "--check-expected", type=str, default=None
    )
    benchmark_drone_v01.set_defaults(
        func=cmd_benchmark_drone_v01
    )

    benchmark_drone_v02 = subparsers.add_parser(
        "benchmark-drone-v02",
        help="run the draft drone-v0.2 benchmark",
    )
    benchmark_drone_v02.add_argument(
        "--out", type=str, default="results/drone-v0.2"
    )
    benchmark_drone_v02.add_argument(
        "--check-expected", type=str, default=None
    )
    benchmark_drone_v02.set_defaults(
        func=cmd_benchmark_drone_v02
    )

    stochastic_fault = subparsers.add_parser(
        "stochastic-fault",
        help="run stochastic fault detection under noisy sensors",
    )
    stochastic_fault.add_argument(
        "--out", type=str, default="results/stochastic-fault"
    )
    stochastic_fault.add_argument("--episodes", type=int, default=60)
    stochastic_fault.add_argument("--seed-start", type=int, default=60000)
    stochastic_fault.add_argument("--noise", type=float, default=0.10)
    stochastic_fault.add_argument("--horizon", type=int, default=20)
    stochastic_fault.add_argument("--window", type=int, default=4)
    stochastic_fault.add_argument("--fault-time-min", type=int, default=200)
    stochastic_fault.add_argument("--fault-time-max", type=int, default=420)
    stochastic_fault.add_argument(
        "--target-type",
        choices=("furnace", "assembler", "miner"),
        default="furnace",
    )
    stochastic_fault.add_argument("--repair-ticks", type=int, default=30)
    stochastic_fault.add_argument("--fault-threshold", type=int, default=20)
    stochastic_fault.set_defaults(func=cmd_stochastic_fault)

    pomdp_maintenance = subparsers.add_parser(
        "pomdp-maintenance",
        help="run POMDP preventive maintenance under hidden wear",
    )
    pomdp_maintenance.add_argument(
        "--out", type=str, default="results/pomdp-maintenance"
    )
    pomdp_maintenance.add_argument("--episode-ticks", type=int, default=500)
    pomdp_maintenance.add_argument("--decision-interval", type=int, default=10)
    pomdp_maintenance.add_argument("--success-score", type=float, default=180.0)
    pomdp_maintenance.add_argument("--fault-threshold", type=int, default=100)
    pomdp_maintenance.add_argument("--repair-ticks", type=int, default=60)
    pomdp_maintenance.add_argument("--maintenance-ticks", type=int, default=10)
    pomdp_maintenance.add_argument("--wear-rate-min", type=float, default=0.5)
    pomdp_maintenance.add_argument("--wear-rate-max", type=float, default=1.5)
    pomdp_maintenance.add_argument("--hazard-start", type=float, default=0.60)
    pomdp_maintenance.add_argument("--hazard-scale", type=float, default=0.02)
    pomdp_maintenance.add_argument("--noise", type=float, default=0.10)
    pomdp_maintenance.add_argument("--window", type=int, default=4)
    pomdp_maintenance.add_argument("--inspect-cost", type=float, default=1.0)
    pomdp_maintenance.add_argument("--repair-cost", type=float, default=5.0)
    pomdp_maintenance.add_argument("--fault-penalty", type=float, default=40.0)
    pomdp_maintenance.add_argument(
        "--target-type",
        choices=("furnace", "assembler", "miner"),
        default="furnace",
    )
    pomdp_maintenance.add_argument(
        "--test-seed-start", type=int, default=64000
    )
    pomdp_maintenance.add_argument("--test-episodes", type=int, default=20)
    pomdp_maintenance.add_argument(
        "--validation-seed-start", type=int, default=63100
    )
    pomdp_maintenance.add_argument(
        "--validation-episodes", type=int, default=20
    )
    pomdp_maintenance.add_argument(
        "--train-seed-start", type=int, default=63200
    )
    pomdp_maintenance.add_argument("--train-episodes", type=int, default=300)
    pomdp_maintenance.add_argument("--q-episodes", type=int, default=300)
    pomdp_maintenance.add_argument("--q-seed", type=int, default=90000)
    pomdp_maintenance.add_argument("--particles", type=int, default=400)
    pomdp_maintenance.add_argument("--control-gain", type=float, default=10.0)
    pomdp_maintenance.add_argument("--success-gate", type=float, default=0.60)
    pomdp_maintenance.add_argument("--check-expected", type=str, default=None)
    pomdp_maintenance.set_defaults(func=cmd_pomdp_maintenance)

    benchmark_v08 = subparsers.add_parser(
        "benchmark-v08",
        help="run the factory-v0.8 fault-tier benchmark",
    )
    benchmark_v08.add_argument(
        "--out", type=str, default="results/factory-v0.8"
    )
    benchmark_v08.add_argument("--check-expected", type=str, default=None)
    benchmark_v08.add_argument(
        "--detection-episodes", type=int, default=60
    )
    benchmark_v08.add_argument(
        "--detection-seed-start", type=int, default=60000
    )
    benchmark_v08.add_argument("--detection-noise", type=float, default=0.10)
    benchmark_v08.add_argument("--detection-horizon", type=int, default=20)
    benchmark_v08.add_argument("--detection-window", type=int, default=4)
    benchmark_v08.add_argument(
        "--detection-fault-time-min", type=int, default=200
    )
    benchmark_v08.add_argument(
        "--detection-fault-time-max", type=int, default=420
    )
    benchmark_v08.add_argument(
        "--detection-target-type",
        choices=("furnace", "assembler", "miner"),
        default="furnace",
    )
    benchmark_v08.add_argument(
        "--detection-repair-ticks", type=int, default=30
    )
    benchmark_v08.add_argument(
        "--detection-fault-threshold", type=int, default=20
    )
    benchmark_v08.add_argument("--pomdp-noise", type=float, default=0.10)
    benchmark_v08.add_argument(
        "--pomdp-repair-ticks", type=int, default=60
    )
    benchmark_v08.add_argument(
        "--pomdp-success-score", type=float, default=180.0
    )
    benchmark_v08.add_argument(
        "--pomdp-fault-penalty", type=float, default=40.0
    )
    benchmark_v08.add_argument(
        "--pomdp-test-seed-start", type=int, default=64000
    )
    benchmark_v08.add_argument(
        "--pomdp-test-episodes", type=int, default=20
    )
    benchmark_v08.add_argument(
        "--pomdp-validation-seed-start", type=int, default=63100
    )
    benchmark_v08.add_argument(
        "--pomdp-validation-episodes", type=int, default=20
    )
    benchmark_v08.add_argument(
        "--pomdp-train-seed-start", type=int, default=63200
    )
    benchmark_v08.add_argument(
        "--pomdp-train-episodes", type=int, default=300
    )
    benchmark_v08.add_argument(
        "--pomdp-q-episodes", type=int, default=300
    )
    benchmark_v08.add_argument(
        "--pomdp-particles", type=int, default=400
    )
    benchmark_v08.set_defaults(func=cmd_benchmark_v08)

    crew_communication = subparsers.add_parser(
        "crew-communication",
        help="run the local-view crew communication experiment",
    )
    crew_communication.add_argument(
        "--out", type=str, default="results/crew-communication"
    )
    crew_communication.add_argument(
        "--seeds", type=str, default="120010,120011,120012,120013,120014"
    )
    crew_communication.add_argument("--episodes", type=int, default=5)
    crew_communication.add_argument("--targets", type=int, default=5)
    crew_communication.add_argument("--repair-ticks", type=int, default=6)
    crew_communication.add_argument("--episode-ticks", type=int, default=500)
    crew_communication.add_argument("--decision-interval", type=int, default=10)
    crew_communication.add_argument("--visibility-radius", type=int, default=6)
    crew_communication.add_argument("--report-budget", type=int, default=2)
    crew_communication.add_argument("--report-delay", type=int, default=1)
    crew_communication.add_argument("--report-cost", type=float, default=0.5)
    crew_communication.add_argument("--width", type=int, default=32)
    crew_communication.add_argument("--height", type=int, default=32)
    crew_communication.add_argument("--entity-budget", type=int, default=64)
    crew_communication.add_argument("--rock-density", type=float, default=0.06)
    crew_communication.add_argument("--ore-patches", type=int, default=4)
    crew_communication.set_defaults(func=cmd_crew_communication)

    order_control = subparsers.add_parser(
        "order-control",
        help="run the seeded order-control pilot",
    )
    order_control.add_argument(
        "--out", type=str, default="results/order-control"
    )
    order_control.add_argument(
        "--seeds", type=str, default="71000,71001,71002,71003,71004"
    )
    order_control.add_argument("--episodes", type=int, default=5)
    order_control.add_argument("--q-episodes", type=int, default=100)
    order_control.add_argument("--success-value", type=int, default=160)
    order_control.set_defaults(func=cmd_order_control)

    order_arrival = subparsers.add_parser(
        "order-arrival",
        help="run dynamic order arrivals with a noisy forecast",
    )
    order_arrival.add_argument(
        "--out", type=str, default="results/order-arrival"
    )
    order_arrival.add_argument(
        "--seeds", type=str, default="700,701,702,703,704,705,706,707,708,709"
    )
    order_arrival.add_argument("--train-seed-start", type=int, default=800)
    order_arrival.add_argument("--train-episodes", type=int, default=100)
    order_arrival.add_argument("--q-episodes", type=int, default=300)
    order_arrival.add_argument("--success-value", type=int, default=230)
    order_arrival.add_argument("--deadline-min", type=int, default=20)
    order_arrival.add_argument("--deadline-max", type=int, default=40)
    order_arrival.add_argument("--signal-accuracy", type=float, default=0.7)
    order_arrival.set_defaults(func=cmd_order_arrival)

    production_mix = subparsers.add_parser(
        "production-mix",
        help="run the opt-in gear/component production-mix pilot",
    )
    production_mix.add_argument(
        "--out", type=str, default="results/production-mix"
    )
    production_mix.add_argument(
        "--seeds", type=str, default="70000,70001,70002,70003,70004"
    )
    production_mix.add_argument("--episodes", type=int, default=5)
    production_mix.add_argument("--q-episodes", type=int, default=50)
    production_mix.add_argument("--success-score", type=int, default=200)
    production_mix.set_defaults(func=cmd_production_mix)

    replay_browser = subparsers.add_parser(
        "replay-browser",
        help="list or summarize replay.json files",
    )
    replay_browser.add_argument("--root", type=str, default="datasets")
    replay_browser.add_argument("--show", type=str, default=None)
    replay_browser.add_argument("--limit", type=int, default=50)
    replay_browser.set_defaults(func=cmd_replay_browser)

    task_cards = subparsers.add_parser(
        "task-cards",
        help="list or print task cards",
    )
    task_cards.add_argument("--root", type=str, default="docs/tasks")
    task_cards.add_argument("--show", type=str, default=None)
    task_cards.set_defaults(func=cmd_task_cards)

    efficiency = subparsers.add_parser(
        "efficiency",
        help="build the cross-task efficiency table",
    )
    efficiency.add_argument(
        "--out", type=str, default="results/efficiency"
    )
    efficiency.add_argument("--repeats", type=int, default=3)
    efficiency.add_argument("--world-ticks", type=int, default=1000)
    efficiency.set_defaults(func=cmd_efficiency)

    generative_audit = subparsers.add_parser(
        "generative-audit",
        help="audit structural diversity for a generative pilot",
    )
    generative_audit.add_argument(
        "--out", type=str, default="results/generative-audit"
    )
    generative_audit.add_argument("--seeds", type=int, default=100)
    generative_audit.add_argument("--seed-start", type=int, default=0)
    generative_audit.set_defaults(func=cmd_generative_audit)

    benchmark_v03 = subparsers.add_parser(
        "benchmark-v03",
        help="run the factory-v0.3 benchmark candidate",
    )
    benchmark_v03.add_argument(
        "--out", type=str, default="results/factory-v0.3"
    )
    benchmark_v03.add_argument("--expected", type=str, default=None)
    benchmark_v03.add_argument("--check-expected", type=str, default=None)
    benchmark_v03.add_argument(
        "--skip-v02-planning",
        action="store_true",
        help="skip the expensive v0.2 planning block",
    )
    benchmark_v03.add_argument(
        "--skip-diagnostics",
        action="store_true",
        help="skip fault/power diagnostics",
    )
    benchmark_v03.add_argument(
        "--skip-production",
        action="store_true",
        help="skip the production-mix diagnostic",
    )
    benchmark_v03.set_defaults(func=cmd_benchmark_v03)

    fault_calibration = subparsers.add_parser(
        "fault-calibration",
        help="run fault calibration on hard onset views",
    )
    fault_calibration.add_argument(
        "--out", type=str, default="results/fault-calibration"
    )
    fault_calibration.add_argument("--episodes", type=int, default=40)
    fault_calibration.add_argument("--seed-start", type=int, default=55000)
    fault_calibration.add_argument("--horizon", type=int, default=10)
    fault_calibration.add_argument("--sample-interval", type=int, default=5)
    fault_calibration.add_argument("--noise", type=float, default=0.30)
    fault_calibration.set_defaults(func=cmd_fault_calibration)

    maintenance_calibration = subparsers.add_parser(
        "maintenance-calibration",
        help="run preventive-maintenance risk calibration",
    )
    maintenance_calibration.add_argument(
        "--out", type=str, default="results/maintenance-calibration"
    )
    maintenance_calibration.add_argument("--episodes", type=int, default=60)
    maintenance_calibration.add_argument(
        "--seed-start", type=int, default=61000
    )
    maintenance_calibration.add_argument("--horizon", type=int, default=10)
    maintenance_calibration.add_argument(
        "--maintenance-probability", type=float, default=0.05
    )
    maintenance_calibration.set_defaults(func=cmd_maintenance_calibration)

    fault_benchmark = subparsers.add_parser(
        "fault-benchmark",
        help="run the opt-in fault-mechanic debug benchmark",
    )
    fault_benchmark.add_argument("--out", type=str, default="results/fault-benchmark")
    fault_benchmark.add_argument("--episodes", type=int, default=40)
    fault_benchmark.add_argument("--seed-start", type=int, default=0)
    fault_benchmark.add_argument("--threshold", type=int, default=20)
    fault_benchmark.add_argument("--repair-ticks", type=int, default=30)
    fault_benchmark.add_argument("--horizon", type=int, default=50)
    fault_benchmark.add_argument("--sample-interval", type=int, default=10)
    fault_benchmark.set_defaults(func=cmd_fault_benchmark)

    fault_power = subparsers.add_parser(
        "fault-power",
        help="run the fault + power interaction control benchmark",
    )
    fault_power.add_argument("--out", type=str, default="results/fault-power")
    fault_power.add_argument("--episodes", type=int, default=5)
    fault_power.add_argument("--train-episodes", type=int, default=100)
    fault_power.add_argument("--capacity", type=int, default=5)
    fault_power.add_argument("--threshold", type=int, default=5)
    fault_power.add_argument("--repair-ticks", type=int, default=10)
    fault_power.add_argument("--repair-cost", type=float, default=1.0)
    fault_power.add_argument("--success-score", type=int, default=100)
    fault_power.set_defaults(func=cmd_fault_power)

    power_benchmark = subparsers.add_parser(
        "power-benchmark",
        help="run the opt-in power-grid debug benchmark",
    )
    power_benchmark.add_argument("--out", type=str, default="results/power-benchmark")
    power_benchmark.add_argument("--episodes", type=int, default=40)
    power_benchmark.add_argument("--seed-start", type=int, default=0)
    power_benchmark.add_argument("--generators", type=int, default=1)
    power_benchmark.add_argument("--capacity", type=int, default=9)
    power_benchmark.add_argument("--radius", type=int, default=8)
    power_benchmark.add_argument("--load-jitter", type=int, default=0)
    power_benchmark.add_argument("--capacity-jitter", type=int, default=0)
    power_benchmark.add_argument("--variation-period", type=int, default=20)
    power_benchmark.set_defaults(func=cmd_power_benchmark)

    fault_recovery = subparsers.add_parser(
        "fault-recovery",
        help="run the noop-vs-repair fault recovery benchmark",
    )
    fault_recovery.add_argument("--out", type=str, default="results/fault-recovery")
    fault_recovery.add_argument("--episodes", type=int, default=5)
    fault_recovery.add_argument("--train-episodes", type=int, default=100)
    fault_recovery.add_argument("--threshold", type=int, default=20)
    fault_recovery.add_argument("--repair-ticks", type=int, default=30)
    fault_recovery.add_argument("--repair-cost", type=float, default=1.0)
    fault_recovery.add_argument("--success-score", type=int, default=250)
    fault_recovery.set_defaults(func=cmd_fault_recovery)

    power_allocation = subparsers.add_parser(
        "power-allocation",
        help="run the power-allocation control benchmark",
    )
    power_allocation.add_argument("--out", type=str, default="results/power-allocation")
    power_allocation.add_argument("--episodes", type=int, default=5)
    power_allocation.add_argument("--train-episodes", type=int, default=100)
    power_allocation.add_argument("--capacity", type=int, default=5)
    power_allocation.add_argument("--success-score", type=int, default=100)
    power_allocation.add_argument("--load-jitter", type=int, default=0)
    power_allocation.add_argument("--capacity-jitter", type=int, default=0)
    power_allocation.add_argument("--variation-period", type=int, default=20)
    power_allocation.set_defaults(func=cmd_power_allocation)

    coverage_suite = subparsers.add_parser(
        "coverage-suite",
        help="run the factory-v0.4 coverage suite",
    )
    coverage_suite.add_argument("--out", type=str, default="results/factory-v0.4-coverage")
    coverage_suite.add_argument("--fast", action="store_true")
    coverage_suite.add_argument("--skip-reliability", action="store_true")
    coverage_suite.add_argument("--skip-wired", action="store_true")
    coverage_suite.add_argument("--skip-partial", action="store_true")
    coverage_suite.add_argument("--skip-crew-schedule", action="store_true")
    coverage_suite.add_argument("--skip-crew-triage", action="store_true")
    coverage_suite.add_argument("--skip-preventive-wire", action="store_true")
    coverage_suite.add_argument("--skip-recipe-choice", action="store_true")
    coverage_suite.add_argument(
        "--skip-maintenance-threshold", action="store_true"
    )
    coverage_suite.add_argument("--skip-sequence", action="store_true")
    coverage_suite.add_argument("--expected", type=str)
    coverage_suite.add_argument("--check-expected", type=str)
    coverage_suite.add_argument("--include-mpnn", action="store_true")
    coverage_suite.set_defaults(func=cmd_coverage_suite)

    assembly_suite = subparsers.add_parser(
        "assembly-suite",
        help="run the factory-v0.5 assembly-edge suite",
    )
    assembly_suite.add_argument(
        "--out", type=str, default="results/factory-v0.5-assembly"
    )
    assembly_suite.add_argument("--fast", action="store_true")
    assembly_suite.add_argument("--expected", type=str)
    assembly_suite.add_argument("--check-expected", type=str)
    assembly_suite.set_defaults(func=cmd_assembly_suite)

    partial_throughput = subparsers.add_parser(
        "partial-throughput",
        help="run the masked-window throughput benchmark",
    )
    partial_throughput.add_argument("--out", type=str, default="results/partial-throughput")
    partial_throughput.add_argument("--episodes", type=int, default=100)
    partial_throughput.add_argument("--warmup-ticks", type=int, default=150)
    partial_throughput.add_argument("--episode-ticks", type=int, default=300)
    partial_throughput.add_argument("--sample-interval", type=int, default=10)
    partial_throughput.add_argument("--horizon", type=int, default=50)
    partial_throughput.add_argument("--dropout", type=float, default=0.6)
    partial_throughput.add_argument("--window", type=int, default=4)
    partial_throughput.add_argument("--sequence-epochs", type=int, default=30)
    partial_throughput.add_argument("--sequence-hidden", type=int, default=16)
    partial_throughput.add_argument("--sequence-layers", type=int, default=1)
    partial_throughput.add_argument("--skip-sequence", action="store_true")
    partial_throughput.set_defaults(func=cmd_partial_throughput)

    reliability_contract = subparsers.add_parser(
        "reliability-contract",
        help="run the risk-sensitive reliability-contract selection task",
    )
    reliability_contract.add_argument(
        "--out", type=str, default="results/reliability-contract"
    )
    reliability_contract.add_argument("--episodes-per-block", type=int, default=10)
    reliability_contract.add_argument("--train-block-start", type=int, default=600)
    reliability_contract.add_argument("--train-block-end", type=int, default=998)
    reliability_contract.add_argument("--test-block-start", type=int, default=601)
    reliability_contract.add_argument("--test-block-end", type=int, default=999)
    reliability_contract.add_argument("--bootstrap-samples", type=int, default=2000)
    reliability_contract.set_defaults(func=cmd_reliability_contract)

    wire_repair = subparsers.add_parser(
        "wire-repair",
        help="run the wired-power wire-repair control benchmark",
    )
    wire_repair.add_argument("--out", type=str, default="results/wire-repair")
    wire_repair.add_argument("--episodes", type=int, default=5)
    wire_repair.add_argument("--train-episodes", type=int, default=100)
    wire_repair.add_argument("--seeds", type=str, default="0,1,2")
    wire_repair.add_argument("--train-seed-start", type=int, default=1000)
    wire_repair.add_argument("--repair-budget", type=int, default=2)
    wire_repair.add_argument("--repair-ticks", type=int, default=60)
    wire_repair.add_argument("--repair-cost", type=float, default=1.0)
    wire_repair.add_argument("--success-score", type=int, default=150)
    wire_repair.add_argument("--capacity", type=int, default=12)
    wire_repair.set_defaults(func=cmd_wire_repair)

    wired_cascade = subparsers.add_parser(
        "wired-cascade",
        help="run the wired-power cascade-size prediction benchmark",
    )
    wired_cascade.add_argument("--out", type=str, default="results/wired-cascade")
    wired_cascade.add_argument("--layouts", type=int, default=200)
    wired_cascade.add_argument("--seed-start", type=int, default=500)
    wired_cascade.add_argument("--max-faults", type=int, default=10)
    wired_cascade.add_argument("--mpnn-epochs", type=int, default=50)
    wired_cascade.add_argument("--mpnn-hidden", type=int, default=32)
    wired_cascade.add_argument("--mpnn-layers", type=int, default=2)
    wired_cascade.add_argument("--skip-mpnn", action="store_true")
    wired_cascade.set_defaults(func=cmd_wired_cascade)

    multi_crew = subparsers.add_parser(
        "multi-crew",
        help="run the two-crew repair coordination benchmark",
    )
    multi_crew.add_argument("--out", type=str, default="results/multi-crew")
    multi_crew.add_argument("--episodes", type=int, default=5)
    multi_crew.add_argument("--train-episodes", type=int, default=500)
    multi_crew.add_argument(
        "--seeds", type=str, default="1000,1001,1002,1003,1004"
    )
    multi_crew.add_argument("--train-seed-start", type=int, default=30000)
    multi_crew.add_argument("--loop-failure", type=int, default=90)
    multi_crew.add_argument("--small-failure", type=int, default=110)
    multi_crew.add_argument("--large-failure", type=int, default=130)
    multi_crew.add_argument("--success-score", type=int, default=150)
    multi_crew.set_defaults(func=cmd_multi_crew)

    crew_ranker = subparsers.add_parser(
        "crew-ranker",
        help="run rollout-ranked two-crew assignment",
    )
    crew_ranker.add_argument(
        "--out", type=str, default="results/crew-ranker"
    )
    crew_ranker.add_argument(
        "--seeds", type=str, default=",".join(str(seed) for seed in range(3000, 3040))
    )
    crew_ranker.add_argument("--train-seed-start", type=int, default=26000)
    crew_ranker.add_argument("--train-episodes", type=int, default=150)
    crew_ranker.add_argument("--max-iter", type=int, default=200)
    crew_ranker.add_argument("--loop-failure", type=int, default=90)
    crew_ranker.add_argument("--small-failure", type=int, default=110)
    crew_ranker.add_argument("--large-failure", type=int, default=130)
    crew_ranker.add_argument("--success-score", type=int, default=150)
    crew_ranker.set_defaults(func=cmd_crew_ranker)

    layout_grammar = subparsers.add_parser(
        "layout-grammar",
        help="audit the splitter/merger layout grammar",
    )
    layout_grammar.add_argument(
        "--out", type=str, default="results/layout-grammar"
    )
    layout_grammar.add_argument("--seeds", type=int, default=2000)
    layout_grammar.add_argument("--seed-start", type=int, default=0)
    layout_grammar.set_defaults(func=cmd_layout_grammar)

    layout_generation = subparsers.add_parser(
        "layout-generation",
        help="audit token-level layout generation",
    )
    layout_generation.add_argument(
        "--out", type=str, default="results/layout-generation"
    )
    layout_generation.add_argument("--train-layouts", type=int, default=2000)
    layout_generation.add_argument("--samples", type=int, default=200)
    layout_generation.add_argument("--seed-start", type=int, default=20000)
    layout_generation.add_argument("--order", type=int, default=3)
    layout_generation.set_defaults(func=cmd_layout_generation)

    layout_actions = subparsers.add_parser(
        "layout-actions",
        help="audit grammar-aware layout action policies",
    )
    layout_actions.add_argument(
        "--out", type=str, default="results/layout-actions"
    )
    layout_actions.add_argument("--train-layouts", type=int, default=2000)
    layout_actions.add_argument("--samples", type=int, default=200)
    layout_actions.add_argument("--seed-start", type=int, default=30000)
    layout_actions.set_defaults(func=cmd_layout_actions)

    layout_gru = subparsers.add_parser(
        "layout-gru",
        help="audit GRU token layout generation",
    )
    layout_gru.add_argument(
        "--out", type=str, default="results/layout-gru"
    )
    layout_gru.add_argument("--train-layouts", type=int, default=2000)
    layout_gru.add_argument("--samples", type=int, default=200)
    layout_gru.add_argument("--seed-start", type=int, default=30000)
    layout_gru.add_argument("--epochs", type=int, default=12)
    layout_gru.set_defaults(func=cmd_layout_gru)

    layout_action_neural = subparsers.add_parser(
        "layout-action-neural",
        help="audit the neural rewrite-action layout policy",
    )
    layout_action_neural.add_argument(
        "--out", type=str, default="results/layout-action-neural"
    )
    layout_action_neural.add_argument("--train-layouts", type=int, default=2000)
    layout_action_neural.add_argument("--samples", type=int, default=200)
    layout_action_neural.add_argument("--seed-start", type=int, default=40000)
    layout_action_neural.add_argument("--epochs", type=int, default=60)
    layout_action_neural.set_defaults(func=cmd_layout_action_neural)

    layout_conditional = subparsers.add_parser(
        "layout-conditional",
        help="audit maximum-throughput conditional layout generation",
    )
    layout_conditional.add_argument(
        "--out", type=str, default="results/layout-conditional"
    )
    layout_conditional.add_argument("--train-layouts", type=int, default=2000)
    layout_conditional.add_argument("--samples", type=int, default=200)
    layout_conditional.add_argument("--seed-start", type=int, default=70000)
    layout_conditional.add_argument("--eval-start", type=int, default=80000)
    layout_conditional.set_defaults(func=cmd_layout_conditional)

    layout_conditional_neural = subparsers.add_parser(
        "layout-conditional-neural",
        help="audit the neural maximum-throughput layout policy",
    )
    layout_conditional_neural.add_argument(
        "--out", type=str, default="results/layout-conditional-neural"
    )
    layout_conditional_neural.add_argument(
        "--train-layouts", type=int, default=2000
    )
    layout_conditional_neural.add_argument("--samples", type=int, default=200)
    layout_conditional_neural.add_argument(
        "--seed-start", type=int, default=70000
    )
    layout_conditional_neural.add_argument(
        "--eval-start", type=int, default=90000
    )
    layout_conditional_neural.add_argument("--epochs", type=int, default=60)
    layout_conditional_neural.set_defaults(
        func=cmd_layout_conditional_neural
    )

    layout_structural = subparsers.add_parser(
        "layout-structural",
        help="audit the layout-aware structural policy",
    )
    layout_structural.add_argument(
        "--out", type=str, default="results/layout-structural"
    )
    layout_structural.add_argument("--train-layouts", type=int, default=2000)
    layout_structural.add_argument("--samples", type=int, default=200)
    layout_structural.add_argument("--seed-start", type=int, default=70000)
    layout_structural.add_argument("--eval-start", type=int, default=100000)
    layout_structural.add_argument("--epochs", type=int, default=60)
    layout_structural.set_defaults(func=cmd_layout_structural)

    layout_graph = subparsers.add_parser(
        "layout-graph",
        help="audit the graph/tree layout policy",
    )
    layout_graph.add_argument(
        "--out", type=str, default="results/layout-graph"
    )
    layout_graph.add_argument("--train-layouts", type=int, default=2000)
    layout_graph.add_argument("--samples", type=int, default=200)
    layout_graph.add_argument("--seed-start", type=int, default=70000)
    layout_graph.add_argument("--eval-start", type=int, default=110000)
    layout_graph.add_argument("--epochs", type=int, default=60)
    layout_graph.add_argument("--layers", type=int, default=3)
    layout_graph.set_defaults(func=cmd_layout_graph)

    junction_audit = subparsers.add_parser(
        "junction-audit",
        help="audit world split/merge throughput and backpressure",
    )
    junction_audit.add_argument(
        "--out", type=str, default="results/junction-audit"
    )
    junction_audit.add_argument("--ticks", type=int, default=500)
    junction_audit.set_defaults(func=cmd_junction_audit)

    junction_task_audit = subparsers.add_parser(
        "junction-task-audit",
        help="audit the fixed-downstream junction topology task",
    )
    junction_task_audit.add_argument(
        "--out", type=str, default="results/junction-task"
    )
    junction_task_audit.add_argument("--ticks", type=int, default=500)
    junction_task_audit.set_defaults(func=cmd_junction_task_audit)

    junction_ranking_audit = subparsers.add_parser(
        "junction-ranking-audit",
        help="check macro junction throughput-ranker label diversity",
    )
    junction_ranking_audit.add_argument(
        "--out", type=str, default="results/junction-ranking"
    )
    junction_ranking_audit.add_argument("--ticks", type=int, default=500)
    junction_ranking_audit.set_defaults(
        func=cmd_junction_ranking_audit
    )

    junction_backpressure = subparsers.add_parser(
        "junction-backpressure",
        help="predict world junction backpressure from layout graphs",
    )
    junction_backpressure.add_argument(
        "--out", type=str, default="results/junction-backpressure"
    )
    junction_backpressure.add_argument("--ticks", type=int, default=500)
    junction_backpressure.set_defaults(
        func=cmd_junction_backpressure
    )

    junction_control_audit = subparsers.add_parser(
        "junction-control-audit",
        help="audit the free-form junction control environment",
    )
    junction_control_audit.add_argument(
        "--out", type=str, default="results/junction-control"
    )
    junction_control_audit.add_argument("--ticks", type=int, default=500)
    junction_control_audit.add_argument(
        "--random-episodes", type=int, default=50
    )
    junction_control_audit.set_defaults(
        func=cmd_junction_control_audit
    )

    junction_search_audit = subparsers.add_parser(
        "junction-search-audit",
        help="compare CEM and random search on junction control",
    )
    junction_search_audit.add_argument(
        "--out", type=str, default="results/junction-search"
    )
    junction_search_audit.add_argument("--population", type=int, default=64)
    junction_search_audit.add_argument("--iterations", type=int, default=30)
    junction_search_audit.add_argument(
        "--random-episodes", type=int, default=200
    )
    junction_search_audit.set_defaults(
        func=cmd_junction_search_audit
    )

    junction_order_audit = subparsers.add_parser(
        "junction-order-audit",
        help="audit build-order-aware junction control",
    )
    junction_order_audit.add_argument(
        "--out", type=str, default="results/junction-order"
    )
    junction_order_audit.add_argument("--ticks", type=int, default=500)
    junction_order_audit.add_argument(
        "--build-interval", type=int, default=10
    )
    junction_order_audit.add_argument(
        "--random-episodes", type=int, default=50
    )
    junction_order_audit.set_defaults(
        func=cmd_junction_order_audit
    )

    crew_layout_ranker = subparsers.add_parser(
        "crew-layout-ranker",
        help="run rollout-ranked assignment on twin-line layouts",
    )
    crew_layout_ranker.add_argument(
        "--out", type=str, default="results/crew-layout-ranker"
    )
    crew_layout_ranker.add_argument(
        "--seeds", type=str, default="9000,9001,9002,9003,9004,9005,9006,9007,9008,9009"
    )
    crew_layout_ranker.add_argument("--train-seed-start", type=int, default=80000)
    crew_layout_ranker.add_argument("--train-episodes", type=int, default=150)
    crew_layout_ranker.add_argument("--max-iter", type=int, default=200)
    crew_layout_ranker.set_defaults(func=cmd_crew_layout_ranker)

    causal_remove = subparsers.add_parser(
        "causal-remove",
        help="run counterfactual entity-removal prediction",
    )
    causal_remove.add_argument(
        "--out", type=str, default="results/causal-remove"
    )
    causal_remove.add_argument("--episodes", type=int, default=40)
    causal_remove.add_argument("--seed-start", type=int, default=57000)
    causal_remove.set_defaults(func=cmd_causal_remove)

    root_cause = subparsers.add_parser(
        "root-cause",
        help="run root-cause diagnosis on a fault-propagation graph",
    )
    root_cause.add_argument(
        "--out", type=str, default="results/root-cause"
    )
    root_cause.add_argument("--pilot", action="store_true")
    root_cause.add_argument("--train-seed-start", type=int, default=95000)
    root_cause.add_argument("--val-seed-start", type=int, default=97000)
    root_cause.add_argument("--test-seed-start", type=int, default=99000)
    root_cause.add_argument("--train-episodes", type=int, default=160)
    root_cause.add_argument("--val-episodes", type=int, default=80)
    root_cause.add_argument("--test-episodes", type=int, default=160)
    root_cause.add_argument("--noise", type=float, default=0.05)
    root_cause.set_defaults(func=cmd_root_cause)

    edge_recovery = subparsers.add_parser(
        "edge-recovery",
        help="run edge recovery from intervention responses",
    )
    edge_recovery.add_argument(
        "--out", type=str, default="results/edge-recovery"
    )
    edge_recovery.add_argument("--pilot", action="store_true")
    edge_recovery.add_argument("--train-seed-start", type=int, default=75000)
    edge_recovery.add_argument("--val-seed-start", type=int, default=77000)
    edge_recovery.add_argument("--test-seed-start", type=int, default=79000)
    edge_recovery.add_argument("--train-graphs", type=int, default=80)
    edge_recovery.add_argument("--val-graphs", type=int, default=40)
    edge_recovery.add_argument("--test-graphs", type=int, default=80)
    edge_recovery.add_argument("--interventions", type=int, default=16)
    edge_recovery.add_argument("--noise", type=float, default=0.05)
    edge_recovery.set_defaults(func=cmd_edge_recovery)

    active_scale_voi = subparsers.add_parser(
        "active-scale-voi",
        help="run VOI acquisition at the sixteen-node scale",
    )
    active_scale_voi.add_argument(
        "--out", type=str, default="results/active-scale-voi"
    )
    active_scale_voi.add_argument("--pilot", action="store_true")
    active_scale_voi.set_defaults(func=cmd_active_scale_voi)

    active_scale = subparsers.add_parser(
        "active-scale",
        help="run sixteen-node active intervention scale diagnostic",
    )
    active_scale.add_argument(
        "--out", type=str, default="results/active-scale"
    )
    active_scale.add_argument("--pilot", action="store_true")
    active_scale.set_defaults(func=cmd_active_scale)

    active_voi = subparsers.add_parser(
        "active-voi",
        help="run value-of-information acquisition for active intervention",
    )
    active_voi.add_argument(
        "--out", type=str, default="results/active-voi"
    )
    active_voi.add_argument("--pilot", action="store_true")
    active_voi.set_defaults(func=cmd_active_voi)

    active_learned = subparsers.add_parser(
        "active-learned",
        help="run learned acquisition for active intervention",
    )
    active_learned.add_argument(
        "--out", type=str, default="results/active-learned"
    )
    active_learned.add_argument("--pilot", action="store_true")
    active_learned.set_defaults(func=cmd_active_learned)

    active_intervention = subparsers.add_parser(
        "active-intervention",
        help="run adaptive intervention selection for edge recovery",
    )
    active_intervention.add_argument(
        "--out", type=str, default="results/active-intervention"
    )
    active_intervention.add_argument("--pilot", action="store_true")
    active_intervention.add_argument("--train-seed-start", type=int, default=85000)
    active_intervention.add_argument("--val-seed-start", type=int, default=87000)
    active_intervention.add_argument("--test-seed-start", type=int, default=89000)
    active_intervention.add_argument("--train-graphs", type=int, default=80)
    active_intervention.add_argument("--val-graphs", type=int, default=40)
    active_intervention.add_argument("--test-graphs", type=int, default=80)
    active_intervention.add_argument("--budget", type=int, default=8)
    active_intervention.add_argument("--noise", type=float, default=0.05)
    active_intervention.set_defaults(func=cmd_active_intervention)

    latent_confounder = subparsers.add_parser(
        "latent-confounder",
        help="run latent-confounder-robust edge recovery",
    )
    latent_confounder.add_argument(
        "--out", type=str, default="results/latent-confounder"
    )
    latent_confounder.add_argument("--pilot", action="store_true")
    latent_confounder.add_argument("--train-seed-start", type=int, default=105000)
    latent_confounder.add_argument("--val-seed-start", type=int, default=107000)
    latent_confounder.add_argument("--test-seed-start", type=int, default=109000)
    latent_confounder.add_argument("--train-graphs", type=int, default=80)
    latent_confounder.add_argument("--val-graphs", type=int, default=40)
    latent_confounder.add_argument("--test-graphs", type=int, default=80)
    latent_confounder.add_argument("--interventions", type=int, default=24)
    latent_confounder.add_argument("--noise", type=float, default=0.05)
    latent_confounder.add_argument("--confounders", type=int, default=2)
    latent_confounder.add_argument(
        "--children-per-confounder", type=int, default=3
    )
    latent_confounder.set_defaults(func=cmd_latent_confounder)

    latent_edge = subparsers.add_parser(
        "latent-edge",
        help="run latent-edge recovery",
    )
    latent_edge.add_argument(
        "--out", type=str, default="results/latent-edge"
    )
    latent_edge.add_argument("--pilot", action="store_true")
    latent_edge.add_argument("--train-seed-start", type=int, default=110000)
    latent_edge.add_argument("--val-seed-start", type=int, default=112000)
    latent_edge.add_argument("--test-seed-start", type=int, default=113000)
    latent_edge.add_argument("--train-graphs", type=int, default=80)
    latent_edge.add_argument("--val-graphs", type=int, default=40)
    latent_edge.add_argument("--test-graphs", type=int, default=80)
    latent_edge.add_argument("--interventions", type=int, default=24)
    latent_edge.add_argument("--noise", type=float, default=0.05)
    latent_edge.add_argument("--confounders", type=int, default=2)
    latent_edge.add_argument(
        "--children-per-confounder", type=int, default=3
    )
    latent_edge.set_defaults(func=cmd_latent_edge)

    latent_cluster = subparsers.add_parser(
        "latent-cluster",
        help="run latent-cluster recovery",
    )
    latent_cluster.add_argument(
        "--out", type=str, default="results/latent-cluster"
    )
    latent_cluster.add_argument("--pilot", action="store_true")
    latent_cluster.add_argument("--train-seed-start", type=int, default=120000)
    latent_cluster.add_argument("--val-seed-start", type=int, default=122000)
    latent_cluster.add_argument("--test-seed-start", type=int, default=123000)
    latent_cluster.add_argument("--train-graphs", type=int, default=80)
    latent_cluster.add_argument("--val-graphs", type=int, default=40)
    latent_cluster.add_argument("--test-graphs", type=int, default=80)
    latent_cluster.add_argument("--interventions", type=int, default=16)
    latent_cluster.add_argument("--noise", type=float, default=0.05)
    latent_cluster.set_defaults(func=cmd_latent_cluster)

    hidden_node = subparsers.add_parser(
        "hidden-node",
        help="run hidden-node identity recovery",
    )
    hidden_node.add_argument(
        "--out", type=str, default="results/hidden-node"
    )
    hidden_node.add_argument("--pilot", action="store_true")
    hidden_node.add_argument("--train-seed-start", type=int, default=130000)
    hidden_node.add_argument("--val-seed-start", type=int, default=132000)
    hidden_node.add_argument("--test-seed-start", type=int, default=133000)
    hidden_node.add_argument("--train-graphs", type=int, default=80)
    hidden_node.add_argument("--val-graphs", type=int, default=40)
    hidden_node.add_argument("--test-graphs", type=int, default=80)
    hidden_node.add_argument("--interventions", type=int, default=16)
    hidden_node.add_argument("--noise", type=float, default=0.05)
    hidden_node.set_defaults(func=cmd_hidden_node)

    hidden_count = subparsers.add_parser(
        "hidden-count",
        help="run count-aware hidden-node decoding",
    )
    hidden_count.add_argument(
        "--out", type=str, default="results/hidden-count"
    )
    hidden_count.add_argument("--pilot", action="store_true")
    hidden_count.set_defaults(func=cmd_hidden_count)

    hidden_overlap = subparsers.add_parser(
        "hidden-overlap",
        help="audit overlapping hidden-child recovery",
    )
    hidden_overlap.add_argument(
        "--out", type=str, default="results/hidden-overlap"
    )
    hidden_overlap.add_argument("--pilot", action="store_true")
    hidden_overlap.set_defaults(func=cmd_hidden_overlap)

    hidden_factor = subparsers.add_parser(
        "hidden-factor",
        help="audit factor/NMF decoding for overlapping hidden children",
    )
    hidden_factor.add_argument(
        "--out", type=str, default="results/hidden-factor"
    )
    hidden_factor.add_argument("--pilot", action="store_true")
    hidden_factor.set_defaults(func=cmd_hidden_factor)

    hidden_residual = subparsers.add_parser(
        "hidden-residual",
        help="audit oracle DAG residualization for overlapping hidden children",
    )
    hidden_residual.add_argument(
        "--out", type=str, default="results/hidden-residual"
    )
    hidden_residual.add_argument("--pilot", action="store_true")
    hidden_residual.set_defaults(func=cmd_hidden_residual)

    hidden_learned_residual = subparsers.add_parser(
        "hidden-learned-residual",
        help="audit learned-edge residualization for overlapping hidden children",
    )
    hidden_learned_residual.add_argument(
        "--out", type=str, default="results/hidden-learned-residual"
    )
    hidden_learned_residual.add_argument("--pilot", action="store_true")
    hidden_learned_residual.set_defaults(
        func=cmd_hidden_learned_residual
    )

    hidden_graph = subparsers.add_parser(
        "hidden-graph",
        help="audit full latent-graph skeleton recovery",
    )
    hidden_graph.add_argument(
        "--out", type=str, default="results/hidden-graph"
    )
    hidden_graph.add_argument("--pilot", action="store_true")
    hidden_graph.set_defaults(func=cmd_hidden_graph)

    benchmark_v02 = subparsers.add_parser(
        "benchmark-v02",
        help="run the frozen factory-v0.2 benchmark",
    )
    benchmark_v02.add_argument(
        "--out", type=str, default="results/factory-v0.2"
    )
    benchmark_v02.add_argument(
        "--expected",
        type=str,
        default=None,
        help="write the compact frozen expected summary to this path",
    )
    benchmark_v02.add_argument(
        "--check-expected",
        type=str,
        default=None,
        help="compare the run against a frozen expected summary",
    )
    benchmark_v02.add_argument(
        "--skip-planning",
        action="store_true",
        help="skip the expensive planning block (cheap regression check)",
    )
    benchmark_v02.add_argument(
        "--skip-diagnostics",
        action="store_true",
        help="skip the fault/power diagnostic blocks",
    )
    benchmark_v02.set_defaults(func=cmd_benchmark_v02)

    wizard = subparsers.add_parser(
        "wizard",
        help="interactive wizard for common commands",
    )
    wizard.add_argument(
        "--dry-run",
        action="store_true",
        help="print the selected command without running it",
    )
    wizard.set_defaults(func=cmd_wizard)

    planning_triage = subparsers.add_parser(
        "planning-triage",
        help="run model-based planning on three-bridge triage",
    )
    planning_triage.add_argument(
        "--out", type=str, default="results/planning-triage"
    )
    planning_triage.add_argument(
        "--seeds", type=str, default="48000,48001,48002,48003,48004"
    )
    planning_triage.add_argument("--model-seed-start", type=int, default=50000)
    planning_triage.add_argument("--population", type=int, default=32)
    planning_triage.add_argument("--elites", type=int, default=8)
    planning_triage.add_argument("--iterations", type=int, default=6)
    planning_triage.add_argument("--random-samples", type=int, default=128)
    planning_triage.add_argument("--model-sequences", type=int, default=300)
    planning_triage.add_argument("--model-seeds", type=int, default=8)
    planning_triage.set_defaults(func=cmd_planning_triage)

    planning_transition = subparsers.add_parser(
        "planning-transition",
        help="run transition-model CEM on three-bridge triage",
    )
    planning_transition.add_argument(
        "--out", type=str, default="results/planning-transition"
    )
    planning_transition.add_argument(
        "--seeds", type=str, default="49000,49001,49002,49003,49004"
    )
    planning_transition.add_argument(
        "--train-seed-start", type=int, default=52000
    )
    planning_transition.add_argument(
        "--eval-seed-start", type=int, default=53000
    )
    planning_transition.add_argument("--train-seeds", type=int, default=8)
    planning_transition.add_argument("--eval-seeds", type=int, default=2)
    planning_transition.add_argument("--ridge", type=float, default=1.0)
    planning_transition.add_argument("--max-sequences", type=int, default=256)
    planning_transition.add_argument("--population", type=int, default=32)
    planning_transition.add_argument("--elites", type=int, default=8)
    planning_transition.add_argument("--iterations", type=int, default=6)
    planning_transition.add_argument(
        "--random-samples", type=int, default=128
    )
    planning_transition.set_defaults(func=cmd_planning_transition)

    planning_transition_ensemble = subparsers.add_parser(
        "planning-transition-ensemble",
        help="run uncertainty-aware transition-ensemble CEM",
    )
    planning_transition_ensemble.add_argument(
        "--out", type=str, default="results/planning-transition-ensemble"
    )
    planning_transition_ensemble.add_argument(
        "--seeds", type=str, default="49000,49001,49002,49003,49004"
    )
    planning_transition_ensemble.add_argument(
        "--train-seed-start", type=int, default=52000
    )
    planning_transition_ensemble.add_argument(
        "--eval-seed-start", type=int, default=53000
    )
    planning_transition_ensemble.add_argument(
        "--train-seeds", type=int, default=8
    )
    planning_transition_ensemble.add_argument(
        "--eval-seeds", type=int, default=2
    )
    planning_transition_ensemble.add_argument("--ridge", type=float, default=1.0)
    planning_transition_ensemble.add_argument(
        "--max-sequences", type=int, default=256
    )
    planning_transition_ensemble.add_argument(
        "--members", type=int, default=8
    )
    planning_transition_ensemble.add_argument("--beta", type=float, default=1.0)
    planning_transition_ensemble.add_argument(
        "--ensemble-seed", type=int, default=20261125
    )
    planning_transition_ensemble.add_argument(
        "--population", type=int, default=32
    )
    planning_transition_ensemble.add_argument("--elites", type=int, default=8)
    planning_transition_ensemble.add_argument(
        "--iterations", type=int, default=6
    )
    planning_transition_ensemble.add_argument(
        "--random-samples", type=int, default=128
    )
    planning_transition_ensemble.set_defaults(
        func=cmd_planning_transition_ensemble
    )

    planning_transition_two_step = subparsers.add_parser(
        "planning-transition-two-step",
        help="run two-step transition CEM on three-bridge triage",
    )
    planning_transition_two_step.add_argument(
        "--out", type=str, default="results/planning-transition-two-step"
    )
    planning_transition_two_step.add_argument(
        "--seeds", type=str, default="49000,49001,49002,49003,49004"
    )
    planning_transition_two_step.add_argument(
        "--train-seed-start", type=int, default=52000
    )
    planning_transition_two_step.add_argument(
        "--eval-seed-start", type=int, default=53000
    )
    planning_transition_two_step.add_argument(
        "--train-seeds", type=int, default=8
    )
    planning_transition_two_step.add_argument(
        "--eval-seeds", type=int, default=2
    )
    planning_transition_two_step.add_argument(
        "--ridge", type=float, default=1.0
    )
    planning_transition_two_step.add_argument(
        "--max-sequences", type=int, default=256
    )
    planning_transition_two_step.add_argument(
        "--population", type=int, default=32
    )
    planning_transition_two_step.add_argument("--elites", type=int, default=8)
    planning_transition_two_step.add_argument(
        "--iterations", type=int, default=6
    )
    planning_transition_two_step.add_argument(
        "--random-samples", type=int, default=128
    )
    planning_transition_two_step.set_defaults(
        func=cmd_planning_transition_two_step
    )

    planning_nonlinear = subparsers.add_parser(
        "planning-nonlinear",
        help="run nonlinear transition/sequence planning",
    )
    planning_nonlinear.add_argument(
        "--out", type=str, default="results/planning-nonlinear"
    )
    planning_nonlinear.add_argument(
        "--pilot",
        action="store_true",
        help="use the old pilot seeds",
    )
    planning_nonlinear.set_defaults(func=cmd_planning_nonlinear)

    assembly_control = subparsers.add_parser(
        "assembly-control",
        help="run the assembly-edge production control benchmark",
    )
    assembly_control.add_argument("--out", type=str, default="results/assembly-control")
    assembly_control.add_argument("--episodes", type=int, default=5)
    assembly_control.add_argument("--q-episodes", type=int, default=500)
    assembly_control.add_argument("--success-score", type=int, default=100)
    assembly_control.set_defaults(func=cmd_assembly_control)

    assembly_planning = subparsers.add_parser(
        "assembly-planning",
        help="run the assembly-edge finite-horizon planning benchmark",
    )
    assembly_planning.add_argument("--out", type=str, default="results/assembly-planning")
    assembly_planning.add_argument("--blocks", type=int, default=5)
    assembly_planning.add_argument("--block-ticks", type=int, default=100)
    assembly_planning.add_argument("--population", type=int, default=16)
    assembly_planning.add_argument("--elites", type=int, default=4)
    assembly_planning.add_argument("--iterations", type=int, default=4)
    assembly_planning.add_argument("--random-plans", type=int, default=32)
    assembly_planning.add_argument("--success-score", type=int, default=100)
    assembly_planning.set_defaults(func=cmd_assembly_planning)

    assembly_bom = subparsers.add_parser(
        "assembly-bom",
        help="run the assembly-edge BOM output forecast benchmark",
    )
    assembly_bom.add_argument("--out", type=str, default="results/assembly-bom")
    assembly_bom.add_argument("--episodes", type=int, default=50)
    assembly_bom.add_argument("--warmup-steps", type=int, default=5)
    assembly_bom.add_argument("--horizon-steps", type=int, default=5)
    assembly_bom.add_argument("--train-fraction", type=float, default=0.6)
    assembly_bom.add_argument("--val-fraction", type=float, default=0.2)
    assembly_bom.add_argument("--success-score", type=int, default=100)
    assembly_bom.add_argument("--random-action-prob", type=float, default=0.3)
    assembly_bom.set_defaults(func=cmd_assembly_bom)

    assembly_intervention = subparsers.add_parser(
        "assembly-intervention",
        help="run the assembly recipe-switch counterfactual benchmark",
    )
    assembly_intervention.add_argument(
        "--out", type=str, default="results/assembly-intervention"
    )
    assembly_intervention.add_argument("--episodes", type=int, default=200)
    assembly_intervention.add_argument(
        "--sample-steps", type=str, default="10,20,30,40"
    )
    assembly_intervention.add_argument("--warmup-steps", type=int, default=5)
    assembly_intervention.add_argument(
        "--random-action-prob", type=float, default=0.3
    )
    assembly_intervention.add_argument("--success-score", type=int, default=100)
    assembly_intervention.set_defaults(func=cmd_assembly_intervention)

    contract_board = subparsers.add_parser(
        "contract-board",
        help="run the gear-contract board with recipe control",
    )
    contract_board.add_argument(
        "--out", type=str, default="results/contract-board"
    )
    contract_board.add_argument(
        "--seeds", type=str, default="44000,44001,44002,44003,44004"
    )
    contract_board.set_defaults(func=cmd_contract_board)

    recipe_choice = subparsers.add_parser(
        "recipe-choice",
        help="run the fast/expensive vs slow/cheap assembler recipe task",
    )
    recipe_choice.add_argument(
        "--out", type=str, default="results/recipe-choice"
    )
    recipe_choice.add_argument(
        "--seeds", type=str, default="36000,36001,36002,36003,36004"
    )
    recipe_choice.add_argument("--fast-ticks", type=int, default=12)
    recipe_choice.add_argument("--fast-cost", type=int, default=2)
    recipe_choice.add_argument("--slow-ticks", type=int, default=20)
    recipe_choice.add_argument("--slow-cost", type=int, default=1)
    recipe_choice.add_argument("--success-score", type=int, default=150)
    recipe_choice.add_argument("--power-capacity", type=int, default=0)
    recipe_choice.add_argument("--power-radius", type=int, default=8)
    recipe_choice.add_argument("--byproduct", action="store_true")
    recipe_choice.add_argument("--byproduct-capacity", type=int, default=2)
    recipe_choice.set_defaults(func=cmd_recipe_choice)

    crew_triage = subparsers.add_parser(
        "crew-triage",
        help="run three-bridge survivor triage on the twin-line layout",
    )
    crew_triage.add_argument(
        "--out", type=str, default="results/crew-triage"
    )
    crew_triage.add_argument(
        "--seeds", type=str, default="12000,12001,12002,12003,12004"
    )
    crew_triage.set_defaults(func=cmd_crew_triage)

    crew_costs = subparsers.add_parser(
        "crew-costs",
        help="run three-bridge triage with asymmetric repair costs",
    )
    crew_costs.add_argument(
        "--out", type=str, default="results/crew-costs"
    )
    crew_costs.add_argument(
        "--seeds", type=str, default="25000,25001,25002,25003,25004"
    )
    crew_costs.set_defaults(func=cmd_crew_costs)

    crew_topology = subparsers.add_parser(
        "crew-topology",
        help="run three-bridge triage on a random or spread topology",
    )
    crew_topology.add_argument(
        "--layout", choices=("random", "spread"), default="random"
    )
    crew_topology.add_argument(
        "--out", type=str, default="results/crew-topology"
    )
    crew_topology.add_argument(
        "--seeds", type=str, default="28000,28001,28002,28003,28004"
    )
    crew_topology.set_defaults(func=cmd_crew_topology)

    crew_multi_orphan = subparsers.add_parser(
        "crew-multi-orphan",
        help="run sequential survivor dispatch on the twin-line layout",
    )
    crew_multi_orphan.add_argument(
        "--out", type=str, default="results/crew-multi-orphan"
    )
    crew_multi_orphan.add_argument(
        "--seeds", type=str, default="11000,11001,11002,11003,11004"
    )
    crew_multi_orphan.set_defaults(func=cmd_crew_multi_orphan)

    crew_three_replan = subparsers.add_parser(
        "crew-three-replan",
        help="run three-crew assignment with recall and A/C recovery",
    )
    crew_three_replan.add_argument(
        "--out", type=str, default="results/crew-three-replan"
    )
    crew_three_replan.add_argument(
        "--seeds", type=str, default="23000,23001,23002,23003,23004"
    )
    crew_three_replan.set_defaults(func=cmd_crew_three_replan)

    crew_three = subparsers.add_parser(
        "crew-three",
        help="run three-crew assignment on the twin-line layout",
    )
    crew_three.add_argument(
        "--out", type=str, default="results/crew-three"
    )
    crew_three.add_argument(
        "--seeds", type=str, default="21000,21001,21002,21003,21004"
    )
    crew_three.set_defaults(func=cmd_crew_three)

    crew_replacement = subparsers.add_parser(
        "crew-replacement",
        help="run replacement crew handoff on the triage task",
    )
    crew_replacement.add_argument(
        "--out", type=str, default="results/crew-replacement"
    )
    crew_replacement.add_argument(
        "--seeds", type=str, default="19000,19001,19002,19003,19004"
    )
    crew_replacement.set_defaults(func=cmd_crew_replacement)

    crew_budget = subparsers.add_parser(
        "crew-budget",
        help="compare shared, budgeted, and private crew reports",
    )
    crew_budget.add_argument(
        "--out", type=str, default="results/crew-budget"
    )
    crew_budget.add_argument(
        "--seeds", type=str, default="16000,16001,16002,16003,16004"
    )
    crew_budget.add_argument("--radius", type=int, default=16)
    crew_budget.set_defaults(func=cmd_crew_budget)

    crew_private = subparsers.add_parser(
        "crew-private",
        help="compare private crew views with shared reports",
    )
    crew_private.add_argument(
        "--out", type=str, default="results/crew-private"
    )
    crew_private.add_argument(
        "--seeds", type=str, default="13000,13001,13002,13003,13004"
    )
    crew_private.add_argument("--radius", type=int, default=16)
    crew_private.add_argument("--report-age", type=int, default=60)
    crew_private.set_defaults(func=cmd_crew_private)

    crew_decentralized = subparsers.add_parser(
        "crew-decentralized",
        help="run per-crew private-view policies on the spread layout",
    )
    crew_decentralized.add_argument(
        "--out", type=str, default="results/crew-decentralized"
    )
    crew_decentralized.add_argument(
        "--seeds", type=str, default="52000,52001,52002,52003,52004"
    )
    crew_decentralized.add_argument("--q-seeds", type=str, default="0,1,2")
    crew_decentralized.add_argument("--train-episodes", type=int, default=500)
    crew_decentralized.set_defaults(func=cmd_crew_decentralized)

    crew_decentralized_compact = subparsers.add_parser(
        "crew-decentralized-compact",
        help="run compact relative-geometry Q on decentralized triage",
    )
    crew_decentralized_compact.add_argument(
        "--out", type=str, default="results/crew-decentralized-compact"
    )
    crew_decentralized_compact.add_argument(
        "--seeds", type=str, default="56000,56001,56002,56003,56004"
    )
    crew_decentralized_compact.add_argument(
        "--q-seeds", type=str, default="0,1,2"
    )
    crew_decentralized_compact.add_argument(
        "--train-episodes", type=int, default=1000
    )
    crew_decentralized_compact.add_argument(
        "--train-seed-start", type=int, default=60000
    )
    crew_decentralized_compact.set_defaults(
        func=cmd_crew_decentralized_compact
    )

    crew_decentralized_ctde = subparsers.add_parser(
        "crew-decentralized-ctde",
        help="run centralized training with decentralized actors on triage",
    )
    crew_decentralized_ctde.add_argument(
        "--out", type=str, default="results/crew-decentralized-ctde"
    )
    crew_decentralized_ctde.add_argument(
        "--seeds", type=str, default="56000,56001,56002,56003,56004"
    )
    crew_decentralized_ctde.add_argument(
        "--q-seeds", type=str, default="0,1,2"
    )
    crew_decentralized_ctde.add_argument(
        "--train-episodes", type=int, default=1000
    )
    crew_decentralized_ctde.add_argument(
        "--train-seed-start", type=int, default=60000
    )
    crew_decentralized_ctde.add_argument(
        "--warmup-episodes", type=int, default=50
    )
    crew_decentralized_ctde.set_defaults(func=cmd_crew_decentralized_ctde)

    crew_visibility = subparsers.add_parser(
        "crew-visibility",
        help="run local views and delayed reports on the spread layout",
    )
    crew_visibility.add_argument(
        "--out", type=str, default="results/crew-visibility"
    )
    crew_visibility.add_argument(
        "--seeds", type=str, default="10000,10001,10002,10003,10004"
    )
    crew_visibility.add_argument("--radius", type=int, default=16)
    crew_visibility.add_argument("--ages", type=str, default="30,60")
    crew_visibility.set_defaults(func=cmd_crew_visibility)

    crew_layout_ensemble = subparsers.add_parser(
        "crew-layout-ensemble",
        help="run the compact-Q ensemble on twin-line layouts",
    )
    crew_layout_ensemble.add_argument(
        "--out", type=str, default="results/crew-layout-ensemble"
    )
    crew_layout_ensemble.add_argument(
        "--seeds",
        type=str,
        default="9000,9001,9002,9003,9004,9005,9006,9007,9008,9009",
    )
    crew_layout_ensemble.add_argument("--q-seeds", type=str, default="0,1,2")
    crew_layout_ensemble.add_argument("--episodes", type=int, default=2000)
    crew_layout_ensemble.add_argument(
        "--train-seed-start", type=int, default=80000
    )
    crew_layout_ensemble.set_defaults(func=cmd_crew_layout_ensemble)

    crew_layout_q = subparsers.add_parser(
        "crew-layout-q",
        help="compare compact and old tabular Q on twin-line layouts",
    )
    crew_layout_q.add_argument(
        "--out", type=str, default="results/crew-layout-q"
    )
    crew_layout_q.add_argument(
        "--seeds",
        type=str,
        default="8000,8001,8002,8003,8004,8005,8006,8007,8008,8009",
    )
    crew_layout_q.add_argument("--q-seeds", type=str, default="0,1,2")
    crew_layout_q.add_argument("--compact-episodes", type=int, default=2000)
    crew_layout_q.add_argument("--tabular-episodes", type=int, default=500)
    crew_layout_q.add_argument("--train-seed-start", type=int, default=80000)
    crew_layout_q.set_defaults(func=cmd_crew_layout_q)

    crew_layouts = subparsers.add_parser(
        "crew-layouts",
        help="run the two-crew task on twin-line randomized layouts",
    )
    crew_layouts.add_argument("--out", type=str, default="results/crew-layouts")
    crew_layouts.add_argument(
        "--seeds", type=str, default="6000,6001,6002,6003,6004,6005,6006,6007,6008,6009"
    )
    crew_layouts.add_argument("--train-episodes", type=int, default=500)
    crew_layouts.add_argument("--train-seed-start", type=int, default=55000)
    crew_layouts.add_argument("--loop-failure", type=int, default=90)
    crew_layouts.add_argument("--small-failure", type=int, default=110)
    crew_layouts.add_argument("--large-failure", type=int, default=130)
    crew_layouts.add_argument("--success-score", type=int, default=400)
    crew_layouts.set_defaults(func=cmd_crew_layouts)

    crew_robustness = subparsers.add_parser(
        "crew-robustness",
        help="run the two-crew task over a larger seed block",
    )
    crew_robustness.add_argument(
        "--out", type=str, default="results/crew-robustness"
    )
    crew_robustness.add_argument(
        "--seeds",
        type=str,
        default=",".join(str(seed) for seed in range(3000, 3040)),
    )
    crew_robustness.add_argument("--q-seeds", type=str, default="0,1,2,3,4")
    crew_robustness.add_argument("--train-episodes", type=int, default=500)
    crew_robustness.add_argument("--train-seed-start", type=int, default=40000)
    crew_robustness.add_argument("--loop-failure", type=int, default=90)
    crew_robustness.add_argument("--small-failure", type=int, default=110)
    crew_robustness.add_argument("--large-failure", type=int, default=130)
    crew_robustness.add_argument("--success-score", type=int, default=150)
    crew_robustness.set_defaults(func=cmd_crew_robustness)

    crew_replan_layouts = subparsers.add_parser(
        "crew-replan-layouts",
        help="run crew recall/replanning on twin-line layouts",
    )
    crew_replan_layouts.add_argument(
        "--out", type=str, default="results/crew-replan-layouts"
    )
    crew_replan_layouts.add_argument(
        "--seeds",
        type=str,
        default="7000,7001,7002,7003,7004,7005,7006,7007,7008,7009",
    )
    crew_replan_layouts.add_argument("--q-seeds", type=str, default="0,1,2")
    crew_replan_layouts.add_argument("--train-episodes", type=int, default=500)
    crew_replan_layouts.add_argument("--train-seed-start", type=int, default=65000)
    crew_replan_layouts.set_defaults(func=cmd_crew_replan_layouts)

    crew_replan = subparsers.add_parser(
        "crew-replan",
        help="run the crew recall and replanning benchmark",
    )
    crew_replan.add_argument("--out", type=str, default="results/crew-replan")
    crew_replan.add_argument(
        "--seeds", type=str, default="5000,5001,5002,5003,5004"
    )
    crew_replan.add_argument("--q-seeds", type=str, default="0,1,2,3,4")
    crew_replan.add_argument("--train-episodes", type=int, default=1000)
    crew_replan.add_argument("--train-seed-start", type=int, default=45000)
    crew_replan.add_argument("--loop-failure", type=int, default=90)
    crew_replan.add_argument("--small-failure", type=int, default=110)
    crew_replan.add_argument("--large-failure", type=int, default=130)
    crew_replan.add_argument("--recall-tick", type=int, default=100)
    crew_replan.add_argument("--success-score", type=int, default=150)
    crew_replan.set_defaults(func=cmd_crew_replan)

    crew_schedule = subparsers.add_parser(
        "crew-schedule",
        help="run the crew repair scheduling benchmark",
    )
    crew_schedule.add_argument("--out", type=str, default="results/crew-schedule")
    crew_schedule.add_argument("--episodes", type=int, default=5)
    crew_schedule.add_argument("--train-episodes", type=int, default=500)
    crew_schedule.add_argument("--seeds", type=str, default="800,801,802,803,804")
    crew_schedule.add_argument("--train-seed-start", type=int, default=12000)
    crew_schedule.add_argument("--loop-failure", type=int, default=90)
    crew_schedule.add_argument("--small-failure", type=int, default=120)
    crew_schedule.add_argument("--large-failure", type=int, default=150)
    crew_schedule.add_argument("--repair-budget", type=int, default=2)
    crew_schedule.add_argument("--success-score", type=int, default=150)
    crew_schedule.set_defaults(func=cmd_crew_schedule)

    preventive_threshold = subparsers.add_parser(
        "preventive-threshold",
        help="run the maintenance-threshold selection benchmark",
    )
    preventive_threshold.add_argument(
        "--out", type=str, default="results/preventive-threshold"
    )
    preventive_threshold.add_argument("--train-episodes", type=int, default=50)
    preventive_threshold.add_argument(
        "--seeds", type=str, default="700,701,702,703,704"
    )
    preventive_threshold.add_argument(
        "--train-seed-start", type=int, default=9000
    )
    preventive_threshold.add_argument("--success-score", type=int, default=240)
    preventive_threshold.set_defaults(func=cmd_preventive_threshold)

    preventive_fault = subparsers.add_parser(
        "preventive-fault",
        help="run the preventive machine-maintenance benchmark",
    )
    preventive_fault.add_argument(
        "--out", type=str, default="results/preventive-fault"
    )
    preventive_fault.add_argument("--episodes", type=int, default=5)
    preventive_fault.add_argument("--train-episodes", type=int, default=500)
    preventive_fault.add_argument("--seeds", type=str, default="0,1,2")
    preventive_fault.add_argument("--train-seed-start", type=int, default=7000)
    preventive_fault.add_argument("--fault-threshold", type=int, default=20)
    preventive_fault.add_argument("--repair-ticks", type=int, default=60)
    preventive_fault.add_argument("--maintenance-ticks", type=int, default=10)
    preventive_fault.add_argument("--success-score", type=int, default=240)
    preventive_fault.set_defaults(func=cmd_preventive_fault)

    wire_maintenance = subparsers.add_parser(
        "wire-maintenance",
        help="run the preventive wire-maintenance benchmark",
    )
    wire_maintenance.add_argument(
        "--out", type=str, default="results/wire-maintenance"
    )
    wire_maintenance.add_argument("--episodes", type=int, default=5)
    wire_maintenance.add_argument("--train-episodes", type=int, default=200)
    wire_maintenance.add_argument("--seeds", type=str, default="0,1,2")
    wire_maintenance.add_argument("--train-seed-start", type=int, default=6000)
    wire_maintenance.add_argument("--warning-tick", type=int, default=60)
    wire_maintenance.add_argument("--failure-tick", type=int, default=220)
    wire_maintenance.add_argument("--repair-ticks", type=int, default=140)
    wire_maintenance.add_argument("--repair-budget", type=int, default=1)
    wire_maintenance.add_argument("--success-score", type=int, default=150)
    wire_maintenance.set_defaults(func=cmd_wire_maintenance)

    replay = subparsers.add_parser("replay", help="validate a replay file")
    replay.add_argument("--replay", type=str, required=True)
    replay.add_argument("--config", type=str, default=None)
    replay.set_defaults(func=cmd_replay)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        return int(args.func(args))
    except (ValueError, RuntimeError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
