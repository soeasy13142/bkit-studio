"""Offline unit tests for L1 modules (bkit.mesh, bkit.materials, bkit.studio)."""

from __future__ import annotations

import math

import pytest


def test_l1_modules_import_cleanly_without_bpy() -> None:
    from bkit import materials, mesh, studio

    for fn in (
        "create_mesh_object",
        "add_beveled_box",
        "add_cylinder",
        "add_tube",
        "add_flange_ring",
        "add_hex_socket_bolt",
        "add_ball_bearing",
        "add_cutaway_housing",
        "arc_angles",
    ):
        assert callable(getattr(mesh, fn))

    for fn in (
        "make_metal_material",
        "hardened_steel",
        "brushed_titanium",
        "anodized_aluminum",
        "machined_brass",
        "dark_oxide_steel",
        "optical_acrylic",
        "matte_charcoal_studio",
        "optical_breadboard_metal",
        "rogers_pcb_substrate",
        "immersion_gold_copper",
        "rf_absorber_carbon",
        "plasma_field_shader",
        "phase_bar_shader",
        "callout_emissive_material",
    ):
        assert callable(getattr(materials, fn))

    for fn in ("build_dark_industrial_studio", "build_rf_lab_studio"):
        assert callable(getattr(studio, fn))


def test_arc_angles_closed_and_open_ranges() -> None:
    from bkit.mesh import arc_angles

    closed_angles, is_closed = arc_angles(0.0, 2.0 * math.pi, segments=8)
    assert is_closed is True
    assert len(closed_angles) == 8
    assert closed_angles[0] == pytest.approx(0.0)
    assert closed_angles[-1] == pytest.approx(2.0 * math.pi * 7 / 8)

    open_angles, is_closed_open = arc_angles(0.0, math.pi, segments=4)
    assert is_closed_open is False
    assert len(open_angles) == 5
    assert open_angles[0] == pytest.approx(0.0)
    assert open_angles[-1] == pytest.approx(math.pi)

    with pytest.raises(ValueError):
        arc_angles(1.0, 1.0, segments=8)
