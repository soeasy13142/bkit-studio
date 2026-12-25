# Changelog

本项目遵循 [Keep a Changelog](https://keepachangelog.com/zh-CN/1.1.0/) 风格记录版本里程碑与关键工程演进。

## [Unreleased]

### Changed
- **README 展示媒体 WebP 瘦身优化（`docs/media/`）**：将 9 张静态 PNG（`11.05 MB`）无损感转为 WebP（`0.88 MB`，`-92.0%`），并将 2 张 60 帧 GIF（`13.35 MB`）升级为全 120 帧 `@ 24fps` 真彩动态 WebP（`2.28 MB`，`-83.0%`）；README 总图片体积从 `24.39 MB` 降至 `3.16 MB`（`-87.1%`），同步更新 `README.md` 与 `README.en.md` 引用。

### Planned
- **Track 3 — 程序化百万面结构生成（`bkit.procedural`）**：基于实例化与 Geometry Nodes 编译器的粗野主义科研前哨站、模块化轨道空间站与折叠城市生成器。
- **音频频谱驱动磁流体雕塑（`bkit.fields`）**：基于 FFT 频谱驱动 Rosensweig 尖峰不稳定性液面与黑铬薄膜干涉着色器。
- **镂空陀飞轮机芯 & 六轴机械臂分拣单元（`bkit.mech`）**：擒纵机构与 DH 参数逆运动学，直接复用 `ExplodeRig` 与 `CalloutRig`。

---

## [1.0.0] - 2026-12-25

对外展示正式里程碑版本：完成 **作品集级中英双语展示页重构、Blender 5.3.1 实机 GUI / 多视角空间验真 / 波束扫描轨迹 / `brass_orrery` 视觉素材齐套、仓库工程治理补齐与独立可播 `.blend` Release 打包**。

### Added
- **作品集级双语主页（`README.md` 简体中文主展示页 + `README.en.md` 完整英文版）**：
  - 采用居中双旗舰并排动态首屏、核心实测指标 KPI 速览表、软件与工程能力矩阵、L0–L3 分层架构图、双旗舰数学/物理参数表、折叠核心源码片段、34 项离线 `pytest` 验证矩阵与 30 秒离线快速体验指引。
- **全套实机与诊断视觉证据（`docs/media/`）**：
  - 新增 2 张本机 **Blender 5.3.1 实机 GUI 界面截屏**：`blender_gui_planetary_gearbox.png`（第 76 帧爆炸态 + Outliner 装配层级树 + 120 帧 Timeline）与 `blender_gui_phased_array.png`（第 22 帧波束态 + 62 个 Shape Keys 列表 + 14 节点 `EMPlasmaLobe` 径向等离子体着色器节点图）。
  - 新增 3 张工程验收拼图：`planetary_gearbox_multiview.png`、`phased_array_multiview.png`（4 视角空间验真）与 `phased_array_beam_sweep.png`（4 关键帧 3D Lissajous 电子波束扫描轨迹）。
  - 新增 `brass_orrery_hero.png`（`1920×1080` / 128 spp Cycles OptiX 示例场景实机渲染）。
- **仓库治理与协作模板**：
  - 新增 `CHANGELOG.md`、`.gitattributes`（规范源码 LF 与媒体/工程二进制）、`.mcp.json.example`（脱敏 `mcp-for-blender` 配置示例）、`.github/ISSUE_TEMPLATE/` 与 `.github/PULL_REQUEST_TEMPLATE.md`。
- **GitHub Release `v1.0.0` 独立可播工程附件**：
  - 随 Release 提供 `planetary_gearbox.blend`、`phased_array.blend`、`brass_orrery.blend` 三个开箱即播工程文件，Blender 打开按空格即可脱离 Python 完整播放动画。

### Changed
- 统一双语命名规范为简体中文 `README.md` + 英文 `README.en.md`，移除旧 `README.zh-CN.md`。
- 将 `docs/architecture.md` 与 `docs/scene-workflow.md` 统一为中文主述（保留英文技术专有名词），并与 `docs/bpy-pitfalls.md` 完善互链导航。
- 升级包版本至 `1.0.0`（`pyproject.toml` 与 `uv.lock` 同步锁定）。

---

## [0.2.0] - 2026-12-25

框架与双旗舰首版发布：完成 **L0–L3 代码驱动 Blender 4.2–5.3 工程框架、两大 Cycles OptiX 旗舰作品与离线 CI 闭环**。

### Added
- **L0–L3 `bkit` 核心框架（`src/bkit/`，16 模块 / 4,235 行）**：
  - **L0 安全内核与空间引擎**：`safe_bpy`（Cycles `OPTIX → CUDA → CPU` 与 `AgX`、`bl_rna` 枚举探测、`node.type` 安全查找、Blender 4.x/5.x Slotted Actions 统一关键帧插值、安全检查点）、`geometry`、`spatial`（世界 AABB 落地/对齐/堆叠与 `audit_scene()` 自动体检）、`runtime`（MCP 热重载）、`inspect`。
  - **L1 通用原语、材质与动画管线**：`mesh`（局部原点居中倒角/管件/剖切壳体/深沟球轴承/内六角螺栓）、`materials`（拉丝钛/硬化钢/阳极氧化铝/黄铜/光学亚克力/Rogers PCB/沉金/径向等离子体着色器）、`studio`（工业影棚与射频光学面包板实验台）、`anim`（分级爆炸器 `ExplodeRig` 与 3D 工程标注器 `CalloutRig`）。
  - **L2 纯 NumPy 离线领域求解器**：`mech`（零根切 $20^\circ$ 渐开线外/内齿形、行星配齿/相邻干涉/2D 全相位零干涉检测）、`fields`（$M \times N$ 平面相控阵阵因子 $|AF(\theta,\phi)|^2$、周期 Lissajous 波束扫描、独立 Shape Keys 烘焙、64 通道相位柱与行进波前环）、`procedural`（Track 3 扩展协议）。
  - **L3 注册表、无头渲染与统一 CLI**：`registry`（`SceneSpec` 自动发现与 Blender 多路径探测）、`render`（无头 Cycles OptiX 静帧/多视角/动画与 VSE MP4/Pillow GIF 打包）、`cli`（`bkit list / doctor / build / render / pack-media`）。
- **旗舰作品与示例场景（`scenes/`，4 个注册场景）**：
  - `planetary_gearbox`（`flagship`）：二级 `16:1` 精密行星减速齿轮箱（`135` 对象 / `78,956` 面），全相位 `504/504` 啮合零干涉，120 帧分级爆炸拆解与 3D 工程标注无缝循环。
  - `phased_array`（`flagship`）：`8×8` 相控阵电磁波束成形实验台（`135` 对象 / `62` 个独立 Shape Keys / 64 通道相位柱），120 帧 $\pm 36^\circ$ 3D 电子波束扫描无缝循环。
  - `brass_orrery`（`example`）：黄铜机械太阳系仪与建筑师书桌入门示例。
  - `_template`（`template`）：最小化可复现 `SceneSpec` 场景脚手架。
- **离线验证与 CI 闭环（`tests/` & `.github/workflows/ci.yml`）**：
  - 8 个离线测试文件共 **`34/34 PASSED`**（零 Blender 依赖即可在 GitHub Actions 完整验证渐开线齿面零干涉、行星运动学、相控阵波束指向精度、爆炸时间轴平滑性与 Blender 4.x/5.x 动作插值兼容）。
