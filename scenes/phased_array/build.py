"""Flagship 2: 3D Phased Array Electromagnetic Beamforming on an RF optical bench."""

from __future__ import annotations

import math
from typing import Any

from bkit import anim, fields, materials, mesh, safe_bpy, spatial, studio
from bkit.registry import SceneSpec

SCENE_SPEC = SceneSpec(
    name="phased_array",
    module="scenes.phased_array.build",
    title="3D Phased Array Electromagnetic Beamforming (8x8)",
    tier="flagship",
    summary=(
        "8x8 immersion-gold microstrip patch antenna array on a dark optical breadboard with "
        "exact NumPy array-factor 3D radiation lobe (standalone Shape Keys), propagating EM wavefronts, "
        "and 64-channel live phase-shifter telemetry."
    ),
    default_resolution=(2048, 1152),
    default_samples=160,
    frame_start=1,
    frame_end=120,
    fps=24,
    hero_frames=(22,),
    multiview_frame=22,
)


def _add_polar_calibration_arcs(
    collection: Any,
    *,
    origin_z: float,
    radius: float,
    material_arc: Any,
    material_ring: Any,
) -> list[Any]:
    """Build sleek translucent polar elevation arcs and ground azimuth compass rings."""
    bpy = safe_bpy.require_bpy()
    objs: list[Any] = []

    def _make_arc_curve(name: str, pts: list[tuple[float, float, float]], mat: Any, bevel: float) -> Any:
        cdata = bpy.data.curves.new(name=name, type="CURVE")
        cdata.dimensions = "3D"
        cdata.bevel_depth = bevel
        cdata.bevel_resolution = 2
        sp = cdata.splines.new("POLY")
        sp.points.add(len(pts) - 1)
        for i, (x, y, z) in enumerate(pts):
            sp.points[i].co = (x, y, z, 1.0)
        obj = bpy.data.objects.new(name, cdata)
        obj.data.materials.append(mat)
        collection.objects.link(obj)
        return obj

    # Base azimuth ring around the RF array
    ring_pts: list[tuple[float, float, float]] = []
    segs = 72
    for i in range(segs + 1):
        a = 2.0 * math.pi * i / segs
        ring_pts.append((radius * math.cos(a), radius * math.sin(a), origin_z))
    objs.append(_make_arc_curve("PolarAzimuthRing", ring_pts, material_ring, bevel=0.0009))

    # Elevation meridian arcs in XZ and YZ planes spanning -75..+75 deg from zenith
    for tag, phi in (("XZ", 0.0), ("YZ", math.pi * 0.5)):
        arc_pts: list[tuple[float, float, float]] = []
        for i in range(49):
            th = math.radians(-78.0 + 156.0 * i / 48.0)
            arc_pts.append(
                (
                    radius * math.sin(th) * math.cos(phi),
                    radius * math.sin(th) * math.sin(phi),
                    origin_z + radius * math.cos(th),
                )
            )
        objs.append(_make_arc_curve(f"PolarMeridian_{tag}", arc_pts, material_arc, bevel=0.00065))

    # Concentric elevation latitude rings at theta = 30 deg and 60 deg
    for deg in (30.0, 60.0):
        th = math.radians(deg)
        r_lat = radius * math.sin(th)
        z_lat = origin_z + radius * math.cos(th)
        lat_pts: list[tuple[float, float, float]] = []
        for i in range(segs + 1):
            a = 2.0 * math.pi * i / segs
            lat_pts.append((r_lat * math.cos(a), r_lat * math.sin(a), z_lat))
        objs.append(_make_arc_curve(f"PolarLat_{int(deg)}", lat_pts, material_arc, bevel=0.00055))

    return objs


