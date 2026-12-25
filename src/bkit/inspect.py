"""Structured scene inspection and multi-view camera helpers for MCP look loops."""

from __future__ import annotations

from typing import Any

from bkit.geometry import Vec3, frame_bounds_camera_positions
from bkit.safe_bpy import get_blender_version, require_bpy
from bkit.spatial import world_aabb


def point_camera_at(
    camera_obj: Any,
    target: Vec3,
    *,
    location: Vec3 | None = None,
) -> None:
    """Position camera_obj (if given) and aim its -Z axis toward target with +Z up."""
    bpy = require_bpy()
    from mathutils import Vector  # type: ignore[import-not-found]

    if location is not None:
        camera_obj.location = Vector((float(location[0]), float(location[1]), float(location[2])))
    direction = Vector((float(target[0]), float(target[1]), float(target[2]))) - camera_obj.location
    if direction.length <= 1e-8:
        raise ValueError("Camera location and target must not be identical")
    camera_obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    bpy.context.view_layer.update()


def scene_summary(*, include_bounds: bool = True) -> dict[str, object]:
    """Return a concise JSON-friendly summary of the active Blender scene."""
    bpy = require_bpy()
    scene = bpy.context.scene
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()

    objects_info: list[dict[str, object]] = []
    for obj in sorted(scene.objects, key=lambda o: o.name):
        entry: dict[str, object] = {
            "name": obj.name,
            "type": obj.type,
            "location": [round(float(v), 4) for v in obj.location],
            "dimensions": [round(float(v), 4) for v in obj.dimensions],
        }
        if include_bounds and obj.type == "MESH":
            entry["world_aabb"] = world_aabb(obj, depsgraph=dg).to_dict()
        objects_info.append(entry)

    return {
        "blender_version": list(get_blender_version()),
        "render_engine": str(scene.render.engine),
        "unit_system": str(scene.unit_settings.system),
        "unit_scale_length": float(scene.unit_settings.scale_length),
        "active_camera": scene.camera.name if scene.camera else None,
        "collections": [col.name for col in bpy.data.collections],
        "lights": [obj.name for obj in scene.objects if obj.type == "LIGHT"],
        "object_count": len(scene.objects),
        "objects": objects_info,
    }


__all__ = [
    "frame_bounds_camera_positions",
    "point_camera_at",
    "scene_summary",
]
