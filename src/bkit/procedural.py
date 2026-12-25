"""Extension seam for future Track 3 procedural million-poly structure generators."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Protocol, runtime_checkable


@dataclass(frozen=True)
class ProceduralSpec:
    """Configuration for primitive/curve-driven procedural structure growth (Roadmap v2)."""

    seed: int = 42
    target_poly_budget: int = 500_000
    instancing: bool = True


@runtime_checkable
class ProceduralGenerator(Protocol):
    """Protocol implemented by future procedural architecture / space-station generators."""

    def generate(
        self,
        input_objects: list[Any],
        *,
        spec: ProceduralSpec,
        collection: Any,
    ) -> dict[str, object]:
        """Grow procedural detail geometry from guide primitives or curves."""
        ...
