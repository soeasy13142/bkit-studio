"""Local-origin-safe industrial bmesh primitives for Blender 4.2–5.x."""

from __future__ import annotations

import math
from typing import Any

from bkit.geometry import Vec3
from bkit.safe_bpy import require_bpy


def arc_angles(start: float, end: float, segments: int) -> tuple[list[float], bool]:
    """Return sample angles from start to end and whether the arc forms a closed 2*pi loop."""
    if segments < 3:
        raise ValueError(f"segments must be >= 3, got {segments}")
    span = float(end) - float(start)
    if span <= 1e-9:
        raise ValueError(f"arc end ({end}) must be greater than start ({start})")
    is_closed = abs(span - 2.0 * math.pi) <= 1e-6 or span >= 2.0 * math.pi - 1e-6
    if is_closed:
        angles = [float(start) + (2.0 * math.pi * i) / segments for i in range(segments)]
        return angles, True
    angles = [float(start) + (span * i) / segments for i in range(segments + 1)]
    return angles, False


def set_smooth(obj: Any, *, auto_edge_split_deg: float | None = 38.0) -> None:
    """Apply smooth polygon shading and an optional EdgeSplit modifier for crisp mechanical edges."""
    if getattr(obj, "type", None) != "MESH":
        return
    mesh = obj.data
    if hasattr(mesh, "polygons") and len(mesh.polygons) > 0:
        mesh.polygons.foreach_set("use_smooth", [True] * len(mesh.polygons))
        mesh.update()
    if auto_edge_split_deg is not None:
        mod = obj.modifiers.get("BKitEdgeSplit") or obj.modifiers.new("BKitEdgeSplit", type="EDGE_SPLIT")
        mod.split_angle = math.radians(float(auto_edge_split_deg))
        mod.use_edge_angle = True
        mod.use_edge_sharp = False


def create_mesh_object(
    name: str,
    bm: Any,
    collection: Any,
    *,
    material: Any = None,
    location: Vec3 = (0.0, 0.0, 0.0),
    rotation: Vec3 = (0.0, 0.0, 0.0),
    smooth: bool = False,
    edge_split_deg: float | None = 38.0,
) -> Any:
    """Finalize a bmesh into a Blender mesh object centered at local origin."""
    bpy = require_bpy()
    import bmesh  # type: ignore[import-not-found]

    if len(bm.faces) > 0:
        bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    bm.normal_update()

    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()

    obj = bpy.data.objects.new(name, mesh)
    collection.objects.link(obj)
    obj.location = (float(location[0]), float(location[1]), float(location[2]))
    obj.rotation_euler = (float(rotation[0]), float(rotation[1]), float(rotation[2]))
    if material is not None:
        obj.data.materials.append(material)
    if smooth:
        set_smooth(obj, auto_edge_split_deg=edge_split_deg)
    return obj


def add_beveled_box(
    name: str,
    size_xyz: Vec3,
    collection: Any,
    *,
    location: Vec3 = (0.0, 0.0, 0.0),
    rotation: Vec3 = (0.0, 0.0, 0.0),
    material: Any = None,
    bevel: float = 0.0,
    segments: int = 2,
) -> Any:
    """Create a local-origin-centered box with optional machined edge bevel."""
    import bmesh  # type: ignore[import-not-found]

    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    sx, sy, sz = float(size_xyz[0]), float(size_xyz[1]), float(size_xyz[2])
    bmesh.ops.scale(bm, vec=(sx, sy, sz), verts=list(bm.verts))
    if bevel > 0.0:
        max_bevel = min(sx, sy, sz) * 0.42
        bmesh.ops.bevel(
            bm,
            geom=list(bm.edges),
            offset=min(float(bevel), max_bevel),
            segments=int(segments),
            affect="EDGES",
        )
    return create_mesh_object(
        name,
        bm,
        collection,
        material=material,
        location=location,
        rotation=rotation,
        smooth=bevel > 0.0,
        edge_split_deg=35.0,
    )


