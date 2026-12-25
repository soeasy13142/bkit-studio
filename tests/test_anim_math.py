"""Offline unit tests for bkit.anim easing, staged explode choreography, and callout visibility."""

from __future__ import annotations

import pytest

from bkit.anim import (
    ExplodeSchedule,
    callout_accent_material_name,
    evaluate_callout_scale,
    evaluate_explode_factor,
    smoothstep,
)


def test_smoothstep_boundaries_and_monotonicity() -> None:
    assert smoothstep(-0.5) == pytest.approx(0.0)
    assert smoothstep(0.0) == pytest.approx(0.0)
    assert smoothstep(0.5) == pytest.approx(0.5)
    assert smoothstep(1.0) == pytest.approx(1.0)
    assert smoothstep(1.5) == pytest.approx(1.0)

    samples = [smoothstep(i / 10.0) for i in range(11)]
    assert all(samples[i] <= samples[i + 1] for i in range(10))


def test_explode_schedule_closed_exploded_and_seamless_loop() -> None:
    sched = ExplodeSchedule(
        frame_start=1,
        hold_closed_end=30,
        explode_end=62,
        hold_exploded_end=90,
        reassemble_end=121,
        stage_stagger=0.14,
    )

    # Closed plateau
    for f in (1, 15, 30):
        assert evaluate_explode_factor(f, sched, stage=0, total_stages=4) == pytest.approx(0.0)
        assert evaluate_explode_factor(f, sched, stage=3, total_stages=4) == pytest.approx(0.0)

    # Exploded plateau
    for f in (62, 76, 90):
        assert evaluate_explode_factor(f, sched, stage=0, total_stages=4) == pytest.approx(1.0)
        assert evaluate_explode_factor(f, sched, stage=3, total_stages=4) == pytest.approx(1.0)

    # Exact seamless closure at frame 121
    assert evaluate_explode_factor(121, sched, stage=0, total_stages=4) == pytest.approx(0.0)
    assert evaluate_explode_factor(121, sched, stage=3, total_stages=4) == pytest.approx(0.0)

    # Outer stage 0 starts moving before innermost stage 3 even begins
    assert evaluate_explode_factor(40, sched, stage=0, total_stages=4) > 0.2
    assert evaluate_explode_factor(40, sched, stage=3, total_stages=4) == pytest.approx(0.0)

    # Mid-ramp: earlier stage leads later stage while both are in motion
    early = evaluate_explode_factor(46, sched, stage=0, total_stages=4)
    late = evaluate_explode_factor(46, sched, stage=3, total_stages=4)
    assert 0.0 < late < early < 1.0

    # Later stage retracts first (reverse order) during reassembly
    early_re = evaluate_explode_factor(105, sched, stage=0, total_stages=4)
    late_re = evaluate_explode_factor(105, sched, stage=3, total_stages=4)
    assert 0.0 < late_re < early_re < 1.0


def test_callout_visibility_synced_to_exploded_plateau() -> None:
    sched = ExplodeSchedule()
    assert evaluate_callout_scale(1, sched) == pytest.approx(0.0)
    assert evaluate_callout_scale(45, sched) == pytest.approx(0.0)
    assert evaluate_callout_scale(66, sched) == pytest.approx(1.0)
    assert evaluate_callout_scale(86, sched) == pytest.approx(1.0)
    assert evaluate_callout_scale(108, sched) == pytest.approx(0.0)
    assert evaluate_callout_scale(121, sched) == pytest.approx(0.0)


def test_callout_accent_material_name_is_unique_per_callout_name() -> None:
    assert callout_accent_material_name("Stage1") != callout_accent_material_name("ArrayHW")
    assert "Stage1" in callout_accent_material_name("Stage1")
