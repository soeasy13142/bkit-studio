# Blender 4.2–5.x `bpy` 避坑手册

[返回项目主页](../README.md) · [架构设计指南](./architecture.md) · [场景工程工作流](./scene-workflow.md)

本文档记录在无头 CLI 与 `mcp-for-blender` 环境下驱动本机 Blender 4.2–5.3+ 时实机踩坑总结出的高频陷阱与工程推荐写法。

## 1. 着色器节点按 `type` 查找，禁用本地化 `.name`

用户本机的 Blender 界面语言可能是中文或其他语言，节点默认 `.name` 会随之变化（例如 `Principled BSDF` 可能变成 `原理化 BSDF`），直接用 `nodes["Principled BSDF"]` 会抛出 `KeyError`。

```python
from bkit import safe_bpy

mat = safe_bpy.ensure_principled_material(
    "BrushedMetal",
    base_color=(0.75, 0.78, 0.82, 1.0),
    roughness=0.28,
    metallic=0.9,
)
bsdf = safe_bpy.find_shader_node(mat, "BSDF_PRINCIPLED")
```

## 2. `material.diffuse_color` 只影响实体视图

`mat.diffuse_color` 仅控制 Viewport Solid 视图的显示颜色；渲染颜色必须写入着色器节点的 `Base Color` 等输入端口。`safe_bpy.ensure_principled_material` 会同时同步两者。

## 3. 渲染引擎切换与 EEVEE 名称变化

Blender 4.2 将旧版 `BLENDER_EEVEE` 更名为 `BLENDER_EEVEE_NEXT`，5.x 中也可能存在差异。不要硬编码赋值 `scene.render.engine`，统一使用：

```python
from bkit import safe_bpy

actual_engine = safe_bpy.set_render_engine("BLENDER_EEVEE_NEXT")
```

`set_render_engine` 会在捕获 `TypeError` 时从异常信息中解析有效枚举值，并在 `BLENDER_EEVEE` 与 `BLENDER_EEVEE_NEXT` 之间自动回退映射。

## 4. 动态探测 `bl_rna` 枚举

不同版本中 `file_format`、`color_space`、`length_unit` 等枚举项可能增减。先探测再赋值：

```python
from bkit import safe_bpy

formats = safe_bpy.get_enum_identifiers(type(bpy.context.scene.render.image_settings), "file_format")
```

## 5. 避免依赖脆弱的 `bpy.ops` 上下文 `poll()`

在 MCP 后台执行或非 3D Viewport 激活状态下，许多 `bpy.ops.*`（如删除物体、切换模式）会因 `context` 缺失报错。优先使用数据 API（`bpy.data.objects.remove(obj, do_unlink=True)`、`obj.data.materials.append(mat)` 等），参考 `safe_bpy.reset_scene()`。

## 6. 读取 `bound_box` / `matrix_world` 前先刷新依赖图

修改 `location`、`scale`、`rotation` 或修改器参数后，Blender 不会立即重算 `matrix_world` 与 `evaluated_depsgraph`。直接读取会得到旧值。

`bkit.spatial` 内的所有函数都会自动调用 `bpy.context.view_layer.update()` 并从 `evaluated_depsgraph_get()` 读取变换后的世界坐标；如果自己写底层矩阵逻辑，务必先刷新 `view_layer.update()`。

## 7. 检查点保存使用 `copy=True`

保存检查点时使用 `bpy.ops.wm.save_as_mainfile(filepath=..., copy=True)`，避免把 Blender 当前打开的工作文件路径切换成检查点路径。直接调用 `safe_bpy.save_checkpoint("before_boolean")` 即可。

## 8. Python 3.11+ 语法基线

用户系统环境与 Blender 内置 Python 版本可能不同（Blender 4.2–5.x 内置 Python 通常为 3.11–3.13）。`src/bkit/` 与 `scenes/` 代码需：

- 在文件顶部保留 `from __future__ import annotations`
- 避免 Python 3.12+ 独占语法（如 `type Point = ...` 或 PEP 701 嵌套同引号 f-string）
- 保持 `src/bkit/` 运行时零第三方依赖（仅用标准库与延迟导入的 `bpy`/`mathutils`）

## 9. MCP 工具调用必须串行执行

`mcp-for-blender` 在 Blender 侧使用单线程 TCP 监听连接。在同一轮次内并发调用多个 `blender` MCP 工具（例如同时调用 `get_addon_status` 与 `get_scene_info`）可能触发 `WinError 10053` 断连。每次只发起一个 `blender` MCP 调用，等待返回后再执行下一个。

## 10. `bmesh` 建模保持局部原点居中，位移赋给 `obj.location`

不要用 `bmesh.ops.transform(..., Matrix.Translation(center))` 把世界坐标偏移直接烘焙进顶点后再去修改 `obj.rotation_euler`——这会导致物体绕世界原点 `(0, 0, 0)` 旋转并甩飞零件。保持几何顶点围绕局部原点 `(0, 0, 0)` 构建，把目标位置赋给 `obj.location`，并用 `look(mode="angles")` 或 `bkit render --mode multiview` 做快速多视角几何核验。

## 11. Blender 5.x 新 API 变化（Slotted Actions、VSE `strips` 与 `media_type`）

在 Blender 5.0–5.3 中有三处高频破坏性改动：
1. **Slotted Actions**：`action.fcurves` 被移除，关键帧曲线迁移至 `action.layers -> strips -> channelbag(anim.action_slot).fcurves`。统一使用 `safe_bpy.set_action_interpolation(obj, "LINEAR")` 跨版本处理。
2. **VSE `strips` 重命名与空集合假值陷阱**：`sequence_editor.sequences` 更名为 `sequence_editor.strips`，且空 `bpy_prop_collection` 在 Python 中为 falsy，禁用 `getattr(se, "strips", None) or getattr(se, "sequences", None)`，必须用 `se.strips if hasattr(se, "strips") else se.sequences`。
3. **FFMPEG 视频输出需先切 `media_type`**：在 Blender 5.3 中，直接赋值 `image_settings.file_format = "FFMPEG"` 会报 `TypeError`，需先检测并设置 `image_settings.media_type = "VIDEO"`。


