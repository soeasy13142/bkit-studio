"""Runtime path bootstrap and safe module hot-reloading for Blender MCP sessions."""

from __future__ import annotations

import importlib
import sys
from pathlib import Path
from typing import Any, Iterable


def find_repo_root(start: str | Path | None = None) -> Path:
    """Walk upward from start (or this file) to locate the directory containing pyproject.toml."""
    origin = Path(start).resolve() if start is not None else Path(__file__).resolve()
    current = origin if origin.is_dir() else origin.parent
    for candidate in (current, *current.parents):
        if (candidate / "pyproject.toml").is_file():
            return candidate
    raise FileNotFoundError(f"Could not find pyproject.toml above {origin}")


def ensure_repo_on_path(repo_root: str | Path | None = None) -> Path:
    """Ensure <repo_root>/src and <repo_root> are on sys.path for imports."""
    root = find_repo_root(repo_root) if repo_root is None else Path(repo_root).resolve()
    src_dir = root / "src"
    existing = {str(Path(p).resolve()) for p in sys.path if p}

    # Insert root first, then src_dir so src_dir ends up at index 0.
    for path_entry in (root, src_dir):
        resolved = str(path_entry.resolve())
        if path_entry.exists() and resolved not in existing:
            sys.path.insert(0, str(path_entry))
            existing.add(resolved)
    return root


def reload_prefix(prefix: str = "bkit", *, exclude: Iterable[str] = ()) -> list[str]:
    """Reload loaded modules matching prefix deepest-first, returning reloaded module names."""
    excluded = set(exclude)
    targets = [
        name
        for name in sys.modules
        if (name == prefix or name.startswith(f"{prefix}.")) and name not in excluded
    ]
    # Reload submodules before package roots so re-exports pick up fresh symbols.
    targets.sort(key=lambda name: (-name.count("."), name))

    reloaded: list[str] = []
    for name in targets:
        module = sys.modules.get(name)
        if module is None:
            continue
        spec = getattr(module, "__spec__", None)
        if spec is None or getattr(spec, "loader", None) is None:
            continue
        importlib.reload(module)
        reloaded.append(name)
    return reloaded


def run_scene(
    scene_module: str,
    *,
    func_name: str = "build",
    reload_bkit: bool = True,
    repo_root: str | Path | None = None,
    **kwargs: Any,
) -> Any:
    """Ensure repo paths, hot-reload bkit and scene_module, and invoke func_name(**kwargs)."""
    ensure_repo_on_path(repo_root)
    if reload_bkit:
        # Never reload bkit.runtime while executing inside it.
        reload_prefix("bkit", exclude=("bkit.runtime",))

    if scene_module in sys.modules:
        module = importlib.reload(sys.modules[scene_module])
    else:
        module = importlib.import_module(scene_module)

    entry = getattr(module, func_name, None)
    if entry is None or not callable(entry):
        raise AttributeError(f"Module {scene_module!r} has no callable {func_name!r}")
    return entry(**kwargs)
