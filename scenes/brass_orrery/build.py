"""Starter example scene: Animated Brass Mechanical Orrery on an architect's table."""

from __future__ import annotations

import math
from typing import Any, Iterable

from bkit import inspect as bkit_inspect
from bkit import safe_bpy, spatial
from bkit.registry import SceneSpec

SCENE_SPEC = SceneSpec(
    name="brass_orrery",
    module="scenes.brass_orrery.build",
    title="Brass Mechanical Orrery",
    tier="example",
    summary="Starter example demonstrating bkit spatial audit, procedural gears, and MCP hot-reload.",
    default_resolution=(1280, 720),
    default_samples=64,
    frame_start=1,
    frame_end=60,
    fps=24,
    hero_frames=(1,),
)


def _link_only_to(obj: Any, collection: Any) -> None:
    for col in list(obj.users_collection):
        col.objects.unlink(obj)
    collection.objects.link(obj)


def _create_mesh_object(name: str, bm: Any, collection: Any, material: Any = None) -> Any:
    bpy = safe_bpy.require_bpy()
    mesh = bpy.data.meshes.new(name)
    bm.normal_update()
    bm.to_mesh(mesh)
    bm.free()

    obj = bpy.data.objects.new(name, mesh)
    collection.objects.link(obj)
    if material is not None:
        obj.data.materials.append(material)
    return obj


def _set_smooth(obj: Any) -> None:
    if obj.type != "MESH":
        return
    for poly in obj.data.polygons:
        poly.use_smooth = True


def _add_box_mesh(
    name: str,
    size_xyz: tuple[float, float, float],
    center: tuple[float, float, float],
    collection: Any,
    material: Any = None,
    bevel: float = 0.0,
) -> Any:
    import bmesh  # type: ignore[import-not-found]

    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    sx, sy, sz = size_xyz
    bmesh.ops.scale(bm, vec=(sx, sy, sz), verts=bm.verts)
    if bevel > 0.0:
        bmesh.ops.bevel(
            bm,
            geom=list(bm.edges),
            offset=bevel,
            segments=2,
            affect="EDGES",
        )
    obj = _create_mesh_object(name, bm, collection, material=material)
    obj.location = center
    return obj


def _add_cylinder_mesh(
    name: str,
    radius_bottom: float,
    radius_top: float,
    height: float,
    center: tuple[float, float, float],
    collection: Any,
    material: Any = None,
    segments: int = 36,
    bevel: float = 0.0,
) -> Any:
    import bmesh  # type: ignore[import-not-found]

    bm = bmesh.new()
    bmesh.ops.create_cone(
        bm,
        cap_ends=True,
        cap_tris=False,
        segments=segments,
        radius1=radius_bottom,
        radius2=radius_top,
        depth=height,
    )
    if bevel > 0.0:
        cap_edges = [
            e for e in bm.edges if len(e.link_faces) == 2 and abs(e.verts[0].co.z - e.verts[1].co.z) < 1e-5
        ]
        if cap_edges:
            bmesh.ops.bevel(bm, geom=cap_edges, offset=bevel, segments=2, affect="EDGES")
    obj = _create_mesh_object(name, bm, collection, material=material)
    obj.location = center
    _set_smooth(obj)
    return obj


def _add_uv_sphere(
    name: str,
    radius: float,
    center: tuple[float, float, float],
    collection: Any,
    material: Any = None,
    u_segments: int = 32,
    v_segments: int = 20,
) -> Any:
    import bmesh  # type: ignore[import-not-found]

    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=u_segments, v_segments=v_segments, radius=radius)
    obj = _create_mesh_object(name, bm, collection, material=material)
    obj.location = center
    _set_smooth(obj)
    return obj


