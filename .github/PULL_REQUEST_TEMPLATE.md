## 变更摘要

- 本 PR 解决的问题或新增的场景 / 模块：
- 关联 Issue（如有）：

## 变更类型

- [ ] `L0/L1`：核心安全层、空间体检、原语、材质或动画管线（`src/bkit/`）
- [ ] `L2`：纯 NumPy 领域求解器（`mech` / `fields` / `procedural`）
- [ ] `L3`：场景注册表、渲染管线或 CLI（`registry` / `render` / `cli`）
- [ ] `scene`：新增或优化 `scenes/<name>/build.py`
- [ ] `tests`：新增离线 `pytest` 单元测试
- [ ] `docs` / `repo`：文档、展示素材与仓库治理

## 实测验收记录

- `uv run ruff check src scenes tests`：
- `uv run pytest -v`（通过用例数）：
- Blender 无头实测（版本 / Cycles 后端 / `spatial.audit_scene` 结果 / 多视角核验）：

## 提交前自检

- [ ] `src/bkit/` 运行时仅依赖 Python 3.11+ 标准库、Blender 内置 `numpy` 与延迟导入的 `bpy`/`bmesh`/`mathutils`
- [ ] 着色器节点按 `node.type` 查找，无本地化 `.name` 依赖；支持 Blender 4.2 LTS – 5.3+
- [ ] 未提交本机绝对路径、`.mcp.json`、`outputs/` 临时帧或 `.blend1` 备份文件
- [ ] 若新增场景，已导出 `SCENE_SPEC` 且 `build()` 末尾通过 `spatial.audit_scene(...)`
