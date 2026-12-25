"""Offline unit tests for bkit.mech involute gear geometry and planetary kinematics."""

from __future__ import annotations

import math

import numpy as np
import pytest

from bkit.mech import (
    GearSpec,
    PlanetaryStageSpec,
    check_gear_pair_interference,
    hub_collar_z_ranges,
    involute_gear_profile_2d,
)


def test_gear_spec_standard_dimensions() -> None:
    sun = GearSpec(teeth=18, module=0.004)
    assert sun.pitch_radius == pytest.approx(0.036)
    assert sun.addendum == pytest.approx(0.004)
    assert sun.dedendum == pytest.approx(0.005)
    assert sun.tip_radius == pytest.approx(0.040)
    assert sun.root_radius == pytest.approx(0.031)
    assert sun.base_radius == pytest.approx(0.036 * math.cos(math.radians(20.0)))


def test_planetary_stage_validation_and_kinematics() -> None:
    stage1 = PlanetaryStageSpec(
        module=0.0038,
        sun_teeth=18,
        planet_teeth=18,
        ring_teeth=54,
        planet_count=3,
        face_width=0.022,
    )
    assert stage1.ratio == pytest.approx(4.0)
    assert stage1.center_distance == pytest.approx(0.0038 * 18.0)

    stage2 = PlanetaryStageSpec(
        module=0.0046,
        sun_teeth=18,
        planet_teeth=18,
        ring_teeth=54,
        planet_count=4,
        face_width=0.028,
    )
    assert stage2.ratio == pytest.approx(4.0)
    assert stage2.center_distance == pytest.approx(0.0046 * 18.0)

    # Exact two-stage 16:1 seamless loop check
    sun1_turns = 8.0
    c1_turns = stage1.carrier_turns(sun1_turns)
    p1_rel = stage1.planet_rel_turns(sun1_turns)
    c2_turns = stage2.carrier_turns(c1_turns)
    p2_rel = stage2.planet_rel_turns(c1_turns)

    assert c1_turns == pytest.approx(2.0)
    assert p1_rel == pytest.approx(-6.0)
    assert c2_turns == pytest.approx(0.5)
    assert p2_rel == pytest.approx(-1.5)
    # Exact integer tooth phase shift (-1.5 turns * 18 teeth = -27 teeth)
    assert (p2_rel * stage2.planet_teeth) == pytest.approx(-27.0)


def test_planetary_stage_rejects_invalid_configurations() -> None:
    # Wrong ring teeth (Zr != Zs + 2*Zp)
    with pytest.raises(ValueError, match="ring_teeth"):
        PlanetaryStageSpec(
            module=0.004, sun_teeth=18, planet_teeth=18, ring_teeth=52, planet_count=3, face_width=0.02
        )

    # Violates equal-spacing assembly condition (18 + 54 = 72 not divisible by 5)
    with pytest.raises(ValueError, match="assembly"):
        PlanetaryStageSpec(
            module=0.004, sun_teeth=18, planet_teeth=18, ring_teeth=54, planet_count=5, face_width=0.02
        )

    # Undercut guard (Z < 17)
    with pytest.raises(ValueError, match="undercut"):
        PlanetaryStageSpec(
            module=0.004, sun_teeth=12, planet_teeth=18, ring_teeth=48, planet_count=3, face_width=0.02
        )

    # Planet-to-planet tip collision (too many planets)
    with pytest.raises(ValueError, match="clearance"):
        PlanetaryStageSpec(
            module=0.004, sun_teeth=18, planet_teeth=18, ring_teeth=54, planet_count=6, face_width=0.02
        )


