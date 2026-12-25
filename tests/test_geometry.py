"""Offline unit tests for bkit.geometry."""

from __future__ import annotations

import pytest

from bkit.geometry import (
    AABB,
    align_offset,
    audit_bounds,
    detect_overlaps,
    frame_bounds_camera_positions,
    ground_offset_z,
    stack_offset,
    uniform_scale_factor,
)


def test_aabb_properties_and_validation() -> None:
    box = AABB.from_points([(0.0, 1.0, 2.0), (2.0, 5.0, 4.0), (1.0, 2.0, 3.0)])
    assert box.min_pt == (0.0, 1.0, 2.0)
    assert box.max_pt == (2.0, 5.0, 4.0)
    assert box.size == (2.0, 4.0, 2.0)
    assert box.center == (1.0, 3.0, 3.0)
    assert box.volume == pytest.approx(16.0)
    assert box.max_extent == pytest.approx(4.0)

    as_dict = box.to_dict()
    assert as_dict["min"] == [0.0, 1.0, 2.0]
    assert as_dict["max"] == [2.0, 5.0, 4.0]
    assert as_dict["size"] == [2.0, 4.0, 2.0]
    assert as_dict["center"] == [1.0, 3.0, 3.0]

    with pytest.raises(ValueError):
        AABB.from_points([])

    with pytest.raises(ValueError):
        AABB(min_pt=(1.0, 0.0, 0.0), max_pt=(0.0, 1.0, 1.0))


def test_aabb_transforms_and_overlap() -> None:
    a = AABB(min_pt=(0.0, 0.0, 0.0), max_pt=(2.0, 2.0, 2.0))
    b = AABB(min_pt=(1.0, 1.0, 1.0), max_pt=(3.0, 3.0, 3.0))
    touching = AABB(min_pt=(2.0, 0.0, 0.0), max_pt=(4.0, 2.0, 2.0))

    shifted = a.translated((1.0, -1.0, 0.5))
    assert shifted.min_pt == (1.0, -1.0, 0.5)
    assert shifted.max_pt == (3.0, 1.0, 2.5)

    expanded = a.expanded(0.5)
    assert expanded.min_pt == (-0.5, -0.5, -0.5)
    assert expanded.max_pt == (2.5, 2.5, 2.5)

    with pytest.raises(ValueError):
        a.expanded(-2.0)

    inter = a.intersection(b)
    assert inter is not None
    assert inter.min_pt == (1.0, 1.0, 1.0)
    assert inter.max_pt == (2.0, 2.0, 2.0)
    assert a.overlap_volume(b) == pytest.approx(1.0)
    assert a.is_overlapping(b) is True

    assert a.intersection(touching) is None
    assert a.overlap_volume(touching) == 0.0
    assert a.is_overlapping(touching) is False


def test_ground_stack_align_and_scale() -> None:
    table = AABB(min_pt=(0.0, 0.0, 0.0), max_pt=(2.0, 1.0, 0.8))
    lamp = AABB(min_pt=(3.0, 3.0, 0.2), max_pt=(3.4, 3.4, 1.0))

    assert ground_offset_z(lamp, target_z=0.0) == pytest.approx(-0.2)

    dz_only = stack_offset(lamp, table, gap=0.05, align_xy=False)
    assert dz_only == pytest.approx((0.0, 0.0, 0.65))

    stacked_xy = stack_offset(lamp, table, gap=0.0, align_xy=True)
    assert stacked_xy == pytest.approx((-2.2, -2.7, 0.6))

    aligned = align_offset(lamp, table, x="center", y="min", z="max")
    assert aligned == pytest.approx((-2.2, -3.0, -0.2))

    assert uniform_scale_factor(table, target_size=4.0, axis="max") == pytest.approx(2.0)
    assert uniform_scale_factor(table, target_size=0.4, axis="z") == pytest.approx(0.5)

    with pytest.raises(ValueError):
        uniform_scale_factor(table, target_size=0.0)

    flat = AABB(min_pt=(0.0, 0.0, 0.0), max_pt=(1.0, 1.0, 0.0))
    with pytest.raises(ValueError):
        uniform_scale_factor(flat, target_size=1.0, axis="z")


def test_detect_overlaps_and_audit_bounds() -> None:
    floor_cube = AABB(min_pt=(0.0, 0.0, 0.0), max_pt=(1.0, 1.0, 1.0))
    touching_cube = AABB(min_pt=(1.0, 0.0, 0.0), max_pt=(2.0, 1.0, 1.0))
    overlap_cube = AABB(min_pt=(0.5, 0.2, 0.0), max_pt=(1.5, 1.2, 1.0))
    sinking_cube = AABB(min_pt=(5.0, 0.0, -0.2), max_pt=(6.0, 1.0, 0.8))
    floating_cube = AABB(min_pt=(7.0, 0.0, 0.5), max_pt=(8.0, 1.0, 1.5))
    tiny_cube = AABB(min_pt=(9.0, 0.0, 0.0), max_pt=(9.00001, 0.00001, 0.00001))

    clean = audit_bounds({"a": floor_cube, "b": touching_cube}, ground_names=["a", "b"])
    assert clean["ok"] is True
    assert clean["overlaps"] == []

    overlaps = detect_overlaps({"a": floor_cube, "b": overlap_cube})
    assert len(overlaps) == 1
    assert overlaps[0]["a"] == "a"
    assert overlaps[0]["b"] == "b"

    ignored = detect_overlaps({"a": floor_cube, "b": overlap_cube}, ignore_pairs=[("b", "a")])
    assert ignored == []

    dirty = audit_bounds(
        {
            "floor": floor_cube,
            "overlap": overlap_cube,
            "sink": sinking_cube,
            "float": floating_cube,
            "tiny": tiny_cube,
        },
        ground_names=["floor", "float", "sink"],
    )
    assert dirty["ok"] is False
    assert len(dirty["sinking"]) == 1
    assert len(dirty["floating"]) == 1
    assert len(dirty["overlaps"]) == 1
    assert len(dirty["abnormal_scale"]) == 1
    assert dirty["abnormal_scale"][0]["reason"] == "too_small"


def test_frame_bounds_camera_positions() -> None:
    box = AABB(min_pt=(-1.0, -1.0, 0.0), max_pt=(1.0, 1.0, 2.0))
    views = frame_bounds_camera_positions(box)
    assert set(views.keys()) == {"hero", "front", "side", "top", "back"}
    for view_data in views.values():
        assert view_data["target"] == [0.0, 0.0, 1.0]
        assert view_data["location"] != view_data["target"]
