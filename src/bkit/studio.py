"""Dark industrial studio and RF optical breadboard environment presets."""

from __future__ import annotations

import math
from typing import Any

from bkit.geometry import Vec3
from bkit.inspect import point_camera_at
from bkit.materials import matte_charcoal_studio, optical_breadboard_metal
from bkit.mesh import add_beveled_box, create_mesh_object
from bkit.safe_bpy import require_bpy


def _configure_dark_world(
    strength: float = 0.08,
    color: tuple[float, float, float, float] = (0.04, 0.055, 0.08, 1.0),
) -> None:
    bpy = require_bpy()
    scene = bpy.context.scene
    if scene.world is None:
        scene.world = bpy.data.worlds.new("BKitDarkWorld")
    world = scene.world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Color"].default_value = color
    bg.inputs["Strength"].default_value = float(strength)
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])


def _add_area_light(
    name: str,
    location: Vec3,
    target: Vec3,
    *,
    energy: float,
    size: float,
    size_y: float | None = None,
    color: tuple[float, float, float] = (1.0, 1.0, 1.0),
    collection: Any,
) -> Any:
    bpy = require_bpy()
    ldata = bpy.data.lights.new(name=name, type="AREA")
    ldata.energy = float(energy)
    ldata.color = (float(color[0]), float(color[1]), float(color[2]))
    if size_y is not None:
        ldata.shape = "RECTANGLE"
        ldata.size = float(size)
        ldata.size_y = float(size_y)
    else:
        ldata.shape = "SQUARE"
        ldata.size = float(size)
    lobj = bpy.data.objects.new(name, ldata)
    collection.objects.link(lobj)
    point_camera_at(lobj, target, location=location)
    return lobj


def _add_cyclorama(collection: Any, material: Any, *, width: float = 6.5) -> Any:
    """Build a seamless curved dark cyclorama floor+backdrop with floor plane flush at z=0."""
    import bmesh  # type: ignore[import-not-found]

    bm = bmesh.new()
    hw = float(width) * 0.5
    profile: list[tuple[float, float]] = [
        (-3.2, 0.0),
        (0.95, 0.0),
        (1.35, 0.05),
        (1.70, 0.22),
        (1.98, 0.58),
        (2.12, 1.15),
        (2.16, 2.60),
    ]
    rows: list[tuple[Any, Any]] = []
    for y, z in profile:
        v0 = bm.verts.new((-hw, y, z))
        v1 = bm.verts.new((hw, y, z))
        rows.append((v0, v1))
    for i in range(len(rows) - 1):
        bm.faces.new((rows[i][0], rows[i][1], rows[i + 1][1], rows[i + 1][0]))

    # Keep single clean upward-facing cyclorama surface at Z=0 so there is zero floor seam
    obj = create_mesh_object(
        "StudioCyclorama",
        bm,
        collection,
        material=material,
        location=(0.0, 0.0, 0.0),
        smooth=True,
        edge_split_deg=None,
    )
    return obj


def _create_hero_camera(
    name: str,
    *,
    location: Vec3,
    target: Vec3,
    lens: float,
    dof_fstop: float | None,
    collection: Any,
) -> Any:
    bpy = require_bpy()
    cam_data = bpy.data.cameras.new(name=name)
    cam_data.lens = float(lens)
    cam_data.clip_start = 0.01
    cam_data.clip_end = 100.0
    if dof_fstop is not None:
        cam_data.dof.use_dof = True
        cam_data.dof.aperture_fstop = float(dof_fstop)
        dist = math.dist(location, target)
        cam_data.dof.focus_distance = max(dist, 0.1)

    cam_obj = bpy.data.objects.new(name, cam_data)
    collection.objects.link(cam_obj)
    point_camera_at(cam_obj, target, location=location)
    bpy.context.scene.camera = cam_obj
    return cam_obj


