"""Pure-NumPy phased-array electromagnetic solver and standalone-playable Blender 3D field builders."""

from __future__ import annotations

import colorsys
import math
from dataclasses import dataclass
from typing import Any

import numpy as np

from bkit.geometry import Vec3
from bkit.materials import phase_bar_shader, plasma_field_shader
from bkit.mesh import add_beveled_box, create_mesh_object, set_smooth
from bkit.safe_bpy import require_bpy, set_action_interpolation


@dataclass(frozen=True)
class PhasedArraySpec:
    """Planar M x N phased-array antenna specification."""

    nx: int = 8
    ny: int = 8
    spacing_lambda: float = 0.5
    taper: str = "cosine"
    r_min: float = 0.035
    r_max: float = 0.36
    db_floor: float = -28.0

    def __post_init__(self) -> None:
        if self.nx < 2 or self.ny < 2:
            raise ValueError("nx and ny must be >= 2")
        if self.spacing_lambda <= 0.0:
            raise ValueError("spacing_lambda must be > 0")
        if self.r_max <= self.r_min or self.r_min <= 0.0:
            raise ValueError("Expected 0 < r_min < r_max")


def _taper_weights_1d(n: int, mode: str) -> np.ndarray:
    if mode == "uniform":
        return np.ones(n, dtype=np.float64)
    if mode == "cosine":
        idx = np.arange(n, dtype=np.float64)
        return 0.35 + 0.65 * np.sin(math.pi * (idx + 0.5) / n)
    raise ValueError(f"Unsupported taper mode: {mode!r}")


def steering_trajectory(
    frame: int,
    total_frames: int = 120,
    *,
    max_theta_deg: float = 36.0,
) -> tuple[float, float]:
    """Return seamless periodic steering direction (theta0_rad, phi0_rad) for a 3D figure-8 scan.

    Passes smoothly through broadside (theta0=0) and sweeps up to max_theta_deg across all quadrants.
    Exact periodicity holds: steering_trajectory(1, N) == steering_trajectory(N + 1, N).
    """
    u = float(frame - 1) / float(max(total_frames, 1))
    t = 2.0 * math.pi * u
    # Normalized figure-8 in direction-cosine (u_x, u_y) plane:
    # max(sqrt(cos(t)^2 + 0.5*sin(2t)^2)) = sqrt(9/8) = 1.0606601717798212
    sin_max = math.sin(math.radians(float(max_theta_deg)))
    norm = math.sqrt(9.0 / 8.0)
    sx = (sin_max / norm) * math.cos(t)
    sy = (sin_max / norm) * (math.sqrt(0.5) * math.sin(2.0 * t))
    rho = min(math.hypot(sx, sy), 0.999999)
    theta0 = math.asin(rho)
    phi0 = math.atan2(sy, sx) % (2.0 * math.pi)
    return (theta0, phi0)


def compute_element_phases(
    spec: PhasedArraySpec,
    theta0: float,
    phi0: float,
) -> np.ndarray:
    """Compute progressive element phase shifts beta_{mn} in [0, 2*pi) for shape (nx, ny)."""
    mx = np.arange(spec.nx, dtype=np.float64) - 0.5 * (spec.nx - 1)
    my = np.arange(spec.ny, dtype=np.float64) - 0.5 * (spec.ny - 1)
    gx, gy = np.meshgrid(mx, my, indexing="ij")
    ux0 = math.sin(theta0) * math.cos(phi0)
    uy0 = math.sin(theta0) * math.sin(phi0)
    phases = -2.0 * math.pi * spec.spacing_lambda * (gx * ux0 + gy * uy0)
    return np.mod(phases, 2.0 * math.pi)