def _build_rf_array_hardware(
    collection: Any,
    *,
    nx: int,
    ny: int,
    pitch: float,
    mat_chassis: Any,
    mat_pcb: Any,
    mat_gold: Any,
    mat_steel: Any,
    mat_oxide: Any,
) -> dict[str, Any]:
    """Build the CNC RF chassis, Rogers substrate, 8x8 gold patch array, feed traces, and SMA ports."""
    import bmesh  # type: ignore[import-not-found]
    from mathutils import Matrix  # type: ignore[import-not-found]

    chassis_w = 0.255
    chassis_h = 0.022
    chassis = mesh.add_beveled_box(
        "RFChassisBase",
        (chassis_w, chassis_w, chassis_h),
        collection,
        location=(0.0, 0.0, chassis_h * 0.5),
        material=mat_chassis,
        bevel=0.0025,
    )

    # Top anodized aluminum RF bezel frame surrounding the PCB
    bezel_h = 0.006
    bezel_z = chassis_h + bezel_h * 0.5
    frame_w = 0.236
    bar_t = 0.011
    for tag, size, loc in (
        ("N", (frame_w, bar_t, bezel_h), (0.0, frame_w * 0.5 - bar_t * 0.5, bezel_z)),
        ("S", (frame_w, bar_t, bezel_h), (0.0, -(frame_w * 0.5 - bar_t * 0.5), bezel_z)),
        ("E", (bar_t, frame_w - 2 * bar_t, bezel_h), (frame_w * 0.5 - bar_t * 0.5, 0.0, bezel_z)),
        ("W", (bar_t, frame_w - 2 * bar_t, bezel_h), (-(frame_w * 0.5 - bar_t * 0.5), 0.0, bezel_z)),
    ):
        mesh.add_beveled_box(
            f"RFBezel_{tag}",
            size,
            collection,
            location=loc,
            material=mat_oxide,
            bevel=0.001,
        )

    # 4 corner M4 hold-down socket bolts securing chassis to breadboard
    for tag, (bx, by) in (
        ("FL", (-0.112, -0.112)),
        ("FR", (0.112, -0.112)),
        ("BL", (-0.112, 0.112)),
        ("BR", (0.112, 0.112)),
    ):
        mesh.add_hex_socket_bolt(
            f"ChassisBolt_{tag}",
            shaft_radius=0.0025,
            shaft_length=0.010,
            head_radius=0.0046,
            head_height=0.0042,
            collection=collection,
            location=(bx, by, chassis_h + bezel_h),
            material=mat_steel,
        )

    # High-frequency Rogers PCB substrate seated cleanly inside bezel
    pcb_w = 0.212
    pcb_h = 0.004
    pcb_top_z = chassis_h + pcb_h
    pcb = mesh.add_beveled_box(
        "RogersPCBSubstrate",
        (pcb_w, pcb_w, pcb_h),
        collection,
        location=(0.0, 0.0, chassis_h + pcb_h * 0.5),
        material=mat_pcb,
        bevel=0.0005,
    )

    # 8x8 Immersion-gold microstrip patch elements + quarter-wave feed stubs merged into one crisp mesh
    bm_gold = bmesh.new()
    patch_w = pitch * 0.56
    patch_h = 0.0008
    for ix in range(nx):
        for iy in range(ny):
            px = (ix - 0.5 * (nx - 1)) * pitch
            py = (iy - 0.5 * (ny - 1)) * pitch

            # Main radiating patch
            p = bmesh.ops.create_cube(bm_gold, size=1.0)
            bmesh.ops.scale(bm_gold, vec=(patch_w, patch_w, patch_h), verts=p["verts"])
            bmesh.ops.transform(
                bm_gold,
                matrix=Matrix.Translation((px, py, pcb_top_z + patch_h * 0.5)),
                verts=p["verts"],
            )

            # Microstrip inset feed trace running toward -Y
            tr = bmesh.ops.create_cube(bm_gold, size=1.0)
            bmesh.ops.scale(bm_gold, vec=(0.0018, pitch * 0.24, patch_h * 0.8), verts=tr["verts"])
            bmesh.ops.transform(
                bm_gold,
                matrix=Matrix.Translation((px, py - patch_w * 0.5 - pitch * 0.10, pcb_top_z + patch_h * 0.4)),
                verts=tr["verts"],
            )

    # Perimeter immersion-gold ground via fence around PCB border
    via_r = 0.0012
    via_edge = pcb_w * 0.47
    for k in range(16):
        pos = -via_edge + (2.0 * via_edge * k / 15.0)
        for vx, vy in ((pos, -via_edge), (pos, via_edge), (-via_edge, pos), (via_edge, pos)):
            v = bmesh.ops.create_cone(
                bm_gold,
                cap_ends=True,
                cap_tris=False,
                segments=10,
                radius1=via_r,
                radius2=via_r,
                depth=0.0006,
            )
            bmesh.ops.transform(
                bm_gold,
                matrix=Matrix.Translation((vx, vy, pcb_top_z + 0.0003)),
                verts=v["verts"],
            )

    patches_obj = mesh.create_mesh_object(
        "PatchArray8x8_Gold",
        bm_gold,
        collection,
        material=mat_gold,
        smooth=False,
    )

    # Gold SMA coaxial connectors along the front (-Y) and right (+X) chassis faces
    sma_objs: list[Any] = []
    for k in range(4):
        offset = (k - 1.5) * 0.044
        # Front edge SMA (-Y)
        sma_f = mesh.add_cylinder(
            f"SMAConnector_Front_{k}",
            radius_bottom=0.0046,
            radius_top=0.0042,
            height=0.015,
            collection=collection,
            location=(offset, -(chassis_w * 0.5 + 0.007), chassis_h * 0.52),
            rotation=(math.pi * 0.5, 0.0, 0.0),
            material=mat_gold,
            segments=6,  # Crisp hex SMA barrel
            bevel=0.0005,
        )
        sma_objs.append(sma_f)
        # Right edge SMA (+X)
        sma_r = mesh.add_cylinder(
            f"SMAConnector_Right_{k}",
            radius_bottom=0.0046,
            radius_top=0.0042,
            height=0.015,
            collection=collection,
            location=(chassis_w * 0.5 + 0.007, offset, chassis_h * 0.52),
            rotation=(0.0, math.pi * 0.5, 0.0),
            material=mat_gold,
            segments=6,
            bevel=0.0005,
        )
        sma_objs.append(sma_r)

    return {
        "chassis": chassis,
        "pcb": pcb,
        "patches": patches_obj,
        "sma": sma_objs,
        "pcb_top_z": pcb_top_z,
    }