def add_cylinder(
    name: str,
    radius_bottom: float,
    radius_top: float,
    height: float,
    collection: Any,
    *,
    location: Vec3 = (0.0, 0.0, 0.0),
    rotation: Vec3 = (0.0, 0.0, 0.0),
    material: Any = None,
    segments: int = 48,
    bevel: float = 0.0,
) -> Any:
    """Create a local-origin-centered cylinder/frustum along local Z with optional end chamfers."""
    import bmesh  # type: ignore[import-not-found]

    bm = bmesh.new()
    bmesh.ops.create_cone(
        bm,
        cap_ends=True,
        cap_tris=False,
        segments=int(segments),
        radius1=float(radius_bottom),
        radius2=float(radius_top),
        depth=float(height),
    )
    if bevel > 0.0:
        cap_edges = [
            e
            for e in bm.edges
            if len(e.link_faces) == 2 and abs(e.verts[0].co.z - e.verts[1].co.z) < 1e-5
        ]
        if cap_edges:
            bmesh.ops.bevel(bm, geom=cap_edges, offset=float(bevel), segments=2, affect="EDGES")
    return create_mesh_object(
        name,
        bm,
        collection,
        material=material,
        location=location,
        rotation=rotation,
        smooth=True,
        edge_split_deg=38.0,
    )


def add_tube(
    name: str,
    inner_radius: float,
    outer_radius: float,
    height: float,
    collection: Any,
    *,
    location: Vec3 = (0.0, 0.0, 0.0),
    rotation: Vec3 = (0.0, 0.0, 0.0),
    material: Any = None,
    segments: int = 64,
    bevel: float = 0.0,
    arc_start: float = 0.0,
    arc_end: float = 2.0 * math.pi,
) -> Any:
    """Create a local-origin-centered hollow tube or cutaway cylindrical sector along local Z."""
    import bmesh  # type: ignore[import-not-found]

    r_in = float(inner_radius)
    r_out = float(outer_radius)
    if r_in <= 0.0 or r_out <= r_in:
        raise ValueError(f"Expected 0 < inner_radius < outer_radius, got {r_in}, {r_out}")

    angles, is_closed = arc_angles(arc_start, arc_end, int(segments))
    half_h = float(height) * 0.5
    bm = bmesh.new()

    in_bot: list[Any] = []
    in_top: list[Any] = []
    out_bot: list[Any] = []
    out_top: list[Any] = []
    for ang in angles:
        ca, sa = math.cos(ang), math.sin(ang)
        in_bot.append(bm.verts.new((r_in * ca, r_in * sa, -half_h)))
        in_top.append(bm.verts.new((r_in * ca, r_in * sa, half_h)))
        out_bot.append(bm.verts.new((r_out * ca, r_out * sa, -half_h)))
        out_top.append(bm.verts.new((r_out * ca, r_out * sa, half_h)))

    n = len(angles)
    pair_count = n if is_closed else n - 1
    for i in range(pair_count):
        nxt = (i + 1) % n
        bm.faces.new((out_bot[i], out_bot[nxt], out_top[nxt], out_top[i]))
        bm.faces.new((in_top[i], in_top[nxt], in_bot[nxt], in_bot[i]))
        bm.faces.new((in_top[i], out_top[i], out_top[nxt], in_top[nxt]))
        bm.faces.new((out_bot[i], in_bot[i], in_bot[nxt], out_bot[nxt]))

    if not is_closed:
        bm.faces.new((in_bot[0], out_bot[0], out_top[0], in_top[0]))
        bm.faces.new((out_bot[-1], in_bot[-1], in_top[-1], out_top[-1]))

    if bevel > 0.0:
        max_b = min(r_out - r_in, float(height)) * 0.25
        rim_edges = [
            e
            for e in bm.edges
            if abs(abs(e.verts[0].co.z) - half_h) < 1e-5
            and abs(e.verts[0].co.z - e.verts[1].co.z) < 1e-5
        ]
        if rim_edges:
            bmesh.ops.bevel(bm, geom=rim_edges, offset=min(float(bevel), max_b), segments=2, affect="EDGES")

    return create_mesh_object(
        name,
        bm,
        collection,
        material=material,
        location=location,
        rotation=rotation,
        smooth=True,
        edge_split_deg=35.0,
    )