def compute_array_factor_grid(
    spec: PhasedArraySpec,
    theta: np.ndarray,
    phi: np.ndarray,
    theta0: float,
    phi0: float,
) -> np.ndarray:
    """Evaluate normalized power pattern |AF(theta, phi)|^2 in [0, 1] via separable NumPy sums."""
    sin_th = np.sin(theta)
    ux = sin_th * np.cos(phi) - math.sin(theta0) * math.cos(phi0)
    uy = sin_th * np.sin(phi) - math.sin(theta0) * math.sin(phi0)

    wx = _taper_weights_1d(spec.nx, spec.taper)
    wy = _taper_weights_1d(spec.ny, spec.taper)
    wx = wx / np.sum(wx)
    wy = wy / np.sum(wy)

    mx = np.arange(spec.nx, dtype=np.float64) - 0.5 * (spec.nx - 1)
    my = np.arange(spec.ny, dtype=np.float64) - 0.5 * (spec.ny - 1)

    kd = 2.0 * math.pi * spec.spacing_lambda
    af_x = np.sum(wx * np.exp(1j * kd * ux[..., None] * mx), axis=-1)
    af_y = np.sum(wy * np.exp(1j * kd * uy[..., None] * my), axis=-1)

    # Element pattern cos(theta)^0.65 gently attenuates horizon grazing artifacts
    elem_factor = np.power(np.clip(np.cos(theta), 0.0, 1.0), 0.65)
    power = np.abs(af_x * af_y) ** 2 * (elem_factor**2)
    peak = float(np.max(power))
    if peak > 1e-12:
        power = power / peak
    return np.clip(np.nan_to_num(power, nan=0.0, posinf=1.0, neginf=0.0), 0.0, 1.0)


def lobe_vertices_from_gain(
    theta: np.ndarray,
    phi: np.ndarray,
    power_norm: np.ndarray,
    *,
    r_min: float,
    r_max: float,
    db_floor: float = -28.0,
) -> np.ndarray:
    """Convert spherical angles and normalized power into 3D Cartesian lobe coordinates (N, 3)."""
    p_safe = np.maximum(power_norm, 10.0 ** (db_floor / 10.0))
    db = 10.0 * np.log10(p_safe)
    # Map [db_floor, 0 dB] -> [0, 1] with crisp sidelobe sculpting
    norm = np.clip((db - db_floor) / abs(db_floor), 0.0, 1.0)
    radii = float(r_min) + (float(r_max) - float(r_min)) * np.power(norm, 0.92)

    sin_th = np.sin(theta)
    x = radii * sin_th * np.cos(phi)
    y = radii * sin_th * np.sin(phi)
    z = radii * np.cos(theta)
    return np.column_stack((x.ravel(), y.ravel(), z.ravel())).astype(np.float64)


def _hemisphere_grid(n_theta: int, n_phi: int) -> tuple[np.ndarray, np.ndarray]:
    # Tiny zenith epsilon avoids degenerate zero-area pole normals while staying visually closed
    thetas = np.linspace(1e-3, math.pi * 0.5, int(n_theta))
    phis = np.linspace(0.0, 2.0 * math.pi, int(n_phi), endpoint=False)
    return np.meshgrid(thetas, phis, indexing="ij")


