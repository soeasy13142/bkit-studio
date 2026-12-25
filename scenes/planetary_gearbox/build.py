"""Flagship 1: Precision Two-Stage Planetary Gearbox with exact involute meshing & staged explosion."""

from __future__ import annotations

import math
from typing import Any

from bkit import anim, materials, mech, mesh, safe_bpy, spatial, studio
from bkit.registry import SceneSpec

SCENE_SPEC = SceneSpec(
    name="planetary_gearbox",
    module="scenes.planetary_gearbox.build",
    title="Precision Two-Stage Planetary Gearbox (16:1)",
    tier="flagship",
    summary=(
        "Stepped two-stage 16:1 planetary reducer with exact zero-undercut involute gears, "
        "120-deg optical acrylic cutaway housing, ball bearings, and 120f exploded-view + 3D callouts."
    ),
    default_resolution=(2048, 1152),
    default_samples=160,
    frame_start=1,
    frame_end=120,
    fps=24,
    hero_frames=(18, 76),
    multiview_frame=18,
)

AXIS_Z = 0.175
CUTAWAY_START_DEG = 165.0
CUTAWAY_END_DEG = 285.0

Z_S1 = -0.048
Z_S2 = 0.032
Z_IN_FLANGE = -0.094
Z_OUT_FLANGE = 0.084

EXPLODE_OFFSETS: dict[str, float] = {
    "in_bolts": -0.255,
    "in_cap": -0.180,
    "s1_sun": -0.140,
    "s1_carrier": -0.068,
    "s2_sun": -0.008,
    "s2_carrier": 0.082,
    "out_cap": 0.185,
    "out_bolts": 0.255,
}


def _make_empty(name: str, location: tuple[float, float, float], collection: Any, parent: Any = None) -> Any:
    bpy = safe_bpy.require_bpy()
    emp = bpy.data.objects.new(name, None)
    emp.empty_display_type = "PLAIN_AXES"
    emp.empty_display_size = 0.015
    emp.location = location
    collection.objects.link(emp)
    if parent is not None:
        emp.parent = parent
    return emp


def _build_carrier_spider(
    prefix: str,
    *,
    stage: mech.PlanetaryStageSpec,
    z_plate: float,
    z_front_ring: float,
    plate_thick: float,
    pin_z_min: float,
    pin_z_max: float,
    bore_radius: float,
    pin_radius: float,
    collection: Any,
    parent: Any,
    mat_carrier: Any,
    mat_pin: Any,
) -> dict[str, Any]:
    """Build a precision planet carrier (rear web plate, front retaining ring, and hardened pins)."""
    cd = stage.center_distance
    r_outer = cd + pin_radius * 2.1
    r_inner = max(bore_radius, stage.sun_spec.tip_radius + 0.004)

    rear_web = mesh.add_tube(
        f"{prefix}_RearWeb",
        inner_radius=bore_radius,
        outer_radius=r_outer,
        height=plate_thick,
        collection=collection,
        location=(0.0, 0.0, z_plate),
        material=mat_carrier,
        segments=60,
        bevel=0.001,
    )
    rear_web.parent = parent

    front_ring = mesh.add_tube(
        f"{prefix}_FrontRing",
        inner_radius=r_inner,
        outer_radius=r_outer,
        height=0.0055,
        collection=collection,
        location=(0.0, 0.0, z_front_ring),
        material=mat_carrier,
        segments=60,
        bevel=0.0008,
    )
    front_ring.parent = parent

    pin_len = abs(pin_z_max - pin_z_min)
    pin_mid = 0.5 * (pin_z_min + pin_z_max)
    pins: list[Any] = []
    for k in range(stage.planet_count):
        psi = 2.0 * math.pi * k / stage.planet_count
        px, py = cd * math.cos(psi), cd * math.sin(psi)
        pin = mesh.add_cylinder(
            f"{prefix}_Pin_{k}",
            radius_bottom=pin_radius,
            radius_top=pin_radius,
            height=pin_len,
            collection=collection,
            location=(px, py, pin_mid),
            material=mat_pin,
            segments=28,
            bevel=0.0008,
        )
        pin.parent = parent
        pins.append(pin)

    return {"rear_web": rear_web, "front_ring": front_ring, "pins": pins}


