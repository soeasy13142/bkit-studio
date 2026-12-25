"""Pure-NumPy involute gear geometry, planetary kinematics solver, and Blender bmesh builders."""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Any

import numpy as np

from bkit.geometry import Vec3
from bkit.mesh import create_mesh_object


def _involute_angle(radius: float, base_radius: float) -> float:
    """Return involute polar angle inv(acos(r_b / r)) = t - atan(t) for r >= r_b."""
    if radius <= base_radius:
        return 0.0
    t = math.sqrt((radius / base_radius) ** 2 - 1.0)
    return t - math.atan(t)


@dataclass(frozen=True)
class GearSpec:
    """Metric involute spur gear specification (external or internal ring)."""

    teeth: int
    module: float
    pressure_angle_deg: float = 20.0
    backlash_ratio: float = 0.04
    internal: bool = False

    def __post_init__(self) -> None:
        if self.teeth < 6:
            raise ValueError(f"teeth must be >= 6, got {self.teeth}")
        if self.module <= 0.0:
            raise ValueError(f"module must be > 0, got {self.module}")

    @property
    def pressure_angle_rad(self) -> float:
        return math.radians(self.pressure_angle_deg)

    @property
    def pitch_radius(self) -> float:
        return 0.5 * self.module * self.teeth

    @property
    def base_radius(self) -> float:
        return self.pitch_radius * math.cos(self.pressure_angle_rad)

    @property
    def addendum(self) -> float:
        # Internal gear inner tip uses 0.90*m for safe base-circle clearance.
        return 0.90 * self.module if self.internal else 1.0 * self.module

    @property
    def dedendum(self) -> float:
        return 1.25 * self.module

    @property
    def tip_radius(self) -> float:
        return (self.pitch_radius - self.addendum) if self.internal else (self.pitch_radius + self.addendum)

    @property
    def root_radius(self) -> float:
        return (self.pitch_radius + self.dedendum) if self.internal else (self.pitch_radius - self.dedendum)


def involute_gear_profile_2d(spec: GearSpec, *, points_per_flank: int = 8) -> np.ndarray:
    """Generate ordered CCW 2D contour (N, 2) for an external gear or internal ring inner boundary.

    Convention:
    - External gear (`internal=False`): Tooth #0 is centered on +X (angle 0).
    - Internal ring (`internal=True`): Space #0 is centered on +X (angle 0).
    """
    z = spec.teeth
    pitch_step = 2.0 * math.pi / z
    inv_alpha = math.tan(spec.pressure_angle_rad) - spec.pressure_angle_rad
    r_b = spec.base_radius

    if not spec.internal:
        r_root = spec.root_radius
        r_tip = spec.tip_radius
        r_start = max(r_root, r_b)
        half_pitch_angle = (math.pi / (2.0 * z)) * (1.0 - spec.backlash_ratio)
        flank_base = half_pitch_angle + inv_alpha

        rs = np.linspace(r_start, r_tip, int(points_per_flank))
        psis = np.array([_involute_angle(float(r), r_b) for r in rs], dtype=np.float64)

        # Single tooth centered at angle 0, ordered CCW
        pts_one: list[tuple[float, float]] = []
        # Midpoint of space before tooth 0
        pts_one.append((r_root, -0.5 * pitch_step))
        if r_root < r_b:
            pts_one.append((r_root, -flank_base))
        # Right flank ascending from r_start to r_tip
        for r, psi in zip(rs, psis):
            pts_one.append((float(r), -flank_base + float(psi)))
        # Tip center point for crisp crown
        pts_one.append((r_tip, 0.0))
        # Left flank descending from r_tip to r_start
        for r, psi in zip(rs[::-1], psis[::-1]):
            pts_one.append((float(r), flank_base - float(psi)))
        if r_root < r_b:
            pts_one.append((r_root, flank_base))
    else:
        # Internal ring: Space #0 centered at angle 0 (r_tip < r_p < r_root)
        r_tip = max(spec.tip_radius, r_b + 1e-6)
        r_root = spec.root_radius
        half_space_angle = (math.pi / (2.0 * z)) * (1.0 + spec.backlash_ratio)
        flank_base = half_space_angle + inv_alpha

        rs = np.linspace(r_tip, r_root, int(points_per_flank))
        psis = np.array([_involute_angle(float(r), r_b) for r in rs], dtype=np.float64)

        # Ordered CCW around ring bore: tooth before space -> right wall outward -> root -> left wall inward
        pts_one = []
        pts_one.append((r_tip, -0.5 * pitch_step))
        # Right wall of Space #0 ascending from r_tip to r_root
        for r, psi in zip(rs, psis):
            pts_one.append((float(r), -flank_base + float(psi)))
        # Outer root midpoint of Space #0
        pts_one.append((r_root, 0.0))
        # Left wall of Space #0 descending from r_root to r_tip
        for r, psi in zip(rs[::-1], psis[::-1]):
            pts_one.append((float(r), flank_base - float(psi)))

    one_r = np.array([p[0] for p in pts_one], dtype=np.float64)
    one_a = np.array([p[1] for p in pts_one], dtype=np.float64)

    all_xy: list[np.ndarray] = []
    for k in range(z):
        ang = one_a + k * pitch_step
        xy = np.column_stack((one_r * np.cos(ang), one_r * np.sin(ang)))
        all_xy.append(xy)
    return np.vstack(all_xy)