def add_flange_ring(
    name: str,
    inner_radius: float,
    outer_radius: float,
    thickness: float,
    collection: Any,
    *,
    bolt_count: int = 8,
    bolt_circle_radius: float | None = None,
    bolt_hole_radius: float = 0.003,
    location: Vec3 = (0.0, 0.0, 0.0),
    rotation: Vec3 = (0.0, 0.0, 0.0),
    material: Any = None,
) -> Any:
    """Create a machined circular flange ring with recessed counterbore markers on +Z face."""
    import bmesh  # type: ignore[import-not-found]
    from mathutils import Matrix  # type: ignore[import-not-found]

    r_in = float(inner_radius)
    r_out = float(outer_radius)
    thick = float(thickness)
    bcr = float(bolt_circle_radius) if bolt_circle_radius is not None else 0.5 * (r_in + r_out)

    bm = bmesh.new()
    segs = 64
    half_h = thick * 0.5
    in_bot, in_top, out_bot, out_top = [], [], [], []
    for i in range(segs):
        ang = 2.0 * math.pi * i / segs
        ca, sa = math.cos(ang), math.sin(ang)
        in_bot.append(bm.verts.new((r_in * ca, r_in * sa, -half_h)))
        in_top.append(bm.verts.new((r_in * ca, r_in * sa, half_h)))
        out_bot.append(bm.verts.new((r_out * ca, r_out * sa, -half_h)))
        out_top.append(bm.verts.new((r_out * ca, r_out * sa, half_h)))
    for i in range(segs):
        nxt = (i + 1) % segs
        bm.faces.new((out_bot[i], out_bot[nxt], out_top[nxt], out_top[i]))
        bm.faces.new((in_top[i], in_top[nxt], in_bot[nxt], in_bot[i]))
        bm.faces.new((in_top[i], out_top[i], out_top[nxt], in_top[nxt]))
        bm.faces.new((out_bot[i], in_bot[i], in_bot[nxt], out_bot[nxt]))

    # Add machined washer bosses around bolt circle for crisp specular detail
    for k in range(int(bolt_count)):
        ang = 2.0 * math.pi * k / max(int(bolt_count), 1)
        bx, by = bcr * math.cos(ang), bcr * math.sin(ang)
        boss = bmesh.ops.create_cone(
            bm,
            cap_ends=True,
            cap_tris=False,
            segments=18,
            radius1=float(bolt_hole_radius) * 1.45,
            radius2=float(bolt_hole_radius) * 1.30,
            depth=0.0022,
        )
        bmesh.ops.transform(
            bm,
            matrix=Matrix.Translation((bx, by, half_h + 0.0011)),
            verts=boss["verts"],
        )

    return create_mesh_object(
        name,
        bm,
        collection,
        material=material,
        location=location,
        rotation=rotation,
        smooth=True,
        edge_split_deg=35.0,
    )


def add_hex_socket_bolt(
    name: str,
    *,
    shaft_radius: float = 0.003,
    shaft_length: float = 0.016,
    head_radius: float = 0.0055,
    head_height: float = 0.0055,
    collection: Any,
    location: Vec3 = (0.0, 0.0, 0.0),
    rotation: Vec3 = (0.0, 0.0, 0.0),
    material: Any = None,
) -> Any:
    """Create an M-series socket head cap screw centered at the underside of its head (z = 0)."""
    import bmesh  # type: ignore[import-not-found]
    from mathutils import Matrix  # type: ignore[import-not-found]

    bm = bmesh.new()
    # Shaft extends along -Z from z=0 to z=-shaft_length
    shaft = bmesh.ops.create_cone(
        bm,
        cap_ends=True,
        cap_tris=False,
        segments=18,
        radius1=float(shaft_radius) * 0.92,
        radius2=float(shaft_radius),
        depth=float(shaft_length),
    )
    bmesh.ops.transform(
        bm,
        matrix=Matrix.Translation((0.0, 0.0, -0.5 * float(shaft_length))),
        verts=shaft["verts"],
    )

    # Cylindrical cap head with chamfered top extending from z=0 to z=+head_height
    head = bmesh.ops.create_cone(
        bm,
        cap_ends=True,
        cap_tris=False,
        segments=24,
        radius1=float(head_radius),
        radius2=float(head_radius) * 0.96,
        depth=float(head_height),
    )
    bmesh.ops.transform(
        bm,
        matrix=Matrix.Translation((0.0, 0.0, 0.5 * float(head_height))),
        verts=head["verts"],
    )

    # Hex socket inset rim on top face
    hex_rim = bmesh.ops.create_cone(
        bm,
        cap_ends=True,
        cap_tris=False,
        segments=6,
        radius1=float(head_radius) * 0.52,
        radius2=float(head_radius) * 0.52,
        depth=0.0008,
    )
    bmesh.ops.transform(
        bm,
        matrix=Matrix.Translation((0.0, 0.0, float(head_height) + 0.0002)),
        verts=hex_rim["verts"],
    )

    return create_mesh_object(
        name,
        bm,
        collection,
        material=material,
        location=location,
        rotation=rotation,
        smooth=True,
        edge_split_deg=35.0,
    )


