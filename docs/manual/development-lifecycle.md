# 完整开发生命周期

> Updated: 2026-03-05

所有 Harness 组件如何协作，从需求到持续健康的完整流程。

---

## 全景图

```
需求描述 → ExecPlan → /implement 执行 → CI 验证 → 熵管理
   │           │            │                │          │
   │        知识库        知识库+Lint        Lint       全部
   │        提供上下文    +Agent Skills      门禁      定期扫描
   ▼           ▼            ▼                ▼          ▼
  人类       人类审批     Agent 自主       自动阻断    自动+手动
  输入       后 Agent      完成            不合规PR    修复偏差
             可执行
```

---

## 阶段 1：需求 → ExecPlan

| 步骤 | 执行者 | 动作 |
|------|--------|------|
| 1 | 人类 | 描述需求 |
| 2 | Agent | 使用 AskUserQuestion 深入提问 |
| 3 | Agent | 读取 CLAUDE.md 约束 + ExecPlan 模板 |
| 4 | Agent | 生成 ExecPlan（Status: `draft`） |
| 5 | 人类 | 审批 → Status 改为 `approved` |

## 阶段 2：/implement 执行

七阶段全自动流水线：

```
准备 → 编码 → Lint → 自审 → 测试 → 收尾 → 交付报告
```

Lint 在自审之前——先用机械检查过滤架构违规，再做深层审查。

## 阶段 3：CI 验证

```
harness-checks (bash scripts/lint-all.sh)
    │
    ├── 失败 → PR 无法合并
    │
    │ 通过 → 放行标准工具链检查
    ├──→ 编译 + 格式 + 静态分析
    └──→ 测试
```

## 阶段 4：持续健康（熵管理）

| 路径 | 触发 | 内容 |
|------|------|------|
| 手动 | `/entropy-sweep` | Agent 扫描 7 维度 |
| 自动 | `entropy.yml` 每周一 | linter + 报告 |

## 反馈闭环

```
Agent 犯错
    ↓ 分析根因
缺什么？
    ├── 缺文档 → 补充 CLAUDE.md 或 ExecPlan
    ├── 缺规则 → 新增 linter 到 scripts/linters/
    ├── 缺测试 → 补充测试
    └── 缺工具 → 改进 Agent Skill
    ↓
记录到 docs/harness-log.md
```
