# Scene Engineering Workflow (`bkit-studio`)

This guide explains how to scaffold new scenes, iterate via headless CLI or `mcp-for-blender` hot-reload, validate spatial/kinematic health, and render production Cycles OptiX stills and animations.

## 1. Create a New Scene

Copy [scenes/_template/](../scenes/_template/) to `scenes/<task>/` (including `__init__.py` and `build.py`):

- Declare `SCENE_SPEC = SceneSpec(name="<task>", module="scenes.<task>.build", ...)` so `uv run bkit list` discovers it automatically.
- Keep the entry function signature `build(...) -> dict[str, object]`.
- Start with `safe_bpy.reset_scene(configure_metric=True)` so runs are idempotent.
- End with `spatial.audit_scene(...)` and return `{"ok": bool(audit["ok"]), ...}`.

## 2. Headless CLI Reproduction (Zero MCP Required)

```bash
uv run bkit doctor
uv run bkit list
uv run bkit build planetary_gearbox --save-blend outputs/planetary_gearbox.blend
uv run bkit render planetary_gearbox --blend outputs/planetary_gearbox.blend --mode hero --resolution 2048x1152 --samples 160
uv run bkit render planetary_gearbox --blend outputs/planetary_gearbox.blend --mode anim --resolution 1280x720 --samples 48
uv run bkit pack-media planetary_gearbox --fps 24 --max-width 720 --mp4
```

`bkit` automatically locates Blender from `BKIT_BLENDER_BIN`, `PATH`, Steam installation directories, and standard `Blender Foundation` paths.

## 3. Live Hot-Reload via `mcp-for-blender`

In `execute_blender_code`, run through `bkit.runtime.run_scene` so edits to `src/bkit/*.py` or `scenes/<task>/build.py` take effect without restarting Blender:

```python
import sys

sys.path.insert(0, r"<path/to/bkit-studio>/src")
sys.path.insert(0, r"<path/to/bkit-studio>")

from bkit.runtime import run_scene

report = run_scene("scenes.planetary_gearbox.build")
print(report)
```

## 4. Checkpoints & Multi-View Inspection

- Save timestamped `.blend` backups before risky live edits via `safe_bpy.save_checkpoint("before_refactor")` (written to gitignored `checkpoints/` with `copy=True`).
- Inspect multi-angle geometry via `uv run bkit render <task> --mode multiview` or `bkit.inspect.frame_bounds_camera_positions(box)` before running long production renders.
