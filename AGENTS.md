# AGENTS.md

This repository (**`bkit-studio`**) is a code-driven **Blender 4.2 LTS – 5.x engineering framework (`bkit`)** and reproducible cinematic showcase studio supporting both **headless CLI** and **`mcp-for-blender`** live iteration (Python 3.11+ syntax baseline).

## Standard Workflow (Verified at Every Step)

1. **Environment Probe**:
   - In live MCP sessions, call `get_addon_status` and `get_scene_info` **serially** (one `blender` MCP tool call per turn to avoid `WinError 10053` disconnects).
   - In headless CLI workflows, run `uv run bkit doctor` to verify Blender version, bundled NumPy, and Cycles GPU backend (`OPTIX` / `CUDA` / `CPU`).
2. **Code as Single Source of Truth (`scenes/<task>/build.py`)**:
   - Export `SCENE_SPEC: SceneSpec` and `build(...) -> dict[str, object]`.
   - For live MCP hot-reload:
     ```python
     import sys
     sys.path.insert(0, r"<path/to/bkit-studio>/src")
     sys.path.insert(0, r"<path/to/bkit-studio>")
     from bkit.runtime import run_scene
     report = run_scene("scenes.<task>.build")
     ```
   - For headless reproduction: `uv run bkit build <task> --save-blend outputs/<task>.blend`.
3. **Spatial & Kinematic Verification Loop**:
   - Use `bkit.spatial` (`normalize_size`, `ground_object`, `align_object`, `stack_object`) and run `spatial.audit_scene(...)` at the end of `build()` to confirm `ok == True` (no sinking, floating, or unexpected overlaps).
4. **Multi-View Visual Acceptance**:
   - Render diagnostic views (`uv run bkit render <task> --mode multiview` or MCP `look` with `bkit.inspect.frame_bounds_camera_positions`) across hero, side, top, and back angles before running full Cycles production renders.

## Engineering Guardrails

- **Units & Coordinates**: Strict metric (`1 BU = 1 m`) and Z-up; initialize scenes with `safe_bpy.reset_scene(configure_metric=True)`. Build `bmesh` meshes around local `(0, 0, 0)` and place world coordinates on `obj.location`.
- **Blender 4.2–5.x & Locale Safety**:
  - Look up shader nodes by `node.type` (never localized `.name`).
  - Switch render engines via `safe_bpy.set_render_engine` / `safe_bpy.configure_cycles_optix`; probe enums via `safe_bpy.get_enum_identifiers`.
  - Update keyframe interpolation via `safe_bpy.set_action_interpolation` (handles Blender 4.x `action.fcurves` and Blender 5.x Slotted Actions).
  - Runtime dependencies in `src/bkit/` are restricted to Python 3.11+ standard library, `numpy` (bundled in Blender), and lazily imported `bpy`/`bmesh`/`mathutils`.
- **Checkpoints & Cost Boundaries**:
  - Call `safe_bpy.save_checkpoint("<slug>")` before destructive live-session edits.
  - Confirm with the user before invoking paid/credit-consuming generation tools (`generate_3d`, `generate_image`, `generate_video`).
- **Offline Verification**: After editing `src/bkit/` or `scenes/`, run `uv run ruff check src scenes tests` and `uv run pytest -v`.

## Reference Docs

- [docs/architecture.md](docs/architecture.md) — L0–L3 architecture & extension seams.
- [docs/bpy-pitfalls.md](docs/bpy-pitfalls.md) — Blender 4.2–5.x API & MCP pitfalls.
- [docs/scene-workflow.md](docs/scene-workflow.md) — Dual-mode CLI + MCP workflow.
