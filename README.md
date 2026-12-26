<div align="center">

# bkit-studio

**代码驱动 Blender 4.2–5.3 精密工程工作室 · 纯 NumPy 机械/电磁求解 × Cycles OptiX × CLI / MCP**

**简体中文** | [English](./README.en.md)

[![Release: v1.0.0](https://img.shields.io/badge/Release-v1.0.0-2ea44f.svg)](https://github.com/soeasy13142/bkit-studio/releases/tag/v1.0.0)
[![CI](https://github.com/soeasy13142/bkit-studio/actions/workflows/ci.yml/badge.svg)](https://github.com/soeasy13142/bkit-studio/actions/workflows/ci.yml)
[![Blender: 4.2 LTS – 5.3.1](https://img.shields.io/badge/Blender-4.2%20LTS%20%E2%80%93%205.3.1-EA7600.svg)](https://www.blender.org/)
[![Tests: 34/34 pytest](https://img.shields.io/badge/Offline%20Tests-34%2F34%20Passed-brightgreen.svg)](./tests/)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](./LICENSE)

<br />

<table>
  <tr>
    <td width="50%" align="center">
      <img src="./docs/media/planetary_gearbox_loop.webp" alt="二级 16:1 精密行星减速齿轮箱 120 帧 Cycles OptiX 无缝循环动画" width="100%" /><br />
      <sub><b>旗舰 ① · 二级 16:1 精密行星减速齿轮箱</b><br />零根切渐开线啮合（<code>0/504</code> 干涉）→ 分级爆炸与 3D 标注 → 平滑回装</sub>
    </td>
    <td width="50%" align="center">
      <img src="./docs/media/phased_array_loop.webp" alt="8x8 相控阵电磁波束成形 120 帧 3D 电子扫描循环动画" width="100%" /><br />
      <sub><b>旗舰 ② · 8×8 相控阵电磁波束成形（±36°）</b><br />向量化 NumPy <code>|AF(θ,φ)|²</code> → <code>62</code> 个独立 Shape Keys + <code>64</code> 通道相位矩阵</sub>
    </td>
  </tr>
</table>

<sub>全部 3D 几何、PBR/等离子体着色器、关键帧与 Cycles OptiX 渲染均由 <b>100% Python + NumPy 程序化生成</b>（零手工建模、零付费资产、零 Blender 侧 pip 侵入）<br />👉 前往 <a href="https://github.com/soeasy13142/bkit-studio/releases/tag/v1.0.0"><b>GitHub Release v1.0.0</b></a> 直接下载 <code>.blend</code>，在 Blender 中按 <b>空格键</b> 即可脱离 Python 原生独立播放</sub>

</div>

---

## 核心工程亮点

`bkit-studio` 将 **Blender 4.2 LTS – 5.3+** 封装为**可离线单元测试、一键命令行复现、支持 MCP 热重载**的代码驱动 3D 工程框架，彻底解耦底层物理/数学求解与 Blender 渲染管线：

- **精密机械零干涉求解（[`bkit.mech`](./src/bkit/mech.py)）**：纯 NumPy 生成 20° 零根切（`Z ≥ 17`）外/内渐开线齿廓，自动校验同心/等分/邻轮间隙约束；2D 射线法全相位齿面啮合检测达到 **`0 / 504` 干涉**。
- **物理相控阵与原生可播烘焙（[`bkit.fields`](./src/bkit/fields.py)）**：可分离复指数向量化求解 8×8 阵列辐射方向图 `|AF(θ,φ)|²`，±36° 周期 Lissajous 扫描主瓣指向误差 **`0.18°–0.67°`**；烘焙为 **`62` 个独立 Shape Keys** + `14` 节点物体空间径向等离子体着色器，零 Python 帧回调即可原生播放。
- **Blender 4.2–5.3 跨版本安全内核（[`bkit.safe_bpy`](./src/bkit/safe_bpy.py)）**：统一适配 Blender 4.x `action.fcurves` 与 5.x Slotted Actions、VSE `strips`、`node.type` 语言无关节点检索，以及 Cycles `OPTIX → CUDA → CPU` + `AgX` 自动回退。
- **空间自动体检与双模工作流（[`bkit.spatial`](./src/bkit/spatial.py) · [`bkit.cli`](./src/bkit/cli.py)）**：强制公制米（`1 BU = 1 m`）Z-up 规范与世界 AABB 落地/碰撞审计；同一套 `SceneSpec` 场景同时支持**无头 CLI 一键构建渲染**与 **`mcp-for-blender` 活体热重载**。
- **零 Blender 离线回归与 CI（[`tests/`](./tests/)）**：数学求解、空间体检、爆炸曲线与 4.x/5.x 动作插值全量离线覆盖，**`34 / 34 pytest` 通过**、`ruff` 零告警、GitHub Actions CI 全绿。

---

## 旗舰作品与实机演示

### ① 二级 16:1 精密行星减速齿轮箱

[`scenes/planetary_gearbox/build.py`](./scenes/planetary_gearbox/build.py) · [120 帧高清 MP4](./docs/media/planetary_gearbox_loop.mp4)

一级高速级 `m = 3.8 mm`（3 行星轮）× 二级高扭级 `m = 4.6 mm`（4 黄铜行星轮），配齿 `18 / 18 / 54`、总减速比 **`16:1`**，**`0 / 504`** 全相位零干涉；配 120° 光学折射亚克力剖切壳体、深沟球轴承与 M6/M8 紧固件，`120` 帧闭环驱动 `ExplodeRig` 四级错峰爆炸与 `CalloutRig` 3D 工程标注。

<table>
  <tr>
    <td width="50%" align="center">
      <img src="./docs/media/planetary_gearbox_closed.webp" alt="行星减速齿轮箱闭合剖切啮合视图（2K Cycles OptiX）" width="100%" /><br />
      <sub><b>闭合剖切啮合视图（2K Cycles OptiX · 160 spp）</b></sub>
    </td>
    <td width="50%" align="center">
      <img src="./docs/media/planetary_gearbox_exploded.webp" alt="行星减速齿轮箱分级爆炸拆解与 3D 工程标注（2K Cycles OptiX）" width="100%" /><br />
      <sub><b>四级爆炸拆解 + 3D 工程标注（2K Cycles OptiX · 160 spp）</b></sub>
    </td>
  </tr>
</table>

### ② 8×8 相控阵电磁波束成形

[`scenes/phased_array/build.py`](./scenes/phased_array/build.py) · [120 帧高清 MP4](./docs/media/phased_array_loop.mp4)

`8×8` 沉金微带贴片阵列（`d = 0.5λ`，Rogers 4350B 基板 + 8 枚镀金 SMA 端口 + M6 光学面包板），同步驱动 **64 通道移相柱**与 **5 层行进波前**；3D 全息主瓣/旁瓣烘焙为 **`62` 个顺序 Shape Keys**，±36° Lissajous 电子扫描主瓣指向误差仅 **`0.18°–0.67°`**。

<table>
  <tr>
    <td width="50%" align="center">
      <img src="./docs/media/phased_array_hero.webp" alt="8x8 相控阵电磁波束成形 2K Cycles OptiX 静帧主图" width="100%" /><br />
      <sub><b>2K Cycles OptiX 主视图（160 spp · Frame 22）</b></sub>
    </td>
    <td width="50%" align="center">
      <img src="./docs/media/phased_array_beam_sweep.webp" alt="8x8 相控阵 4 关键帧 3D Lissajous 波束扫描实测" width="100%" /><br />
      <sub><b>3D Lissajous 四关键帧扫描实测（F001 / F022 / F060 / F090）</b></sub>
    </td>
  </tr>
</table>

### 原生 `.blend` 实机验证（Blender 5.3.1 GUI）

[**GitHub Release `v1.0.0`**](https://github.com/soeasy13142/bkit-studio/releases/tag/v1.0.0) 直接提供全部开箱即播成品（`planetary_gearbox.blend` 826 KB · `phased_array.blend` 1.69 MB · `brass_orrery.blend` 224 KB），双击打开按 **空格键** 即可原生播放，零脚本依赖：

<table>
  <tr>
    <td width="50%" align="center">
      <img src="./docs/media/blender_gui_planetary_gearbox.webp" alt="Blender 5.3.1 实机界面：行星齿轮箱爆炸态、Outliner 装配树与 120 帧时间轴" width="100%" /><br />
      <sub><b><code>planetary_gearbox.blend</code></b>：6 组结构集合 + F-Curve 爆炸关键帧</sub>
    </td>
    <td width="50%" align="center">
      <img src="./docs/media/blender_gui_phased_array.webp" alt="Blender 5.3.1 实机界面：相控阵 62 个 Shape Keys 与 14 节点等离子体着色器" width="100%" /><br />
      <sub><b><code>phased_array.blend</code></b>：<code>62</code> 个独立 Shape Keys + <code>14</code> 节点径向等离子体着色器</sub>
    </td>
  </tr>
</table>

<details>
<summary><b>更多演示</b>：四视角空间验真拼图（<code>bkit.inspect</code>）&amp; 入门示例 <code>brass_orrery</code>（黄铜太阳系仪）</summary>

<br />

<table>
  <tr>
    <td width="50%" align="center">
      <img src="./docs/media/planetary_gearbox_multiview.webp" alt="行星齿轮箱四视角空间验真拼图" width="100%" /><br />
      <sub><b>行星齿轮箱四视角验真</b>（Hero / Axial / Top / Rear）</sub>
    </td>
    <td width="50%" align="center">
      <img src="./docs/media/phased_array_multiview.webp" alt="8x8 相控阵四视角空间验真拼图" width="100%" /><br />
      <sub><b>相控阵四视角验真</b>（接地 <code>Z=0</code> / 阵列对称 / SMA 端口）</sub>
    </td>
  </tr>
</table>

<p align="center">
  <img src="./docs/media/brass_orrery_hero.webp" alt="黄铜机械太阳系仪 1080p Cycles OptiX 渲染" width="84%" /><br />
  <sub><b>入门示例 <code>brass_orrery</code></b>（<a href="./scenes/brass_orrery/build.py"><code>scenes/brass_orrery/build.py</code></a>）：空间接地审计与程序化行星齿轮示例，1080p Cycles OptiX（128 spp）实机渲染 <code>12 s</code></sub>
</p>

</details>

---

## L0–L3 分层架构

```mermaid
flowchart LR
    L0["L0 · 安全内核与空间体检<br/>safe_bpy · geometry · spatial<br/>runtime · inspect"] --> L1["L1 · 原语、材质与动画<br/>mesh · materials · studio<br/>anim (ExplodeRig / CalloutRig)"]
    L1 --> L2["L2 · 纯 NumPy 领域求解器<br/>mech · fields · procedural"]
    L2 --> L3["L3 · 注册表、无头渲染与 CLI<br/>registry · render · cli"]
```

完整模块职责、零 `bpy` 离线契约与新增场景规范详见 [**架构设计指南 (`docs/architecture.md`)**](./docs/architecture.md)。

---

## 30 秒快速上手

- **零环境直接体验 3D 成品**：前往 [**GitHub Release `v1.0.0`**](https://github.com/soeasy13142/bkit-studio/releases/tag/v1.0.0) 下载 `.blend`，在 Blender 4.2–5.3+ 中双击打开并按 **空格键** 播放。
- **离线运行全部 34 项机械 / 电磁 / 空间测试（无需安装 Blender）**：

```bash
git clone https://github.com/soeasy13142/bkit-studio.git && cd bkit-studio
uv sync --locked
uv run ruff check src scenes tests && uv run pytest -v   # 34/34 PASSED
uv run bkit list
```

<details>
<summary>展开查看 Blender 无头构建、Cycles OptiX 渲染与 <code>mcp-for-blender</code> 热重载命令</summary>

```bash
# 检查本机 Blender 版本、内置 NumPy 与 Cycles GPU (OPTIX / CUDA / CPU)
uv run bkit doctor

# 一键无头构建 + 自动空间审计 + 导出独立可播 .blend
uv run bkit build planetary_gearbox --save-blend outputs/planetary_gearbox.blend
uv run bkit build phased_array --save-blend outputs/phased_array.blend

# 四视角空间验真 / 2K 海报 / 120 帧动画与 GIF·MP4 打包
uv run bkit render planetary_gearbox --blend outputs/planetary_gearbox.blend --mode multiview --resolution 960x540 --samples 32
uv run bkit render planetary_gearbox --blend outputs/planetary_gearbox.blend --mode hero --resolution 2048x1152 --samples 160
uv run bkit render planetary_gearbox --blend outputs/planetary_gearbox.blend --mode anim --resolution 1280x720 --samples 48
uv run bkit pack-media planetary_gearbox --fps 24 --max-width 720 --mp4
```

**活体 `mcp-for-blender` 热重载**（配置见 [`.mcp.json.example`](./.mcp.json.example)，完整流程见 [`docs/scene-workflow.md`](./docs/scene-workflow.md)）：

```python
import sys
sys.path.insert(0, r"<PATH_TO_BKIT_STUDIO>/src")
sys.path.insert(0, r"<PATH_TO_BKIT_STUDIO>")
from bkit.runtime import run_scene
report = run_scene("scenes.planetary_gearbox.build")
```

</details>

---

## 文档与协议

- [**架构设计指南**](./docs/architecture.md) — L0–L3 分层模块清单、工程契约与场景扩展接口
- [**场景工程工作流**](./docs/scene-workflow.md) — 无头 CLI 构建渲染与 `mcp-for-blender` 热重载指南
- [**Blender 4.2–5.3 避坑手册**](./docs/bpy-pitfalls.md) — 跨版本 API、中文界面与 MCP 实机排坑记录
- [**`AGENTS.md`**](./AGENTS.md) · [**`CHANGELOG.md`**](./CHANGELOG.md) · 基于 [**MIT License**](./LICENSE) 开源