def add_ball_bearing(
    name_prefix: str,
    *,
    inner_radius: float,
    outer_radius: float,
    width: float,
    ball_count: int = 12,
    collection: Any,
    parent: Any = None,
    location: Vec3 = (0.0, 0.0, 0.0),
    rotation: Vec3 = (0.0, 0.0, 0.0),
    mat_steel: Any = None,
    mat_cage: Any = None,
) -> Any:
    """Build a multi-part deep-groove ball bearing (races, brass cage, steel balls) under a root Empty."""
    bpy = require_bpy()
    import bmesh  # type: ignore[import-not-found]
    from mathutils import Matrix  # type: ignore[import-not-found]

    r_in = float(inner_radius)
    r_out = float(outer_radius)
    w = float(width)
    radial = r_out - r_in
    if radial <= 0.0:
        raise ValueError("outer_radius must be larger than inner_radius")

    root = bpy.data.objects.new(f"{name_prefix}_Root", None)
    root.empty_display_type = "PLAIN_AXES"
    root.empty_display_size = max(r_out * 0.35, 0.01)
    root.location = (float(location[0]), float(location[1]), float(location[2]))
    root.rotation_euler = (float(rotation[0]), float(rotation[1]), float(rotation[2]))
    collection.objects.link(root)
    if parent is not None:
        root.parent = parent

    race_thick = radial * 0.26
    r_pitch = 0.5 * (r_in + r_out)
    ball_r = min(radial * 0.24, w * 0.38)

    inner_race = add_tube(
        f"{name_prefix}_InnerRace",
        inner_radius=r_in,
        outer_radius=r_in + race_thick,
        height=w,
        collection=collection,
        material=mat_steel,
        segments=48,
        bevel=min(race_thick * 0.18, 0.0008),
    )
    inner_race.parent = root

    outer_race = add_tube(
        f"{name_prefix}_OuterRace",
        inner_radius=r_out - race_thick,
        outer_radius=r_out,
        height=w,
        collection=collection,
        material=mat_steel,
        segments=48,
        bevel=min(race_thick * 0.18, 0.0008),
    )
    outer_race.parent = root

    # Brass retainer cage
    cage = add_tube(
        f"{name_prefix}_Cage",
        inner_radius=r_pitch - ball_r * 0.42,
        outer_radius=r_pitch + ball_r * 0.42,
        height=w * 0.42,
        collection=collection,
        material=mat_cage or mat_steel,
        segments=48,
        bevel=0.0004,
    )
    cage.parent = root

    # Chrome steel balls merged into one mesh for efficiency
    bm = bmesh.new()
    for k in range(int(ball_count)):
        ang = 2.0 * math.pi * k / int(ball_count)
        part = bmesh.ops.create_uvsphere(bm, u_segments=18, v_segments=12, radius=ball_r)
        bmesh.ops.transform(
            bm,
            matrix=Matrix.Translation((r_pitch * math.cos(ang), r_pitch * math.sin(ang), 0.0)),
            verts=part["verts"],
        )
    balls = create_mesh_object(
        f"{name_prefix}_Balls",
        bm,
        collection,
        material=mat_steel,
        smooth=True,
        edge_split_deg=None,
    )
    balls.parent = root
    return root


def add_cutaway_housing(
    name: str,
    *,
    inner_radius: float,
    outer_radius: float,
    length: float,
    cutaway_start_deg: float = -35.0,
    cutaway_end_deg: float = 85.0,
    collection: Any,
    location: Vec3 = (0.0, 0.0, 0.0),
    rotation: Vec3 = (0.0, 0.0, 0.0),
    material: Any = None,
    segments: int = 72,
) -> Any:
    """Create a cylindrical housing shell spanning outside [cutaway_start_deg, cutaway_end_deg]."""
    start_rad = math.radians(float(cutaway_end_deg))
    end_rad = math.radians(float(cutaway_start_deg) + 360.0)
    return add_tube(
        name,
        inner_radius=inner_radius,
        outer_radius=outer_radius,
        height=length,
        collection=collection,
        location=location,
        rotation=rotation,
        material=material,
        segments=segments,
        bevel=min((outer_radius - inner_radius) * 0.16, 0.0012),
        arc_start=start_rad,
        arc_end=end_rad,
    )