def _add_spur_gear(
    name: str,
    *,
    pitch_radius: float,
    teeth: int,
    thickness: float,
    tooth_height: float,
    bore_radius: float,
    location: tuple[float, float, float],
    collection: Any,
    material: Any,
) -> Any:
    """Build a crisp procedural spur gear with bore and hub in bmesh."""
    import bmesh  # type: ignore[import-not-found]

    bm = bmesh.new()
    r_root = pitch_radius - 0.55 * tooth_height
    r_tip = pitch_radius + 0.45 * tooth_height
    half_h = thickness * 0.5
    steps = teeth * 4
    outer_bottom: list[Any] = []
    outer_top: list[Any] = []
    inner_bottom: list[Any] = []
    inner_top: list[Any] = []

    for i in range(steps):
        angle = (2.0 * math.pi * i) / steps
        phase = i % 4
        r = r_tip if phase in (1, 2) else r_root
        if phase == 1:
            angle -= 0.08 * (2.0 * math.pi / steps)
        elif phase == 2:
            angle += 0.08 * (2.0 * math.pi / steps)
        ca, sa = math.cos(angle), math.sin(angle)
        outer_bottom.append(bm.verts.new((r * ca, r * sa, -half_h)))
        outer_top.append(bm.verts.new((r * ca, r * sa, half_h)))
        inner_bottom.append(bm.verts.new((bore_radius * ca, bore_radius * sa, -half_h)))
        inner_top.append(bm.verts.new((bore_radius * ca, bore_radius * sa, half_h)))

    for i in range(steps):
        nxt = (i + 1) % steps
        bm.faces.new((outer_bottom[i], outer_bottom[nxt], outer_top[nxt], outer_top[i]))
        bm.faces.new((inner_top[i], inner_top[nxt], inner_bottom[nxt], inner_bottom[i]))
        bm.faces.new((inner_top[i], outer_top[i], outer_top[nxt], inner_top[nxt]))
        bm.faces.new((outer_bottom[i], inner_bottom[i], inner_bottom[nxt], outer_bottom[nxt]))

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    obj = _create_mesh_object(name, bm, collection, material=material)
    obj.location = location
    return obj


def _add_dial_ticks(
    name: str,
    *,
    radius: float,
    z_base: float,
    center_xy: tuple[float, float],
    count: int,
    collection: Any,
    material: Any,
) -> Any:
    """Create radial brass compass ticks around the orrery base."""
    import bmesh  # type: ignore[import-not-found]
    from mathutils import Matrix  # type: ignore[import-not-found]

    bm = bmesh.new()
    cx, cy = center_xy
    for i in range(count):
        ang = (2.0 * math.pi * i) / count
        is_major = i % 6 == 0
        length = 0.022 if is_major else 0.013
        width = 0.004 if is_major else 0.0022
        height = 0.004
        r_mid = radius - length * 0.5 - 0.006
        part = bmesh.ops.create_cube(bm, size=1.0)
        verts = part["verts"]
        bmesh.ops.scale(bm, vec=(length, width, height), verts=verts)
        rot = Matrix.Rotation(ang, 4, "Z")
        trans = Matrix.Translation(
            (cx + r_mid * math.cos(ang), cy + r_mid * math.sin(ang), z_base + height * 0.5)
        )
        bmesh.ops.transform(bm, matrix=trans @ rot, verts=verts)

    obj = _create_mesh_object(name, bm, collection, material=material)
    return obj


def _add_studio_backdrop(collection: Any, material: Any) -> Any:
    """Build a seamless curved cyclorama backdrop behind +Y."""
    import bmesh  # type: ignore[import-not-found]

    bm = bmesh.new()
    width = 6.0
    xs = (-width * 0.5, width * 0.5)
    profile: list[tuple[float, float]] = [
        (1.4, 0.0),
        (2.0, 0.04),
        (2.5, 0.22),
        (2.9, 0.60),
        (3.15, 1.15),
        (3.25, 2.20),
        (3.25, 3.60),
    ]
    rows: list[tuple[Any, Any]] = []
    for y, z in profile:
        v0 = bm.verts.new((xs[0], y, z))
        v1 = bm.verts.new((xs[1], y, z))
        rows.append((v0, v1))
    for i in range(len(rows) - 1):
        bm.faces.new((rows[i][0], rows[i][1], rows[i + 1][1], rows[i + 1][0]))

    bmesh.ops.solidify(bm, geom=list(bm.faces), thickness=0.03)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    obj = _create_mesh_object("StudioBackdrop", bm, collection, material=material)
    _set_smooth(obj)
    return obj


