# `bkit-studio`

> **Code-driven Blender 4.2 – 5.x engineering framework, AI Agent/MCP workflow kit, and cinematic 3D showcase studio.**

[English](README.md) | [简体中文](README.zh-CN.md)

[![CI](https://github.com/soeasy13142/bkit-studio/actions/workflows/ci.yml/badge.svg)](https://github.com/soeasy13142/bkit-studio/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Blender](https://img.shields.io/badge/Blender-4.2%20LTS%20%E2%80%93%205.3-orange.svg)](https://www.blender.org/)
[![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB.svg)](https://www.python.org/)

**`bkit-studio`** turns Blender into a reproducible, unit-tested Python + NumPy engineering studio. Every showcase below is generated **100% from code**—zero manual modeling, zero external paid assets, zero Blender-side pip hacks—and plays standalone when you open the generated `.blend` file in Blender.

---

## Flagship Showcases (Cycles OptiX Rendered)

### 1. Precision Two-Stage Planetary Gearbox (`16:1`) — Exact Involute Meshing & Exploded View

A stepped high-torque industrial planetary reducer (`Stage 1: m=3.8 mm, Z=18/18/54, 3× planets, 4:1` → `Stage 2: m=4.6 mm, Z=18/18/54, 4× brass planets, 4:1`; total `16:1`), built from exact zero-undercut $20^\circ$ involute profiles mathematically verified for zero tooth interference across rotation, housed in a $120^\circ$ cutaway titanium casing with refractive optical acrylic canopy, deep-groove ball bearings, M6 socket bolts, staged axial+radial explosion (`ExplodeRig`), and camera-aligned 3D engineering callouts (`CalloutRig`).

| Closed Cutaway Meshing (2K Cycles OptiX) | Staged Exploded View & 3D Callouts (2K Cycles OptiX) |
| :---: | :---: |
| ![Planetary Gearbox Closed](docs/media/planetary_gearbox_closed.png) | ![Planetary Gearbox Exploded](docs/media/planetary_gearbox_exploded.png) |

<p align="center">
  <img src="docs/media/planetary_gearbox_loop.gif" alt="Planetary Gearbox 120-Frame Seamless Loop" width="760" />
  <br />
  <em>120-frame @ 24fps seamless loop (Cycles OptiX): precision meshing → staged explosion + 3D callouts → smooth reassembly.</em>
</p>

---

### 2. 3D Phased Array Electromagnetic Beamforming (`8×8`) — Live Array-Factor Physics

An $8 \times 8$ immersion-gold microstrip patch antenna array (`d = 0.5λ`) mounted on dark Rogers high-frequency laminate with gold SMA coaxial RF ports, recessed M6 optical breadboard, 64-channel live phase-shifter telemetry pillars, and a holographic 3D radiation pattern $|AF(\theta,\phi)|^2$ solved in vectorized NumPy. All 120 frames bake cleanly into native Blender **Shape Keys + Object-space radial plasma shader + F-Curve wavefronts**, enabling standalone playback with zero Python handlers.

| 3D Radiation Lobe & RF Hardware (2K Cycles OptiX) | 120-Frame Electronic Beam Steering Loop |
| :---: | :---: |
| ![Phased Array Hero](docs/media/phased_array_hero.png) | ![Phased Array Loop](docs/media/phased_array_loop.gif) |

---

## Why `bkit-studio`?

| Problem in Blender Python | How `bkit-studio` Solves It |
| :--- | :--- |
| **Brittle one-off scripts** | Scenes live as registered `SceneSpec` modules (`scenes/<name>/build.py`) reproducible via one CLI command or MCP hot-reload. |
| **Floating / clipping / broken scale** | Pure-Python world AABB math (`bkit.geometry` / `bkit.spatial`) enforces metric units (`1 BU = 1 m`), grounding, alignment, and automated `audit_scene()` health checks. |
| **Blender 4.2 → 5.3 & locale breaks** | `bkit.safe_bpy` looks up shaders strictly by `node.type`, probes `bl_rna` enums dynamically, handles Blender 5.x Slotted Actions, and auto-configures Cycles `OPTIX → CUDA → CPU` + `AgX`. |
| **Untestable 3D engineering math** | Pure-NumPy solvers (`bkit.mech`, `bkit.fields`, `bkit.anim`) run offline in `pytest` CI—verifying involute tooth clearance, planetary assembly equations, and phased-array beam peak accuracy without launching Blender. |
| **External pip dependency hell** | Runtime uses only Python stdlib + Blender's bundled `numpy` + lazy-imported `bpy`. |

---

## Architecture (`src/bkit/`)

```mermaid
flowchart LR
    L0["L0 Core Safety & Spatial\n(safe_bpy, geometry, spatial, runtime, inspect)"]
    L1["L1 Studio & Animation\n(mesh, materials, studio, anim: ExplodeRig + CalloutRig)"]
    L2["L2 Domain Solvers (NumPy)\n(mech, fields, procedural protocol)"]
    L3["L3 Registry & CLI\n(registry, render, cli)"]

    L0 --> L1 --> L2 --> L3
```

See [docs/architecture.md](docs/architecture.md) for full module contracts and extension patterns.

---

## Quickstart

### Prerequisites
- **Blender 4.2 LTS – 5.3+** (standard install or Steam; GPU optional—Cycles falls back `OPTIX → CUDA → CPU`).
- **`uv`** (Python 3.11+).

### 1. Install & Verify Offline Suite

```bash
git clone https://github.com/soeasy13142/bkit-studio.git
cd bkit-studio
uv sync
uv run pytest -v
uv run bkit doctor
uv run bkit list
```

### 2. Build & Render Any Scene Headlessly (One Command)

```bash
# Build + spatial audit + save standalone-playable .blend
uv run bkit build planetary_gearbox --save-blend outputs/planetary_gearbox.blend
uv run bkit build phased_array --save-blend outputs/phased_array.blend

# Render 2K Cycles OptiX hero stills
uv run bkit render planetary_gearbox --blend outputs/planetary_gearbox.blend --mode hero --resolution 2048x1152 --samples 160
uv run bkit render phased_array --blend outputs/phased_array.blend --mode hero --resolution 2048x1152 --samples 160

# Render 120-frame seamless animation & pack GIF/MP4
uv run bkit render planetary_gearbox --blend outputs/planetary_gearbox.blend --mode anim --resolution 1280x720 --samples 48
uv run bkit pack-media planetary_gearbox --fps 24 --max-width 720 --mp4
```

### 3. Live Interactive Iteration with `mcp-for-blender`

`bkit-studio` doubles as a ready-to-use AI Agent engineering template ([AGENTS.md](AGENTS.md)):

```python
import sys
sys.path.insert(0, r"<path/to/bkit-studio>/src")
sys.path.insert(0, r"<path/to/bkit-studio>")

from bkit.runtime import run_scene
report = run_scene("scenes.planetary_gearbox.build")
```

---

## Registered Scenes

| Tier | Scene ID | Description |
| :--- | :--- | :--- |
| `flagship` | `planetary_gearbox` | Two-stage 16:1 involute planetary reducer with cutaway acrylic cover, staged explosion & 3D callouts |
| `flagship` | `phased_array` | 8×8 RF microstrip patch array with NumPy 3D radiation lobe Shape Keys, wavefronts & 64-ch phase matrix |
| `example` | `brass_orrery` | Starter animated brass mechanical orrery & architect's desk showcase |
| `template` | `_template` | Minimal `SceneSpec` starter template |

---

## Roadmap

- **Track 3 — Procedural Million-Poly Structures (`bkit.procedural`)**: Primitive/curve-driven brutalist research outposts, modular orbital space stations, and folded-city generators via instanced Geometry Nodes + Python compilers.
- **Audio-Reactive Ferrofluid Sculpture (`bkit.fields`)**: FFT audio spectrum-driven Rosensweig peak instability surface with dark-chrome iridescent thin-film shaders.
- **Skeleton Tourbillon & 6-Axis Robotic Sorting Cell (`bkit.mech`)**: Escapement kinematics & DH-parameter inverse kinematics built on `ExplodeRig` and `CalloutRig`.

---

## License

MIT License — see [LICENSE](LICENSE).