def build(save_initial_checkpoint: bool = False) -> dict[str, object]:
    """Build the 3D Phased Array Electromagnetic Beamforming scene and return spatial audit."""
    bpy = safe_bpy.require_bpy()
    if save_initial_checkpoint:
        safe_bpy.save_checkpoint("before_phased_array")

    safe_bpy.reset_scene(configure_metric=True)
    cycles_cfg = safe_bpy.configure_cycles_optix(
        samples=SCENE_SPEC.default_samples,
        resolution=SCENE_SPEC.default_resolution,
        use_denoising=True,
    )

    scene = bpy.context.scene
    scene.frame_start = SCENE_SPEC.frame_start
    scene.frame_end = SCENE_SPEC.frame_end
    scene.frame_current = SCENE_SPEC.hero_frames[0]
    scene.render.fps = SCENE_SPEC.fps

    col_studio = safe_bpy.ensure_collection("Studio")
    col_hw = safe_bpy.ensure_collection("RF_Hardware")
    col_field = safe_bpy.ensure_collection("EM_Field")
    col_callouts = safe_bpy.ensure_collection("Callouts")

    # RF optical breadboard studio & wide 3/4 hero camera framing dome, wavefronts & hardware
    st = studio.build_rf_lab_studio(
        col_studio,
        breadboard_size=(0.74, 0.58, 0.024),
        hole_pitch=0.04,
        camera_location=(0.56, -1.08, 0.52),
        camera_target=(0.0, 0.0, 0.215),
        lens=46.0,
        dof_fstop=6.3,
    )
    camera = st["camera"]

    # Materials
    mat_chassis = materials.brushed_titanium("RFChassisTitanium")
    mat_oxide = materials.dark_oxide_steel("RFBezelOxide")
    mat_pcb = materials.rogers_pcb_substrate("Rogers4350B")
    mat_gold = materials.immersion_gold_copper("PatchImmersionGold")
    mat_steel = materials.hardened_steel("FastenerSteel")

    spec = fields.PhasedArraySpec(
        nx=8,
        ny=8,
        spacing_lambda=0.5,
        taper="uniform",
        r_min=0.030,
        r_max=0.365,
        db_floor=-30.0,
    )

    # 1. CNC RF Hardware & 8x8 Immersion-Gold Patch Array
    pitch_m = 0.022
    hw = _build_rf_array_hardware(
        col_hw,
        nx=spec.nx,
        ny=spec.ny,
        pitch=pitch_m,
        mat_chassis=mat_chassis,
        mat_pcb=mat_pcb,
        mat_gold=mat_gold,
        mat_steel=mat_steel,
        mat_oxide=mat_oxide,
    )
    pcb_top_z = float(hw["pcb_top_z"])
    field_origin_z = pcb_top_z + 0.008

    # 2. 64-Channel Live Phase-Shifter Telemetry Pillars (offset neatly beside each gold patch)
    phase_bars = fields.build_phase_pillars(
        "PhaseBar",
        spec,
        col_hw,
        origin=(0.0062, 0.0062, pcb_top_z + 0.0005),
        pitch_m=pitch_m,
        frame_start=SCENE_SPEC.frame_start,
        frame_end=SCENE_SPEC.frame_end,
        step=3,
        max_theta_deg=36.0,
    )

    # 3. Standalone-Playable 3D Radiation Pattern Lobe (61 baked Shape Keys + radial plasma shader)
    mat_plasma = materials.plasma_field_shader(
        "EMPlasmaLobe",
        r_min=spec.r_min,
        r_max=spec.r_max,
        emission_strength=2.5,
    )
    lobe_obj = fields.build_radiation_lobe_shapekeys(
        "RadiationLobe_3D",
        spec,
        col_field,
        n_theta=52,
        n_phi=96,
        frame_start=SCENE_SPEC.frame_start,
        frame_end=SCENE_SPEC.frame_end,
        step=2,
        max_theta_deg=36.0,
        location=(0.0, 0.0, field_origin_z),
        material=mat_plasma,
    )

    # 4. Propagating Spatial EM Wavefront Shells & Target Reticle
    wave_rig = fields.build_wavefront_rig(
        "EMWavefront",
        spec,
        col_field,
        origin=(0.0, 0.0, field_origin_z),
        frame_start=SCENE_SPEC.frame_start,
        frame_end=SCENE_SPEC.frame_end,
        max_theta_deg=36.0,
        shell_count=5,
    )

    # 5. Translucent Polar Coordinate Calibration Arcs
    mat_arc = materials.callout_emissive_material(
        "PolarArcCyan", (0.14, 0.65, 0.90, 1.0), emission_strength=1.5
    )
    mat_ring = materials.callout_emissive_material(
        "PolarRingCyan", (0.22, 0.80, 1.0, 1.0), emission_strength=2.2
    )
    arcs = _add_polar_calibration_arcs(
        col_field,
        origin_z=field_origin_z,
        radius=spec.r_max * 0.96,
        material_arc=mat_arc,
        material_ring=mat_ring,
    )

    # 6. 3D RF Engineering Callouts (clean non-crossing layout well inside 16:9 safe margins)
    callouts = anim.CalloutRig()
    callouts.add(
        "ArrayHW",
        anchor=(-0.105, -0.095, pcb_top_z + 0.005),
        label_pos=(-0.21, -0.14, 0.115),
        title="8x8 PATCH ARRAY",
        specs=("d = 0.5 lambda  Rogers PCB", "64x Immersion-Gold Elements"),
        accent_color=(0.98, 0.76, 0.24, 1.0),
        scale=0.88,
    )
    callouts.add(
        "MainLobe",
        anchor=(0.15, 0.06, field_origin_z + 0.29),
        label_pos=(0.24, 0.10, field_origin_z + 0.34),
        title="3D RADIATION LOBE",
        specs=("|AF(theta,phi)|^2  Uniform", "Scan +/-36 deg  120f Loop"),
        accent_color=(0.16, 0.88, 1.0, 1.0),
        scale=0.88,
    )
    callouts.add(
        "Wavefront",
        anchor=(-0.14, 0.02, field_origin_z + 0.27),
        label_pos=(-0.25, -0.02, field_origin_z + 0.34),
        title="BEAM STEERING",
        specs=("3D Lissajous Scan Pattern", "Standalone Shape Keys"),
        accent_color=(0.98, 0.28, 0.58, 1.0),
        scale=0.88,
    )
    callouts.add(
        "SMAPorts",
        anchor=(0.132, -0.045, 0.012),
        label_pos=(0.24, -0.04, 0.095),
        title="64-CH PHASE MATRIX",
        specs=("Live Element Phase beta(m,n)", "Gold SMA Coaxial RF Ports"),
        accent_color=(0.30, 0.92, 0.78, 1.0),
        scale=0.86,
    )
    callout_roots = callouts.build(col_callouts, camera, schedule=None)

    # Spatial health audit on RF chassis & substrate resting on Z = 0 breadboard
    scene.frame_set(SCENE_SPEC.hero_frames[0])
    audit = spatial.audit_scene(
        object_names=["RFChassisBase", "RogersPCBSubstrate"],
        ground_names=["RFChassisBase"],
        floor_z=0.0,
        ignore_overlap_pairs=[("RFChassisBase", "RogersPCBSubstrate")],
    )

    return {
        "ok": bool(audit["ok"]),
        "scene": SCENE_SPEC.name,
        "cycles": cycles_cfg,
        "array": {"nx": spec.nx, "ny": spec.ny, "spacing_lambda": spec.spacing_lambda, "taper": spec.taper},
        "shape_keys": len(lobe_obj.data.shape_keys.key_blocks),
        "phase_bars": len(phase_bars),
        "wavefront_shells": len(wave_rig["shells"]),
        "polar_arcs": len(arcs),
        "callouts": len(callout_roots),
        "audit": audit,
    }


if __name__ == "__main__":
    print(build(save_initial_checkpoint=False))
