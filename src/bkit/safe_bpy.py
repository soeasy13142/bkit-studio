"""Safe, version-resilient Blender API wrappers for Blender 4.2 LTS – 5.x."""

from __future__ import annotations

import re
from datetime import datetime
from pathlib import Path
from typing import Any, Iterable

from bkit.runtime import find_repo_root

_CYCLES_GPU_PRIORITY: tuple[str, ...] = ("OPTIX", "CUDA", "METAL", "HIP", "ONEAPI")


def _select_cycles_device_type(available_types: Iterable[str]) -> str:
    """Pick the highest-priority GPU compute backend, or 'NONE' for CPU fallback."""
    avail = {str(t).upper() for t in available_types}
    for backend in _CYCLES_GPU_PRIORITY:
        if backend in avail:
            return backend
    return "NONE"


def set_action_interpolation(obj: Any, interpolation: str = "LINEAR") -> int:
    """Set keyframe interpolation across both Blender 4.x and 5.x Slotted Action APIs."""
    anim = getattr(obj, "animation_data", None)
    action = getattr(anim, "action", None) if anim is not None else None
    if action is None:
        return 0

    fcurves: list[Any] = []
    if hasattr(action, "fcurves"):
        fcurves.extend(action.fcurves)
    elif hasattr(action, "layers"):
        slot = getattr(anim, "action_slot", None)
        for layer in action.layers:
            for strip in getattr(layer, "strips", ()):
                if hasattr(strip, "channelbag") and slot is not None:
                    bag = strip.channelbag(slot)
                    if bag is not None and hasattr(bag, "fcurves"):
                        fcurves.extend(bag.fcurves)

    updated = 0
    for fc in fcurves:
        for kp in getattr(fc, "keyframe_points", ()):
            kp.interpolation = interpolation
            updated += 1
    return updated


def configure_color_management(
    scene: Any = None,
    *,
    view_transform: str = "AgX",
    look: str = "AgX - Medium High Contrast",
    exposure: float = 0.0,
) -> dict[str, str]:
    """Configure scene view transform and look safely by probing bl_rna enums."""
    bpy = require_bpy()
    target_scene = scene or bpy.context.scene
    vs = target_scene.view_settings

    valid_views = get_enum_identifiers(type(vs), "view_transform")
    if view_transform in valid_views:
        vs.view_transform = view_transform
    elif "AgX" in valid_views:
        vs.view_transform = "AgX"
    elif "Filmic" in valid_views:
        vs.view_transform = "Filmic"

    valid_looks = get_enum_identifiers(type(vs), "look")
    if look in valid_looks:
        vs.look = look
    elif "None" in valid_looks:
        vs.look = "None"

    vs.exposure = float(exposure)
    return {
        "view_transform": str(vs.view_transform),
        "look": str(vs.look),
    }


