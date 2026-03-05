# Agent Skills

> Updated: 2026-03-05

Agent Skills 定义了标准化执行流程。每个 Skill 是一份 `.claude/commands/*.md` 文件。

---

## 8 个命令速查

| 命令 | 触发方式 | 使用场景 |
|------|---------|---------|
| `/implement <plan>` | 提供 ExecPlan 路径 | 开发新功能（全自动） |
| `/code-review` | 提供 diff 或文件路径 | 审查代码变更 |
| `/test <path>` | 提供模块路径 | 为指定模块补测试 |
| `/acceptance <doc>` | 提供 ExecPlan 路径 | 验收实现是否符合契约 |
| `/entropy-sweep` | 直接输入 | 定期维护扫描 |
| `/blueprint` | 描述产品想法 | 构建/更新产品蓝图 |
| `/design` | 描述功能需求 | 需求深挖 → 生成 ExecPlan |
| `/init-project` | 描述新模块 | 初始化项目/模块骨架 |

## Skill 之间的关系

```
/implement
    ├── 内部包含自审（≈ /code-review 的审查清单）
    ├── 内部包含测试（≈ /test 的测试策略）
    └── 内部包含 lint（运行 lint-all.sh）

/code-review   ← 独立使用，只审查不修改
/test          ← 独立使用，生成并运行测试
/acceptance    ← 独立使用，只验收不修改
/entropy-sweep ← 独立使用，扫描并部分修复
/blueprint     ← 独立使用，产品蓝图
/design        ← 独立使用，需求→ExecPlan
/init-project  ← 独立使用，初始化骨架
```

## 新增 Skill

1. 在 `.claude/commands/` 下创建 `.md` 文件
2. 文件名即命令名（如 `deploy.md` → `/deploy`）
3. 内容结构：名称 + 输入 + 执行流程 + 输出格式 + 关键规则
