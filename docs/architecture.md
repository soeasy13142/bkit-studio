# `bkit-studio` Architecture Guide

`bkit-studio` separates offline-verifiable mathematical/physical modeling from Blender scene construction so complex 3D engineering projects remain modular, reproducible, and compatible across **Blender 4.2 LTS – 5.3+**.

## Layered Design (L0 – L3)

```mermaid
flowchart TB
    subgraph L3["L3 · Scene Registry, CLI & Media Pipeline"]
        CLI["bkit.cli (list / doctor / build / render / pack-media)"]
        REG["bkit.registry (SceneSpec & Blender auto-discovery)"]
        RND["bkit.render (Headless Cycles OptiX & VSE MP4)"]
    end

    subgraph L2["L2 · Domain Solvers (Pure NumPy + Blender Bridges)"]
        MECH["bkit.mech (Involute Gears & Planetary Kinematics)"]
        FIELDS["bkit.fields (Phased Array AF, Shape Keys & Wavefronts)"]
        PROC["bkit.procedural (Roadmap Track 3 Protocol)"]
    end

    subgraph L1["L1 · Studio, Materials & Animation Pipeline"]
        MESH["bkit.mesh (Local-origin Industrial bmesh Primitives)"]
        MAT["bkit.materials (node.type-safe PBR & Plasma Shaders)"]
        STD["bkit.studio (Dark Industrial & RF Breadboard Studios)"]
        ANIM["bkit.anim (Slotted Actions, ExplodeRig, CalloutRig)"]
    end

    subgraph L0["L0 · Core Safety & Spatial Engine"]
        SAFE["bkit.safe_bpy (Cycles OptiX/AgX, bl_rna, Checkpoints)"]
        GEO["bkit.geometry + bkit.spatial (World AABB & Overlap Audit)"]
        RT["bkit.runtime + bkit.inspect (MCP Hot-Reload & Framing)"]
    end

    CLI --> REG
    CLI --> RND
    RND --> SAFE
    MECH --> MESH
    FIELDS --> MESH
    FIELDS --> MAT
    ANIM --> SAFE
    ANIM --> MAT
    STD --> MESH
    STD --> MAT
    MESH --> SAFE
    MAT --> SAFE
    GEO --> RT
```

## Key Engineering Contracts

1. **Zero Blender Dependency for Pure Math & CI**:
   - `bkit.geometry`, `bkit.runtime`, `bkit.registry`, `bkit.mech` (involute profiles, planetary assembly/clearance validation, 2D interference checking), `bkit.fields` (array factor, phase steering, trajectory periodicity), and `bkit.anim` (explosion schedules & easing) all run under standard Python + NumPy without `bpy`.
   - Every Blender-dependent module lazily imports `bpy`/`bmesh`/`mathutils` inside functions.
2. **Standalone-Playable `.blend` Outputs**:
   - Mechanical motion, staged explosion, and callouts bake directly to standard F-Curves (`set_action_interpolation` handles both Blender 4.x `action.fcurves` and Blender 5.x Slotted Action `channelbag`s).
   - Dynamic 3D electromagnetic radiation lobes bake into sequential Blender **Shape Keys** paired with an Object-space radial-length plasma shader (`ShaderNodeTexCoord -> VectorMath(LENGTH) -> MapRange -> ColorRamp`), so opening any saved `.blend` in Blender GUI plays immediately with Spacebar—no Python frame handlers or external Alembic caches needed.
3. **Dual-Mode Execution (Headless CLI + Live MCP)**:
   - Headless CLI (`uv run bkit build/render <scene>`) auto-detects Blender (`BKIT_BLENDER_BIN`, `PATH`, Steam installs, and standard `Blender Foundation` directories).
   - Live interactive sessions with `mcp-for-blender` hot-reload both `bkit` and `scenes/<name>/build.py` via `bkit.runtime.run_scene`.

## Authoring a New Scene

1. Copy `scenes/_template/` to `scenes/<your_scene>/`.
2. Export `SCENE_SPEC = SceneSpec(name="<your_scene>", module="scenes.<your_scene>.build", ...)` and `build(...) -> dict[str, object]`.
3. End `build()` with `spatial.audit_scene(...)` returning `{"ok": bool(audit["ok"]), ...}`.
4. Run:
   ```bash
   uv run bkit list
   uv run bkit build <your_scene> --save-blend outputs/<your_scene>.blend
   uv run bkit render <your_scene> --mode multiview --resolution 960x540 --samples 32
   ```