@dataclass(frozen=True)
class PlanetaryStageSpec:
    """Validated epicyclic planetary gear stage specification (fixed ring, sun input, carrier output)."""

    module: float
    sun_teeth: int
    planet_teeth: int
    ring_teeth: int
    planet_count: int
    face_width: float
    pressure_angle_deg: float = 20.0
    backlash_ratio: float = 0.045

    def __post_init__(self) -> None:
        if self.module <= 0.0 or self.face_width <= 0.0:
            raise ValueError("module and face_width must be positive")
        if self.planet_count < 2:
            raise ValueError(f"planet_count must be >= 2, got {self.planet_count}")
        if self.sun_teeth < 17 or self.planet_teeth < 17:
            raise ValueError(
                f"Standard 20-deg involute gears require teeth >= 17 to prevent undercut "
                f"(got sun={self.sun_teeth}, planet={self.planet_teeth})"
            )
        expected_ring = self.sun_teeth + 2 * self.planet_teeth
        if self.ring_teeth != expected_ring:
            raise ValueError(
                f"ring_teeth ({self.ring_teeth}) must equal sun_teeth + 2*planet_teeth ({expected_ring})"
            )
        if (self.sun_teeth + self.ring_teeth) % self.planet_count != 0:
            raise ValueError(
                f"Equal-spacing assembly condition violated: (sun_teeth + ring_teeth) = "
                f"{self.sun_teeth + self.ring_teeth} is not divisible by planet_count={self.planet_count}"
            )
        # Adjacent planet tip clearance condition
        r_tip_p = self.planet_spec.tip_radius
        max_allowed = self.center_distance * math.sin(math.pi / self.planet_count)
        if r_tip_p >= max_allowed - 0.15 * self.module:
            raise ValueError(
                f"Adjacent planet clearance violated: planet tip radius {r_tip_p:.5f} >= "
                f"allowed {max_allowed:.5f} for planet_count={self.planet_count}"
            )

    @property
    def sun_spec(self) -> GearSpec:
        return GearSpec(
            teeth=self.sun_teeth,
            module=self.module,
            pressure_angle_deg=self.pressure_angle_deg,
            backlash_ratio=self.backlash_ratio,
            internal=False,
        )

    @property
    def planet_spec(self) -> GearSpec:
        return GearSpec(
            teeth=self.planet_teeth,
            module=self.module,
            pressure_angle_deg=self.pressure_angle_deg,
            backlash_ratio=self.backlash_ratio,
            internal=False,
        )

    @property
    def ring_spec(self) -> GearSpec:
        return GearSpec(
            teeth=self.ring_teeth,
            module=self.module,
            pressure_angle_deg=self.pressure_angle_deg,
            backlash_ratio=self.backlash_ratio,
            internal=True,
        )

    @property
    def ratio(self) -> float:
        """Transmission ratio omega_sun / omega_carrier for fixed ring gear."""
        return 1.0 + (self.ring_teeth / self.sun_teeth)

    @property
    def center_distance(self) -> float:
        """Radial distance from central axis to each planet pin."""
        return 0.5 * self.module * (self.sun_teeth + self.planet_teeth)

    def carrier_turns(self, sun_turns: float) -> float:
        return float(sun_turns) / self.ratio

    def planet_rel_turns(self, sun_turns: float) -> float:
        """Planet turns relative to rotating carrier frame."""
        return -(self.ring_teeth / self.planet_teeth) * self.carrier_turns(sun_turns)

    def planet_phase_offset(self, planet_index: int) -> float:
        """Exact initial local Z-rotation of planet_index relative to radial ray psi_k."""
        psi = 2.0 * math.pi * planet_index / self.planet_count
        return (self.sun_teeth * psi + (self.planet_teeth - 1) * math.pi) / self.planet_teeth

    def ring_phase_offset(self) -> float:
        """Exact fixed ring gear Z-rotation aligning ring tooth spaces with all planets."""
        return ((self.planet_teeth - 1) * math.pi) / self.ring_teeth


