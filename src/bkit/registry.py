"""SceneSpec metadata, scene discovery, and cross-platform Blender executable detection."""

from __future__ import annotations

import importlib
import importlib.util
import os
import shutil
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, Literal

from bkit.runtime import ensure_repo_on_path, find_repo_root

SceneTier = Literal["flagship", "example", "template"]


@dataclass(frozen=True)
class SceneSpec:
    """Declarative metadata exported by every registered bkit scene module."""

    name: str
    module: str
    title: str
    tier: SceneTier
    summary: str
    default_resolution: tuple[int, int] = (1920, 1080)
    default_samples: int = 128
    frame_start: int = 1
    frame_end: int = 120
    fps: int = 24
    hero_frames: tuple[int, ...] = (1,)
    multiview_frame: int = 1


def _default_blender_candidates() -> list[Path]:
    candidates: list[Path] = []
    if sys.platform.startswith("win"):
        steam_paths = [
            Path(r"C:\Program Files (x86)\Steam\steamapps\common\Blender\blender.exe"),
            Path(r"C:\Program Files\Steam\steamapps\common\Blender\blender.exe"),
            Path(r"D:\SteamLibrary\steamapps\common\Blender\blender.exe"),
        ]
        candidates.extend(steam_paths)
        for root_str in (r"C:\Program Files\Blender Foundation", r"D:\Program Files\Blender Foundation"):
            root = Path(root_str)
            if root.is_dir():
                found = sorted(root.glob("Blender */blender.exe"), reverse=True)
                candidates.extend(found)
    elif sys.platform == "darwin":
        candidates.extend(
            [
                Path("/Applications/Blender.app/Contents/MacOS/Blender"),
                (
                    Path.home()
                    / "Library/Application Support/Steam/steamapps/common/Blender"
                    / "Blender.app/Contents/MacOS/Blender"
                ),
            ]
        )
    else:
        candidates.extend(
            [
                Path("/usr/bin/blender"),
                Path("/usr/local/bin/blender"),
                Path("/snap/bin/blender"),
                Path.home() / ".local/share/Steam/steamapps/common/Blender/blender",
            ]
        )
    return candidates


def find_blender_executable(
    explicit: str | Path | None = None,
    *,
    extra_candidates: Iterable[str | Path] | None = None,
) -> Path | None:
    """Locate a Blender executable via explicit path, BKIT_BLENDER_BIN, PATH, or standard/Steam paths."""
    if explicit is not None:
        p = Path(explicit).expanduser()
        return p.resolve() if p.is_file() else None

    env_bin = os.environ.get("BKIT_BLENDER_BIN")
    if env_bin:
        p = Path(env_bin).expanduser()
        if p.is_file():
            return p.resolve()

    on_path = shutil.which("blender")
    if on_path:
        return Path(on_path).resolve()

    search_list: list[Path] = []
    if extra_candidates is not None:
        search_list.extend(Path(c).expanduser() for c in extra_candidates)
    else:
        search_list.extend(_default_blender_candidates())

    for cand in search_list:
        if cand.is_file():
            return cand.resolve()
    return None


def _load_scene_spec_from_file(
    build_file: Path,
    *,
    repo_root: Path,
    use_package_import: bool,
) -> SceneSpec | None:
    scene_dir = build_file.parent
    module_name = f"scenes.{scene_dir.name}.build"
    if use_package_import:
        ensure_repo_on_path(repo_root)
        mod = importlib.import_module(module_name)
    else:
        spec = importlib.util.spec_from_file_location(f"_bkit_disc_{scene_dir.name}", build_file)
        if spec is None or spec.loader is None:
            return None
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)

    scene_spec = getattr(mod, "SCENE_SPEC", None)
    if isinstance(scene_spec, SceneSpec):
        return scene_spec
    return None


def discover_scenes(
    *,
    scenes_root: str | Path | None = None,
    repo_root: str | Path | None = None,
) -> dict[str, SceneSpec]:
    """Discover all scenes under scenes/*/build.py that declare SCENE_SPEC (without importing bpy)."""
    root = find_repo_root(repo_root) if repo_root is None else Path(repo_root).resolve()
    s_root = Path(scenes_root).resolve() if scenes_root is not None else (root / "scenes")
    use_pkg = scenes_root is None

    discovered: dict[str, SceneSpec] = {}
    if not s_root.is_dir():
        return discovered

    for build_file in sorted(s_root.glob("*/build.py")):
        scene_spec = _load_scene_spec_from_file(build_file, repo_root=root, use_package_import=use_pkg)
        if scene_spec is not None:
            discovered[scene_spec.name] = scene_spec
    return discovered


def get_scene(name: str, *, repo_root: str | Path | None = None) -> SceneSpec:
    """Look up a registered SceneSpec by name, raising KeyError with available names if missing."""
    scenes = discover_scenes(repo_root=repo_root)
    if name not in scenes:
        available = ", ".join(sorted(scenes)) or "(none)"
        raise KeyError(f"Unknown scene {name!r}; available scenes: {available}")
    return scenes[name]
