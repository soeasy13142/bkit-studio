# `bkit-studio`

> **代码驱动的 Blender 4.2 – 5.x 精密工程框架、AI Agent / MCP 协作范式与电影级 3D 作品集工作室。**

[English](README.md) | [简体中文](README.zh-CN.md)

[![CI](https://github.com/soeasy13142/bkit-studio/actions/workflows/ci.yml/badge.svg)](https://github.com/soeasy13142/bkit-studio/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Blender](https://img.shields.io/badge/Blender-4.2%20LTS%20%E2%80%93%205.3-orange.svg)](https://www.blender.org/)
[![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB.svg)](https://www.python.org/)

**`bkit-studio`** 将 Blender 升级为可复用、可单元测试、可一键命令行复现的 Python + NumPy 精密 3D 工程平台。以下全部旗舰作品均为 **100% 代码程序化生成**——零手工建模、零外部付费资产、无需向 Blender 内置 Python 手动装第三方包，且生成的 `.blend` 工程文件在 Blender 中打开按空格即可**脱离 Python 原生独立播放完整动画**。

---

## 旗舰作品展示（本机 Cycles OptiX 实机渲染）

### 1. 精密二级行星减速齿轮箱（`16:1`）— 精确渐开线啮合与一键爆炸拆解

二级阶梯式高扭矩工业行星减速器（一级 $m=3.8\text{ mm}, Z=18/18/54, 3$ 行星轮, $4:1$；二级 $m=4.6\text{ mm}, Z=18/18/54, 4$ 黄铜行星轮, $4:1$；总减速比 $16:1$）。全部外齿与内齿圈基于严格 $20^\circ$ 零根切渐开线方程生成并通过离线零穿模干涉测试，配备 $120^\circ$ 精密剖切钛合金壳体、光学折射亚克力观察罩、深沟球轴承、M6 内六角紧固件，以及由 `ExplodeRig` + `CalloutRig` 驱动的分级轴向/径向爆炸拆解与 3D 工程引线标注动画。

| 闭合剖切啮合视图（2K Cycles OptiX） | 分级爆炸拆解 + 3D 工程标注（2K Cycles OptiX） |
| :---: | :---: |
| ![行星减速齿轮箱闭合视图](docs/media/planetary_gearbox_closed.png) | ![行星减速齿轮箱爆炸拆解视图](docs/media/planetary_gearbox_exploded.png) |

<p align="center">
  <img src="docs/media/planetary_gearbox_loop.gif" alt="行星减速齿轮箱 120 帧无缝循环动画" width="760" />
  <br />
  <em>120 帧 @ 24fps 无缝循环（Cycles OptiX）：精密啮合运转 → 分级爆炸与 3D 参数标注 → 平滑回装闭合。</em>
</p>

---

### 2. 3D 相控阵电磁波束成形（`8×8`）— 物理阵因子动态可视化

架设于暗夜光学面包板实验台上的 $8 \times 8$ 沉金微带贴片天线阵列（阵元间距 $d = 0.5\lambda$、Rogers 高频板材、镀金 SMA 同轴射频接口与 64 通道实时相位柱阵列），上方呈现由向量化 NumPy 实时求解阵因子 $|AF(\theta,\phi)|^2$ 驱动的 3D 全息辐射方向图与行进电磁波前环。全部 120 帧形变烘焙为 Blender 原生 **Shape Keys + 物体空间径向等离子体着色器 + 原生 F-Curve 关键帧**，双击 `.blend` 即可直接播放。

| 3D 辐射方向图与射频硬件（2K Cycles OptiX） | 120 帧三维电子波束扫描循环 |
| :---: | :---: |
| ![相控阵电磁波束成形主图](docs/media/phased_array_hero.png) | ![相控阵 120 帧循环动画](docs/media/phased_array_loop.gif) |

---

## 核心工程能力

- **L0 安全内核与空间体检（`safe_bpy` / `geometry` / `spatial` / `runtime` / `inspect`）**：全公制米与 Z-up 统一坐标系，按 `node.type` 查找着色器节点（无视中英文界面差异），兼容 Blender 4.x 与 5.3 Slotted Actions，自动探测 `OPTIX → CUDA → CPU` 与 `AgX` 色彩管理。
- **L1 通用影棚与动画管线（`mesh` / `materials` / `studio` / `anim`）**：局部原点安全的 CNC 倒角/轴承/螺栓/剖切壳体原语、程序化金属/光学亚克力/沉金 PCB/径向等离子体着色器、暗调工业影棚与射频光学实验台，以及通用的分级爆炸器 `ExplodeRig` 与 3D 工程标注器 `CalloutRig`。
- **L2 纯 NumPy 离线可测领域求解器（`mech` / `fields` / `procedural`）**：渐开线外/内齿形与行星配齿校验、2D 齿面全相位零干涉单测、相控阵阵因子与波束指向精度单测，CI 中零 Blender 即可严格验证物理与几何正确性。
- **L3 统一注册表与 CLI（`registry` / `render` / `cli`）**：自动探测本机 Blender（支持 `BKIT_BLENDER_BIN`、`PATH`、Steam 安装路径与标准 `Blender Foundation` 目录），同时 100% 保留 `mcp-for-blender` 活体会话热重载能力。

---

## 快速上手

### 环境要求
- **Blender 4.2 LTS – 5.3+**（支持官网安装版或 Steam 版；有无独显均可，Cycles 自动按 `OPTIX → CUDA → CPU` 降级）。
- **`uv`**（Python 3.11+）。

### 1. 安装依赖并运行离线自检

```bash
git clone https://github.com/soeasy13142/bkit-studio.git
cd bkit-studio
uv sync
uv run pytest -v
uv run bkit doctor
uv run bkit list
```

### 2. 一条命令无头构建与 Cycles 渲染

```bash
# 构建场景 + 空间体检 + 保存可独立播放的 .blend
uv run bkit build planetary_gearbox --save-blend outputs/planetary_gearbox.blend
uv run bkit build phased_array --save-blend outputs/phased_array.blend

# 渲染 2K Cycles OptiX 静帧海报
uv run bkit render planetary_gearbox --blend outputs/planetary_gearbox.blend --mode hero --resolution 2048x1152 --samples 160
uv run bkit render phased_array --blend outputs/phased_array.blend --mode hero --resolution 2048x1152 --samples 160

# 渲染 120 帧无缝循环动画并打包 GIF/MP4
uv run bkit render planetary_gearbox --blend outputs/planetary_gearbox.blend --mode anim --resolution 1280x720 --samples 48
uv run bkit pack-media planetary_gearbox --fps 24 --max-width 720 --mp4
```

### 3. `mcp-for-blender` 活体热重载协作

参阅 [AGENTS.md](AGENTS.md) 与 [docs/scene-workflow.md](docs/scene-workflow.md)，在活体 Blender 中通过 `bkit.runtime.run_scene` 热重载迭代场景。

---

## 演进路线图（Roadmap）

- **方向 3 — 程序化百万面结构生成（`bkit.procedural`）**：输入简单体块或曲线，基于实例化与 Geometry Nodes 自动生长粗野主义混凝土科研基地、模块化轨道空间站与折叠城市。
- **音频频谱驱动磁流体雕塑（`bkit.fields`）**：基于音频 FFT 频谱实时驱动 Rosensweig 尖峰不稳定性液面与黑铬薄膜干涉材质。
- **镂空陀飞轮机芯 & 六轴机械臂分拣单元（`bkit.mech`）**：擒纵机构与 DH 逆运动学联动，直接复用 `ExplodeRig` 与 `CalloutRig`。

---

## 开源协议

本项目基于 [MIT License](LICENSE) 开源。
