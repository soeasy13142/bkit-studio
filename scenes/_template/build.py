"""Starter template for reproducible Blender scenes driven by bkit."""

from __future__ import annotations

from bkit import safe_bpy, spatial
from bkit.registry import SceneSpec

SCENE_SPEC = SceneSpec(
    name="_template",
    module="scenes._template.build",
    title="Starter Scene Template",
    tier="template",
    summary="Minimal reproducible bkit scene template with grounding and spatial audit.",
    default_resolution=(1280, 720),
    default_samples=32,
    frame_start=1,
    frame_end=1,
    hero_frames=(1,),
)


def build() -> dict[str, object]:
    """Build or rebuild the scene cleanly and return a spatial audit report."""
    bpy = safe_bpy.require_bpy()
    safe_bpy.reset_scene(configure_metric=True)
    col = safe_bpy.ensure_collection("SceneObjects")

    # Example object: 1m cube grounded on z = 0.
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, 0.0))
    cube = bpy.context.active_object
    cube.name = "DemoCube"

    for c in list(cube.users_collection):
        c.objects.unlink(cube)
    col.objects.link(cube)

    mat = safe_bpy.ensure_principled_material(
        "DemoMaterial",
        base_color=(0.2, 0.55, 0.85, 1.0),
        roughness=0.35,
    )
    cube.data.materials.append(mat)

    spatial.ground_object(cube, target_z=0.0)
    return spatial.audit_scene(collection_name="SceneObjects", ground_names=["DemoCube"])


if __name__ == "__main__":
    print(build())
