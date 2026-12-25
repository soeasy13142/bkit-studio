"""bkit: Code-driven Blender 4.2–5.x engineering framework for bkit-studio."""

from __future__ import annotations

from bkit.geometry import (
    AABB,
    Vec3,
    audit_bounds,
    detect_overlaps,
    frame_bounds_camera_positions,
)
from bkit.registry import SceneSpec, discover_scenes, find_blender_executable
from bkit.runtime import ensure_repo_on_path, reload_prefix, run_scene

__all__ = [
    "AABB",
    "SceneSpec",
    "Vec3",
    "audit_bounds",
    "detect_overlaps",
    "discover_scenes",
    "ensure_repo_on_path",
    "find_blender_executable",
    "frame_bounds_camera_positions",
    "reload_prefix",
    "run_scene",
]
