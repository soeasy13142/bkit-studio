"""Offline unit tests for bkit.fields phased-array electromagnetic solver and bkit.procedural."""

from __future__ import annotations

import math

import numpy as np
import pytest

from bkit.fields import (
    PhasedArraySpec,
    compute_array_factor_grid,
    compute_element_phases,
    lobe_vertices_from_gain,
    phase_bar_center_z,
    steering_trajectory,
    wavefront_frame_list,
)
from bkit.procedural import ProceduralGenerator


def test_broadside_array_factor_finite_and_peaks_at_zenith() -> None:
    spec = PhasedArraySpec(nx=8, ny=8, spacing_lambda=0.5, taper="cosine")
    thetas = np.linspace(0.0, math.pi * 0.5, 46)
    phis = np.linspace(0.0, 2.0 * math.pi, 72, endpoint=False)
    th_grid, ph_grid = np.meshgrid(thetas, phis, indexing="ij")

    power = compute_array_factor_grid(spec, th_grid, ph_grid, theta0=0.0, phi0=0.0)
    assert power.shape == th_grid.shape
    assert np.all(np.isfinite(power))
    assert float(np.max(power)) == pytest.approx(1.0, abs=1e-6)
    assert float(np.min(power)) >= 0.0
    # Broadside peak occurs right at theta = 0 (row 0)
    assert np.allclose(power[0, :], 1.0, atol=1e-6)


def test_steered_beam_peak_aligns_with_commanded_angle() -> None:
    spec = PhasedArraySpec(nx=8, ny=8, spacing_lambda=0.5, taper="cosine")
    thetas = np.linspace(0.0, math.pi * 0.5, 91)  # 1-degree steps
    phis = np.linspace(0.0, 2.0 * math.pi, 180, endpoint=False)  # 2-degree steps
    th_grid, ph_grid = np.meshgrid(thetas, phis, indexing="ij")

    target_th = math.radians(30.0)
    target_ph = math.radians(46.0)
    power = compute_array_factor_grid(spec, th_grid, ph_grid, theta0=target_th, phi0=target_ph)
    idx = np.unravel_index(int(np.argmax(power)), power.shape)
    peak_th_deg = math.degrees(float(th_grid[idx]))
    peak_ph_deg = math.degrees(float(ph_grid[idx]))

    assert abs(peak_th_deg - 30.0) < 1.5
    assert abs(peak_ph_deg - 46.0) < 2.0

    phases = compute_element_phases(spec, theta0=target_th, phi0=target_ph)
    assert phases.shape == (8, 8)
    assert np.all((phases >= 0.0) & (phases < 2.0 * math.pi))


def test_steering_trajectory_is_seamless_and_bounded() -> None:
    th1, ph1 = steering_trajectory(1, total_frames=120, max_theta_deg=36.0)
    th_end, ph_end = steering_trajectory(121, total_frames=120, max_theta_deg=36.0)
    assert th1 == pytest.approx(th_end, abs=1e-9)
    # Direction vector at frame 1 and frame 121 matches exactly
    v1 = (math.sin(th1) * math.cos(ph1), math.sin(th1) * math.sin(ph1), math.cos(th1))
    v_end = (math.sin(th_end) * math.cos(ph_end), math.sin(th_end) * math.sin(ph_end), math.cos(th_end))
    assert v1 == pytest.approx(v_end, abs=1e-9)

    max_seen = max(steering_trajectory(f, total_frames=120, max_theta_deg=36.0)[0] for f in range(1, 121))
    assert max_seen <= math.radians(36.0) + 1e-9
    assert max_seen >= math.radians(30.0)


def test_lobe_vertices_from_gain_respect_radial_bounds() -> None:
    spec = PhasedArraySpec(r_min=0.035, r_max=0.36, db_floor=-28.0)
    thetas = np.linspace(0.0, math.pi * 0.5, 24)
    phis = np.linspace(0.0, 2.0 * math.pi, 36, endpoint=False)
    th_grid, ph_grid = np.meshgrid(thetas, phis, indexing="ij")
    power = compute_array_factor_grid(spec, th_grid, ph_grid, theta0=math.radians(20.0), phi0=0.5)

    verts = lobe_vertices_from_gain(
        th_grid,
        ph_grid,
        power,
        r_min=spec.r_min,
        r_max=spec.r_max,
        db_floor=spec.db_floor,
    )
    assert verts.shape == (24 * 36, 3)
    assert np.all(np.isfinite(verts))
    radii = np.linalg.norm(verts, axis=1)
    assert float(np.min(radii)) >= spec.r_min - 1e-6
    assert float(np.max(radii)) <= spec.r_max + 1e-6
    assert float(np.max(radii)) == pytest.approx(spec.r_max, abs=5e-3)


def test_procedural_generator_protocol_available() -> None:
    assert hasattr(ProceduralGenerator, "generate")


def test_phase_bar_center_z_stays_seated_on_pcb_for_all_scales() -> None:
    oz = 0.0265
    base_h = 0.012
    for scale in (0.35, 1.0, 1.70):
        cz = phase_bar_center_z(oz, base_h, scale)
        bottom_z = cz - 0.5 * base_h * scale
        assert bottom_z == pytest.approx(oz, abs=1e-9)


def test_wavefront_frame_list_covers_every_frame_and_closure() -> None:
    even_span = wavefront_frame_list(1, 120)
    assert even_span[0] == 1 and even_span[-1] == 121 and len(even_span) == 121
    odd_span = wavefront_frame_list(1, 21)
    assert odd_span[0] == 1 and odd_span[-1] == 22 and len(odd_span) == 22
