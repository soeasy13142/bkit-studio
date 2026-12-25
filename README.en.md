<div align="center">

# bkit-studio

**Code-Driven Blender 4.2–5.3 Engineering Studio · NumPy Involute Mechanics & 8×8 Phased-Array EM × Cycles OptiX × CLI & MCP**

[简体中文](./README.md) | **English**

[![Release: v1.0.0](https://img.shields.io/badge/Release-v1.0.0-2ea44f.svg)](./CHANGELOG.md)
[![CI](https://github.com/soeasy13142/bkit-studio/actions/workflows/ci.yml/badge.svg)](https://github.com/soeasy13142/bkit-studio/actions/workflows/ci.yml)
[![Blender: 4.2 LTS – 5.3.1](https://img.shields.io/badge/Blender-4.2%20LTS%20%E2%80%93%205.3.1-EA7600.svg)](https://www.blender.org/)
[![Cycles: OptiX | AgX](https://img.shields.io/badge/Render-Cycles%20OptiX%20%7C%20AgX-0A66C2.svg)](./docs/architecture.md)
[![Tests: 34/34 pytest](https://img.shields.io/badge/Offline%20Tests-34%2F34%20Passed-brightgreen.svg)](./tests/)
[![Python: 3.11+](https://img.shields.io/badge/Python-3.11%2B-3776AB.svg)](./pyproject.toml)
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
      <sub><b>Flagship 2 · 8×8 Phased-Array EM Beamforming (±36°)</b><br />Vectorized NumPy <code>|AF(θ,φ)|²</code> → 62 standalone Shape Keys + 64-channel live phase matrix</sub>
    </td>
  </tr>
</table>

<sub>Every mesh, PBR/plasma shader node, animation curve, and render is generated <b>100% from Python + NumPy code</b> (zero manual modeling, zero paid external assets, zero Blender-side pip hacks). Open any built or released <code>.blend</code> in Blender and press Spacebar for <b>standalone native playback with zero Python handlers</b>.</sub>

</div>

---

## Overview

`bkit-studio` elevates **Blender 4.2 LTS – 5.3+** into a **unit-tested, CLI-reproducible, MCP hot-reloadable** engineering studio. Through a strictly decoupled **L0–L3 layered architecture**, pure mathematical & physical solvers (involute gear meshing, planar phased-array radiation patterns, world-space AABB spatial auditing) are separated from Blender geometry synthesis, shader graphs, and Cycles OptiX rendering.

Rather than brittle one-off scripts, every gear ratio, tooth clearance guarantee, RF main-lobe pointing accuracy, and Blender 4.x/5.x compatibility guard is backed by modular source code, an offline `pytest` CI suite, and multi-view Cycles OptiX verification—with all 3 standalone-playable `.blend` deliverables published directly in [**GitHub Release `v1.0.0`**](https://github.com/soeasy13142/bkit-studio/releases/tag/v1.0.0).

### Verified Engineering KPIs

| Domain | Verified Benchmark | Evidence |
| --- | --- | --- |
| **L0–L3 Core Framework** | **`4,235 LOC`** across `16` modules (`7,220 LOC` total repo); runtime depends only on Python 3.11+ stdlib + Blender's bundled `numpy`; verified across **Blender `4.2 LTS – 5.3.1`** (Slotted Actions, VSE `strips`, locale-safe `node.type`) | [`src/bkit/`](./src/bkit/) · [`docs/architecture.md`](./docs/architecture.md) |
| **Flagship 1 · 16:1 Planetary Gearbox** | Stepped two-stage reducer (`135` objects / `84` meshes / `78,956` polys): Stage 1 `m=3.8 mm` (3 planets) × Stage 2 `m=4.6 mm` (4 brass planets); 2D full-phase tooth interference audit **`0 / 504` hits**; `120f @ 24fps` seamless explosion & 3D callouts | [`scenes/planetary_gearbox/`](./scenes/planetary_gearbox/build.py) · [`bkit.mech`](./src/bkit/mech.py) |
| **Flagship 2 · 8×8 Phased-Array EM** | `8×8` immersion-gold patch array (`d = 0.5λ` / `135` objects / `15,802` polys / 64-ch live phase pillars); vectorized NumPy `|AF(θ,φ)|²` baked into **`62` standalone Shape Keys** + `14`-node radial plasma shader; ±36° Lissajous pointing error **`0.18°–0.67°`** | [`scenes/phased_array/`](./scenes/phased_array/build.py) · [`bkit.fields`](./src/bkit/fields.py) |
| **Cycles OptiX Production Media** | Verified on **Blender `5.3.1` + Cycles `GPU / OPTIX` + `AgX`** via `bkit doctor`; produces `2048×1152` (160 spp) posters, `1280×720` × 120f WebP/MP4 loops, 4-angle multiview sheets, and `1080p` `brass_orrery` still (`12 s`) | [`docs/media/`](./docs/media/) · [`bkit.render`](./src/bkit/render.py) |
| **Offline Regression & CI** | Zero-Blender offline `pytest` suite covering involute interference, RF beam peak alignment, world AABB audit, explosion curves, and 4.x/5.x action APIs: **`34 / 34 PASSED`**, `ruff` **`0` issues**, GitHub Actions CI green | [`tests/`](./tests/) · [`.github/workflows/ci.yml`](./.github/workflows/ci.yml) |

---

## Software & Engineering Stack

| Domain | Toolchain / Stack | Hands-On Engineering Depth | Verification Entry |
| --- | --- | --- | --- |
| **Cross-Version Blender Core** | **Blender `4.2 LTS – 5.3.1`**<br>(`bpy`, `bmesh`, `mathutils`, Slotted Actions) | Bridges Blender 5.x breaking changes: unified `action.fcurves` ↔ `layers/strips/channelbag` interpolation, VSE `strips` falsy-collection guard, `media_type="VIDEO"` switch, dynamic `bl_rna` enum probing, and locale-safe `node.type` lookups | [`safe_bpy.py`](./src/bkit/safe_bpy.py)<br>[`bpy-pitfalls.md`](./docs/bpy-pitfalls.md) |
| **Physically Based Rendering** | **Cycles (`OPTIX → CUDA → CPU`)**<br>**AgX Color Management · Shader Nodes** | Automatic GPU backend priority (`OPTIX → CUDA → CPU`) with adaptive sampling & denoising; code-authored brushed titanium, hardened steel, anodized aluminum, brass, optical acrylic, Rogers 4350B PCB, immersion gold, and a `14`-node Object-space radial plasma shader | [`materials.py`](./src/bkit/materials.py)<br>[`studio.py`](./src/bkit/studio.py) |
| **Precision Mechanical Solver** | **Python 3.11+ · NumPy**<br>($20^\circ$ involute / planetary / ray-cast clearance) | Exact zero-undercut ($Z \ge 17$) external/internal involute contours, concentric/equal-spacing/adjacent-clearance validators, exact meshing initial phases, vectorized 2D full-phase interference testing, plus reusable `ExplodeRig` and `CalloutRig` | [`mech.py`](./src/bkit/mech.py)<br>[`anim.py`](./src/bkit/anim.py) |
| **EM Field Solver & Shape-Key Baking** | **Python 3.11+ · NumPy**<br>($|AF(\theta,\phi)|^2$ / Shape Keys / F-Curves) | Separable 2D complex-exponential array factor and per-element phase shift matrix $\beta_{m,n}$; bakes 120f 3D lobe deformation into `62` triangular cross-faded Shape Keys paired with radial-length shading for handler-free standalone playback | [`fields.py`](./src/bkit/fields.py)<br>[`test_fields.py`](./tests/test_fields.py) |
| **Spatial Audit & Multi-View QA** | **Pure-Python AABB Engine**<br>(`evaluated_depsgraph`, Multi-View Framing) | Enforces strict metric (`1 BU = 1 m`) Z-up coordinates and local-origin `bmesh` construction; automated `spatial.audit_scene()` verifies grounding and unexpected overlaps alongside Hero / Side / Top / Back diagnostic renders | [`geometry.py`](./src/bkit/geometry.py)<br>[`spatial.py`](./src/bkit/spatial.py) |
| **Dual-Mode CLI & AI Agent Workflow** | **`uv` CLI (`bkit`) × `mcp-for-blender`**<br>**GitHub Actions (`ruff` + `pytest`)** | Identical `SceneSpec` modules drive both one-command headless CLI build/render/GIF·MP4 packing and live MCP hot-reload sessions (`bkit.runtime.run_scene`), guarded by `AGENTS.md` and offline CI | [`cli.py`](./src/bkit/cli.py)<br>[`AGENTS.md`](./AGENTS.md) |

---

## Engineering Deliverables & Visual Evidence

### 1. `bkit` L0–L3 Layered Engineering Framework (`16` Modules · `4,235 LOC`)

To eliminate brittle one-off Blender scripts, locale crashes, and untestable 3D geometry, `bkit-studio` enforces a strict four-layer dependency hierarchy so mathematical solvers and spatial checks execute offline in CI without launching Blender:

```mermaid
flowchart LR
    L0["L0 · Core Safety & Spatial Audit<br/>safe_bpy · geometry · spatial<br/>runtime · inspect (967 LOC)"] --> L1["L1 · Primitives, Materials & Animation<br/>mesh · materials · studio<br/>anim: ExplodeRig & CalloutRig (1,563 LOC)"]
    L1 --> L2["L2 · Pure-NumPy Domain Solvers<br/>mech (Involute/Planetary)<br/>fields (Phased Array) · procedural (977 LOC)"]
    L2 --> L3["L3 · Registry, Headless Render & CLI<br/>registry · render · cli (701 LOC)"]
    L3 --> OUT["Dual-Mode Deliverables<br/>Standalone .blend + 2K Cycles OptiX<br/>120f GIF/MP4 + 34/34 pytest"]
```

| Layer | Modules | LOC | Responsibilities & Highlights |
| --- | --- | ---: | --- |
| **L0 Safety & Spatial** | [`safe_bpy.py`](./src/bkit/safe_bpy.py) · [`geometry.py`](./src/bkit/geometry.py) · [`spatial.py`](./src/bkit/spatial.py) · [`runtime.py`](./src/bkit/runtime.py) · [`inspect.py`](./src/bkit/inspect.py) | `967` | Cycles `OPTIX→CUDA→CPU` + `AgX`, `node.type` safety, Blender 4.x/5.x Slotted Action interpolation, world AABB audit, and MCP prefix hot-reload |
| **L1 Studio & Animation** | [`mesh.py`](./src/bkit/mesh.py) · [`materials.py`](./src/bkit/materials.py) · [`studio.py`](./src/bkit/studio.py) · [`anim.py`](./src/bkit/anim.py) | `1,563` | Local-origin CNC primitives (bearings, bolts, cutaway housings), procedural industrial PBR & plasma shaders, staged `ExplodeRig` & 3D `CalloutRig` |
| **L2 Domain Solvers** | [`mech.py`](./src/bkit/mech.py) · [`fields.py`](./src/bkit/fields.py) · [`procedural.py`](./src/bkit/procedural.py) | `977` | Pure-NumPy $20^\circ$ involute profiles & 2D ray-casting interference audit; $M\times N$ phased-array $|AF(\theta,\phi)|^2$, periodic Lissajous scan & Shape Keys |
| **L3 Registry & CLI** | [`registry.py`](./src/bkit/registry.py) · [`render.py`](./src/bkit/render.py) · [`cli.py`](./src/bkit/cli.py) · [`__init__.py`](./src/bkit/__init__.py) | `728` | Zero-`bpy` `SceneSpec` discovery, cross-platform Blender auto-detection, headless Cycles hero/multiview/anim runner & VSE MP4 / Pillow GIF packing |

<details>
<summary>Expand Code Snippet ①: <code>safe_bpy.py</code> Blender 4.x &amp; 5.x Slotted Action Interpolation Compatibility (L24–L48)</summary>

```python
def set_action_interpolation(obj: Any, interpolation: str = "LINEAR") -> int:
    """Set keyframe interpolation across both Blender 4.x and 5.x Slotted Action APIs."""
    anim = getattr(obj, "animation_data", None)
    action = getattr(anim, "action", None) if anim is not None else None
    if action is None:
        return 0

    fcurves: list[Any] = []
    if hasattr(action, "fcurves"):
        fcurves.extend(action.fcurves)
    elif hasattr(action, "layers"):
        slot = getattr(anim, "action_slot", None)
        for layer in action.layers:
            for strip in getattr(layer, "strips", ()):
                if hasattr(strip, "channelbag") and slot is not None:
                    bag = strip.channelbag(slot)
                    if bag is not None and hasattr(bag, "fcurves"):
                        fcurves.extend(bag.fcurves)

    updated = 0
    for fc in fcurves:
        for kp in getattr(fc, "keyframe_points", ()):
            kp.interpolation = interpolation
            updated += 1
    return updated
```
</details>

---

### 2. Flagship 1: Precision Two-Stage Planetary Gearbox (`16:1` · Exact Involute Meshing & Staged Explosion)

Generated entirely by [`bkit.mech`](./src/bkit/mech.py) and [`scenes/planetary_gearbox/build.py`](./scenes/planetary_gearbox/build.py) (`783 LOC`), this stepped high-torque industrial planetary reducer comprises **`135` objects / `84` meshes / `74,262` vertices / `78,956` polygons** inside a $120^\circ$ cutaway brushed-titanium housing with an optical refractive acrylic canopy, deep-groove ball bearings, M6/M8 hex socket bolts, and a CNC test stand.

#### 2.1 Mechanical Parameters, Seamless Loop Kinematics & Zero-Interference Audit

| Stage / Subsystem | Module $m$ & Pressure Angle $\alpha$ | Teeth $Z_s / Z_p / Z_r$ | Planets $N_p$ & Material | Center Distance $a$ & Face Width $b$ | Ratio & 120-Frame Seamless Turns | 2D Full-Phase Interference Audit |
| --- | --- | --- | --- | --- | --- | --- |
| **Stage 1 High-Speed** | `3.8 mm` / `20°` | `18 / 18 / 54` | `3×` Copper-Anodized Al | `68.40 mm` / `22 mm` | $i_1 = 4.0:1$ (`8.0 rev` sun → `2.0 rev` carrier; `-6.0 rev` rel. planets) | **`0 / 216` hits** (36 phases × 3 planets × sun/ring pairs) ✅ |
| **Stage 2 High-Torque** | `4.6 mm` / `20°` | `18 / 18 / 54` | `4×` Machined Brass | `82.80 mm` / `28 mm` | $i_2 = 4.0:1$ (`2.0 rev` in → `0.5 rev = 180°` 4-bolt symmetric output; `-1.5 rev = -27 teeth` planets) | **`0 / 288` hits** (36 phases × 4 planets × sun/ring pairs) ✅ |
| **Assembly & Explosion Rig** | Total **`16:1`** | $Z \ge 17$ zero undercut | $120^\circ$ Optical Acrylic | `6` Collections | `ExplodeSchedule`: `1–28` closed meshing → `28–60` 4-stage axial/radial explode → `60–90` plateau + callouts → `90–121` reverse reassembly | `spatial.audit_scene` **`ok=True`** + positive exploded end-cap clearance test ✅ |

<table>
  <tr>
    <td width="50%" align="center">
      <img src="./docs/media/planetary_gearbox_closed.webp" alt="Planetary Gearbox Closed Cutaway Meshing (2K Cycles OptiX)" width="100%" /><br />
      <sub><b>Closed Cutaway Meshing (2K Cycles OptiX · 160 spp · Frame 18)</b><br />120° refractive optical acrylic canopy revealing dual-stage involute meshing and ball bearings</sub>
    </td>
    <td width="50%" align="center">
      <img src="./docs/media/planetary_gearbox_exploded.webp" alt="Planetary Gearbox Staged Exploded View and 3D Callouts (2K Cycles OptiX)" width="100%" /><br />
      <sub><b>Staged Exploded View &amp; 3D Callouts (2K Cycles OptiX · 160 spp · Frame 76)</b><br />4-stage axial + radial <code>ExplodeRig</code> expansion synchronized with <code>CalloutRig</code> specs</sub>
    </td>
  </tr>
</table>

<p align="center">
  <img src="./docs/media/blender_gui_planetary_gearbox.webp" alt="Blender 5.3.1 Live GUI: Planetary Gearbox Frame 76 Exploded View, Outliner Hierarchy, and 120-Frame Timeline" width="96%" />
  <br />
  <sub><b>Blender <code>5.3.1</code> Live GUI Capture (native <code>planetary_gearbox.blend</code>)</b>: Viewport at Frame <code>76</code> exploded plateau with 3D callouts; right Outliner showing all 6 structured collections and live keyframed <code>Stage2_CarrierExplode</code> transform (<code>Z = 0.114 m</code>); bottom <code>1–120</code> timeline ready for immediate Spacebar playback</sub>
</p>

<details>
<summary>Expand 4-Angle Multi-View Spatial Audit Contact Sheet (<code>bkit.inspect</code> Hero / Output Axial / Top / Rear)</summary>
<br />
<p align="center">
  <img src="./docs/media/planetary_gearbox_multiview.webp" alt="Planetary Gearbox 4-Angle Spatial Audit Contact Sheet" width="96%" />
  <br />
  <sub><b>Multi-View Spatial Verification</b>: Generated via <code>uv run bkit render planetary_gearbox --mode multiview</code> to verify grounding, cutaway alignment, and flange symmetry prior to 2K production renders</sub>
</p>
</details>

<details>
<summary>Expand Code Snippet ②: <code>bkit/mech.py</code> Planetary Assembly Validation &amp; 2D Ray-Casting Interference Check</summary>

```python
# src/bkit/mech.py — PlanetaryStageSpec.__post_init__ (L158–L180)
if self.sun_teeth < 17 or self.planet_teeth < 17:
    raise ValueError("Standard 20-deg involute gears require teeth >= 17 to prevent undercut")
expected_ring = self.sun_teeth + 2 * self.planet_teeth
if self.ring_teeth != expected_ring:
    raise ValueError(f"ring_teeth ({self.ring_teeth}) must equal sun_teeth + 2*planet_teeth")
if (self.sun_teeth + self.ring_teeth) % self.planet_count != 0:
    raise ValueError("Equal-spacing assembly condition violated")
r_tip_p = self.planet_spec.tip_radius
max_allowed = self.center_distance * math.sin(math.pi / self.planet_count)
if r_tip_p >= max_allowed - 0.15 * self.module:
    raise ValueError("Adjacent planet clearance violated")

# src/bkit/mech.py — check_gear_pair_interference (L281–L311)
inside_bore = _points_inside_polygon(cand, ring_poly)
return bool(np.any(~inside_bore))
```
</details>

---

### 3. Flagship 2: 3D Phased-Array Electromagnetic Beamforming (`8×8` · Live Array-Factor Physics & 62-Key Shape Keys)

Built by [`bkit.fields`](./src/bkit/fields.py) and [`scenes/phased_array/build.py`](./scenes/phased_array/build.py) (`463 LOC`), this RF optical bench consists of **`135` objects / `105` meshes / `19,254` vertices / `15,802` polygons**. Vectorized NumPy evaluates the 3D power pattern $|AF(\theta,\phi)|^2$ across all 120 frames and bakes deformation directly into native Blender **Shape Keys + an Object-space radial plasma shader + F-Curve wavefronts & 64-channel phase pillars**, guaranteeing smooth standalone playback without Python frame handlers.

#### 3.1 RF Hardware, EM Physics Solver & Beam-Pointing Accuracy

| Subsystem | Engineering Parameters & Physical Formulation | Verified Acceptance |
| --- | --- | --- |
| **RF Array Hardware (`RF_Hardware`)** | `8×8 = 64` immersion-gold microstrip patches ($d = 0.5\lambda$, `22 mm` pitch), `212 mm` Rogers 4350B laminate, brushed-titanium CNC chassis + dark-oxide bezel, `8` hex gold SMA coaxial ports, `740×580 mm` M6 optical breadboard | Breadboard grounding `Z = 0` audit **`ok=True`**; all 64 phase pillars remain seated on PCB across all scales ✅ |
| **3D Array-Factor Solver (`EM_Field`)** | Separable 2D complex sum $AF(\theta,\phi) = \sum w_x e^{jkd u_x m_x} \cdot \sum w_y e^{jkd u_y m_y}$ with element pattern $\cos^{0.65}\theta$, `-30 dB` floor mapped onto $r \in [0.030, 0.365]\text{ m}$ | `52×96` hemisphere grid + Catmull-Clark Subsurf; verified main-lobe pointing error **`0.18°–0.67°`** on `181×360` grid ✅ |
| **Standalone Shape Keys & Plasma Shader** | Periodic 120-frame 3D Lissajous figure-8 trajectory (±36° elevation, exact $f_1 \equiv f_{121}$ closure) baked into **`62` Shape Keys** (`Basis` + `F_001..F_121` step-2 triangular cross-fade) + `5` propagating wavefront shells | **`14`-node `EMPlasmaLobe`** Object-space radial shader renders live gain-to-color mapping natively in Blender GUI ✅ |

<p align="center">
  <img src="./docs/media/phased_array_hero.webp" alt="8x8 Phased Array Electromagnetic Beamforming 2K Cycles OptiX Hero Render" width="94%" />
  <br />
  <sub><b>2K Cycles OptiX Hero Still (<code>2048×1152</code> · 160 spp · Frame 22)</b>: 8×8 immersion-gold patch array, 64-channel live phase-shifter telemetry pillars, polar calibration dome, 5 propagating wavefronts, and 3D radiation main/sidelobe pattern</sub>
</p>

<p align="center">
  <img src="./docs/media/phased_array_beam_sweep.webp" alt="8x8 Phased Array 4-Keyframe 3D Lissajous Beam Steering Sweep" width="96%" />
  <br />
  <sub><b>3D Lissajous Electronic Beam Steering Across 4 Keyframes (F001 / F022 / F060 / F090)</b>: Commanded steering <code>(33.7°, 0.0°)</code> → <code>(23.9°, 51.6°)</code> → <code>(33.7°, 184.2°)</code> → near-broadside <code>(2.9°, 125.3°)</code> with synchronized sidelobe reshaping and 64-channel phase gradient</sub>
</p>

<p align="center">
  <img src="./docs/media/blender_gui_phased_array.webp" alt="Blender 5.3.1 Live GUI: Phased Array Viewport, 62 Shape Keys List, and 14-Node EMPlasmaLobe Shader Graph" width="96%" />
  <br />
  <sub><b>Blender <code>5.3.1</code> Live GUI Capture (<code>phased_array.blend</code> · Frame 22)</b>: Top 3D Viewport showing live steered lobe; bottom Shader Editor displaying all 14 nodes of the <code>EMPlasmaLobe</code> Object-space radial shader (<code>Texture Coordinate → Vector Math(LENGTH) → Map Range → Color Ramp → Emission / Transparent</code>); right Object Data panel inspecting the 62 standalone <b>Shape Keys</b> (<code>F_021 = 0.50</code> active cross-fade)</sub>
</p>

<details>
<summary>Expand Phased-Array 4-Angle Multi-View Spatial Audit Contact Sheet (<code>bkit.inspect</code>)</summary>
<br />
<p align="center">
  <img src="./docs/media/phased_array_multiview.webp" alt="8x8 Phased Array 4-Angle Spatial Audit Contact Sheet" width="96%" />
  <br />
  <sub><b>Multi-View Spatial Verification</b>: Confirms M6 optical breadboard grounding (<code>Z = 0</code>), symmetric 8×8 patch layout, 8 gold hex SMA RF ports, and 64-channel phase pillar seating</sub>
</p>
</details>

<details>
<summary>Expand Code Snippet ③: <code>bkit/fields.py</code> Vectorized NumPy Array Factor &amp; Periodic Lissajous Scan (L48–L118)</summary>

```python
# src/bkit/fields.py — steering_trajectory & compute_array_factor_grid
def steering_trajectory(frame: int, total_frames: int = 120, *, max_theta_deg: float = 36.0) -> tuple[float, float]:
    u = float(frame - 1) / float(max(total_frames, 1))
    t = 2.0 * math.pi * u
    sin_max = math.sin(math.radians(float(max_theta_deg)))
    norm = math.sqrt(9.0 / 8.0)  # exact max of sqrt(cos(t)^2 + 0.5*sin(2t)^2)
    sx = (sin_max / norm) * math.cos(t)
    sy = (sin_max / norm) * (math.sqrt(0.5) * math.sin(2.0 * t))
    return (math.asin(min(math.hypot(sx, sy), 0.999999)), math.atan2(sy, sx) % (2.0 * math.pi))

def compute_array_factor_grid(spec, theta, phi, theta0, phi0) -> np.ndarray:
    sin_th = np.sin(theta)
    ux = sin_th * np.cos(phi) - math.sin(theta0) * math.cos(phi0)
    uy = sin_th * np.sin(phi) - math.sin(theta0) * math.sin(phi0)
    kd = 2.0 * math.pi * spec.spacing_lambda
    af_x = np.sum(wx * np.exp(1j * kd * ux[..., None] * mx), axis=-1)
    af_y = np.sum(wy * np.exp(1j * kd * uy[..., None] * my), axis=-1)
    elem_factor = np.power(np.clip(np.cos(theta), 0.0, 1.0), 0.65)
    power = np.abs(af_x * af_y) ** 2 * (elem_factor**2)
    return np.clip(power / float(np.max(power)), 0.0, 1.0)
```
</details>

---

### 4. Starter Showcase & 34-Test Offline Verification Matrix (`brass_orrery` + `34/34 pytest`)

<details>
<summary>Expand Starter Example Scene: <code>brass_orrery</code> Brass Mechanical Orrery (1080p Cycles OptiX · 128 spp)</summary>
<br />
<p align="center">
  <img src="./docs/media/brass_orrery_hero.webp" alt="Brass Mechanical Orrery on Architect Desk 1080p Cycles OptiX Render" width="90%" />
  <br />
  <sub><b><code>brass_orrery</code> (<code>example</code> tier · <code>929 LOC</code>)</b>: Demonstrates <code>bkit</code> spatial grounding audits, procedural gears, orbital animation, and MCP hot-reload—rendered at <code>1920×1080</code> / 128 spp Cycles OptiX in <code>12 s</code></sub>
</p>
</details>

All **8 offline `pytest` test modules (`756 LOC` / `34` assertions)** run with zero Blender installation in GitHub Actions CI alongside `ruff`:

| Test Suite | Tests | Verified Mathematical & Engineering Invariants | Status |
| --- | :---: | --- | :---: |
| [`test_mech.py`](./tests/test_mech.py) | `6` | Standard involute pitch/tip/root radii, planetary assembly/clearance guards, 2D full-phase zero-interference check, non-coplanar hub Z ranges & positive exploded end-cap clearance | **6/6 PASS** ✅ |
| [`test_fields.py`](./tests/test_fields.py) | `7` | Finite broadside zenith peak, steered main-lobe angle alignment, seamless bounded Lissajous trajectory, radial gain bounds, PCB-seated phase pillars & wrap-safe wavefront frames | **7/7 PASS** ✅ |
| [`test_geometry.py`](./tests/test_geometry.py) | `5` | `AABB` properties & affine transforms, ground/stack/align vectors, unexpected overlap detection, scene health audit & 4-angle framing positions | **5/5 PASS** ✅ |
| [`test_anim_math.py`](./tests/test_anim_math.py) | `4` | Cubic `smoothstep` boundaries/monotonicity, seamless `ExplodeSchedule` closed→exploded→reassembled loop, callout plateau sync & unique accent material naming | **4/4 PASS** ✅ |
| [`test_safe_bpy.py`](./tests/test_safe_bpy.py) | `4` | Cycles GPU priority fallback (`OPTIX→CUDA→METAL→HIP→ONEAPI→CPU`), Blender 4.x `fcurves` & Blender 5.x Slotted Action `channelbag` interpolation | **4/4 PASS** ✅ |
| [`test_registry_cli.py`](./tests/test_registry_cli.py) | `3` | Multi-path Blender executable discovery, zero-`bpy` `SceneSpec` scanning & `bkit list` CLI exit verification | **3/3 PASS** ✅ |
| [`test_runtime.py`](./tests/test_runtime.py) | `3` | Repository root resolution, `run_scene` live module hot-reload & offline import safety without `bpy` | **3/3 PASS** ✅ |
| [`test_l1_imports.py`](./tests/test_l1_imports.py) | `2` | Zero-`bpy` import safety across all L1 modules (`mesh`/`materials`/`studio`/`anim`) & cutaway arc angle bounds | **2/2 PASS** ✅ |

---

## 30-Second Offline Quickstart (No Blender Required)

Any machine with Python 3.11+ and `uv` can verify linting, scene discovery, and all **34** offline mechanical/electromagnetic/spatial tests in under 30 seconds:

```bash
# 1. Clone and install locked dependencies
git clone https://github.com/soeasy13142/bkit-studio.git
cd bkit-studio
uv sync --locked

# 2. Run ruff lint + all 34 offline unit tests (zero Blender dependency)
uv run ruff check src scenes tests
uv run pytest -v

# 3. Inspect all registered code-driven scenes (flagship / example / template)
uv run bkit list
```

> **Instant 3D Playback (Zero Build Required)**: Already have Blender 4.2–5.3+? Download `planetary_gearbox.blend` (826 KB), `phased_array.blend` (1.69 MB), or `brass_orrery.blend` (224 KB) directly from [**GitHub Release `v1.0.0`**](https://github.com/soeasy13142/bkit-studio/releases/tag/v1.0.0), open in Blender, and press **Spacebar**.

<details>
<summary>Expand Full Headless Blender Build, Cycles OptiX Render &amp; <code>mcp-for-blender</code> Hot-Reload Commands</summary>

```bash
# A. Probe local Blender version, bundled NumPy, and Cycles GPU backend (OPTIX / CUDA / CPU)
uv run bkit doctor

# B. Build scene + spatial audit + save standalone-playable .blend
uv run bkit build planetary_gearbox --save-blend outputs/planetary_gearbox.blend
uv run bkit build phased_array --save-blend outputs/phased_array.blend
uv run bkit build brass_orrery --save-blend outputs/brass_orrery.blend

# C. Render 4-angle spatial audit views (Hero / Side / Top / Back)
uv run bkit render planetary_gearbox --blend outputs/planetary_gearbox.blend --mode multiview --resolution 960x540 --samples 32

# D. Render 2K Cycles OptiX hero stills
uv run bkit render planetary_gearbox --blend outputs/planetary_gearbox.blend --mode hero --resolution 2048x1152 --samples 160
uv run bkit render phased_array --blend outputs/phased_array.blend --mode hero --resolution 2048x1152 --samples 160

# E. Render 120-frame seamless animation & pack GIF + VSE MP4
uv run bkit render planetary_gearbox --blend outputs/planetary_gearbox.blend --mode anim --resolution 1280x720 --samples 48
uv run bkit pack-media planetary_gearbox --fps 24 --max-width 720 --mp4
```

**Live `mcp-for-blender` hot-reload** (sanitized config template in [`.mcp.json.example`](./.mcp.json.example)):

```python
import sys
sys.path.insert(0, r"<PATH_TO_BKIT_STUDIO>/src")
sys.path.insert(0, r"<PATH_TO_BKIT_STUDIO>")

from bkit.runtime import run_scene
report = run_scene("scenes.planetary_gearbox.build")
```
</details>

---

## Engineering Methodology: Code-as-Truth + Offline Math QA + Dual-Mode CLI / MCP

```mermaid
flowchart TD
    Spec["1. Code as Single Source of Truth<br/>scenes/&lt;task&gt;/build.py + SceneSpec"] --> Math["2. Pure-NumPy Offline Math QA<br/>bkit.mech / bkit.fields · 34/34 pytest"]
    Math --> Build["3. Dual-Mode Metric Build (Z-up, Local Origin)<br/>Headless bkit build  ∥  Live MCP run_scene"]
    Build --> Audit["4. Spatial Audit & Multi-View Inspection<br/>spatial.audit_scene() + 4-Angle Multiview"]
    Audit --> Render["5. Cycles OptiX Production & Native Baking<br/>Standalone .blend + 2K Posters + 120f GIF/MP4"]
```

- **Code as Single Source of Truth**: Every metric dimension, meshing phase, array spacing, and explosion keyframe lives in `scenes/<task>/build.py`, starting from an idempotent `safe_bpy.reset_scene(configure_metric=True)`.
- **Math-First Verification**: Tooth interference and RF beam steering accuracy are proven mathematically in offline `pytest` before committing GPU minutes to 2K Cycles renders.
- **Documented Blender 4.2–5.3 Pitfalls**: Eleven real-world Blender API & MCP gotchas (localized shader names, Slotted Actions `fcurves` removal, falsy VSE `strips`, `media_type="VIDEO"` for FFMPEG, serial TCP MCP execution) are codified in [`docs/bpy-pitfalls.md`](./docs/bpy-pitfalls.md) and [`AGENTS.md`](./AGENTS.md).

---

## Repository Directory Map

| Path | Role & Contents |
| --- | --- |
| [`src/bkit/`](./src/bkit/) | L0–L3 core framework (`16` modules / `4,235 LOC`: version-safe `bpy`, AABB spatial audit, CNC primitives/materials, NumPy mech/EM solvers, render & CLI) |
| [`scenes/`](./scenes/) | Registered code-driven scenes (`planetary_gearbox`, `phased_array`, `brass_orrery`, `_template`; `2,229 LOC`) |
| [`tests/`](./tests/) | `8` zero-Blender offline `pytest` modules (`34/34 PASSED`, `756 LOC`) |
| [`docs/`](./docs/architecture.md) | Architecture guide, scene engineering workflow, Blender 4.2–5.x pitfall handbook, and [`docs/media/`](./docs/media/) visual deliverables |
| [`AGENTS.md`](./AGENTS.md) & [`.mcp.json.example`](./.mcp.json.example) | AI Agent / `mcp-for-blender` guardrails, serial MCP protocol rules, and sanitized MCP configuration example |
| [`.github/`](./.github/workflows/ci.yml) & [`CHANGELOG.md`](./CHANGELOG.md) | GitHub Actions CI (`ruff` + `pytest`), Issue/PR templates, and Keep a Changelog milestones |

---

## Milestones & Roadmap

| Milestone / Track | Scope & Technical Direction | Status |
| --- | --- | --- |
| **`v0.2.0`** | **L0–L3 Framework & Dual Flagships** | ✅ Completed — Four-layer `bkit` architecture, 16:1 planetary gearbox & 8×8 phased-array EM flagships, Cycles OptiX media & `34/34` CI |
| **`v1.0.0`** | **Portfolio Showcase & Release Packaging** | ✅ Completed — Portfolio bilingual READMEs, Blender 5.3.1 GUI captures, multiview/beam-sweep sheets, `brass_orrery` still, governance files & `.blend` Release |
| **Track 3 (Planned)** | **Procedural Million-Poly Structures (`bkit.procedural`)** | 🔜 Planned — Primitive/curve-driven brutalist outposts, modular orbital stations & folded cities via instanced Geometry Nodes |
| **Track 2 Expansion** | **Audio-Reactive Ferrofluid Sculpture (`bkit.fields`)** | 🔜 Planned — FFT spectrum-driven Rosensweig peak instability surface with dark-chrome iridescent thin-film shaders |
| **Track 1 Expansion** | **Skeleton Tourbillon & 6-Axis Robot Cell (`bkit.mech`)** | 🔜 Planned — Escapement kinematics & DH inverse kinematics reusing `ExplodeRig` and `CalloutRig` |

---

## License

Released under the [MIT License](./LICENSE). See [`CHANGELOG.md`](./CHANGELOG.md) for full milestone history.