def test_involute_profiles_and_zero_interference_across_rotation() -> None:
    stage = PlanetaryStageSpec(
        module=0.004,
        sun_teeth=18,
        planet_teeth=18,
        ring_teeth=54,
        planet_count=3,
        face_width=0.020,
    )
    sun_spec = stage.sun_spec
    planet_spec = stage.planet_spec
    ring_spec = stage.ring_spec

    sun_poly = involute_gear_profile_2d(sun_spec, points_per_flank=7)
    ring_poly = involute_gear_profile_2d(ring_spec, points_per_flank=7)
    assert sun_poly.ndim == 2 and sun_poly.shape[1] == 2
    assert np.all(np.isfinite(sun_poly))
    assert np.all(np.isfinite(ring_poly))

    # Verify zero sun-planet and planet-ring tooth penetration across 5 phase samples
    cd = stage.center_distance
    for frac in (0.0, 0.25, 0.5, 0.75, 1.0):
        sun_angle = frac * (2.0 * math.pi / stage.sun_teeth)
        # Keep carrier fixed at 0 and spin sun & planet in exact meshing ratio:
        # omega_p = -(Zs / Zp) * omega_s
        for k in range(stage.planet_count):
            psi = 2.0 * math.pi * k / stage.planet_count
            # With fixed ring, rotate carrier instead by frac of one tooth pitch on sun!
            carrier_angle = sun_angle / stage.ratio
            planet_center = (cd * math.cos(psi + carrier_angle), cd * math.sin(psi + carrier_angle))
            planet_rel_angle = -(stage.ring_teeth / stage.planet_teeth) * carrier_angle
            planet_world_angle = psi + carrier_angle + stage.planet_phase_offset(k) + planet_rel_angle

            sun_hit = check_gear_pair_interference(
                sun_spec,
                (0.0, 0.0),
                sun_angle,
                planet_spec,
                planet_center,
                planet_world_angle,
            )
            assert sun_hit is False, f"Sun-planet interference at frac={frac}, planet={k}"

            ring_hit = check_gear_pair_interference(
                ring_spec,
                (0.0, 0.0),
                stage.ring_phase_offset(),
                planet_spec,
                planet_center,
                planet_world_angle,
            )
            assert ring_hit is False, f"Planet-ring interference at frac={frac}, planet={k}"

    # Sanity check: deliberate half-tooth phase error MUST be detected as interference
    bad_planet_angle = stage.planet_phase_offset(0) + (math.pi / stage.planet_teeth)
    assert (
        check_gear_pair_interference(
            sun_spec,
            (0.0, 0.0),
            0.0,
            planet_spec,
            (cd, 0.0),
            bad_planet_angle,
        )
        is True
    )


def test_hub_collar_z_ranges_avoid_coplanar_gear_bore() -> None:
    collars = hub_collar_z_ranges(face_width=0.022, hub_width=0.030)
    assert len(collars) == 2
    (lo0, hi0), (lo1, hi1) = collars
    assert lo0 == pytest.approx(-0.015)
    assert hi0 == pytest.approx(-0.011)
    assert lo1 == pytest.approx(0.011)
    assert hi1 == pytest.approx(0.015)
    assert hub_collar_z_ranges(face_width=0.022, hub_width=0.020) == []


def test_planetary_gearbox_exploded_end_caps_have_positive_axial_clearance() -> None:
    from scenes.planetary_gearbox import build as gb

    assert gb.EXPLODE_OFFSETS["in_cap"] < gb.EXPLODE_OFFSETS["s1_sun"]
    in_cap_max_x = (gb.Z_IN_FLANGE + gb.EXPLODE_OFFSETS["in_cap"]) + 0.015 * 0.5
    s1_sun_min_x = (gb.Z_S1 + gb.EXPLODE_OFFSETS["s1_sun"]) - 0.030 * 0.5
    assert in_cap_max_x < s1_sun_min_x - 0.01

    out_flange_max_x = (gb.Z_S2 + 0.088 + gb.EXPLODE_OFFSETS["s2_carrier"]) + 0.014 * 0.5
    out_cap_min_x = (gb.Z_OUT_FLANGE + gb.EXPLODE_OFFSETS["out_cap"]) - 0.016 * 0.5
    assert out_flange_max_x < out_cap_min_x - 0.01