def _create_sun_material() -> Any:
    """Build a procedural glowing solar shader using node.type lookups only."""
    bpy = safe_bpy.require_bpy()
    mat = bpy.data.materials.get("SunPlasma") or bpy.data.materials.new("SunPlasma")
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    tex_coord = nt.nodes.new("ShaderNodeTexCoord")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    ramp = nt.nodes.new("ShaderNodeValToRGB")

    noise.inputs["Scale"].default_value = 6.5
    noise.inputs["Detail"].default_value = 5.0
    ramp.color_ramp.elements[0].position = 0.25
    ramp.color_ramp.elements[0].color = (0.95, 0.28, 0.04, 1.0)
    ramp.color_ramp.elements[1].position = 0.78
    ramp.color_ramp.elements[1].color = (1.0, 0.88, 0.35, 1.0)

    bsdf.inputs["Base Color"].default_value = (1.0, 0.65, 0.15, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.25
    if "Emission Strength" in bsdf.inputs:
        bsdf.inputs["Emission Strength"].default_value = 7.5
    mat.diffuse_color = (1.0, 0.65, 0.15, 1.0)

    nt.links.new(tex_coord.outputs["Object"], noise.inputs["Vector"])
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    if "Emission Color" in bsdf.inputs:
        nt.links.new(ramp.outputs["Color"], bsdf.inputs["Emission Color"])
    elif "Emission" in bsdf.inputs:
        nt.links.new(ramp.outputs["Color"], bsdf.inputs["Emission"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def _set_linear_interpolation(obj: Any) -> None:
    """Set linear keyframe interpolation across Blender 4.x and 5.x Action APIs."""
    anim = getattr(obj, "animation_data", None)
    action = getattr(anim, "action", None) if anim else None
    if action is None:
        return

    fcurves: list[Any] = []
    if hasattr(action, "fcurves"):
        fcurves.extend(action.fcurves)
    elif hasattr(action, "layers"):
        for layer in action.layers:
            for strip in getattr(layer, "strips", ()):
                if hasattr(strip, "channelbag") and getattr(anim, "action_slot", None) is not None:
                    bag = strip.channelbag(anim.action_slot)
                    if bag is not None and hasattr(bag, "fcurves"):
                        fcurves.extend(bag.fcurves)

    for fc in fcurves:
        for kp in getattr(fc, "keyframe_points", ()):
            kp.interpolation = "LINEAR"


def _keyframe_spin_z(
    obj: Any,
    turns: float,
    *,
    initial_angle: float = 0.0,
    frame_start: int = 1,
    frame_end: int = 61,
) -> None:
    obj.rotation_euler[2] = initial_angle
    obj.keyframe_insert(data_path="rotation_euler", index=2, frame=frame_start)
    obj.rotation_euler[2] = initial_angle + 2.0 * math.pi * turns
    obj.keyframe_insert(data_path="rotation_euler", index=2, frame=frame_end)
    _set_linear_interpolation(obj)


def _create_orbit_arm(
    name: str,
    *,
    pivot_xy: tuple[float, float],
    arm_z: float,
    arm_radius: float,
    planet_radius: float,
    planet_mat: Any,
    brass_mat: Any,
    collection: Any,
    parent_rot_turns: float,
    initial_angle: float = 0.0,
    ring_mat: Any = None,
    moon_mat: Any = None,
) -> dict[str, Any]:
    bpy = safe_bpy.require_bpy()
    px, py = pivot_xy
    pivot = bpy.data.objects.new(f"OrbitPivot_{name}", None)
    pivot.empty_display_type = "PLAIN_AXES"
    pivot.empty_display_size = 0.04
    pivot.location = (px, py, arm_z)
    collection.objects.link(pivot)

    # Collar around central spindle
    collar = _add_cylinder_mesh(
        f"Collar_{name}",
        radius_bottom=0.018,
        radius_top=0.018,
        height=0.014,
        center=(0.0, 0.0, 0.0),
        collection=collection,
        material=brass_mat,
        segments=24,
    )
    collar.parent = pivot

    # Horizontal brass arm extending from -0.055 to +arm_radius along local +X
    arm_total_len = arm_radius + 0.055
    arm = _add_cylinder_mesh(
        f"Arm_{name}",
        radius_bottom=0.004,
        radius_top=0.004,
        height=arm_total_len,
        center=((arm_radius - 0.055) * 0.5, 0.0, 0.0),
        collection=collection,
        material=brass_mat,
        segments=16,
    )
    arm.rotation_euler = (0.0, math.pi * 0.5, 0.0)
    arm.parent = pivot

    # Counterweight sphere on -X side
    cw = _add_uv_sphere(
        f"Counterweight_{name}",
        radius=0.012,
        center=(-0.055, 0.0, 0.0),
        collection=collection,
        material=brass_mat,
        u_segments=16,
        v_segments=12,
    )
    cw.parent = pivot

    # Short vertical stem at tip supporting planet
    stem_h = 0.032
    stem = _add_cylinder_mesh(
        f"Stem_{name}",
        radius_bottom=0.003,
        radius_top=0.003,
        height=stem_h,
        center=(arm_radius, 0.0, stem_h * 0.5),
        collection=collection,
        material=brass_mat,
        segments=14,
    )
    stem.parent = pivot

    planet = _add_uv_sphere(
        f"Planet_{name}",
        radius=planet_radius,
        center=(arm_radius, 0.0, stem_h + planet_radius),
        collection=collection,
        material=planet_mat,
    )
    planet.parent = pivot

    if ring_mat is not None:
        import bmesh  # type: ignore[import-not-found]
        from mathutils import Euler  # type: ignore[import-not-found]

        bm = bmesh.new()
        r_in = planet_radius * 1.35
        r_out = planet_radius * 2.05
        segs = 48
        v_in, v_out = [], []
        for i in range(segs):
            a = 2.0 * math.pi * i / segs
            v_in.append(bm.verts.new((r_in * math.cos(a), r_in * math.sin(a), 0.0)))
            v_out.append(bm.verts.new((r_out * math.cos(a), r_out * math.sin(a), 0.0)))
        for i in range(segs):
            n = (i + 1) % segs
            bm.faces.new((v_in[i], v_out[i], v_out[n], v_in[n]))
        bmesh.ops.solidify(bm, geom=list(bm.faces), thickness=0.002)
        ring = _create_mesh_object(f"Ring_{name}", bm, collection, material=ring_mat)
        ring.location = (arm_radius, 0.0, stem_h + planet_radius)
        ring.rotation_euler = Euler((0.35, 0.22, 0.0), "XYZ")
        _set_smooth(ring)
        ring.parent = pivot

    if moon_mat is not None:
        moon_arm = _add_cylinder_mesh(
            f"MoonArm_{name}",
            radius_bottom=0.002,
            radius_top=0.002,
            height=0.052,
            center=(arm_radius + 0.026, 0.0, stem_h + planet_radius),
            collection=collection,
            material=brass_mat,
            segments=12,
        )
        moon_arm.rotation_euler = (0.0, math.pi * 0.5, 0.0)
        moon_arm.parent = pivot
        moon = _add_uv_sphere(
            f"Moon_{name}",
            radius=planet_radius * 0.32,
            center=(arm_radius + 0.052, 0.0, stem_h + planet_radius),
            collection=collection,
            material=moon_mat,
            u_segments=18,
            v_segments=12,
        )
        moon.parent = pivot

    _keyframe_spin_z(pivot, parent_rot_turns, initial_angle=initial_angle)
    return {"pivot": pivot, "planet": planet}


def build(save_initial_checkpoint: bool = False) -> dict[str, object]:
    """Build the animated Brass Mechanical Orrery example scene and audit spatial health."""
    bpy = safe_bpy.require_bpy()
    checkpoint_path: str | None = None
    if save_initial_checkpoint:
        checkpoint_path = str(safe_bpy.save_checkpoint("before_brass_orrery"))

    safe_bpy.reset_scene(configure_metric=True)
    actual_engine = safe_bpy.set_render_engine("BLENDER_EEVEE_NEXT")

    scene = bpy.context.scene
    scene.frame_start = 1
    scene.frame_end = 60
    scene.frame_current = 1

    col_studio = safe_bpy.ensure_collection("Studio")
    col_plinth = safe_bpy.ensure_collection("Plinth")
    col_orrery = safe_bpy.ensure_collection("Orrery")
    col_props = safe_bpy.ensure_collection("Props")
    col_lights = safe_bpy.ensure_collection("Lighting")
    col_cams = safe_bpy.ensure_collection("Cameras")

    # Materials
    mat_floor = safe_bpy.ensure_principled_material(
        "StudioSlate", base_color=(0.08, 0.09, 0.11, 1.0), roughness=0.72
    )
    mat_backdrop = safe_bpy.ensure_principled_material(
        "StudioBackdrop", base_color=(0.14, 0.16, 0.20, 1.0), roughness=0.82
    )
    mat_walnut = safe_bpy.ensure_principled_material(
        "DarkWalnut", base_color=(0.14, 0.075, 0.04, 1.0), roughness=0.38
    )
    mat_brass = safe_bpy.ensure_principled_material(
        "BrushedBrass", base_color=(0.82, 0.62, 0.22, 1.0), roughness=0.24, metallic=0.95
    )
    mat_copper = safe_bpy.ensure_principled_material(
        "WarmCopper", base_color=(0.80, 0.36, 0.20, 1.0), roughness=0.28, metallic=0.92
    )
    mat_steel = safe_bpy.ensure_principled_material(
        "BluedSteel", base_color=(0.24, 0.30, 0.38, 1.0), roughness=0.26, metallic=0.90
    )
    mat_planet_inner = safe_bpy.ensure_principled_material(
        "PlanetCopper", base_color=(0.72, 0.26, 0.14, 1.0), roughness=0.45, metallic=0.15
    )
    mat_planet_mid = safe_bpy.ensure_principled_material(
        "PlanetTeal", base_color=(0.16, 0.56, 0.62, 1.0), roughness=0.36
    )
    mat_ring = safe_bpy.ensure_principled_material(
        "PlanetRing", base_color=(0.78, 0.68, 0.45, 1.0), roughness=0.42, metallic=0.4
    )
    mat_planet_outer = safe_bpy.ensure_principled_material(
        "PlanetCobalt", base_color=(0.12, 0.28, 0.72, 1.0), roughness=0.30
    )
    mat_moon = safe_bpy.ensure_principled_material(
        "MoonSilver", base_color=(0.75, 0.76, 0.78, 1.0), roughness=0.48, metallic=0.2
    )
    mat_sun = _create_sun_material()

    # 1. Studio floor & cyclorama
    _add_box_mesh("StudioFloor", (10.0, 10.0, 0.05), (0.0, 0.0, -0.025), col_studio, material=mat_floor)
    _add_studio_backdrop(col_studio, mat_backdrop)

    # 2. Architect's showcase table (top at z = 0.78m)
    table_w, table_d, table_thick = 1.40, 0.85, 0.05
    table_top_z = 0.78
    table_top = _add_box_mesh(
        "TableTop",
        (table_w, table_d, table_thick),
        (0.0, 0.0, table_top_z - table_thick * 0.5),
        col_plinth,
        material=mat_walnut,
        bevel=0.006,
    )

    leg_h = table_top_z - table_thick - 0.035  # 0.695m wood leg above 0.035m ferrule
    leg_positions = {
        "FL": (-0.58, -0.32),
        "FR": (0.58, -0.32),
        "BL": (-0.58, 0.32),
        "BR": (0.58, 0.32),
    }
    ground_names: list[str] = []
    for tag, (lx, ly) in leg_positions.items():
        ferrule = _add_cylinder_mesh(
            f"Ferrule_{tag}",
            radius_bottom=0.020,
            radius_top=0.024,
            height=0.035,
            center=(lx, ly, 0.0175),
            collection=col_plinth,
            material=mat_brass,
            segments=24,
        )
        _add_cylinder_mesh(
            f"Leg_{tag}",
            radius_bottom=0.024,
            radius_top=0.034,
            height=leg_h,
            center=(lx, ly, 0.035 + leg_h * 0.5),
            collection=col_plinth,
            material=mat_walnut,
            segments=24,
        )
        ground_names.append(ferrule.name)

    # 3. Brass Mechanical Orrery on TableTop at (-0.18, 0.0)
    ox, oy = -0.18, 0.0
    orrery_base = _add_cylinder_mesh(
        "OrreryBase",
        radius_bottom=0.22,
        radius_top=0.19,
        height=0.04,
        center=(ox, oy, table_top_z + 0.02),
        collection=col_orrery,
        material=mat_brass,
        segments=48,
        bevel=0.004,
    )
    _add_dial_ticks(
        "OrreryDialTicks",
        radius=0.185,
        z_base=table_top_z + 0.04,
        center_xy=(ox, oy),
        count=24,
        collection=col_orrery,
        material=mat_copper,
    )

    spindle_h = 0.27
    _add_cylinder_mesh(
        "OrrerySpindle",
        radius_bottom=0.012,
        radius_top=0.010,
        height=spindle_h,
        center=(ox, oy, table_top_z + 0.04 + spindle_h * 0.5),
        collection=col_orrery,
        material=mat_brass,
        segments=24,
    )

    # Three toothed spur gears
    gear_z_low = table_top_z + 0.056
    gear_main = _add_spur_gear(
        "Gear_Main",
        pitch_radius=0.10,
        teeth=20,
        thickness=0.014,
        tooth_height=0.012,
        bore_radius=0.014,
        location=(ox, oy, gear_z_low),
        collection=col_orrery,
        material=mat_brass,
    )
    gear_idler = _add_spur_gear(
        "Gear_Idler",
        pitch_radius=0.05,
        teeth=10,
        thickness=0.014,
        tooth_height=0.012,
        bore_radius=0.010,
        location=(ox + 0.15, oy, gear_z_low),
        collection=col_orrery,
        material=mat_copper,
    )
    _add_cylinder_mesh(
        "IdlerPin",
        radius_bottom=0.008,
        radius_top=0.008,
        height=0.028,
        center=(ox + 0.15, oy, table_top_z + 0.04 + 0.014),
        collection=col_orrery,
        material=mat_steel,
        segments=20,
    )
    gear_upper = _add_spur_gear(
        "Gear_Upper",
        pitch_radius=0.07,
        teeth=14,
        thickness=0.012,
        tooth_height=0.010,
        bore_radius=0.013,
        location=(ox, oy, gear_z_low + 0.026),
        collection=col_orrery,
        material=mat_steel,
    )
    _keyframe_spin_z(gear_main, 1.0)
    _keyframe_spin_z(gear_idler, -2.0)
    _keyframe_spin_z(gear_upper, -1.0)

    # Central SunOrb
    _add_uv_sphere(
        "SunOrb",
        radius=0.052,
        center=(ox, oy, table_top_z + 0.04 + spindle_h + 0.048),
        collection=col_orrery,
        material=mat_sun,
        u_segments=36,
        v_segments=24,
    )

    # Three orbital arms spread cleanly in azimuth
    _create_orbit_arm(
        "Inner",
        pivot_xy=(ox, oy),
        arm_z=table_top_z + 0.125,
        arm_radius=0.135,
        planet_radius=0.022,
        planet_mat=mat_planet_inner,
        brass_mat=mat_brass,
        collection=col_orrery,
        parent_rot_turns=2.0,
        initial_angle=0.35,
    )
    _create_orbit_arm(
        "Mid",
        pivot_xy=(ox, oy),
        arm_z=table_top_z + 0.175,
        arm_radius=0.215,
        planet_radius=0.032,
        planet_mat=mat_planet_mid,
        brass_mat=mat_brass,
        collection=col_orrery,
        parent_rot_turns=-1.0,
        initial_angle=2.45,
        ring_mat=mat_ring,
    )
    _create_orbit_arm(
        "Outer",
        pivot_xy=(ox, oy),
        arm_z=table_top_z + 0.230,
        arm_radius=0.295,
        planet_radius=0.027,
        planet_mat=mat_planet_outer,
        brass_mat=mat_brass,
        collection=col_orrery,
        parent_rot_turns=1.0,
        initial_angle=4.35,
        moon_mat=mat_moon,
    )

    # 4. Articulated Brass Desk Lamp at back-right (0.48, 0.22)
    lx, ly = 0.48, 0.22
    lamp_base = _add_cylinder_mesh(
        "LampBase",
        radius_bottom=0.095,
        radius_top=0.085,
        height=0.025,
        center=(lx, ly, table_top_z + 0.0125),
        collection=col_props,
        material=mat_brass,
        segments=36,
        bevel=0.003,
    )
    stem_top_z = table_top_z + 0.025 + 0.34
    _add_cylinder_mesh(
        "LampStemLower",
        radius_bottom=0.010,
        radius_top=0.009,
        height=0.34,
        center=(lx, ly, table_top_z + 0.025 + 0.17),
        collection=col_props,
        material=mat_brass,
        segments=20,
    )
    _add_uv_sphere(
        "LampJoint",
        radius=0.014,
        center=(lx, ly, stem_top_z),
        collection=col_props,
        material=mat_copper,
        u_segments=20,
        v_segments=14,
    )
    arm_end = (lx - 0.19, ly - 0.08, stem_top_z + 0.09)
    arm_mid = (0.5 * (lx + arm_end[0]), 0.5 * (ly + arm_end[1]), 0.5 * (stem_top_z + arm_end[2]))
    arm_len = math.dist((lx, ly, stem_top_z), arm_end)
    lamp_arm = _add_cylinder_mesh(
        "LampArmUpper",
        radius_bottom=0.008,
        radius_top=0.008,
        height=arm_len,
        center=arm_mid,
        collection=col_props,
        material=mat_brass,
        segments=20,
    )
    # Aim the Z-axis cylinder from stem top toward arm_end
    from mathutils import Vector  # type: ignore[import-not-found]

    arm_vec = Vector(arm_end) - Vector((lx, ly, stem_top_z))
    lamp_arm.rotation_euler = arm_vec.to_track_quat("Z", "Y").to_euler()

    shade_center = (arm_end[0] - 0.03, arm_end[1] - 0.01, arm_end[2] - 0.04)
    lamp_shade = _add_cylinder_mesh(
        "LampShade",
        radius_bottom=0.085,
        radius_top=0.026,
        height=0.13,
        center=shade_center,
        collection=col_props,
        material=mat_copper,
        segments=32,
    )
    shade_dir = Vector(shade_center) - Vector((ox, oy, table_top_z + 0.15))
    lamp_shade.rotation_euler = shade_dir.to_track_quat("Z", "Y").to_euler()

    # 5. Studio 3-point lighting + lamp spot
    def add_area_light(
        name: str,
        loc: tuple[float, float, float],
        target: tuple[float, float, float],
        energy: float,
        size: float,
        color: tuple[float, float, float],
    ) -> Any:
        ldata = bpy.data.lights.new(name=name, type="AREA")
        ldata.energy = energy
        ldata.size = size
        ldata.color = color
        lobj = bpy.data.objects.new(name, ldata)
        lobj.location = loc
        col_lights.objects.link(lobj)
        bkit_inspect.point_camera_at(lobj, target)
        return lobj

    add_area_light(
        "KeyLight", (1.6, -1.8, 2.5), (-0.05, 0.0, 0.95), energy=220.0, size=1.2, color=(1.0, 0.96, 0.90)
    )
    add_area_light(
        "FillLight", (-1.9, -1.2, 1.8), (0.0, 0.0, 0.92), energy=85.0, size=1.8, color=(0.82, 0.90, 1.0)
    )
    add_area_light(
        "RimLight", (-0.4, 2.2, 2.3), (-0.1, 0.0, 0.95), energy=150.0, size=1.0, color=(1.0, 0.94, 0.85)
    )

    spot_data = bpy.data.lights.new(name="LampSpot", type="SPOT")
    spot_data.energy = 65.0
    spot_data.spot_size = math.radians(58.0)
    spot_data.spot_blend = 0.45
    spot_data.color = (1.0, 0.86, 0.65)
    spot_obj = bpy.data.objects.new("LampSpot", spot_data)
    spot_obj.location = (lx - 0.21, ly - 0.09, table_top_z + 0.39)
    col_lights.objects.link(spot_obj)
    bkit_inspect.point_camera_at(spot_obj, (ox, oy, table_top_z + 0.14))

    # 6. Hero Camera
    cam_data = bpy.data.cameras.new(name="MainCamera")
    cam_data.lens = 48.0
    cam_obj = bpy.data.objects.new("MainCamera", cam_data)
    col_cams.objects.link(cam_obj)
    bkit_inspect.point_camera_at(cam_obj, (0.04, 0.0, 0.96), location=(1.15, -1.65, 1.48))
    scene.camera = cam_obj

    # 7. Spatial audit on structural floor/table/main props
    structural_names = [
        *ground_names,
        "TableTop",
        "OrreryBase",
        "LampBase",
    ]
    audit = spatial.audit_scene(
        object_names=structural_names,
        ground_names=ground_names,
        floor_z=0.0,
        ignore_overlap_pairs=[
            ("TableTop", "OrreryBase"),
            ("TableTop", "LampBase"),
        ],
    )
    summary = bkit_inspect.scene_summary(include_bounds=False)

    return {
        "blender_version": list(safe_bpy.get_blender_version()),
        "render_engine": actual_engine,
        "checkpoint": checkpoint_path,
        "structural_audit": audit,
        "scene_summary": {
            "object_count": summary["object_count"],
            "lights": summary["lights"],
            "active_camera": summary["active_camera"],
            "collections": summary["collections"],
        },
        "orrery_base": orrery_base.name,
        "table_top": table_top.name,
        "lamp_base": lamp_base.name,
    }


def integrate_imported_prop(
    new_object_names: Iterable[str],
    *,
    target_size: float = 0.26,
    place_xy: tuple[float, float] = (0.36, -0.14),
) -> dict[str, object]:
    """Normalize scale, parent if multi-part, seat cleanly on TableTop, and audit."""
    bpy = safe_bpy.require_bpy()
    col_props = safe_bpy.ensure_collection("Props")
    table_top = bpy.data.objects["TableTop"]

    objs = [bpy.data.objects[name] for name in new_object_names if name in bpy.data.objects]
    if not objs:
        raise LookupError("No newly imported objects found to integrate")

    roots = [o for o in objs if o.parent is None or o.parent not in objs]
    if len(roots) == 1:
        root = roots[0]
    else:
        root = bpy.data.objects.new("ImportedPropRoot", None)
        root.empty_display_type = "PLAIN_AXES"
        root.empty_display_size = 0.05
        col_props.objects.link(root)
        for o in roots:
            o.parent = root

    for o in [root, *objs]:
        _link_only_to(o, col_props)

    scale_factor = spatial.normalize_size(root, target_size=target_size, axis="max", hierarchy=True)
    spatial.stack_object(root, table_top, gap=0.0, align_xy=False, hierarchy=True)

    box = spatial.world_aabb_hierarchy(root)
    dx = float(place_xy[0]) - box.center[0]
    dy = float(place_xy[1]) - box.center[1]
    root.matrix_world.translation.x += dx
    root.matrix_world.translation.y += dy
    bpy.context.view_layer.update()

    final_box = spatial.world_aabb_hierarchy(root)
    audit = spatial.audit_scene(
        object_names=["OrreryBase", "LampBase", *[o.name for o in objs if o.type == "MESH"]],
        floor_z=0.78,
    )
    return {
        "root": root.name,
        "scale_factor": round(scale_factor, 5),
        "world_aabb": final_box.to_dict(),
        "audit": audit,
    }


def tune_world_hdri(strength: float = 0.55, rotation_z_deg: float = 35.0) -> dict[str, object]:
    """Locate world shader nodes by type and tune HDRI strength/rotation safely."""
    bpy = safe_bpy.require_bpy()
    world = bpy.context.scene.world
    if world is None or not getattr(world, "use_nodes", False) or world.node_tree is None:
        return {"updated": False, "reason": "No active world node tree"}

    bg = safe_bpy.find_shader_node(world, "BACKGROUND")
    if "Strength" in bg.inputs:
        bg.inputs["Strength"].default_value = float(strength)

    rotated = False
    for node in world.node_tree.nodes:
        if node.type == "MAPPING" and "Rotation" in node.inputs:
            node.inputs["Rotation"].default_value[2] = math.radians(rotation_z_deg)
            rotated = True
            break

    return {"updated": True, "strength": strength, "mapping_rotated": rotated}


if __name__ == "__main__":
    print(build(save_initial_checkpoint=False))
