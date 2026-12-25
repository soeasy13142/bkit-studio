"""Version-resilient animation helpers, staged ExplodeRig, and 3D engineering CalloutRig."""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Any, Sequence

from bkit.geometry import Vec3
from bkit.materials import callout_emissive_material
from bkit.mesh import add_beveled_box, create_mesh_object
from bkit.safe_bpy import ensure_principled_material, require_bpy, set_action_interpolation


def smoothstep(t: float) -> float:
    """Classic C1 cubic Hermite smoothstep clamped to [0, 1]."""
    x = max(0.0, min(1.0, float(t)))
    return x * x * (3.0 - 2.0 * x)


@dataclass(frozen=True)
class ExplodeSchedule:
    """Keyframe timeline for seamless closed -> exploded -> hold -> reassembled animation."""

    frame_start: int = 1
    hold_closed_end: int = 30
    explode_end: int = 62
    hold_exploded_end: int = 90
    reassemble_end: int = 121
    stage_stagger: float = 0.14


def _staged_ramp(u: float, *, stage: int, total_stages: int, stagger: float) -> float:
    """Remap normalized progress u in [0, 1] into a staggered per-stage window in [0, 1]."""
    if total_stages <= 1 or stagger <= 0.0:
        return smoothstep(u)
    max_total_stagger = min(float(stagger) * (total_stages - 1), 0.55)
    step = max_total_stagger / max(total_stages - 1, 1)
    window = max(1.0 - max_total_stagger, 0.25)
    start = stage * step
    local_u = (u - start) / window
    return smoothstep(local_u)


def evaluate_explode_factor(
    frame: float,
    schedule: ExplodeSchedule,
    *,
    stage: int = 0,
    total_stages: int = 1,
) -> float:
    """Return explosion progress in [0.0, 1.0] for the given frame and assembly stage."""
    f = float(frame)
    if f <= schedule.hold_closed_end or f >= schedule.reassemble_end:
        return 0.0
    if schedule.explode_end <= f <= schedule.hold_exploded_end:
        return 1.0
    if f < schedule.explode_end:
        span = max(float(schedule.explode_end - schedule.hold_closed_end), 1.0)
        u = (f - schedule.hold_closed_end) / span
        return _staged_ramp(u, stage=stage, total_stages=total_stages, stagger=schedule.stage_stagger)
    # Reassembly phase: inner/later stages retract first (reverse stage order).
    span = max(float(schedule.reassemble_end - schedule.hold_exploded_end), 1.0)
    u = (f - schedule.hold_exploded_end) / span
    rev_stage = max(total_stages - 1 - stage, 0)
    retract = _staged_ramp(u, stage=rev_stage, total_stages=total_stages, stagger=schedule.stage_stagger)
    return 1.0 - retract


def evaluate_callout_scale(frame: float, schedule: ExplodeSchedule) -> float:
    """Return callout visibility scale in [0.0, 1.0], blooming cleanly on the exploded plateau."""
    f = float(frame)
    in_start = schedule.explode_end - 8.0
    in_end = schedule.explode_end + 3.0
    out_start = schedule.hold_exploded_end - 2.0
    out_end = schedule.hold_exploded_end + 8.0
    if f <= in_start or f >= out_end:
        return 0.0
    if in_end <= f <= out_start:
        return 1.0
    if f < in_end:
        return smoothstep((f - in_start) / max(in_end - in_start, 1.0))
    return 1.0 - smoothstep((f - out_start) / max(out_end - out_start, 1.0))


def keyframe_spin(
    obj: Any,
    *,
    axis: int = 2,
    turns: float = 1.0,
    initial_angle: float = 0.0,
    frame_start: int = 1,
    frame_end: int = 121,
) -> None:
    """Keyframe constant linear rotation along axis (0=X, 1=Y, 2=Z) across [frame_start, frame_end]."""
    obj.rotation_euler[axis] = float(initial_angle)
    obj.keyframe_insert(data_path="rotation_euler", index=axis, frame=int(frame_start))
    obj.rotation_euler[axis] = float(initial_angle) + 2.0 * math.pi * float(turns)
    obj.keyframe_insert(data_path="rotation_euler", index=axis, frame=int(frame_end))
    set_action_interpolation(obj, "LINEAR")


@dataclass
class _ExplodeEntry:
    obj: Any
    rest_location: Vec3
    offset: Vec3
    stage: int


