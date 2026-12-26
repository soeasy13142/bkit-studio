<div align="center">

# bkit-studio

**Code-Driven Blender 4.2–5.3 Engineering Studio · Pure-NumPy Mechanics & EM Solvers × Cycles OptiX × CLI & MCP**

[简体中文](./README.md) | **English**

[![Release: v1.0.0](https://img.shields.io/badge/Release-v1.0.0-2ea44f.svg)](https://github.com/soeasy13142/bkit-studio/releases/tag/v1.0.0)
[![CI](https://github.com/soeasy13142/bkit-studio/actions/workflows/ci.yml/badge.svg)](https://github.com/soeasy13142/bkit-studio/actions/workflows/ci.yml)
[![Blender: 4.2 LTS – 5.3.1](https://img.shields.io/badge/Blender-4.2%20LTS%20%E2%80%93%205.3.1-EA7600.svg)](https://www.blender.org/)
[![Tests: 34/34 pytest](https://img.shields.io/badge/Offline%20Tests-34%2F34%20Passed-brightgreen.svg)](./tests/)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](./LICENSE)

<br />

<table>
  <tr>
    <td width="50%" align="center">
      <img src="./docs/media/planetary_gearbox_loop.webp" alt="Precision Two-Stage 16:1 Planetary Gearbox 120-Frame Seamless Cycles OptiX Loop" width="100%" /><br />
      <sub><b>Flagship 1 · Precision Two-Stage Planetary Gearbox (16:1)</b><br />Zero-undercut involute meshing (<code>0/504</code> interferences) → staged explosion &amp; 3D callouts → smooth reassembly</sub>
    </td>
    <td width="50%" align="center">
      <img src="./docs/media/phased_array_loop.webp" alt="8x8 Phased Array Electromagnetic Beamforming 120-Frame 3D Steering Loop" width="100%" /><br />
      <sub><b>Flagship 2 · 8×8 Phased-Array EM Beamforming (±36°)</b><br />Vectorized NumPy <code>|AF(θ,φ)|²</code> → <code>62</code> standalone Shape Keys + <code>64</code>-channel live phase matrix</sub>
    </td>
  </tr>
</table>

<sub>Every mesh, PBR/plasma shader node, animation curve, and Cycles OptiX render is generated <b>100% from Python + NumPy code</b> (zero manual modeling, zero paid external assets, zero Blender-side pip hacks).<br />👉 Download standalone <code>.blend</code> files from <a href="https://github.com/soeasy13142/bkit-studio/releases/tag/v1.0.0"><b>GitHub Release v1.0.0</b></a>, open in Blender, and press <b>Spacebar</b> for native playback with zero Python handlers.</sub>

</div>

---

## Engineering Highlights

`bkit-studio` turns **Blender 4.2 LTS – 5.3+** into an **offline-tested, CLI-reproducible, MCP hot-reloadable** 3D engineering pipeline that cleanly decouples mathematical/physical solvers from Blender scene synthesis and rendering:

- **Zero-Interference Involute Mechanics ([`bkit.mech`](./src/bkit/mech.py))**: Pure-NumPy 20° zero-undercut (`Z ≥ 17`) external/internal involute gear profiles with automatic concentric, equal-spacing, and adjacent-clearance checks; full-phase 2D ray-casting audit verifies **`0 / 504` tooth interferences**.
- **Physical Phased-Array EM & Native Baking ([`bkit.fields`](./src/bkit/fields.py))**: Separable complex-exponential NumPy solver for 8×8 array factor `|AF(θ,φ)|²`, achieving **`0.18°–0.67°`** main-lobe pointing accuracy across a ±36° periodic Lissajous scan; baked into **`62` standalone Shape Keys** + a `14`-node Object-space radial plasma shader for script-free native playback.
- **Cross-Version Blender 4.2–5.3 Core ([`bkit.safe_bpy`](./src/bkit/safe_bpy.py))**: Unified support for Blender 4.x `action.fcurves` and 5.x Slotted Actions, VSE `strips`, locale-safe `node.type` shader lookups, and Cycles `OPTIX → CUDA → CPU` + `AgX` automatic fallback.
- **Spatial QA & Dual-Mode Workflow ([`bkit.spatial`](./src/bkit/spatial.py) · [`bkit.cli`](./src/bkit/cli.py))**: Enforces metric (`1 BU = 1 m`) Z-up coordinates with automated world-space AABB grounding and overlap audits; the exact same `SceneSpec` drives both **headless CLI builds/renders** and **live `mcp-for-blender` hot-reload**.
- **Zero-Blender Offline Test Suite & CI ([`tests/`](./tests/))**: Math solvers, spatial auditing, explosion curves, and 4.x/5.x action compatibility run completely offline — **`34 / 34 pytest` passing**, zero `ruff` warnings, green GitHub Actions CI.

---

## Flagship Showcases & Live Verification

### 1. Precision Two-Stage Planetary Gearbox (16:1)

[`scenes/planetary_gearbox/build.py`](./scenes/planetary_gearbox/build.py) · [120-Frame HD MP4](./docs/media/planetary_gearbox_loop.mp4)

Stepped two-stage industrial reducer pairing a high-speed `m = 3.8 mm` Stage 1 (3 planets) with a high-torque `m = 4.6 mm` Stage 2 (4 brass planets), `18 / 18 / 54` tooth geometry, **`16:1`** total ratio, and **`0 / 504`** verified tooth interferences. Housed inside a 120° refractive acrylic cutaway shell with deep-groove bearings and M6/M8 fasteners, driven by a `120`-frame loop featuring `ExplodeRig` four-stage explosion and `CalloutRig` 3D engineering callouts.

<table>
  <tr>
    <td width="50%" align="center">
      <img src="./docs/media/planetary_gearbox_closed.webp" alt="Planetary Gearbox Closed Cutaway View (2K Cycles OptiX)" width="100%" /><br />
      <sub><b>Closed Cutaway Meshing (2K Cycles OptiX · 160 spp)</b></sub>
    </td>
    <td width="50%" align="center">
      <img src="./docs/media/planetary_gearbox_exploded.webp" alt="Planetary Gearbox Four-Stage Explosion and 3D Callouts (2K Cycles OptiX)" width="100%" /><br />
      <sub><b>Four-Stage Explosion + 3D Callouts (2K Cycles OptiX · 160 spp)</b></sub>
    </td>
  </tr>
</table>

### 2. 8×8 Phased-Array Electromagnetic Beamforming

[`scenes/phased_array/build.py`](./scenes/phased_array/build.py) · [120-Frame HD MP4](./docs/media/phased_array_loop.mp4)

`8×8` immersion-gold microstrip patch array (`d = 0.5λ`, Rogers 4350B substrate, 8 gold-plated SMA ports, M6 optical breadboard) driving **64 live phase-shift pillars** and **5 propagating wavefront rings**. The 3D holographic main/side-lobe envelope is baked into **`62` sequential Shape Keys**, tracking a ±36° Lissajous sweep with **`0.18°–0.67°`** main-lobe pointing error.

<table>
  <tr>
    <td width="50%" align="center">
      <img src="./docs/media/phased_array_hero.webp" alt="8x8 Phased Array EM Beamforming 2K Cycles OptiX Hero Render" width="100%" /><br />
      <sub><b>2K Cycles OptiX Hero Render (160 spp · Frame 22)</b></sub>
    </td>
    <td width="50%" align="center">
      <img src="./docs/media/phased_array_beam_sweep.webp" alt="8x8 Phased Array 4-Keyframe 3D Lissajous Beam Sweep Verification" width="100%" /><br />
      <sub><b>4-Keyframe 3D Lissajous Sweep (F001 / F022 / F060 / F090)</b></sub>
    </td>
  </tr>
</table>

### Native `.blend` Playback Verification (Blender 5.3.1 GUI)

All ready-to-play deliverables are published in [**GitHub Release `v1.0.0`**](https://github.com/soeasy13142/bkit-studio/releases/tag/v1.0.0) (`planetary_gearbox.blend` 826 KB · `phased_array.blend` 1.69 MB · `brass_orrery.blend` 224 KB) — double-click and press **Spacebar** for native playback with zero script dependencies:

<table>
  <tr>
    <td width="50%" align="center">
      <img src="./docs/media/blender_gui_planetary_gearbox.webp" alt="Blender 5.3.1 GUI Capture: Planetary Gearbox Exploded Assembly, Outliner, and 120-Frame Timeline" width="100%" /><br />
      <sub><b><code>planetary_gearbox.blend</code></b>: 6 structured collections + F-Curve explosion keyframes</sub>
    </td>
    <td width="50%" align="center">
      <img src="./docs/media/blender_gui_phased_array.webp" alt="Blender 5.3.1 GUI Capture: Phased Array 62 Shape Keys and 14-Node Radial Plasma Shader" width="100%" /><br />
      <sub><b><code>phased_array.blend</code></b>: <code>62</code> standalone Shape Keys + <code>14</code>-node radial plasma shader</sub>
    </td>
  </tr>
</table>

<details>
<summary><b>More Demos</b>: Four-Angle Multi-View Audits (<code>bkit.inspect</code>) &amp; Starter Scene <code>brass_orrery</code></summary>

<br />

<table>
  <tr>
    <td width="50%" align="center">
      <img src="./docs/media/planetary_gearbox_multiview.webp" alt="Planetary Gearbox Four-Angle Spatial Multi-View Audit" width="100%" /><br />
      <sub><b>Gearbox Multi-View QA</b> (Hero / Axial / Top / Rear)</sub>
    </td>
    <td width="50%" align="center">
      <img src="./docs/media/phased_array_multiview.webp" alt="8x8 Phased Array Four-Angle Spatial Multi-View Audit" width="100%" /><br />
      <sub><b>Phased Array Multi-View QA</b> (<code>Z=0</code> grounding / array symmetry / SMA ports)</sub>
    </td>
  </tr>
</table>

<p align="center">
  <img src="./docs/media/brass_orrery_hero.webp" alt="Brass Mechanical Orrery 1080p Cycles OptiX Render" width="84%" /><br />
  <sub><b>Starter Scene <code>brass_orrery</code></b> (<a href="./scenes/brass_orrery/build.py"><code>scenes/brass_orrery/build.py</code></a>): spatial grounding audit &amp; procedural orbital gearing example, rendered in <code>12 s</code> at 1080p Cycles OptiX (128 spp)</sub>
</p>

</details>

---

## L0–L3 Architecture

```mermaid
flowchart LR
    L0["L0 · Safety Core & Spatial QA<br/>safe_bpy · geometry · spatial<br/>runtime · inspect"] --> L1["L1 · Primitives, Shaders & Anim<br/>mesh · materials · studio<br/>anim (ExplodeRig / CalloutRig)"]
    L1 --> L2["L2 · Pure-NumPy Solvers<br/>mech · fields · procedural"]
    L2 --> L3["L3 · Registry, Render & CLI<br/>registry · render · cli"]
```

See [**Architecture Guide (`docs/architecture.md`)**](./docs/architecture.md) for full module boundaries, offline zero-`bpy` contracts, and scene authoring conventions.

---

## 30-Second Quick Start

- **Instant 3D Preview (No Setup)**: Download any `.blend` from [**GitHub Release `v1.0.0`**](https://github.com/soeasy13142/bkit-studio/releases/tag/v1.0.0), open in Blender 4.2–5.3+, and press **Spacebar**.
- **Run All 34 Offline Mechanical / EM / Spatial Tests (No Blender Required)**:

```bash
git clone https://github.com/soeasy13142/bkit-studio.git && cd bkit-studio
uv sync --locked
uv run ruff check src scenes tests && uv run pytest -v   # 34/34 PASSED
uv run bkit list
```

<details>
<summary>Expand Headless Blender Build, Cycles OptiX Render &amp; <code>mcp-for-blender</code> Hot-Reload Commands</summary>

```bash
# Probe local Blender version, bundled NumPy, and Cycles GPU backend (OPTIX / CUDA / CPU)
uv run bkit doctor

# Headless scene build + automated spatial audit + standalone .blend export
uv run bkit build planetary_gearbox --save-blend outputs/planetary_gearbox.blend
uv run bkit build phased_array --save-blend outputs/phased_array.blend

# Four-angle QA / 2K poster / 120-frame loop render & GIF/MP4 packing
uv run bkit render planetary_gearbox --blend outputs/planetary_gearbox.blend --mode multiview --resolution 960x540 --samples 32
uv run bkit render planetary_gearbox --blend outputs/planetary_gearbox.blend --mode hero --resolution 2048x1152 --samples 160
uv run bkit render planetary_gearbox --blend outputs/planetary_gearbox.blend --mode anim --resolution 1280x720 --samples 48
uv run bkit pack-media planetary_gearbox --fps 24 --max-width 720 --mp4
```

**Live `mcp-for-blender` hot-reload** (see [`.mcp.json.example`](./.mcp.json.example) and [`docs/scene-workflow.md`](./docs/scene-workflow.md)):

```python
import sys
sys.path.insert(0, r"<PATH_TO_BKIT_STUDIO>/src")
sys.path.insert(0, r"<PATH_TO_BKIT_STUDIO>")
from bkit.runtime import run_scene
report = run_scene("scenes.planetary_gearbox.build")
```

</details>

---

## Documentation & License

- [**Architecture Guide**](./docs/architecture.md) — L0–L3 module breakdown, engineering contracts & scene registration
- [**Scene Workflow**](./docs/scene-workflow.md) — Headless CLI build/render pipeline & `mcp-for-blender` hot-reload guide
- [**Blender 4.2–5.3 Pitfalls**](./docs/bpy-pitfalls.md) — Field-tested cross-version API, locale & MCP lessons
- [**`AGENTS.md`**](./AGENTS.md) · [**`CHANGELOG.md`**](./CHANGELOG.md) · Licensed under [**MIT**](./LICENSE)