def build_radiation_lobe_shapekeys(
    name: str,
    spec: PhasedArraySpec,
    collection: Any,
    *,
    n_theta: int = 52,
    n_phi: int = 96,
    frame_start: int = 1,
    frame_end: int = 120,
    step: int = 2,
    max_theta_deg: float = 36.0,
    location: Vec3 = (0.0, 0.0, 0.0),
    material: Any = None,
) -> Any:
    """Build a standalone-playable 3D radiation lobe mesh driven by sequential Blender Shape Keys."""
    bpy = require_bpy()

    th_grid, ph_grid = _hemisphere_grid(n_theta, n_phi)
    total_frames = frame_end - frame_start + 1

    # Compute base frame vertices
    th0, ph0 = steering_trajectory(frame_start, total_frames=total_frames, max_theta_deg=max_theta_deg)
    p0 = compute_array_factor_grid(spec, th_grid, ph_grid, th0, ph0)
    base_verts = lobe_vertices_from_gain(
        th_grid,
        ph_grid,
        p0,
        r_min=spec.r_min,
        r_max=spec.r_max,
        db_floor=spec.db_floor,
    )

    # Build quad faces over (n_theta, n_phi) cylinder-like hemisphere grid
    faces: list[tuple[int, int, int, int]] = []
    for i in range(n_theta - 1):
        row0 = i * n_phi
        row1 = (i + 1) * n_phi
        for j in range(n_phi):
            jn = (j + 1) % n_phi
            faces.append((row0 + j, row1 + j, row1 + jn, row0 + jn))

    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(base_verts.tolist(), [], faces)
    mesh.update()

    obj = bpy.data.objects.new(name, mesh)
    obj.location = (float(location[0]), float(location[1]), float(location[2]))
    collection.objects.link(obj)

    mat = material or plasma_field_shader(r_min=spec.r_min, r_max=spec.r_max)
    obj.data.materials.append(mat)
    set_smooth(obj, auto_edge_split_deg=None)

    # Basis shape key
    obj.shape_key_add(name="Basis", from_mix=False)
    obj.data.shape_keys.use_relative = True

    sample_frames = list(range(frame_start, frame_end + 1, max(1, int(step))))
    closure_frame = frame_end + 1
    if sample_frames[-1] != closure_frame:
        sample_frames.append(closure_frame)

    keys: list[Any] = []
    for f in sample_frames:
        tf, pf = steering_trajectory(f, total_frames=total_frames, max_theta_deg=max_theta_deg)
        pwr = compute_array_factor_grid(spec, th_grid, ph_grid, tf, pf)
        verts = lobe_vertices_from_gain(
            th_grid,
            ph_grid,
            pwr,
            r_min=spec.r_min,
            r_max=spec.r_max,
            db_floor=spec.db_floor,
        )
        sk = obj.shape_key_add(name=f"F_{f:03d}", from_mix=False)
        sk.data.foreach_set("co", verts.astype(np.float32).ravel())
        sk.value = 0.0
        keys.append(sk)

    # Keyframe triangular cross-fade hat per sampled Shape Key for linear frame-to-frame interpolation
    for idx, (f, sk) in enumerate(zip(sample_frames, keys)):
        if idx > 0:
            sk.value = 0.0
            sk.keyframe_insert(data_path="value", frame=int(sample_frames[idx - 1]))
        sk.value = 1.0
        sk.keyframe_insert(data_path="value", frame=int(f))
        if idx + 1 < len(sample_frames):
            sk.value = 0.0
            sk.keyframe_insert(data_path="value", frame=int(sample_frames[idx + 1]))

    set_action_interpolation(obj.data.shape_keys, "LINEAR")

    # Smooth subdivision for glass-smooth Cycles lobe silhouette
    sub = obj.modifiers.new("LobeSmoothSubsurf", type="SUBSURF")
    sub.levels = 1
    sub.render_levels = 1
    return obj


def phase_bar_center_z(origin_z: float, base_height: float, scale_z: float) -> float:
    """Return center Z of a centered box bar so its bottom remains flush at origin_z for any scale_z."""
    return float(origin_z) + 0.5 * float(base_height) * float(scale_z)


def wavefront_frame_list(frame_start: int, frame_end: int) -> list[int]:
    """Return per-frame list [frame_start .. frame_end + 1] preventing wrap-crossing backward lerp."""
    return list(range(int(frame_start), int(frame_end) + 2))


def _direction_to_euler_z(theta: float, phi: float) -> tuple[float, float, float]:
    from mathutils import Vector  # type: ignore[import-not-found]

    vec = Vector((math.sin(theta) * math.cos(phi), math.sin(theta) * math.sin(phi), math.cos(theta)))
    eul = vec.to_track_quat("Z", "Y").to_euler("XYZ")
    return (float(eul.x), float(eul.y), float(eul.z))