def build_dark_industrial_studio(
    collection: Any,
    *,
    cyclorama_width: float = 6.5,
    floor_size: float = 8.0,
    camera_location: Vec3 = (0.48, -0.78, 0.34),
    camera_target: Vec3 = (0.0, 0.0, 0.145),
    lens: float = 55.0,
    dof_fstop: float | None = 4.5,
) -> dict[str, Any]:
    """Create a dark charcoal industrial hardware teardown studio with 4-point dramatic lighting."""
    del floor_size
    _configure_dark_world(strength=0.04, color=(0.025, 0.032, 0.048, 1.0))
    mat_studio = matte_charcoal_studio()

    cyclorama = _add_cyclorama(collection, mat_studio, width=cyclorama_width)

    lights = [
        _add_area_light(
            "KeySoftbox",
            (0.95, -1.05, 1.15),
            camera_target,
            energy=145.0,
            size=0.72,
            size_y=0.45,
            color=(1.0, 0.94, 0.86),
            collection=collection,
        ),
        _add_area_light(
            "CoolFill",
            (-1.25, -0.80, 0.80),
            camera_target,
            energy=42.0,
            size=0.95,
            color=(0.68, 0.85, 1.0),
            collection=collection,
        ),
        _add_area_light(
            "RimStrip",
            (-0.25, 1.15, 0.95),
            camera_target,
            energy=165.0,
            size=1.2,
            size_y=0.20,
            color=(0.86, 0.94, 1.0),
            collection=collection,
        ),
        _add_area_light(
            "TopAccentStrip",
            (0.10, -0.10, 1.28),
            camera_target,
            energy=58.0,
            size=1.1,
            size_y=0.16,
            color=(1.0, 0.98, 0.95),
            collection=collection,
        ),
    ]

    camera = _create_hero_camera(
        "MainCamera",
        location=camera_location,
        target=camera_target,
        lens=lens,
        dof_fstop=dof_fstop,
        collection=collection,
    )
    return {"cyclorama": cyclorama, "floor": cyclorama, "lights": lights, "camera": camera}


def build_rf_lab_studio(
    collection: Any,
    *,
    breadboard_size: Vec3 = (0.72, 0.56, 0.024),
    hole_pitch: float = 0.04,
    camera_location: Vec3 = (0.56, -0.68, 0.44),
    camera_target: Vec3 = (0.0, 0.0, 0.17),
    lens: float = 50.0,
    dof_fstop: float | None = 5.6,
) -> dict[str, Any]:
    """Create a dark RF laboratory bench with a metric optical breadboard and technical lighting."""
    import bmesh  # type: ignore[import-not-found]
    from mathutils import Matrix  # type: ignore[import-not-found]

    _configure_dark_world(strength=0.05, color=(0.015, 0.025, 0.045, 1.0))
    mat_studio = matte_charcoal_studio("RFLabBackdrop")
    mat_bench = optical_breadboard_metal("OpticalBreadboard")
    mat_insert = optical_breadboard_metal("BreadboardInsert")

    cyclorama = _add_cyclorama(collection, mat_studio, width=4.6)

    bx, by, bz = breadboard_size
    # Top surface of breadboard sits at z = 0.0 so fixture rests cleanly on Z = 0
    bench = add_beveled_box(
        "OpticalBreadboard",
        (bx, by, bz),
        collection,
        location=(0.0, 0.0, -bz * 0.5),
        material=mat_bench,
        bevel=0.003,
    )

    # Metric M6 tapped-hole bezel rings embedded flush on breadboard perimeter
    bm = bmesh.new()
    nx = int(bx / hole_pitch) - 1
    ny = int(by / hole_pitch) - 1
    for ix in range(-nx // 2, nx // 2 + 1):
        for iy in range(-ny // 2, ny // 2 + 1):
            px = ix * hole_pitch
            py = iy * hole_pitch
            # Skip central area covered by RF fixture
            if abs(px) < 0.12 and abs(py) < 0.12:
                continue
            part = bmesh.ops.create_cone(
                bm,
                cap_ends=True,
                cap_tris=False,
                segments=12,
                radius1=0.0032,
                radius2=0.0032,
                depth=0.0012,
            )
            bmesh.ops.transform(bm, matrix=Matrix.Translation((px, py, 0.0002)), verts=part["verts"])
    holes = create_mesh_object("BreadboardGrid", bm, collection, material=mat_insert, smooth=True)

    lights = [
        _add_area_light(
            "RFKeyCool",
            (0.95, -0.95, 1.15),
            (0.0, 0.0, 0.08),
            energy=58.0,
            size=0.72,
            color=(0.86, 0.94, 1.0),
            collection=collection,
        ),
        _add_area_light(
            "RFRimWarm",
            (-0.90, 1.05, 0.90),
            (0.0, 0.0, 0.08),
            energy=82.0,
            size=0.95,
            size_y=0.22,
            color=(1.0, 0.88, 0.72),
            collection=collection,
        ),
        _add_area_light(
            "RFFillLow",
            (-1.10, -0.65, 0.55),
            (0.0, 0.0, 0.06),
            energy=22.0,
            size=0.85,
            color=(0.62, 0.78, 1.0),
            collection=collection,
        ),
    ]

    camera = _create_hero_camera(
        "MainCamera",
        location=camera_location,
        target=camera_target,
        lens=lens,
        dof_fstop=dof_fstop,
        collection=collection,
    )
    return {
        "cyclorama": cyclorama,
        "breadboard": bench,
        "grid": holes,
        "lights": lights,
        "camera": camera,
    }
