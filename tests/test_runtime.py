"""Offline unit tests for bkit.runtime and offline import safety."""

from __future__ import annotations

import importlib
import sys
from pathlib import Path

import pytest

import bkit
from bkit import inspect as bkit_inspect
from bkit import runtime, safe_bpy, spatial


def test_find_repo_root_and_ensure_path() -> None:
    root = runtime.find_repo_root()
    assert (root / "pyproject.toml").is_file()

    returned = runtime.ensure_repo_on_path()
    assert returned == root
    assert str((root / "src").resolve()) in [str(Path(p).resolve()) for p in sys.path if p]

    # Calling a second time remains idempotent.
    before_count = len(sys.path)
    runtime.ensure_repo_on_path()
    assert len(sys.path) == before_count


def test_run_scene_hot_reloads_module(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    pkg_dir = tmp_path / "temp_scenes"
    pkg_dir.mkdir()
    (pkg_dir / "__init__.py").write_text("", encoding="utf-8")
    mod_file = pkg_dir / "sample_build.py"
    mod_file.write_text(
        "def build(multiplier=1):\n    return {'version': 1 * multiplier}\n",
        encoding="utf-8",
    )

    monkeypatch.syspath_prepend(str(tmp_path))
    try:
        first = runtime.run_scene("temp_scenes.sample_build", reload_bkit=False, multiplier=2)
        assert first == {"version": 2}

        mod_file.write_text(
            "def build(multiplier=1):\n    return {'version': 10 * multiplier}\n",
            encoding="utf-8",
        )
        importlib.invalidate_caches()

        second = runtime.run_scene("temp_scenes.sample_build", reload_bkit=False, multiplier=3)
        assert second == {"version": 30}
    finally:
        for name in list(sys.modules):
            if name == "temp_scenes" or name.startswith("temp_scenes."):
                sys.modules.pop(name, None)


def test_offline_import_safety_without_bpy() -> None:
    assert "AABB" in bkit.__all__
    assert hasattr(spatial, "audit_scene")
    assert hasattr(bkit_inspect, "scene_summary")

    if "bpy" not in sys.modules:
        with pytest.raises(RuntimeError, match="bpy is only available inside Blender"):
            safe_bpy.require_bpy()