def _create_wavefront_ring_mesh(
    name: str,
    *,
    radius: float,
    tube_radius: float,
    collection: Any,
    material: Any,
) -> Any:
    """Create a sleek thin curved EM wavefront ring centered at local origin in XY plane."""
    import bmesh  # type: ignore[import-not-found]

    bm = bmesh.new()
    segs = 48
    ring_segs = 10
    rings: list[list[Any]] = []
    for i in range(segs):
        a = 2.0 * math.pi * i / segs
        ca, sa = math.cos(a), math.sin(a)
        ring: list[Any] = []
        for j in range(ring_segs):
            b = 2.0 * math.pi * j / ring_segs
            r_local = float(radius) + float(tube_radius) * math.cos(b)
            z_local = float(tube_radius) * math.sin(b)
            ring.append(bm.verts.new((r_local * ca, r_local * sa, z_local)))
        rings.append(ring)
    for i in range(segs):
        inxt = (i + 1) % segs
        for j in range(ring_segs):
            jnxt = (j + 1) % ring_segs
            bm.faces.new((rings[i][j], rings[inxt][j], rings[inxt][jnxt], rings[i][jnxt]))
    return create_mesh_object(name, bm, collection, material=material, smooth=True, edge_split_deg=None)


def build_wavefront_rig(
    name_prefix: str,
    spec: PhasedArraySpec,
    collection: Any,
    *,
    origin: Vec3 = (0.0, 0.0, 0.0),
    frame_start: int = 1,
    frame_end: int = 120,
    max_theta_deg: float = 36.0,
    shell_count: int = 5,
    material: Any = None,
) -> dict[str, Any]:
    """Build a standalone-playable beam-aim pivot with travelling EM wavefront rings and target reticle."""
    bpy = require_bpy()
    total_frames = frame_end - frame_start + 1

    pivot = bpy.data.objects.new(f"{name_prefix}_BeamPivot", None)
    pivot.empty_display_type = "SINGLE_ARROW"
    pivot.empty_display_size = 0.06
    pivot.location = (float(origin[0]), float(origin[1]), float(origin[2]))
    collection.objects.link(pivot)

    frames = wavefront_frame_list(frame_start, frame_end)
    for f in frames[::2] if frames[-1] in frames[::2] else [*frames[::2], frames[-1]]:
        th, ph = steering_trajectory(f, total_frames=total_frames, max_theta_deg=max_theta_deg)
        pivot.rotation_euler = _direction_to_euler_z(th, ph)
        pivot.keyframe_insert(data_path="rotation_euler", frame=int(f))
    set_action_interpolation(pivot, "LINEAR")

    mat = material or phase_bar_shader(f"{name_prefix}_WaveMat", emission_strength=2.6)

    # Travelling concentric wavefront rings launching out along local +Z
    shells: list[Any] = []
    cycles_per_loop = 3  # 3 full wave cycles per 120 frames -> exact loop closure!
    z_start = spec.r_max * 0.48
    z_end = spec.r_max * 1.12

    for k in range(int(shell_count)):
        shell = _create_wavefront_ring_mesh(
            f"{name_prefix}_Wave_{k}",
            radius=0.042,
            tube_radius=0.00125,
            collection=collection,
            material=mat,
        )
        shell.parent = pivot
        phase0 = k / float(shell_count)
        for f in frames:
            u = float(f - frame_start) / float(total_frames)
            p = (u * cycles_per_loop + phase0) % 1.0
            z_pos = z_start + (z_end - z_start) * p
            rad_scale = 0.58 + 1.45 * p
            # Smooth envelope fading completely to zero at launch & wrap boundaries
            fade = math.sin(math.pi * p) ** 1.4
            shell.location = (0.0, 0.0, z_pos)
            shell.scale = (rad_scale, rad_scale, 1.0)
            shell.color = (0.04 * fade, 0.72 * fade, 1.0 * fade, 1.0)
            shell.keyframe_insert(data_path="location", index=2, frame=int(f))
            shell.keyframe_insert(data_path="scale", frame=int(f))
            shell.keyframe_insert(data_path="color", frame=int(f))
        set_action_interpolation(shell, "LINEAR")
        shells.append(shell)

    # Floating target reticle ring tracking the far-field peak along local +Z
    reticle = _create_wavefront_ring_mesh(
        f"{name_prefix}_TargetReticle",
        radius=0.028,
        tube_radius=0.0018,
        collection=collection,
        material=mat,
    )
    reticle.parent = pivot
    reticle.location = (0.0, 0.0, spec.r_max * 1.10)
    reticle.color = (1.0, 0.14, 0.45, 1.0)

    return {"pivot": pivot, "shells": shells, "reticle": reticle}