def configure_cycles_optix(
    scene: Any = None,
    *,
    samples: int = 128,
    resolution: tuple[int, int] = (1920, 1080),
    use_denoising: bool = True,
    noise_threshold: float = 0.02,
    max_bounces: int = 8,
    transparent_bg: bool = False,
) -> dict[str, object]:
    """Configure Cycles with GPU OPTIX->CUDA->CPU fallback, denoising, and AgX color management."""
    bpy = require_bpy()
    target_scene = scene or bpy.context.scene
    actual_engine = set_render_engine("CYCLES", scene=target_scene)

    cycles = target_scene.cycles
    cycles.samples = int(samples)
    if hasattr(cycles, "use_adaptive_sampling"):
        cycles.use_adaptive_sampling = True
    if hasattr(cycles, "adaptive_threshold"):
        cycles.adaptive_threshold = float(noise_threshold)
    if hasattr(cycles, "max_bounces"):
        cycles.max_bounces = int(max_bounces)
    if hasattr(cycles, "diffuse_bounces"):
        cycles.diffuse_bounces = min(4, int(max_bounces))
    if hasattr(cycles, "glossy_bounces"):
        cycles.glossy_bounces = min(4, int(max_bounces))
    if hasattr(cycles, "transmission_bounces"):
        cycles.transmission_bounces = min(8, int(max_bounces))
    if hasattr(cycles, "transparent_max_bounces"):
        cycles.transparent_max_bounces = min(8, int(max_bounces))

    selected_backend = "NONE"
    device_mode = "CPU"
    try:
        prefs = bpy.context.preferences.addons["cycles"].preferences
        prefs.refresh_devices()
        gpu_types = [d.type for d in prefs.devices if d.type != "CPU"]
        selected_backend = _select_cycles_device_type(gpu_types)
        if selected_backend != "NONE":
            prefs.compute_device_type = selected_backend
            prefs.refresh_devices()
            for dev in prefs.devices:
                dev.use = dev.type == selected_backend
            cycles.device = "GPU"
            device_mode = "GPU"
        else:
            cycles.device = "CPU"
    except Exception:
        cycles.device = "CPU"
        selected_backend = "NONE"
        device_mode = "CPU"

    if hasattr(cycles, "use_denoising"):
        cycles.use_denoising = bool(use_denoising)
    if use_denoising and hasattr(cycles, "denoiser"):
        valid_denoisers = get_enum_identifiers(type(cycles), "denoiser")
        if selected_backend == "OPTIX" and "OPTIX" in valid_denoisers:
            cycles.denoiser = "OPTIX"
        elif "OPENIMAGEDENOISE" in valid_denoisers:
            cycles.denoiser = "OPENIMAGEDENOISE"

    render = target_scene.render
    render.resolution_x = int(resolution[0])
    render.resolution_y = int(resolution[1])
    render.resolution_percentage = 100
    render.film_transparent = bool(transparent_bg)
    if hasattr(render, "use_persistent_data"):
        render.use_persistent_data = True

    cm = configure_color_management(target_scene)
    return {
        "engine": actual_engine,
        "device": device_mode,
        "backend": selected_backend,
        "samples": int(samples),
        "resolution": [int(resolution[0]), int(resolution[1])],
        "color_management": cm,
    }


def require_bpy() -> Any:
    """Import and return bpy, raising a clear RuntimeError outside Blender."""
    try:
        import bpy  # type: ignore[import-not-found]
    except ImportError as exc:
        raise RuntimeError(
            "bpy is only available inside Blender's Python runtime; "
            "run this via Blender or mcp-for-blender execute_blender_code."
        ) from exc
    return bpy


def get_blender_version() -> tuple[int, int, int]:
    """Return Blender's (major, minor, patch) version tuple."""
    bpy = require_bpy()
    ver = tuple(int(v) for v in bpy.app.version[:3])
    return (ver[0], ver[1], ver[2])


def find_shader_node(material: Any, node_type: str) -> Any:
    """Find the first shader node matching node.type (never localized node.name)."""
    if material is None or not getattr(material, "use_nodes", False) or material.node_tree is None:
        raise LookupError(f"Material {getattr(material, 'name', material)!r} has no active node_tree")
    for node in material.node_tree.nodes:
        if node.type == node_type:
            return node
    raise LookupError(f"No shader node of type {node_type!r} in material {material.name!r}")


def ensure_principled_material(
    name: str,
    *,
    base_color: tuple[float, float, float, float] | None = None,
    roughness: float | None = None,
    metallic: float | None = None,
) -> Any:
    """Create or reuse a Principled BSDF material, setting shader inputs safely."""
    bpy = require_bpy()
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = find_shader_node(mat, "BSDF_PRINCIPLED")

    if base_color is not None:
        rgba = tuple(float(c) for c in base_color)
        if len(rgba) == 3:
            rgba = (*rgba, 1.0)
        if "Base Color" in bsdf.inputs:
            bsdf.inputs["Base Color"].default_value = rgba
        # Also mirror to diffuse_color for solid-mode viewport visibility.
        mat.diffuse_color = rgba
    if roughness is not None and "Roughness" in bsdf.inputs:
        bsdf.inputs["Roughness"].default_value = float(roughness)
    if metallic is not None and "Metallic" in bsdf.inputs:
        bsdf.inputs["Metallic"].default_value = float(metallic)
    return mat


