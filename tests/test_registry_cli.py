"""Offline unit tests for bkit.registry and bkit.cli."""

from __future__ import annotations

from pathlib import Path

import pytest

from bkit import cli, registry


def test_find_blender_executable_env_override_and_fallback(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    fake_blender = tmp_path / "blender.exe"
    fake_blender.write_text("stub", encoding="utf-8")

    monkeypatch.setenv("BKIT_BLENDER_BIN", str(fake_blender))
    found = registry.find_blender_executable()
    assert found == fake_blender.resolve()

    monkeypatch.delenv("BKIT_BLENDER_BIN", raising=False)
    monkeypatch.setattr("shutil.which", lambda _: None)
    missing = registry.find_blender_executable(extra_candidates=())
    assert missing is None or missing.is_file()


def test_discover_scenes_reads_scene_spec_without_bpy(tmp_path: Path) -> None:
    scenes_dir = tmp_path / "scenes"
    demo_dir = scenes_dir / "demo_unit"
    demo_dir.mkdir(parents=True)
    (scenes_dir / "__init__.py").write_text("", encoding="utf-8")
    (demo_dir / "__init__.py").write_text("", encoding="utf-8")
    (demo_dir / "build.py").write_text(
        "from bkit.registry import SceneSpec\n"
        "SCENE_SPEC = SceneSpec(\n"
        "    name='demo_unit',\n"
        "    module='scenes.demo_unit.build',\n"
        "    title='Demo Unit',\n"
        "    tier='example',\n"
        "    summary='Offline discovery test scene',\n"
        ")\n",
        encoding="utf-8",
    )

    found = registry.discover_scenes(scenes_root=scenes_dir, repo_root=tmp_path)
    assert "demo_unit" in found
    assert found["demo_unit"].title == "Demo Unit"
    assert found["demo_unit"].tier == "example"


def test_cli_list_returns_zero(capsys: pytest.CaptureFixture[str]) -> None:
    rc = cli.main(["list"])
    assert rc == 0
    out = capsys.readouterr().out
    assert "bkit-studio" in out.lower() or "scenes" in out.lower()