def build_phase_pillars(
    name_prefix: str,
    spec: PhasedArraySpec,
    collection: Any,
    *,
    origin: Vec3 = (0.0, 0.0, 0.0),
    pitch_m: float = 0.022,
    frame_start: int = 1,
    frame_end: int = 120,
    step: int = 3,
    max_theta_deg: float = 36.0,
    material: Any = None,
) -> list[Any]:
    """Build 64 live phase-shifter indicator bars animated via standalone scale & obj.color F-Curves."""
    mat = material or phase_bar_shader(f"{name_prefix}_Mat", emission_strength=2.1)
    total_frames = frame_end - frame_start + 1
    ox, oy, oz = float(origin[0]), float(origin[1]), float(origin[2])

    bar_w = pitch_m * 0.24
    bar_h_base = 0.012
    bars: list[Any] = []
    bar_grid: list[list[Any]] = []
    for ix in range(spec.nx):
        row: list[Any] = []
        for iy in range(spec.ny):
            px = ox + (ix - 0.5 * (spec.nx - 1)) * pitch_m
            py = oy + (iy - 0.5 * (spec.ny - 1)) * pitch_m
            bar = add_beveled_box(
                f"{name_prefix}_{ix}_{iy}",
                (bar_w, bar_w, bar_h_base),
                collection,
                location=(px, py, oz + bar_h_base * 0.5),
                material=mat,
                bevel=0.0004,
            )
            row.append(bar)
            bars.append(bar)
        bar_grid.append(row)

    frames = list(range(frame_start, frame_end + 1, max(1, int(step))))
    closure_frame = frame_end + 1
    if frames[-1] != closure_frame:
        frames.append(closure_frame)

    for f in frames:
        th, ph = steering_trajectory(f, total_frames=total_frames, max_theta_deg=max_theta_deg)
        phases = compute_element_phases(spec, th, ph)
        for ix in range(spec.nx):
            for iy in range(spec.ny):
                bar = bar_grid[ix][iy]
                phase_norm = float(phases[ix, iy]) / (2.0 * math.pi)
                # Map phase [0, 1) cleanly to height and cyclic cyan->blue->magenta->gold hue
                h_scale = 0.35 + 1.35 * (0.5 + 0.5 * math.sin(float(phases[ix, iy])))
                hue = (0.52 + 0.48 * phase_norm) % 1.0
                r, g, b = colorsys.hsv_to_rgb(hue, 0.85, 1.0)
                bar.location[2] = phase_bar_center_z(oz, bar_h_base, h_scale)
                bar.scale = (1.0, 1.0, h_scale)
                bar.color = (r, g, b, 1.0)
                bar.keyframe_insert(data_path="location", index=2, frame=int(f))
                bar.keyframe_insert(data_path="scale", index=2, frame=int(f))
                bar.keyframe_insert(data_path="color", frame=int(f))

    for bar in bars:
        set_action_interpolation(bar, "LINEAR")
    return bars
