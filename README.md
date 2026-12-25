<div align="center">

# bkit-studio

**代码驱动 Blender 4.2–5.3 精密工程工作室 · NumPy 渐开线机械 & 8×8 相控阵电磁 × Cycles OptiX × CLI / MCP 全链路框架**

**简体中文** | [English](./README.en.md)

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
      <img src="./docs/media/planetary_gearbox_loop.webp" alt="二级 16:1 精密行星减速齿轮箱 120 帧 Cycles OptiX 无缝循环动画" width="100%" /><br />
      <sub><b>旗舰 ① · 精密二级行星减速齿轮箱（16:1）</b><br />零根切渐开线啮合（<code>0/504</code> 干涉）→ 分级爆炸与 3D 标注 → 平滑回装</sub>
    </td>
    <td width="50%" align="center">
      <img src="./docs/media/phased_array_loop.webp" alt="8x8 相控阵电磁波束成形 120 帧 3D 电子扫描循环动画" width="100%" /><br />
      <sub><b>旗舰 ② · 8×8 相控阵电磁波束成形（±36°）</b><br />向量化 NumPy <code>|AF(θ,φ)|²</code> → 62 个独立 Shape Keys + 64 通道相位矩阵</sub>
    </td>
  </tr>
</table>

<sub>全部 3D 几何、材质节点、关键帧与渲染均由 <b>100% Python + NumPy 代码程序化生成</b>（零手工建模、零外部付费资产、零 Blender 侧 pip 侵入）；生成或下载的 <code>.blend</code> 在 Blender 中按空格即可<b>脱离 Python 原生独立播放</b></sub>

</div>

---

## 项目简介

`bkit-studio` 是一个将 **Blender 4.2 LTS – 5.3+** 升级为**可单元测试、可一键命令行复现、支持 AI Agent / MCP 热重载**的代码驱动 3D 精密工程平台与作品集工作室。项目通过 **L0–L3 四层架构** 将纯数学/物理求解（渐开线齿轮啮合、相控阵电磁辐射方向图、世界包围盒空间体检）与 Blender 几何构建、PBR/等离子体着色器及 Cycles OptiX 渲染管线彻底解耦。