def _build_test_stand(collection: Any, *, mat_base: Any, mat_saddle: Any, mat_bolt: Any) -> list[Any]:
    """Build a heavy CNC test-stand base and twin cradle saddles resting flush on Z = 0."""
    base_h = 0.018
    base = mesh.add_beveled_box(
        "StandBasePlate",
        (0.32, 0.25, base_h),
        collection,
        location=(0.0, 0.0, base_h * 0.5),
        material=mat_base,
        bevel=0.0025,
    )

    # Four M8 corner hold-down socket bolts on the stand base
    for tag, (bx, by) in (
        ("FL", (-0.135, -0.10)),
        ("FR", (0.135, -0.10)),
        ("BL", (-0.135, 0.10)),
        ("BR", (0.135, 0.10)),
    ):
        mesh.add_hex_socket_bolt(
            f"StandBolt_{tag}",
            shaft_radius=0.004,
            shaft_length=0.014,
            head_radius=0.0075,
            head_height=0.007,
            collection=collection,
            location=(bx, by, base_h),
            material=mat_bolt,
        )

    # Twin vertical cradle stanchions rising from base top (z=0.018) cleanly to bottom of housings
    # Stage 1 housing outer R = 0.126 -> bottom at AXIS_Z - 0.126 = 0.049
    # Stage 2 housing outer R = 0.148 -> bottom at AXIS_Z - 0.148 = 0.027
    s1_h = (AXIS_Z - 0.124) - base_h
    s1_cradle = mesh.add_beveled_box(
        "StandCradle_Stage1",
        (0.032, 0.135, s1_h),
        collection,
        location=(-0.052, 0.0, base_h + s1_h * 0.5),
        material=mat_saddle,
        bevel=0.002,
    )
    s2_h = (AXIS_Z - 0.146) - base_h
    s2_cradle = mesh.add_beveled_box(
        "StandCradle_Stage2",
        (0.036, 0.155, s2_h),
        collection,
        location=(0.036, 0.0, base_h + s2_h * 0.5),
        material=mat_saddle,
        bevel=0.002,
    )

    # Side clamping cheeks embracing the lower housing circumference
    for side_tag, sy in (("Front", -0.072), ("Back", 0.072)):
        mesh.add_beveled_box(
            f"StandCheek_S1_{side_tag}",
            (0.028, 0.018, 0.052),
            collection,
            location=(-0.052, sy, base_h + 0.026),
            material=mat_saddle,
            bevel=0.0018,
        )
        mesh.add_beveled_box(
            f"StandCheek_S2_{side_tag}",
            (0.032, 0.020, 0.048),
            collection,
            location=(0.036, sy * 1.15, base_h + 0.024),
            material=mat_saddle,
            bevel=0.0018,
        )

    return [base, s1_cradle, s2_cradle]