def _transform_2d(pts: np.ndarray, center: tuple[float, float], angle: float) -> np.ndarray:
    ca, sa = math.cos(angle), math.sin(angle)
    rot = np.array([[ca, -sa], [sa, ca]], dtype=np.float64)
    return pts @ rot.T + np.array([center[0], center[1]], dtype=np.float64)


def _points_inside_polygon(points: np.ndarray, poly: np.ndarray) -> np.ndarray:
    """Vectorized ray-casting point-in-polygon check for 2D points against closed polygon poly."""
    px = points[:, 0:1]
    py = points[:, 1:2]
    x1 = poly[:, 0]
    y1 = poly[:, 1]
    x2 = np.roll(x1, -1)
    y2 = np.roll(y1, -1)

    cond_y = (y1 > py) != (y2 > py)
    denom = np.where(np.abs(y2 - y1) < 1e-12, 1e-12, y2 - y1)
    x_int = x1 + (py - y1) * (x2 - x1) / denom
    crossings = np.sum(cond_y & (px < x_int), axis=1)
    return (crossings % 2) == 1


def check_gear_pair_interference(
    spec_a: GearSpec,
    pos_a: tuple[float, float],
    angle_a: float,
    spec_b: GearSpec,
    pos_b: tuple[float, float],
    angle_b: float,
    *,
    points_per_flank: int = 8,
    margin: float = 1e-5,
) -> bool:
    """Return True if mating 2D gear outlines interpenetrate beyond margin.

    Handles both external-external (sun-planet) and internal-external (ring-planet) pairs.
    """
    prof_a = involute_gear_profile_2d(spec_a, points_per_flank=points_per_flank)
    prof_b = involute_gear_profile_2d(spec_b, points_per_flank=points_per_flank)
    poly_a = _transform_2d(prof_a, pos_a, angle_a)
    poly_b = _transform_2d(prof_b, pos_b, angle_b)

    if not spec_a.internal and not spec_b.internal:
        # External-External: no vertex of B may lie inside A (and vice versa)
        # Filter to interaction zone first for speed
        dist_b = np.hypot(poly_b[:, 0] - pos_a[0], poly_b[:, 1] - pos_a[1])
        cand_b = poly_b[dist_b < spec_a.tip_radius - margin]
        if len(cand_b) > 0 and np.any(_points_inside_polygon(cand_b, poly_a)):
            return True

        dist_a = np.hypot(poly_a[:, 0] - pos_b[0], poly_a[:, 1] - pos_b[1])
        cand_a = poly_a[dist_a < spec_b.tip_radius - margin]
        if len(cand_a) > 0 and np.any(_points_inside_polygon(cand_a, poly_b)):
            return True
        return False

    # Internal-External: solid material of internal gear is OUTSIDE its inner contour.
    # Therefore every vertex of the external planet must lie strictly INSIDE the internal contour.
    if spec_a.internal and not spec_b.internal:
        ring_poly, ring_center, ring_spec = poly_a, pos_a, spec_a
        ext_poly = poly_b
    elif spec_b.internal and not spec_a.internal:
        ring_poly, ring_center, ring_spec = poly_b, pos_b, spec_b
        ext_poly = poly_a
    else:
        raise ValueError("Cannot mesh two internal ring gears directly")

    dist_ext = np.hypot(ext_poly[:, 0] - ring_center[0], ext_poly[:, 1] - ring_center[1])
    cand = ext_poly[dist_ext > ring_spec.tip_radius + margin]
    if len(cand) == 0:
        return False
    inside_bore = _points_inside_polygon(cand, ring_poly)
    return bool(np.any(~inside_bore))


