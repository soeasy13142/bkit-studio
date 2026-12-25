# `bkit-studio` 架构设计指南

[返回项目主页](../README.md) · [场景工程工作流](./scene-workflow.md) · [Blender 4.2–5.x 避坑手册](./bpy-pitfalls.md)

`bkit-studio` 将**纯数学/物理离线求解**与 **Blender 场景构建/渲染** 彻底解耦，确保复杂 3D 工程项目具备可模块化复用、可离线单元测试、可一键命令行复现，并无缝兼容 **Blender 4.2 LTS – 5.3+**。

---

## L0 – L3 四层工程架构

```mermaid
flowchart TB
    subgraph L3["L3 · 场景注册表、无头渲染与统一 CLI"]
        CLI["bkit.cli (list / doctor / build / render / pack-media)"]
        REG["bkit.registry (SceneSpec 自动发现 & Blender 多路径探测)"]
        RND["bkit.render (无头 Cycles OptiX 渲染 & VSE MP4 / GIF 打包)"]
    end

    subgraph L2["L2 · 纯 NumPy 领域求解器 + Blender 几何桥接"]
        MECH["bkit.mech (20° 零根切渐开线齿形、行星运动学与 2D 零干涉检测)"]
        FIELDS["bkit.fields (相控阵阵因子 |AF|²、62-Key 独立形变与电磁波前)"]
        PROC["bkit.procedural (Track 3 程序化建筑/实例化协议接口)"]
    end

    subgraph L1["L1 · 工业原语、程序化材质与动画管线"]
        MESH["bkit.mesh (局部原点安全 CNC 倒角 / 轴承 / 螺栓 / 剖切壳体)"]
        MAT["bkit.materials (node.type 安全 PBR 金属 / 光学亚克力 / 等离子体着色器)"]
        STD["bkit.studio (暗调工业影棚 & 射频光学面包板实验台)"]
        ANIM["bkit.anim (Slotted Action 兼容、ExplodeRig 分级爆炸、CalloutRig 3D 标注)"]
    end

    subgraph L0["L0 · 核心安全内核与空间体检引擎"]
        SAFE["bkit.safe_bpy (Cycles OPTIX/AgX、bl_rna 枚举探测、安全检查点)"]
        GEO["bkit.geometry + bkit.spatial (纯 Python 世界 AABB 落地/对齐/重叠体检)"]
        RT["bkit.runtime + bkit.inspect (MCP 热重载 & 多视角构图定位)"]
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

---

## 模块清单与职责边界（`src/bkit/` · 16 模块 / 4,235 行）

| 层级 | 模块文件 | 行数 | 运行时依赖 | 核心职责 |
| :--- | :--- | ---: | :--- | :--- |
| **L0** | [`safe_bpy.py`](../src/bkit/safe_bpy.py) | `325` | 延迟导入 `bpy` | Cycles `OPTIX → CUDA → CPU` 与 `AgX` 配置、`bl_rna` 枚举探测、`node.type` 安全查找、Blender 4.x/5.x Slotted Actions 统一插值、`copy=True` 检查点 |
| **L0** | [`geometry.py`](../src/bkit/geometry.py) | `306` | 纯 Python 标准库 | 不可变 `AABB` 包围盒变换、落地/对齐/堆叠平移向量求解、重叠检测与自动多视角相机点位计算 |
| **L0** | [`spatial.py`](../src/bkit/spatial.py) | `187` | 延迟导入 `bpy`/`mathutils` | 强制刷新 `view_layer` 与 `evaluated_depsgraph` 读取世界包围盒，执行 `audit_scene()` 自动空间体检 |
| **L0** | [`runtime.py`](../src/bkit/runtime.py) | `82` | 纯 Python 标准库 | 仓库根目录探测、前缀级模块热重载（`reload_prefix`）与 `run_scene()` 活体会话单入口 |
| **L0** | [`inspect.py`](../src/bkit/inspect.py) | `67` | 延迟导入 `bpy` | 多视角（Hero / Side / Top / Back）相机 framing 辅助与视口定位 |
| **L1** | [`mesh.py`](../src/bkit/mesh.py) | `512` | 延迟导入 `bmesh` | 严格围绕局部原点 `(0,0,0)` 构建倒角立方体、管件、法向安全剖切壳体、深沟球轴承、法兰盘与内六角螺栓 |
| **L1** | [`materials.py`](../src/bkit/materials.py) | `378` | 延迟导入 `bpy` | 全部按 `node.type` 构建拉丝钛、硬化钢、阳极氧化铝、机械黄铜、光学亚克力、Rogers 4350B PCB、沉金焊盘与物体空间径向等离子体着色器 |
| **L1** | [`studio.py`](../src/bkit/studio.py) | `295` | 延迟导入 `bpy` | 暗调三点布光工业影棚（`build_industrial_studio`）与带沉孔阵列的射频光学面包板实验台（`build_rf_lab_studio`） |
| **L1** | [`anim.py`](../src/bkit/anim.py) | `378` | 延迟导入 `bpy` | `ExplodeSchedule` 三次平滑阶梯时间轴、`ExplodeRig` 分级轴/径向爆炸烘焙器与 `CalloutRig` 面向相机 3D 工程标注器 |
| **L2** | [`mech.py`](../src/bkit/mech.py) | `504` | `numpy` + 延迟 `bmesh` | $20^\circ$ 零根切渐开线外/内齿 2D 轮廓求解、`PlanetaryStageSpec` 配齿/等分/邻轮间隙校验、2D 射线法全相位齿面零干涉检测与 3D 齿轮构建 |
| **L2** | [`fields.py`](../src/bkit/fields.py) | `443` | `numpy` + 延迟 `bpy` | 平面 $M \times N$ 相控阵可分离阵因子 $|AF(\theta,\phi)|^2$ 向量化求解、周期 Lissajous 扫描轨迹、独立 Shape Keys 辐射瓣烘焙、64 通道相位柱与电磁波前环 |
| **L2** | [`procedural.py`](../src/bkit/procedural.py) | `30` | 纯 Python 标准库 | Track 3 程序化建筑/百万面实例化生成器协议接口（`ProceduralGenerator`） |
| **L3** | [`registry.py`](../src/bkit/registry.py) | `157` | 纯 Python 标准库 | 零 `bpy` 静态发现 `scenes/*/build.py` 中的 `SCENE_SPEC`，跨平台自动定位本机 Blender 可执行文件 |
| **L3** | [`render.py`](../src/bkit/render.py) | `267` | 标准库 + `Pillow`（打包 GIF） | 无头子进程调度构建/静帧/多视角/序列帧渲染，以及 Blender VSE `strips` 跨版本 MP4 合成与 Pillow 自适应调色板 GIF 打包 |
| **L3** | [`cli.py`](../src/bkit/cli.py) | `277` | 标准库 | 统一 `bkit` 命令行入口：`list`、`doctor`、`build`、`render`、`pack-media` |
| **包入口** | [`__init__.py`](../src/bkit/__init__.py) | `27` | 纯 Python 标准库 | 暴露常用空间、注册表与热重载符号，确保离线导入零 `bpy` 依赖 |

---

## 核心工程契约（Engineering Contracts）

1. **纯数学模块零 Blender 依赖，离线 CI 可严格验真**
   - `bkit.geometry`、`bkit.runtime`、`bkit.registry`、`bkit.mech`（渐开线齿形、行星装配方程与 2D 零干涉判定）、`bkit.fields`（阵因子 $|AF(\theta,\phi)|^2$、相移矩阵与扫描周期闭环）及 `bkit.anim`（爆炸时间轴与标注显隐函数）均可在标准 Python + NumPy 环境下离线运行并通过 `pytest` 回归验证，无需在 CI 中安装 Blender。
   - 所有依赖 `bpy` / `bmesh` / `mathutils` 的代码均延迟导入于函数内部。
2. **产出 `.blend` 工程脱离 Python 独立可播**
   - 机械啮合旋转、分级爆炸与 3D 工程标注直接烘焙为标准 F-Curve 关键帧，由 `safe_bpy.set_action_interpolation` 同步适配 Blender 4.x `action.fcurves` 与 Blender 5.x Slotted Action `channelbag`。
   - 3D 相控阵辐射方向图在构建阶段即烘焙为 62 个顺序 **Shape Keys**，配合**物体空间径向等离子体着色器**（`ShaderNodeTexCoord → VectorMath(LENGTH) → MapRange → ColorRamp → Emission / Transparent`），在 Blender GUI 中双击打开按空格即可实时播放，零帧回调脚本、零外部 Alembic 缓存依赖。
3. **双模执行闭环（无头 CLI × 活体 MCP）**
   - **无头 CLI**：`uv run bkit build / render / pack-media` 自动探测本机 Blender（优先级：`--blender` → `BKIT_BLENDER_BIN` → `PATH` → Steam / `Blender Foundation` 标准目录），实现一条命令可复现。
   - **活体 MCP**：通过 `mcp-for-blender` 调用 `bkit.runtime.run_scene("scenes.<task>.build")` 实现毫秒级模块热重载与实机视口迭代。

---

## 新增场景接入规范

1. 复制 [`scenes/_template/`](../scenes/_template/) 为 `scenes/<your_scene>/`（包含 `__init__.py` 与 `build.py`）。
2. 在 `build.py` 顶层导出 `SCENE_SPEC = SceneSpec(name="<your_scene>", module="scenes.<your_scene>.build", ...)` 与 `build(...) -> dict[str, object]`。
3. 在 `build()` 开头调用 `safe_bpy.reset_scene(configure_metric=True)` 保证幂等，在末尾调用 `spatial.audit_scene(...)` 并返回 `{"ok": bool(audit["ok"]), ...}`。
4. 通过 CLI 一键核验：
   ```bash
   uv run bkit list
   uv run bkit build <your_scene> --save-blend outputs/<your_scene>.blend
   uv run bkit render <your_scene> --blend outputs/<your_scene>.blend --mode multiview --resolution 960x540 --samples 32
   ```