def build(save_initial_checkpoint: bool = False) -> dict[str, object]:
    """Build the Two-Stage Planetary Gearbox showcase scene and return spatial & kinematic audit."""
    bpy = safe_bpy.require_bpy()
    if save_initial_checkpoint:
        safe_bpy.save_checkpoint("before_planetary_gearbox")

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
    col_stand = safe_bpy.ensure_collection("TestStand")
    col_housing = safe_bpy.ensure_collection("Housing")
    col_stage1 = safe_bpy.ensure_collection("Stage1_HighSpeed")
    col_stage2 = safe_bpy.ensure_collection("Stage2_HighTorque")
    col_callouts = safe_bpy.ensure_collection("Callouts")

    # Studio environment & hero camera with smooth dolly-out during explosion!
    cam_closed_loc = (0.30, -0.96, 0.34)
    cam_exploded_loc = (0.06, -1.68, 0.44)
    cam_target = (0.00, 0.0, AXIS_Z + 0.010)
    st = studio.build_dark_industrial_studio(
        col_studio,
        camera_location=cam_closed_loc,
        camera_target=cam_target,
        lens=52.0,
        dof_fstop=6.3,
    )
    camera = st["camera"]
    # Track-to target empty so camera keeps gearbox dead-centered while dollying smoothly
    cam_tgt_emp = _make_empty("CameraTarget", cam_target, col_studio)
    track = camera.constraints.new(type="TRACK_TO")
    track.target = cam_tgt_emp
    track.track_axis = "TRACK_NEGATIVE_Z"
    track.up_axis = "UP_Y"
    camera.data.dof.focus_object = cam_tgt_emp

    # Materials
    mat_steel = materials.hardened_steel("GearHardenedSteel")
    mat_titanium = materials.brushed_titanium("HousingTitanium")
    mat_cobalt = materials.anodized_aluminum("CarrierCobaltBlue", (0.07, 0.27, 0.68, 1.0))
    mat_amber_al = materials.anodized_aluminum("AccentCopperAl", (0.72, 0.30, 0.11, 1.0))
    mat_brass = materials.machined_brass("PlanetBrass")
    mat_oxide = materials.dark_oxide_steel("FastenerBlackOxide")
    mat_acrylic = materials.optical_acrylic("CutawayOpticalAcrylic")

    # Validated mechanical stage specs (total ratio 16:1, zero undercut, exact seamless loop)
    stage1 = mech.PlanetaryStageSpec(
        module=0.0038,
        sun_teeth=18,
        planet_teeth=18,
        ring_teeth=54,
        planet_count=3,
        face_width=0.022,
    )
    stage2 = mech.PlanetaryStageSpec(
        module=0.0046,
        sun_teeth=18,
        planet_teeth=18,
        ring_teeth=54,
        planet_count=4,
        face_width=0.028,
    )

    # Exact seamless loop rotations across frames 1..121
    sun1_turns = 8.0
    c1_turns = stage1.carrier_turns(sun1_turns)  # 2.0 turns
    p1_rel_turns = stage1.planet_rel_turns(sun1_turns)  # -6.0 turns
    c2_turns = stage2.carrier_turns(c1_turns)  # 0.5 turns (180 deg, 2-fold symmetric!)
    p2_rel_turns = stage2.planet_rel_turns(c1_turns)  # -1.5 turns (-27 teeth exact!)

    # Test stand resting cleanly on Z = 0
    _build_test_stand(col_stand, mat_base=mat_oxide, mat_saddle=mat_titanium, mat_bolt=mat_steel)

    # Master axis root: rotates local +Z to World +X so input is on -X and output on +X.
    # Local 165..285 deg opens directly toward World -Y / +Z (facing hero camera).
    axis_root = _make_empty("GearboxAxisRoot", (0.0, 0.0, AXIS_Z), col_housing)
    axis_root.rotation_euler = (0.0, math.pi * 0.5, 0.0)

    explode = anim.ExplodeRig()
    schedule = anim.ExplodeSchedule(
        frame_start=1,
        hold_closed_end=28,
        explode_end=60,
        hold_exploded_end=90,
        reassemble_end=121,
        stage_stagger=0.12,
    )

    # Axial layout along local Z (World X)
    z_s1 = Z_S1
    z_s2 = Z_S2
    z_in_flange = Z_IN_FLANGE
    z_out_flange = Z_OUT_FLANGE

    # ── 1. Housing Shells & Internal Ring Gears (with 120-deg Cutaway Window) ──
    s1_r_ring_out = 0.118
    s1_r_house_out = 0.126
    s2_r_ring_out = 0.140
    s2_r_house_out = 0.148

    # Stage 1 housing & cutaway internal ring gear
    s1_house_root = _make_empty("Housing_Stage1_Root", (0.0, 0.0, z_s1), col_housing, parent=axis_root)
    mesh.add_cutaway_housing(
        "HousingShell_Stage1",
        inner_radius=s1_r_ring_out - 0.001,
        outer_radius=s1_r_house_out,
        length=0.076,
        cutaway_start_deg=CUTAWAY_START_DEG,
        cutaway_end_deg=CUTAWAY_END_DEG,
        collection=col_housing,
        material=mat_titanium,
    ).parent = s1_house_root

    s1_ring = mech.build_internal_ring_mesh(
        "RingGear_Stage1",
        stage1.ring_spec,
        outer_radius=s1_r_ring_out,
        face_width=stage1.face_width + 0.004,
        cutaway_start_deg=CUTAWAY_START_DEG - stage1.ring_phase_offset() * 180.0 / math.pi,
        cutaway_end_deg=CUTAWAY_END_DEG - stage1.ring_phase_offset() * 180.0 / math.pi,
        collection=col_stage1,
        rotation=(0.0, 0.0, stage1.ring_phase_offset()),
        material=mat_oxide,
    )
    s1_ring.parent = s1_house_root

    # Stage 2 stepped larger housing & cutaway internal ring gear
    s2_house_root = _make_empty("Housing_Stage2_Root", (0.0, 0.0, z_s2), col_housing, parent=axis_root)
    mesh.add_cutaway_housing(
        "HousingShell_Stage2",
        inner_radius=s2_r_ring_out - 0.001,
        outer_radius=s2_r_house_out,
        length=0.088,
        cutaway_start_deg=CUTAWAY_START_DEG,
        cutaway_end_deg=CUTAWAY_END_DEG,
        collection=col_housing,
        material=mat_titanium,
    ).parent = s2_house_root

    s2_ring = mech.build_internal_ring_mesh(
        "RingGear_Stage2",
        stage2.ring_spec,
        outer_radius=s2_r_ring_out,
        face_width=stage2.face_width + 0.004,
        cutaway_start_deg=CUTAWAY_START_DEG - stage2.ring_phase_offset() * 180.0 / math.pi,
        cutaway_end_deg=CUTAWAY_END_DEG - stage2.ring_phase_offset() * 180.0 / math.pi,
        collection=col_stage2,
        rotation=(0.0, 0.0, stage2.ring_phase_offset()),
        material=mat_oxide,
    )
    s2_ring.parent = s2_house_root

    # Stepped transition anodized accent collar between Stage 1 and Stage 2 housings
    step_collar = mesh.add_tube(
        "HousingStepCollar",
        inner_radius=s1_r_house_out - 0.003,
        outer_radius=s2_r_house_out + 0.001,
        height=0.012,
        collection=col_housing,
        location=(0.0, 0.0, -0.010),
        material=mat_cobalt,
        segments=72,
        bevel=0.0015,
    )
    step_collar.parent = axis_root

    # Optical acrylic cutaway covers (lift radially up-front during Stage 0 explosion!)
    acrylic_root = _make_empty("AcrylicCoversRoot", (0.0, 0.0, 0.0), col_housing, parent=axis_root)
    mesh.add_tube(
        "AcrylicCover_Stage1",
        inner_radius=s1_r_ring_out + 0.001,
        outer_radius=s1_r_house_out + 0.0005,
        height=0.072,
        collection=col_housing,
        location=(0.0, 0.0, z_s1),
        material=mat_acrylic,
        segments=36,
        bevel=0.0008,
        arc_start=math.radians(CUTAWAY_START_DEG + 1.5),
        arc_end=math.radians(CUTAWAY_END_DEG - 1.5),
    ).parent = acrylic_root
    mesh.add_tube(
        "AcrylicCover_Stage2",
        inner_radius=s2_r_ring_out + 0.001,
        outer_radius=s2_r_house_out + 0.0005,
        height=0.084,
        collection=col_housing,
        location=(0.0, 0.0, z_s2),
        material=mat_acrylic,
        segments=36,
        bevel=0.0008,
        arc_start=math.radians(CUTAWAY_START_DEG + 1.5),
        arc_end=math.radians(CUTAWAY_END_DEG - 1.5),
    ).parent = acrylic_root
    # Lift acrylic cover cleanly UP and slightly BACK (-X local -> +Z world, +Y local -> +Y world)
    # so it floats like a glass canopy above the exposed gears without blocking the camera!
    explode.add(acrylic_root, (-0.145, 0.020, 0.0), stage=0)

    # ── 2. Input & Output End Flanges, Bearings & Fasteners ──
    in_cap_root = _make_empty("InputEndCapRoot", (0.0, 0.0, z_in_flange), col_housing, parent=axis_root)
    mesh.add_flange_ring(
        "InputFlange",
        inner_radius=0.036,
        outer_radius=s1_r_house_out + 0.003,
        thickness=0.015,
        bolt_count=8,
        bolt_circle_radius=s1_r_house_out - 0.010,
        collection=col_housing,
        rotation=(math.pi, 0.0, 0.0),
        material=mat_titanium,
    ).parent = in_cap_root
    mesh.add_ball_bearing(
        "InputBearing",
        inner_radius=0.014,
        outer_radius=0.036,
        width=0.014,
        ball_count=10,
        collection=col_housing,
        parent=in_cap_root,
        mat_steel=mat_steel,
        mat_cage=mat_brass,
    )
    explode.add(in_cap_root, (0.0, 0.0, EXPLODE_OFFSETS["in_cap"]), stage=1)

    in_bolts_root = _make_empty(
        "InputBoltsRoot", (0.0, 0.0, z_in_flange - 0.0075), col_housing, parent=axis_root
    )
    for k in range(8):
        ang = 2.0 * math.pi * k / 8
        bcr = s1_r_house_out - 0.010
        bolt = mesh.add_hex_socket_bolt(
            f"InputBolt_{k}",
            shaft_radius=0.0032,
            shaft_length=0.018,
            head_radius=0.0056,
            head_height=0.0055,
            collection=col_housing,
            location=(bcr * math.cos(ang), bcr * math.sin(ang), 0.0),
            rotation=(math.pi, 0.0, 0.0),
            material=mat_oxide,
        )
        bolt.parent = in_bolts_root
    explode.add(in_bolts_root, (0.0, 0.0, EXPLODE_OFFSETS["in_bolts"]), stage=0)

    out_cap_root = _make_empty("OutputEndCapRoot", (0.0, 0.0, z_out_flange), col_housing, parent=axis_root)
    mesh.add_flange_ring(
        "OutputFlangeCap",
        inner_radius=0.056,
        outer_radius=s2_r_house_out + 0.003,
        thickness=0.016,
        bolt_count=10,
        bolt_circle_radius=s2_r_house_out - 0.011,
        collection=col_housing,
        material=mat_titanium,
    ).parent = out_cap_root
    mesh.add_ball_bearing(
        "OutputBearing",
        inner_radius=0.028,
        outer_radius=0.056,
        width=0.016,
        ball_count=12,
        collection=col_housing,
        parent=out_cap_root,
        mat_steel=mat_steel,
        mat_cage=mat_brass,
    )
    explode.add(out_cap_root, (0.0, 0.0, EXPLODE_OFFSETS["out_cap"]), stage=1)

    out_bolts_root = _make_empty(
        "OutputBoltsRoot", (0.0, 0.0, z_out_flange + 0.008), col_housing, parent=axis_root
    )
    for k in range(10):
        ang = 2.0 * math.pi * k / 10
        bcr = s2_r_house_out - 0.011
        bolt = mesh.add_hex_socket_bolt(
            f"OutputBolt_{k}",
            shaft_radius=0.0035,
            shaft_length=0.020,
            head_radius=0.006,
            head_height=0.006,
            collection=col_housing,
            location=(bcr * math.cos(ang), bcr * math.sin(ang), 0.0),
            material=mat_oxide,
        )
        bolt.parent = out_bolts_root
    explode.add(out_bolts_root, (0.0, 0.0, EXPLODE_OFFSETS["out_bolts"]), stage=0)

    # ── 3. Stage 1 Rotating Train (Input Shaft + Sun 1 + 3 Planets + Cobalt Carrier 1) ──
    s1_sun_explode = _make_empty("Stage1_SunExplode", (0.0, 0.0, z_s1), col_stage1, parent=axis_root)
    s1_sun_spin = _make_empty("Stage1_SunSpin", (0.0, 0.0, 0.0), col_stage1, parent=s1_sun_explode)
    mech.build_spur_gear_mesh(
        "SunGear_Stage1",
        stage1.sun_spec,
        face_width=stage1.face_width,
        bore_radius=0.013,
        hub_radius=0.020,
        hub_width=stage1.face_width + 0.008,
        collection=col_stage1,
        material=mat_steel,
    ).parent = s1_sun_spin
    # Input drive shaft coupled to Stage 1 Sun
    mesh.add_cylinder(
        "InputDriveShaft",
        radius_bottom=0.0135,
        radius_top=0.0135,
        height=0.112,
        collection=col_stage1,
        location=(0.0, 0.0, -0.048),
        material=mat_steel,
        segments=36,
        bevel=0.0012,
    ).parent = s1_sun_spin
    # Input coupling keyway collar
    mesh.add_flange_ring(
        "InputShaftCollar",
        inner_radius=0.013,
        outer_radius=0.026,
        thickness=0.010,
        bolt_count=4,
        bolt_circle_radius=0.020,
        bolt_hole_radius=0.0022,
        collection=col_stage1,
        location=(0.0, 0.0, -0.098),
        rotation=(math.pi, 0.0, 0.0),
        material=mat_cobalt,
    ).parent = s1_sun_spin
    anim.keyframe_spin(s1_sun_spin, axis=2, turns=sun1_turns, frame_start=1, frame_end=121)
    explode.add(s1_sun_explode, (0.0, 0.0, EXPLODE_OFFSETS["s1_sun"]), stage=2)

    # Stage 1 Carrier & Planets (explodes left while Stage 2 Sun stays coupled with Stage 1 carrier)
    s1_carrier_explode = _make_empty("Stage1_CarrierExplode", (0.0, 0.0, z_s1), col_stage1, parent=axis_root)
    s1_carrier_spin = _make_empty(
        "Stage1_CarrierSpin", (0.0, 0.0, 0.0), col_stage1, parent=s1_carrier_explode
    )
    _build_carrier_spider(
        "Carrier_Stage1",
        stage=stage1,
        z_plate=0.019,
        z_front_ring=-0.016,
        plate_thick=0.009,
        pin_z_min=-0.018,
        pin_z_max=0.021,
        bore_radius=0.016,
        pin_radius=0.0095,
        collection=col_stage1,
        parent=s1_carrier_spin,
        mat_carrier=mat_cobalt,
        mat_pin=mat_steel,
    )
    for k in range(stage1.planet_count):
        psi = 2.0 * math.pi * k / stage1.planet_count
        cd = stage1.center_distance
        p_slide = _make_empty(
            f"PlanetSlide_S1_{k}",
            (cd * math.cos(psi), cd * math.sin(psi), 0.0),
            col_stage1,
            parent=s1_carrier_spin,
        )
        p_gear = mech.build_spur_gear_mesh(
            f"PlanetGear_S1_{k}",
            stage1.planet_spec,
            face_width=stage1.face_width,
            bore_radius=0.0098,
            collection=col_stage1,
            material=mat_amber_al,
        )
        p_gear.parent = p_slide
        anim.keyframe_spin(
            p_gear,
            axis=2,
            turns=p1_rel_turns,
            initial_angle=psi + stage1.planet_phase_offset(k),
            frame_start=1,
            frame_end=121,
        )
        # Subtle radial bloom along each planet's carrier arm during explosion!
        explode.add(p_slide, (0.022 * math.cos(psi), 0.022 * math.sin(psi), -0.024), stage=3)

    anim.keyframe_spin(s1_carrier_spin, axis=2, turns=c1_turns, frame_start=1, frame_end=121)
    explode.add(s1_carrier_explode, (0.0, 0.0, EXPLODE_OFFSETS["s1_carrier"]), stage=2)

    # ── 4. Stage 2 Rotating Train (Inter-stage Sun 2 + 4 Brass Planets + Output Carrier & Flange) ──
    s2_sun_explode = _make_empty("Stage2_SunExplode", (0.0, 0.0, z_s2), col_stage2, parent=axis_root)
    s2_sun_spin = _make_empty("Stage2_SunSpin", (0.0, 0.0, 0.0), col_stage2, parent=s2_sun_explode)
    mech.build_spur_gear_mesh(
        "SunGear_Stage2",
        stage2.sun_spec,
        face_width=stage2.face_width,
        bore_radius=0.015,
        hub_radius=0.024,
        hub_width=stage2.face_width + 0.008,
        collection=col_stage2,
        material=mat_steel,
    ).parent = s2_sun_spin
    # Inter-stage coupling spline shaft reaching back to Stage 1 Carrier rear web
    mesh.add_cylinder(
        "InterStageShaft",
        radius_bottom=0.0155,
        radius_top=0.0155,
        height=0.068,
        collection=col_stage2,
        location=(0.0, 0.0, -0.030),
        material=mat_steel,
        segments=36,
        bevel=0.001,
    ).parent = s2_sun_spin
    anim.keyframe_spin(s2_sun_spin, axis=2, turns=c1_turns, frame_start=1, frame_end=121)
    explode.add(s2_sun_explode, (0.0, 0.0, EXPLODE_OFFSETS["s2_sun"]), stage=2)

    s2_carrier_explode = _make_empty("Stage2_CarrierExplode", (0.0, 0.0, z_s2), col_stage2, parent=axis_root)
    s2_carrier_spin = _make_empty(
        "Stage2_CarrierSpin", (0.0, 0.0, 0.0), col_stage2, parent=s2_carrier_explode
    )
    _build_carrier_spider(
        "Carrier_Stage2",
        stage=stage2,
        z_plate=0.023,
        z_front_ring=-0.020,
        plate_thick=0.012,
        pin_z_min=-0.022,
        pin_z_max=0.025,
        bore_radius=0.022,
        pin_radius=0.012,
        collection=col_stage2,
        parent=s2_carrier_spin,
        mat_carrier=mat_titanium,
        mat_pin=mat_steel,
    )
    # Output heavy drive shaft & 4-bolt torque flange (4-fold symmetric -> seamless at 0.5 turns!)
    mesh.add_cylinder(
        "OutputDriveShaft",
        radius_bottom=0.0275,
        radius_top=0.0275,
        height=0.064,
        collection=col_stage2,
        location=(0.0, 0.0, 0.056),
        material=mat_steel,
        segments=44,
        bevel=0.0015,
    ).parent = s2_carrier_spin
    mesh.add_flange_ring(
        "OutputTorqueFlange",
        inner_radius=0.018,
        outer_radius=0.052,
        thickness=0.014,
        bolt_count=4,
        bolt_circle_radius=0.038,
        bolt_hole_radius=0.004,
        collection=col_stage2,
        location=(0.0, 0.0, 0.088),
        material=mat_cobalt,
    ).parent = s2_carrier_spin

    for k in range(stage2.planet_count):
        psi = 2.0 * math.pi * k / stage2.planet_count
        cd = stage2.center_distance
        p_slide = _make_empty(
            f"PlanetSlide_S2_{k}",
            (cd * math.cos(psi), cd * math.sin(psi), 0.0),
            col_stage2,
            parent=s2_carrier_spin,
        )
        p_gear = mech.build_spur_gear_mesh(
            f"PlanetGear_S2_{k}",
            stage2.planet_spec,
            face_width=stage2.face_width,
            bore_radius=0.0123,
            collection=col_stage2,
            material=mat_brass,
        )
        p_gear.parent = p_slide
        anim.keyframe_spin(
            p_gear,
            axis=2,
            turns=p2_rel_turns,
            initial_angle=psi + stage2.planet_phase_offset(k),
            frame_start=1,
            frame_end=121,
        )
        explode.add(p_slide, (0.026 * math.cos(psi), 0.026 * math.sin(psi), 0.028), stage=3)

    anim.keyframe_spin(s2_carrier_spin, axis=2, turns=c2_turns, frame_start=1, frame_end=121)
    explode.add(s2_carrier_explode, (0.0, 0.0, EXPLODE_OFFSETS["s2_carrier"]), stage=2)

    # Camera dolly synchronized with explosion schedule (tight hero when closed, wide showcase when exploded)
    cam_delta = (
        cam_exploded_loc[0] - cam_closed_loc[0],
        cam_exploded_loc[1] - cam_closed_loc[1],
        cam_exploded_loc[2] - cam_closed_loc[2],
    )
    explode.add(camera, cam_delta, stage=0)

    # Bake staged explosion F-Curves
    exploded_count = explode.bake(schedule, step=2)

    # ── 5. 3D Engineering Callouts (4 balanced corners, zero overlap with acrylic canopy) ──
    callouts = anim.CalloutRig()
    callouts.add(
        "Stage1",
        anchor=(-0.155, -0.02, AXIS_Z + 0.072),
        label_pos=(-0.22, -0.02, AXIS_Z + 0.195),
        title="STAGE 1  HIGH-SPEED",
        specs=("m = 3.8 mm   Z = 18 / 18 / 54", "3x Planets   Ratio i1 = 4:1"),
        accent_color=(0.18, 0.78, 1.0, 1.0),
        scale=0.92,
    )
    callouts.add(
        "Stage2",
        anchor=(0.130, -0.03, AXIS_Z + 0.085),
        label_pos=(0.20, -0.02, AXIS_Z + 0.195),
        title="STAGE 2  HIGH-TORQUE",
        specs=("m = 4.6 mm   Z = 18 / 18 / 54", "4x Brass Planets   Ratio i2 = 4:1"),
        accent_color=(1.0, 0.72, 0.22, 1.0),
        scale=0.92,
    )
    callouts.add(
        "Acrylic",
        anchor=(-0.055, -0.08, AXIS_Z - 0.060),
        label_pos=(-0.22, -0.14, AXIS_Z - 0.135),
        title="CUTAWAY HOUSING",
        specs=("120-deg Acrylic Canopy", "Total Ratio  16 : 1"),
        accent_color=(0.35, 0.92, 0.85, 1.0),
        scale=0.88,
    )
    callouts.add(
        "Output",
        anchor=(0.270, -0.02, AXIS_Z - 0.035),
        label_pos=(0.30, -0.14, AXIS_Z - 0.135),
        title="OUTPUT COUPLING",
        specs=("Deep-Groove Ball Bearing", "8.0 rev in -> 0.5 rev out"),
        accent_color=(0.95, 0.35, 0.55, 1.0),
        scale=0.90,
    )
    callout_roots = callouts.build(col_callouts, camera, schedule=schedule)

    # Spatial health audit on structural mounting base (gear meshing verified mathematically via bkit.mech)
    scene.frame_set(1)
    audit = spatial.audit_scene(
        object_names=["StandBasePlate", "StandCradle_Stage1", "StandCradle_Stage2"],
        ground_names=["StandBasePlate"],
        floor_z=0.0,
        ignore_overlap_pairs=[
            ("StandBasePlate", "StandCradle_Stage1"),
            ("StandBasePlate", "StandCradle_Stage2"),
        ],
    )
    audit["scope"] = "mounting_base"

    return {
        "ok": bool(audit["ok"]),
        "scene": SCENE_SPEC.name,
        "cycles": cycles_cfg,
        "kinematics": {
            "stage1_ratio": stage1.ratio,
            "stage2_ratio": stage2.ratio,
            "total_ratio": stage1.ratio * stage2.ratio,
            "sun1_turns": sun1_turns,
            "carrier1_turns": c1_turns,
            "output_turns": c2_turns,
        },
        "exploded_groups": exploded_count,
        "callouts": len(callout_roots),
        "audit": audit,
    }


if __name__ == "__main__":
    print(build(save_initial_checkpoint=False))
