"""Blender spatial adapters built on bkit.geometry (world AABB, grounding, alignment, audit)."""

from __future__ import annotations

from typing import Any, Iterable, Literal

from bkit.geometry import (
    AABB,
    AxisAlign,
    Vec3,
    align_offset,
    audit_bounds,
    ground_offset_z,
    stack_offset,
    uniform_scale_factor,
)
from bkit.safe_bpy import require_bpy


def _evaluated_world_corners(obj: Any, depsgraph: Any = None) -> list[Vec3]:
    bpy = require_bpy()
    from mathutils import Vector  # type: ignore[import-not-found]

    dg = depsgraph or bpy.context.evaluated_depsgraph_get()
    eval_obj = obj.evaluated_get(dg)
    mat = eval_obj.matrix_world
    corners: list[Vec3] = []
    for corner in eval_obj.bound_box:
        world_pt = mat @ Vector((corner[0], corner[1], corner[2]))
        corners.append((float(world_pt.x), float(world_pt.y), float(world_pt.z)))
    return corners


def world_aabb(obj: Any, *, depsgraph: Any = None) -> AABB:
    """Compute the world-space AABB of a single Blender object."""
    bpy = require_bpy()
    bpy.context.view_layer.update()
    dg = depsgraph or bpy.context.evaluated_depsgraph_get()
    return AABB.from_points(_evaluated_world_corners(obj, depsgraph=dg))


def world_aabb_hierarchy(
    root_obj: Any,
    *,
    include_types: tuple[str, ...] = ("MESH", "CURVE", "SURFACE", "META", "FONT"),
    depsgraph: Any = None,
) -> AABB:
    """Compute the combined world-space AABB of root_obj and all matching descendants."""
    bpy = require_bpy()
    bpy.context.view_layer.update()
    dg = depsgraph or bpy.context.evaluated_depsgraph_get()

    candidates: list[Any] = [root_obj, *root_obj.children_recursive]
    points: list[Vec3] = []
    for obj in candidates:
        if obj.type in include_types:
            points.extend(_evaluated_world_corners(obj, depsgraph=dg))

    if not points:
        # Fall back to the root object's own bounding box if no geometry children exist.
        points = _evaluated_world_corners(root_obj, depsgraph=dg)
    return AABB.from_points(points)


def _object_box(obj: Any, *, hierarchy: bool) -> AABB:
    return world_aabb_hierarchy(obj) if hierarchy else world_aabb(obj)


def _translate_world(obj: Any, delta: Vec3) -> None:
    bpy = require_bpy()
    dx, dy, dz = delta
    if dx == 0.0 and dy == 0.0 and dz == 0.0:
        return
    obj.matrix_world.translation.x += dx
    obj.matrix_world.translation.y += dy
    obj.matrix_world.translation.z += dz
    bpy.context.view_layer.update()


def ground_object(obj: Any, target_z: float = 0.0, *, hierarchy: bool = True) -> float:
    """Shift obj vertically so its lowest world-space point rests on target_z."""
    box = _object_box(obj, hierarchy=hierarchy)
    dz = ground_offset_z(box, target_z=target_z)
    _translate_world(obj, (0.0, 0.0, dz))
    return dz


def normalize_size(
    obj: Any,
    target_size: float,
    *,
    axis: Literal["max", "x", "y", "z"] = "max",
    hierarchy: bool = True,
    ground_z: float | None = None,
) -> float:
    """Uniformly scale obj so its chosen world extent equals target_size; optionally ground it."""
    bpy = require_bpy()
    box = _object_box(obj, hierarchy=hierarchy)
    factor = uniform_scale_factor(box, target_size=target_size, axis=axis)
    obj.scale = (obj.scale[0] * factor, obj.scale[1] * factor, obj.scale[2] * factor)
    bpy.context.view_layer.update()
    if ground_z is not None:
        ground_object(obj, target_z=ground_z, hierarchy=hierarchy)
    return factor


def align_object(
    mover: Any,
    reference: Any,
    *,
    x: AxisAlign | None = None,
    y: AxisAlign | None = None,
    z: AxisAlign | None = None,
    hierarchy: bool = True,
) -> Vec3:
    """Translate mover so its world AABB aligns to reference on the requested axes."""
    mover_box = _object_box(mover, hierarchy=hierarchy)
    ref_box = _object_box(reference, hierarchy=hierarchy)
    delta = align_offset(mover_box, ref_box, x=x, y=y, z=z)
    _translate_world(mover, delta)
    return delta


def stack_object(
    mover: Any,
    support: Any,
    *,
    gap: float = 0.0,
    align_xy: bool = False,
    hierarchy: bool = True,
) -> Vec3:
    """Place mover on top of support in world space with an optional vertical gap."""
    mover_box = _object_box(mover, hierarchy=hierarchy)
    support_box = _object_box(support, hierarchy=hierarchy)
    delta = stack_offset(mover_box, support_box, gap=gap, align_xy=align_xy)
    _translate_world(mover, delta)
    return delta


def audit_scene(
    *,
    collection_name: str | None = None,
    object_names: Iterable[str] | None = None,
    object_types: tuple[str, ...] = ("MESH",),
    floor_z: float = 0.0,
    floor_tolerance: float = 1e-3,
    overlap_tolerance: float = 1e-3,
    min_extent: float = 1e-4,
    max_extent: float = 500.0,
    ground_names: Iterable[str] | None = None,
    ignore_overlap_pairs: Iterable[tuple[str, str]] = (),
) -> dict[str, object]:
    """Run spatial health checks across selected scene objects and return a JSON-friendly report."""
    bpy = require_bpy()
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()

    if collection_name is not None:
        col = bpy.data.collections.get(collection_name)
        if col is None:
            raise LookupError(f"Collection {collection_name!r} not found")
        pool = list(col.all_objects)
    else:
        pool = list(bpy.context.scene.objects)

    name_filter = set(object_names) if object_names is not None else None
    boxes: dict[str, AABB] = {}
    for obj in pool:
        if obj.type not in object_types:
            continue
        if name_filter is not None and obj.name not in name_filter:
            continue
        boxes[obj.name] = world_aabb(obj, depsgraph=dg)

    report = audit_bounds(
        boxes,
        floor_z=floor_z,
        floor_tolerance=floor_tolerance,
        overlap_tolerance=overlap_tolerance,
        min_extent=min_extent,
        max_extent=max_extent,
        ground_names=ground_names,
        ignore_overlap_pairs=ignore_overlap_pairs,
    )
    report["object_count"] = len(boxes)
    report["bounds"] = {name: box.to_dict() for name, box in sorted(boxes.items())}
    return report