def get_enum_identifiers(bl_rna_holder: Any, prop_name: str) -> list[str]:
    """Read valid enum identifiers dynamically from bl_rna.properties."""
    prop = bl_rna_holder.bl_rna.properties[prop_name]
    return [item.identifier for item in prop.enum_items]


def set_render_engine(engine: str, *, scene: Any = None) -> str:
    """Assign scene.render.engine safely, handling Blender 4.x/5.x EEVEE renames."""
    bpy = require_bpy()
    target_scene = scene or bpy.context.scene
    try:
        target_scene.render.engine = engine
        return str(target_scene.render.engine)
    except TypeError as exc:
        valid = re.findall(r"'([^']+)'", str(exc))
        # Handle BLENDER_EEVEE <-> BLENDER_EEVEE_NEXT across Blender 4.2–5.x.
        eevee_aliases = {
            "BLENDER_EEVEE": "BLENDER_EEVEE_NEXT",
            "BLENDER_EEVEE_NEXT": "BLENDER_EEVEE",
        }
        alt = eevee_aliases.get(engine)
        if alt and alt in valid:
            target_scene.render.engine = alt
            return str(target_scene.render.engine)
        raise ValueError(
            f"Render engine {engine!r} is not supported in this Blender build; valid engines: {valid}"
        ) from exc


def configure_metric_scene(*, scene: Any = None, scale_length: float = 1.0) -> None:
    """Configure the scene to use metric units in meters (1 BU = 1 m)."""
    bpy = require_bpy()
    target_scene = scene or bpy.context.scene
    unit_settings = target_scene.unit_settings
    if "METRIC" in get_enum_identifiers(type(unit_settings), "system"):
        unit_settings.system = "METRIC"
    unit_settings.scale_length = float(scale_length)
    if "METERS" in get_enum_identifiers(type(unit_settings), "length_unit"):
        unit_settings.length_unit = "METERS"


def ensure_collection(name: str, *, parent: Any = None) -> Any:
    """Get or create a collection and link it under parent (or the scene root)."""
    bpy = require_bpy()
    col = bpy.data.collections.get(name) or bpy.data.collections.new(name)
    target_parent = parent or bpy.context.scene.collection
    if col.name not in target_parent.children:
        target_parent.children.link(col)
    return col


def reset_scene(
    *,
    keep_cameras: bool = False,
    keep_lights: bool = False,
    configure_metric: bool = True,
) -> None:
    """Clear scene objects and unused data blocks without relying on fragile bpy.ops context."""
    bpy = require_bpy()
    keep_types: set[str] = set()
    if keep_cameras:
        keep_types.add("CAMERA")
    if keep_lights:
        keep_types.add("LIGHT")

    for obj in list(bpy.data.objects):
        if obj.type in keep_types:
            continue
        bpy.data.objects.remove(obj, do_unlink=True)

    root_col = bpy.context.scene.collection
    for col in list(bpy.data.collections):
        if col == root_col:
            continue
        if len(col.objects) == 0 and len(col.children) == 0:
            bpy.data.collections.remove(col)

    if hasattr(bpy.data, "orphans_purge"):
        bpy.data.orphans_purge(do_recursive=True)

    if configure_metric:
        configure_metric_scene(scene=bpy.context.scene)


def save_checkpoint(
    name: str,
    *,
    directory: str | Path = "checkpoints",
    repo_root: str | Path | None = None,
) -> Path:
    """Save a copy of the current .blend file as a timestamped checkpoint."""
    bpy = require_bpy()
    dir_path = Path(directory)
    if not dir_path.is_absolute():
        root = find_repo_root(repo_root) if repo_root is None else Path(repo_root).resolve()
        dir_path = root / dir_path
    dir_path.mkdir(parents=True, exist_ok=True)

    safe_slug = re.sub(r"[^a-zA-Z0-9._-]+", "_", name).strip("_") or "checkpoint"
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    target = dir_path / f"{stamp}_{safe_slug}.blend"
    # copy=True writes the checkpoint without switching Blender's active file path.
    bpy.ops.wm.save_as_mainfile(filepath=str(target), copy=True)
    return target