def hub_collar_z_ranges(face_width: float, hub_width: float) -> list[tuple[float, float]]:
    """Return non-overlapping protruding hub Z ranges outside [-face_width/2, +face_width/2]."""
    half_f = float(face_width) * 0.5
    half_h = float(hub_width) * 0.5
    if half_h <= half_f + 1e-6:
        return []
    return [(-half_h, -half_f), (half_f, half_h)]


def build_spur_gear_mesh(
    name: str,
    spec: GearSpec,
    *,
    face_width: float,
    bore_radius: float,
    hub_radius: float | None = None,
    hub_width: float | None = None,
    bevel: float = 0.0005,
    points_per_flank: int = 7,
    collection: Any,
    location: Vec3 = (0.0, 0.0, 0.0),
    rotation: Vec3 = (0.0, 0.0, 0.0),
    material: Any = None,
) -> Any:
    """Build a local-origin-centered 3D involute external spur gear with bore and optional hub."""
    import bmesh  # type: ignore[import-not-found]

    if spec.internal:
        raise ValueError("Use build_internal_ring_mesh for internal ring gears")
    profile = involute_gear_profile_2d(spec, points_per_flank=points_per_flank)
    n = len(profile)
    half_h = float(face_width) * 0.5
    r_bore = float(bore_radius)

    bm = bmesh.new()
    outer_bot: list[Any] = []
    outer_top: list[Any] = []
    inner_bot: list[Any] = []
    inner_top: list[Any] = []

    for x, y in profile:
        ang = math.atan2(float(y), float(x))
        ca, sa = math.cos(ang), math.sin(ang)
        outer_bot.append(bm.verts.new((float(x), float(y), -half_h)))
        outer_top.append(bm.verts.new((float(x), float(y), half_h)))
        inner_bot.append(bm.verts.new((r_bore * ca, r_bore * sa, -half_h)))
        inner_top.append(bm.verts.new((r_bore * ca, r_bore * sa, half_h)))

    for i in range(n):
        nxt = (i + 1) % n
        bm.faces.new((outer_bot[i], outer_bot[nxt], outer_top[nxt], outer_top[i]))
        bm.faces.new((inner_top[i], inner_top[nxt], inner_bot[nxt], inner_bot[i]))
        bm.faces.new((inner_top[i], outer_top[i], outer_top[nxt], inner_top[nxt]))
        bm.faces.new((outer_bot[i], inner_bot[i], inner_bot[nxt], outer_bot[nxt]))

    if hub_radius is not None and hub_width is not None:
        r_hub = float(hub_radius)
        segs = 36
        for z_lo, z_hi in hub_collar_z_ranges(face_width, hub_width):
            hb_in_b, hb_in_t, hb_out_b, hb_out_t = [], [], [], []
            for i in range(segs):
                a = 2.0 * math.pi * i / segs
                ca, sa = math.cos(a), math.sin(a)
                hb_in_b.append(bm.verts.new((r_bore * ca, r_bore * sa, z_lo)))
                hb_in_t.append(bm.verts.new((r_bore * ca, r_bore * sa, z_hi)))
                hb_out_b.append(bm.verts.new((r_hub * ca, r_hub * sa, z_lo)))
                hb_out_t.append(bm.verts.new((r_hub * ca, r_hub * sa, z_hi)))
            for i in range(segs):
                nxt = (i + 1) % segs
                bm.faces.new((hb_out_b[i], hb_out_b[nxt], hb_out_t[nxt], hb_out_t[i]))
                bm.faces.new((hb_in_t[i], hb_in_t[nxt], hb_in_b[nxt], hb_in_b[i]))
                bm.faces.new((hb_in_t[i], hb_out_t[i], hb_out_t[nxt], hb_in_t[nxt]))
                bm.faces.new((hb_out_b[i], hb_in_b[i], hb_in_b[nxt], hb_out_b[nxt]))

    if bevel > 0.0:
        cap_edges = [
            e
            for e in bm.edges
            if len(e.link_faces) == 2
            and abs(abs(e.verts[0].co.z) - half_h) < 1e-5
            and abs(e.verts[0].co.z - e.verts[1].co.z) < 1e-5
        ]
        if cap_edges:
            bmesh.ops.bevel(
                bm,
                geom=cap_edges,
                offset=min(float(bevel), face_width * 0.12),
                segments=1,
                affect="EDGES",
            )

    return create_mesh_object(
        name,
        bm,
        collection,
        material=material,
        location=location,
        rotation=rotation,
        smooth=True,
        edge_split_deg=34.0,
    )


