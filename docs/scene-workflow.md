# `bkit-studio` 场景工程工作流

[返回项目主页](../README.md) · [架构设计指南](./architecture.md) · [Blender 4.2–5.x 避坑手册](./bpy-pitfalls.md)

本文档说明如何在 `bkit-studio` 中新建代码驱动场景，并通过 **无头 CLI** 或 **`mcp-for-blender` 活体会话** 完成空间体检、多视角验真与 Cycles OptiX 成品渲染打包。

---

## 1. 创建新场景脚手架

复制 [`scenes/_template/`](../scenes/_template/) 至 `scenes/<task>/`（保留 `__init__.py` 与 `build.py`）：

- 在 `build.py` 中声明 `SCENE_SPEC = SceneSpec(name="<task>", module="scenes.<task>.build", ...)`，`uv run bkit list` 会自动静态扫描注册，无需手动改表。
- 保持构建入口签名为 `build(save_initial_checkpoint: bool = False) -> dict[str, object]`。
- 构建伊始调用 `safe_bpy.reset_scene(configure_metric=True)`，统一公制米（`1 BU = 1 m`）与 Z-up 坐标系，保证重复运行完全幂等。
- 构建末尾执行 `spatial.audit_scene(...)`，核验接地误差与非预期碰撞并返回 `{"ok": bool(audit["ok"]), ...}`。

---

## 2. 无头 CLI 一键复现（无需开启 GUI 或 MCP）

```bash
# 1. 环境与 GPU 后端体检（探测 Blender 版本、内置 NumPy 与 Cycles OPTIX/CUDA/CPU）
uv run bkit doctor
uv run bkit list

# 2. 构建场景、运行空间审计并导出独立可播 .blend
uv run bkit build planetary_gearbox --save-blend outputs/planetary_gearbox.blend
uv run bkit build phased_array --save-blend outputs/phased_array.blend

# 3. 四视角快速空间验真（Hero / Side / Top / Back）
uv run bkit render planetary_gearbox --blend outputs/planetary_gearbox.blend --mode multiview --resolution 960x540 --samples 32

# 4. 渲染 2K Cycles OptiX 静帧海报
uv run bkit render planetary_gearbox --blend outputs/planetary_gearbox.blend --mode hero --resolution 2048x1152 --samples 160
uv run bkit render phased_array --blend outputs/phased_array.blend --mode hero --resolution 2048x1152 --samples 160

# 5. 渲染 120 帧无缝动画序列并打包自适应调色板 GIF 与 VSE MP4
uv run bkit render planetary_gearbox --blend outputs/planetary_gearbox.blend --mode anim --resolution 1280x720 --samples 48
uv run bkit pack-media planetary_gearbox --fps 24 --max-width 720 --mp4
```

`bkit` 会按以下顺序自动查找本机 Blender 可执行文件：`--blender` 参数 → `BKIT_BLENDER_BIN` 环境变量 → 系统 `PATH` → Steam 与 `Blender Foundation` 标准安装目录。

---

## 3. `mcp-for-blender` 活体会话热重载迭代

在已启动 `mcp-for-blender` 插件的 Blender 界面中，通过 `execute_blender_code` 调用 `bkit.runtime.run_scene`，即可在不重启 Blender 的情况下热重载 `src/bkit/*.py` 与 `scenes/<task>/build.py` 的全部改动：

```python
import sys

sys.path.insert(0, r"<PATH_TO_BKIT_STUDIO>/src")
sys.path.insert(0, r"<PATH_TO_BKIT_STUDIO>")

from bkit.runtime import run_scene

report = run_scene("scenes.planetary_gearbox.build")
print(report)
```

> **串行调用提醒**：`mcp-for-blender` 在 Blender 端采用单线程 TCP 监听，请务必每次仅发起一个 `blender` MCP 工具调用，等待返回后再发下一个，避免 `WinError 10053` 连接断开（详见 [`bpy-pitfalls.md`](./bpy-pitfalls.md)）。

---

## 4. 检查点保护、多视角验真与离线自检

- **安全检查点**：在活体会话执行破坏性实验前，调用 `safe_bpy.save_checkpoint("before_refactor")`（内部采用 `copy=True`，写入被 `.gitignore` 忽略的 `checkpoints/` 目录，不会污染当前打开的工程路径）。
- **先多视角、后 2K 生产渲染**：先用 `uv run bkit render <task> --mode multiview` 或 `bkit.inspect.frame_bounds_camera_positions(box)` 检查穿模、浮空、标牌遮挡与底座接地，确认无误后再跑高采样 2K 海报与 120 帧序列。
- **提交前离线验证**：
  ```bash
  uv run ruff check src scenes tests
  uv run pytest -v
  ```
