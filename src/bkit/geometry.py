"""Pure-Python 3D bounding-box geometry, layout math, and scene audit utilities."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable, Literal, Mapping, Sequence

Vec3 = tuple[float, float, float]
AxisAlign = Literal["min", "center", "max"]


@dataclass(frozen=True)
class AABB:
    """Axis-aligned bounding box in Z-up metric world coordinates."""

    min_pt: Vec3
    max_pt: Vec3

    def __post_init__(self) -> None:
        if len(self.min_pt) != 3 or len(self.max_pt) != 3:
            raise ValueError("AABB bounds must be 3D vectors")
        min_clean = (float(self.min_pt[0]), float(self.min_pt[1]), float(self.min_pt[2]))
        max_clean = (float(self.max_pt[0]), float(self.max_pt[1]), float(self.max_pt[2]))
        for i, (lo, hi) in enumerate(zip(min_clean, max_clean)):
            if lo > hi:
                raise ValueError(f"AABB min_pt[{i}] ({lo}) > max_pt[{i}] ({hi})")
        object.__setattr__(self, "min_pt", min_clean)
        object.__setattr__(self, "max_pt", max_clean)

    @property
    def size(self) -> Vec3:
        """Return (dx, dy, dz) dimensions."""
        return (
            self.max_pt[0] - self.min_pt[0],
            self.max_pt[1] - self.min_pt[1],
            self.max_pt[2] - self.min_pt[2],
        )

    @property
    def center(self) -> Vec3:
        """Return the geometric center (cx, cy, cz)."""
        return (
            0.5 * (self.min_pt[0] + self.max_pt[0]),
            0.5 * (self.min_pt[1] + self.max_pt[1]),
            0.5 * (self.min_pt[2] + self.max_pt[2]),
        )

    @property
    def volume(self) -> float:
        """Return the bounding box volume."""
        dx, dy, dz = self.size
        return dx * dy * dz

    @property
    def max_extent(self) -> float:
        """Return the largest dimension across X, Y, and Z."""
        return max(self.size)

    @classmethod
    def from_points(cls, points: Iterable[Vec3]) -> AABB:
        """Construct an AABB enclosing an iterable of 3D points."""
        pts = list(points)
        if not pts:
            raise ValueError("Cannot construct AABB from empty points")
        xs = [float(p[0]) for p in pts]
        ys = [float(p[1]) for p in pts]
        zs = [float(p[2]) for p in pts]
        return cls(
            min_pt=(min(xs), min(ys), min(zs)),
            max_pt=(max(xs), max(ys), max(zs)),
        )

    def translated(self, delta: Vec3) -> AABB:
        """Return a new AABB shifted by delta."""
        dx, dy, dz = float(delta[0]), float(delta[1]), float(delta[2])
        return AABB(
            min_pt=(self.min_pt[0] + dx, self.min_pt[1] + dy, self.min_pt[2] + dz),
            max_pt=(self.max_pt[0] + dx, self.max_pt[1] + dy, self.max_pt[2] + dz),
        )

    def expanded(self, margin: float) -> AABB:
        """Return a new AABB expanded (or shrunk if negative) by margin on all sides."""
        m = float(margin)
        return AABB(
            min_pt=(self.min_pt[0] - m, self.min_pt[1] - m, self.min_pt[2] - m),
            max_pt=(self.max_pt[0] + m, self.max_pt[1] + m, self.max_pt[2] + m),
        )

    def intersection(self, other: AABB) -> AABB | None:
        """Return the overlapping AABB, or None if separated on any axis."""
        lo = (
            max(self.min_pt[0], other.min_pt[0]),
            max(self.min_pt[1], other.min_pt[1]),
            max(self.min_pt[2], other.min_pt[2]),
        )
        hi = (
            min(self.max_pt[0], other.max_pt[0]),
            min(self.max_pt[1], other.max_pt[1]),
            min(self.max_pt[2], other.max_pt[2]),
        )
        if any(lo[i] >= hi[i] for i in range(3)):
            return None
        return AABB(min_pt=lo, max_pt=hi)

    def overlap_volume(self, other: AABB, tolerance: float = 1e-5) -> float:
        """Return the overlap volume if every axis penetrates beyond tolerance, else 0.0."""
        inter = self.intersection(other)
        if inter is None:
            return 0.0
        if any(ext <= tolerance for ext in inter.size):
            return 0.0
        return inter.volume

    def is_overlapping(self, other: AABB, tolerance: float = 1e-4) -> bool:
        """Return True iff all three axes overlap strictly more than tolerance."""
        return self.overlap_volume(other, tolerance=tolerance) > 0.0

    def to_dict(self) -> dict[str, list[float]]:
        """Serialize bounds, size, and center as JSON-friendly lists."""
        return {
            "min": list(self.min_pt),
            "max": list(self.max_pt),
            "size": list(self.size),
            "center": list(self.center),
        }


def ground_offset_z(box: AABB, target_z: float = 0.0) -> float:
    """Return the delta-Z needed to place the bottom of box at target_z."""
    return float(target_z) - box.min_pt[2]


def _axis_coord(box: AABB, axis: int, mode: AxisAlign) -> float:
    if mode == "min":
        return box.min_pt[axis]
    if mode == "max":
        return box.max_pt[axis]
    if mode == "center":
        return box.center[axis]
    raise ValueError(f"Unsupported alignment mode: {mode!r}")


def align_offset(
    mover: AABB,
    reference: AABB,
    *,
    x: AxisAlign | None = None,
    y: AxisAlign | None = None,
    z: AxisAlign | None = None,
) -> Vec3:
    """Return the (dx, dy, dz) offset to align mover to reference on specified axes."""
    dx = _axis_coord(reference, 0, x) - _axis_coord(mover, 0, x) if x is not None else 0.0
    dy = _axis_coord(reference, 1, y) - _axis_coord(mover, 1, y) if y is not None else 0.0
    dz = _axis_coord(reference, 2, z) - _axis_coord(mover, 2, z) if z is not None else 0.0
    return (dx, dy, dz)


def stack_offset(
    mover: AABB,
    support: AABB,
    gap: float = 0.0,
    align_xy: bool = False,
) -> Vec3:
    """Return the (dx, dy, dz) offset to place mover on top of support."""
    dz = (support.max_pt[2] + float(gap)) - mover.min_pt[2]
    if not align_xy:
        return (0.0, 0.0, dz)
    dx = support.center[0] - mover.center[0]
    dy = support.center[1] - mover.center[1]
    return (dx, dy, dz)


def uniform_scale_factor(
    box: AABB,
    target_size: float,
    axis: Literal["max", "x", "y", "z"] = "max",
) -> float:
    """Compute a uniform scale multiplier so the chosen extent matches target_size."""
    target = float(target_size)
    if target <= 0.0:
        raise ValueError(f"target_size must be positive, got {target_size}")
    axis_map = {"x": box.size[0], "y": box.size[1], "z": box.size[2], "max": box.max_extent}
    if axis not in axis_map:
        raise ValueError(f"Unsupported axis: {axis!r}")
    current = axis_map[axis]
    if current <= 0.0:
        raise ValueError(f"Cannot scale degenerate bounding box along axis {axis!r} (extent={current})")
    return target / current


def detect_overlaps(
    boxes: Mapping[str, AABB],
    *,
    tolerance: float = 1e-3,
    ignore_pairs: Iterable[tuple[str, str]] = (),
) -> list[dict[str, object]]:
    """Find all overlapping object pairs whose penetration exceeds tolerance on every axis."""
    ignored = {tuple(sorted((str(a), str(b)))) for a, b in ignore_pairs}
    names = sorted(boxes.keys())
    overlaps: list[dict[str, object]] = []
    for i, name_a in enumerate(names):
        box_a = boxes[name_a]
        for name_b in names[i + 1 :]:
            if (name_a, name_b) in ignored:
                continue
            inter = box_a.intersection(boxes[name_b])
            if inter is None:
                continue
            penetration = inter.size
            if any(p <= tolerance for p in penetration):
                continue
            overlaps.append(
                {
                    "a": name_a,
                    "b": name_b,
                    "penetration": [round(p, 6) for p in penetration],
                    "overlap_volume": round(inter.volume, 8),
                }
            )
    return overlaps


def audit_bounds(
    boxes: Mapping[str, AABB],
    *,
    floor_z: float = 0.0,
    floor_tolerance: float = 1e-3,
    overlap_tolerance: float = 1e-3,
    min_extent: float = 1e-4,
    max_extent: float = 500.0,
    ground_names: Iterable[str] | None = None,
    ignore_overlap_pairs: Iterable[tuple[str, str]] = (),
) -> dict[str, object]:
    """Audit named AABBs for sinking, floating, overlaps, and abnormal scale."""
    ground_set = set(ground_names) if ground_names is not None else None
    sinking: list[dict[str, object]] = []
    floating: list[dict[str, object]] = []
    abnormal_scale: list[dict[str, object]] = []

    for name in sorted(boxes.keys()):
        box = boxes[name]
        extent = box.max_extent
        if extent < min_extent:
            abnormal_scale.append({"name": name, "reason": "too_small", "max_extent": round(extent, 6)})
        elif extent > max_extent:
            abnormal_scale.append({"name": name, "reason": "too_large", "max_extent": round(extent, 6)})

        if ground_set is not None and name not in ground_set:
            continue

        min_z = box.min_pt[2]
        if min_z < floor_z - floor_tolerance:
            sinking.append({"name": name, "min_z": round(min_z, 6), "delta_z": round(floor_z - min_z, 6)})
        elif min_z > floor_z + floor_tolerance:
            floating.append({"name": name, "min_z": round(min_z, 6), "gap_z": round(min_z - floor_z, 6)})

    overlaps = detect_overlaps(
        boxes,
        tolerance=overlap_tolerance,
        ignore_pairs=ignore_overlap_pairs,
    )

    if ground_set is not None:
        ok = not (floating or sinking or overlaps or abnormal_scale)
    else:
        ok = not (sinking or overlaps or abnormal_scale)

    return {
        "ok": ok,
        "floor_z": floor_z,
        "sinking": sinking,
        "floating": floating,
        "overlaps": overlaps,
        "abnormal_scale": abnormal_scale,
    }


def frame_bounds_camera_positions(
    box: AABB,
    *,
    views: Sequence[str] = ("hero", "front", "side", "top", "back"),
    distance_factor: float = 2.4,
) -> dict[str, dict[str, list[float]]]:
    """Compute camera locations and look-at targets around box.center for multi-view inspection."""
    cx, cy, cz = box.center
    dist = max(box.max_extent, 0.25) * float(distance_factor)
    offsets: dict[str, Vec3] = {
        "hero": (0.85 * dist, -1.0 * dist, 0.65 * dist),
        "front": (0.0, -dist, 0.15 * dist),
        "back": (0.0, dist, 0.15 * dist),
        "side": (dist, 0.0, 0.15 * dist),
        "left": (-dist, 0.0, 0.15 * dist),
        "top": (0.0, -0.05 * dist, dist * 1.25),
        "isometric": (0.75 * dist, -0.75 * dist, 0.75 * dist),
    }

    result: dict[str, dict[str, list[float]]] = {}
    for view in views:
        if view not in offsets:
            raise ValueError(f"Unknown view {view!r}; supported views: {sorted(offsets)}")
        ox, oy, oz = offsets[view]
        result[view] = {
            "location": [round(cx + ox, 4), round(cy + oy, 4), round(cz + oz, 4)],
            "target": [round(cx, 4), round(cy, 4), round(cz, 4)],
        }
    return result