class ExplodeRig:
    """Declarative staged explosion & reassembly controller baking standalone Blender F-Curves."""

    def __init__(self) -> None:
        self._entries: list[_ExplodeEntry] = []

    def add(self, obj: Any, offset: Vec3, *, stage: int = 0) -> None:
        rest = (float(obj.location[0]), float(obj.location[1]), float(obj.location[2]))
        delta = (float(offset[0]), float(offset[1]), float(offset[2]))
        self._entries.append(_ExplodeEntry(obj=obj, rest_location=rest, offset=delta, stage=int(stage)))

    def bake(self, schedule: ExplodeSchedule, *, step: int = 2) -> int:
        """Bake smooth explosion/reassembly location keyframes onto every registered object."""
        if not self._entries:
            return 0
        max_stage = max(e.stage for e in self._entries)
        total_stages = max_stage + 1

        frames = sorted(
            {
                schedule.frame_start,
                schedule.hold_closed_end,
                schedule.explode_end,
                schedule.hold_exploded_end,
                schedule.reassemble_end,
                *range(schedule.hold_closed_end, schedule.explode_end + 1, max(1, int(step))),
                *range(schedule.hold_exploded_end, schedule.reassemble_end + 1, max(1, int(step))),
            }
        )

        for entry in self._entries:
            rx, ry, rz = entry.rest_location
            dx, dy, dz = entry.offset
            for f in frames:
                k = evaluate_explode_factor(f, schedule, stage=entry.stage, total_stages=total_stages)
                entry.obj.location = (rx + dx * k, ry + dy * k, rz + dz * k)
                entry.obj.keyframe_insert(data_path="location", frame=int(f))
            # Restore rest location at frame 1
            entry.obj.location = entry.rest_location
            set_action_interpolation(entry.obj, "LINEAR")
        return len(self._entries)


def callout_accent_material_name(callout_name: str) -> str:
    """Return a stable, collision-free material name keyed by callout name."""
    safe = "".join(ch if ch.isalnum() or ch in "._-" else "_" for ch in str(callout_name))
    return f"CalloutAccent_{safe or 'Default'}"


def _disable_shadow(obj: Any) -> None:
    if hasattr(obj, "visible_shadow"):
        obj.visible_shadow = False


@dataclass(frozen=True)
class CalloutSpec:
    """Specification for one 3D engineering callout with anchor, leader line, and spec plate."""

    name: str
    anchor: Vec3
    label_pos: Vec3
    title: str
    specs: tuple[str, ...]
    accent_color: tuple[float, float, float, float] = (0.16, 0.80, 1.0, 1.0)
    scale: float = 1.0