def build_internal_ring_mesh(
    name: str,
    spec: GearSpec,
    *,
    outer_radius: float,
    face_width: float,
    cutaway_start_deg: float | None = None,
    cutaway_end_deg: float | None = None,
    points_per_flank: int = 6,
    collection: Any,
    location: Vec3 = (0.0, 0.0, 0.0),
    rotation: Vec3 = (0.0, 0.0, 0.0),
    material: Any = None,
) -> Any:
    """Build a local-origin-centered 3D internal ring gear with optional angular cutaway window."""
    import bmesh  # type: ignore[import-not-found]

    if not spec.internal:
        raise ValueError("build_internal_ring_mesh requires spec.internal=True")
    r_out = float(outer_radius)
    if r_out <= spec.root_radius + 0.001:
        raise ValueError(f"outer_radius ({r_out}) must exceed ring root_radius ({spec.root_radius})")

    profile = involute_gear_profile_2d(spec, points_per_flank=points_per_flank)
    angles_deg = np.degrees(np.arctan2(profile[:, 1], profile[:, 0])) % 360.0

    is_cutaway = cutaway_start_deg is not None and cutaway_end_deg is not None
    if is_cutaway:
        c0 = float(cutaway_start_deg) % 360.0
        c1 = float(cutaway_end_deg) % 360.0

        def _in_cutaway(deg: float) -> bool:
            if c0 < c1:
                return c0 <= deg <= c1
            return deg >= c0 or deg <= c1

        # Reorder contour so it starts right after c1 and ends right before c0
        keep_mask = np.array([not _in_cutaway(float(d)) for d in angles_deg], dtype=bool)
        # Find transition False -> True to start continuous kept arc
        n_all = len(profile)
        start_idx = 0
        for i in range(n_all):
            if keep_mask[i] and not keep_mask[(i - 1) % n_all]:
                start_idx = i
                break
        ordered: list[tuple[float, float]] = []
        for offset in range(n_all):
            idx = (start_idx + offset) % n_all
            if keep_mask[idx]:
                ordered.append((float(profile[idx, 0]), float(profile[idx, 1])))
        kept = np.array(ordered, dtype=np.float64)
    else:
        kept = profile

    n = len(kept)
    half_h = float(face_width) * 0.5
    bm = bmesh.new()
    in_bot, in_top, out_bot, out_top = [], [], [], []
    for x, y in kept:
        ang = math.atan2(float(y), float(x))
        ca, sa = math.cos(ang), math.sin(ang)
        in_bot.append(bm.verts.new((float(x), float(y), -half_h)))
        in_top.append(bm.verts.new((float(x), float(y), half_h)))
        out_bot.append(bm.verts.new((r_out * ca, r_out * sa, -half_h)))
        out_top.append(bm.verts.new((r_out * ca, r_out * sa, half_h)))

    pair_count = (n - 1) if is_cutaway else n
    for i in range(pair_count):
        nxt = (i + 1) % n
        bm.faces.new((out_bot[i], out_bot[nxt], out_top[nxt], out_top[i]))
        bm.faces.new((in_top[i], in_top[nxt], in_bot[nxt], in_bot[i]))
        bm.faces.new((in_top[i], out_top[i], out_top[nxt], in_top[nxt]))
        bm.faces.new((out_bot[i], in_bot[i], in_bot[nxt], out_bot[nxt]))

    if is_cutaway:
        bm.faces.new((in_bot[0], out_bot[0], out_top[0], in_top[0]))
        bm.faces.new((out_bot[-1], in_bot[-1], in_top[-1], out_top[-1]))

    return create_mesh_object(
        name,
        bm,
        collection,
        material=material,
        location=location,
        rotation=rotation,
        smooth=True,
        edge_split_deg=34.0,
    )