与一次性“黑盒脚本”不同，本仓库每一项机械配齿、电磁主瓣指向精度、空间接地校验及 Blender 4.x/5.x 跨版本兼容性，均收敛为可审计的模块化源码、离线 `pytest` 单元测试与多视角 Cycles OptiX 实机验收产出；并在 [**GitHub Release `v1.0.0`**](https://github.com/soeasy13142/bkit-studio/releases/tag/v1.0.0) 提供全部 3 个开箱即播的 `.blend` 成品工程。

### 核心实测指标速览（Engineering KPIs）

| 工程维度 | 实机验收指标 | 交付与证据 |
| --- | --- | --- |
| **L0–L3 工程框架内核** | **`4,235 行`** 模块化框架（`16` 个模块，总仓库 **`7,220 行`**），运行时仅依赖 Python 3.11+ 标准库 + Blender 内置 `numpy`；原生兼容 **Blender `4.2 LTS – 5.3.1`**（含 5.x Slotted Actions / VSE `strips` / 无关界面语言 `node.type`） | [`src/bkit/`](./src/bkit/) · [`docs/architecture.md`](./docs/architecture.md) |
| **旗舰 ① · 二级行星齿轮箱** | 二级 `16:1` 精密减速器（`135` 对象 / `84` 网格 / `78,956` 面），一级 `m=3.8 mm`（3 行星轮）× 二级 `m=4.6 mm`（4 黄铜行星轮）；2D 全相位齿面啮合检测 **`0 / 504` 干涉**；`120` 帧 `@ 24fps` 闭环爆炸与 3D 工程标注 | [`scenes/planetary_gearbox/`](./scenes/planetary_gearbox/build.py) · [`bkit.mech`](./src/bkit/mech.py) |
| **旗舰 ② · 8×8 相控阵电磁场** | `8×8` 沉金微带阵列（`d = 0.5λ` / `135` 对象 / `15,802` 面 / 64 通道实时相位柱）；向量化 NumPy 求解 `|AF(θ,φ)|²` 烘焙为 **`62` 个独立 Shape Keys** + `14` 节点径向等离子体着色器；$\pm 36^\circ$ Lissajous 扫描主瓣指向误差 **`0.18°–0.67°`** | [`scenes/phased_array/`](./scenes/phased_array/build.py) · [`bkit.fields`](./src/bkit/fields.py) |
| **Cycles OptiX 实机渲染** | 本机 **Blender `5.3.1` + Cycles `GPU / OPTIX` + `AgX`** 全量通过 `bkit doctor`；产出 `2048×1152`（160 spp）2K 海报、`1280×720` × 120 帧循环 WebP/MP4、四视角验真拼图与 `1920×1080` `brass_orrery` 静帧（`12 s`） | [`docs/media/`](./docs/media/) · [`bkit.render`](./src/bkit/render.py) |
| **离线自动化回归与 CI** | 零 Blender 依赖离线 `pytest` 套件覆盖渐开线零干涉、相控阵指向、世界 AABB 审计、爆炸曲线与 4.x/5.x 动作插值，**`34 / 34 PASSED`**，`ruff` **`0` 告警**，GitHub Actions CI 全绿 | [`tests/`](./tests/) · [`.github/workflows/ci.yml`](./.github/workflows/ci.yml) |

---

## 核心软件与工程能力矩阵（Software & Engineering Stack）

| 领域 | 使用软件 / 技术栈 | 本项目实操深度与工程产出 | 验证入口 |
| --- | --- | --- | --- |
| **Blender 跨版本引擎封装** | **Blender `4.2 LTS – 5.3.1`**<br>(`bpy`, `bmesh`, `mathutils`, Slotted Actions) | 攻克 Blender 5.x 破坏性变更：实现 `action.fcurves` ↔ `layers/strips/channelbag` 统一插值、VSE `strips` 假值规避、`image_settings.media_type="VIDEO"` 切换、`bl_rna` 动态枚举探测与 `node.type` 语言无关节点检索 | [`safe_bpy.py`](./src/bkit/safe_bpy.py)<br>[`bpy-pitfalls.md`](./docs/bpy-pitfalls.md) |
| **物理渲染与程序化材质** | **Cycles (`OPTIX → CUDA → CPU`)**<br>**AgX 色彩管理 · Shader Nodes** | 自动按 `OPTIX → CUDA → CPU` 降级并启用自适应采样/降噪；纯代码构建拉丝钛、硬化钢、阳极氧化铝、机械黄铜、光学折射亚克力、Rogers 4350B PCB、沉金焊盘与 `14` 节点物体空间径向等离子体着色器 | [`materials.py`](./src/bkit/materials.py)<br>[`studio.py`](./src/bkit/studio.py) |
| **精密机械求解与运动学** | **Python 3.11+ · NumPy**<br>($20^\circ$ 渐开线 / 行星配齿 / 射线法干涉) | 严格求解无根切（$Z \ge 17$）外/内齿渐开线轮廓、同心/等分/邻轮间隙约束与精确啮合初相；编写纯 NumPy 向量化射线法 2D 全相位齿面零干涉检验，并构建通用 `ExplodeRig` 分级爆炸与 `CalloutRig` 3D 标注系统 | [`mech.py`](./src/bkit/mech.py)<br>[`anim.py`](./src/bkit/anim.py) |
| **电磁场可视化与形变烘焙** | **Python 3.11+ · NumPy**<br>($|AF(\theta,\phi)|^2$ / Shape Keys / F-Curves) | 以可分离二维复指数求和实时计算 $8\times 8$ 阵列辐射方向图与逐阵元移相矩阵 $\beta_{m,n}$；首创“**62 个顺序 Shape Keys 三角交叉淡入 + 物体空间径向长度着色**”方案，实现脱离 Python 脚本的原生独立流畅回放 | [`fields.py`](./src/bkit/fields.py)<br>[`test_fields.py`](./tests/test_fields.py) |
| **空间几何审计与多视角验真** | **纯 Python AABB 引擎**<br>(`evaluated_depsgraph`, 多视角 Framing) | 强制全公制米（`1 BU = 1 m`）与 Z-up 统一规范，几何构建严格局部原点居中；通过 `spatial.audit_scene()` 自动检测底座接地误差与非法重叠，并生成 Hero / Side / Top / Back 四视角诊断图 | [`geometry.py`](./src/bkit/geometry.py)<br>[`spatial.py`](./src/bkit/spatial.py) |
| **双模自动化与 AI Agent 协作** | **`uv` CLI (`bkit`) × `mcp-for-blender`**<br>**GitHub Actions (`ruff` + `pytest`)** | 同一套 `SceneSpec` 场景代码无缝支持**无头 CLI 一键构建/渲染/GIF·MP4 打包**与 **MCP 活体会话毫秒级模块热重载**；配套 `AGENTS.md` 工程护栏与 CI 离线自动化回归 | [`cli.py`](./src/bkit/cli.py)<br>[`AGENTS.md`](./AGENTS.md) |

---

## 工程成果与实机渲染 / 界面展示

### 1. `bkit` L0–L3 四层代码驱动工程框架（16 模块 · 4,235 行）

为解决 Blender Python 脚本普遍存在的“一次性面条代码、跨版本/中英文界面崩溃、穿模无法自动化测试”三大痛点，本项目按依赖方向严格划分 **L0–L3 四层解耦架构**，确保底层数学求解器与空间引擎在无 Blender 的 CI 环境中也可 100% 离线验证：

```mermaid
flowchart LR
    L0["L0 · 核心安全与空间体检<br/>safe_bpy · geometry · spatial<br/>runtime · inspect (967 行)"] --> L1["L1 · 原语、材质与动画管线<br/>mesh · materials · studio<br/>anim: ExplodeRig & CalloutRig (1,563 行)"]
    L1 --> L2["L2 · 纯 NumPy 领域求解器<br/>mech (渐开线/行星)<br/>fields (相控阵) · procedural (977 行)"]
    L2 --> L3["L3 · 注册表、无头渲染与 CLI<br/>registry · render · cli (701 行)"]
    L3 --> OUT["双模交付产物<br/>独立可播 .blend + 2K Cycles OptiX<br/>120f GIF/MP4 + 34/34 pytest"]
```

| 架构层级 | 核心模块 | 行数 | 核心职责与工程亮点 |
| --- | --- | ---: | --- |
| **L0 安全与空间** | [`safe_bpy.py`](./src/bkit/safe_bpy.py) · [`geometry.py`](./src/bkit/geometry.py) · [`spatial.py`](./src/bkit/spatial.py) · [`runtime.py`](./src/bkit/runtime.py) · [`inspect.py`](./src/bkit/inspect.py) | `967` | Cycles `OPTIX→CUDA→CPU` + `AgX`、`node.type` 查找、4.x/5.x Slotted Actions 统一插值、世界 AABB 自动体检与 MCP 前缀级热重载 |
| **L1 影棚与动画** | [`mesh.py`](./src/bkit/mesh.py) · [`materials.py`](./src/bkit/materials.py) · [`studio.py`](./src/bkit/studio.py) · [`anim.py`](./src/bkit/anim.py) | `1,563` | 局部原点安全 CNC 原语（轴承/螺栓/剖切壳体）、程序化工业 PBR 与径向等离子体材质、`ExplodeRig` 分级爆炸与 `CalloutRig` 3D 标注 |
| **L2 领域求解器** | [`mech.py`](./src/bkit/mech.py) · [`fields.py`](./src/bkit/fields.py) · [`procedural.py`](./src/bkit/procedural.py) | `977` | 纯 NumPy $20^\circ$ 渐开线齿形与 2D 射线法全相位零干涉校验；$M\times N$ 相控阵阵因子、周期 Lissajous 轨迹与独立 Shape Keys 烘焙 |
| **L3 注册与管线** | [`registry.py`](./src/bkit/registry.py) · [`render.py`](./src/bkit/render.py) · [`cli.py`](./src/bkit/cli.py) · [`__init__.py`](./src/bkit/__init__.py) | `728` | 零 `bpy` 静态 `SceneSpec` 发现、Blender 多路径自动探测、无头 Cycles 静帧/多视角/序列帧调度与 VSE MP4 / Pillow GIF 打包 |

<details>
<summary>展开查看核心跨版本源码片段 ①：<code>safe_bpy.py</code> 同步兼容 Blender 4.x 与 5.x Slotted Actions 关键帧插值（L24–L48）</summary>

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

### 2. 旗舰作品 ①：精密二级行星减速齿轮箱（`16:1` · 精确渐开线啮合与分级爆炸拆解）

基于 [`bkit.mech`](./src/bkit/mech.py) 与 [`scenes/planetary_gearbox/build.py`](./scenes/planetary_gearbox/build.py)（`783 行`）程序化构建的阶梯式高扭矩二级工业行星减速器，全装配共 **`135` 个对象 / `84` 个网格 / `74,262` 顶点 / `78,956` 面**，包含 $120^\circ$ 精密剖切拉丝钛合金壳体、光学折射亚克力观察罩、输入/输出深沟球轴承、M6/M8 内六角紧固件与 CNC 测试底座。

#### 2.1 机械配齿、运动学闭环与零干涉实测规格

| 减速级 / 子系统 | 模数 $m$ & 压力角 $\alpha$ | 齿数 $Z_s / Z_p / Z_r$ | 行星轮数 $N_p$ & 材质 | 中心距 $a$ & 齿宽 $b$ | 传动比 & 120 帧无缝转数 | 2D 全相位齿面干涉核验 |
| --- | --- | --- | --- | --- | --- | --- |
| **一级高速级 (`Stage 1`)** | `3.8 mm` / `20°` | `18 / 18 / 54` | `3×` 铜色阳极铝 | `68.40 mm` / `22 mm` | $i_1 = 4.0:1$（太阳轮 `8.0 rev` → 行星架 `2.0 rev`；行星轮自转 `-6.0 rev`） | **`0 / 216` 干涉**（36 相位 × 3 轮 × 内外双啮合） ✅ |
| **二级高扭级 (`Stage 2`)** | `4.6 mm` / `20°` | `18 / 18 / 54` | `4×` 精密机加黄铜 | `82.80 mm` / `28 mm` | $i_2 = 4.0:1$（输入 `2.0 rev` → 输出四孔法兰 `0.5 rev = 180°` 对称闭环；行星轮 `-1.5 rev = -27 齿`） | **`0 / 288` 干涉**（36 相位 × 4 轮 × 内外双啮合） ✅ |
| **整机与爆炸时间轴** | 总减速比 **`16:1`** | $Z \ge 17$ 严格零根切 | $120^\circ$ 亚克力剖切罩 | `6` 个结构 Collection | `ExplodeSchedule`：`1–28` 闭合运转 → `28–60` 四级错峰轴/径向爆炸 → `60–90` 悬停展示 + 3D 标注 → `90–121` 逆序回装 | 底座 `spatial.audit_scene` **`ok=True`** + 端盖正轴向间隙测试通过 ✅ |

<table>
  <tr>
    <td width="50%" align="center">
      <img src="./docs/media/planetary_gearbox_closed.webp" alt="行星减速齿轮箱闭合剖切啮合视图（2K Cycles OptiX）" width="100%" /><br />
      <sub><b>闭合剖切啮合视图（2K Cycles OptiX · 160 spp · Frame 18）</b><br />透过 120° 光学折射亚克力罩清晰展示双级行星齿系与球轴承</sub>
    </td>
    <td width="50%" align="center">
      <img src="./docs/media/planetary_gearbox_exploded.webp" alt="行星减速齿轮箱分级爆炸拆解与 3D 工程标注（2K Cycles OptiX）" width="100%" /><br />
      <sub><b>分级爆炸拆解 + 3D 工程标注（2K Cycles OptiX · 160 spp · Frame 76）</b><br /><code>ExplodeRig</code> 4 级轴/径向展开同步联动 <code>CalloutRig</code> 工程参数标牌</sub>
    </td>
  </tr>
</table>

<p align="center">
  <img src="./docs/media/blender_gui_planetary_gearbox.webp" alt="Blender 5.3.1 实机界面：行星齿轮箱第 76 帧爆炸态、Outliner 装配树与 120 帧 Timeline" width="96%" />
  <br />
  <sub><b>Blender <code>5.3.1</code> 实机 GUI 界面实拍（双击 <code>planetary_gearbox.blend</code> 原生打开）</b>：中部视口实时呈现第 <code>76</code> 帧爆炸装配与 3D 标注；右侧 Outliner 清晰展示 <code>Stage1_HighSpeed</code> / <code>Stage2_HighTorque</code> / <code>Callouts</code> 等 6 组集合，Properties 实时可见 <code>Stage2_CarrierExplode</code> 关键帧驱动的绿色位移 <code>Z = 0.114 m</code>；底部 <code>1–120</code> 帧时间轴可直接按空格离线播放</sub>
</p>

<details>
<summary>展开查看四视角空间验真拼图（<code>bkit.inspect</code> Hero / Output Axial / Top / Rear）</summary>
<br />
<p align="center">
  <img src="./docs/media/planetary_gearbox_multiview.webp" alt="行星齿轮箱四视角空间验真拼图" width="96%" />
  <br />
  <sub><b>四视角自动空间验真</b>：通过 <code>uv run bkit render planetary_gearbox --mode multiview</code> 一键输出主视、输出轴向、顶视剖切与背视，用于生产渲染前快速排查接地、干涉与端盖对齐</sub>
</p>
</details>

<details>
<summary>展开查看核心机械求解源码片段 ②：<code>bkit/mech.py</code> 行星配齿约束校验与 2D 射线法齿面零干涉检测</summary>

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
# External-External (sun-planet): no vertex of B may lie inside A (and vice versa)
# Internal-External (ring-planet): every external planet vertex must lie strictly inside ring bore
inside_bore = _points_inside_polygon(cand, ring_poly)
return bool(np.any(~inside_bore))
```
</details>

---

### 3. 旗舰作品 ②：3D 相控阵电磁波束成形（`8×8` · 物理阵因子与 62-Key 独立形变）

基于 [`bkit.fields`](./src/bkit/fields.py) 与 [`scenes/phased_array/build.py`](./scenes/phased_array/build.py)（`463 行`）程序化构建的射频相控阵电磁可视化实验台，全场景共 **`135` 个对象 / `105` 个网格 / `19,254` 顶点 / `15,802` 面**。所有物理计算均由向量化 NumPy 实时求解阵因子 $|AF(\theta,\phi)|^2$，并在构建时一次性烘焙为 Blender 原生 **Shape Keys + 物体空间径向等离子体着色器 + F-Curve 波前与 64 通道相位柱**，实现真正的“零脚本依赖”跨平台独立播放。

#### 3.1 射频阵列硬件、电磁物理求解与波束指向实测规格

| 维度 | 核心工程参数与物理模型 | 实测验收指标 |
| --- | --- | --- |
| **射频阵列硬件 (`RF_Hardware`)** | `8×8 = 64` 沉金微带贴片阵元（$d = 0.5\lambda$、物理间距 `22 mm`），`212 mm` Rogers 4350B 高频基板，拉丝钛 CNC 腔体 + 氧化黑边框、`8` 枚镀金六角 SMA 同轴端口、`740×580 mm` M6 光学面包板 | 底座接地 `Z = 0` 空间体检 **`ok=True`**，64 通道相位柱底面全帧贴合 PCB 零浮空 ✅ |
| **3D 电磁阵因子求解 (`EM_Field`)** | 可分离复指数求和 $AF(\theta,\phi) = \sum w_x e^{jkd u_x m_x} \cdot \sum w_y e^{jkd u_y m_y}$，叠加单元方向图 $\cos^{0.65}\theta$，动态范围 `-30 dB` 映射至 $r \in [0.030, 0.365]\text{ m}$ | `52×96` 半球网格 + Catmull-Clark 细分，`181×360` 离线精度测试主瓣指向误差 **`0.18°–0.67°`** ✅ |
| **独立可播形变与着色管线** | 120 帧周期 3D Lissajous “8 字形”轨迹（最大偏扫 $\pm 36^\circ$，$f_1 \equiv f_{121}$ 严密闭环）烘焙为 **`62` 个顺序 Shape Keys**（`Basis` + `F_001..F_121` 步长 2 三角交叉淡入）+ `5` 层行进波前环 | 搭配 **`14` 节点 `EMPlasmaLobe` 物体空间径向长度着色器**，打开 `.blend` 按空格原生实时形变 ✅ |

<p align="center">
  <img src="./docs/media/phased_array_hero.webp" alt="8x8 相控阵电磁波束成形 2K Cycles OptiX 静帧主图" width="94%" />
  <br />
  <sub><b>2K Cycles OptiX 主视图（<code>2048×1152</code> · 160 spp · Frame 22）</b>：8×8 沉金微带阵列、64 通道实时移相高度柱、极坐标仰角校准弧、5 层行进波前与 3D 全息主瓣/旁瓣方向图</sub>
</p>

<p align="center">
  <img src="./docs/media/phased_array_beam_sweep.webp" alt="8x8 相控阵 4 关键帧 3D Lissajous 波束扫描轨迹与实测主瓣指向精度" width="96%" />
  <br />
  <sub><b>3D Lissajous 电子波束扫描四关键帧实测（F001 / F022 / F060 / F090）</b>：依次呈现 <code>(33.7°, 0.0°)</code> → <code>(23.9°, 51.6°)</code> → <code>(33.7°, 184.2°)</code> → 近法向 <code>(2.9°, 125.3°)</code> 的平滑波束偏扫、旁瓣重构与 64 通道相位梯度联动</sub>
</p>

<p align="center">
  <img src="./docs/media/blender_gui_phased_array.webp" alt="Blender 5.3.1 实机界面：相控阵视口、62 个 Shape Keys 列表与 14 节点 EMPlasmaLobe 径向等离子体着色器" width="96%" />
  <br />
  <sub><b>Blender <code>5.3.1</code> 实机 GUI 界面实拍（<code>phased_array.blend</code> · Frame 22）</b>：上方 3D 视口展示波束与硬件；下方 Shader Editor 完整呈现 <code>EMPlasmaLobe</code> 14 节点物体空间径向等离子体链路（<code>Texture Coordinate → Vector Math(LENGTH) → Map Range → Color Ramp → Emission / Transparent</code>）；右侧 Object Data 面板可见 <code>RadiationLobe_3D</code> 的 62 个独立 <b>Shape Keys</b>（当前 <code>F_021 = 0.50</code> 绿色关键帧插值中）</sub>
</p>

<details>
<summary>展开查看相控阵四视角空间验真拼图（<code>bkit.inspect</code> Hero / Side / Top / Rear）</summary>
<br />
<p align="center">
  <img src="./docs/media/phased_array_multiview.webp" alt="8x8 相控阵四视角空间验真拼图" width="96%" />
  <br />
  <sub><b>四视角自动空间验真</b>：清晰核验 M6 光学面包板接地（<code>Z = 0</code>）、8×8 沉金阵元对称布局、8 枚镀金六角 SMA 端口与 64 通道相位柱位置关系</sub>
</p>
</details>

<details>
<summary>展开查看核心电磁求解源码片段 ③：<code>bkit/fields.py</code> 向量化 NumPy 阵因子 <code>|AF(θ,φ)|²</code> 与周期 Lissajous 扫描（L48–L118）</summary>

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

### 4. 入门示例场景与 34 项离线自动化验收矩阵（`brass_orrery` + `34/34 pytest`）

<details>
<summary>展开查看入门示例场景：<code>brass_orrery</code> 黄铜机械太阳系仪（1080p Cycles OptiX · 128 spp）</summary>
<br />
<p align="center">
  <img src="./docs/media/brass_orrery_hero.webp" alt="黄铜机械太阳系仪与建筑师书桌 1080p Cycles OptiX 渲染" width="90%" />
  <br />
  <sub><b><code>brass_orrery</code>（<code>example</code> 级场景 · <code>929</code> 行纯代码）</b>：展示 <code>bkit</code> 空间接地体检、程序化齿轮与行星轨道动画及 MCP 热重载，本机 Cycles OptiX（<code>1920×1080</code> / 128 spp）仅需 <code>12 s</code> 完成渲染</sub>
</p>
</details>

本仓库配备 **8 份零 Blender 依赖的离线 `pytest` 单元测试套件（合计 `756 行` / `34` 项断言）**，每次提交均在 GitHub Actions CI 中自动通过 `ruff` 静态检查与全量离线数学/兼容性验证：

| 测试模块 | 用例数 | 核心验证断言与工程不变量 | 状态 |
| --- | :---: | --- | :---: |
| [`test_mech.py`](./tests/test_mech.py) | `6` | 标准模数齿顶/齿根圆解析值、行星配齿/等分/邻轮间隙拒错、2D 渐开线全相位零干涉、轮毂 Z 轴防共面与爆炸端盖正轴向间隙 | **6/6 PASS** ✅ |
| [`test_fields.py`](./tests/test_fields.py) | `7` | 法向阵因子有限性与天顶峰值、电子偏扫主瓣指向对齐、Lissajous 轨迹边界与无缝闭环、径向包络限幅、相位柱贴地与波前防回卷 | **7/7 PASS** ✅ |
| [`test_geometry.py`](./tests/test_geometry.py) | `5` | `AABB` 包围盒不变量与变换、落地/堆叠/对齐平移求解、非预期重叠检测、自动空间审计与四视角相机点位计算 | **5/5 PASS** ✅ |
| [`test_anim_math.py`](./tests/test_anim_math.py) | `4` | 三次 `smoothstep` 边界单调性、`ExplodeSchedule` 闭合/爆炸/逆序回装无缝闭环、3D 标注悬停同步与独立着色材质命名 | **4/4 PASS** ✅ |
| [`test_safe_bpy.py`](./tests/test_safe_bpy.py) | `4` | Cycles GPU 后端 `OPTIX→CUDA→METAL→HIP→ONEAPI→CPU` 优先级回退、Blender 4.x `fcurves` 与 5.x Slotted Action `channelbag` 统一插值 | **4/4 PASS** ✅ |
| [`test_registry_cli.py`](./tests/test_registry_cli.py) | `3` | Blender 可执行文件多路径探测、零 `bpy` 静态发现 `SCENE_SPEC` 与 `bkit list` 退出码验真 | **3/3 PASS** ✅ |
| [`test_runtime.py`](./tests/test_runtime.py) | `3` | 仓库根路径解析、`run_scene` 模块热重载机制与全框架离线无 `bpy` 安全导入 | **3/3 PASS** ✅ |
| [`test_l1_imports.py`](./tests/test_l1_imports.py) | `2` | L1 全部模块（`mesh`/`materials`/`studio`/`anim`）无 `bpy` 导入安全与剖切圆弧角范围校验 | **2/2 PASS** ✅ |

---

## 30 秒离线快速体验（无需安装 Blender）

任意安装了 Python 3.11+ 与 `uv` 的机器均可在 30 秒内完成环境同步、静态检查、场景清单浏览与全部 **34 项** 离线机械/电磁/空间数学回归验证：

```bash
# 1. 克隆仓库并安装锁定依赖
git clone https://github.com/soeasy13142/bkit-studio.git
cd bkit-studio
uv sync --locked

# 2. 运行全部 34 项离线单元测试 + ruff 代码检查（零 Blender 依赖）
uv run ruff check src scenes tests
uv run pytest -v

# 3. 浏览已注册的 4 个代码驱动场景（flagship / example / template）
uv run bkit list
```

> **直接体验可播 3D 成品（无需跑脚本）**：如果你本机已装 Blender 4.2–5.3+，可直接前往 [**GitHub Release `v1.0.0`**](https://github.com/soeasy13142/bkit-studio/releases/tag/v1.0.0) 下载 `planetary_gearbox.blend`（826 KB）、`phased_array.blend`（1.69 MB）或 `brass_orrery.blend`（224 KB），双击打开按 **空格键** 即可原生流畅播放完整动画。

<details>
<summary>展开查看完整 Blender 无头构建、Cycles OptiX 渲染与 <code>mcp-for-blender</code> 热重载命令</summary>

```bash
# A. 检查本机 Blender 版本、内置 NumPy 与 Cycles GPU (OPTIX / CUDA / CPU)
uv run bkit doctor

# B. 一键无头构建场景 + 自动空间审计 + 导出独立可播 .blend
uv run bkit build planetary_gearbox --save-blend outputs/planetary_gearbox.blend
uv run bkit build phased_array --save-blend outputs/phased_array.blend
uv run bkit build brass_orrery --save-blend outputs/brass_orrery.blend

# C. 四视角快速空间验真（Hero / Side / Top / Back）
uv run bkit render planetary_gearbox --blend outputs/planetary_gearbox.blend --mode multiview --resolution 960x540 --samples 32

# D. 渲染 2K Cycles OptiX 静帧海报
uv run bkit render planetary_gearbox --blend outputs/planetary_gearbox.blend --mode hero --resolution 2048x1152 --samples 160
uv run bkit render phased_array --blend outputs/phased_array.blend --mode hero --resolution 2048x1152 --samples 160

# E. 渲染 120 帧无缝动画序列并打包自适应调色板 GIF + VSE MP4
uv run bkit render planetary_gearbox --blend outputs/planetary_gearbox.blend --mode anim --resolution 1280x720 --samples 48
uv run bkit pack-media planetary_gearbox --fps 24 --max-width 720 --mp4
```

**活体 `mcp-for-blender` 会话热重载**（配置示例见 [`.mcp.json.example`](./.mcp.json.example)）：

```python
import sys
sys.path.insert(0, r"<PATH_TO_BKIT_STUDIO>/src")
sys.path.insert(0, r"<PATH_TO_BKIT_STUDIO>")

from bkit.runtime import run_scene
report = run_scene("scenes.planetary_gearbox.build")
```
</details>

---

## 工程方法论：代码即真源 + 离线数学验真 + 双模 CLI / MCP 闭环

为把 Blender 3D 创作纳入可审计、可复现的软件工程流程，本项目沉淀了一套面向代码驱动 3D 与 AI Agent 协作的工程治理闭环：

```mermaid
flowchart TD
    Spec["1. 代码即唯一真源<br/>scenes/&lt;task&gt;/build.py + SceneSpec"] --> Math["2. 纯 NumPy 离线数学求解与 CI 验真<br/>bkit.mech / bkit.fields · 34/34 pytest"]
    Math --> Build["3. 双模场景构建（公制米 · Z-up · 局部原点居中）<br/>无头 bkit build  ∥  MCP run_scene 热重载"]
    Build --> Audit["4. 空间体检与多视角几何验收<br/>spatial.audit_scene() + multiview 四视角"]
    Audit --> Render["5. Cycles OptiX 生产渲染与原生烘焙<br/>独立可播 .blend + 2K 海报 + 120f GIF/MP4"]
```

- **代码即真源（Code as Single Source of Truth）**：所有尺寸、啮合相位、阵列波长与动画关键帧均在 `scenes/<task>/build.py` 中声明，构建前强制 `safe_bpy.reset_scene(configure_metric=True)` 确保 100% 幂等复现。
- **离线先验、再进渲染（Math-First Verification）**：齿面零干涉与波束指向精度在纯 Python/NumPy 测试中先于 Blender 验证，彻底杜绝“渲染 20 分钟后才发现齿轮穿模或波束偏航”。
- **Blender 4.2–5.3 避坑知识库沉淀**：将实机暴露的 11 条高频陷阱（中文界面节点 `KeyError`、Slotted Actions `fcurves` 移除、VSE `strips` 空集合假值、`FFMPEG` 需先设 `media_type="VIDEO"`、MCP 单线程 TCP 串行调用等）系统整理于 [`docs/bpy-pitfalls.md`](./docs/bpy-pitfalls.md) 与 [`AGENTS.md`](./AGENTS.md)。

---

## 目录导航

| 目录 / 文件 | 职责与核心内容 |
| --- | --- |
| [`src/bkit/`](./src/bkit/) | L0–L3 核心工程框架（`16` 模块 / `4,235 行`：安全跨版本封装、AABB 空间审计、工业原语与材质、机械/电磁求解器、无头渲染与 CLI） |
| [`scenes/`](./scenes/) | 已注册代码驱动场景（`planetary_gearbox`、`phased_array`、`brass_orrery`、`_template` 脚手架，合计 `2,229 行`） |
| [`tests/`](./tests/) | `8` 份零 Blender 依赖离线 `pytest` 单元测试套件（`34/34 PASSED`，`756 行`） |
| [`docs/`](./docs/architecture.md) | 中文技术文档（[`architecture.md`](./docs/architecture.md)、[`scene-workflow.md`](./docs/scene-workflow.md)、[`bpy-pitfalls.md`](./docs/bpy-pitfalls.md)）与 [`docs/media/`](./docs/media/) 全套渲染/实机界面素材 |
| [`AGENTS.md`](./AGENTS.md) & [`.mcp.json.example`](./.mcp.json.example) | AI Agent / `mcp-for-blender` 工程协作护栏、串行调用守则与脱敏 MCP 配置模板 |
| [`.github/`](./.github/workflows/ci.yml) & [`CHANGELOG.md`](./CHANGELOG.md) | GitHub Actions 离线 CI（`ruff` + `pytest`）、Issue/PR 模板与 Keep a Changelog 版本里程碑 |

---

## 阶段进展与后续规划（Roadmap）

| 里程碑 / 方向 | 范围与技术路线 | 状态与关键交付 |
| --- | --- | --- |
| **`v0.2.0`** | **L0–L3 框架与双旗舰首版** | ✅ 已完成 — `bkit` 四层架构、二级 `16:1` 行星齿轮箱与 `8×8` 相控阵电磁波束成形、Cycles OptiX 2K/120f 渲染与 `34/34` CI |
| **`v1.0.0`** | **对外展示正式版与 Release 打包** | ✅ 已完成 — 简历级双语展示页、Blender 5.3.1 GUI 实拍、四视角/波束拼图、`brass_orrery` 渲染、工程治理齐套与 `.blend` Release |
| **Track 3（规划）** | **程序化百万面结构生成（`bkit.procedural`）** | 🔜 后续规划 — 输入体块或曲线，经实例化与 Geometry Nodes 编译器生成粗野主义科研基地、轨道空间站与折叠城市 |
| **Track 2 扩展** | **音频频谱驱动磁流体雕塑（`bkit.fields`）** | 🔜 后续规划 — 基于音频 FFT 频谱驱动 Rosensweig 尖峰不稳定性液面与黑铬薄膜干涉材质 |
| **Track 1 扩展** | **镂空陀飞轮机芯 & 六轴机械臂分拣单元（`bkit.mech`）** | 🔜 后续规划 — 擒纵机构与 DH 参数逆运动学联动，原生复用 `ExplodeRig` 与 `CalloutRig` |

---

## 许可证

本项目基于 [MIT License](./LICENSE) 开源，完整版本演进记录详见 [`CHANGELOG.md`](./CHANGELOG.md)。