class CalloutRig:
    """Builder for crisp camera-aligned 3D engineering callout plates and leader lines."""

    def __init__(self) -> None:
        self._items: list[CalloutSpec] = []

    def add(
        self,
        name: str,
        *,
        anchor: Vec3,
        label_pos: Vec3,
        title: str,
        specs: Sequence[str],
        accent_color: tuple[float, float, float, float] = (0.16, 0.80, 1.0, 1.0),
        scale: float = 1.0,
    ) -> None:
        self._items.append(
            CalloutSpec(
                name=name,
                anchor=(float(anchor[0]), float(anchor[1]), float(anchor[2])),
                label_pos=(float(label_pos[0]), float(label_pos[1]), float(label_pos[2])),
                title=str(title),
                specs=tuple(str(s) for s in specs),
                accent_color=accent_color,
                scale=float(scale),
            )
        )

    def build(
        self,
        collection: Any,
        camera_obj: Any,
        *,
        schedule: ExplodeSchedule | None = None,
    ) -> list[Any]:
        """Construct all 3D callout nodes, optionally animating visibility with ExplodeSchedule."""
        bpy = require_bpy()
        import bmesh  # type: ignore[import-not-found]

        mat_title = callout_emissive_material("CalloutTitle", (0.96, 0.98, 1.0, 1.0), emission_strength=3.6)
        mat_spec = callout_emissive_material("CalloutSpec", (0.68, 0.84, 0.96, 1.0), emission_strength=2.6)
        mat_card = ensure_principled_material(
            "CalloutCardBack",
            base_color=(0.010, 0.015, 0.024, 1.0),
            roughness=0.92,
            metallic=0.0,
        )

        roots: list[Any] = []
        for item in self._items:
            mat_accent = callout_emissive_material(
                callout_accent_material_name(item.name),
                item.accent_color,
                emission_strength=4.5,
            )

            # Root empty at anchor so scaling hides/reveals smoothly from the anchor point
            root = bpy.data.objects.new(f"Callout_{item.name}", None)
            root.empty_display_type = "PLAIN_AXES"
            root.empty_display_size = 0.008
            root.location = item.anchor
            collection.objects.link(root)

            # 1. Anchor glowing dot
            bm_dot = bmesh.new()
            bmesh.ops.create_uvsphere(bm_dot, u_segments=14, v_segments=10, radius=0.0042 * item.scale)
            dot = create_mesh_object(
                f"CalloutDot_{item.name}",
                bm_dot,
                collection,
                material=mat_accent,
                smooth=True,
                edge_split_deg=None,
            )
            dot.parent = root
            _disable_shadow(dot)

            # 2. Elbowed 3D leader line in root-local coordinates
            dx = item.label_pos[0] - item.anchor[0]
            dy = item.label_pos[1] - item.anchor[1]
            dz = item.label_pos[2] - item.anchor[2]
            elbow = (dx * 0.45, dy * 0.45, dz * 0.88)

            curve_data = bpy.data.curves.new(name=f"CalloutLine_{item.name}", type="CURVE")
            curve_data.dimensions = "3D"
            curve_data.bevel_depth = 0.0011 * item.scale
            curve_data.bevel_resolution = 2
            spline = curve_data.splines.new("POLY")
            spline.points.add(2)
            spline.points[0].co = (0.0, 0.0, 0.0, 1.0)
            spline.points[1].co = (elbow[0], elbow[1], elbow[2], 1.0)
            spline.points[2].co = (dx, dy, dz, 1.0)
            line_obj = bpy.data.objects.new(f"CalloutLine_{item.name}", curve_data)
            line_obj.data.materials.append(mat_accent)
            collection.objects.link(line_obj)
            line_obj.parent = root
            _disable_shadow(line_obj)

            # 3. Camera-facing text plate at label_pos
            plate_root = bpy.data.objects.new(f"CalloutPlate_{item.name}", None)
            plate_root.location = (dx, dy, dz)
            collection.objects.link(plate_root)
            plate_root.parent = root

            if camera_obj is not None:
                c = plate_root.constraints.new(type="COPY_ROTATION")
                c.target = camera_obj

            s = item.scale
            title_size = 0.0155 * s
            spec_size = 0.0108 * s
            title_w = len(item.title) * 0.0105 * s
            spec_w = max((len(line) for line in item.specs), default=0) * 0.0068 * s
            card_w = max(0.105 * s, title_w, spec_w) + 0.028 * s
            card_h = (0.024 + len(item.specs) * 0.0155) * s + 0.012 * s

            # Extend card outward away from anchor so leader line never crosses over text
            extend_left = dx < -0.02
            card_cx = -(card_w * 0.5 + 0.004 * s) if extend_left else (card_w * 0.5 + 0.004 * s)
            bar_x = -(0.004 * s) if extend_left else (0.004 * s)
            text_left_x = (-(card_w + 0.004 * s) + 0.012 * s) if extend_left else (0.013 * s)

            card = add_beveled_box(
                f"CalloutCard_{item.name}",
                (card_w, card_h, 0.0022 * s),
                collection,
                location=(card_cx, 0.0, -0.0025 * s),
                material=mat_card,
                bevel=0.0005 * s,
            )
            card.parent = plate_root
            _disable_shadow(card)

            bar = add_beveled_box(
                f"CalloutBar_{item.name}",
                (0.0038 * s, card_h, 0.0032 * s),
                collection,
                location=(bar_x, 0.0, -0.0018 * s),
                material=mat_accent,
            )
            bar.parent = plate_root
            _disable_shadow(bar)

            # Title FONT object
            title_curve = bpy.data.curves.new(name=f"CalloutTitle_{item.name}", type="FONT")
            title_curve.body = item.title
            title_curve.size = title_size
            title_curve.extrude = 0.0004 * s
            title_curve.align_x = "LEFT"
            title_curve.align_y = "TOP"
            title_obj = bpy.data.objects.new(f"CalloutTitle_{item.name}", title_curve)
            title_obj.location = (text_left_x, card_h * 0.5 - 0.006 * s, 0.0008 * s)
            title_obj.data.materials.append(mat_title)
            collection.objects.link(title_obj)
            title_obj.parent = plate_root
            _disable_shadow(title_obj)

            # Spec lines FONT object
            if item.specs:
                spec_curve = bpy.data.curves.new(name=f"CalloutSpecs_{item.name}", type="FONT")
                spec_curve.body = "\n".join(item.specs)
                spec_curve.size = spec_size
                spec_curve.space_line = 1.25
                spec_curve.extrude = 0.0003 * s
                spec_curve.align_x = "LEFT"
                spec_curve.align_y = "TOP"
                spec_obj = bpy.data.objects.new(f"CalloutSpecs_{item.name}", spec_curve)
                spec_obj.location = (text_left_x, card_h * 0.5 - 0.025 * s, 0.0008 * s)
                spec_obj.data.materials.append(mat_spec)
                collection.objects.link(spec_obj)
                spec_obj.parent = plate_root
                _disable_shadow(spec_obj)

            if schedule is not None:
                in_lo = max(schedule.frame_start, schedule.explode_end - 8)
                in_hi = schedule.explode_end + 4
                out_lo = schedule.hold_exploded_end - 2
                out_hi = min(schedule.reassemble_end, schedule.hold_exploded_end + 9)
                key_frames = sorted(
                    {
                        schedule.frame_start,
                        in_lo,
                        schedule.explode_end + 3,
                        out_lo,
                        min(schedule.reassemble_end, schedule.hold_exploded_end + 8),
                        schedule.reassemble_end,
                        *range(in_lo, in_hi, 2),
                        *range(out_lo, out_hi, 2),
                    }
                )
                for f in key_frames:
                    sc = evaluate_callout_scale(f, schedule)
                    val = max(sc, 1e-4)
                    root.scale = (val, val, val)
                    root.keyframe_insert(data_path="scale", frame=int(f))
                root.scale = (1e-4, 1e-4, 1e-4)
                set_action_interpolation(root, "LINEAR")

            roots.append(root)
        return roots
